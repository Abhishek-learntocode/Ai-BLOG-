# Component Contracts

---

# Research

Input

BlogState

Output

BlogState

Must

- Emit ProviderStarted.
- Emit ProviderFinished.

Must Not

- Calculate latency.
- Calculate token usage.

---

# Planner

Input

BlogState

Output

BlogState

Must

- Emit StageStarted.
- Emit StageFinished.

Must Not

- Compute execution metrics.

---

# Writer

Input

BlogState

Output

BlogState

Must

- Emit SectionStarted.
- Emit SectionFinished.
- Emit LLMStarted.
- Emit LLMFinished.

Must Not

- Aggregate metrics.

---

# Assembler

Input

BlogState

Output

Markdown

Must

- Emit StageStarted.
- Emit StageFinished.

---

# Collector

Purpose

Collect execution events.

Input

ExecutionEvent

Output

ExecutionReport

Responsibilities

- Store events.
- Invoke analyzers.
- Produce final report.

Must Not

- Modify BlogState.