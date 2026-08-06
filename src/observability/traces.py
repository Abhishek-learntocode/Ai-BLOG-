import uuid
import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class Operation(BaseModel):
    """Represents a single unit of work in a hierarchical execution trace."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique operation identifier.")
    parent_id: Optional[str] = Field(default=None, description="Parent operation ID for nested operations.")
    name: str = Field(description="Name of the operation (e.g. 'DuckDuckGo Search', 'Prompt Build', 'LLM Call').")
    stage: str = Field(description="Pipeline stage (e.g. Research, Planner, Writer, Assembler).")
    component: str = Field(default="", description="Sub-component or provider name.")
    started_at: str = Field(
        default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(),
        description="ISO 8601 start timestamp."
    )
    finished_at: Optional[str] = Field(default=None, description="ISO 8601 finish timestamp.")
    duration: float = Field(default=0.0, description="Duration in seconds.")
    status: str = Field(default="running", description="Operation status (running, success, failed).")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Arbitrary operation metadata attributes.")


class LLMOperation(BaseModel):
    """Specialized model for LLM call operation telemetry."""
    model: str
    provider: str = "Ollama"
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cost: float = 0.0
    latency: float = 0.0
    temperature: float = 0.7
    finish_reason: str = "stop"


class ResearchOperation(BaseModel):
    """Specialized model for research provider operation telemetry."""
    provider: str
    query: str
    documents: int = 0
    latency: float = 0.0
    status: str = "success"


class SectionOperation(BaseModel):
    """Specialized model for section writing operation telemetry."""
    section_id: str
    heading: str
    latency: float = 0.0
    word_count: int = 0
    tokens: int = 0
    cost: float = 0.0


class Trace(BaseModel):
    """Core hierarchical execution trace model.
    
    CRITICAL REQUIREMENT: Named 'Trace' (not ExecutionTrace).
    """
    execution_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique execution run ID.")
    started_at: str = Field(
        default_factory=lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(),
        description="ISO 8601 trace start timestamp."
    )
    finished_at: Optional[str] = Field(default=None, description="ISO 8601 trace finish timestamp.")
    operations: List[Operation] = Field(default_factory=list, description="Hierarchical operations timeline.")

    def get_root_operations(self) -> List[Operation]:
        """Returns top-level operations (where parent_id is None)."""
        return [op for op in self.operations if op.parent_id is None]

    def get_children(self, parent_id: str) -> List[Operation]:
        """Returns direct child operations for a given parent_id."""
        return [op for op in self.operations if op.parent_id == parent_id]


# Backward-compatibility alias
ExecutionTrace = Trace
