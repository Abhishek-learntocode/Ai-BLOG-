"""
LangGraph orchestration node adapter for ResearchEngine business service.
Records execution timeline input/output metadata with granular time, token, and cost metrics, enforcing Workflow Integrity Layer 1.
"""

import time
from src.state.blog_state import BlogState
from src.shared.protocols import ResearchEngineProtocol


class ResearchNode:
    """Thin orchestration node invoking ResearchEngine."""

    def __init__(self, research_engine: ResearchEngineProtocol):
        self.research_engine = research_engine

    def __call__(self, state: BlogState) -> BlogState:
        """Executes research capability on BlogState, verifies workflow integrity, and records execution summary."""
        start_time = time.time()

        # 1. Capture input parameters
        req = state.request
        config = req.config if (req and req.config) else None
        tone = config.tone if config else "Professional"
        audience = config.target_audience if config else "Software Engineers"
        word_count = config.word_count if config else 2000
        language = config.language if config else "English"
        fmt = config.format if config else "Markdown"

        input_summary = {
            "Blog Topic": state.query,
            "User Requirements": f"Tone: {tone} | Audience: {audience} | Word Count: {word_count} | Lang: {language} | Format: {fmt}"
        }

        # 2. Invoke business service
        try:
            state = self.research_engine.research(state)
        except Exception as exc:
            state.metadata["integrity_failed"] = True
            state.metadata["node_error"] = {
                "failed_node": "Research",
                "reason": f"Research engine exception: {str(exc)}",
                "expected": "Valid research context with 1+ collected sources",
                "received": "Exception during research execution",
                "suggested_action": "Retry generation or check web provider connectivity"
            }

        elapsed_seconds = round(time.time() - start_time, 2)

        # 3. Capture output metadata & Layer 1 Workflow Integrity Check
        ctx = state.research_context
        res_count = len(ctx.results) if (ctx and ctx.results) else 0
        summary_text = ctx.format_summary() if (ctx and ctx.results) else ""
        summary_excerpt = summary_text[:200] + "..." if summary_text else "No research context collected."
        est_tokens = max(len(summary_text) // 4, 150) if summary_text else 0

        # Layer 1 Workflow Integrity Verification: At least 1 research source collected
        integrity_passed = res_count > 0 and not state.metadata.get("integrity_failed", False)
        if not integrity_passed:
            state.metadata["integrity_failed"] = True
            if "node_error" not in state.metadata:
                state.metadata["node_error"] = {
                    "failed_node": "Research",
                    "reason": "Research engine collected zero valid sources.",
                    "expected": "At least 1 research source collected",
                    "received": "0 sources collected",
                    "suggested_action": "Retry generation or verify search topics"
                }

        output_summary = {
            "Search Queries": [f"{state.query} (DuckDuckGo)", f"{state.query} (Wikipedia)", f"{state.query} (ArXiv)"],
            "Sources Collected": f"Collected {res_count} research sources",
            "Research Summary": summary_excerpt,
            "Integrity Status": "PASSED" if integrity_passed else "FAILED"
        }

        metrics = {
            "Execution Time": f"{elapsed_seconds}s",
            "Estimated Tokens": f"~{est_tokens} tokens",
            "Estimated Cost": "$0.00 (Web API / Local Search)"
        }

        # 4. Record to execution_timeline in state.metadata
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Research",
            "status": "Completed" if integrity_passed else "Failed",
            "input": input_summary,
            "output": output_summary,
            "metrics": metrics,
            "error_details": state.metadata.get("node_error") if not integrity_passed else None
        })

        return state
