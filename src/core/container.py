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
from src.workflow.nodes import (
    ResearchNode,
    PlanningNode,
    WritingNode,
    AssemblyNode,
    PersistenceNode,
)
from src.workflow.graph import create_blog_graph
from src.workflow.blog_service import BlogService
from src.workspace.service import WorkspaceService
from src.editing.services.editing_service import EditingService


class Container:
    """Composition Root owning all singleton dependencies, workflow nodes, compiled graph, and service wiring."""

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

        # LangGraph Thin Orchestration Nodes
        self.research_node = ResearchNode(research_engine=self.research_engine)
        self.planning_node = PlanningNode(planner=self.blog_planner)
        self.writing_node = WritingNode(writer=self.blog_writer)
        self.assembly_node = AssemblyNode(assembler=self.markdown_assembler)
        self.persistence_node = PersistenceNode()

        # Singleton Compiled LangGraph StateGraph Execution Engine
        self.blog_graph = create_blog_graph(
            research_node=self.research_node,
            planning_node=self.planning_node,
            writing_node=self.writing_node,
            assembly_node=self.assembly_node,
            persistence_node=self.persistence_node,
        )

        # High-Level Application Services
        self.blog_service = BlogService(
            graph=self.blog_graph,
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
