# Component Contracts

---

# Editing Service

Purpose

Coordinate section editing.

Responsibilities

- Validate requests.
- Load document.
- Build context.
- Invoke editor.
- Update section.
- Persist document.

Must Not

- Generate new documents.

---

# Context Builder

Purpose

Prepare context for the editor.

Must Include

- Current section.
- Previous section.
- Next section.
- Blog title.
- Generation configuration.

Must Not

- Modify content.

---

# Prompt Builder

Purpose

Construct editing prompts.

Responsibilities

- Combine operation.
- Combine user instruction.
- Include editing context.

---

# Section Editor

Purpose

Call the LLM.

Input

Editing prompt.

Output

Updated section.

---

# Markdown Renderer

Purpose

Render markdown from document sections.

Must

Always regenerate markdown after editing.