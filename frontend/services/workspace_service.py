from typing import List, Optional, Dict, Any, Generator
from frontend.services.api_client import APIClient


class FrontendWorkspaceService:
    """Service layer in frontend managing workspace REST API calls."""

    def __init__(self, api_client: Optional[APIClient] = None):
        self.api_client = api_client or APIClient()

    def list_workspaces(self) -> List[Dict[str, Any]]:
        """Calls GET /api/v1/workspaces."""
        return self.api_client.get("/api/v1/workspaces")

    def create_workspace(self, title: Optional[str] = None) -> Dict[str, Any]:
        """Calls POST /api/v1/workspaces."""
        payload = {"title": title} if title else {}
        return self.api_client.post("/api/v1/workspaces", json_data=payload)

    def get_workspace(self, workspace_id: str) -> Dict[str, Any]:
        """Calls GET /api/v1/workspaces/{workspace_id}."""
        return self.api_client.get(f"/api/v1/workspaces/{workspace_id}")

    def delete_workspace(self, workspace_id: str) -> Dict[str, Any]:
        """Calls DELETE /api/v1/workspaces/{workspace_id}."""
        return self.api_client.delete(f"/api/v1/workspaces/{workspace_id}")

    def generate_blog(self, workspace_id: str, query: str, config: Optional[dict] = None) -> Dict[str, Any]:
        """Calls POST /api/v1/workspaces/{workspace_id}/generate."""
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
        return self.api_client.post(f"/api/v1/workspaces/{workspace_id}/generate", json_data=payload)

    def generate_blog_stream(self, workspace_id: str, query: str, config: Optional[dict] = None) -> Generator[Dict[str, Any], None, None]:
        """Calls POST /api/v1/workspaces/{workspace_id}/generate/stream yielding real-time SSE chunks."""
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
        return self.api_client.post_sse_stream(f"/api/v1/workspaces/{workspace_id}/generate/stream", json_data=payload)

    def edit_section(self, workspace_id: str, section_id: str, operation: str = "IMPROVE", instruction: Optional[str] = None) -> Dict[str, Any]:
        """Calls POST /api/v1/workspaces/{workspace_id}/sections/{section_id}/edit."""
        payload = {
            "operation": operation,
            "instruction": instruction
        }
        return self.api_client.post(f"/api/v1/workspaces/{workspace_id}/sections/{section_id}/edit", json_data=payload)

    def preview_section_edit(self, workspace_id: str, section_id: str, operation: str = "IMPROVE", instruction: Optional[str] = None) -> Dict[str, Any]:
        """Calls POST /api/v1/workspaces/{workspace_id}/sections/{section_id}/preview."""
        payload = {
            "operation": operation,
            "instruction": instruction
        }
        return self.api_client.post(f"/api/v1/workspaces/{workspace_id}/sections/{section_id}/preview", json_data=payload)

    def accept_section_edit(self, workspace_id: str, section_id: str, candidate_content: str) -> Dict[str, Any]:
        """Calls POST /api/v1/workspaces/{workspace_id}/sections/{section_id}/accept."""
        payload = {
            "candidate_content": candidate_content
        }
        return self.api_client.post(f"/api/v1/workspaces/{workspace_id}/sections/{section_id}/accept", json_data=payload)

    def rollback_version(self, workspace_id: str, version_number: int) -> Dict[str, Any]:
        """Calls POST /api/v1/workspaces/{workspace_id}/versions/{version_number}/rollback."""
        return self.api_client.post(f"/api/v1/workspaces/{workspace_id}/versions/{version_number}/rollback")

    def get_document_versions(self, workspace_id: str) -> List[Dict[str, Any]]:
        """Calls GET /api/v1/workspaces/{workspace_id}/versions."""
        return self.api_client.get(f"/api/v1/workspaces/{workspace_id}/versions")
