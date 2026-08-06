# Domain Models

## Scope

This document defines the models exchanged between the frontend and backend.

---

# GenerateBlogRequest

```text
GenerateBlogRequest

query : string
```

Example

```json
{
    "query":"Explain LangGraph"
}
```

---

# GenerateBlogResponse

```text
GenerateBlogResponse

title : string

markdown : string
```

Example

```json
{
    "title":"Understanding LangGraph",
    "markdown":"# ..."
}
```

---

# UI State

```text
BlogSession

query

is_loading

blog_markdown

error
```

---

# Rules

- UI state never stores internal backend models.
- UI state stores only data required for rendering.