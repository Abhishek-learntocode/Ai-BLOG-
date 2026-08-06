from typing import Optional
from langchain_ollama import ChatOllama
from src.config import Config
from src.blog_models import BlogBlueprint
from src.research.research_models import ResearchContext
from src.prompts.writer_prompt import writer_prompt


class BlogWriter:
    """BlogWriter component using LangChain ChatOllama to generate Markdown using BlogBlueprint and ResearchContext."""

    def __init__(self, model_name: str = Config.MODEL_NAME, base_url: str = Config.OLLAMA_BASE_URL):
        self.llm = ChatOllama(
            model=model_name,
            base_url=base_url,
            temperature=0.7
        )
        self.chain = writer_prompt | self.llm

    def write(self, query: str, blueprint: BlogBlueprint, research_context: Optional[ResearchContext] = None) -> str:
        """Generates full Markdown blog post based on query, blueprint, and research context."""
        if not isinstance(blueprint, BlogBlueprint):
            raise TypeError("BlogWriter expects a BlogBlueprint instance.")

        research_summary = research_context.format_summary() if research_context else "No research context provided."

        sections_formatted = []
        for idx, sec in enumerate(blueprint.sections, 1):
            key_points_str = "\n".join([f"    - {kp}" for kp in sec.key_points])
            sections_formatted.append(
                f"Section {idx}: {sec.heading}\n"
                f"  Objective: {sec.objective}\n"
                f"  Key Points to cover:\n{key_points_str}"
            )

        formatted_text = "\n\n".join(sections_formatted)

        response = self.chain.invoke({
            "query": query,
            "research_summary": research_summary,
            "title": blueprint.title,
            "audience": blueprint.audience,
            "estimated_read_time": blueprint.estimated_read_time,
            "sections_formatted": formatted_text
        })

        return response.content.strip()
