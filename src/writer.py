from typing import Optional
from src.llm_client import LLMClient
from src.blueprint import BlogBlueprint


class BlogWriter:
    """Task 3: Writer component in the linear pipeline.
    
    Per ADR-003: Owns its own LLMClient instance for content generation requests.
    Receives BlogBlueprint and generates full Markdown blog content.
    """

    def __init__(self, llm_client: Optional[LLMClient] = None):
        self.llm_client = llm_client or LLMClient()

    def write(self, blueprint: BlogBlueprint) -> str:
        """Generates full Markdown blog post based on the provided BlogBlueprint."""
        if not isinstance(blueprint, BlogBlueprint):
            raise TypeError("BlogWriter expects a BlogBlueprint instance.")

        prompt = self._build_prompt(blueprint)
        blog_markdown = self.llm_client.generate(prompt)
        return blog_markdown.strip()

    def _build_prompt(self, blueprint: BlogBlueprint) -> str:
        sections_formatted = []
        for idx, sec in enumerate(blueprint.sections, 1):
            key_points_str = "\n".join([f"    - {kp}" for kp in sec.key_points])
            sections_formatted.append(
                f"Section {idx}: {sec.heading}\n"
                f"  Objective: {sec.objective}\n"
                f"  Key Points to cover:\n{key_points_str}"
            )

        sections_text = "\n\n".join(sections_formatted)

        return f"""You are a world-class technology blog writer and content creator.

Your goal is to expand the following Blog Blueprint into a comprehensive, engaging, publication-ready Markdown blog post.

=== BLOG BLUEPRINT ===
Title: {blueprint.title}
Target Audience: {blueprint.audience}
Estimated Reading Time: {blueprint.reading_time}

Outline & Sections to Cover:
{sections_text}
======================

GUIDELINES:
1. Write the blog post in full Markdown syntax.
2. Start with the main `# {blueprint.title}` header followed by an engaging introduction.
3. Include metadata at the top (e.g. Target Audience and Reading Time).
4. Use proper `##` subheadings corresponding to each section in the blueprint.
5. Ensure every key point listed in each section is thoroughly addressed.
6. Produce well-written, engaging content without meta-commentary or filler.

Generate the final Markdown blog post now:
"""
