import time
import datetime
from typing import Optional, Tuple, List, Dict, Any
from langgraph.graph import StateGraph, START, END
from langgraph.graph.state import CompiledStateGraph
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.base import BaseCheckpointSaver

from src.models.domain import BlogState
from src.services.research import ResearchService
from src.services.blog import BlogPlanner, BlogWriter, MarkdownAssembler, BlogValidator
import re
from src.config import Config
from src.logging_config import get_run_logger


def sanitize_slug(text: str) -> str:
    """Converts a string topic into a clean URL/filename slug."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text.strip("-")


# --- Thin Orchestration Nodes ---

class ResearchNode:
    """Thin orchestration node delegating to ResearchService."""

    def __init__(self, research_engine: ResearchService):
        self.research_engine = research_engine

    def __call__(self, state: BlogState) -> BlogState:
        run_log = get_run_logger(state.run_id, "generation")
        start_time = time.time()
        query = state.query or state.user_query or "Technology"
        run_log.info(f"research | START query='{query[:60]}'")

        try:
            context = self.research_engine.gather_research(
                query=query,
                workspace_id=state.workspace_id,
                max_results_per_provider=3
            )

            state.research_context = context
            for warning in (context.warnings or []):
                run_log.warning(f"research | {warning}")

            elapsed = round(time.time() - start_time, 2)
            result_count = len(context.results) if context and context.results else 0
            if context.warnings:
                run_log.info(f"research | COMPLETE results={result_count} warnings={len(context.warnings)} elapsed={elapsed}s")
            else:
                run_log.info(f"research | COMPLETE results={result_count} elapsed={elapsed}s")

            timeline = state.metadata.setdefault("execution_timeline", [])
            timeline.append({
                "node": "Research",
                "status": "Completed",
                "metrics": {"Execution Time": f"{elapsed}s"}
            })
        except Exception as exc:
            state.status = "failed"
            state.metadata["validation_issues"] = [f"Research failed: {exc}"]
            run_log.error(f"research | FAIL {exc}", exc_info=True)

        return state


class PlanningNode:
    """Thin orchestration node delegating to BlogPlanner."""

    def __init__(self, planner: BlogPlanner):
        self.planner = planner

    def __call__(self, state: BlogState) -> BlogState:
        run_log = get_run_logger(state.run_id, "generation")
        start_time = time.time()

        if state.status == "failed":
            return state

        run_log.info("planning | START")
        try:
            blueprint = self.planner.plan(state)
            state.blueprint = blueprint
            state.blog_plan = blueprint
            if getattr(self.planner, "last_attempt_count", 1) > 1:
                run_log.info(f"planning | RETRY attempts={self.planner.last_attempt_count}")
            elapsed = round(time.time() - start_time, 2)
            sec_count = len(blueprint.sections) if blueprint else 0
            run_log.info(f"planning | COMPLETE sections={sec_count} elapsed={elapsed}s")

            timeline = state.metadata.setdefault("execution_timeline", [])
            timeline.append({
                "node": "Planning",
                "status": "Completed",
                "metrics": {"Execution Time": f"{elapsed}s"}
            })
        except Exception as exc:
            state.status = "failed"
            state.metadata["validation_issues"] = [f"Planning failed: {exc}"]
            run_log.error(f"planning | FAIL {exc}", exc_info=True)

        return state


class WritingNode:
    """Thin orchestration node delegating to BlogWriter."""

    def __init__(self, writer: BlogWriter):
        self.writer = writer

    def __call__(self, state: BlogState) -> BlogState:
        run_log = get_run_logger(state.run_id, "generation")
        start_time = time.time()

        if state.status == "failed":
            return state

        run_log.info("writing | START")
        try:
            state = self.writer.write(state)
            elapsed = round(time.time() - start_time, 2)
            sec_count = len(state.generated_sections) if state.generated_sections else 0
            run_log.info(f"writing | COMPLETE sections_written={sec_count} elapsed={elapsed}s")

            timeline = state.metadata.setdefault("execution_timeline", [])
            timeline.append({
                "node": "Writing",
                "status": "Completed",
                "metrics": {"Execution Time": f"{elapsed}s"}
            })
        except Exception as exc:
            state.status = "failed"
            state.metadata["validation_issues"] = [f"Writing failed: {exc}"]
            run_log.error(f"writing | FAIL {exc}", exc_info=True)

        return state


class AssemblyNode:
    """Thin orchestration node delegating to MarkdownAssembler."""

    def __init__(self, assembler: MarkdownAssembler):
        self.assembler = assembler

    def __call__(self, state: BlogState) -> BlogState:
        run_log = get_run_logger(state.run_id, "generation")
        start_time = time.time()

        if state.status == "failed":
            return state

        run_log.info("assembly | START")
        try:
            self.assembler.assemble(state)
            elapsed = round(time.time() - start_time, 2)
            word_count = len(state.rendered_markdown.split()) if state.rendered_markdown else 0
            run_log.info(f"assembly | COMPLETE total_words={word_count} elapsed={elapsed}s")

            timeline = state.metadata.setdefault("execution_timeline", [])
            timeline.append({
                "node": "Assembly",
                "status": "Completed",
                "metrics": {"Execution Time": f"{elapsed}s"}
            })
        except Exception as exc:
            state.status = "failed"
            state.metadata["validation_issues"] = [f"Assembly failed: {exc}"]
            run_log.error(f"assembly | FAIL {exc}", exc_info=True)

        return state


class ValidationNode:
    """Thin orchestration node delegating to BlogValidator."""

    def __init__(self, validator: BlogValidator):
        self.validator = validator

    def __call__(self, state: BlogState) -> BlogState:
        run_log = get_run_logger(state.run_id, "generation")
        start_time = time.time()

        if state.status == "failed":
            run_log.warning("validation | SKIPPED (prior node failed)")
            run_log.warning("generation | END FAILED")
            return state

        run_log.info("validation | START")
        passed, issues, metrics = self.validator.validate(state)

        state.metadata["validation_passed"] = passed
        state.metadata["validation_issues"] = issues
        state.metadata["validation_metrics"] = metrics
        state.validation_result = metrics

        if passed:
            state.status = "ready"
            run_log.info(f"validation | PASSED total_words={metrics.get('Total Words', 0)}")
        else:
            state.status = "failed"
            run_log.warning(f"validation | FAILED issues={issues}")
            run_log.warning("generation | END FAILED")

        elapsed = round(time.time() - start_time, 2)
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Validation",
            "status": "Passed" if passed else "Failed",
            "metrics": {"Execution Time": f"{elapsed}s"}
        })

        return state


class PersistenceNode:
    """Orchestration node delegating blog persistence to BlogService on validation PASS."""

    def __init__(self, blog_service: Optional[Any] = None):
        self.blog_service = blog_service

    def __call__(self, state: BlogState) -> BlogState:
        run_log = get_run_logger(state.run_id, "generation")
        start_time = time.time()
        validation_passed = state.metadata.get("validation_passed", False)
        run_log.info(f"persistence | START validation_passed={validation_passed}")

        if state.status == "failed":
            run_log.warning("persistence | SKIPPED (prior node failed)")
            run_log.warning("generation | END FAILED")
            return state

        try:
            if validation_passed and state.rendered_markdown and self.blog_service and state.workspace_id:
                plan = state.blog_plan or state.blueprint
                title = plan.title if (plan and plan.title) else (state.user_query or "Untitled Blog")
                max_limit = plan.max_word_count if (plan and hasattr(plan, "max_word_count")) else 500
                min_limit = plan.min_word_count if (plan and hasattr(plan, "min_word_count")) else 0
                created_blog = self.blog_service.create_blog(
                    workspace_id=state.workspace_id,
                    title=title,
                    content=state.rendered_markdown,
                    sections=state.generated_sections,
                    min_word_count=min_limit,
                    max_word_count=max_limit,
                    status="completed"
                )
                state.blog_id = created_blog.blog_id
                state.status = "completed"
                run_log.info(f"persistence | COMPLETE blog_id={created_blog.blog_id}")
                run_log.info("generation | END SUCCESS")
            elif validation_passed:
                state.status = "completed"
                run_log.info("persistence | COMPLETE (no blog_service)")
                run_log.info("generation | END SUCCESS")
            else:
                state.status = "failed"
                run_log.warning("persistence | SKIPPED (validation failed)")
                run_log.warning("generation | END FAILED")
        except Exception as exc:
            state.status = "failed"
            state.metadata["validation_issues"] = [f"Persistence failed: {exc}"]
            run_log.error(f"persistence | FAIL {exc}", exc_info=True)
            run_log.warning("generation | END FAILED")

        elapsed = round(time.time() - start_time, 2)
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Persistence",
            "status": "Completed" if state.status == "completed" else "Failed",
            "metrics": {"Execution Time": f"{elapsed}s"}
        })

        return state


# --- Validation Routing ---

def route_after_validation(state: BlogState) -> str:
    """Routes to persistence if validation passed, or halts to END on validation failure (No Repair Node)."""
    passed = state.metadata.get("validation_passed", False)
    if passed:
        return "persistence"
    else:
        state.status = "failed"
        return END


# --- Graph Builder & Compiler ---

def build_blog_graph(
    research_node: ResearchNode,
    planning_node: PlanningNode,
    writing_node: WritingNode,
    assembly_node: AssemblyNode,
    validation_node: ValidationNode,
    persistence_node: PersistenceNode,
) -> StateGraph:
    """Constructs LangGraph StateGraph following exact generation architecture:
    START -> Research -> Planning -> Writing -> Assembly -> Validation -> PASS -> Persistence -> END
                                                                        -> FAIL -> END
    """
    builder = StateGraph(BlogState)

    builder.add_node("research", research_node)
    builder.add_node("planning", planning_node)
    builder.add_node("writing", writing_node)
    builder.add_node("assembly", assembly_node)
    builder.add_node("validation", validation_node)
    builder.add_node("persistence", persistence_node)

    builder.add_edge(START, "research")
    builder.add_edge("research", "planning")
    builder.add_edge("planning", "writing")
    builder.add_edge("writing", "assembly")
    builder.add_edge("assembly", "validation")

    builder.add_conditional_edges(
        "validation",
        route_after_validation,
        {
            "persistence": "persistence",
            END: END
        }
    )

    builder.add_edge("persistence", END)

    return builder


def create_blog_graph(
    research_node: ResearchNode,
    planning_node: PlanningNode,
    writing_node: WritingNode,
    assembly_node: AssemblyNode,
    validation_node: ValidationNode,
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
        persistence_node=persistence_node,
    )
    if checkpointer is not None:
        return builder.compile(checkpointer=checkpointer)
    return builder.compile()
