"""
Protocol defining standard LLM provider client interactions.
Allows switching providers (Ollama, OpenAI, Anthropic, Gemini, Azure) without domain logic changes.
"""

from typing import Protocol, Any, Dict, Optional, runtime_checkable


@runtime_checkable
class LLMClientProtocol(Protocol):
    """Core interface contract for LLM provider clients."""

    def invoke(self, input_data: Any, **kwargs: Any) -> Any:
        """Executes LLM completion or chain invocation."""
        ...

    def with_structured_output(self, schema: Any, **kwargs: Any) -> Any:
        """Binds structured output schema parsing to the LLM model."""
        ...

    def __or__(self, other: Any) -> Any:
        """Enables composition with LangChain LCEL prompt templates (prompt | llm)."""
        ...

    def __ror__(self, other: Any) -> Any:
        """Enables right-composition with LangChain LCEL prompt templates (prompt | llm)."""
        ...
