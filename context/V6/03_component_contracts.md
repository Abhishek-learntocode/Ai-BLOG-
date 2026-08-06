# Component Contracts

---

# API Router

Purpose

Expose REST endpoints.

Input

HTTP Request

Output

HTTP Response

Must

- Validate requests.
- Call BlogService.

Must Not

- Execute business logic.
- Access Planner directly.

---

# BlogService

Purpose

Execute the complete blog generation workflow.

Input

GenerateBlogRequest

Output

GenerateBlogResponse

Responsibilities

- Initialize BlogState.
- Execute Research Engine.
- Execute Planner.
- Execute Writer.
- Execute Assembler.

Must Not

- Parse HTTP requests.
- Build HTTP responses.

---

# Research Engine

Input

BlogState

Output

BlogState

Must

Populate ResearchContext.

---

# Planner

Input

BlogState

Output

BlogState

Must

Populate BlogBlueprint.

---

# Writer

Input

BlogState

Output

BlogState

Must

Generate every section independently.

---

# Assembler

Input

BlogState

Output

Markdown

Must

Assemble the final Markdown document.