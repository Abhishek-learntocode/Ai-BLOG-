# Architecture

## Scope

Version 9 introduces the Workspace domain.

A workspace represents a user's writing session.

Each workspace owns one generated document.

The AI generation pipeline remains unchanged.

---

# High-Level Architecture

```text
                         User

                           │

                           ▼

                  Streamlit Frontend

                           │

       ┌───────────────────┴────────────────────┐

       ▼                                        ▼

 Workspace Sidebar                      Active Workspace

       │                                        │

       └───────────────────┬────────────────────┘

                           ▼

                      FastAPI API

                           │

                           ▼

                   Workspace Service

                           │

               ┌───────────┴───────────┐

               ▼                       ▼

        Workspace Store          Blog Service

                                        │

                                        ▼

                            Research

                                ↓

                             Planner

                                ↓

                              Writer

                                ↓

                            Assembler

                                ↓

                           Generated Blog
```

---

# Runtime

```text
Create Workspace

↓

Select Workspace

↓

Generate Blog

↓

Store Document

↓

Refresh Sidebar
```

---

# Folder Structure

```text
backend/

src/

├── api/

├── workspace/
│   ├── models.py
│   ├── service.py
│   ├── repository.py
│   └── router.py

├── generation/

├── research/

├── planning/

├── writing/

└── core/
```

---

# Rules

- Workspace owns one document.
- Workspace lifecycle is independent of blog generation.
- BlogService never manages workspaces.
- WorkspaceService never generates blogs.