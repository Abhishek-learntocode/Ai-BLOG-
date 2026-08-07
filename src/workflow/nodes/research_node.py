"""
LangGraph orchestration node adapter for ResearchEngine business service.
"""

from src.state.blog_state import BlogState
from src.shared.protocols import ResearchEngineProtocol


class ResearchNode:
    """Thin orchestration node invoking ResearchEngine."""

    def __init__(self, research_engine: ResearchEngineProtocol):
        self.research_engine = research_engine

    def __call__(self, state: BlogState) -> BlogState:
        """Executes research capability on BlogState."""
        return self.research_engine.research(state)
