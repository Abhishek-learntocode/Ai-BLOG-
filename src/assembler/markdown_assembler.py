from src.state.blog_state import BlogState


class MarkdownAssembler:
    """MarkdownAssembler converts the final BlogState into a cohesive Markdown document.
    
    Per V5 Contract: Does NOT call the LLM and does NOT modify BlogState.
    """

    def assemble(self, state: BlogState) -> str:
        """Assembles generated section contents into final Markdown document."""
        if not state or not state.blueprint:
            raise ValueError("BlogState and state.blueprint cannot be empty.")

        blueprint = state.blueprint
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
