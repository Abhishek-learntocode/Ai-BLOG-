# Architecture

## Scope

Version 9 redesigns the Observability subsystem.

Instead of collecting aggregated metrics directly, the system captures fine-grained execution traces.

Metrics are derived from execution traces after pipeline completion.

---

# High-Level Architecture

```text
                    Blog Service
                         │
                         ▼
                   AI Pipeline
                         │
                  Emits Operations
                         │
                         ▼
                  Trace Collector
                         │
                         ▼
                  Execution Trace
                         │
              ┌──────────┼──────────┐
              ▼          ▼          ▼
        Performance   LLM Usage   Research
              │          │          │
              └──────────┼──────────┘
                         ▼
                 Execution Report
```

---

# Execution Flow

```text
Pipeline Stage

↓

Operation Starts

↓

Operation Ends

↓

Execution Trace

↓

Analyzer

↓

Execution Report
```

---

# Trace Hierarchy

```text
Execution

├── Research
│
│   ├── DuckDuckGo
│   ├── Wikipedia
│   └── Arxiv
│
├── Planner
│
│   ├── Prompt Build
│   ├── LLM Call
│   └── Parse Output
│
├── Writer
│
│   ├── Section 1
│   ├── Section 2
│   └── Section N
│
└── Assembler
```

---

# Rules

- Every operation is traced.
- Metrics are derived from traces.
- Business logic never computes metrics.
- Observability never modifies BlogState.