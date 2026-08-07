from typing import Dict, Any, Optional
from src.shared.logging import get_logger
from src.shared.protocols import LLMClientProtocol
from src.editing.models.edit_request import EditOperation
from src.editing.services.prompt_builder import PromptBuilder

logger = get_logger(__name__)


class SectionEditor:
    """SectionEditor component performing section editing via LLMClientProtocol."""

    def __init__(self, llm: LLMClientProtocol, prompt_builder: Optional[PromptBuilder] = None):
        self.llm = llm
        self.prompt_builder = prompt_builder or PromptBuilder()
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
