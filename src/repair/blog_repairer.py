"""
V14.2 BlogRepairer component performing targeted single-iteration content repairs.
Fixes failing sections or under-length content without regenerating the entire blog.
"""

from src.state.blog_state import BlogState
from src.shared.models.blog_models import SectionStatus
from src.shared.protocols import LLMClientProtocol
from src.shared.logging import get_logger
from src.workflow.blog_service import emit_progress

logger = get_logger(__name__)


class BlogRepairer:
    """BlogRepairer component performing targeted repair on failing sections of BlogState."""

    def __init__(self, llm: LLMClientProtocol):
        self.llm = llm

    def repair(self, state: BlogState) -> BlogState:
        """Repairs incomplete or failing sections in state.blueprint."""
        if not state or not state.blueprint:
            return state

        issues = state.metadata.get("validation_issues", [])
        emit_progress(f"Initiating targeted repair for {len(issues)} validation issue(s)...", node="Repair")

        bp = state.blueprint
        total_sections = len(bp.sections) if bp.sections else 0
        repaired_count = 0

        for idx, sec in enumerate(bp.sections, 1):
            content = (sec.generated_content or "").strip()
            # If section content is empty, placeholder, or severely under word count (< 20 words)
            if not content or len(content.split()) < 20 or "todo" in content.lower() or "[insert" in content.lower():
                emit_progress(f"Repairing section {idx}/{total_sections}: '{sec.heading}'...", node="Repair")
                sec.status = SectionStatus.WRITING
                try:
                    prompt = (
                        f"Expand and complete the following blog section under heading '{sec.heading}'.\n"
                        f"Blog Title: {bp.title}\n"
                        f"Objective: {sec.objective}\n"
                        f"Target Audience: {bp.audience}\n"
                        f"Target Word Count: {sec.estimated_word_count} words\n\n"
                        "Provide comprehensive, high quality markdown content for this section."
                    )
                    response = self.llm.invoke(prompt)
                    sec.generated_content = str(response).strip()
                    sec.status = SectionStatus.COMPLETED
                    repaired_count += 1
                except Exception as exc:
                    logger.error(f"Failed to repair section '{sec.heading}': {exc}")
                    sec.status = SectionStatus.FAILED

        emit_progress(f"Targeted repair complete. Repaired {repaired_count} section(s). Re-assembling...", node="Repair")
        return state
