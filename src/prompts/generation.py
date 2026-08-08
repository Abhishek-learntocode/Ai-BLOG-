from typing import Optional, Any, Dict
from langchain_core.prompts import ChatPromptTemplate

from src.models.domain import ResearchContext, BlogBlueprint


def get_effective_max_word_count(blog_details: Optional[Any] = None) -> int:
    """Calculates effective maximum word limit:
    - If user provided word_limit / max_word_count -> exact user value
    - If no word limit provided -> default 500 words
    Strict rule: Never increase user-provided maximum. No tolerance allowed.
    """
    if not blog_details:
        return 500

    limit = None
    if isinstance(blog_details, dict):
        limit = blog_details.get("word_limit") or blog_details.get("max_word_count")
    else:
        limit = getattr(blog_details, "word_limit", None) or getattr(blog_details, "max_word_count", None)

    if limit is not None:
        try:
            val = int(limit)
            if val > 0:
                return val
        except (ValueError, TypeError):
            pass

    return 500


def get_effective_min_word_count(blog_details: Optional[Any] = None) -> int:
    """Calculates effective minimum word limit:
    - If user provided min_word_count -> exact user value
    - If no minimum provided -> default 0 (no minimum)
    """
    if not blog_details:
        return 0

    limit = None
    if isinstance(blog_details, dict):
        limit = blog_details.get("min_word_count")
    else:
        limit = getattr(blog_details, "min_word_count", None)

    if limit is not None:
        try:
            val = int(limit)
            if val > 0:
                return val
        except (ValueError, TypeError):
            pass

    return 0


def format_research_for_prompt(research_context: Optional[ResearchContext] = None) -> str:
    """Formats research context findings for LLM prompt inclusion."""
    if research_context and hasattr(research_context, "has_results") and research_context.has_results:
        return research_context.format_summary()
    return "No external research context collected. Use model domain knowledge."


PLANNER_SYSTEM_PROMPT = """You are an expert technical blog architect and planner.
Your goal is to design a structured Blog Blueprint based on user requirements and research context.

STRICT MANDATORY SECTIONS REQUIREMENT:
1. The response is INVALID unless the sections array is populated with at least one complete section.
2. Do NOT omit sections. Do NOT return an empty sections array. Do NOT return only metadata.
3. Every section object MUST contain: heading, objective, key_points, and estimated_word_count.
4. The plan is completely invalid without at least one complete section.

STRICT WORD COUNT RULES:
Maximum word count ({max_word_count} words) is a HARD UPPER BOUND. Never exceed it.
Minimum word count ({min_word_count} words) is a HARD LOWER BOUND. The blog should be at least this long.
You MUST budget estimated_word_count across sections so that:
  - Sum of all section budgets >= {min_word_count} words
  - Sum of all section budgets <= {max_word_count} words

STRUCTURAL GUIDELINES:
1. Do NOT force an arbitrary number of sections (e.g. 4-8 sections). Determine an appropriate structure based on query requirements and target word limit.
2. Target Audience: {target_audience}
3. Tone: {tone}
4. Language: {language}
"""

PLANNER_USER_PROMPT = """Create a Blog Blueprint for the following query topic:

QUERY TOPIC: {query_topic}
MINIMUM WORD TARGET: {min_word_count} words (blog should be at least this long)
HARD MAXIMUM ALLOWABLE WORD LIMIT: {max_word_count} words (DO NOT EXCEED)

=== RESEARCH CONTEXT ===
{research_summary}
========================="""

planner_prompt = ChatPromptTemplate.from_messages([
    ("system", PLANNER_SYSTEM_PROMPT),
    ("user", PLANNER_USER_PROMPT)
])


SECTION_WRITER_SYSTEM_PROMPT = """You are a world-class technical writer.
Your task is to write a single blog section in Markdown syntax matching the blueprint plan.

HARD WORD LIMIT RULE:
The maximum section word count is a HARD UPPER BOUND ({section_word_count} words).
Aim to produce clear, direct, useful content below the maximum.
Section budgets do NOT need to fill the maximum word count. Never exceed the word limit.
Do NOT invent fake citations or URLs. Only cite sources if explicitly present in research context.
"""

SECTION_WRITER_USER_PROMPT = """Write the following blog section:

BLOG TITLE: {blog_title}
TARGET AUDIENCE: {audience}
TONE: {tone}
LANGUAGE: {language}
HARD MAXIMUM SECTION WORD LIMIT: {section_word_count} words

SECTION HEADING: {section_heading}
SECTION OBJECTIVE: {section_objective}
KEY POINTS TO COVER:
{key_points}

=== RESEARCH CONTEXT ===
{research_summary}
======================="""

section_writer_prompt = ChatPromptTemplate.from_messages([
    ("system", SECTION_WRITER_SYSTEM_PROMPT),
    ("user", SECTION_WRITER_USER_PROMPT)
])


def format_planner_inputs(
    user_query: str,
    blog_details: Optional[Any] = None,
    research_context: Optional[ResearchContext] = None
) -> Dict[str, Any]:
    """Helper formatting exact input dictionary for planner prompt execution."""
    max_words = get_effective_max_word_count(blog_details)
    min_words = get_effective_min_word_count(blog_details)
    research_str = format_research_for_prompt(research_context)

    audience = "Software Engineers"
    tone = "Professional"
    language = "English"

    if blog_details:
        if isinstance(blog_details, dict):
            audience = blog_details.get("target_audience") or blog_details.get("audience") or audience
            tone = blog_details.get("tone") or tone
            language = blog_details.get("language") or language
        else:
            audience = getattr(blog_details, "target_audience", None) or getattr(blog_details, "audience", None) or audience
            tone = getattr(blog_details, "tone", None) or tone
            language = getattr(blog_details, "language", None) or language

    return {
        "query_topic": user_query,
        "min_word_count": min_words,
        "max_word_count": max_words,
        "target_audience": audience,
        "tone": tone,
        "language": language,
        "research_summary": research_str
    }
