from langchain_core.prompts import ChatPromptTemplate

PLANNER_SYSTEM_PROMPT = """You are an expert technical blog outline strategist and planner.
Your task is to analyze the user query and the provided research context to construct a well-structured blog execution plan (BlogBlueprint).
Incorporate key insights, findings, and concepts from the research context into the outline sections."""

PLANNER_USER_PROMPT = """Create a detailed BlogBlueprint for the following query and research context, taking into account the generation preferences:

QUERY: {query}
TONE: {tone}
TARGET AUDIENCE: {target_audience}
TARGET WORD COUNT: {word_count}
LANGUAGE: {language}
FORMAT: {format}

=== RESEARCH CONTEXT ===
{research_summary}
======================="""

planner_prompt = ChatPromptTemplate.from_messages([
    ("system", PLANNER_SYSTEM_PROMPT),
    ("user", PLANNER_USER_PROMPT)
])
