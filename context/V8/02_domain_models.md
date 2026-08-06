# Domain Models

---

# GenerateBlogRequest

Contains

```text
query

tone

word_count

target_audience

language

format
```

---

# BlogState

Contains

```text
request

research_context

blueprint

metadata
```

---

# Rules

BlogState stores the complete request.

Pipeline stages never modify request fields.