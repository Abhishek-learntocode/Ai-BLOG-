from typing import Optional, Dict, Any
from src.workspace.models import Document, Section


class ContextBuilder:
    """ContextBuilder gathers section editing context including target section, surrounding sections, and blog configuration."""

    def build_context(self, document: Document, section_id: str) -> Dict[str, Any]:
        """Extracts target section, previous section, next section, title, and blog config context."""
        if not document or not document.sections:
            raise ValueError("Document has no sections.")

        sorted_sections = sorted(document.sections, key=lambda s: s.order)
        target_idx = next((i for i, s in enumerate(sorted_sections) if s.id == section_id), -1)

        if target_idx == -1:
            raise ValueError(f"Section with ID '{section_id}' not found in document.")

        target_sec = sorted_sections[target_idx]
        prev_sec = sorted_sections[target_idx - 1] if target_idx > 0 else None
        next_sec = sorted_sections[target_idx + 1] if target_idx < len(sorted_sections) - 1 else None

        # Extract title and generation config from state if available
        blog_title = "Blog Document"
        tone = "Professional"
        audience = "Software Engineers"
        language = "English"

        if document.state:
            if document.state.blueprint and document.state.blueprint.title:
                blog_title = document.state.blueprint.title
            req = document.state.request
            if req and req.config:
                tone = req.config.tone
                audience = req.config.target_audience
                language = req.config.language

        return {
            "current_section": target_sec,
            "previous_section": prev_sec,
            "next_section": next_sec,
            "blog_title": blog_title,
            "tone": tone,
            "audience": audience,
            "language": language
        }
