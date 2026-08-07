import json
import httpx
from typing import Optional, Generator, Dict, Any
from frontend.config import FrontendConfig


class APIClient:
    """Low-level HTTP API client for backend communication."""

    def __init__(self, base_url: str = FrontendConfig.BACKEND_URL, timeout: float = 300.0, client: Optional[httpx.Client] = None):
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

    def post_sse_stream(self, endpoint: str, json_data: dict) -> Generator[Dict[str, Any], None, None]:
        """Sends HTTP POST request and yields Server-Sent Events (SSE) data chunks line-by-line."""
        url = f"{self.base_url}{endpoint}"
        with httpx.stream("POST", url, json=json_data, timeout=self.timeout) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                line_str = line.strip()
                if line_str.startswith("data:"):
                    payload_str = line_str[len("data:"):].strip()
                    if payload_str:
                        yield json.loads(payload_str)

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
