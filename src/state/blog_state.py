from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from src.blog_models import BlogBlueprint
from src.research.research_models import ResearchContext


class BlogState(BaseModel):
    """BlogState is the single shared state flowing through every pipeline stage."""
    query: str = Field(description="Original user blog query.")
    research_context: Optional[ResearchContext] = Field(default=None, description="Collected research findings.")
    blueprint: Optional[BlogBlueprint] = Field(default=None, description="Structured blog plan and section states.")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Pipeline execution metadata.")
