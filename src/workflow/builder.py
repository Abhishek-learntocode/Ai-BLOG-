"""
LangGraph StateGraph builder module for AI Blog Agent.
Registers nodes, edges, conditional integrity routers, and single-iteration repair routing.
"""

from langgraph.graph import StateGraph, START, END
from src.state.blog_state import BlogState
from src.workflow.nodes.research_node import ResearchNode
from src.workflow.nodes.planning_node import PlanningNode
from src.workflow.nodes.writing_node import WritingNode
from src.workflow.nodes.assembly_node import AssemblyNode
from src.workflow.nodes.validation_node import ValidationNode
from src.workflow.nodes.repair_node import RepairNode
from src.workflow.nodes.persistence_node import PersistenceNode


def check_node_integrity(state: BlogState) -> bool:
    """Returns True if workflow integrity is healthy, False if an upstream node failed output verification."""
    return not state.metadata.get("integrity_failed", False)


def route_after_research(state: BlogState) -> str:
    """Routes to planning if Research integrity passed, else halts graph execution immediately."""
    return "planning" if check_node_integrity(state) else END


def route_after_planning(state: BlogState) -> str:
    """Routes to writing if Planning integrity passed, else halts graph execution immediately."""
    return "writing" if check_node_integrity(state) else END


def route_after_writing(state: BlogState) -> str:
    """Routes to assembly if Writing integrity passed, else halts graph execution immediately."""
    return "assembly" if check_node_integrity(state) else END


def route_after_assembly(state: BlogState) -> str:
    """Routes to validation if Assembly integrity passed, else halts graph execution immediately."""
    return "validation" if check_node_integrity(state) else END


def route_after_validation(state: BlogState) -> str:
    """Routes to persistence if validation passed/max repaired, or repair if failed (max 1 attempt)."""
    if not check_node_integrity(state):
        return END

    passed = state.metadata.get("validation_passed", True)
    repair_count = state.metadata.get("repair_count", 0)

    if not passed and repair_count < 1:
        return "repair"
    return "persistence"


def build_blog_graph(
    research_node: ResearchNode,
    planning_node: PlanningNode,
    writing_node: WritingNode,
    assembly_node: AssemblyNode,
    validation_node: ValidationNode,
    repair_node: RepairNode,
    persistence_node: PersistenceNode,
) -> StateGraph:
    """Constructs and returns uncompiled LangGraph StateGraph instance with Layer 1 integrity & Layer 2 repair routing."""
    builder = StateGraph(BlogState)

    # Node registration
    builder.add_node("research", research_node)
    builder.add_node("planning", planning_node)
    builder.add_node("writing", writing_node)
    builder.add_node("assembly", assembly_node)
    builder.add_node("validation", validation_node)
    builder.add_node("repair", repair_node)
    builder.add_node("persistence", persistence_node)

    # Layer 1 Workflow Integrity Edge Registration:
    # Immediately halts graph execution (routes to END) if any node integrity check fails!
    builder.add_edge(START, "research")

    builder.add_conditional_edges("research", route_after_research, {"planning": "planning", END: END})
    builder.add_conditional_edges("planning", route_after_planning, {"writing": "writing", END: END})
    builder.add_conditional_edges("writing", route_after_writing, {"assembly": "assembly", END: END})
    builder.add_conditional_edges("assembly", route_after_assembly, {"validation": "validation", END: END})

    # Layer 2 Content Validation & Repair Routing
    builder.add_conditional_edges("validation", route_after_validation, {"persistence": "persistence", "repair": "repair", END: END})

    # Repair loop: repair -> assembly (re-assemble repaired sections and re-validate)
    builder.add_edge("repair", "assembly")
    builder.add_edge("persistence", END)

    return builder
