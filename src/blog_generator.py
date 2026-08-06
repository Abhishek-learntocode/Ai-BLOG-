import datetime
from pathlib import Path
from src.config import Config
from src.llm_client import LLMClient


class BlogGenerator:
    """Core V1 pipeline connecting user query directly to local LLM."""

    def __init__(self, llm_client: LLMClient = None):
        self.llm_client = llm_client or LLMClient()

    def generate_blog(self, query: str) -> str:
        """Generates blog content from user query using local LLM."""
        if not query or not query.strip():
            raise ValueError("User query cannot be empty.")
        
        return self.llm_client.generate(query.strip())

    def save_blog(self, query: str, content: str) -> Path:
        """Saves generated blog content into output/ directory with timestamped filename."""
        Config.ensure_directories()
        
        # Create clean slug from query
        slug = "".join([c if c.isalnum() else "_" for c in query.lower()]).strip("_")[:30]
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{timestamp}_{slug}.md"
        filepath = Config.OUTPUT_DIR / filename
        
        filepath.write_text(content, encoding="utf-8")
        return filepath
