"""FastAPI dependencies."""
from __future__ import annotations

from typing import Generator

from fastapi import Depends, HTTPException
from sqlmodel import Session

from projecthub.config import Config, get_config
from projecthub.db.session import get_session as get_db_session
from projecthub.scanner.orchestrator import get_orchestrator, ScanOrchestrator


def get_config_dep() -> Config:
    """Get config dependency."""
    return get_config()


def get_db() -> Generator[Session, None, None]:
    """Get database session."""
    yield from get_db_session()


def get_scanner() -> ScanOrchestrator:
    """Get scan orchestrator."""
    return get_orchestrator()