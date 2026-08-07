"""
LangGraph orchestration node adapter for BlogValidator component.
Records validation metrics, issues, and passed status in state.metadata.
"""

import time
from src.state.blog_state import BlogState
from src.shared.protocols import BlogValidatorProtocol


class ValidationNode:
    """Thin orchestration node invoking BlogValidator."""

    def __init__(self, validator: BlogValidatorProtocol):
        self.validator = validator

    def __call__(self, state: BlogState) -> BlogState:
        """Executes validation on BlogState and records execution timeline summary with metrics."""
        start_time = time.time()

        # 1. Capture input summary
        char_count = len(state.rendered_markdown) if state.rendered_markdown else 0
        input_summary = {
            "Assembled Document": f"Markdown payload ({char_count} chars) ready for quality validation"
        }

        # 2. Invoke validator business logic
        passed, issues, metrics = self.validator.validate(state)
        elapsed_seconds = round(time.time() - start_time, 2)

        # Update metadata state
        state.metadata["validation_passed"] = passed
        state.metadata["validation_issues"] = issues

        # 3. Capture output summary & metrics
        output_summary = {
            "Validation Status": "PASSED" if passed else "FAILED",
            "Detected Issues": issues if issues else ["None (All requirements satisfied)"],
            "Rules Verified": ["Word Count Tolerance (±25%)", "Markdown Structure & Headings", "Placeholder Detection", "Tone Compliance"]
        }

        metrics["Execution Time"] = f"{elapsed_seconds}s"
        metrics["Estimated Tokens"] = "N/A (Deterministic Checks)"
        metrics["Estimated Cost"] = "$0.00 (Validation)"

        # 4. Record to execution_timeline in state.metadata
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Validation",
            "status": "Completed" if passed else "Failed",
            "input": input_summary,
            "output": output_summary,
            "metrics": metrics
        })

        return state
