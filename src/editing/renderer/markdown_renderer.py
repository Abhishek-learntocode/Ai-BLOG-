from typing import List, Optional
from src.workspace.models import Section


class MarkdownRenderer:
    """MarkdownRenderer assembles structured sections into a cohesive Markdown document."""

    def render(self, sections: List[Section], title: Optional[str] = None, metadata: Optional[dict] = None) -> str:
        """Renders list of Section objects into a full Markdown string."""
        if not sections:
            return f"# {title}\n" if title else ""

        # Sort sections by order
        sorted_sections = sorted(sections, key=lambda s: s.order)
        parts = []

        # Optional Title Header
        if title and not any(sec.content.strip().startswith(f"# {title}") for sec in sorted_sections):
            parts.append(f"# {title}\n")

        # Metadata Header if provided
        if metadata:
            meta_items = [f"- **{k.replace('_', ' ').title()}:** {v}" for k, v in metadata.items() if v]
            if meta_items:
                parts.append("## Metadata\n" + "\n".join(meta_items) + "\n\n---\n")

        for sec in sorted_sections:
            if sec.content and sec.content.strip():
                content_str = sec.content.strip()
                # Ensure heading formatting if title present but not in content
                if sec.title and not content_str.startswith("#"):
                    content_str = f"## {sec.title}\n\n{content_str}"
                parts.append(f"{content_str}\n\n---\n")

        return "\n".join(parts).strip()
