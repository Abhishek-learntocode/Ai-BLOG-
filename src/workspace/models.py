import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from src.state.blog_state import BlogState


class WorkspaceStatus(str, Enum):
    """Lifecycle status of a workspace."""
    CREATED = "CREATED"
    GENERATING = "GENERATING"
    READY = "READY"
    FAILED = "FAILED"
    ARCHIVED = "ARCHIVED"


class DocumentType(str, Enum):
    """Supported document types within a workspace."""
    BLOG = "BLOG"


class Document(BaseModel):
    """Represents the generated document artifact owned by a workspace."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique document ID.")
    workspace_id: Optional[str] = Field(default=None, description="ID of owning workspace.")
    type: DocumentType = Field(default=DocumentType.BLOG, description="Document type.")
    state: Optional[BlogState] = Field(default=None, description="Complete execution BlogState.")
    rendered_content: str = Field(default="", description="Rendered markdown document content.")
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Generation timestamp.")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Last update timestamp.")


class Workspace(BaseModel):
    """Represents a writing workspace session."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique workspace ID.")
    title: str = Field(default="Untitled Workspace", description="Title of the workspace.")
    status: WorkspaceStatus = Field(default=WorkspaceStatus.CREATED, description="Workspace status.")
    active_document_id: Optional[str] = Field(default=None, description="ID of active document artifact.")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Creation timestamp.")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Last update timestamp.")
    document: Optional[Document] = Field(default=None, description="Associated document artifact.")


class CreateWorkspaceRequest(BaseModel):
    """Request schema for creating a new workspace."""
    title: Optional[str] = Field(default=None, description="Optional title for the workspace.")
