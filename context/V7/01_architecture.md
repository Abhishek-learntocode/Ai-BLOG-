# Architecture

## Scope

Version 1 introduces a Streamlit frontend.

The frontend is an independent application.

Its responsibility is to collect user input, communicate with the backend through REST APIs, and display the generated blog.

The frontend contains no AI logic.

---

# High-Level Architecture

```text
            User
              │
              ▼
      Streamlit Frontend
              │
        HTTP REST API
              │
              ▼
      FastAPI Backend
              │
              ▼
        AI Generation Pipeline
```

---

# Runtime Flow

```text
User enters query

↓

Generate button

↓

POST /api/v1/blogs

↓

Receive response

↓

Render Markdown

↓

Download Blog
```

---

# Folder Structure

```text
frontend/

├── app.py
├── config.py
│
├── pages/
│   └── home.py
│
├── components/
│   ├── query_form.py
│   ├── blog_viewer.py
│   ├── loading.py
│   └── sidebar.py
│
├── services/
│   ├── api_client.py
│   └── blog_service.py
│
├── utils/
│   └── session.py
│
└── assets/
```

---

# Frontend Rules

- The frontend communicates only through REST APIs.
- The frontend contains no AI logic.
- The frontend never accesses backend internals.
- The frontend only consumes API responses.

## External Clients

The backend exposes REST APIs that may be consumed by independent clients.

Current supported client:

- Streamlit Frontend

The backend must remain client-agnostic.