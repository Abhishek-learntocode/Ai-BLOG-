from langchain_core.prompts import ChatPromptTemplate

WRITER_SYSTEM_PROMPT = """You are a world-class technology blog writer and content creator.
Your goal is to expand the provided Blog Blueprint into a comprehensive, engaging, publication-ready Markdown blog post.

GUIDELINES:
1. Write the blog post in full Markdown syntax.
2. Start with `# ` title header followed by an engaging introduction.
3. Include metadata (Target Audience and Estimated Reading Time) near the top.
4. Use proper `##` subheadings corresponding to each section in the blueprint.
5. Ensure every key point listed in each section is thoroughly addressed.
6. Produce well-written, engaging content without meta-commentary or filler."""

WRITER_USER_PROMPT = """Expand the following Blog Blueprint into a complete Markdown blog post.

Query Topic: {query}

=== BLOG BLUEPRINT ===
Title: {title}
Target Audience: {audience}
Estimated Reading Time: {estimated_read_time}

Sections:
{sections_formatted}
======================"""

writer_prompt = ChatPromptTemplate.from_messages([
    ("system", WRITER_SYSTEM_PROMPT),
    ("user", WRITER_USER_PROMPT)
])
