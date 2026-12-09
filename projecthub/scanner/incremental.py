"""Incremental scan state tracking."""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict, Optional

from projecthub.scanner.git import get_head_sha, get_working_tree_hash


@dataclass
class RepoState:
    """Stored state for a repository."""
    path: str
    head_sha: str
    wt_hash: str
    scanned_at: str  # ISO format


class IncrementalTracker:
    """Track repository state for incremental scans."""

    def __init__(self, state_dir: Path):
        self.state_dir = state_dir
        self.state_dir.mkdir(parents=True, exist_ok=True)
        self._cache: Dict[str, RepoState] = {}
        self._load_all()

    def _state_file(self, path: str) -> Path:
        """Get the state file path for a repo path."""
        # Use a hash of the path as filename
        import hashlib
        h = hashlib.sha256(path.encode()).hexdigest()[:16]
        return self.state_dir / f"{h}.json"

    def _load_all(self) -> None:
        """Load all state files."""
        for state_file in self.state_dir.glob("*.json"):
            try:
                with state_file.open() as f:
                    data = json.load(f)
                state = RepoState(**data)
                self._cache[state.path] = state
            except Exception:
                # Corrupted state file, ignore
                pass

    def get_state(self, path: str) -> Optional[RepoState]:
        """Get stored state for a repo."""
        return self._cache.get(path)

    def update_state(self, path: str, head_sha: str, wt_hash: str) -> None:
        """Update state for a repo."""
        from datetime import datetime
        state = RepoState(
            path=path,
            head_sha=head_sha,
            wt_hash=wt_hash,
            scanned_at=datetime.utcnow().isoformat(),
        )
        self._cache[path] = state
        state_file = self._state_file(path)
        with state_file.open("w") as f:
            json.dump(asdict(state), f)

    def has_changed(self, repo_path: Path) -> bool:
        """Check if a repo has changed since last scan."""
        path_str = str(repo_path)
        state = self.get_state(path_str)
        if not state:
            return True  # Never scanned

        current_head = get_head_sha(repo_path)
        if current_head != state.head_sha:
            return True  # HEAD changed

        current_wt = get_working_tree_hash(repo_path)
        if current_wt != state.wt_hash:
            return True  # Working tree changed

        return False

    def remove_state(self, path: str) -> None:
        """Remove state for a repo (e.g., deleted)."""
        if path in self._cache:
            del self._cache[path]
        state_file = self._state_file(path)
        if state_file.exists():
            state_file.unlink()

    def cleanup_missing(self, existing_paths: list[str]) -> None:
        """Remove state for repos that no longer exist."""
        existing_set = set(existing_paths)
        to_remove = [p for p in self._cache if p not in existing_set]
        for path in to_remove:
            self.remove_state(path)