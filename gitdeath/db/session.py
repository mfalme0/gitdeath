"""Database session and migration management."""
from __future__ import annotations

import os
import random
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Generator, Optional

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from gitdeath.config import get_config
from gitdeath.db.models import Base  # noqa: F403,F401

_engine = None


def get_engine() -> "Engine":
    """Get the global database engine."""
    global _engine
    if _engine is None:
        _engine = _create_engine()
    return _engine


def _create_engine() -> "Engine":
    """Create the database engine."""
    config = get_config()
    db_path = Path(config.db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # SQLite with WAL mode for better concurrency
    # Add busy_timeout to handle lock contention (30 seconds)
    url = f"sqlite:///{db_path}?journal_mode=WAL&busy_timeout=30000"
    engine = create_engine(url, echo=False, pool_pre_ping=True)

    # Enable foreign keys and set busy timeout
    with engine.connect() as conn:
        conn.execute(text("PRAGMA foreign_keys=ON"))
        conn.execute(text("PRAGMA busy_timeout=30000"))

    return engine


def create_db_and_tables() -> None:
    """Create all tables."""
    engine = get_engine()
    Base.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    """Get a database session (for FastAPI dependency)."""
    engine = get_engine()
    with Session(engine) as session:
        yield session


@contextmanager
def session_scope(max_retries: int = 3, base_delay: float = 0.1) -> Generator[Session, None, None]:
    """Context manager for a database session with commit/rollback and retry logic."""
    engine = get_engine()
    
    for attempt in range(max_retries):
        session = Session(engine)
        try:
            yield session
            session.commit()
            return
        except Exception as e:
            session.rollback()
            # Check if it's a database locked error
            if "database is locked" in str(e).lower() or "database locked" in str(e).lower():
                if attempt < max_retries - 1:
                    # Exponential backoff with jitter
                    import random
                    delay = base_delay * (2 ** attempt) + random.uniform(0, 0.1)
                    time.sleep(delay)
                    continue
            raise
        finally:
            session.close()
    
    # If we got here, all retries failed
    raise RuntimeError(f"Failed to acquire database lock after {max_retries} retries")


# Migration system
MIGRATIONS = [
    # Version 1: Initial schema (handled by create_all)
    # Add future migrations here as functions
]


def run_migrations() -> None:
    """Run pending migrations."""
    engine = get_engine()
    with Session(engine) as session:
        # Create migration tracking table
        session.execute(text("""
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version INTEGER PRIMARY KEY,
                applied_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """))

        # Get applied migrations
        result = session.execute(text("SELECT version FROM schema_migrations"))
        applied = {row[0] for row in result}

        # Apply pending migrations
        for i, migration in enumerate(MIGRATIONS, start=1):
            if i not in applied:
                migration(session)
                session.execute(
                    text("INSERT INTO schema_migrations (version) VALUES (:v)"),
                    {"v": i},
                )
                session.commit()