from typing import Optional, List, Dict, Any, ClassVar, Set
from pydantic import BaseModel, Field, field_validator


# --- Request Schemas ---

BlogDetails = dict

class CreateWorkspaceRequest(BaseModel):
    """Payload for creating a new workspace."""
    workspace_name: str = Field(..., min_length=1, description="Name of the workspace to create.")

    @field_validator("workspace_name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("workspace_name must not be empty.")
        return v.strip()

    def get_name(self) -> str:
        return self.workspace_name.strip()


class GenerateBlogRequest(BaseModel):
    """Payload for starting blog generation."""
    user_query: str = Field(..., min_length=1, description="Topic / user query for the blog.")
    blog_details: Optional[Dict[str, Any]] = Field(default=None, description="Optional blog preferences and constraints.")

    @field_validator("user_query")
    @classmethod
    def validate_query(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("user_query must not be empty.")
        return v.strip()

    @field_validator("blog_details")
    @classmethod
    def validate_blog_details(cls, v: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        if v:
            if "word_limit" in v:
                try:
                    wl = int(v["word_limit"])
                    if wl <= 0:
                        raise ValueError("word_limit must be greater than 0.")
                except (ValueError, TypeError):
                    raise ValueError("word_limit must be a positive integer.")
            if "min_word_count" in v:
                try:
                    mn = int(v["min_word_count"])
                    if mn < 0:
                        raise ValueError("min_word_count must be >= 0.")
                except (ValueError, TypeError):
                    raise ValueError("min_word_count must be a non-negative integer.")
            # Validate min <= max
            min_val = int(v.get("min_word_count", 0) or 0)
            max_val = int(v.get("word_limit", 500) or 500)
            if min_val > max_val:
                raise ValueError(f"min_word_count ({min_val}) must not exceed word_limit ({max_val}).")
        return v

    def get_query(self) -> str:
        return self.user_query.strip()


class EditSectionRequest(BaseModel):
    """Payload for editing a single blog section."""
    operation: Optional[str] = Field(default=None, description="Predefined edit operation (improve, shorten, expand, rewrite, change_tone).")
    custom_prompt: Optional[str] = Field(default=None, description="Custom instruction prompt.")

    ALLOWED_OPERATIONS: ClassVar[Set[str]] = {"improve", "shorten", "expand", "rewrite", "change_tone"}

    @field_validator("operation")
    @classmethod
    def validate_operation(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v.strip():
            cleaned = v.strip().lower()
            if cleaned not in cls.ALLOWED_OPERATIONS:
                raise ValueError(f"Invalid edit operation '{v}'. Allowed operations: {sorted(list(cls.ALLOWED_OPERATIONS))}")
            return cleaned
        return None

    def get_op(self) -> str:
        return self.operation or "improve"

    def get_inst(self) -> Optional[str]:
        return self.custom_prompt


# --- Response Schemas ---

class WorkspaceResponse(BaseModel):
    """Response model representing a Workspace."""
    workspace_id: str
    workspace_name: str
    status: str = "active"
    created_at: str
    updated_at: str


class BlogSectionResponse(BaseModel):
    """Response model representing a single BlogSection."""
    section_id: str
    heading: str
    order: int
    content: str


class BlogResponse(BaseModel):
    """Response model representing a complete Blog with its sections."""
    blog_id: str
    workspace_id: str
    title: str
    content: str
    min_word_count: int = 0
    max_word_count: int = 500
    run_id: Optional[str] = None
    status: str
    sections: List[BlogSectionResponse] = Field(default_factory=list)
    created_at: str
    updated_at: str


class BlogSummaryResponse(BaseModel):
    """Response model for blog summary items in a list."""
    blog_id: str
    workspace_id: str
    title: str
    status: str
    created_at: str


class HealthResponse(BaseModel):
    """API health status response."""
    status: str = "healthy"
