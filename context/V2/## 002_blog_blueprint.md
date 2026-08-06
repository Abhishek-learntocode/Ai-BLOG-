
---

## 002_blog_blueprint.md

```md
# ADR-002

Status

Accepted

## Decision

Planner returns BlogBlueprint.

BlogBlueprint

- title
- audience
- reading_time
- sections[]

Each section contains

- heading
- objective
- key_points[]

Sections are generated dynamically.

The architecture never assumes any fixed section names.
