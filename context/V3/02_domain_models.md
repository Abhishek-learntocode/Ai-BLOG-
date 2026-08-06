# Domain Models

## Scope

This document defines the shared models exchanged between components.

---

# BlogBlueprint

## Purpose

Represents the complete execution plan for generating a blog.

## Owner

Created by Planner.

Consumed by Writer.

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

## Purpose

Represents a single section of the blog.

## Structure

```text
Section

├── heading
├── objective
└── key_points[]
```

---

# Rules

- Planner creates BlogBlueprint.
- Writer only reads BlogBlueprint.
- Section names are generated dynamically.
- No predefined section list exists.