"""Tests for the scanner module."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from projecthub.scanner.discovery import find_repos, should_ignore
from projecthub.scanner.extract import extract_project_facts
from projecthub.scanner.git import get_branches, get_current_branch, get_head_sha, get_last_commit, get_remote_url, is_git_repo, run_git
from projecthub.scanner.language import analyze_repo_languages
from projecthub.scanner.manifest import analyze_manifests
from projecthub.scanner.readme import extract_readme
from projecthub.scanner.todo import extract_todos


def test_is_git_repo(temp_git_repo: Path):
    """Test git repo detection."""
    assert is_git_repo(temp_git_repo)
    assert not is_git_repo(temp_git_repo.parent)


def test_run_git(temp_git_repo: Path):
    """Test git command execution."""
    result = run_git(["status"], temp_git_repo)
    assert result.success
    assert result.returncode == 0


def test_get_remote_url(temp_git_repo: Path):
    """Test getting remote URL (none for local repo)."""
    url = get_remote_url(temp_git_repo)
    assert url is None


def test_get_current_branch(temp_git_repo: Path):
    """Test getting current branch."""
    branch = get_current_branch(temp_git_repo)
    assert branch == "main" or branch == "master"


def test_get_branches(temp_git_repo: Path):
    """Test getting branch list."""
    branches = get_branches(temp_git_repo)
    assert "main" in branches or "master" in branches


def test_get_head_sha(temp_git_repo: Path):
    """Test getting HEAD SHA."""
    sha = get_head_sha(temp_git_repo)
    assert sha is not None
    assert len(sha) == 40  # Full SHA


def test_get_last_commit(temp_git_repo: Path):
    """Test getting last commit info."""
    commit = get_last_commit(temp_git_repo)
    assert commit is not None
    assert "sha" in commit
    assert "message" in commit
    assert "author" in commit
    assert "date" in commit


def test_extract_readme(temp_git_repo: Path):
    """Test README extraction."""
    has_readme, excerpt = extract_readme(temp_git_repo)
    assert has_readme
    assert excerpt is not None
    assert "Test Repo" in excerpt


def test_analyze_repo_languages(temp_git_repo: Path):
    """Test language detection."""
    languages = analyze_repo_languages(temp_git_repo)
    # Should detect Python and Markdown
    lang_names = [l[0] for l in languages]
    assert "Python" in lang_names
    assert "Markdown" in lang_names


def test_extract_todos(temp_git_repo: Path):
    """Test TODO extraction."""
    todos = extract_todos(temp_git_repo)
    assert len(todos) >= 2  # TODO and FIXME from fixtures
    kinds = {t.kind for t in todos}
    assert "TODO" in kinds
    assert "FIXME" in kinds


def test_analyze_manifests(temp_git_repo: Path):
    """Test manifest detection."""
    # Add a package.json
    (temp_git_repo / "package.json").write_text(json.dumps({
        "name": "test",
        "version": "1.0.0",
        "scripts": {"test": "jest"}
    }))
    import subprocess
    subprocess.run(["git", "add", "package.json"], cwd=temp_git_repo, check=True)
    subprocess.run(["git", "commit", "-m", "Add package.json"], cwd=temp_git_repo, check=True)

    manifests = analyze_manifests(temp_git_repo)
    assert "package.json" in manifests["files"]
    assert manifests["primary"] == "package.json"
    assert manifests["parsed"]["package.json"]["name"] == "test"


def test_extract_project_facts(temp_git_repo: Path):
    """Test full fact extraction."""
    facts = extract_project_facts(temp_git_repo)
    assert facts is not None
    assert facts.project.name == "test_repo"
    assert facts.project.status in ("active", "idle", "stale", "unknown")
    assert facts.project.has_readme
    assert len(facts.languages) > 0
    assert len(facts.todos) >= 2
    assert len(facts.daily_commits) > 0


def test_should_ignore():
    """Test ignore glob matching - only directory names are ignored, not paths containing them."""
    from pathlib import Path
    ignore = ["node_modules", ".venv", "dist"]

    assert should_ignore(Path("/path/node_modules"), ignore)
    assert not should_ignore(Path("/path/to/node_modules/file.js"), ignore)
    assert should_ignore(Path("/path/.venv"), ignore)
    assert should_ignore(Path("/path/dist"), ignore)
    assert not should_ignore(Path("/path/src"), ignore)
    assert not should_ignore(Path("/path/package.json"), ignore)


def test_find_repos(tmp_path: Path):
    """Test repository discovery."""
    import subprocess

    # Create structure
    (tmp_path / "project1").mkdir()
    (tmp_path / "project1" / ".git").mkdir()
    (tmp_path / "project2").mkdir()
    (tmp_path / "project2" / ".git").mkdir()
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "pkg").mkdir()
    (tmp_path / "node_modules" / "pkg" / ".git").mkdir()  # Should be ignored
    (tmp_path / "not_a_repo").mkdir()

    repos = find_repos(tmp_path, ["node_modules"])
    repo_names = {p.name for p in repos}
    assert "project1" in repo_names
    assert "project2" in repo_names
    assert "pkg" not in repo_names  # Ignored
    assert "not_a_repo" not in repo_names  # Not a git repo


def test_empty_git_repo(empty_git_repo: Path):
    """Test handling of empty git repo (no commits)."""
    commit = get_last_commit(empty_git_repo)
    assert commit is None

    branch = get_current_branch(empty_git_repo)
    # Empty repo has no branches yet
    assert branch is None or branch == "main" or branch == "master"

    facts = extract_project_facts(empty_git_repo)
    assert facts is not None
    assert facts.project.last_commit_sha is None
    assert facts.project.status == "unknown"