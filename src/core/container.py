"""
Composition Root Container for AI Blog Agent.
Centralizes object creation, infrastructure client resolution, and dependency injection across all application services and workflows.
"""

from typing import Optional

from src.shared.llm.ollama_client import OllamaClient
from src.workspace.repository import WorkspaceRepository
from src.research.research_engine import ResearchEngine
from src.planner.blog_planner import BlogPlanner
from src.writer.blog_writer import BlogWriter
from src.writer.markdown_assembler import MarkdownAssembler
from src.editing.services.context_builder import ContextBuilder
from src.editing.editor.section_editor import SectionEditor
from src.editing.renderer.markdown_renderer import MarkdownRenderer
from src.workflow.steps import (
    ResearchStep,
    PlanningStep,
    WritingStep,
    AssemblyStep,
    PersistenceStep,
)
from src.workflow.blog_workflow import BlogWorkflow
from src.workflow.blog_service import BlogService
from src.workspace.service import WorkspaceService
from src.editing.services.editing_service import EditingService


class Container:
    """Composition Root owning all singleton dependencies, workflow steps, and service wiring."""

    def __init__(self):
        # Infrastructure Providers
        self.llm_client = OllamaClient()
        self.workspace_repository = WorkspaceRepository()

        # Engine & Domain Component Primitives with Injected LLMClientProtocol
        self.research_engine = ResearchEngine()
        self.blog_planner = BlogPlanner(llm=self.llm_client)
        self.blog_writer = BlogWriter(llm=self.llm_client)
        self.markdown_assembler = MarkdownAssembler()

        # Editing Component Primitives
        self.context_builder = ContextBuilder()
        self.section_editor = SectionEditor(llm=self.llm_client)
        self.markdown_renderer = MarkdownRenderer()

        # Workflow Steps
        self.research_step = ResearchStep(research_engine=self.research_engine)
        self.planning_step = PlanningStep(planner=self.blog_planner)
        self.writing_step = WritingStep(writer=self.blog_writer)
        self.assembly_step = AssemblyStep(assembler=self.markdown_assembler)
        self.persistence_step = PersistenceStep()

        # Workflow Engine
        self.blog_workflow = BlogWorkflow(
            research_step=self.research_step,
            planning_step=self.planning_step,
            writing_step=self.writing_step,
            assembly_step=self.assembly_step,
            persistence_step=self.persistence_step,
        )

        # High-Level Application Services
        self.blog_service = BlogService(
            workflow=self.blog_workflow,
        )

        self.workspace_service = WorkspaceService(
            repository=self.workspace_repository,
            blog_service=self.blog_service,
        )

        self.editing_service = EditingService(
            repository=self.workspace_repository,
            context_builder=self.context_builder,
            section_editor=self.section_editor,
            renderer=self.markdown_renderer,
        )


_global_container: Optional[Container] = None


def get_container() -> Container:
    """Returns global singleton instance of the Composition Root container."""
    global _global_container
    if _global_container is None:
        _global_container = Container()
    return _global_container


def set_container(container: Container) -> None:
    """Allows overriding global container (e.g., for testing or mock injection)."""
    global _global_container
    _global_container = container
