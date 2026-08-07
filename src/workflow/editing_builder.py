"""
LangGraph StateGraph builder for isolated section editing workflow.
Registers editing nodes and conditional validation edges.
"""

from langgraph.graph import StateGraph, START, END
from src.workflow.editing_state import EditingState
from src.workflow.nodes.editing_nodes import (
    LoadContextNode,
    GenerateEditNode,
    ValidateEditNode,
    PreviewEditNode
)


def route_after_validation(state: EditingState) -> str:
    """Routes to preview if validation passed, or halts to END on validation failure."""
    return "preview" if state.validation_passed else END


def build_editing_graph(
    load_context_node: LoadContextNode,
    generate_edit_node: GenerateEditNode,
    validate_edit_node: ValidateEditNode,
    preview_edit_node: PreviewEditNode,
) -> StateGraph:
    """Constructs uncompiled LangGraph StateGraph instance for section editing workflow."""
    builder = StateGraph(EditingState)

    builder.add_node("load_context", load_context_node)
    builder.add_node("generate_edit", generate_edit_node)
    builder.add_node("validate_edit", validate_edit_node)
    builder.add_node("preview", preview_edit_node)

    # Edge registration: START -> load_context -> generate_edit -> validate_edit -> (conditional) -> preview -> END
    builder.add_edge(START, "load_context")
    builder.add_edge("load_context", "generate_edit")
    builder.add_edge("generate_edit", "validate_edit")

    builder.add_conditional_edges(
        "validate_edit",
        route_after_validation,
        {
            "preview": "preview",
            END: END
        }
    )

    builder.add_edge("preview", END)

    return builder
