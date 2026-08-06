import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import router
from src.workspace.router import router as workspace_router
from src.editing.router import router as editing_router
from src.persistence.database import init_db

# Initialize database schema tables on startup
init_db()

app = FastAPI(
    title="AI Blog Agent API",
    description="REST API exposing V11 Section-Level Editing, Persistent Workspace Domain, and AI Blog Pipeline",
    version="11.0.0"
)

# Enable CORS for external clients (e.g. Streamlit frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
app.include_router(workspace_router)
app.include_router(editing_router)

if __name__ == "__main__":
    print("Starting AI Blog Agent REST API server at http://127.0.0.1:8000...")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
