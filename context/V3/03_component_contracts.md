# Component Contracts

---

# BlogGenerator

## Purpose

Coordinates the complete blog generation pipeline.

## Input

User Query

## Output

Markdown Blog

## Responsibilities

- Execute Planner.
- Execute Writer.
- Save Markdown output.

## Must Not

- Generate prompts.
- Modify BlogBlueprint.

---

# BlogPlanner

## Purpose

Generate a BlogBlueprint from the user query.

## Input

Query

## Output

BlogBlueprint

## Responsibilities

- Build planner prompt.
- Invoke ChatOllama.
- Return BlogBlueprint.

## Must Not

- Generate Markdown.
- Write files.

---

# BlogWriter

## Purpose

Generate the final Markdown blog.

## Input

Query

BlogBlueprint

## Output

Markdown

## Responsibilities

- Build writer prompt.
- Generate blog content.

## Must Not

- Modify BlogBlueprint.
- Plan blog structure.