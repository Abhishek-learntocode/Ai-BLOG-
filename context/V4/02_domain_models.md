# Domain Models

---

# BlogBlueprint

## Purpose

Represents the execution plan for the blog.

## Structure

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

├── heading
├── objective
└── key_points[]
```

---

# ResearchContext

## Purpose

Represents all knowledge collected before planning.

## Structure

```text
ResearchContext

├── query
├── generated_at
└── results[]
```

---

# ResearchResult

## Purpose

Represents one research document.

## Structure

```text
ResearchResult

├── title
├── url
├── content
├── provider
└── relevance_score
```

---

# Rules

- Research Engine creates ResearchContext.
- Planner only reads ResearchContext.
- Writer only reads ResearchContext.
- Planner creates BlogBlueprint.
- Writer never modifies BlogBlueprint.