# Domain Models

---

# Workspace

Represents one writing workspace.

```text
Workspace

id

title

status

created_at

updated_at

document
```

---

# WorkspaceStatus

```text
CREATED

GENERATING

READY

FAILED

ARCHIVED
```

---

# Document

Represents the generated artifact.

```text
Document

id

type

state

rendered_content

generated_at
```

---

# DocumentType

```text
BLOG
```

Future versions may introduce additional document types.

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

- Workspace owns exactly one document.
- Document owns BlogState.
- Rendered markdown is derived from BlogState.