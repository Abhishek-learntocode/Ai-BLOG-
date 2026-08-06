# Architecture

## Scope

Version 2 introduces workspace navigation.

Users can manage multiple writing workspaces from the sidebar.

---

# High-Level Architecture

```text
Streamlit

│

├── Sidebar

│      ├── Workspace List

│      └── New Workspace

│

└── Home

       ├── Blog Form

       └── Blog Viewer
```

---

# Runtime

```text
Sidebar

↓

Workspace Selected

↓

Load Workspace

↓

Render Blog
```