import uvicorn
from fastapi import FastAPI
from src.api.routes import router

app = FastAPI(
    title="AI Blog Agent API",
    description="REST API exposing V6 AI Blog Generation Pipeline (LangChain, Ollama qwen2.5:3b, Online Research)",
    version="6.0.0"
)

app.include_router(router)

if __name__ == "__main__":
    print("Starting AI Blog Agent REST API server at http://localhost:8000...")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
