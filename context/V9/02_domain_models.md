# Domain Models

---

# ExecutionTrace

Represents one pipeline execution.

```text
ExecutionTrace

execution_id

started_at

finished_at

operations[]
```

---

# Operation

Represents one unit of work.

```text
Operation

id

parent_id

name

stage

component

started_at

finished_at

duration

status

metadata
```

---

# LLMOperation

```text
LLMOperation

model

provider

prompt_tokens

completion_tokens

total_tokens

cost

latency

temperature

finish_reason
```

---

# ResearchOperation

```text
ResearchOperation

provider

query

documents

latency

status
```

---

# SectionOperation

```text
SectionOperation

section_id

heading

latency

word_count

tokens

cost
```

---

# ExecutionReport

Contains

```text
Performance

LLM Usage

Research

Generation

Reliability

Timeline
```