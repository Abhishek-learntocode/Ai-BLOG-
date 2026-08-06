# Component Contracts

---

# Workspace Service

Responsibilities

- Create workspace.
- Load workspace.
- Save workspace.
- Update workspace.

Must Not

- Execute SQL.

---

# Workspace Repository

Responsibilities

- Convert domain models to persistence models.
- Execute CRUD operations.
- Return domain models.

Must Not

- Execute business logic.

---

# Persistence Layer

Responsibilities

- Manage database connections.
- Manage sessions.
- Execute ORM operations.

Must Not

- Know business rules.

---

# Blog Service

Responsibilities

- Generate BlogState.

Must Not

- Read or write databases directly.