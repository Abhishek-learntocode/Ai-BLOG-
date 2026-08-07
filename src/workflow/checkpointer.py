"""
Checkpoint provider abstraction for LangGraph workflow checkpointers.
Enables seamless switching between MemorySaver, AsyncSqliteSaver, and PostgresSaver.
"""

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import MemorySaver


def get_checkpointer() -> BaseCheckpointSaver:
    """Factory function returning configured LangGraph checkpointer instance."""
    return MemorySaver()
