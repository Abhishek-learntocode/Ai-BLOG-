"""
Blog Generation Workflow Engine.
Sequences workflow steps and manages execution transitions framework-agnostically.
"""

from typing import Tuple
from src.state.blog_state import BlogState
from src.api.schemas import GenerateBlogRequest
from src.workflow.steps import (
    ResearchStep,
    PlanningStep,
    WritingStep,
    AssemblyStep,
    PersistenceStep,
)


class BlogWorkflow:
    """BlogWorkflow manages execution order and state transitions for blog generation."""

    def __init__(
        self,
        research_step: ResearchStep,
        planning_step: PlanningStep,
        writing_step: WritingStep,
        assembly_step: AssemblyStep,
        persistence_step: PersistenceStep,
    ):
        self.research_step = research_step
        self.planning_step = planning_step
        self.writing_step = writing_step
        self.assembly_step = assembly_step
        self.persistence_step = persistence_step

    def run(self, request: GenerateBlogRequest) -> Tuple[BlogState, str]:
        """Executes full blog generation workflow sequence."""
        if not request or not request.query or not request.query.strip():
            raise ValueError("GenerateBlogRequest query cannot be empty.")

        clean_query = request.query.strip()

        # Step 1: Initialize BlogState
        state = BlogState(request=request)

        # Step 2: Research
        state = self.research_step.execute(state)

        # Step 3: Planning
        state = self.planning_step.execute(state)

        # Step 4: Writing
        state = self.writing_step.execute(state)

        # Step 5: Assembly
        markdown_content = self.assembly_step.execute(state)

        # Step 6: Persistence
        self.persistence_step.execute(clean_query, markdown_content)

        return state, markdown_content
