from typing import Optional
from src.state.blog_state import BlogState
from src.shared.models.blog_models import BlogBlueprint, SectionStatus
from src.shared.protocols import LLMClientProtocol
from src.planner.planner_prompt import planner_prompt
from src.workflow.blog_service import emit_progress


class BlogPlanner:
    """BlogPlanner component accepting BlogState and populating state.blueprint via LLMClientProtocol."""

    def __init__(self, llm: LLMClientProtocol):
        self.llm = llm
        self.structured_llm = self.llm.with_structured_output(BlogBlueprint)
        self.chain = planner_prompt | self.structured_llm

    def plan(self, state: BlogState) -> BlogState:
        """Generates BlogBlueprint using state.request and state.research_context, populating state.blueprint."""
        if not state or not state.query:
            raise ValueError("BlogState query cannot be empty.")

        emit_progress("Analyzing user requirements & research findings...", node="Planning")

        # Extract generation configuration preferences
        req = state.request
        config = req.config if (req and req.config) else None
        tone = config.tone if config else "Professional"
        target_audience = config.target_audience if config else "Software Engineers"
        word_count = config.word_count if config else 2000
        language = config.language if config else "English"
        fmt = config.format if config else "Markdown"

        research_summary = (
            state.research_context.format_summary()
            if state.research_context
            else "No research context provided."
        )

        emit_progress("Generating structured blog blueprint and section outline...", node="Planning")

        blueprint: BlogBlueprint = self.chain.invoke({
            "query": state.query.strip(),
            "tone": tone,
            "target_audience": target_audience,
            "word_count": word_count,
            "language": language,
            "format": fmt,
            "research_summary": research_summary
        })

        # Ensure audience field matches target audience request
        if target_audience:
            blueprint.audience = target_audience

        # Ensure section ids and PENDING status
        for idx, sec in enumerate(blueprint.sections, 1):
            if not sec.id:
                sec.id = f"section-{idx}"
            sec.status = SectionStatus.PENDING

        emit_progress(f"Blog outline created: '{blueprint.title}' with {len(blueprint.sections)} planned sections.", node="Planning")

        state.blueprint = blueprint
        return state
