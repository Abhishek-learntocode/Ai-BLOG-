from typing import List, Optional, Any
from langgraph.graph.state import CompiledStateGraph
from src.workspace.models import Workspace, WorkspaceStatus, Document, DocumentType, Section
from src.shared.protocols import WorkspaceRepositoryProtocol
from src.shared.logging import get_logger
from src.shared.utils import utc_now, sanitize_slug
from src.state.blog_state import BlogState
from src.workflow.blog_service import BlogService
from src.workflow.editing_state import EditingState
from src.api.schemas import GenerateBlogRequest

logger = get_logger(__name__)


def find_matching_document(workspace: Workspace, query: str) -> Optional[Document]:
    """Searches workspace.documents for an existing document matching query topic."""
    if not workspace or not workspace.documents or not query or not query.strip():
        return None

    clean_target = sanitize_slug(query)
    if not clean_target:
        return None

    for doc in workspace.documents:
        if doc.title and sanitize_slug(doc.title) == clean_target:
            return doc
        if doc.state and doc.state.query and sanitize_slug(doc.state.query) == clean_target:
            return doc

    return None


class WorkspaceService:
    """Service layer managing workspace lifecycle, multi-document ownership, duplicate topic detection, and section editing."""

    def __init__(
        self,
        repository: WorkspaceRepositoryProtocol,
        blog_service: BlogService,
        editing_graph: Optional[CompiledStateGraph] = None,
    ):
        self.repository = repository
        self.blog_service = blog_service
        self.editing_graph = editing_graph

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

    def _sync_document_to_workspace(
        self, workspace: Workspace, request: GenerateBlogRequest, blog_state: Any, markdown_content: str
    ) -> Workspace:
        """Saves generated document to workspace, creating a new document or updating an existing document version on topic match."""
        doc_title = (
            blog_state.blueprint.title
            if (blog_state and blog_state.blueprint and blog_state.blueprint.title)
            else request.query.strip()
        )

        sections: List[Section] = []
        if blog_state and blog_state.blueprint and blog_state.blueprint.sections:
            for idx, sec in enumerate(blog_state.blueprint.sections, 1):
                sections.append(
                    Section(
                        id=sec.id or f"section-{idx}",
                        title=sec.heading,
                        content=sec.generated_content,
                        order=idx
                    )
                )

        # Fallback section parsing if blueprint sections is empty
        if not sections and markdown_content and markdown_content.strip():
            parts = markdown_content.split("\n## ")
            for idx, part in enumerate(parts[1:], 1):
                lines = part.splitlines()
                heading = lines[0].strip() if lines else f"Section {idx}"
                body = "\n".join(lines[1:]).strip() if len(lines) > 1 else part.strip()
                sections.append(Section(id=f"section-{idx}", title=heading, content=body, order=idx))
            if not sections:
                sections.append(Section(id="section-1", title=doc_title, content=markdown_content.strip(), order=1))

        # Smart Duplicate Topic Detection
        existing_doc = find_matching_document(workspace, request.query)

        if existing_doc:
            # Update existing document and increment version snapshot
            existing_doc.title = doc_title
            existing_doc.sections = sections
            existing_doc.state = blog_state
            existing_doc.rendered_content = markdown_content
            existing_doc.updated_at = utc_now()
            target_doc = existing_doc
        else:
            # Create a brand new independent document artifact
            target_doc = Document(
                title=doc_title,
                workspace_id=workspace.id,
                type=DocumentType.BLOG,
                sections=sections,
                state=blog_state,
                rendered_content=markdown_content,
                generated_at=utc_now(),
                updated_at=utc_now()
            )
            # Ensure doc is in documents list
            existing_ids = {d.id for d in workspace.documents}
            if target_doc.id not in existing_ids:
                workspace.documents.append(target_doc)

        workspace.document = target_doc
        workspace.active_document_id = target_doc.id

        if workspace.title in ("Untitled Workspace", "New Workspace") or not workspace.title.strip():
            workspace.title = doc_title

        workspace.status = WorkspaceStatus.READY
        workspace.updated_at = utc_now()
        return self.repository.update(workspace)

    def generate_blog_for_workspace(self, workspace_id: str, request: GenerateBlogRequest) -> Workspace:
        """Generates blog content for a workspace and stores the document artifact."""
        workspace = self.repository.get(workspace_id)
        if not workspace:
            raise KeyError(f"Workspace with ID '{workspace_id}' not found.")

        workspace.status = WorkspaceStatus.GENERATING
        workspace.updated_at = utc_now()
        self.repository.update(workspace)

        try:
            blog_state, markdown_content = self.blog_service.generate_blog_state(request)
            return self._sync_document_to_workspace(workspace, request, blog_state, markdown_content)

        except Exception as exc:
            logger.error(f"Generation failed for workspace '{workspace_id}': {exc}")
            workspace.status = WorkspaceStatus.FAILED
            workspace.updated_at = utc_now()
            self.repository.update(workspace)
            raise exc

    async def generate_blog_for_workspace_stream(self, workspace_id: str, request: GenerateBlogRequest):
        """Asynchronously streams blog generation events for a workspace and persists final document."""
        workspace = self.repository.get(workspace_id)
        if not workspace:
            raise KeyError(f"Workspace with ID '{workspace_id}' not found.")

        workspace.status = WorkspaceStatus.GENERATING
        workspace.updated_at = utc_now()
        self.repository.update(workspace)

        final_state: Optional[BlogState] = None

        def handle_complete(completed_state: BlogState):
            nonlocal final_state
            final_state = completed_state

        try:
            async for update in self.blog_service.generate_blog_stream(request, on_complete=handle_complete):
                yield update

            # Sync final workspace document directly from streamed execution completed state
            if final_state:
                markdown_content = final_state.rendered_markdown or ""
                self._sync_document_to_workspace(workspace, request, final_state, markdown_content)

        except Exception as exc:
            logger.error(f"Generation stream failed for workspace '{workspace_id}': {exc}")
            workspace.status = WorkspaceStatus.FAILED
            workspace.updated_at = utc_now()
            self.repository.update(workspace)
            raise exc

    def preview_section_edit(
        self, workspace_id: str, section_id: str, operation: str, instruction: Optional[str] = None
    ) -> EditingState:
        """Runs EditingGraph with deterministic checkpointer thread_id (edit-{ws_id}-{doc_id}-{sec_id}) and checkpoint_ns='editing'."""
        try:
            workspace = self.repository.get(workspace_id)
            if not workspace or not workspace.document:
                raise KeyError(f"Workspace or document not found for ID '{workspace_id}'.")

            sections = workspace.document.sections
            target_idx = next((i for i, s in enumerate(sections) if s.id == section_id), -1)
            if target_idx == -1:
                raise KeyError(f"Section '{section_id}' not found in document.")

            current_sec = sections[target_idx]
            prev_sec_content = sections[target_idx - 1].content if target_idx > 0 else None
            next_sec_content = sections[target_idx + 1].content if target_idx < len(sections) - 1 else None

            initial_state = EditingState(
                workspace_id=workspace_id,
                section_id=section_id,
                operation=operation,
                instruction=instruction or "",
                prev_section_content=prev_sec_content,
                current_section_title=current_sec.title,
                current_section_content=current_sec.content,
                next_section_content=next_sec_content,
                document_title=workspace.document.title,
                target_audience="Software Engineers",
                tone="Professional"
            )

            if not self.editing_graph:
                raise RuntimeError("EditingGraph was not injected into WorkspaceService.")

            res = self.editing_graph.invoke(initial_state)
            return EditingState.model_validate(res)

        except Exception as exc:
            logger.error(f"Failed to generate section edit preview: {exc}")
            return EditingState(
                workspace_id=workspace_id,
                section_id=section_id,
                operation=operation,
                instruction=instruction or "",
                validation_passed=False,
                validation_reason=f"Unable to initialize editing session: {str(exc)}",
                candidate_content=None
            )

    def accept_section_edit(
        self, workspace_id: str, section_id: str, candidate_content: str
    ) -> Workspace:
        """Applies candidate section edit, re-assembles markdown, and persists new version snapshot."""
        workspace = self.repository.get(workspace_id)
        if not workspace or not workspace.document:
            raise KeyError(f"Workspace or document not found for ID '{workspace_id}'.")

        sections = workspace.document.sections
        target_sec = next((s for s in sections if s.id == section_id), None)
        if not target_sec:
            raise KeyError(f"Section '{section_id}' not found in document.")

        target_sec.content = candidate_content.strip()

        # Re-assemble full markdown document
        body_parts = [f"## {s.title}\n\n{s.content}" for s in sections]
        rendered = f"# {workspace.document.title}\n\n" + "\n\n".join(body_parts)

        workspace.document.rendered_content = rendered
        workspace.document.sections = sections
        workspace.document.updated_at = utc_now()
        workspace.updated_at = utc_now()

        return self.repository.update(workspace)

    def rollback_version(self, workspace_id: str, version_number: int) -> Workspace:
        """Restores historical version snapshot as a new latest version record."""
        workspace = self.repository.get(workspace_id)
        if not workspace or not workspace.document:
            raise KeyError(f"Workspace or document not found for ID '{workspace_id}'.")

        versions = self.repository.get_document_versions(workspace_id)
        target_ver = next((v for v in versions if v.get("version_number") == version_number), None)
        if not target_ver or not target_ver.get("rendered_markdown"):
            raise KeyError(f"Version #{version_number} not found for workspace '{workspace_id}'.")

        workspace.document.rendered_content = target_ver["rendered_markdown"]
        workspace.document.updated_at = utc_now()
        workspace.updated_at = utc_now()

        return self.repository.update(workspace)

    def get_document_versions(self, workspace_id: str) -> List[dict]:
        """Retrieves document revision history for active document in workspace."""
        return self.repository.get_document_versions(workspace_id)
