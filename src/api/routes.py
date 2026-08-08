import logging
from typing import List, Optional, Any, Dict
from fastapi import APIRouter, HTTPException, status

from src.models.domain import BlogState, EditingState
from src.services.workspace import WorkspaceService, WorkspaceNotFoundError
from src.services.blog import (
    BlogService, BlogNotFoundError, WorkspaceMismatchError,
    BlogPlanner, BlogWriter, MarkdownAssembler, BlogValidator, SectionEditor
)
from src.services.research import ResearchService
from src.services.llm import LLMService
from src.workflows.generation import (
    ResearchNode, PlanningNode, WritingNode, AssemblyNode, ValidationNode,
    PersistenceNode, create_blog_graph
)
from src.workflows.editing import (
    LoadBlogContextNode, GenerateEditNode, ValidateSectionNode,
    ReplaceAndReassembleNode, ValidateCompleteBlogNode, PersistBlogNode,
    create_editing_graph
)
from src.api.schemas import (
    CreateWorkspaceRequest, GenerateBlogRequest, EditSectionRequest,
    WorkspaceResponse, BlogResponse, BlogSectionResponse, BlogSummaryResponse,
    HealthResponse
)

logger = logging.getLogger(__name__)

router = APIRouter()


def _format_workspace_response(ws: Any) -> WorkspaceResponse:
    """Helper converting Workspace domain model to WorkspaceResponse API model."""
    return WorkspaceResponse(
        workspace_id=ws.workspace_id,
        workspace_name=ws.workspace_name,
        status=getattr(ws.status, "value", str(ws.status)),
        created_at=ws.created_at.isoformat() if hasattr(ws.created_at, "isoformat") else str(ws.created_at),
        updated_at=ws.updated_at.isoformat() if hasattr(ws.updated_at, "isoformat") else str(ws.updated_at)
    )


def _format_blog_response(blog: Any, run_id: str = None) -> BlogResponse:
    """Helper converting Blog domain model to BlogResponse API model."""
    sections_resp = [
        BlogSectionResponse(
            section_id=sec.section_id,
            heading=sec.heading,
            order=sec.order,
            content=sec.content
        )
        for sec in blog.sections
    ]
    return BlogResponse(
        blog_id=blog.blog_id,
        workspace_id=blog.workspace_id,
        title=blog.title,
        content=blog.content,
        min_word_count=getattr(blog, "min_word_count", 0) or 0,
        max_word_count=getattr(blog, "max_word_count", 500) or 500,
        run_id=run_id,
        status=blog.status,
        sections=sections_resp,
        created_at=blog.created_at.isoformat() if hasattr(blog.created_at, "isoformat") else str(blog.created_at),
        updated_at=blog.updated_at.isoformat() if hasattr(blog.updated_at, "isoformat") else str(blog.updated_at)
    )


# --- Factory functions for graph instances ---

def get_generation_graph(llm_service: Optional[LLMService] = None, research_service: Optional[ResearchService] = None, blog_service: Optional[BlogService] = None):
    llm = llm_service or LLMService()
    res_svc = research_service or ResearchService()
    b_svc = blog_service or BlogService()

    return create_blog_graph(
        research_node=ResearchNode(research_engine=res_svc),
        planning_node=PlanningNode(planner=BlogPlanner(llm=llm)),
        writing_node=WritingNode(writer=BlogWriter(llm=llm)),
        assembly_node=AssemblyNode(assembler=MarkdownAssembler()),
        validation_node=ValidationNode(validator=BlogValidator()),
        persistence_node=PersistenceNode(blog_service=b_svc)
    )


def get_editing_graph(llm_service: Optional[LLMService] = None, blog_service: Optional[BlogService] = None):
    llm = llm_service or LLMService()
    b_svc = blog_service or BlogService()

    return create_editing_graph(
        load_node=LoadBlogContextNode(blog_service=b_svc),
        generate_edit_node=GenerateEditNode(section_editor=SectionEditor(llm=llm)),
        validate_section_node=ValidateSectionNode(),
        replace_reassemble_node=ReplaceAndReassembleNode(),
        validate_complete_node=ValidateCompleteBlogNode(),
        persist_node=PersistBlogNode(blog_service=b_svc)
    )


# --- Health Check ---

@router.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    """API health status endpoint."""
    return HealthResponse(status="healthy")


# --- Workspace Endpoints ---

@router.post("/workspaces", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED, tags=["Workspaces"])
def create_workspace(req: CreateWorkspaceRequest) -> WorkspaceResponse:
    """Creates a new workspace given workspace_name. Generates unique workspace_id."""
    ws_svc = WorkspaceService()
    try:
        ws = ws_svc.create_workspace(workspace_name=req.get_name())
        return _format_workspace_response(ws)
    except ValueError as val_err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(val_err))
    except Exception as exc:
        logger.error(f"Error creating workspace: {exc}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to create workspace.")


@router.get("/workspaces", response_model=List[WorkspaceResponse], tags=["Workspaces"])
def list_workspaces() -> List[WorkspaceResponse]:
    """Returns list of all available workspaces."""
    ws_svc = WorkspaceService()
    workspaces = ws_svc.list_workspaces()
    return [_format_workspace_response(ws) for ws in workspaces]


@router.get("/workspaces/{workspace_id}", response_model=WorkspaceResponse, tags=["Workspaces"])
def get_workspace(workspace_id: str) -> WorkspaceResponse:
    """Retrieves workspace by workspace_id."""
    ws_svc = WorkspaceService()
    try:
        ws = ws_svc.get_workspace(workspace_id)
        return _format_workspace_response(ws)
    except WorkspaceNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Workspace '{workspace_id}' not found.")


@router.delete("/workspaces/{workspace_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Workspaces"])
def delete_workspace(workspace_id: str):
    """Deletes a workspace and all its blogs and research cache."""
    ws_svc = WorkspaceService()
    try:
        ws_svc.delete_workspace(workspace_id)
    except WorkspaceNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Workspace '{workspace_id}' not found.")
    except Exception as exc:
        logger.error(f"Error deleting workspace: {exc}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete workspace.")


# --- Blog Endpoints ---

@router.post("/workspaces/{workspace_id}/blogs/generate", response_model=BlogResponse, status_code=status.HTTP_201_CREATED, tags=["Blogs"])
def generate_blog(workspace_id: str, req: GenerateBlogRequest) -> BlogResponse:
    """Starts the Blog Generation LangGraph for specified workspace."""
    ws_svc = WorkspaceService()
    blog_svc = BlogService()

    try:
        ws_svc.get_workspace(workspace_id)
    except WorkspaceNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Workspace '{workspace_id}' not found.")

    graph = get_generation_graph(blog_service=blog_svc)

    initial_state = BlogState(
        workspace_id=workspace_id,
        user_query=req.user_query,
        blog_details=req.blog_details
    )

    try:
        res = graph.invoke(initial_state)
        final_state = BlogState.model_validate(res) if isinstance(res, dict) else res

        if final_state.status == "completed" and final_state.blog_id:
            blog = blog_svc.get_blog(workspace_id, final_state.blog_id)
            return _format_blog_response(blog, run_id=final_state.run_id)
        else:
            validation_issues = final_state.metadata.get("validation_issues", ["Blog generation validation failed."])
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={"message": "Blog generation failed validation.", "errors": validation_issues}
            )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Blog generation pipeline error: {exc}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Blog generation failed: {exc}")


@router.get("/workspaces/{workspace_id}/blogs", response_model=List[BlogSummaryResponse], tags=["Blogs"])
def list_blogs(workspace_id: str) -> List[BlogSummaryResponse]:
    """Returns all blogs belonging to the specified workspace."""
    ws_svc = WorkspaceService()
    blog_svc = BlogService()

    try:
        ws_svc.get_workspace(workspace_id)
    except WorkspaceNotFoundError:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Workspace '{workspace_id}' not found.")

    blogs = blog_svc.list_blogs(workspace_id)
    return [
        BlogSummaryResponse(
            blog_id=b.blog_id,
            workspace_id=b.workspace_id,
            title=b.title,
            status=b.status,
            created_at=b.created_at.isoformat() if hasattr(b.created_at, "isoformat") else str(b.created_at)
        )
        for b in blogs
    ]


@router.get("/workspaces/{workspace_id}/blogs/{blog_id}", response_model=BlogResponse, tags=["Blogs"])
def get_blog(workspace_id: str, blog_id: str) -> BlogResponse:
    """Returns complete blog with sections for target workspace."""
    blog_svc = BlogService()
    try:
        blog = blog_svc.get_blog(workspace_id=workspace_id, blog_id=blog_id)
        return _format_blog_response(blog)
    except (BlogNotFoundError, WorkspaceNotFoundError, WorkspaceMismatchError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Blog '{blog_id}' not found in workspace '{workspace_id}'."
        )


@router.delete("/workspaces/{workspace_id}/blogs/{blog_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Blogs"])
def delete_blog(workspace_id: str, blog_id: str):
    """Deletes a single blog from a workspace."""
    blog_svc = BlogService()
    try:
        blog_svc.delete_blog(workspace_id=workspace_id, blog_id=blog_id)
    except (BlogNotFoundError, WorkspaceNotFoundError, WorkspaceMismatchError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Blog '{blog_id}' not found in workspace '{workspace_id}'."
        )
    except Exception as exc:
        logger.error(f"Error deleting blog: {exc}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to delete blog.")


# --- Section Edit Endpoint ---

@router.post("/workspaces/{workspace_id}/blogs/{blog_id}/sections/{section_id}/edit", response_model=BlogResponse, tags=["Section Editing"])
def edit_section(workspace_id: str, blog_id: str, section_id: str, req: EditSectionRequest) -> BlogResponse:
    """Executes Blog Section Editing LangGraph to edit a single section and return updated complete blog."""
    blog_svc = BlogService()

    # Validate blog and workspace exist
    try:
        blog_svc.get_blog(workspace_id=workspace_id, blog_id=blog_id)
    except (BlogNotFoundError, WorkspaceNotFoundError, WorkspaceMismatchError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Blog '{blog_id}' not found in workspace '{workspace_id}'."
        )

    graph = get_editing_graph(blog_service=blog_svc)

    initial_state = EditingState(
        workspace_id=workspace_id,
        blog_id=blog_id,
        section_id=section_id,
        edit_operation=req.operation or "improve",
        custom_prompt=req.custom_prompt
    )

    try:
        res = graph.invoke(initial_state)
        final_state = EditingState.model_validate(res) if isinstance(res, dict) else res

        if final_state.status == "completed":
            updated_blog = blog_svc.get_blog(workspace_id, blog_id)
            return _format_blog_response(updated_blog, run_id=final_state.run_id)
        else:
            reason = final_state.validation_reason or "Section edit failed validation."
            if "not found" in reason.lower():
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=reason)
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail={"message": "Section edit failed validation.", "errors": [reason]}
            )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Section edit pipeline error: {exc}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Section edit failed: {exc}")
