from typing import Optional
from langchain_ollama import ChatOllama
from src.config import Config
from src.state.blog_state import BlogState
from src.blog_models import BlogBlueprint, SectionStatus
from src.prompts.planner_prompt import planner_prompt


class BlogPlanner:
    """V5 BlogPlanner component accepting BlogState and populating state.blueprint."""

    def __init__(self, model_name: str = Config.MODEL_NAME, base_url: str = Config.OLLAMA_BASE_URL):
        self.llm = ChatOllama(
            model=model_name,
            base_url=base_url,
            temperature=0.7
        )
        self.structured_llm = self.llm.with_structured_output(BlogBlueprint)
        self.chain = planner_prompt | self.structured_llm

    def plan(self, state: BlogState) -> BlogState:
        """Generates BlogBlueprint using state.request and state.research_context, populating state.blueprint."""
        if not state or not state.query:
            raise ValueError("BlogState query cannot be empty.")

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

        state.blueprint = blueprint
        return state
