"""
Vibe-Radar FastAPI Application Entry Point
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_config
from app.routers.tasks import router as tasks_router

# Configure logging — force=True ensures it works even after uvicorn's own setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    force=True,
)

config = get_config()

app = FastAPI(
    title="Vibe-Radar API",
    description="跨媒介审美图谱与推荐引擎",
    version="0.1.0",
)

# CORS — allow frontend dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.server.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(tasks_router)


@app.get("/")
async def root():
    return {
        "name": "Vibe-Radar",
        "domain": config.domain.name,
        "status": "running",
    }


@app.get("/api/config/domain")
async def get_domain_config():
    """Expose domain config to frontend for dynamic UI rendering."""
    return {
        "name": config.domain.name,
        "description": config.domain.description,
        "input_placeholder": config.domain.input_placeholder,
        "media_categories": config.domain.media_categories,
        "polling_interval_ms": config.polling.interval_ms,
    }
