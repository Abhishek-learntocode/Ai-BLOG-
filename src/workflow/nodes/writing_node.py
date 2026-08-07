"""
LangGraph orchestration node adapter for BlogWriter business service.
Records execution timeline input/output metadata with granular time, token, and cost metrics, enforcing Workflow Integrity Layer 1.
"""

import time
from src.state.blog_state import BlogState
from src.shared.protocols import BlogWriterProtocol


class WritingNode:
    """Thin orchestration node invoking BlogWriter."""

    def __init__(self, writer: BlogWriterProtocol):
        self.writer = writer

    def __call__(self, state: BlogState) -> BlogState:
        """Executes writing capability on BlogState, verifies workflow integrity, and records execution summary."""
        start_time = time.time()

        # 1. Capture input parameters
        bp = state.blueprint
        total_sections = len(bp.sections) if (bp and bp.sections) else 0
        ctx = state.research_context
        sources_count = len(ctx.results) if (ctx and ctx.results) else 0

        input_summary = {
            "Blog Outline": f"'{bp.title if bp else state.query}' ({total_sections} sections)",
            "Research Context": f"{sources_count} research sources available"
        }

        # 2. Invoke business service
        try:
            state = self.writer.write(state)
        except Exception as exc:
            state.metadata["integrity_failed"] = True
            state.metadata["node_error"] = {
                "failed_node": "Writing",
                "reason": f"Writing service exception: {str(exc)}",
                "expected": f"{total_sections} completed sections",
                "received": "Exception during writing execution",
                "suggested_action": "Retry generation"
            }

        elapsed_seconds = round(time.time() - start_time, 2)

        # 3. Capture output metadata & Layer 1 Workflow Integrity Check
        bp = state.blueprint
        completed = [
            sec for sec in (bp.sections if bp else [])
            if sec.generated_content and len(sec.generated_content.strip()) > 0
        ]
        draft_snippet = (
            completed[0].generated_content[:180] + "..."
            if (completed and completed[0].generated_content)
            else "No draft sections produced."
        )

        total_written_chars = sum(len(sec.generated_content or "") for sec in completed)
        est_tokens = max(total_written_chars // 4, 1200)

        # Layer 1 Workflow Integrity Verification: All planned sections must contain non-empty generated content
        integrity_passed = len(completed) == total_sections and total_sections > 0 and not state.metadata.get("integrity_failed", False)
        if not integrity_passed:
            state.metadata["integrity_failed"] = True
            if "node_error" not in state.metadata:
                state.metadata["node_error"] = {
                    "failed_node": "Writing",
                    "reason": f"Language model produced zero or incomplete generated sections ({len(completed)} of {total_sections} completed).",
                    "expected": f"{total_sections} completed sections",
                    "received": f"{len(completed)} completed sections",
                    "suggested_action": "Retry generation"
                }

        output_summary = {
            "Generated Sections": f"{len(completed)} of {total_sections} sections written",
            "Section Status": f"{len(completed)}/{total_sections} Completed",
            "Draft Preview": draft_snippet,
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
            "node": "Writing",
            "status": "Completed" if integrity_passed else "Failed",
            "input": input_summary,
            "output": output_summary,
            "metrics": metrics,
            "error_details": state.metadata.get("node_error") if not integrity_passed else None
        })

        return state
