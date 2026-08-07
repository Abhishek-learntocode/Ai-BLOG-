"""
LangGraph orchestration node adapter for BlogPlanner business service.
Records execution timeline input/output metadata with granular time, token, and cost metrics, enforcing Workflow Integrity Layer 1.
"""

import time
from src.state.blog_state import BlogState
from src.shared.protocols import BlogPlannerProtocol


class PlanningNode:
    """Thin orchestration node invoking BlogPlanner."""

    def __init__(self, planner: BlogPlannerProtocol):
        self.planner = planner

    def __call__(self, state: BlogState) -> BlogState:
        """Executes planning capability on BlogState, verifies workflow integrity, and records execution summary."""
        start_time = time.time()

        # 1. Capture input parameters
        ctx = state.research_context
        research_excerpt = (
            ctx.format_summary()[:150] + "..."
            if (ctx and ctx.results)
            else "Standard prompt topic context."
        )

        input_summary = {
            "Research Summary": research_excerpt
        }

        # 2. Invoke business service
        try:
            state = self.planner.plan(state)
        except Exception as exc:
            state.metadata["integrity_failed"] = True
            state.metadata["node_error"] = {
                "failed_node": "Planning",
                "reason": f"Blog planner exception: {str(exc)}",
                "expected": "Structured blueprint with 1+ planned sections",
                "received": "Exception during blueprint planning",
                "suggested_action": "Retry generation with a more descriptive topic"
            }

        elapsed_seconds = round(time.time() - start_time, 2)

        # 3. Capture output metadata & Layer 1 Workflow Integrity Check
        bp = state.blueprint
        section_count = len(bp.sections) if (bp and bp.sections) else 0
        section_titles = [sec.heading for sec in bp.sections] if (bp and bp.sections) else []
        total_est_words = sum(sec.estimated_word_count for sec in bp.sections) if (bp and bp.sections) else 0
        avg_words = total_est_words // max(section_count, 1)
        est_tokens = max(total_est_words // 3, 500)

        # Layer 1 Workflow Integrity Verification: Blueprint created with 1+ planned sections
        integrity_passed = bp is not None and section_count > 0 and not state.metadata.get("integrity_failed", False)
        if not integrity_passed:
            state.metadata["integrity_failed"] = True
            if "node_error" not in state.metadata:
                state.metadata["node_error"] = {
                    "failed_node": "Planning",
                    "reason": "Blog planner produced an empty outline blueprint.",
                    "expected": "Structured outline with 1+ planned sections",
                    "received": "0 planned sections",
                    "suggested_action": "Retry generation with a more descriptive topic"
                }

        output_summary = {
            "Generated Blog Outline": f"'{bp.title if bp else state.query}' ({section_count} planned sections)",
            "Section Titles": section_titles,
            "Estimated Word Distribution": f"Total: ~{total_est_words} words (~{avg_words} words/section)",
            "Integrity Status": "PASSED" if integrity_passed else "FAILED"
        }

        metrics = {
            "Execution Time": f"{elapsed_seconds}s",
            "Estimated Tokens": f"~{est_tokens} tokens",
            "Estimated Cost": "$0.00 (Local LLM - Ollama)"
        }

        # 4. Record to execution_timeline in state.metadata
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Planning",
            "status": "Completed" if integrity_passed else "Failed",
            "input": input_summary,
            "output": output_summary,
            "metrics": metrics,
            "error_details": state.metadata.get("node_error") if not integrity_passed else None
        })

        return state
