"""
LangGraph orchestration node adapter for MarkdownAssembler business service.
Records execution timeline input/output metadata with granular time, token, and cost metrics, enforcing Workflow Integrity Layer 1.
"""

import time
from src.state.blog_state import BlogState
from src.shared.protocols import MarkdownAssemblerProtocol


class AssemblyNode:
    """Thin orchestration node invoking MarkdownAssembler."""

    def __init__(self, assembler: MarkdownAssemblerProtocol):
        self.assembler = assembler

    def __call__(self, state: BlogState) -> BlogState:
        """Executes markdown assembly capability on BlogState, verifies workflow integrity, and records execution summary."""
        start_time = time.time()

        # 1. Capture input parameters
        bp = state.blueprint
        total_sections = len(bp.sections) if (bp and bp.sections) else 0

        input_summary = {
            "Generated Sections": f"{total_sections} completed sections to assemble"
        }

        # 2. Invoke business service
        rendered = ""
        try:
            rendered = self.assembler.assemble(state)
            state.rendered_markdown = rendered
        except Exception as exc:
            state.metadata["integrity_failed"] = True
            state.metadata["node_error"] = {
                "failed_node": "Assembly",
                "reason": f"Markdown assembler exception: {str(exc)}",
                "expected": "Assembled markdown document with title and section body",
                "received": "Exception during assembly execution",
                "suggested_action": "Retry generation"
            }

        elapsed_seconds = round(time.time() - start_time, 2)

        # 3. Capture output metadata & Layer 1 Workflow Integrity Check
        toc = [sec.heading for sec in bp.sections] if (bp and bp.sections) else []
        char_count = len(rendered) if rendered else 0
        line_count = len(rendered.splitlines()) if rendered else 0
        read_time = bp.estimated_read_time if (bp and bp.estimated_read_time) else "10 mins"
        audience = bp.audience if (bp and bp.audience) else "Software Engineers"
        est_tokens = max(char_count // 4, 100)

        # Layer 1 Workflow Integrity Verification: Markdown contains main title and section body text (> 50 chars)
        integrity_passed = char_count > 50 and "# " in rendered and not state.metadata.get("integrity_failed", False)
        if not integrity_passed:
            state.metadata["integrity_failed"] = True
            if "node_error" not in state.metadata:
                state.metadata["node_error"] = {
                    "failed_node": "Assembly",
                    "reason": "Markdown assembler generated an empty or title-only document.",
                    "expected": "Assembled markdown document containing title and section body text",
                    "received": f"Incomplete document ({char_count} chars)",
                    "suggested_action": "Retry generation"
                }

        output_summary = {
            "Final Markdown": f"Assembled Markdown document ({char_count} chars, {line_count} lines)",
            "Table of Contents": toc,
            "Metadata": f"Target Audience: {audience} | Est. Read Time: {read_time}",
            "Integrity Status": "PASSED" if integrity_passed else "FAILED"
        }

        metrics = {
            "Execution Time": f"{elapsed_seconds}s",
            "Estimated Tokens": f"~{est_tokens} tokens",
            "Estimated Cost": "$0.00 (Formatting)"
        }

        # 4. Record to execution_timeline in state.metadata
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Assembly",
            "status": "Completed" if integrity_passed else "Failed",
            "input": input_summary,
            "output": output_summary,
            "metrics": metrics,
            "error_details": state.metadata.get("node_error") if not integrity_passed else None
        })

        return state
