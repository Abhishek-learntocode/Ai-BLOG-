# Domain Models

---

# ExecutionEvent

Represents one event emitted by the pipeline.

```text
ExecutionEvent

id

timestamp

stage

event_type

metadata
```

---

# Event Types

```text
ExecutionStarted

ExecutionFinished

StageStarted

StageFinished

ProviderStarted

ProviderFinished

LLMStarted

LLMFinished

SectionStarted

SectionFinished

ErrorOccurred
```

---

# ExecutionReport

```text
ExecutionReport

execution_id

started_at

finished_at

timeline

performance

llm_usage

research

generation

reliability
```

---

# Performance

```text
PerformanceMetrics

total_latency

research_latency

planner_latency

writer_latency

assembler_latency
```

---

# LLM Usage

```text
LLMUsage

prompt_tokens

completion_tokens

total_tokens

estimated_cost
```

---

# Research Metrics

```text
ResearchMetrics

providers_called

providers_successful

providers_failed

documents_retrieved
```

---

# Generation Metrics

```text
GenerationMetrics

sections_planned

sections_generated

word_count

markdown_size
```

---

# Reliability

```text
ReliabilityMetrics

errors

retries

timeouts
```