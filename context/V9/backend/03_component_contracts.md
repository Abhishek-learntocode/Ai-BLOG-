# Component Contracts

---

# Workspace Service

Purpose

Manage user workspaces.

Responsibilities

- Create workspace
- Load workspace
- Update workspace
- Delete workspace
- Save generated document

Must Not

- Generate blogs.

---

# Blog Service

Purpose

Generate blog content.

Input

BlogState

Output

Updated BlogState

Responsibilities

- Execute AI pipeline.

Must Not

- Create or manage workspaces.

---

# Workspace Repository

Purpose

Persist workspace data.

Responsibilities

- Save
- Load
- Delete
- List

Must Not

Contain business logic.

---

# API

Endpoints

GET /workspaces

POST /workspaces

GET /workspaces/{workspace_id}

DELETE /workspaces/{workspace_id}

POST /workspaces/{workspace_id}/generate# Component Contracts

---

# Workspace Service

Purpose

Manage user workspaces.

Responsibilities

- Create workspace
- Load workspace
- Update workspace
- Delete workspace
- Save generated document

Must Not

- Generate blogs.

---

# Blog Service

Purpose

Generate blog content.

Input

BlogState

Output

Updated BlogState

Responsibilities

- Execute AI pipeline.

Must Not

- Create or manage workspaces.

---

# Workspace Repository

Purpose

Persist workspace data.

Responsibilities

- Save
- Load
- Delete
- List

Must Not

Contain business logic.

---

# API

Endpoints

GET /workspaces

POST /workspaces

GET /workspaces/{workspace_id}

DELETE /workspaces/{workspace_id}

POST /workspaces/{workspace_id}/generate