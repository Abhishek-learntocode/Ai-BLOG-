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
from src.writer.section_editor import SectionEditor
from src.validation.blog_validator import BlogValidator
from src.repair.blog_repairer import BlogRepairer

from src.workflow.nodes import (
    ResearchNode,
    PlanningNode,
    WritingNode,
    AssemblyNode,
    ValidationNode,
    RepairNode,
    PersistenceNode,
)
from src.workflow.nodes.editing_nodes import (
    LoadContextNode,
    GenerateEditNode,
    ValidateEditNode,
    PreviewEditNode,
)
from src.workflow.graph import create_blog_graph, create_editing_graph
from src.workflow.blog_service import BlogService
from src.workspace.service import WorkspaceService


class Container:
    """Composition Root owning all singleton dependencies, workflow nodes, compiled graphs, and service wiring."""

    def __init__(self):
        # Infrastructure Providers
        self.llm_client = OllamaClient()
        self.workspace_repository = WorkspaceRepository()

        # Engine & Domain Component Primitives
        self.research_engine = ResearchEngine()
        self.blog_planner = BlogPlanner(llm=self.llm_client)
        self.blog_writer = BlogWriter(llm=self.llm_client)
        self.markdown_assembler = MarkdownAssembler()
        self.section_editor = SectionEditor(llm_client=self.llm_client)
        self.blog_validator = BlogValidator()
        self.blog_repairer = BlogRepairer(llm=self.llm_client)

        # Generation Graph Thin Orchestration Nodes
        self.research_node = ResearchNode(research_engine=self.research_engine)
        self.planning_node = PlanningNode(planner=self.blog_planner)
        self.writing_node = WritingNode(writer=self.blog_writer)
        self.assembly_node = AssemblyNode(assembler=self.markdown_assembler)
        self.validation_node = ValidationNode(validator=self.blog_validator)
        self.repair_node = RepairNode(repairer=self.blog_repairer)
        self.persistence_node = PersistenceNode()

        # Editing Graph Thin Orchestration Nodes
        self.load_context_node = LoadContextNode()
        self.generate_edit_node = GenerateEditNode(section_editor=self.section_editor)
        self.validate_edit_node = ValidateEditNode()
        self.preview_edit_node = PreviewEditNode()

        # Singleton Compiled LangGraph Execution Engines
        self.blog_graph = create_blog_graph(
            research_node=self.research_node,
            planning_node=self.planning_node,
            writing_node=self.writing_node,
            assembly_node=self.assembly_node,
            validation_node=self.validation_node,
            repair_node=self.repair_node,
            persistence_node=self.persistence_node,
        )

        self.editing_graph = create_editing_graph(
            load_context_node=self.load_context_node,
            generate_edit_node=self.generate_edit_node,
            validate_edit_node=self.validate_edit_node,
            preview_edit_node=self.preview_edit_node,
        )

        # High-Level Application Services
        self.blog_service = BlogService(
            graph=self.blog_graph,
        )

        self.workspace_service = WorkspaceService(
            repository=self.workspace_repository,
            blog_service=self.blog_service,
            editing_graph=self.editing_graph,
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
