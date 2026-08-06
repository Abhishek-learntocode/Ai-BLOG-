import logging
from datetime import datetime, timezone
from typing import List, Optional
from src.workspace.models import Workspace, WorkspaceStatus, Document, DocumentType, Section
from src.workspace.repository import WorkspaceRepository
from src.orchestration.blog_service import BlogService
from src.api.schemas import GenerateBlogRequest

logger = logging.getLogger(__name__)


class WorkspaceService:
    """Service layer managing workspace lifecycle and delegating blog generation."""

    def __init__(
        self,
        repository: Optional[WorkspaceRepository] = None,
        blog_service: Optional[BlogService] = None
    ):
        self.repository = repository or WorkspaceRepository()
        self.blog_service = blog_service or BlogService()

    def create_workspace(self, title: Optional[str] = None) -> Workspace:
        """Creates a new workspace."""
        ws_title = title.strip() if (title and title.strip()) else "Untitled Workspace"
        workspace = Workspace(
            title=ws_title,
            status=WorkspaceStatus.CREATED
        )
        return self.repository.create(workspace)

    def get_workspace(self, workspace_id: str) -> Optional[Workspace]:
        """Retrieves a workspace by ID."""
        return self.repository.get(workspace_id)

    def list_workspaces(self) -> List[Workspace]:
        """Returns list of all workspaces."""
        return self.repository.list()

    def delete_workspace(self, workspace_id: str) -> bool:
        """Deletes a workspace by ID."""
        return self.repository.delete(workspace_id)

    def generate_blog_for_workspace(self, workspace_id: str, request: GenerateBlogRequest) -> Workspace:
        """Generates blog content for a workspace and stores the document artifact."""
        workspace = self.repository.get(workspace_id)
        if not workspace:
            raise KeyError(f"Workspace with ID '{workspace_id}' not found.")

        # Update status to GENERATING
        workspace.status = WorkspaceStatus.GENERATING
        workspace.updated_at = datetime.now(timezone.utc)
        self.repository.update(workspace)

        try:
            blog_state, markdown_content = self.blog_service.generate_blog_state(request)

            doc_title = (
                blog_state.blueprint.title
                if (blog_state.blueprint and blog_state.blueprint.title)
                else request.query.strip()
            )

            sections: List[Section] = []
            if blog_state.blueprint and blog_state.blueprint.sections:
                for idx, sec in enumerate(blog_state.blueprint.sections, 1):
                    sections.append(
                        Section(
                            id=sec.id or f"section-{idx}",
                            title=sec.heading,
                            content=sec.generated_content,
                            order=idx
                        )
                    )

            document = Document(
                workspace_id=workspace.id,
                type=DocumentType.BLOG,
                sections=sections,
                state=blog_state,
                rendered_content=markdown_content,
                generated_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc)
            )

            workspace.document = document
            workspace.active_document_id = document.id
            if workspace.title in ("Untitled Workspace", "New Workspace") or not workspace.title.strip():
                workspace.title = doc_title
            workspace.status = WorkspaceStatus.READY
            workspace.updated_at = datetime.now(timezone.utc)
            return self.repository.update(workspace)

        except Exception as exc:
            logger.error(f"Generation failed for workspace '{workspace_id}': {exc}")
            workspace.status = WorkspaceStatus.FAILED
            workspace.updated_at = datetime.now(timezone.utc)
            self.repository.update(workspace)
            raise exc
