# V2 Architecture: Linear Pipeline

## Overview

The V2 architecture transitions the AI Blog Agent from a single-prompt monolithic generator to a **Linear Pipeline** architecture. This decoupling separates planning (structuring the blog blueprint) from writing (expanding the blueprint into detailed Markdown content).

## Architectural Principles

1. **Linear Pipeline**: Processing flows deterministically through decoupled stages: `Query` -> `Planner` -> `Writer` -> `Markdown`.
2. **Independent LLM Clients**: Each pipeline component (`BlogPlanner`, `BlogWriter`) owns and manages its own `LLMClient` instance. This guarantees high cohesion, self-containment, and future model specialization.
3. **Structured Intermediate Representation**: Data passed between stages is represented as a strongly-typed `BlogBlueprint` domain model.

## System Topology

```
                         User Query
                             │
                             ▼
            BlogGenerator (src/blog_generator.py)
                             │
            ┌────────────────┴────────────────┐
            │                                 │
            ▼                                 ▼
       BlogPlanner                       BlogWriter
     (src/planner.py)                 (src/writer.py)
            │                                 │
            ▼                                 ▼
        LLMClient                         LLMClient
     (src/llm_client.py)               (src/llm_client.py)
            │                                 │
            └────────────────┬────────────────┘
                             │
                    Ollama (qwen2.5:3b)
```

## Core Flow

1. **User Request**: User inputs a topic/query via CLI (`main.py`).
2. **Planning Stage (`BlogPlanner`)**: Converts query into a structured `BlogBlueprint` (title, target audience, reading time, dynamic sections with objectives & key points) using JSON generation from Ollama `qwen2.5:3b`.
3. **Writing Stage (`BlogWriter`)**: Expands the `BlogBlueprint` into publication-ready Markdown content using its LLM client.
4. **Output Persistence**: `BlogGenerator` outputs the generated Markdown and saves it to a timestamped file under `output/`.
