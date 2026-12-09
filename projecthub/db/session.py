"""Database session and migration management."""
from __future__ import annotations

import os
from contextlib import contextmanager
from pathlib import Path
from typing import Generator, Optional

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from projecthub.config import get_config
from projecthub.db.models import Base  # noqa: F403,F401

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
    url = f"sqlite:///{db_path}?journal_mode=WAL"
    engine = create_engine(url, echo=False)

    # Enable foreign keys
    with engine.connect() as conn:
        conn.execute(text("PRAGMA foreign_keys=ON"))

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
def session_scope() -> Generator[Session, None, None]:
    """Context manager for a database session with commit/rollback."""
    engine = get_engine()
    session = Session(engine)
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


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