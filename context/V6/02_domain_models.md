# Domain Models

---

# Internal Models

## BlogState

Represents the shared execution state.

Contains

- query
- research_context
- blueprint
- metadata

---

## ResearchContext

Contains

- generated_at
- results[]

---

## ResearchResult

Contains

- title
- url
- content
- provider
- relevance_score

---

## BlogBlueprint

Contains

- title
- audience
- estimated_read_time
- sections[]

---

## Section

Contains

- id
- heading
- objective
- key_points[]
- estimated_word_count
- generated_content
- status

---

# API Models

## GenerateBlogRequest

```json
{
    "query": "Explain LangGraph"
}
```

---

## GenerateBlogResponse

```json
{
    "title": "...",
    "markdown": "..."
}
```

---

## HealthResponse

```json
{
    "status":"healthy"
}
```

---

# Rules

- API models are independent of internal models.
- API models must never expose BlogState.