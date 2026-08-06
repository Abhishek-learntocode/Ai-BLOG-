import logging
from datetime import datetime, timezone
from typing import Optional
from src.workspace.repository import WorkspaceRepository
from src.workspace.models import Workspace, Document, Section
from src.editing.models.edit_request import EditRequest, EditOperation
from src.editing.models.edit_result import EditResult
from src.editing.services.context_builder import ContextBuilder
from src.editing.editor.section_editor import SectionEditor
from src.editing.renderer.markdown_renderer import MarkdownRenderer

logger = logging.getLogger(__name__)


class EditingService:
    """EditingService orchestrates section editing, markdown re-rendering, and workspace persistence."""

    def __init__(
        self,
        repository: Optional[WorkspaceRepository] = None,
        context_builder: Optional[ContextBuilder] = None,
        section_editor: Optional[SectionEditor] = None,
        renderer: Optional[MarkdownRenderer] = None
    ):
        self.repository = repository or WorkspaceRepository()
        self.context_builder = context_builder or ContextBuilder()
        self.section_editor = section_editor or SectionEditor()
        self.renderer = renderer or MarkdownRenderer()

    def edit_section(self, request: EditRequest) -> EditResult:
        """Edits a target section in a workspace document and persists updated document."""
        if not request or not request.workspace_id or not request.section_id:
            raise ValueError("EditRequest workspace_id and section_id cannot be empty.")

        workspace = self.repository.get(request.workspace_id)
        if not workspace or not workspace.document:
            raise KeyError(f"Workspace or document not found for ID '{request.workspace_id}'.")

        document = workspace.document

        # 1. Build Context
        context = self.context_builder.build_context(document, request.section_id)
        target_section: Section = context["current_section"]

        # 2. Invoke Section Editor
        new_content = self.section_editor.edit_section(
            context=context,
            operation=request.operation,
            instruction=request.instruction
        )

        # 3. Update Section in Document
        target_section.content = new_content

        # Update in document.sections
        for sec in document.sections:
            if sec.id == target_section.id:
                sec.content = new_content
                break

        # Also sync to BlogState blueprint if present
        if document.state and document.state.blueprint:
            for b_sec in document.state.blueprint.sections:
                if b_sec.id == target_section.id:
                    b_sec.generated_content = new_content
                    break

        # 4. Re-render full Markdown document
        blog_title = document.state.blueprint.title if (document.state and document.state.blueprint) else workspace.title
        rendered_markdown = self.renderer.render(sections=document.sections, title=blog_title)

        document.rendered_content = rendered_markdown
        document.updated_at = datetime.now(timezone.utc)
        workspace.updated_at = datetime.now(timezone.utc)

        # 5. Persist updated workspace
        self.repository.update(workspace)

        return EditResult(
            updated_section=target_section,
            rendered_markdown=rendered_markdown,
            updated_at=datetime.now(timezone.utc)
        )
