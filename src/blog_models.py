from typing import List
from pydantic import BaseModel, Field


class Section(BaseModel):
    """Represents a single section of the blog."""
    heading: str = Field(description="Heading/title of the section.")
    objective: str = Field(description="Objective explaining what this section covers.")
    key_points: List[str] = Field(default_factory=list, description="Key points to cover in this section.")


class BlogBlueprint(BaseModel):
    """Represents the complete execution plan for generating a blog."""
    title: str = Field(description="Catchy title for the blog post.")
    audience: str = Field(description="Target audience for the blog post.")
    estimated_read_time: str = Field(description="Estimated reading time, e.g., '5 min read'.")
    sections: List[Section] = Field(default_factory=list, description="Dynamic list of section plans.")
