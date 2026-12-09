"""Tests for incremental scanning."""
from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from projecthub.scanner.incremental import IncrementalTracker, RepoState
from projecthub.scanner.git import get_head_sha, get_working_tree_hash


def test_incremental_tracker_new_repo(temp_git_repo: Path):
    """Test tracking a new repo."""
    with tempfile.TemporaryDirectory() as tmpdir:
        state_dir = Path(tmpdir)
        tracker = IncrementalTracker(state_dir)

        path_str = str(temp_git_repo.resolve())
        assert tracker.get_state(path_str) is None
        assert tracker.has_changed(temp_git_repo)


def test_incremental_tracker_unchanged(temp_git_repo: Path):
    """Test that unchanged repo is detected."""
    with tempfile.TemporaryDirectory() as tmpdir:
        state_dir = Path(tmpdir)
        tracker = IncrementalTracker(state_dir)

        path_str = str(temp_git_repo.resolve())
        head_sha = get_head_sha(temp_git_repo) or ""
        wt_hash = get_working_tree_hash(temp_git_repo)

        tracker.update_state(path_str, head_sha, wt_hash)
        assert not tracker.has_changed(temp_git_repo)


def test_incremental_tracker_head_changed(temp_git_repo: Path):
    """Test detection of HEAD change."""
    import subprocess

    with tempfile.TemporaryDirectory() as tmpdir:
        state_dir = Path(tmpdir)
        tracker = IncrementalTracker(state_dir)

        path_str = str(temp_git_repo.resolve())
        head_sha = get_head_sha(temp_git_repo) or ""
        wt_hash = get_working_tree_hash(temp_git_repo)
        tracker.update_state(path_str, head_sha, wt_hash)

        # Make a new commit
        (temp_git_repo / "new_file.txt").write_text("new content")
        subprocess.run(["git", "add", "new_file.txt"], cwd=temp_git_repo, check=True)
        subprocess.run(["git", "commit", "-m", "Add new file"], cwd=temp_git_repo, check=True)

        assert tracker.has_changed(temp_git_repo)


def test_incremental_tracker_wt_changed(temp_git_repo: Path):
    """Test detection of working tree change."""
    with tempfile.TemporaryDirectory() as tmpdir:
        state_dir = Path(tmpdir)
        tracker = IncrementalTracker(state_dir)

        path_str = str(temp_git_repo.resolve())
        head_sha = get_head_sha(temp_git_repo) or ""
        wt_hash = get_working_tree_hash(temp_git_repo)
        tracker.update_state(path_str, head_sha, wt_hash)

        # Modify a tracked file without committing
        (temp_git_repo / "main.py").write_text("print('modified')\n")

        assert tracker.has_changed(temp_git_repo)


def test_incremental_tracker_cleanup(temp_git_repo: Path):
    """Test cleanup of missing repos."""
    with tempfile.TemporaryDirectory() as tmpdir:
        state_dir = Path(tmpdir)
        tracker = IncrementalTracker(state_dir)

        # Add state for a repo
        path_str = str(temp_git_repo.resolve())
        head_sha = get_head_sha(temp_git_repo) or ""
        wt_hash = get_working_tree_hash(temp_git_repo)
        tracker.update_state(path_str, head_sha, wt_hash)

        # Add state for a non-existent repo
        fake_path = "/fake/path/that/does/not/exist"
        tracker.update_state(fake_path, "abc123", "def456")

        assert tracker.get_state(fake_path) is not None

        # Cleanup
        tracker.cleanup_missing([path_str])

        assert tracker.get_state(path_str) is not None
        assert tracker.get_state(fake_path) is None


def test_repo_state_serialization():
    """Test RepoState serialization."""
    state = RepoState(
        path="/test/path",
        head_sha="abc123",
        wt_hash="def456",
        scanned_at="2024-01-01T00:00:00",
    )

    import json
    data = json.loads(json.dumps(state.__dict__))
    restored = RepoState(**data)

    assert restored.path == state.path
    assert restored.head_sha == state.head_sha
    assert restored.wt_hash == state.wt_hash
    assert restored.scanned_at == state.scanned_at