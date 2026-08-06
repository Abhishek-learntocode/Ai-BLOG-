from typing import Optional
from pydantic import BaseModel, Field
from src.observability.execution_report import ExecutionReport


class GenerateBlogRequest(BaseModel):
    """Request model for blog generation."""
    query: str = Field(description="The topic or query for the blog post.")


class GenerateBlogResponse(BaseModel):
    """Response model for generated blog post with optional ExecutionReport."""
    title: str = Field(description="Title of the generated blog post.")
    markdown: str = Field(description="Full Markdown content of the blog post.")
    execution_report: Optional[ExecutionReport] = Field(default=None, description="Observability execution report containing metrics & timeline.")


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""
    status: str = Field(default="healthy", description="API health status.")
