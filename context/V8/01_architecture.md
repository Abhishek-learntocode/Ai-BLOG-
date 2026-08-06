# Architecture

## Scope

Version 8 introduces the Observability subsystem.

The purpose of this subsystem is to capture everything that happens during one AI execution without affecting business logic.

Pipeline components emit events.

The observability subsystem collects those events and produces an ExecutionReport.

---

# High-Level Architecture

```text
                          Client
                            │
                            ▼
                     Streamlit Frontend
                            │
                            ▼
                         FastAPI
                            │
                            ▼
                      Blog Service
                            │
       ┌────────────────────┼────────────────────┐
       ▼                    ▼                    ▼
  AI Pipeline          Blog State        Observability
       │                                         │
       └────────────────────┬────────────────────┘
                            ▼
                    Execution Report
                            │
                            ▼
                     HTTP Response
```

---

# AI Pipeline

```text
Research

↓

Planner

↓

Writer

↓

Assembler
```

---

# Observability

```text
Execution Events

↓

Collector

↓

Analyzers

↓

Execution Report
```

---

# Folder Structure

```text
backend/

src/

├── api/

├── core/

├── observability/
│   ├── collector.py
│   ├── events.py
│   ├── analyzers.py
│   ├── execution_report.py
│   └── dashboard.py

├── research/

├── planning/

├── writing/

└── orchestration/
```

---

# Rules

- Business logic never computes metrics.
- Pipeline stages emit execution events.
- Observability owns execution analytics.
- ExecutionReport is immutable after generation.