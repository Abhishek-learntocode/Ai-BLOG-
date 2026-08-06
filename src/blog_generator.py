import datetime
from pathlib import Path
from typing import Tuple, Optional
from src.config import Config
from src.blog_models import BlogBlueprint
from src.blog_planner import BlogPlanner
from src.blog_writer import BlogWriter


class BlogGenerator:
    """BlogGenerator coordinates the pipeline execution using BlogPlanner and BlogWriter."""

    def __init__(self, planner: Optional[BlogPlanner] = None, writer: Optional[BlogWriter] = None):
        self.planner = planner or BlogPlanner()
        self.writer = writer or BlogWriter()

    def generate_blog(self, query: str) -> Tuple[BlogBlueprint, str]:
        """Runs the linear pipeline: Query -> BlogPlanner -> BlogBlueprint -> BlogWriter -> Markdown."""
        if not query or not query.strip():
            raise ValueError("User query cannot be empty.")

        clean_query = query.strip()

        # Step 1: Execute Planner
        blueprint: BlogBlueprint = self.planner.plan(clean_query)

        # Step 2: Execute Writer
        markdown_content: str = self.writer.write(clean_query, blueprint)

        return blueprint, markdown_content

    def save_blog(self, query: str, content: str) -> Path:
        """Saves Markdown output to timestamped file in output/ directory."""
        Config.ensure_directories()

        slug = "".join([c if c.isalnum() else "_" for c in query.lower()]).strip("_")[:30]
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{slug}.md"
        filepath = Config.OUTPUT_DIR / filename

        filepath.write_text(content, encoding="utf-8")
        return filepath
