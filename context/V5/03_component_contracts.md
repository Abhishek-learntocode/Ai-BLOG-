# Component Contracts

---

# Research Engine

Purpose

Collect external knowledge.

Input

- BlogState

Output

- BlogState

Must

- Execute all research providers.
- Populate ResearchContext.

Must Not

- Plan the blog.
- Generate Markdown.

---

# Planner

Purpose

Create the execution plan.

Input

- BlogState

Output

- BlogState

Must

- Read ResearchContext.
- Populate BlogBlueprint.

Must Not

- Generate blog content.

---

# Writer

Purpose

Generate blog sections.

Input

- BlogState

Output

- BlogState

Must

- Iterate over every section.
- Generate one section at a time.
- Store output in generated_content.

Must Not

- Modify planning information.

---

# Assembler

Purpose

Produce the final Markdown document.

Input

- BlogState

Output

- Markdown

Must

- Assemble sections in planner-defined order.

Must Not

- Call the LLM.