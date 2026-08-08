from typing import Optional, Any, Dict
from langchain_core.prompts import ChatPromptTemplate

SECTION_EDITOR_SYSTEM_PROMPT = """You are an expert technical blog editor.
Your task is to refine, rewrite, expand, shorten, or alter the tone of a single specific section of a blog post.

PREDEFINED EDIT OPERATIONS:
- IMPROVE: Enhance technical clarity, flow, and terminology.
- SHORTEN: Make concise while preserving key technical information.
- EXPAND: Provide deeper technical insights and detailed examples.
- REWRITE: Rephrase content from scratch with fresh phrasing.
- CHANGE_TONE: Adjust writing style to requested tone.

CRITICAL CONSTRAINTS:
1. Preserve markdown section heading (`##`).
2. Follow requested edit operation: {edit_operation}.
3. Custom Instruction: {custom_prompt}
4. HARD WORD LIMIT: The edited section must be compatible with the parent blog maximum word limit of {max_word_count} words.
5. Do NOT modify or include other sections. Return ONLY the replacement section content.
"""

SECTION_EDITOR_USER_PROMPT = """Edit the target section using surrounding context and user instructions:

PARENT BLOG TITLE: {document_title}
TARGET AUDIENCE: {target_audience}
TONE: {tone}
PARENT BLOG HARD MAX WORD LIMIT: {max_word_count} words

=== PREVIOUS SECTION CONTEXT ===
{prev_section_content}

=== TARGET SECTION TO EDIT ({current_section_title}) ===
{current_section_content}

=== NEXT SECTION CONTEXT ===
{next_section_content}

EDIT OPERATION: {edit_operation}
CUSTOM USER INSTRUCTION: {custom_prompt}
"""

section_editor_prompt = ChatPromptTemplate.from_messages([
    ("system", SECTION_EDITOR_SYSTEM_PROMPT),
    ("user", SECTION_EDITOR_USER_PROMPT)
])


def format_editor_inputs(
    current_section_title: str,
    current_section_content: str,
    edit_operation: str = "IMPROVE",
    custom_prompt: Optional[str] = None,
    prev_section_content: Optional[str] = None,
    next_section_content: Optional[str] = None,
    document_title: str = "Untitled Blog",
    target_audience: str = "Software Engineers",
    tone: str = "Professional",
    max_word_count: int = 500
) -> Dict[str, Any]:
    """Helper formatting input dictionary for editor prompt template."""
    return {
        "current_section_title": current_section_title,
        "current_section_content": current_section_content,
        "edit_operation": edit_operation.upper() if edit_operation else "IMPROVE",
        "custom_prompt": custom_prompt.strip() if custom_prompt and custom_prompt.strip() else "None provided.",
        "prev_section_content": prev_section_content or "No previous section.",
        "next_section_content": next_section_content or "No next section.",
        "document_title": document_title,
        "target_audience": target_audience,
        "tone": tone,
        "max_word_count": max_word_count
    }
