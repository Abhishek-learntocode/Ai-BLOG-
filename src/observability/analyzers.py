import datetime
from typing import Optional, List
from src.observability.collector import TraceCollector
from src.observability.traces import Trace, Operation
from src.observability.events import ExecutionEvent, EventType
from src.observability.execution_report import (
    ExecutionReport,
    PerformanceMetrics,
    LLMUsage,
    ResearchMetrics,
    GenerationMetrics,
    ReliabilityMetrics
)
from src.state.blog_state import BlogState
from src.blog_models import SectionStatus


class ObservabilityAnalyzer:
    """Derives performance metrics, token usage, research stats, generation metrics,
    and reliability scores purely from hierarchical Trace operations.
    """

    def analyze(
        self,
        collector: TraceCollector,
        state: Optional[BlogState] = None,
        final_markdown: str = ""
    ) -> ExecutionReport:
        trace: Trace = collector.trace

        # Derive Metrics from Operations
        performance = self._analyze_performance(trace)
        research = self._analyze_research(trace, state)
        llm_usage, generation = self._analyze_generation(trace, state, final_markdown)
        reliability = self._analyze_reliability(trace)

        # Build legacy timeline from operations for backwards compatibility
        legacy_timeline = self._build_legacy_timeline(trace)

        finished_at = trace.finished_at or datetime.datetime.now(datetime.timezone.utc).isoformat()

        return ExecutionReport(
            execution_id=trace.execution_id,
            started_at=trace.started_at,
            finished_at=finished_at,
            trace=trace,
            timeline=legacy_timeline,
            performance=performance,
            llm_usage=llm_usage,
            research=research,
            generation=generation,
            reliability=reliability
        )

    def _analyze_performance(self, trace: Trace) -> PerformanceMetrics:
        stage_latencies = {}
        for op in trace.operations:
            if op.name in ["Research Engine", "Blog Planner", "Blog Writer", "Markdown Assembler"]:
                stage_latencies[op.stage] = op.duration

        # Fallback to total span duration
        total_lat = 0.0
        if trace.operations:
            root_op = trace.get_root_operations()
            if root_op:
                total_lat = sum(r.duration for r in root_op)
            else:
                total_lat = sum(op.duration for op in trace.operations if not op.parent_id)

        return PerformanceMetrics(
            total_latency=round(total_lat, 2),
            research_latency=round(stage_latencies.get("Research", 0.0), 2),
            planner_latency=round(stage_latencies.get("Planner", 0.0), 2),
            writer_latency=round(stage_latencies.get("Writer", 0.0), 2),
            assembler_latency=round(stage_latencies.get("Assembler", 0.0), 2)
        )

    def _analyze_research(self, trace: Trace, state: Optional[BlogState]) -> ResearchMetrics:
        provider_ops = [op for op in trace.operations if op.stage == "Research" and op.component]
        called = len(provider_ops)
        successful = sum(1 for op in provider_ops if op.status == "success")
        failed = sum(1 for op in provider_ops if op.status == "failed")
        docs_count = len(state.research_context.results) if (state and state.research_context) else 0

        return ResearchMetrics(
            providers_called=called,
            providers_successful=successful,
            providers_failed=failed,
            documents_retrieved=docs_count
        )

    def _analyze_generation(self, trace: Trace, state: Optional[BlogState], final_markdown: str) -> tuple[LLMUsage, GenerationMetrics]:
        llm_ops = [op for op in trace.operations if "LLM Call" in op.name or op.name == "LLM Call"]
        
        total_prompt_tokens = sum(op.metadata.get("prompt_tokens", 0) for op in llm_ops)
        total_completion_tokens = sum(op.metadata.get("completion_tokens", 0) for op in llm_ops)

        # If prompt_tokens not directly measured, estimate from prompt_length (~4 chars/token)
        if total_prompt_tokens == 0:
            prompt_chars = sum(op.metadata.get("prompt_length", 0) for op in llm_ops)
            total_prompt_tokens = prompt_chars // 4

        if total_completion_tokens == 0:
            resp_chars = sum(op.metadata.get("response_length", 0) for op in llm_ops)
            total_completion_tokens = resp_chars // 4

        total_tokens = total_prompt_tokens + total_completion_tokens

        llm_usage = LLMUsage(
            prompt_tokens=total_prompt_tokens,
            completion_tokens=total_completion_tokens,
            total_tokens=total_tokens,
            estimated_cost=0.0  # 0.0 for local Ollama
        )

        sections_planned = len(state.blueprint.sections) if (state and state.blueprint) else 0
        sections_generated = sum(1 for s in state.blueprint.sections if s.status == SectionStatus.COMPLETED) if (state and state.blueprint) else 0
        word_count = len(final_markdown.split()) if final_markdown else 0
        markdown_size = len(final_markdown.encode("utf-8")) if final_markdown else 0

        generation = GenerationMetrics(
            sections_planned=sections_planned,
            sections_generated=sections_generated,
            word_count=word_count,
            markdown_size=markdown_size
        )

        return llm_usage, generation

    def _analyze_reliability(self, trace: Trace) -> ReliabilityMetrics:
        errors = sum(1 for op in trace.operations if op.status == "failed")
        return ReliabilityMetrics(
            errors=errors,
            retries=0,
            timeouts=0
        )

    def _build_legacy_timeline(self, trace: Trace) -> List[ExecutionEvent]:
        timeline = []
        for op in trace.operations:
            ev_start = ExecutionEvent(
                id=f"{op.id}-start",
                timestamp=op.started_at,
                stage=op.stage,
                event_type=EventType.StageStarted if "Engine" in op.name or "Planner" in op.name or "Writer" in op.name else EventType.LLMStarted,
                metadata={"operation": op.name, **op.metadata}
            )
            timeline.append(ev_start)

            if op.finished_at:
                ev_finish = ExecutionEvent(
                    id=f"{op.id}-finish",
                    timestamp=op.finished_at,
                    stage=op.stage,
                    event_type=EventType.StageFinished if "Engine" in op.name or "Planner" in op.name or "Writer" in op.name else EventType.LLMFinished,
                    metadata={"operation": op.name, "duration": op.duration, "status": op.status, **op.metadata}
                )
                timeline.append(ev_finish)
        return timeline
