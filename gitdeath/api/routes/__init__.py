"""API routes package."""
from gitdeath.api.routes import projects, stats, scan, folders, open as open_router, config

__all__ = ["projects", "stats", "scan", "folders", "open_router", "config"]