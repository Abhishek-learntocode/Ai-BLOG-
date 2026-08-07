"""
Centralized graph compilation module for LangGraph workflow.
Compiles StateGraph into executable CompiledStateGraph using checkpointer provider.
"""

from typing import Optional
from langgraph.graph import StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.checkpoint.base import BaseCheckpointSaver
from src.workflow.checkpointer import get_checkpointer
from src.workflow.builder import build_blog_graph
from src.workflow.nodes import (
    ResearchNode,
    PlanningNode,
    WritingNode,
    AssemblyNode,
    PersistenceNode,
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
    persistence_node: PersistenceNode,
    checkpointer: Optional[BaseCheckpointSaver] = None,
) -> CompiledStateGraph:
    """Convenience factory constructing and compiling full blog generation graph."""
    builder = build_blog_graph(
        research_node=research_node,
        planning_node=planning_node,
        writing_node=writing_node,
        assembly_node=assembly_node,
        persistence_node=persistence_node,
    )
    return compile_blog_graph(builder, checkpointer=checkpointer)
