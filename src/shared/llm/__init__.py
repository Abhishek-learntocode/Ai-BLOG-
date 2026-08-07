"""
Shared LLM Provider Abstractions and Infrastructure Clients.
"""

from src.shared.llm.protocol import LLMClientProtocol
from src.shared.llm.ollama_client import OllamaClient

__all__ = ["LLMClientProtocol", "OllamaClient"]
