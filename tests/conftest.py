"""Pytest configuration and fixtures."""
from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Generator

import pytest
from sqlmodel import Session, SQLModel, create_engine

from projecthub.db.models import *  # noqa: F403,F401
from projecthub.db.session import get_engine


@pytest.fixture(scope="session")
def temp_db() -> Generator[Path, None, None]:
    """Create a temporary database for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = Path(f.name)

    # Override the engine
    import projecthub.db.session as session_module
    original_engine = session_module._engine
    session_module._engine = create_engine(f"sqlite:///{db_path}?journal_mode=WAL")
    SQLModel.metadata.create_all(session_module._engine)

    yield db_path

    # Cleanup
    session_module._engine = original_engine
    db_path.unlink(missing_ok=True)


@pytest.fixture
def db_session(temp_db: Path) -> Generator[Session, None, None]:
    """Create a database session for testing."""
    engine = get_engine()
    with Session(engine) as session:
        yield session
        session.rollback()


@pytest.fixture
def temp_git_repo() -> Generator[Path, None, None]:
    """Create a temporary git repository for testing."""
    import subprocess

    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir) / "test_repo"
        repo_path.mkdir()

        # Initialize git repo
        subprocess.run(["git", "init"], cwd=repo_path, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "test@test.com"], cwd=repo_path, check=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=repo_path, check=True)

        # Create initial commit
        (repo_path / "README.md").write_text("# Test Repo\n\nA test repository.")
        (repo_path / "main.py").write_text("print('hello')\n# TODO: add more features\n")
        subprocess.run(["git", "add", "."], cwd=repo_path, check=True)
        subprocess.run(["git", "commit", "-m", "Initial commit"], cwd=repo_path, check=True)

        # Create a second commit
        (repo_path / "utils.py").write_text("def helper():\n    pass\n# FIXME: fix this\n")
        subprocess.run(["git", "add", "."], cwd=repo_path, check=True)
        subprocess.run(["git", "commit", "-m", "Add utils"], cwd=repo_path, check=True)

        yield repo_path


@pytest.fixture
def empty_git_repo() -> Generator[Path, None, None]:
    """Create an empty git repository (no commits)."""
    import subprocess

    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir) / "empty_repo"
        repo_path.mkdir()

        subprocess.run(["git", "init"], cwd=repo_path, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "test@test.com"], cwd=repo_path, check=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=repo_path, check=True)

        yield repo_path