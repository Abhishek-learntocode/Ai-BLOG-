import json
import re
from typing import Optional
from src.llm_client import LLMClient
from src.blueprint import BlogBlueprint


class BlogPlanner:
    """Task 2: Planner component in the linear pipeline.
    
    Per ADR-003: Owns its own LLMClient instance for planning requests.
    Per ADR-002: Returns a dynamic BlogBlueprint.
    """

    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client or LLMClient()

    def plan(self, query: str) -> BlogBlueprint:
        """Generates a structured BlogBlueprint for the given user query."""
        if not query or not query.strip():
            raise ValueError("Query for BlogPlanner cannot be empty.")

        prompt = self._build_prompt(query.strip())
        raw_response = self.llm_client.generate(prompt)
        blueprint_data = self._parse_json(raw_response)
        
        return BlogBlueprint.from_dict(blueprint_data)

    def _build_prompt(self, query: str) -> str:
        return f"""You are an expert technical blog outline strategist and planner.

Your task is to create a structured blog blueprint/plan for the following query:
"{query}"

Return ONLY a valid JSON object matching the exact format below, with no markdown code blocks, preamble, or commentary outside the JSON:

{{
  "title": "Catchy and informative blog title",
  "audience": "Target audience description",
  "reading_time": "Estimated reading time (e.g. 5 min read)",
  "sections": [
    {{
      "heading": "Section Heading 1",
      "objective": "Detailed objective of what this section explains",
      "key_points": [
        "Key point 1",
        "Key point 2"
      ]
    }}
  ]
}}

Generate dynamic sections appropriate for the query topic. Return strictly valid JSON.
"""

    def _parse_json(self, raw_text: str) -> dict:
        """Extracts and parses JSON object from LLM response string."""
        text = raw_text.strip()
        
        # Remove backtick code fences if present
        if "```" in text:
            match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
            if match:
                text = match.group(1)
            else:
                text = re.sub(r"```(?:json)?", "", text)
                text = text.replace("```", "").strip()

        # Find first '{' and last '}'
        start = text.find("{")
        end = text.rfind("}")
        if start != -1 and end != -1 and end > start:
            text = text[start:end+1]

        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"BlogPlanner failed to parse valid JSON from LLM response:\n{raw_text}"
            ) from exc
