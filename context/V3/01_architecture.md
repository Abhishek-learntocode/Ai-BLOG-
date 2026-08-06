# Architecture

## Scope

This document defines the architecture for Version 3.

Version 3 migrates the project from a custom HTTP-based LLM client to the LangChain framework.

The overall pipeline remains unchanged.

---

# High-Level Architecture

```text
                User
                  │
                  ▼
                Query
                  │
                  ▼
          +---------------+
          | BlogGenerator |
          +---------------+
                  │
        ┌─────────┴─────────┐
        ▼                   ▼
 +---------------+   +---------------+
 | BlogPlanner   |   | BlogWriter    |
 +---------------+   +---------------+
        │                   ▲
        │                   │
        ▼                   │
   BlogBlueprint────────────┘
                  │
                  ▼
            Markdown Blog
```

---

# Runtime Flow

```text
User Query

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
└── prompts/
    ├── __init__.py
    ├── planner_prompt.py
    └── writer_prompt.py
```

---

# Dependency Rules

- `BlogGenerator` orchestrates the pipeline.
- `BlogPlanner` generates the `BlogBlueprint`.
- `BlogWriter` generates the Markdown blog.
- Planner and Writer must not depend on each other.
- Components communicate only through domain models.

---

# Technology

- LangChain
- ChatOllama
- ChatPromptTemplate
- Pydantic Structured Output

---

# Invariants

- Planner must never generate Markdown.
- Writer must never modify the BlogBlueprint.
- BlogGenerator coordinates the workflow only.