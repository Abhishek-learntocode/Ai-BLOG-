from typing import Optional
from src.state.blog_state import BlogState
from src.observability.collector import TraceCollector


class MarkdownAssembler:
    """V9 MarkdownAssembler instrumented with hierarchical Trace Operations."""

    def assemble(self, state: BlogState, collector: Optional[TraceCollector] = None) -> str:
        """Assembles generated section contents into final Markdown document with operation tracing."""
        if not state or not state.blueprint:
            raise ValueError("BlogState and state.blueprint cannot be empty.")

        blueprint = state.blueprint

        if collector:
            with collector.operation("Markdown Assembler", stage="Assembler", metadata={"title": blueprint.title}) as op:
                final_markdown = self._do_assemble(blueprint)
                op.metadata.update({
                    "markdown_length": len(final_markdown),
                    "word_count": len(final_markdown.split())
                })
                return final_markdown
        else:
            return self._do_assemble(blueprint)

    def _do_assemble(self, blueprint) -> str:
        parts = []
        # 1. Main Title
        parts.append(f"# {blueprint.title}\n")

        # 2. Metadata Block
        parts.append(
            "## Metadata\n"
            f"- **Target Audience:** {blueprint.audience}\n"
            f"- **Estimated Reading Time:** {blueprint.estimated_read_time}\n\n"
            "---\n"
        )

        # 3. Sections in planner-defined order
        for sec in blueprint.sections:
            if sec.generated_content:
                parts.append(f"{sec.generated_content}\n\n---\n")

        return "\n".join(parts).strip()
