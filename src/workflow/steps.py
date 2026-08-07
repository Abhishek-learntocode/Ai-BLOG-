"""
Framework-agnostic Workflow Step Definitions for AI Blog Agent.
Each step wraps a single business capability via Protocol interfaces.
"""

import datetime
from pathlib import Path
from src.config import Config
from src.state.blog_state import BlogState
from src.shared.utils import sanitize_slug
from src.shared.protocols import (
    ResearchEngineProtocol,
    BlogPlannerProtocol,
    BlogWriterProtocol,
    MarkdownAssemblerProtocol,
)


class ResearchStep:
    """Step executing initial research gathering."""

    def __init__(self, research_engine: ResearchEngineProtocol):
        self.research_engine = research_engine

    def execute(self, state: BlogState) -> BlogState:
        return self.research_engine.research(state)


class PlanningStep:
    """Step constructing blog blueprint and outline."""

    def __init__(self, planner: BlogPlannerProtocol):
        self.planner = planner

    def execute(self, state: BlogState) -> BlogState:
        return self.planner.plan(state)


class WritingStep:
    """Step writing section content based on blueprint."""

    def __init__(self, writer: BlogWriterProtocol):
        self.writer = writer

    def execute(self, state: BlogState) -> BlogState:
        return self.writer.write(state)


class AssemblyStep:
    """Step assembling finalized blog state into Markdown string."""

    def __init__(self, assembler: MarkdownAssemblerProtocol):
        self.assembler = assembler

    def execute(self, state: BlogState) -> str:
        return self.assembler.assemble(state)


class PersistenceStep:
    """Step saving generated Markdown output to disk."""

    def execute(self, query: str, content: str) -> Path:
        Config.ensure_directories()
        slug = sanitize_slug(query)[:30]
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{slug}.md"
        filepath = Config.OUTPUT_DIR / filename

        filepath.write_text(content, encoding="utf-8")
        return filepath
