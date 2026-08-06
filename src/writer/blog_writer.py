import logging
from typing import Optional
from langchain_ollama import ChatOllama
from src.config import Config
from src.state.blog_state import BlogState
from src.blog_models import SectionStatus
from src.prompts.section_writer_prompt import section_writer_prompt

logger = logging.getLogger(__name__)


class BlogWriter:
    """V5 BlogWriter component iterating over state.blueprint.sections to generate content section-by-section."""

    def __init__(self, model_name: str = Config.MODEL_NAME, base_url: str = Config.OLLAMA_BASE_URL):
        self.llm = ChatOllama(
            model=model_name,
            base_url=base_url,
            temperature=0.7
        )
        self.chain = section_writer_prompt | self.llm

    def write(self, state: BlogState) -> BlogState:
        """Iterates through every section in state.blueprint.sections and generates section content."""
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

        for sec in blueprint.sections:
            sec.status = SectionStatus.WRITING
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
            except Exception as exc:
                logger.error(f"Failed to generate content for section '{sec.heading}': {exc}")
                sec.status = SectionStatus.FAILED

        return state
