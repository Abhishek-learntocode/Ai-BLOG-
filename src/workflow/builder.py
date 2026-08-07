"""
LangGraph StateGraph builder module for AI Blog Agent.
Registers nodes and DAG edges defining workflow topology.
"""

from langgraph.graph import StateGraph, START, END
from src.state.blog_state import BlogState
from src.workflow.nodes.research_node import ResearchNode
from src.workflow.nodes.planning_node import PlanningNode
from src.workflow.nodes.writing_node import WritingNode
from src.workflow.nodes.assembly_node import AssemblyNode
from src.workflow.nodes.persistence_node import PersistenceNode


def build_blog_graph(
    research_node: ResearchNode,
    planning_node: PlanningNode,
    writing_node: WritingNode,
    assembly_node: AssemblyNode,
    persistence_node: PersistenceNode,
) -> StateGraph:
    """Constructs and returns uncompiled LangGraph StateGraph instance."""
    builder = StateGraph(BlogState)

    # Node registration
    builder.add_node("research", research_node)
    builder.add_node("planning", planning_node)
    builder.add_node("writing", writing_node)
    builder.add_node("assembly", assembly_node)
    builder.add_node("persistence", persistence_node)

    # Edge registration: START -> research -> planning -> writing -> assembly -> persistence -> END
    builder.add_edge(START, "research")
    builder.add_edge("research", "planning")
    builder.add_edge("planning", "writing")
    builder.add_edge("writing", "assembly")
    builder.add_edge("assembly", "persistence")
    builder.add_edge("persistence", END)

    return builder
