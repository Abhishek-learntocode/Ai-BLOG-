from typing import Generator, Dict, Any
from frontend.services.api_client import APIClient


class FrontendBlogService:
    """Service layer communicating with backend REST APIs. Contains no UI logic."""

    def __init__(self, api_client: APIClient = None):
        self.api_client = api_client or APIClient()

    def generate_blog(self, query: str, config: dict = None) -> dict:
        """Sends POST request to /api/v1/blogs with query and config, returning GenerateBlogResponse dictionary."""
        if not query or not query.strip():
            raise ValueError("Query topic cannot be empty.")

        payload = {
            "query": query.strip(),
            "config": config or {
                "tone": "Professional",
                "word_count": 2000,
                "target_audience": "Software Engineers",
                "language": "English",
                "format": "Markdown"
            }
        }
        return self.api_client.post("/api/v1/blogs", json_data=payload)

    def generate_blog_stream(self, query: str, config: dict = None) -> Generator[Dict[str, Any], None, None]:
        """Sends POST request to /api/v1/blogs/stream, yielding SSE real-time node completion events."""
        if not query or not query.strip():
            raise ValueError("Query topic cannot be empty.")

        payload = {
            "query": query.strip(),
            "config": config or {
                "tone": "Professional",
                "word_count": 2000,
                "target_audience": "Software Engineers",
                "language": "English",
                "format": "Markdown"
            }
        }
        return self.api_client.post_sse_stream("/api/v1/blogs/stream", json_data=payload)

    def check_backend_health(self) -> bool:
        """Checks if backend service is available."""
        try:
            res = self.api_client.check_health()
            return res.get("status") == "healthy"
        except Exception:
            return False
