import datetime
from pathlib import Path
from typing import Tuple
from src.config import Config
from src.blueprint import BlogBlueprint
from src.planner import BlogPlanner
from src.writer import BlogWriter


class BlogGenerator:
    """Task 4: Wires the V2 Linear Pipeline:
    
    Query -> BlogPlanner -> BlogBlueprint -> BlogWriter -> Markdown Blog
    """

    def __init__(self, planner: BlogPlanner = None, writer: BlogWriter = None):
        self.planner = planner or BlogPlanner()
        self.writer = writer or BlogWriter()

    def generate_blog(self, query: str) -> Tuple[BlogBlueprint, str]:
        """Runs the linear pipeline for the query and returns (blueprint, markdown_content)."""
        if not query or not query.strip():
            raise ValueError("User query cannot be empty.")

        # Stage 1: Planning
        blueprint = self.planner.plan(query.strip())

        # Stage 2: Writing
        markdown_content = self.writer.write(blueprint)

        return blueprint, markdown_content

    def save_blog(self, query: str, content: str) -> Path:
        """Saves generated blog content into output/ directory with timestamped filename."""
        Config.ensure_directories()

        slug = "".join([c if c.isalnum() else "_" for c in query.lower()]).strip("_")[:30]
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{slug}.md"
        filepath = Config.OUTPUT_DIR / filename

        filepath.write_text(content, encoding="utf-8")
        return filepath
