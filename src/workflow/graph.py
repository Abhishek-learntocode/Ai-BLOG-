"""
Centralized graph compilation module for LangGraph workflows.
Compiles StateGraph into executable CompiledStateGraph using checkpointer provider for generation and stateless builder for editing.
"""

from typing import Optional
from langgraph.graph import StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.checkpoint.base import BaseCheckpointSaver
from src.workflow.checkpointer import get_checkpointer
from src.workflow.builder import build_blog_graph
from src.workflow.editing_builder import build_editing_graph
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


def compile_blog_graph(
    builder: StateGraph,
    checkpointer: Optional[BaseCheckpointSaver] = None,
) -> CompiledStateGraph:
    """Compiles a StateGraph into an executable CompiledStateGraph instance."""
    chk = checkpointer if checkpointer is not None else get_checkpointer()
    return builder.compile(checkpointer=chk)


def create_blog_graph(
    research_node: ResearchNode,
    planning_node: PlanningNode,
    writing_node: WritingNode,
    assembly_node: AssemblyNode,
    validation_node: ValidationNode,
    repair_node: RepairNode,
    persistence_node: PersistenceNode,
    checkpointer: Optional[BaseCheckpointSaver] = None,
) -> CompiledStateGraph:
    """Convenience factory constructing and compiling full blog generation graph."""
    builder = build_blog_graph(
        research_node=research_node,
        planning_node=planning_node,
        writing_node=writing_node,
        assembly_node=assembly_node,
        validation_node=validation_node,
        repair_node=repair_node,
        persistence_node=persistence_node,
    )
    return compile_blog_graph(builder, checkpointer=checkpointer)


def create_editing_graph(
    load_context_node: LoadContextNode,
    generate_edit_node: GenerateEditNode,
    validate_edit_node: ValidateEditNode,
    preview_edit_node: PreviewEditNode,
) -> CompiledStateGraph:
    """Convenience factory constructing and compiling stateless section editing graph (no checkpointer required)."""
    builder = build_editing_graph(
        load_context_node=load_context_node,
        generate_edit_node=generate_edit_node,
        validate_edit_node=validate_edit_node,
        preview_edit_node=preview_edit_node,
    )
    return builder.compile()
