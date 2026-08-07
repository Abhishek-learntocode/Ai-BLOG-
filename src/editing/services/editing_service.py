from typing import Optional
from src.workspace.models import Section
from src.editing.models.edit_request import EditRequest
from src.editing.models.edit_result import EditResult
from src.shared.logging import get_logger
from src.shared.utils import utc_now
from src.shared.protocols import (
    WorkspaceRepositoryProtocol,
    ContextBuilderProtocol,
    SectionEditorProtocol,
    MarkdownRendererProtocol,
)

logger = get_logger(__name__)


class EditingService:
    """EditingService orchestrates section editing, markdown re-rendering, and workspace persistence."""

    def __init__(
        self,
        repository: WorkspaceRepositoryProtocol,
        context_builder: ContextBuilderProtocol,
        section_editor: SectionEditorProtocol,
        renderer: MarkdownRendererProtocol,
    ):
        self.repository = repository
        self.context_builder = context_builder
        self.section_editor = section_editor
        self.renderer = renderer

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
        document.updated_at = utc_now()
        workspace.updated_at = utc_now()

        # 5. Persist updated workspace
        self.repository.update(workspace)

        return EditResult(
            updated_section=target_section,
            rendered_markdown=rendered_markdown,
            updated_at=utc_now()
        )
