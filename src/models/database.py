from datetime import datetime, timezone
import json
from typing import Generator, List, Optional
from sqlalchemy import create_engine, Column, String, DateTime, Text, Integer, ForeignKey, inspect, text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from src.config import Config

# Create SQLite engine
engine = create_engine(
    Config.DATABASE_URL,
    connect_args={"check_same_thread": False} if Config.DATABASE_URL.startswith("sqlite") else {},
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db() -> Generator:
    """FastAPI dependency yielding a transactional SQLAlchemy database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class WorkspaceEntity(Base):
    """SQLAlchemy ORM entity for Workspace persistence."""
    __tablename__ = "workspaces"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False, default="Untitled Workspace")
    status = Column(String, nullable=False, default="CREATED")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    blogs = relationship("BlogEntity", back_populates="workspace", cascade="all, delete-orphan")


class BlogEntity(Base):
    """SQLAlchemy ORM entity for Blog persistence (only latest blog stored)."""
    __tablename__ = "blogs"

    id = Column(String, primary_key=True, index=True)
    workspace_id = Column(String, ForeignKey("workspaces.id"), nullable=False, index=True)
    title = Column(String, nullable=False, default="Untitled Blog")
    content = Column(Text, nullable=True, default="")
    sections_json = Column(Text, nullable=True, default="[]")
    min_word_count = Column(Integer, nullable=False, default=0)
    max_word_count = Column(Integer, nullable=False, default=500)
    status = Column(String, nullable=False, default="ready")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    workspace = relationship("WorkspaceEntity", back_populates="blogs")

    def get_sections(self) -> List[dict]:
        if not self.sections_json:
            return []
        try:
            return json.loads(self.sections_json)
        except Exception:
            return []

    def set_sections(self, sections: List[dict]) -> None:
        self.sections_json = json.dumps(sections)


class ResearchCacheEntity(Base):
    """SQLAlchemy ORM entity for workspace-scoped research caching."""
    __tablename__ = "research_cache"

    id = Column(String, primary_key=True, index=True)
    workspace_id = Column(String, nullable=False, index=True)
    normalized_query = Column(String, nullable=False, index=True)
    research_json = Column(Text, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


def init_db() -> None:
    """Creates database tables for all registered ORM entities if they do not exist."""
    try:
        inspector = inspect(engine)
        if inspector.has_table("workflow_checkpoints"):
            with engine.connect() as conn:
                conn.execute(text("DROP TABLE IF EXISTS workflow_checkpoints"))
                conn.commit()

        if inspector.has_table("blogs"):
            blog_cols = [c["name"] for c in inspector.get_columns("blogs")]
            if "max_word_count" not in blog_cols:
                with engine.connect() as conn:
                    conn.execute(text("DROP TABLE IF EXISTS blogs"))
                    conn.commit()
            elif "min_word_count" not in blog_cols:
                with engine.connect() as conn:
                    conn.execute(text("ALTER TABLE blogs ADD COLUMN min_word_count INTEGER NOT NULL DEFAULT 0"))
                    conn.commit()

        if inspector.has_table("workspaces"):
            columns = [c["name"] for c in inspector.get_columns("workspaces")]
            if "name" not in columns:
                with engine.connect() as conn:
                    conn.execute(text("DROP TABLE IF EXISTS document_versions"))
                    conn.execute(text("DROP TABLE IF EXISTS documents"))
                    conn.execute(text("DROP TABLE IF EXISTS blogs"))
                    conn.execute(text("DROP TABLE IF EXISTS workspaces"))
                    conn.commit()
    except Exception:
        pass

    Base.metadata.create_all(bind=engine)
