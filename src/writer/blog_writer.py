from typing import Optional
from src.state.blog_state import BlogState
from src.shared.logging import get_logger
from src.shared.models.blog_models import SectionStatus
from src.shared.protocols import LLMClientProtocol
from src.writer.section_writer_prompt import section_writer_prompt
from src.workflow.blog_service import emit_progress

logger = get_logger(__name__)


class BlogWriter:
    """BlogWriter component generating content section-by-section via LLMClientProtocol."""

    def __init__(self, llm: LLMClientProtocol):
        self.llm = llm
        self.chain = section_writer_prompt | self.llm

    def write(self, state: BlogState) -> BlogState:
        """Iterates through every section in state.blueprint.sections and generates section content with live milestone reporting."""
        if not state or not state.blueprint:
            raise ValueError("BlogState and state.blueprint cannot be empty.")

        research_summary = (
            state.research_context.format_summary()
            if state.research_context
            else "No research context provided."
        )

        blueprint = state.blueprint
        req = state.request
        config = req.config if (req and req.config) else None
        tone = config.tone if config else "Professional"
        audience = (blueprint.audience if blueprint and blueprint.audience else None) or (config.target_audience if config else "Software Engineers")
        language = config.language if config else "English"
        total_sections = len(blueprint.sections)

        emit_progress(f"Preparing to draft {total_sections} sections for '{blueprint.title}'...", node="Writing")

        for idx, sec in enumerate(blueprint.sections, 1):
            sec.status = SectionStatus.WRITING
            emit_progress(f"Writing section {idx}/{total_sections}: '{sec.heading}'...", node="Writing")

            try:
                key_points_str = "\n".join([f"- {kp}" for kp in sec.key_points])

                response = self.chain.invoke({
                    "blog_title": blueprint.title,
                    "audience": audience,
                    "tone": tone,
                    "language": language,
                    "section_word_count": sec.estimated_word_count,
                    "section_heading": sec.heading,
                    "section_objective": sec.objective,
                    "key_points": key_points_str,
                    "research_summary": research_summary
                })

                sec.generated_content = response.content.strip()
                sec.status = SectionStatus.COMPLETED
                emit_progress(f"Section {idx}/{total_sections} ('{sec.heading}') completed.", node="Writing")

            except Exception as exc:
                logger.error(f"Failed to generate content for section '{sec.heading}': {exc}")
                sec.status = SectionStatus.FAILED

        emit_progress(f"All {total_sections} sections generated successfully!", node="Writing")

        return state
