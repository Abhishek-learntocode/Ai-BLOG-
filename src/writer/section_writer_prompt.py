from langchain_core.prompts import ChatPromptTemplate

SECTION_WRITER_SYSTEM_PROMPT = """You are a world-class technology blog writer.
Your goal is to write a single, highly detailed, engaging blog section in Markdown syntax based on the provided section objectives, key points, blog blueprint title, and research context.

GUIDELINES:
1. Write ONLY the content for the specified section.
2. Start with the section heading using proper `##` Markdown header formatting.
3. Address every key point listed for this section thoroughly.
4. Synthesize relevant facts and insights from the Research Context.
5. Do NOT include meta-commentary, introductory greetings, or conclusions outside this section scope."""

SECTION_WRITER_USER_PROMPT = """Write the following blog section matching the specified configuration:

BLOG TITLE: {blog_title}
TARGET AUDIENCE: {audience}
TONE: {tone}
LANGUAGE: {language}
ESTIMATED SECTION WORD COUNT: {section_word_count}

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
