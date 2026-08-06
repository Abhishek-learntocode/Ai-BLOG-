import datetime
from pathlib import Path
from typing import Tuple, Optional
from src.config import Config
from src.state.blog_state import BlogState
from src.research.research_engine import ResearchEngine
from src.planner.blog_planner import BlogPlanner
from src.writer.blog_writer import BlogWriter
from src.assembler.markdown_assembler import MarkdownAssembler


class BlogGenerator:
    """V5 State-Driven BlogGenerator Pipeline:
    
    Initialize BlogState -> ResearchEngine -> BlogPlanner -> BlogWriter -> MarkdownAssembler
    """

    def __init__(
        self,
        research_engine: Optional[ResearchEngine] = None,
        planner: Optional[BlogPlanner] = None,
        writer: Optional[BlogWriter] = None,
        assembler: Optional[MarkdownAssembler] = None
    ):
        self.research_engine = research_engine or ResearchEngine()
        self.planner = planner or BlogPlanner()
        self.writer = writer or BlogWriter()
        self.assembler = assembler or MarkdownAssembler()

    def generate_blog(self, query: str) -> Tuple[BlogState, str]:
        """Runs the state-driven pipeline for query and returns (final_state, markdown_content)."""
        if not query or not query.strip():
            raise ValueError("User query cannot be empty.")

        clean_query = query.strip()

        # Step 1: Initialize BlogState
        state = BlogState(query=clean_query)

        # Step 2: Research Engine
        state = self.research_engine.research(state)

        # Step 3: BlogPlanner
        state = self.planner.plan(state)

        # Step 4: BlogWriter
        state = self.writer.write(state)

        # Step 5: MarkdownAssembler
        markdown_content = self.assembler.assemble(state)

        return state, markdown_content

    def save_blog(self, query: str, content: str) -> Path:
        """Saves Markdown output to timestamped file in output/ directory."""
        Config.ensure_directories()

        slug = "".join([c if c.isalnum() else "_" for c in query.lower()]).strip("_")[:30]
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{slug}.md"
        filepath = Config.OUTPUT_DIR / filename

        filepath.write_text(content, encoding="utf-8")
        return filepath
