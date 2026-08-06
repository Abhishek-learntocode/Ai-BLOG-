from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from src.persistence.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class WorkspaceEntity(Base):
    """SQLAlchemy ORM entity for Workspaces table."""
    __tablename__ = "workspaces"

    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    status = Column(String, nullable=False)
    active_document_id = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    # One-to-many relationship with documents
    documents = relationship("DocumentEntity", back_populates="workspace", cascade="all, delete-orphan")


class DocumentEntity(Base):
    """SQLAlchemy ORM entity for Documents table."""
    __tablename__ = "documents"

    id = Column(String, primary_key=True, index=True)
    workspace_id = Column(String, ForeignKey("workspaces.id", ondelete="CASCADE"), nullable=True, index=True)
    type = Column(String, nullable=False, default="BLOG")
    sections_json = Column(Text, nullable=True)
    blog_state_json = Column(Text, nullable=True)
    rendered_markdown = Column(Text, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    # Relationship back to workspace
    workspace = relationship("WorkspaceEntity", back_populates="documents")
