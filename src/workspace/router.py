from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from src.workspace.models import Workspace, CreateWorkspaceRequest
from src.workspace.service import WorkspaceService
from src.api.schemas import GenerateBlogRequest

from src.core.container import get_container

router = APIRouter(tags=["Workspaces"])


def get_workspace_service() -> WorkspaceService:
    """Dependency provider for WorkspaceService from Composition Root."""
    return get_container().workspace_service


@router.get("/workspaces", response_model=List[Workspace])
@router.get("/api/v1/workspaces", response_model=List[Workspace])
def list_workspaces(service: WorkspaceService = Depends(get_workspace_service)) -> List[Workspace]:
    """Returns list of all workspaces."""
    return service.list_workspaces()


@router.post("/workspaces", response_model=Workspace, status_code=status.HTTP_201_CREATED)
@router.post("/api/v1/workspaces", response_model=Workspace, status_code=status.HTTP_201_CREATED)
def create_workspace(
    req: CreateWorkspaceRequest = CreateWorkspaceRequest(),
    service: WorkspaceService = Depends(get_workspace_service)
) -> Workspace:
    """Creates a new workspace."""
    return service.create_workspace(title=req.title)


@router.get("/workspaces/{workspace_id}", response_model=Workspace)
@router.get("/api/v1/workspaces/{workspace_id}", response_model=Workspace)
def get_workspace(
    workspace_id: str,
    service: WorkspaceService = Depends(get_workspace_service)
) -> Workspace:
    """Retrieves workspace details by ID."""
    ws = service.get_workspace(workspace_id)
    if not ws:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Workspace '{workspace_id}' not found.")
    return ws


@router.delete("/workspaces/{workspace_id}", status_code=status.HTTP_200_OK)
@router.delete("/api/v1/workspaces/{workspace_id}", status_code=status.HTTP_200_OK)
def delete_workspace(
    workspace_id: str,
    service: WorkspaceService = Depends(get_workspace_service)
) -> dict:
    """Deletes a workspace by ID."""
    deleted = service.delete_workspace(workspace_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Workspace '{workspace_id}' not found.")
    return {"status": "deleted", "id": workspace_id}


@router.post("/workspaces/{workspace_id}/generate", response_model=Workspace, status_code=status.HTTP_200_OK)
@router.post("/api/v1/workspaces/{workspace_id}/generate", response_model=Workspace, status_code=status.HTTP_200_OK)
def generate_blog_for_workspace(
    workspace_id: str,
    request: GenerateBlogRequest,
    service: WorkspaceService = Depends(get_workspace_service)
) -> Workspace:
    """Triggers blog generation for specified workspace and returns updated Workspace with document artifact."""
    try:
        return service.generate_blog_for_workspace(workspace_id, request)
    except KeyError as key_err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(key_err))
    except ValueError as val_err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(val_err))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Workspace generation error: {str(exc)}")


@router.post("/workspaces/{workspace_id}/generate/stream", status_code=status.HTTP_200_OK)
@router.post("/api/v1/workspaces/{workspace_id}/generate/stream", status_code=status.HTTP_200_OK)
async def generate_blog_for_workspace_stream(
    workspace_id: str,
    request: GenerateBlogRequest,
    service: WorkspaceService = Depends(get_workspace_service)
):
    """Streams real-time blog generation updates for specified workspace via SSE."""
    from fastapi.responses import StreamingResponse
    import json

    async def sse_generator():
        try:
            async for update in service.generate_blog_for_workspace_stream(workspace_id, request):
                yield f"data: {json.dumps(update)}\n\n"
        except KeyError as key_err:
            yield f"data: {json.dumps({'event': 'error', 'detail': str(key_err)})}\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'event': 'error', 'detail': str(exc)})}\n\n"

    return StreamingResponse(sse_generator(), media_type="text/event-stream")



@router.get("/workspaces/{workspace_id}/versions", status_code=status.HTTP_200_OK)
@router.get("/api/v1/workspaces/{workspace_id}/versions", status_code=status.HTTP_200_OK)
def get_workspace_document_versions(
    workspace_id: str,
    service: WorkspaceService = Depends(get_workspace_service)
) -> List[dict]:
    """Retrieves document revision history for specified workspace."""
    return service.get_document_versions(workspace_id)


from pydantic import BaseModel, Field
from typing import Optional


class SectionPreviewPayload(BaseModel):
    operation: str = Field(default="IMPROVE")
    instruction: Optional[str] = Field(default=None)


class SectionAcceptPayload(BaseModel):
    candidate_content: str


@router.post("/workspaces/{workspace_id}/sections/{section_id}/preview", status_code=status.HTTP_200_OK)
@router.post("/api/v1/workspaces/{workspace_id}/sections/{section_id}/preview", status_code=status.HTTP_200_OK)
def preview_section_edit(
    workspace_id: str,
    section_id: str,
    payload: SectionPreviewPayload = SectionPreviewPayload(),
    service: WorkspaceService = Depends(get_workspace_service)
):
    """Generates a section edit preview using EditingGraph."""
    try:
        res = service.preview_section_edit(
            workspace_id=workspace_id,
            section_id=section_id,
            operation=payload.operation,
            instruction=payload.instruction,
        )
        return res.model_dump() if hasattr(res, "model_dump") else res
    except KeyError as key_err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(key_err))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Preview error: {str(exc)}")


@router.post("/workspaces/{workspace_id}/sections/{section_id}/accept", response_model=Workspace, status_code=status.HTTP_200_OK)
@router.post("/api/v1/workspaces/{workspace_id}/sections/{section_id}/accept", response_model=Workspace, status_code=status.HTTP_200_OK)
def accept_section_edit(
    workspace_id: str,
    section_id: str,
    payload: SectionAcceptPayload,
    service: WorkspaceService = Depends(get_workspace_service)
) -> Workspace:
    """Applies candidate section edit and creates new document version snapshot."""
    try:
        return service.accept_section_edit(
            workspace_id=workspace_id,
            section_id=section_id,
            candidate_content=payload.candidate_content,
        )
    except KeyError as key_err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(key_err))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Accept edit error: {str(exc)}")


@router.post("/workspaces/{workspace_id}/versions/{version_number}/rollback", response_model=Workspace, status_code=status.HTTP_200_OK)
@router.post("/api/v1/workspaces/{workspace_id}/versions/{version_number}/rollback", response_model=Workspace, status_code=status.HTTP_200_OK)
def rollback_version(
    workspace_id: str,
    version_number: int,
    service: WorkspaceService = Depends(get_workspace_service)
) -> Workspace:
    """Restores historical version snapshot as a new latest document version."""
    try:
        return service.rollback_version(workspace_id=workspace_id, version_number=version_number)
    except KeyError as key_err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(key_err))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Rollback error: {str(exc)}")

