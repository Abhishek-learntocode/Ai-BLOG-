# Architecture

## Scope

Version 5 introduces a state-driven pipeline.

Instead of passing different objects between pipeline stages, a single `BlogState`
flows through the entire workflow and is progressively enriched.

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
                       ▼
                  BlogState
                       │
                       ▼
                +--------------+
                |   Planner    |
                +--------------+
                       │
                       ▼
                  BlogState
                       │
                       ▼
                +--------------+
                |    Writer    |
                +--------------+
                       │
                       ▼
                  BlogState
                       │
                       ▼
                +--------------+
                |  Assembler   |
                +--------------+
                       │
                       ▼
                 Markdown Blog
```

---

# Runtime Flow

```text
User Query

↓

Initialize BlogState

↓

Research Engine

↓

Planner

↓

Writer

↓

Assembler

↓

Markdown
```

---

# Folder Structure

```text
src/

├── main.py
├── config.py
├── blog_generator.py
│
├── state/
│   └── blog_state.py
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
├── planner/
│   └── blog_planner.py
│
├── writer/
│   └── blog_writer.py
│
├── assembler/
│   └── markdown_assembler.py
│
└── prompts/
    ├── planner_prompt.py
    └── section_writer_prompt.py
```

---

# Pipeline Stages

## Research Engine

Input

- BlogState

Output

- BlogState

Adds

- ResearchContext

---

## Planner

Input

- BlogState

Output

- BlogState

Adds

- BlogBlueprint

---

## Writer

Input

- BlogState

Output

- BlogState

Adds

- Generated section content

---

## Assembler

Input

- BlogState

Output

- Markdown

Converts the final BlogState into Markdown.

---

# Pipeline Rules

- Every stage accepts BlogState.
- Every stage enriches BlogState.
- Stages never remove existing information.
- Only the Assembler produces Markdown.