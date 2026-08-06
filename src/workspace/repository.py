import logging
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from src.persistence.session import SessionLocal
from src.persistence.models import WorkspaceEntity, DocumentEntity
from src.workspace.models import Workspace, WorkspaceStatus, Document, DocumentType, Section
from src.state.blog_state import BlogState

logger = logging.getLogger(__name__)


class WorkspaceRepository:
    """SQLAlchemy persistent repository for managing Workspace and Document entities."""

    def __init__(self, session_factory=SessionLocal):
        self.session_factory = session_factory

    def _entity_to_domain(self, entity: WorkspaceEntity) -> Workspace:
        """Converts ORM WorkspaceEntity to domain Workspace model, strongly parsing BlogState and Sections."""
        doc_domain: Optional[Document] = None

        # Find active document or latest document associated with workspace
        doc_entity: Optional[DocumentEntity] = None
        if entity.documents:
            if entity.active_document_id:
                doc_entity = next((d for d in entity.documents if d.id == entity.active_document_id), None)
            if not doc_entity:
                doc_entity = entity.documents[-1]

        if doc_entity:
            blog_state: Optional[BlogState] = None
            if doc_entity.blog_state_json and doc_entity.blog_state_json.strip():
                try:
                    # Strongly parse JSON string into BlogState Pydantic model
                    blog_state = BlogState.model_validate_json(doc_entity.blog_state_json)
                except Exception as exc:
                    logger.error(f"Failed to deserialize BlogState JSON for document '{doc_entity.id}': {exc}")

            sections: List[Section] = []
            if doc_entity.sections_json and doc_entity.sections_json.strip():
                try:
                    import json
                    sec_list = json.loads(doc_entity.sections_json)
                    sections = [Section.model_validate(s) for s in sec_list]
                except Exception as exc:
                    logger.error(f"Failed to deserialize sections_json for document '{doc_entity.id}': {exc}")

            # Fallback to blueprint sections if sections is empty
            if not sections and blog_state and blog_state.blueprint:
                for idx, sec in enumerate(blog_state.blueprint.sections, 1):
                    sections.append(
                        Section(
                            id=sec.id or f"section-{idx}",
                            title=sec.heading,
                            content=sec.generated_content,
                            order=idx
                        )
                    )

            doc_domain = Document(
                id=doc_entity.id,
                workspace_id=doc_entity.workspace_id,
                type=DocumentType(doc_entity.type) if doc_entity.type else DocumentType.BLOG,
                sections=sections,
                state=blog_state,
                rendered_content=doc_entity.rendered_markdown or "",
                generated_at=doc_entity.created_at,
                updated_at=doc_entity.updated_at
            )

        return Workspace(
            id=entity.id,
            title=entity.title,
            status=WorkspaceStatus(entity.status) if entity.status else WorkspaceStatus.CREATED,
            active_document_id=entity.active_document_id,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            document=doc_domain
        )

    def create(self, workspace: Workspace) -> Workspace:
        """Persists a new Workspace in SQLite database."""
        session: Session = self.session_factory()
        try:
            import json
            entity = WorkspaceEntity(
                id=workspace.id,
                title=workspace.title,
                status=workspace.status.value if isinstance(workspace.status, WorkspaceStatus) else str(workspace.status),
                active_document_id=workspace.active_document_id,
                created_at=workspace.created_at,
                updated_at=workspace.updated_at
            )
            session.add(entity)

            if workspace.document:
                doc_state_json = (
                    workspace.document.state.model_dump_json()
                    if workspace.document.state
                    else None
                )
                sections_json = (
                    json.dumps([s.model_dump(mode="json") for s in workspace.document.sections])
                    if workspace.document.sections
                    else None
                )
                doc_entity = DocumentEntity(
                    id=workspace.document.id,
                    workspace_id=workspace.id,
                    type=workspace.document.type.value if isinstance(workspace.document.type, DocumentType) else str(workspace.document.type),
                    sections_json=sections_json,
                    blog_state_json=doc_state_json,
                    rendered_markdown=workspace.document.rendered_content or "",
                    created_at=workspace.document.generated_at,
                    updated_at=workspace.document.updated_at
                )
                session.add(doc_entity)
                entity.active_document_id = doc_entity.id

            session.commit()
            session.refresh(entity)
            return self._entity_to_domain(entity)
        except Exception as exc:
            session.rollback()
            logger.error(f"Error creating workspace entity: {exc}")
            raise exc
        finally:
            session.close()

    def get(self, workspace_id: str) -> Optional[Workspace]:
        """Retrieves Workspace domain model from SQLite database by ID."""
        session: Session = self.session_factory()
        try:
            entity = session.query(WorkspaceEntity).filter(WorkspaceEntity.id == workspace_id).first()
            if not entity:
                return None
            return self._entity_to_domain(entity)
        finally:
            session.close()

    def list(self) -> List[Workspace]:
        """Lists all Workspace domain models ordered by created_at descending."""
        session: Session = self.session_factory()
        try:
            entities = session.query(WorkspaceEntity).order_by(WorkspaceEntity.created_at.desc()).all()
            return [self._entity_to_domain(e) for e in entities]
        finally:
            session.close()

    def update(self, workspace: Workspace) -> Workspace:
        """Updates an existing Workspace and its document entity in SQLite database."""
        session: Session = self.session_factory()
        try:
            import json
            entity = session.query(WorkspaceEntity).filter(WorkspaceEntity.id == workspace.id).first()
            if not entity:
                raise KeyError(f"Workspace '{workspace.id}' not found in database.")

            entity.title = workspace.title
            entity.status = workspace.status.value if isinstance(workspace.status, WorkspaceStatus) else str(workspace.status)
            entity.updated_at = datetime.now(timezone.utc)

            if workspace.document:
                doc_entity = session.query(DocumentEntity).filter(DocumentEntity.id == workspace.document.id).first()
                doc_state_json = (
                    workspace.document.state.model_dump_json()
                    if workspace.document.state
                    else None
                )
                sections_json = (
                    json.dumps([s.model_dump(mode="json") for s in workspace.document.sections])
                    if workspace.document.sections
                    else None
                )

                if doc_entity:
                    doc_entity.sections_json = sections_json
                    doc_entity.blog_state_json = doc_state_json
                    doc_entity.rendered_markdown = workspace.document.rendered_content or ""
                    doc_entity.updated_at = datetime.now(timezone.utc)
                else:
                    doc_entity = DocumentEntity(
                        id=workspace.document.id,
                        workspace_id=workspace.id,
                        type=workspace.document.type.value if isinstance(workspace.document.type, DocumentType) else str(workspace.document.type),
                        sections_json=sections_json,
                        blog_state_json=doc_state_json,
                        rendered_markdown=workspace.document.rendered_content or "",
                        created_at=workspace.document.generated_at,
                        updated_at=datetime.now(timezone.utc)
                    )
                    session.add(doc_entity)

                entity.active_document_id = workspace.document.id
            elif workspace.active_document_id:
                entity.active_document_id = workspace.active_document_id

            session.commit()
            session.refresh(entity)
            return self._entity_to_domain(entity)
        except Exception as exc:
            session.rollback()
            logger.error(f"Error updating workspace entity '{workspace.id}': {exc}")
            raise exc
        finally:
            session.close()

    def delete(self, workspace_id: str) -> bool:
        """Deletes Workspace entity by ID (cascading deletes associated documents)."""
        session: Session = self.session_factory()
        try:
            entity = session.query(WorkspaceEntity).filter(WorkspaceEntity.id == workspace_id).first()
            if entity:
                session.delete(entity)
                session.commit()
                return True
            return False
        except Exception as exc:
            session.rollback()
            logger.error(f"Error deleting workspace entity '{workspace_id}': {exc}")
            raise exc
        finally:
            session.close()
