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
from src.observability.collector import TraceCollector
from src.observability.analyzers import ObservabilityAnalyzer
from src.observability.execution_report import ExecutionReport


class BlogService:
    """V9 BlogService with Hierarchical Trace Observability integration:
    
    Creates TraceCollector -> Executes Instrumented Pipeline -> Analyzes Trace -> Returns ExecutionReport
    """

    def __init__(
        self,
        research_engine: Optional[ResearchEngine] = None,
        planner: Optional[BlogPlanner] = None,
        writer: Optional[BlogWriter] = None,
        assembler: Optional[MarkdownAssembler] = None,
        analyzer: Optional[ObservabilityAnalyzer] = None
    ):
        self.research_engine = research_engine or ResearchEngine()
        self.planner = planner or BlogPlanner()
        self.writer = writer or BlogWriter()
        self.assembler = assembler or MarkdownAssembler()
        self.analyzer = analyzer or ObservabilityAnalyzer()

    def generate_blog(self, request: GenerateBlogRequest) -> GenerateBlogResponse:
        """Executes pipeline with operation tracing and returns GenerateBlogResponse with ExecutionReport."""
        if not request or not request.query or not request.query.strip():
            raise ValueError("GenerateBlogRequest query cannot be empty.")

        clean_query = request.query.strip()
        collector = TraceCollector()

        # Step 1: Initialize BlogState
        state = BlogState(query=clean_query)

        try:
            with collector.operation("Blog Generation Pipeline", stage="Orchestration", metadata={"query": clean_query}):
                # Step 2: Research Engine
                state = self.research_engine.research(state, collector=collector)

                # Step 3: BlogPlanner
                state = self.planner.plan(state, collector=collector)

                # Step 4: BlogWriter
                state = self.writer.write(state, collector=collector)

                # Step 5: MarkdownAssembler
                markdown_content = self.assembler.assemble(state, collector=collector)

            # Save backup file to output/
            self.save_blog_file(clean_query, markdown_content)

            # Finish collector trace
            collector.finish()

            # Analyze execution trace and produce ExecutionReport
            report: ExecutionReport = self.analyzer.analyze(collector, state=state, final_markdown=markdown_content)

            title = state.blueprint.title if state.blueprint else clean_query

            return GenerateBlogResponse(
                title=title,
                markdown=markdown_content,
                execution_report=report
            )

        except Exception as exc:
            collector.finish()
            raise exc

    def save_blog_file(self, query: str, content: str) -> Path:
        """Saves Markdown output to timestamped file in output/ directory."""
        Config.ensure_directories()

        slug = "".join([c if c.isalnum() else "_" for c in query.lower()]).strip("_")[:30]
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{slug}.md"
        filepath = Config.OUTPUT_DIR / filename

        filepath.write_text(content, encoding="utf-8")
        return filepath
