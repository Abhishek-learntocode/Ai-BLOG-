from typing import Dict, Any, Optional
from langchain_core.prompts import ChatPromptTemplate
from src.editing.models.edit_request import EditOperation

SECTION_EDITOR_SYSTEM_PROMPT = """You are an expert technical blog editor and writer.
Your task is to edit a SINGLE section of a blog post according to the specified editing operation and instructions.

GUIDELINES:
1. Write ONLY the updated section content in Markdown syntax.
2. Maintain smooth narrative flow with the surrounding previous and next sections.
3. Keep or include proper section headers (`## Heading`) matching the section topic.
4. Do NOT include meta-commentary, introductory greetings, or notes outside the section text."""

SECTION_EDITOR_USER_PROMPT = """Edit the following blog section matching the operation and instructions:

BLOG TITLE: {blog_title}
TARGET AUDIENCE: {audience}
TONE: {tone}
LANGUAGE: {language}

EDIT OPERATION: {operation}
USER INSTRUCTION: {instruction}

=== PREVIOUS SECTION CONTEXT ===
{previous_context}

=== CURRENT SECTION TO EDIT ===
Heading: {current_heading}
Content:
{current_content}

=== NEXT SECTION CONTEXT ===
{next_context}
======================="""


class PromptBuilder:
    """PromptBuilder constructs system and user editing prompts for LLM section editing."""

    def build_prompt_template(self) -> ChatPromptTemplate:
        """Returns the base ChatPromptTemplate for section editing."""
        return ChatPromptTemplate.from_messages([
            ("system", SECTION_EDITOR_SYSTEM_PROMPT),
            ("user", SECTION_EDITOR_USER_PROMPT)
        ])

    def format_input(self, context: Dict[str, Any], operation: EditOperation, instruction: Optional[str] = None) -> Dict[str, str]:
        """Formats context parameters into variables required by prompt template."""
        current_sec = context["current_section"]
        prev_sec = context.get("previous_section")
        next_sec = context.get("next_section")

        op_str = operation.value if isinstance(operation, EditOperation) else str(operation)
        inst_str = instruction.strip() if instruction and instruction.strip() else "Improve section clarity, depth, and flow."

        prev_text = prev_sec.content.strip() if (prev_sec and prev_sec.content) else "No previous section."
        next_text = next_sec.content.strip() if (next_sec and next_sec.content) else "No next section."

        return {
            "blog_title": context.get("blog_title", "Blog Post"),
            "audience": context.get("audience", "Software Engineers"),
            "tone": context.get("tone", "Professional"),
            "language": context.get("language", "English"),
            "operation": op_str,
            "instruction": inst_str,
            "previous_context": prev_text,
            "current_heading": current_sec.title or "Section",
            "current_content": current_sec.content or "",
            "next_context": next_text
        }
