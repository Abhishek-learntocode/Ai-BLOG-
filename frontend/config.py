import os


class FrontendConfig:
    """Streamlit Frontend Configuration."""
    BACKEND_URL: str = os.getenv("BACKEND_URL", "http://127.0.0.1:8000")
