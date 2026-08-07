"""
LangGraph orchestration node adapter for document disk persistence.
"""

import datetime
from pathlib import Path
from src.config import Config
from src.state.blog_state import BlogState
from src.shared.utils import sanitize_slug


class PersistenceNode:
    """Thin orchestration node saving rendered Markdown output to disk."""

    def __call__(self, state: BlogState) -> BlogState:
        """Persists state.rendered_markdown to disk if content and query topic are present."""
        if state.rendered_markdown and state.query:
            Config.ensure_directories()
            slug = sanitize_slug(state.query)[:30]
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{slug}.md"
            filepath = Config.OUTPUT_DIR / filename
            filepath.write_text(state.rendered_markdown, encoding="utf-8")
        return state
