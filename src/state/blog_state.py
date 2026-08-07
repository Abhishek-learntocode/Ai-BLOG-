from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from src.api.schemas import GenerateBlogRequest
from src.shared.models.blog_models import BlogBlueprint
from src.research.research_models import ResearchContext


class BlogState(BaseModel):
    """BlogState is the single shared state flowing through every pipeline stage."""
    request: Optional[GenerateBlogRequest] = Field(default=None, description="Original user blog generation request.")
    research_context: Optional[ResearchContext] = Field(default=None, description="Collected research findings.")
    blueprint: Optional[BlogBlueprint] = Field(default=None, description="Structured blog plan and section states.")
    rendered_markdown: Optional[str] = Field(default=None, description="Final assembled markdown document content.")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Pipeline execution metadata.")

    def __init__(self, query: Optional[str] = None, request: Optional[GenerateBlogRequest] = None, **data: Any):
        if request is None and query is not None:
            request = GenerateBlogRequest(query=query)
        super().__init__(request=request, **data)

    @property
    def query(self) -> str:
        """Returns the query topic from request."""
        if self.request and self.request.query:
            return self.request.query
        return ""

