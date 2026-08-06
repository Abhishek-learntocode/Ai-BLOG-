import os


class FrontendConfig:
    """Streamlit Frontend Configuration."""
    
    BACKEND_URL: str = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
    API_V1_PREFIX: str = "/api/v1"

    @classmethod
    def get_endpoint(cls, path: str) -> str:
        return f"{cls.BACKEND_URL.rstrip('/')}{cls.API_V1_PREFIX}{path}"
