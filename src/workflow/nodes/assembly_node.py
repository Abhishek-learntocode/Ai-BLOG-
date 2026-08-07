"""
LangGraph orchestration node adapter for MarkdownAssembler business service.
"""

from src.state.blog_state import BlogState
from src.shared.protocols import MarkdownAssemblerProtocol


class AssemblyNode:
    """Thin orchestration node invoking MarkdownAssembler."""

    def __init__(self, assembler: MarkdownAssemblerProtocol):
        self.assembler = assembler

    def __call__(self, state: BlogState) -> BlogState:
        """Executes markdown assembly capability on BlogState."""
        rendered = self.assembler.assemble(state)
        state.rendered_markdown = rendered
        return state
