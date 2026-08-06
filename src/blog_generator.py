import datetime
from pathlib import Path
from typing import Tuple, Optional
from src.config import Config
from src.blog_models import BlogBlueprint
from src.research.research_models import ResearchContext
from src.research.research_engine import ResearchEngine
from src.blog_planner import BlogPlanner
from src.blog_writer import BlogWriter


class BlogGenerator:
    """V4 BlogGenerator pipeline: Research Engine -> BlogPlanner -> BlogWriter."""

    def __init__(
        self,
        research_engine: Optional[ResearchEngine] = None,
        planner: Optional[BlogPlanner] = None,
        writer: Optional[BlogWriter] = None
    ):
        self.research_engine = research_engine or ResearchEngine()
        self.planner = planner or BlogPlanner()
        self.writer = writer or BlogWriter()

    def generate_blog(self, query: str) -> Tuple[ResearchContext, BlogBlueprint, str]:
        """Runs the V4 online research pipeline: Query -> ResearchEngine -> BlogPlanner -> BlogWriter -> Markdown."""
        if not query or not query.strip():
            raise ValueError("User query cannot be empty.")

        clean_query = query.strip()

        # Stage 1: Research Engine
        research_context: ResearchContext = self.research_engine.research(clean_query)

        # Stage 2: BlogPlanner
        blueprint: BlogBlueprint = self.planner.plan(clean_query, research_context)

        # Stage 3: BlogWriter
        markdown_content: str = self.writer.write(clean_query, blueprint, research_context)

        return research_context, blueprint, markdown_content

    def save_blog(self, query: str, content: str) -> Path:
        """Saves Markdown output to timestamped file in output/ directory."""
        Config.ensure_directories()

        slug = "".join([c if c.isalnum() else "_" for c in query.lower()]).strip("_")[:30]
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{slug}.md"
        filepath = Config.OUTPUT_DIR / filename

        filepath.write_text(content, encoding="utf-8")
        return filepath
