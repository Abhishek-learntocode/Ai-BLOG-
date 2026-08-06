from typing import List, Optional
from pydantic import BaseModel, Field
from src.observability.traces import Trace, Operation
from src.observability.events import ExecutionEvent


class PerformanceMetrics(BaseModel):
    """Performance & latency breakdown derived from operation traces (seconds)."""
    total_latency: float = Field(default=0.0, description="Total trace execution duration in seconds.")
    research_latency: float = Field(default=0.0, description="Research stage duration.")
    planner_latency: float = Field(default=0.0, description="Planning stage duration.")
    writer_latency: float = Field(default=0.0, description="Writing stage duration.")
    assembler_latency: float = Field(default=0.0, description="Markdown assembly duration.")


class LLMUsage(BaseModel):
    """Token usage and estimated cost metrics derived from LLM operations."""
    prompt_tokens: int = Field(default=0, description="Total prompt tokens sent.")
    completion_tokens: int = Field(default=0, description="Total completion tokens generated.")
    total_tokens: int = Field(default=0, description="Sum of prompt and completion tokens.")
    estimated_cost: float = Field(default=0.0, description="Estimated cost in USD (0.0 for local Ollama).")


class ResearchMetrics(BaseModel):
    """Telemetry metrics derived from research operations."""
    providers_called: int = Field(default=0, description="Total research providers queried.")
    providers_successful: int = Field(default=0, description="Number of successful provider operations.")
    providers_failed: int = Field(default=0, description="Number of failed provider operations.")
    documents_retrieved: int = Field(default=0, description="Total research documents retrieved.")


class GenerationMetrics(BaseModel):
    """Metrics for blog generation output."""
    sections_planned: int = Field(default=0, description="Number of sections planned.")
    sections_generated: int = Field(default=0, description="Number of sections successfully generated.")
    word_count: int = Field(default=0, description="Total word count of generated Markdown.")
    markdown_size: int = Field(default=0, description="Byte size of final Markdown blog.")


class ReliabilityMetrics(BaseModel):
    """Pipeline error and reliability metrics."""
    errors: int = Field(default=0, description="Total errors encountered.")
    retries: int = Field(default=0, description="Number of retries attempted.")
    timeouts: int = Field(default=0, description="Number of timeouts.")


class ExecutionReport(BaseModel):
    """Immutable execution report containing derived metrics and Trace timeline."""
    execution_id: str = Field(description="Unique pipeline execution run ID.")
    started_at: str = Field(description="ISO 8601 timestamp when pipeline execution started.")
    finished_at: str = Field(description="ISO 8601 timestamp when pipeline execution finished.")
    trace: Optional[Trace] = Field(default=None, description="Hierarchical Trace object.")
    timeline: List[ExecutionEvent] = Field(default_factory=list, description="Flat event timeline for backward compatibility.")
    performance: PerformanceMetrics = Field(default_factory=PerformanceMetrics)
    llm_usage: LLMUsage = Field(default_factory=LLMUsage)
    research: ResearchMetrics = Field(default_factory=ResearchMetrics)
    generation: GenerationMetrics = Field(default_factory=GenerationMetrics)
    reliability: ReliabilityMetrics = Field(default_factory=ReliabilityMetrics)
