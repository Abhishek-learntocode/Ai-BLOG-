"""
Infrastructure implementation of LLMClientProtocol wrapping LangChain ChatOllama.
Keeps Ollama SDK dependencies isolated within the infrastructure layer.
"""

from typing import Any, Optional
from langchain_core.runnables import Runnable
from langchain_ollama import ChatOllama
from src.config import Config


class OllamaClient(Runnable):
    """Infrastructure provider client wrapping ChatOllama."""

    def __init__(
        self,
        model_name: str = Config.MODEL_NAME,
        base_url: str = Config.OLLAMA_BASE_URL,
        temperature: float = 0.7,
    ):
        self._llm = ChatOllama(
            model=model_name,
            base_url=base_url,
            temperature=temperature,
        )

    def invoke(self, input: Any, config: Optional[Any] = None, **kwargs: Any) -> Any:
        """Executes completion or invocation via underlying ChatOllama model."""
        return self._llm.invoke(input, config=config, **kwargs)

    def with_structured_output(self, schema: Any, **kwargs: Any) -> Any:
        """Binds Pydantic structured output schema to underlying ChatOllama model."""
        return self._llm.with_structured_output(schema, **kwargs)
