import httpx
from typing import Optional, List, Dict, Any
from frontend.config import FrontendConfig


class APIClient:
    """Simple API Client for FastAPI backend endpoints."""

    def __init__(self, base_url: str = FrontendConfig.BACKEND_URL, timeout: float = 300.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def check_health(self) -> bool:
        """GET /health"""
        try:
            with httpx.Client(timeout=5.0) as client:
                res = client.get(f"{self.base_url}/health")
                return res.status_code == 200 and res.json().get("status") == "healthy"
        except Exception:
            return False

    def create_workspace(self, workspace_name: str) -> Dict[str, Any]:
        """POST /workspaces"""
        with httpx.Client(timeout=10.0) as client:
            res = client.post(
                f"{self.base_url}/workspaces",
                json={"workspace_name": workspace_name}
            )
            res.raise_for_status()
            return res.json()

    def list_workspaces(self) -> List[Dict[str, Any]]:
        """GET /workspaces"""
        with httpx.Client(timeout=10.0) as client:
            res = client.get(f"{self.base_url}/workspaces")
            res.raise_for_status()
            return res.json()

    def get_workspace(self, workspace_id: str) -> Dict[str, Any]:
        """GET /workspaces/{workspace_id}"""
        with httpx.Client(timeout=10.0) as client:
            res = client.get(f"{self.base_url}/workspaces/{workspace_id}")
            res.raise_for_status()
            return res.json()

    def delete_workspace(self, workspace_id: str) -> None:
        """DELETE /workspaces/{workspace_id}"""
        with httpx.Client(timeout=10.0) as client:
            res = client.delete(f"{self.base_url}/workspaces/{workspace_id}")
            res.raise_for_status()

    def generate_blog(
        self,
        workspace_id: str,
        user_query: str,
        blog_details: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """POST /workspaces/{workspace_id}/blogs/generate"""
        payload: Dict[str, Any] = {"user_query": user_query}
        if blog_details:
            payload["blog_details"] = blog_details

        with httpx.Client(timeout=self.timeout) as client:
            res = client.post(
                f"{self.base_url}/workspaces/{workspace_id}/blogs/generate",
                json=payload
            )
            res.raise_for_status()
            return res.json()

    def list_blogs(self, workspace_id: str) -> List[Dict[str, Any]]:
        """GET /workspaces/{workspace_id}/blogs"""
        with httpx.Client(timeout=10.0) as client:
            res = client.get(f"{self.base_url}/workspaces/{workspace_id}/blogs")
            res.raise_for_status()
            return res.json()

    def get_blog(self, workspace_id: str, blog_id: str) -> Dict[str, Any]:
        """GET /workspaces/{workspace_id}/blogs/{blog_id}"""
        with httpx.Client(timeout=10.0) as client:
            res = client.get(f"{self.base_url}/workspaces/{workspace_id}/blogs/{blog_id}")
            res.raise_for_status()
            return res.json()

    def delete_blog(self, workspace_id: str, blog_id: str) -> None:
        """DELETE /workspaces/{workspace_id}/blogs/{blog_id}"""
        with httpx.Client(timeout=10.0) as client:
            res = client.delete(f"{self.base_url}/workspaces/{workspace_id}/blogs/{blog_id}")
            res.raise_for_status()

    def edit_section(
        self,
        workspace_id: str,
        blog_id: str,
        section_id: str,
        operation: Optional[str] = "improve",
        custom_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """POST /workspaces/{workspace_id}/blogs/{blog_id}/sections/{section_id}/edit"""
        payload: Dict[str, Any] = {}
        if operation:
            payload["operation"] = operation.lower().strip()
        if custom_prompt and custom_prompt.strip():
            payload["custom_prompt"] = custom_prompt.strip()

        with httpx.Client(timeout=self.timeout) as client:
            res = client.post(
                f"{self.base_url}/workspaces/{workspace_id}/blogs/{blog_id}/sections/{section_id}/edit",
                json=payload
            )
            res.raise_for_status()
            return res.json()
