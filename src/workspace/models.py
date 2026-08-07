import uuid
from datetime import datetime, timezone
from enum import Enum
from typing import Optional, Dict, Any, List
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


class Section(BaseModel):
    """Represents a single editable section in a document."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique section ID.")
    title: str = Field(default="", description="Section heading/title.")
    content: str = Field(default="", description="Generated section text content.")
    order: int = Field(default=1, description="1-indexed sequence order of section.")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Section metadata.")


class Document(BaseModel):
    """Represents an independent blog document artifact owned by a workspace."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique document ID.")
    title: str = Field(default="Untitled Blog", description="Title of the blog document.")
    workspace_id: Optional[str] = Field(default=None, description="ID of owning workspace.")
    type: DocumentType = Field(default=DocumentType.BLOG, description="Document type.")
    sections: List[Section] = Field(default_factory=list, description="Structured sections list (source of truth).")
    state: Optional[BlogState] = Field(default=None, description="Complete execution BlogState.")
    rendered_content: str = Field(default="", description="Rendered markdown document content.")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Document metadata.")
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Generation timestamp.")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Last update timestamp.")


class Workspace(BaseModel):
    """Represents a writing workspace session owning multiple independent blog documents."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique workspace ID.")
    title: str = Field(default="Untitled Workspace", description="Title of the workspace.")
    status: WorkspaceStatus = Field(default=WorkspaceStatus.CREATED, description="Workspace status.")
    active_document_id: Optional[str] = Field(default=None, description="ID of active document artifact.")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Creation timestamp.")
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), description="Last update timestamp.")
    documents: List[Document] = Field(default_factory=list, description="Collection of independent blog documents.")
    document: Optional[Document] = Field(default=None, description="Active document artifact for backward compatibility.")


class CreateWorkspaceRequest(BaseModel):
    """Request schema for creating a new workspace."""
    title: Optional[str] = Field(default=None, description="Optional title for the workspace.")
