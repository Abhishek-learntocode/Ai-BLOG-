"""
LangGraph orchestration node adapter for document disk persistence.
Records execution timeline input/output metadata with granular time, token, and cost metrics.
"""

import time
import datetime
from pathlib import Path
from src.config import Config
from src.state.blog_state import BlogState
from src.shared.utils import sanitize_slug


class PersistenceNode:
    """Thin orchestration node saving rendered Markdown output to disk."""

    def __call__(self, state: BlogState) -> BlogState:
        """Persists state.rendered_markdown to disk if content and query topic are present and records summary with metrics."""
        start_time = time.time()

        # 1. Capture input parameters
        char_count = len(state.rendered_markdown) if state.rendered_markdown else 0
        input_summary = {
            "Final Markdown": f"Rendered Markdown payload ({char_count} chars)"
        }

        # 2. Invoke persistence logic
        validation_passed = state.metadata.get("validation_passed", True)
        saved_filename = "Not Saved" if validation_passed else "Not Saved (Validation Failed)"
        if validation_passed and state.rendered_markdown and state.query:
            Config.ensure_directories()
            slug = sanitize_slug(state.query)[:30]
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            saved_filename = f"{timestamp}_{slug}.md"
            filepath = Config.OUTPUT_DIR / saved_filename
            filepath.write_text(state.rendered_markdown, encoding="utf-8")

        elapsed_seconds = round(time.time() - start_time, 2)

        # 3. Capture output metadata & granular metrics
        now_str = datetime.datetime.now().strftime("%H:%M:%S")
        output_summary = {
            "Workspace Updated": "Workspace Status -> READY",
            "Document Saved": saved_filename,
            "Version Created": f"v1.0 (Saved at {now_str})"
        }

        metrics = {
            "Execution Time": f"{elapsed_seconds}s",
            "Estimated Tokens": "N/A (Disk I/O)",
            "Estimated Cost": "$0.00 (File Persistence)"
        }

        # 4. Record to execution_timeline in state.metadata
        timeline = state.metadata.setdefault("execution_timeline", [])
        timeline.append({
            "node": "Persistence",
            "status": "Completed",
            "input": input_summary,
            "output": output_summary,
            "metrics": metrics
        })

        return state
