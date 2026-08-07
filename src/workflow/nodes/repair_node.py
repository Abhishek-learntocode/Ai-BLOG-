"""
LangGraph orchestration node adapter for BlogRepairer component.
Tracks single-iteration repair loop count in state.metadata["repair_count"].
"""

import time
from src.state.blog_state import BlogState
from src.shared.protocols import BlogRepairerProtocol


class RepairNode:
    """Thin orchestration node invoking BlogRepairer."""

    def __init__(self, repairer: BlogRepairerProtocol):
        self.repairer = repairer

    def __call__(self, state: BlogState) -> BlogState:
        """Executes targeted repair on BlogState and tracks repair iteration count."""
        start_time = time.time()

        # 1. Track repair iteration count
        repair_count = state.metadata.get("repair_count", 0) + 1
        state.metadata["repair_count"] = repair_count

        issues = state.metadata.get("validation_issues", [])
        input_summary = {
            "Repair Iteration": f"Attempt {repair_count} of 1",
            "Validation Issues": issues if issues else ["Section repair requested"]
        }

        # 2. Invoke repairer business logic
        state = self.repairer.repair(state)
        elapsed_seconds = round(time.time() - start_time, 2)

        # 3. Capture output summary & metrics
        output_summary = {
            "Repair Status": "Repaired (Re-assembly required)",
            "Iteration Count": f"{repair_count}/1 max iterations"
        }

        metrics = {
            "Execution Time": f"{elapsed_seconds}s",
            "Estimated Tokens": "~500 tokens",
            "Estimated Cost": "$0.00 (Local LLM Repair)"
        }

        # 4. Record to execution_timeline in state.metadata
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Repair",
            "status": "Completed",
            "input": input_summary,
            "output": output_summary,
            "metrics": metrics
        })

        return state
