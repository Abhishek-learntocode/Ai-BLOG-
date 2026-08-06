# Component Contracts

---

# Research Engine

Must emit

Research Started

Research Finished

Provider Started

Provider Finished

---

# Planner

Must emit

Planner Started

Prompt Built

LLM Started

LLM Finished

Planner Finished

---

# Writer

Must emit

Writer Started

For every section

Section Started

Prompt Built

LLM Started

LLM Finished

Section Finished

Writer Finished

---

# Assembler

Must emit

Assembler Started

Assembler Finished

---

# Trace Collector

Responsibilities

- Start operations
- Finish operations
- Store hierarchy
- Calculate duration

Must Not

- Calculate business metrics.

---

# Analyzer

Responsibilities

Convert traces into

- Latency
- Cost
- Tokens
- Reliability
- Research Metrics

Must Not

Modify traces.