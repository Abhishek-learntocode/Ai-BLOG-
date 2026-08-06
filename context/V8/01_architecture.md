# Architecture

## Scope

Version 8 enriches the blog generation request.

Users can configure blog generation preferences.

The AI pipeline remains unchanged.

---

# High-Level Architecture

```text
Client

↓

GenerateBlogRequest

↓

Blog Service

↓

BlogState

↓

Research

↓

Planner

↓

Writer

↓

Assembler
```

---

# Request Flow

```text
User Input

↓

GenerateBlogRequest

↓

BlogState

↓

Pipeline

↓

Markdown
```

---

# Rules

- Pipeline stages read generation preferences from BlogState.
- No pipeline stage modifies the original request.