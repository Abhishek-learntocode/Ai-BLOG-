import datetime
from pathlib import Path
from typing import Optional
from src.config import Config
from src.state.blog_state import BlogState
from src.research.research_engine import ResearchEngine
from src.planner.blog_planner import BlogPlanner
from src.writer.blog_writer import BlogWriter
from src.assembler.markdown_assembler import MarkdownAssembler
from src.api.schemas import GenerateBlogRequest, GenerateBlogResponse


class BlogService:
    """BlogService owns and executes the pipeline orchestration.
    
    Pipeline: Initialize BlogState -> ResearchEngine -> BlogPlanner -> BlogWriter -> MarkdownAssembler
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

    def generate_blog_state(self, request: GenerateBlogRequest) -> tuple[BlogState, str]:
        """Executes full blog generation pipeline and returns (BlogState, markdown_content)."""
        if not request or not request.query or not request.query.strip():
            raise ValueError("GenerateBlogRequest query cannot be empty.")

        clean_query = request.query.strip()

        # Step 1: Initialize BlogState
        state = BlogState(request=request)

        # Step 2: Research Engine
        state = self.research_engine.research(state)

        # Step 3: BlogPlanner
        state = self.planner.plan(state)

        # Step 4: BlogWriter
        state = self.writer.write(state)

        # Step 5: MarkdownAssembler
        markdown_content = self.assembler.assemble(state)

        # Save blog output file
        self.save_blog_file(clean_query, markdown_content)

        return state, markdown_content

    def generate_blog(self, request: GenerateBlogRequest) -> GenerateBlogResponse:
        """Executes full blog generation pipeline and returns GenerateBlogResponse."""
        state, markdown_content = self.generate_blog_state(request)
        clean_query = request.query.strip()
        title = state.blueprint.title if (state.blueprint and state.blueprint.title) else clean_query

        return GenerateBlogResponse(
            title=title,
            markdown=markdown_content
        )

    def save_blog_file(self, query: str, content: str) -> Path:
        """Saves Markdown output to timestamped file in output/ directory."""
        Config.ensure_directories()

        slug = "".join([c if c.isalnum() else "_" for c in query.lower()]).strip("_")[:30]
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{slug}.md"
        filepath = Config.OUTPUT_DIR / filename

        filepath.write_text(content, encoding="utf-8")
        return filepath
