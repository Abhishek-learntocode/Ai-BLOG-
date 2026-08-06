# Component Contracts

---

# Home Page

Purpose

Coordinate the UI.

Responsibilities

- Render QueryForm.
- Render BlogViewer.
- Manage page layout.

Must Not

- Call HTTP APIs directly.

---

# QueryForm

Purpose

Collect the user's query.

Input

None.

Output

Query string.

Must

Validate empty input.

---

# BlogService

Purpose

Communicate with the backend.

Input

GenerateBlogRequest.

Output

GenerateBlogResponse.

Must

Call POST /api/v1/blogs.

Must Not

Contain UI logic.

---

# BlogViewer

Purpose

Display the generated Markdown.

Input

Markdown.

Must

Render Markdown.

Allow download.

---

# Loading Component

Purpose

Display progress while waiting for the backend.

Must

Appear only while the request is running.

# API Layer

Responsibilities

- Accept HTTP requests.
- Validate request schema.
- Invoke BlogService.
- Return HTTP response.

Must

- Support CORS for approved frontend origins.
- Return consistent JSON responses.

Must Not

- Contain business logic.