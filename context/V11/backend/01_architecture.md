# Architecture

## Scope

Version 11 introduces structured document editing.

Users can modify individual sections of a generated document without regenerating the entire blog.

The generation pipeline remains unchanged.

---

# High-Level Architecture

```text
                    Workspace

                         │

                         ▼

                     Document

                         │

               Select Section

                         │

                         ▼

                 Editing Service

                 ┌──────────────┐
                 │ ContextBuilder│
                 └──────┬───────┘
                        │
                        ▼
                 Prompt Builder
                        │
                        ▼
                   Section Editor
                        │
                        ▼
                 Updated Section
                        │
                        ▼
               Markdown Renderer
                        │
                        ▼
                 Persist Document
```

---

# Editing Flow

```text
User

↓

Select Workspace

↓

Select Section

↓

Choose Edit Operation

↓

Editing Service

↓

Update Section

↓

Render Markdown

↓

Persist Document
```

---

# Folder Structure

```text
backend/

src/

├── editing/
│
├── models/
│     edit_request.py
│     edit_result.py
│
├── services/
│     editing_service.py
│     context_builder.py
│     prompt_builder.py
│
├── editor/
│     section_editor.py
│
├── prompts/
│     modify.md
│
├── renderer/
│     markdown_renderer.py
│
└── router.py
```

---

# Rules

- Editing never regenerates the entire document.
- Editing modifies only the requested section.
- Markdown is always rendered from structured sections.
- Editing never modifies research or blueprint.