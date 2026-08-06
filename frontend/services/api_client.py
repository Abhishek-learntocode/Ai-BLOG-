import httpx
from typing import Optional
from frontend.config import FrontendConfig


class APIClient:
    """Low-level HTTP API client for backend communication."""

    def __init__(self, base_url: str = FrontendConfig.BACKEND_URL, timeout: float = 180.0, client: Optional[httpx.Client] = None):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.custom_client = client

    def check_health(self) -> dict:
        """Calls GET /api/v1/health endpoint."""
        url = f"{self.base_url}/api/v1/health"
        if self.custom_client:
            res = self.custom_client.get(url)
        else:
            with httpx.Client(timeout=10.0) as client:
                res = client.get(url)
        res.raise_for_status()
        return res.json()

    def get(self, endpoint: str) -> dict:
        """Sends HTTP GET request to specified endpoint."""
        url = f"{self.base_url}{endpoint}"
        if self.custom_client:
            res = self.custom_client.get(url)
        else:
            with httpx.Client(timeout=10.0) as client:
                res = client.get(url)
        res.raise_for_status()
        return res.json()

    def post(self, endpoint: str, json_data: dict) -> dict:
        """Sends HTTP POST request to specified endpoint."""
        url = f"{self.base_url}{endpoint}"
        if self.custom_client:
            res = self.custom_client.post(url, json=json_data)
        else:
            with httpx.Client(timeout=self.timeout) as client:
                res = client.post(url, json=json_data)
        res.raise_for_status()
        return res.json()

    def delete(self, endpoint: str) -> dict:
        """Sends HTTP DELETE request to specified endpoint."""
        url = f"{self.base_url}{endpoint}"
        if self.custom_client:
            res = self.custom_client.delete(url)
        else:
            with httpx.Client(timeout=10.0) as client:
                res = client.delete(url)
        res.raise_for_status()
        return res.json()
