import httpx
from src.config import Config


class LLMClient:
    """Client wrapper for local Ollama LLM generation."""

    def __init__(self, base_url: str = Config.OLLAMA_BASE_URL, model: str = Config.MODEL_NAME, timeout: float = Config.TIMEOUT):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def generate(self, prompt: str) -> str:
        """Sends a generation request to local Ollama instance and returns text response."""
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()
                
                if "response" in data:
                    return data["response"]
                else:
                    raise RuntimeError(f"Unexpected response format from Ollama: {data}")

        except httpx.ConnectError as exc:
            raise ConnectionError(
                f"Could not connect to local Ollama server at '{self.base_url}'. "
                "Ensure Ollama service is running."
            ) from exc
        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"Ollama API HTTP error ({exc.response.status_code}): {exc.response.text}"
            ) from exc
        except Exception as exc:
            raise RuntimeError(f"Failed to generate output from local LLM: {str(exc)}") from exc
