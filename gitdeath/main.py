"""FastAPI application factory."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from gitdeath.config import get_config
from gitdeath.db.session import create_db_and_tables, run_migrations
from gitdeath.api.routes import projects, stats, scan, folders, open as open_router
from gitdeath.api.routes.config import router as config_router
from gitdeath.scheduler import start_scheduler, stop_scheduler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    logger.info("Starting gitdeath...")
    create_db_and_tables()
    run_migrations()
    start_scheduler()
    logger.info("gitdeath started")

    yield

    # Shutdown
    logger.info("Shutting down gitdeath...")
    stop_scheduler()
    logger.info("gitdeath stopped")


def create_app() -> FastAPI:
    """Create the FastAPI application."""
    config = get_config()

    app = FastAPI(
        title="gitdeath",
        description="Local dashboard for all your side projects",
        version="0.1.0",
        lifespan=lifespan,
    )

    # CORS for local development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include API routes
    app.include_router(projects.router)
    app.include_router(stats.router)
    app.include_router(scan.router)
    app.include_router(folders.router)
    app.include_router(open_router.router)
    app.include_router(config_router)

    # Serve static files (frontend)
    static_dir = Path(__file__).parent / "static"
    if static_dir.exists():
        app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

    @app.get("/api/health")
    def health_check():
        return {"status": "ok"}

    @app.get("/api/config")
    def get_config_endpoint():
        config = get_config()
        return {
            "host": config.host,
            "port": config.port,
            "folders": config.folders,
            "scan_interval_minutes": config.scan_interval_minutes,
            "ignore_globs": config.ignore_globs,
            "active_threshold_days": config.active_threshold_days,
            "idle_threshold_days": config.idle_threshold_days,
            "ai": {
                "provider": config.ai.active_provider.value,
                "ollama_url": config.ai.ollama_url,
                "ollama_model": config.ai.ollama_model,
                "gemini_model": config.ai.gemini_model,
                "nvidia_model": config.ai.nvidia_model,
                "active_provider": config.ai.active_provider.value,
                "summary_max_tokens": config.ai.summary_max_tokens,
            },
            "editor_command": config.editor_command,
        }

    return app


app = create_app()