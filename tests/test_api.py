"""Tests for the API endpoints."""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from projecthub.main import create_app
from projecthub.db.models import Base
from projecthub.db.session import get_session
from projecthub.config import Config
import projecthub.db.session as session_module


@pytest.fixture
def app():
    """Create test app."""
    return create_app()


@pytest.fixture
def temp_db():
    """Create a temporary database for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = Path(f.name)

    # Override the engine
    original_engine = session_module._engine
    new_engine = create_engine(f"sqlite:///{db_path}?journal_mode=WAL")
    session_module._engine = new_engine
    from projecthub.db.models import Base, Project, DailyCommit, Todo, Language, Scan, Summary, WatchedFolder
    # Ensure all models are registered
    _ = [Project, DailyCommit, Todo, Language, Scan, Summary, WatchedFolder]
    Base.metadata.create_all(new_engine)

    yield db_path

    # Cleanup - dispose engine before deleting file
    new_engine.dispose()
    session_module._engine = original_engine
    # Give Windows time to release the file handle
    import time
    time.sleep(0.1)
    db_path.unlink(missing_ok=True)


@pytest.fixture
def client(temp_db):
    """Create test client."""
    from projecthub.main import create_app
    app = create_app()
    return TestClient(app)


@pytest.fixture
def override_config(temp_db):
    """Override config for testing."""
    from projecthub.config import _config
    original = _config
    _config = Config(folders=[], db_path=str(temp_db))
    yield _config
    _config = original


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_config(client, override_config):
    """Test config endpoint."""
    response = client.get("/api/config")
    assert response.status_code == 200
    data = response.json()
    assert "host" in data
    assert "port" in data


def test_list_projects_empty(client, override_config):
    """Test listing projects when empty."""
    response = client.get("/api/projects")
    assert response.status_code == 200
    assert response.json() == []


def test_get_stats(client, override_config):
    """Test stats endpoint."""
    response = client.get("/api/stats")
    assert response.status_code == 200
    data = response.json()
    assert "projects_tracked" in data
    assert "committed_this_week" in data
    assert "stale_count" in data
    assert "total_todos" in data


def test_get_status_counts(client, override_config):
    """Test status counts endpoint."""
    response = client.get("/api/stats/by-status")
    assert response.status_code == 200
    data = response.json()
    assert all(k in data for k in ["active", "idle", "stale", "unknown"])


def test_scan_status(client, override_config):
    """Test scan status endpoint."""
    response = client.get("/api/scan/status")
    assert response.status_code == 200
    data = response.json()
    assert "is_running" in data
    assert "total_repos" in data


def test_list_folders(client, override_config):
    """Test listing watched folders."""
    response = client.get("/api/folders")
    assert response.status_code == 200
    assert response.json() == []


def test_add_folder(client, override_config):
    """Test adding a watched folder."""
    response = client.post("/api/folders", json={"path": "/tmp/test"})
    # Folder doesn't exist, should fail or succeed depending on implementation
    assert response.status_code in (201, 400, 422)


def test_language_stats(client, override_config):
    """Test language stats endpoint."""
    response = client.get("/api/projects/languages/stats")
    assert response.status_code == 200
    assert response.json() == []


def test_trigger_scan(client, override_config):
    """Test triggering a scan."""
    response = client.post("/api/scan")
    assert response.status_code == 200
    assert "message" in response.json()


def test_scan_history(client, override_config):
    """Test scan history endpoint."""
    response = client.get("/api/scan/history")
    assert response.status_code == 200
    assert isinstance(response.json(), list)