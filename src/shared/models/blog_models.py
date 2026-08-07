"""
Shared blog blueprint and section domain models.
Shared across planner, writer, assembler, state, and workspace domains.
"""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class SectionStatus(str, Enum):
    """Status lifecycle for a blog section."""
    PENDING = "PENDING"
    WRITING = "WRITING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class Section(BaseModel):
    """Represents a single section in the blog blueprint."""
    id: str = Field(description="Unique identifier for the section (e.g. section-1).")
    heading: str = Field(description="Heading/title of the section.")
    objective: str = Field(description="Objective explaining what this section covers.")
    key_points: List[str] = Field(default_factory=list, description="Key points to cover in this section.")
    estimated_word_count: int = Field(default=300, description="Estimated target word count.")
    generated_content: str = Field(default="", description="Generated section text content.")
    status: SectionStatus = Field(default=SectionStatus.PENDING, description="Current execution status of the section.")


class BlogBlueprint(BaseModel):
    """Represents the complete execution plan for generating a blog."""
    title: str = Field(description="Catchy title for the blog post.")
    audience: str = Field(description="Target audience for the blog post.")
    estimated_read_time: str = Field(description="Estimated reading time, e.g., '5 min read'.")
    sections: List[Section] = Field(default_factory=list, description="Dynamic list of section plans.")
