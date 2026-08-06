# Domain Models

---

# Workspace

```text
Workspace

id

title

status

active_document_id

created_at

updated_at
```

---

# Document

```text
Document

id

workspace_id

type

blog_state

rendered_markdown

created_at

updated_at
```

---

# Persistence Models

## WorkspaceEntity

Database representation of Workspace.

---

## DocumentEntity

Database representation of Document.

---

# Relationships

```text
Workspace

↓

Document

↓

BlogState
```

---

# Rules

- Domain models must not inherit from ORM models.
- ORM models exist only inside the persistence layer.
- BlogState is serialized as JSON.