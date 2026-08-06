# Architecture

## Scope

Version 4 introduces online research capabilities.

The system now performs research before planning the blog.

The Planner and Writer remain unchanged in their responsibilities.

---

# High-Level Architecture

```text
                     User
                       │
                       ▼
                     Query
                       │
                       ▼
               +----------------+
               | Research Engine|
               +----------------+
                       │
               ResearchContext
                 │           │
                 ▼           ▼
          +-------------+ +-------------+
          |   Planner   | |   Writer    |
          +-------------+ +-------------+
                 │
                 ▼
          BlogBlueprint
                 │
                 ▼
            Markdown Blog
```

---

# Runtime Flow

```text
User Query

↓

Research Engine

↓

ResearchContext

↓

Planner

↓

BlogBlueprint

↓

Writer

↓

Markdown

↓

Save Blog
```

---

# Folder Structure

```text
src/

├── main.py
├── config.py
├── blog_generator.py
├── blog_models.py
├── blog_planner.py
├── blog_writer.py
│
├── research/
│   ├── research_engine.py
│   ├── research_models.py
│   └── providers/
│       ├── base_provider.py
│       ├── duckduckgo_provider.py
│       ├── wikipedia_provider.py
│       └── arxiv_provider.py
│
└── prompts/
    ├── planner_prompt.py
    └── writer_prompt.py
```

---

# Pipeline Stages

## Stage 1 — Research Engine

Input

- Query

Output

- ResearchContext

Purpose

Collect relevant information from all research providers.

---

## Stage 2 — Planner

Input

- Query
- ResearchContext

Output

- BlogBlueprint

Purpose

Create the blog structure.

---

## Stage 3 — Writer

Input

- Query
- ResearchContext
- BlogBlueprint

Output

- Markdown

Purpose

Generate the final blog.

---

# Pipeline Rules

- Every stage has a single responsibility.
- Stages communicate only through domain models.
- Research Engine always executes before Planner.
- Planner always executes before Writer.
- Components never modify another component's output.

## Research Rules

- The Research Engine is the only component allowed to communicate with external knowledge sources.
- All providers must return normalized `ResearchResult` objects.
- Planner and Writer must never call research providers directly.
- Adding a new provider must require changes only inside the `research/providers/` package and the `ResearchEngine`.