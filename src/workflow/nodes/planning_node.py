"""
LangGraph orchestration node adapter for BlogPlanner business service.
"""

from src.state.blog_state import BlogState
from src.shared.protocols import BlogPlannerProtocol


class PlanningNode:
    """Thin orchestration node invoking BlogPlanner."""

    def __init__(self, planner: BlogPlannerProtocol):
        self.planner = planner

    def __call__(self, state: BlogState) -> BlogState:
        """Executes planning capability on BlogState."""
        return self.planner.plan(state)
