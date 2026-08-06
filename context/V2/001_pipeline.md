# ADR-001: Linear Pipeline

## Status

Accepted

## Problem

The system currently generates the entire blog in a single LLM prompt.

This approach makes it difficult to insert future stages such as Retrieval,
Critique, SEO, Citation Generation, or Evaluation.

## Decision

Adopt a linear pipeline architecture.

Query
    │
    ▼
Planner
    │
    ▼
Writer
    │
    ▼
Markdown