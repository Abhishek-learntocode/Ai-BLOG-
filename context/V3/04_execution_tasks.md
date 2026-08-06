# Execution Tasks

---

# Task 001

## Goal

Replace the custom LLM implementation with LangChain.

## Create

```
src/prompts/
```

## Modify

- blog_planner.py
- blog_writer.py

## Requirements

- Use ChatPromptTemplate.
- Use ChatOllama.

---

# Task 002

## Goal

Implement BlogBlueprint using Pydantic.

## Create

- blog_models.py

## Requirements

- BlogBlueprint model
- Section model

---

# Task 003

## Goal

Implement BlogPlanner.

## Requirements

- Use ChatPromptTemplate.
- Use ChatOllama.
- Use `.with_structured_output(BlogBlueprint)`.

## Output

BlogBlueprint

---

# Task 004

## Goal

Implement BlogWriter.

## Requirements

- Accept BlogBlueprint.
- Generate Markdown.

---

# Task 005

## Goal

Update BlogGenerator.

## Requirements

- Execute Planner.
- Execute Writer.
- Save Markdown.

---

# Task 006

## Goal

Remove legacy implementation.

## Delete

- llm_client.py

## Verify

The complete pipeline works.

```text
Query

↓

Planner

↓

BlogBlueprint

↓

Writer

↓

Markdown
```