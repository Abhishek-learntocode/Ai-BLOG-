# Component Contracts

---

# Research Engine

## Purpose

Collect external knowledge.

## Input

Query

## Output

ResearchContext

## Responsibilities

- Execute every research provider.
- Merge all results.
- Return one ResearchContext.

## Must

- Call DuckDuckGo.
- Call Wikipedia.
- Call Arxiv.

## Must Not

- Generate blog content.
- Plan blog structure.

---

# Research Provider

## Purpose

Retrieve information from one source.

## Input

Query

## Output

ResearchResult[]

## Must

Convert provider-specific output into ResearchResult.

---

# Planner

## Input

Query

ResearchContext

## Output

BlogBlueprint

## Must

Use ResearchContext while planning.

## Must Not

Generate Markdown.

---

# Writer

## Input

Query

ResearchContext

BlogBlueprint

## Output

Markdown

## Must

Generate Markdown using both ResearchContext and BlogBlueprint.

## Must Not

Modify BlogBlueprint.

---

# BlogGenerator

## Responsibilities

Execute

Research

↓

Planner

↓

Writer