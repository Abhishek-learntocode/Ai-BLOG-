import json
import uuid
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from src.persistence.session import SessionLocal
from src.persistence.models import WorkspaceEntity, DocumentEntity, DocumentVersionEntity
from src.shared.logging import get_logger
from src.shared.utils import utc_now
from src.workspace.models import Workspace, WorkspaceStatus, Document, DocumentType, Section
from src.state.blog_state import BlogState

logger = get_logger(__name__)


class WorkspaceRepository:
    """SQLAlchemy persistent repository for managing Workspace, Document, and DocumentVersion entities."""

    def __init__(self, session_factory=SessionLocal):
        self.session_factory = session_factory

    def _doc_entity_to_domain(self, doc_entity: DocumentEntity) -> Document:
        """Helper converting ORM DocumentEntity to domain Document model."""
        blog_state: Optional[BlogState] = None
        if doc_entity.blog_state_json and doc_entity.blog_state_json.strip():
            try:
                blog_state = BlogState.model_validate_json(doc_entity.blog_state_json)
            except Exception as exc:
                logger.error(f"Failed to deserialize BlogState JSON for document '{doc_entity.id}': {exc}")

        sections: List[Section] = []
        if doc_entity.sections_json and doc_entity.sections_json.strip():
            try:
                sec_list = json.loads(doc_entity.sections_json)
                sections = [Section.model_validate(s) for s in sec_list]
            except Exception as exc:
                logger.error(f"Failed to deserialize sections_json for document '{doc_entity.id}': {exc}")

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

        doc_title = (
            blog_state.blueprint.title
            if (blog_state and blog_state.blueprint and blog_state.blueprint.title)
            else (blog_state.query if (blog_state and blog_state.query) else "Untitled Blog")
        )

        return Document(
            id=doc_entity.id,
            title=doc_title,
            workspace_id=doc_entity.workspace_id,
            type=DocumentType(doc_entity.type) if doc_entity.type else DocumentType.BLOG,
            sections=sections,
            state=blog_state,
            rendered_content=doc_entity.rendered_markdown or "",
            generated_at=doc_entity.created_at,
            updated_at=doc_entity.updated_at
        )

    def _entity_to_domain(self, entity: WorkspaceEntity) -> Workspace:
        """Converts ORM WorkspaceEntity to domain Workspace model with full multi-document collection."""
        documents_domain: List[Document] = []
        active_doc_domain: Optional[Document] = None

        if entity.documents:
            # Map all document entities to domain models
            documents_domain = [self._doc_entity_to_domain(d) for d in entity.documents]
            # Order documents by updated_at descending (newest updated first)
            documents_domain.sort(key=lambda d: d.updated_at, reverse=True)

            if entity.active_document_id:
                active_doc_domain = next((d for d in documents_domain if d.id == entity.active_document_id), None)
            if not active_doc_domain and documents_domain:
                active_doc_domain = documents_domain[0]

        return Workspace(
            id=entity.id,
            title=entity.title,
            status=WorkspaceStatus(entity.status) if entity.status else WorkspaceStatus.CREATED,
            active_document_id=entity.active_document_id or (active_doc_domain.id if active_doc_domain else None),
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            documents=documents_domain,
            document=active_doc_domain
        )

    def create(self, workspace: Workspace) -> Workspace:
        """Persists a new Workspace in SQLite database with initial document version snapshot."""
        session: Session = self.session_factory()
        try:
            entity = WorkspaceEntity(
                id=workspace.id,
                title=workspace.title,
                status=workspace.status.value if isinstance(workspace.status, WorkspaceStatus) else str(workspace.status),
                active_document_id=workspace.active_document_id,
                created_at=workspace.created_at or utc_now(),
                updated_at=workspace.updated_at or utc_now()
            )
            session.add(entity)

            # Persist initial document list or primary active document
            target_docs = workspace.documents if workspace.documents else ([workspace.document] if workspace.document else [])
            for doc in target_docs:
                if not doc:
                    continue
                doc_state_json = doc.state.model_dump_json() if doc.state else None
                sections_json = json.dumps([s.model_dump(mode="json") for s in doc.sections]) if doc.sections else None
                doc_entity = DocumentEntity(
                    id=doc.id,
                    workspace_id=workspace.id,
                    type=doc.type.value if isinstance(doc.type, DocumentType) else str(doc.type),
                    sections_json=sections_json,
                    blog_state_json=doc_state_json,
                    rendered_markdown=doc.rendered_content or "",
                    created_at=doc.generated_at or utc_now(),
                    updated_at=doc.updated_at or utc_now()
                )
                session.add(doc_entity)
                if not entity.active_document_id:
                    entity.active_document_id = doc_entity.id

                # Create initial version entry
                version_entity = DocumentVersionEntity(
                    id=str(uuid.uuid4()),
                    document_id=doc_entity.id,
                    version_number=1,
                    sections_json=sections_json,
                    blog_state_json=doc_state_json,
                    rendered_markdown=doc.rendered_content or "",
                    created_at=utc_now()
                )
                session.add(version_entity)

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
        """Lists all Workspace domain models ordered by updated_at descending."""
        session: Session = self.session_factory()
        try:
            entities = session.query(WorkspaceEntity).order_by(WorkspaceEntity.updated_at.desc()).all()
            return [self._entity_to_domain(e) for e in entities]
        finally:
            session.close()

    def update(self, workspace: Workspace) -> Workspace:
        """Updates an existing Workspace and creates a new DocumentVersionEntity snapshot."""
        session: Session = self.session_factory()
        try:
            entity = session.query(WorkspaceEntity).filter(WorkspaceEntity.id == workspace.id).first()
            if not entity:
                raise KeyError(f"Workspace '{workspace.id}' not found in database.")

            entity.title = workspace.title
            entity.status = workspace.status.value if isinstance(workspace.status, WorkspaceStatus) else str(workspace.status)
            entity.updated_at = utc_now()

            target_docs = workspace.documents if workspace.documents else ([workspace.document] if workspace.document else [])
            for doc in target_docs:
                if not doc:
                    continue
                doc_entity = session.query(DocumentEntity).filter(DocumentEntity.id == doc.id).first()
                doc_state_json = doc.state.model_dump_json() if doc.state else None
                sections_json = json.dumps([s.model_dump(mode="json") for s in doc.sections]) if doc.sections else None

                if doc_entity:
                    doc_entity.sections_json = sections_json
                    doc_entity.blog_state_json = doc_state_json
                    doc_entity.rendered_markdown = doc.rendered_content or ""
                    doc_entity.updated_at = utc_now()
                else:
                    doc_entity = DocumentEntity(
                        id=doc.id,
                        workspace_id=workspace.id,
                        type=doc.type.value if isinstance(doc.type, DocumentType) else str(doc.type),
                        sections_json=sections_json,
                        blog_state_json=doc_state_json,
                        rendered_markdown=doc.rendered_content or "",
                        created_at=doc.generated_at or utc_now(),
                        updated_at=utc_now()
                    )
                    session.add(doc_entity)

                # Create version snapshot for this document update
                version_count = session.query(DocumentVersionEntity).filter(DocumentVersionEntity.document_id == doc.id).count()
                version_entity = DocumentVersionEntity(
                    id=str(uuid.uuid4()),
                    document_id=doc.id,
                    version_number=version_count + 1,
                    sections_json=sections_json,
                    blog_state_json=doc_state_json,
                    rendered_markdown=doc.rendered_content or "",
                    created_at=utc_now()
                )
                session.add(version_entity)

            if workspace.active_document_id:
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

    def get_document_versions(self, workspace_id: str) -> List[Dict[str, Any]]:
        """Retrieves historical document version records for active document in workspace."""
        session: Session = self.session_factory()
        try:
            entity = session.query(WorkspaceEntity).filter(WorkspaceEntity.id == workspace_id).first()
            if not entity or not entity.active_document_id:
                return []

            version_entities = (
                session.query(DocumentVersionEntity)
                .filter(DocumentVersionEntity.document_id == entity.active_document_id)
                .order_by(DocumentVersionEntity.version_number.desc())
                .all()
            )

            return [
                {
                    "id": v.id,
                    "document_id": v.document_id,
                    "version_number": v.version_number,
                    "rendered_markdown": v.rendered_markdown,
                    "created_at": v.created_at,
                }
                for v in version_entities
            ]
        finally:
            session.close()

    def delete(self, workspace_id: str) -> bool:
        """Deletes Workspace entity by ID (cascading deletes associated documents and version history)."""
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
