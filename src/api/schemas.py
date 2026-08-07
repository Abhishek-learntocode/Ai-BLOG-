from typing import Optional, Any
from pydantic import BaseModel, Field


class BlogGenerationConfig(BaseModel):
    """Configuration for blog generation request."""
    tone: str = Field(default="Professional", description="Tone of the blog post (e.g. Professional, Conversational).")
    word_count: int = Field(default=2000, description="Target word count for the blog post.")
    target_audience: str = Field(default="Software Engineers", description="Target audience for the blog post.")
    language: str = Field(default="English", description="Language of the blog post.")
    format: str = Field(default="Markdown", description="Output format of the blog post.")


class GenerateBlogRequest(BaseModel):
    """Request model for blog generation."""
    query: str = Field(description="The topic or query for the blog post.")
    config: Optional[BlogGenerationConfig] = Field(default_factory=BlogGenerationConfig, description="Blog generation preferences.")

    # Top-level optional overrides for flat JSON payloads
    tone: Optional[str] = Field(default=None, description="Optional top-level tone override.")
    word_count: Optional[int] = Field(default=None, description="Optional top-level word count override.")
    target_audience: Optional[str] = Field(default=None, description="Optional top-level target audience override.")
    language: Optional[str] = Field(default=None, description="Optional top-level language override.")
    format: Optional[str] = Field(default=None, description="Optional top-level format override.")

    def model_post_init(self, __context: Any) -> None:
        if self.config is None:
            self.config = BlogGenerationConfig()
        if self.tone is not None:
            self.config.tone = self.tone
        if self.word_count is not None:
            self.config.word_count = self.word_count
        if self.target_audience is not None:
            self.config.target_audience = self.target_audience
        if self.language is not None:
            self.config.language = self.language
        if self.format is not None:
            self.config.format = self.format


class GenerateBlogResponse(BaseModel):
    """Response model for generated blog post."""
    title: str = Field(description="Title of the generated blog post.")
    markdown: str = Field(description="Full Markdown content of the blog post.")
    execution_timeline: Optional[Any] = Field(default=None, description="Lightweight node execution timeline.")


class HealthResponse(BaseModel):
    """Response model for health check endpoint."""
    status: str = Field(default="healthy", description="API health status.")

