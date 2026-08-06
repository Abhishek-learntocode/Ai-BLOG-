from typing import Optional
from langchain_ollama import ChatOllama
from src.config import Config
from src.state.blog_state import BlogState
from src.blog_models import BlogBlueprint, SectionStatus
from src.prompts.planner_prompt import planner_prompt
from src.observability.collector import TraceCollector


class BlogPlanner:
    """V9 BlogPlanner instrumented with hierarchical Trace Operations."""

    def __init__(self, model_name: str = Config.MODEL_NAME, base_url: str = Config.OLLAMA_BASE_URL):
        self.llm = ChatOllama(
            model=model_name,
            base_url=base_url,
            temperature=0.7
        )
        self.structured_llm = self.llm.with_structured_output(BlogBlueprint)
        self.chain = planner_prompt | self.structured_llm

    def plan(self, state: BlogState, collector: Optional[TraceCollector] = None) -> BlogState:
        """Generates BlogBlueprint using state.query and state.research_context with fine-grained operation tracing."""
        if not state or not state.query:
            raise ValueError("BlogState query cannot be empty.")

        clean_query = state.query.strip()

        if collector:
            with collector.operation("Blog Planner", stage="Planner", metadata={"query": clean_query}) as planner_op:
                
                # 1. Child Operation: Prompt Build
                with collector.operation("Prompt Build", stage="Planner", parent_id=planner_op.id) as prompt_op:
                    research_summary = (
                        state.research_context.format_summary()
                        if state.research_context
                        else "No research context provided."
                    )
                    prompt_inputs = {
                        "query": clean_query,
                        "research_summary": research_summary
                    }
                    prompt_op.metadata["prompt_length"] = len(research_summary)

                # 2. Child Operation: LLM Call
                with collector.operation("LLM Call", stage="Planner", component="ChatOllama", parent_id=planner_op.id) as llm_op:
                    blueprint: BlogBlueprint = self.chain.invoke(prompt_inputs)
                    llm_op.metadata.update({
                        "model": Config.MODEL_NAME,
                        "provider": "Ollama",
                        "sections_count": len(blueprint.sections),
                        "prompt_length": len(research_summary)
                    })

                # 3. Child Operation: Output Parsing
                with collector.operation("Output Parsing", stage="Planner", parent_id=planner_op.id) as parse_op:
                    for idx, sec in enumerate(blueprint.sections, 1):
                        if not sec.id:
                            sec.id = f"section-{idx}"
                        sec.status = SectionStatus.PENDING
                    parse_op.metadata["parsed_sections"] = len(blueprint.sections)

                state.blueprint = blueprint
                planner_op.metadata.update({
                    "title": blueprint.title,
                    "sections_planned": len(blueprint.sections)
                })
        else:
            research_summary = (
                state.research_context.format_summary()
                if state.research_context
                else "No research context provided."
            )
            blueprint = self.chain.invoke({
                "query": clean_query,
                "research_summary": research_summary
            })
            for idx, sec in enumerate(blueprint.sections, 1):
                if not sec.id:
                    sec.id = f"section-{idx}"
                sec.status = SectionStatus.PENDING
            state.blueprint = blueprint

        return state
