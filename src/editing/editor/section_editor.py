import logging
from typing import Dict, Any, Optional
from langchain_ollama import ChatOllama
from src.config import Config
from src.editing.models.edit_request import EditOperation
from src.editing.services.prompt_builder import PromptBuilder

logger = logging.getLogger(__name__)


class SectionEditor:
    """SectionEditor component calling Ollama LLM to perform section editing."""

    def __init__(self, model_name: str = Config.MODEL_NAME, base_url: str = Config.OLLAMA_BASE_URL):
        self.llm = ChatOllama(
            model=model_name,
            base_url=base_url,
            temperature=0.7
        )
        self.prompt_builder = PromptBuilder()
        self.chain = self.prompt_builder.build_prompt_template() | self.llm

    def edit_section(self, context: Dict[str, Any], operation: EditOperation, instruction: Optional[str] = None) -> str:
        """Executes LLM section edit chain and returns updated section text content."""
        formatted_inputs = self.prompt_builder.format_input(context, operation, instruction)
        try:
            response = self.chain.invoke(formatted_inputs)
            return response.content.strip()
        except Exception as exc:
            logger.error(f"Error executing SectionEditor LLM chain: {exc}")
            raise exc
