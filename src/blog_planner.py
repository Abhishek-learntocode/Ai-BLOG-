from typing import Optional
from langchain_ollama import ChatOllama
from src.config import Config
from src.blog_models import BlogBlueprint
from src.prompts.planner_prompt import planner_prompt


class BlogPlanner:
    """BlogPlanner component using LangChain and ChatOllama with structured output."""

    def __init__(self, model_name: str = Config.MODEL_NAME, base_url: str = Config.OLLAMA_BASE_URL):
        self.llm = ChatOllama(
            model=model_name,
            base_url=base_url,
            temperature=0.7
        )
        self.structured_llm = self.llm.with_structured_output(BlogBlueprint)
        self.chain = planner_prompt | self.structured_llm

    def plan(self, query: str) -> BlogBlueprint:
        """Generates a BlogBlueprint from the user query."""
        if not query or not query.strip():
            raise ValueError("Query for BlogPlanner cannot be empty.")

        blueprint: BlogBlueprint = self.chain.invoke({"query": query.strip()})
        return blueprint
