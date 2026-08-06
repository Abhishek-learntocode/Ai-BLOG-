from langchain_core.prompts import ChatPromptTemplate

PLANNER_SYSTEM_PROMPT = """You are an expert technical blog outline strategist and planner.
Your task is to analyze the user query and construct a well-structured blog execution plan (BlogBlueprint).
Generate dynamic, relevant sections appropriate for the topic."""

PLANNER_USER_PROMPT = """Create a detailed BlogBlueprint for the following topic/query:
{query}"""

planner_prompt = ChatPromptTemplate.from_messages([
    ("system", PLANNER_SYSTEM_PROMPT),
    ("user", PLANNER_USER_PROMPT)
])
