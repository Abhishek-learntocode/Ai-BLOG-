import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.logging_config import setup_logging
from src.models.database import init_db
from src.api.routes import router

# Setup persistent logging and initialize database tables
setup_logging()
logger = logging.getLogger(__name__)
init_db()

app = FastAPI(
    title="AI Blog Agent Backend API",
    description="REST API for workspace management, AI blog generation, and section-level editing.",
    version="1.0.0"
)

# Basic CORS configuration for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes router
app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="127.0.0.1", port=8000, reload=True)
