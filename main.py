import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import router

app = FastAPI(
    title="AI Blog Agent API",
    description="REST API exposing V8 AI Blog Generation Pipeline with Configurable Preferences and Streamlit Frontend support",
    version="8.0.0"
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

if __name__ == "__main__":
    print("Starting AI Blog Agent REST API server at http://127.0.0.1:8000...")
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
