# Architecture

## Scope

Version 6 exposes the blog generation pipeline through REST APIs.

The internal AI pipeline remains unchanged.

The API layer acts as an adapter between HTTP requests and the blog generation pipeline.

---

# High-Level Architecture

```text
                    Client
                      │
               HTTP Request
                      │
                      ▼
             +----------------+
             |    FastAPI     |
             +----------------+
                      │
                      ▼
              +---------------+
              | Blog Service  |
              +---------------+
                      │
                      ▼
                 BlogState
                      │
                      ▼
      Research → Planner → Writer → Assembler
                      │
                      ▼
               Markdown Response
```

---

# Runtime Flow

```text
POST /blogs

↓

Validate Request

↓

BlogService

↓

Research Engine

↓

Planner

↓

Writer

↓

Assembler

↓

HTTP Response
```

---

# Folder Structure

```text
src/

├── api/
│   ├── routes.py
│   ├── schemas.py
│   └── dependencies.py
│
├── core/
│   ├── state.py
│   ├── models.py
│   └── config.py
│
├── research/
├── planning/
├── writing/
├── orchestration/
│   └── blog_service.py
│
└── main.py
```

---

# Pipeline Rules

- API never contains business logic.
- API communicates only with BlogService.
- BlogService owns the pipeline execution.
- Internal models are never exposed directly through the API.