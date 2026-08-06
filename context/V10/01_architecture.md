# Architecture

## Scope

Version 10 introduces persistent storage for workspaces.

The Workspace domain becomes persistent.

The AI generation pipeline remains unchanged.

---

# High-Level Architecture

```text
Streamlit

↓

FastAPI

↓

Workspace Service

↓

Workspace Repository

↓

Persistence Layer

↓

SQLite
```

---

# Runtime

```text
Create Workspace

↓

Persist Workspace

↓

Generate Blog

↓

Persist Document

↓

Load Workspace

↓

Render Blog
```

---

# Folder Structure

```text
backend/

src/

├── api/

├── workspace/

│     models.py

│     repository.py

│     service.py

│

├── persistence/

│     database.py

│     session.py

│     models.py

│

├── generation/

├── research/

├── planning/

├── writing/

└── core/
```

---

# Rules

- Only repositories access the database.
- Services never execute SQL.
- Generation domain never depends on persistence.
- Persistence models are independent of domain models.