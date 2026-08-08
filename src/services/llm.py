import os
import logging
from typing import Any, Optional, Type
from pydantic import BaseModel
from langchain_ollama import ChatOllama
from src.config import Config

logger = logging.getLogger(__name__)


class LLMExecutionError(Exception):
    """Raised when an underlying LLM execution or network call fails."""
    pass


class LLMService:
    """LLM Service boundary wrapping model initialization, execution, and structured output parsing."""

    def __init__(
        self,
        model_name: Optional[str] = None,
        base_url: Optional[str] = None,
        temperature: float = 0.7,
        llm: Optional[Any] = None
    ):
        self.model_name = model_name or Config.OLLAMA_MODEL
        self.base_url = base_url or Config.OLLAMA_BASE_URL
        self.temperature = temperature

        if llm:
            self._llm = llm
        else:
            self._llm = ChatOllama(
                model=self.model_name,
                base_url=self.base_url,
                temperature=self.temperature,
                timeout=float(os.getenv("OLLAMA_TIMEOUT", str(Config.TIMEOUT)))
            )

    @property
    def llm(self) -> Any:
        return self._llm

    def invoke(self, prompt_value: Any, **kwargs) -> Any:
        """Invokes underlying LLM model with prompt value, wrapping low-level errors in LLMExecutionError."""
        try:
            return self._llm.invoke(prompt_value, **kwargs)
        except Exception as exc:
            logger.error(f"LLM execution error: {exc}")
            raise LLMExecutionError(f"LLM invocation failed: {exc}") from exc

    def with_structured_output(self, schema: Type[BaseModel], **kwargs) -> Any:
        """Wraps LLM instance with structured JSON output parser matching Pydantic schema."""
        try:
            if hasattr(self._llm, "with_structured_output"):
                return self._llm.with_structured_output(schema, **kwargs)
            return self._llm
        except Exception as exc:
            logger.error(f"Error configuring structured output for schema {schema.__name__}: {exc}")
            raise LLMExecutionError(f"Failed to configure structured output: {exc}") from exc

    def __or__(self, other):
        """Supports pipe operator | for langchain chain compositions."""
        return self._llm | other

    def __ror__(self, other):
        """Supports right pipe operator | for langchain chain compositions."""
        return other | self._llm


# Alias for backward compatibility
OllamaClient = LLMService
