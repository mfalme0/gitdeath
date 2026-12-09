"""Repository discovery in watched folders."""
from __future__ import annotations

from pathlib import Path
from typing import List, Set

from projecthub.config import get_config
from projecthub.scanner.git import is_git_repo


def should_ignore(path: Path, ignore_globs: List[str]) -> bool:
    """Check if a path should be ignored."""
    name = path.name
    for glob in ignore_globs:
        if name == glob:
            return True
    return False


def find_repos(root: Path, ignore_globs: List[str]) -> List[Path]:
    """Find all git repos under a root directory."""
    repos = []

    # First check if the root itself is a git repo
    if is_git_repo(root):
        repos.append(root)
        return repos

    try:
        for entry in root.iterdir():
            if not entry.is_dir():
                continue

            if should_ignore(entry, ignore_globs):
                continue

            if is_git_repo(entry):
                repos.append(entry)
                # Don't recurse into a repo
                continue

            # Recurse into subdirectories
            repos.extend(find_repos(entry, ignore_globs))

    except PermissionError:
        pass  # Skip directories we can't read

    return repos


def discover_all_repos() -> List[Path]:
    """Discover all repos in all watched folders."""
    config = get_config()
    all_repos = []

    for folder in config.folders:
        root = Path(folder)
        if not root.exists():
            continue
        repos = find_repos(root, config.ignore_globs)
        all_repos.extend(repos)

    # Deduplicate by real path
    seen: Set[str] = set()
    unique_repos = []
    for repo in all_repos:
        real = str(repo.resolve())
        if real not in seen:
            seen.add(real)
            unique_repos.append(repo)

    return unique_repos