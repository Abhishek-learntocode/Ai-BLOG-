# Domain Models

---

# BlogState

## Purpose

Represents the shared state flowing through the entire pipeline.

---

## Structure

```text
BlogState

├── query
├── research_context
├── blueprint
└── metadata
```

---

# ResearchContext

```text
ResearchContext

├── generated_at
└── results[]
```

---

# ResearchResult

```text
ResearchResult

├── title
├── url
├── content
├── provider
└── relevance_score
```

---

# BlogBlueprint

```text
BlogBlueprint

├── title
├── audience
├── estimated_read_time
└── sections[]
```

---

# Section

```text
Section

├── id
├── heading
├── objective
├── key_points[]
├── estimated_word_count
├── generated_content
└── status
```

---

# Section Status

- PENDING
- WRITING
- COMPLETED
- FAILED

---

# Rules

- BlogState is the only object exchanged between stages.
- Planner creates BlogBlueprint.
- Writer fills generated_content.
- Assembler never modifies BlogState.