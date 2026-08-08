import uuid
import logging
from datetime import datetime, timezone
from typing import List, Optional

from src.models.domain import Workspace, WorkspaceStatus
from src.models.database import SessionLocal, WorkspaceEntity, ResearchCacheEntity

logger = logging.getLogger(__name__)


class WorkspaceNotFoundError(Exception):
    """Raised when a workspace is not found in database."""
    pass


class WorkspaceService:
    """Service layer managing Workspace domain operations and DB persistence."""

    def create_workspace(self, workspace_name: str) -> Workspace:
        """Creates a workspace given workspace_name. Generates unique workspace_id."""
        ws_name = workspace_name.strip() if (workspace_name and workspace_name.strip()) else "Untitled Workspace"
        workspace_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc)

        session = SessionLocal()
        try:
            entity = WorkspaceEntity(
                id=workspace_id,
                name=ws_name,
                status=WorkspaceStatus.CREATED.value,
                created_at=now,
                updated_at=now
            )
            session.add(entity)
            session.commit()
            return self.get_workspace(workspace_id)
        except Exception as exc:
            session.rollback()
            logger.error(f"Error creating workspace: {exc}")
            raise exc
        finally:
            session.close()

    def delete_workspace(self, workspace_id: str) -> None:
        """Deletes a workspace, its blogs (via ORM cascade), and its research cache entries."""
        session = SessionLocal()
        try:
            entity = session.query(WorkspaceEntity).filter(WorkspaceEntity.id == workspace_id).first()
            if not entity:
                raise WorkspaceNotFoundError(f"Workspace with ID '{workspace_id}' not found.")

            # Delete research cache entries for this workspace
            session.query(ResearchCacheEntity).filter(
                ResearchCacheEntity.workspace_id == workspace_id
            ).delete(synchronize_session=False)

            # Delete workspace (blogs cascade via ORM relationship)
            session.delete(entity)
            session.commit()
            logger.info(f"Deleted workspace '{workspace_id}' and associated data.")
        except WorkspaceNotFoundError:
            raise
        except Exception as exc:
            session.rollback()
            logger.error(f"Error deleting workspace '{workspace_id}': {exc}")
            raise exc
        finally:
            session.close()

    def get_workspace(self, workspace_id: str) -> Workspace:
        """Retrieves a workspace by workspace_id. Raises WorkspaceNotFoundError if missing."""
        session = SessionLocal()
        try:
            entity = session.query(WorkspaceEntity).filter(WorkspaceEntity.id == workspace_id).first()
            if not entity:
                raise WorkspaceNotFoundError(f"Workspace with ID '{workspace_id}' not found.")

            from src.models.domain import Blog, BlogSection
            blogs: List[Blog] = []
            for b_entity in entity.blogs:
                sections_raw = b_entity.get_sections()
                sections = [BlogSection.model_validate(s) for s in sections_raw] if sections_raw else []
                blogs.append(
                    Blog(
                        blog_id=b_entity.id,
                        workspace_id=b_entity.workspace_id,
                        title=b_entity.title,
                        content=b_entity.content or "",
                        sections=sections,
                        min_word_count=b_entity.min_word_count or 0,
                        max_word_count=b_entity.max_word_count,
                        status=b_entity.status,
                        created_at=b_entity.created_at,
                        updated_at=b_entity.updated_at
                    )
                )

            return Workspace(
                workspace_id=entity.id,
                workspace_name=entity.name,
                status=WorkspaceStatus(entity.status) if entity.status in WorkspaceStatus.__members__ else WorkspaceStatus.CREATED,
                created_at=entity.created_at,
                updated_at=entity.updated_at,
                blogs=blogs
            )
        finally:
            session.close()

    def list_workspaces(self) -> List[Workspace]:
        """Returns list of all workspaces."""
        session = SessionLocal()
        try:
            entities = session.query(WorkspaceEntity).all()
            return [self.get_workspace(e.id) for e in entities]
        finally:
            session.close()


# Alias for backward compatibility
WorkspaceRepository = WorkspaceService
