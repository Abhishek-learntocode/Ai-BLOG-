import threading
from datetime import datetime, timezone
from typing import List, Optional, Dict
from src.workspace.models import Workspace, WorkspaceStatus


class WorkspaceRepository:
    """In-memory thread-safe repository for persisting Workspace data."""

    def __init__(self):
        self._workspaces: Dict[str, Workspace] = {}
        self._lock = threading.Lock()

    def create(self, workspace: Workspace) -> Workspace:
        """Saves a new workspace."""
        with self._lock:
            self._workspaces[workspace.id] = workspace.model_copy(deep=True)
            return self._workspaces[workspace.id]

    def get(self, workspace_id: str) -> Optional[Workspace]:
        """Retrieves a workspace by ID."""
        with self._lock:
            ws = self._workspaces.get(workspace_id)
            return ws.model_copy(deep=True) if ws else None

    def list(self) -> List[Workspace]:
        """Returns all workspaces ordered by creation timestamp (newest first)."""
        with self._lock:
            items = list(self._workspaces.values())
            items.sort(key=lambda w: w.created_at, reverse=True)
            return [w.model_copy(deep=True) for w in items]

    def update(self, workspace: Workspace) -> Workspace:
        """Updates an existing workspace."""
        with self._lock:
            if workspace.id not in self._workspaces:
                raise KeyError(f"Workspace '{workspace.id}' not found.")
            workspace.updated_at = datetime.now(timezone.utc)
            self._workspaces[workspace.id] = workspace.model_copy(deep=True)
            return self._workspaces[workspace.id]

    def delete(self, workspace_id: str) -> bool:
        """Deletes a workspace by ID."""
        with self._lock:
            if workspace_id in self._workspaces:
                del self._workspaces[workspace_id]
                return True
            return False
