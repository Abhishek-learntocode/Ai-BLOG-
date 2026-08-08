import os
from pathlib import Path


class Config:
    """Central configuration for AI Blog Agent (V1 Scope)."""
    
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "qwen2.5:3b")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", MODEL_NAME)
    TIMEOUT: float = float(os.getenv("TIMEOUT", "120.0"))
    
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    OUTPUT_DIR: Path = BASE_DIR / "output"
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'blog_agent.db'}")

    @classmethod
    def ensure_directories(cls) -> None:
        """Ensure required output directories exist."""
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
