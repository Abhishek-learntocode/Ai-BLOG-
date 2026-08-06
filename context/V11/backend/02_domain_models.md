# Domain Models

---

# Document

Represents the editable document.

```text
Document

id

workspace_id

sections

rendered_markdown

metadata
```

---

# Section

Represents one editable section.

```text
Section

id

title

content

order

metadata
```

---

# EditRequest

Represents one editing operation.

```text
EditRequest

workspace_id

document_id

section_id

operation

instruction
```

---

# EditResult

```text
EditResult

updated_section

rendered_markdown

updated_at
```

---

# EditOperation

```text
IMPROVE

EXPAND

SHORTEN

REWRITE

CUSTOM
```

---

# Rules

- Sections are the source of truth.
- Markdown is derived from sections.
- Every section has a stable identifier.