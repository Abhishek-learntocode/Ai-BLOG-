import time
import datetime
from typing import List, Dict, Any, Optional
from contextlib import contextmanager
from src.observability.traces import Trace, Operation


class TraceCollector:
    """TraceCollector manages the lifecycle of hierarchical Operations within a Trace."""

    def __init__(self, execution_id: Optional[str] = None):
        self.trace = Trace(execution_id=execution_id) if execution_id else Trace()
        self._active_stack: List[Operation] = []

    @property
    def execution_id(self) -> str:
        return self.trace.execution_id

    def start_operation(
        self,
        name: str,
        stage: str,
        component: str = "",
        parent_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Operation:
        """Starts and appends a new Operation, automatically linking parent_id if nested."""
        resolved_parent_id = parent_id
        if not resolved_parent_id and self._active_stack:
            resolved_parent_id = self._active_stack[-1].id

        op = Operation(
            name=name,
            stage=stage,
            component=component,
            parent_id=resolved_parent_id,
            metadata=metadata or {}
        )
        self.trace.operations.append(op)
        self._active_stack.append(op)
        return op

    def finish_operation(
        self,
        operation: Operation,
        status: str = "success",
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Finishes an Operation, calculates duration, updates status, and pops stack."""
        finish_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
        operation.finished_at = finish_iso
        operation.status = status

        if metadata:
            operation.metadata.update(metadata)

        # Calculate duration in seconds
        try:
            start_dt = datetime.datetime.fromisoformat(operation.started_at)
            finish_dt = datetime.datetime.fromisoformat(finish_iso)
            operation.duration = round((finish_dt - start_dt).total_seconds(), 4)
        except Exception:
            operation.duration = 0.0

        # Remove from active parent stack
        if self._active_stack and self._active_stack[-1].id == operation.id:
            self._active_stack.pop()
        elif operation in self._active_stack:
            self._active_stack.remove(operation)

    @contextmanager
    def operation(
        self,
        name: str,
        stage: str,
        component: str = "",
        parent_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Context manager for cleanly tracing operations with 'with' statements."""
        op = self.start_operation(name, stage, component, parent_id=parent_id, metadata=metadata)
        try:
            yield op
            self.finish_operation(op, status="success")
        except Exception as exc:
            self.finish_operation(op, status="failed", metadata={"error": str(exc)})
            raise exc

    def finish(self) -> None:
        """Marks the entire Trace as finished."""
        self.trace.finished_at = datetime.datetime.now(datetime.timezone.utc).isoformat()


# Alias for backward compatibility
EventCollector = TraceCollector
