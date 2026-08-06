import datetime
import uuid
from enum import Enum
from typing import Dict, Any, Optional
from pydantic import BaseModel, Field


class EventType(str, Enum):
    """Supported pipeline execution event types."""
    ExecutionStarted = "ExecutionStarted"
    ExecutionFinished = "ExecutionFinished"
    StageStarted = "StageStarted"
    StageFinished = "StageFinished"
    ProviderStarted = "ProviderStarted"
    ProviderFinished = "ProviderFinished"
    LLMStarted = "LLMStarted"
    LLMFinished = "LLMFinished"
    SectionStarted = "SectionStarted"
    SectionFinished = "SectionFinished"
    ErrorOccurred = "ErrorOccurred"


class ExecutionEvent(BaseModel):
    """Represents a single telemetry event emitted during pipeline execution."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique event identifier.")
    timestamp: str = Field(
        default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(),
        description="ISO 8601 timestamp when event occurred."
    )
    stage: str = Field(description="Pipeline stage or component name (e.g. Research, Planner, Writer, Assembler).")
    event_type: EventType = Field(description="Category of event emitted.")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Arbitrary metadata attributes.")
