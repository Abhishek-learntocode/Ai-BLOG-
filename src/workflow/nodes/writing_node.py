"""
LangGraph orchestration node adapter for BlogWriter business service.
"""

from src.state.blog_state import BlogState
from src.shared.protocols import BlogWriterProtocol


class WritingNode:
    """Thin orchestration node invoking BlogWriter."""

    def __init__(self, writer: BlogWriterProtocol):
        self.writer = writer

    def __call__(self, state: BlogState) -> BlogState:
        """Executes writing capability on BlogState."""
        return self.writer.write(state)
