import logging
from typing import Optional
from langchain_ollama import ChatOllama
from src.config import Config
from src.state.blog_state import BlogState
from src.blog_models import SectionStatus
from src.prompts.section_writer_prompt import section_writer_prompt
from src.observability.collector import TraceCollector

logger = logging.getLogger(__name__)


class BlogWriter:
    """V9 BlogWriter instrumented with hierarchical Trace Operations."""

    def __init__(self, model_name: str = Config.MODEL_NAME, base_url: str = Config.OLLAMA_BASE_URL):
        self.llm = ChatOllama(
            model=model_name,
            base_url=base_url,
            temperature=0.7
        )
        self.chain = section_writer_prompt | self.llm

    def write(self, state: BlogState, collector: Optional[TraceCollector] = None) -> BlogState:
        """Iterates through every section in state.blueprint.sections and generates content with hierarchical tracing."""
        if not state or not state.blueprint:
            raise ValueError("BlogState and state.blueprint cannot be empty.")

        research_summary = (
            state.research_context.format_summary()
            if state.research_context
            else "No research context provided."
        )

        blueprint = state.blueprint

        if collector:
            with collector.operation("Blog Writer", stage="Writer", metadata={"total_sections": len(blueprint.sections)}) as writer_op:
                for sec in blueprint.sections:
                    sec.status = SectionStatus.WRITING
                    sec_op_name = f"Section: {sec.heading}"
                    
                    with collector.operation(sec_op_name, stage="Writer", component=sec.id, parent_id=writer_op.id) as sec_op:
                        try:
                            # 1. Sub-child Operation: Prompt Build
                            with collector.operation("Prompt Build", stage="Writer", parent_id=sec_op.id) as prompt_op:
                                key_points_str = "\n".join([f"- {kp}" for kp in sec.key_points])
                                prompt_inputs = {
                                    "blog_title": blueprint.title,
                                    "audience": blueprint.audience,
                                    "section_heading": sec.heading,
                                    "section_objective": sec.objective,
                                    "key_points": key_points_str,
                                    "research_summary": research_summary
                                }
                                prompt_op.metadata["key_points_count"] = len(sec.key_points)

                            # 2. Sub-child Operation: LLM Call
                            with collector.operation("LLM Call", stage="Writer", component="ChatOllama", parent_id=sec_op.id) as llm_op:
                                response = self.chain.invoke(prompt_inputs)
                                sec_text = response.content.strip()
                                word_cnt = len(sec_text.split())

                                llm_op.metadata.update({
                                    "model": Config.MODEL_NAME,
                                    "provider": "Ollama",
                                    "section_id": sec.id,
                                    "response_length": len(sec_text),
                                    "word_count": word_cnt
                                })

                            sec.generated_content = sec_text
                            sec.status = SectionStatus.COMPLETED
                            sec_op.metadata.update({
                                "section_id": sec.id,
                                "heading": sec.heading,
                                "word_count": word_cnt,
                                "status": "COMPLETED"
                            })

                        except Exception as exc:
                            logger.error(f"Failed to generate content for section '{sec.heading}': {exc}")
                            sec.status = SectionStatus.FAILED
                            sec_op.metadata.update({"status": "FAILED", "error": str(exc)})
        else:
            for sec in blueprint.sections:
                sec.status = SectionStatus.WRITING
                try:
                    key_points_str = "\n".join([f"- {kp}" for kp in sec.key_points])
                    response = self.chain.invoke({
                        "blog_title": blueprint.title,
                        "audience": blueprint.audience,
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
