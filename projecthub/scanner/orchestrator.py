"""Scan orchestrator - coordinates full scans with progress tracking."""
from __future__ import annotations

import asyncio
import logging
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable, List, Optional

from projecthub.config import get_config
from projecthub.db.models import Scan
from projecthub.db.repo import (
    create_scan,
    finish_scan,
    get_project_by_path,
    list_watched_folders,
    upsert_project,
    upsert_daily_commits,
    replace_todos,
    replace_languages,
)
from projecthub.db.session import session_scope
from projecthub.scanner.discovery import discover_all_repos
from projecthub.scanner.extract import extract_project_facts
from projecthub.scanner.incremental import IncrementalTracker
from projecthub.scanner.git import get_head_sha
from projecthub.scanner.summary import generate_or_update_summary

logger = logging.getLogger(__name__)


@dataclass
class ScanProgress:
    """Progress of a scan."""
    started_at: datetime
    total_repos: int = 0
    scanned_repos: int = 0
    current_repo: Optional[str] = None
    errors: List[str] = field(default_factory=list)
    is_running: bool = False
    is_complete: bool = False


class ScanOrchestrator:
    """Orchestrates full repository scans."""

    def __init__(self):
        self._progress: Optional[ScanProgress] = None
        self._lock = threading.Lock()
        self._scan_thread: Optional[threading.Thread] = None
        self._stop_requested = False

        config = get_config()
        state_dir = Path(config.db_path).parent / "scan_state"
        self.incremental = IncrementalTracker(state_dir)

    @property
    def progress(self) -> Optional[ScanProgress]:
        with self._lock:
            return self._progress

    def is_scanning(self) -> bool:
        with self._lock:
            return self._progress is not None and self._progress.is_running

    def trigger_scan(self, callback: Optional[Callable[[ScanProgress], None]] = None) -> None:
        """Trigger a background scan."""
        with self._lock:
            if self._progress and self._progress.is_running:
                return  # Already scanning

            self._progress = ScanProgress(started_at=datetime.utcnow())
            self._stop_requested = False

        self._scan_thread = threading.Thread(target=self._run_scan, args=(callback,), daemon=True)
        self._scan_thread.start()

    def request_stop(self) -> None:
        """Request the current scan to stop."""
        self._stop_requested = True

    def _run_scan(self, callback: Optional[Callable[[ScanProgress], None]] = None) -> None:
        """Run the full scan."""
        errors = []
        repos = discover_all_repos()

        with self._lock:
            self._progress.total_repos = len(repos)
            self._progress.is_running = True
            if callback:
                callback(self._progress)

        scan_id = None
        with session_scope() as session:
            scan = create_scan(session)
            scan_id = scan.id

        try:
            for i, repo_path in enumerate(repos):
                if self._stop_requested:
                    errors.append("Scan stopped by user")
                    break

                repo_str = str(repo_path)

                with self._lock:
                    self._progress.current_repo = repo_str
                    self._progress.scanned_repos = i
                    if callback:
                        callback(self._progress)

                try:
                    self._scan_repo(repo_path, errors)
                except Exception as e:
                    error_msg = f"{repo_str}: {e}"
                    logger.error("Scan error for %s: %s", repo_str, e)
                    errors.append(error_msg)

                # Small delay to not overwhelm the system
                time.sleep(0.01)

            # Cleanup incremental state for missing repos
            existing_paths = [str(p.resolve()) for p in repos]
            self.incremental.cleanup_missing(existing_paths)

        finally:
            with session_scope() as session:
                finish_scan(session, scan_id, len(repos), len(repos) - len(errors), errors)

            with self._lock:
                self._progress.is_running = False
                self._progress.is_complete = True
                self._progress.current_repo = None
                if callback:
                    callback(self._progress)

    def _scan_repo(self, repo_path: Path, errors: List[str]) -> None:
        """Scan a single repository."""
        path_str = str(repo_path.resolve())

        # Check incremental
        if not self.incremental.has_changed(repo_path):
            logger.debug("Skipping unchanged repo: %s", path_str)
            return

        # Extract facts
        facts = extract_project_facts(repo_path)
        if not facts:
            errors.append(f"{path_str}: Failed to extract facts")
            return

        # Save to database
        with session_scope() as session:
            project = upsert_project(session, facts.project)
            session.flush()  # Get project ID

            # Update incremental state
            head_sha = get_head_sha(repo_path) or ""
            wt_hash = ""  # Would need to compute from git module
            self.incremental.update_state(path_str, head_sha, wt_hash)

            # Daily commits
            daily_dict = {dc.date: dc.count for dc in facts.daily_commits}
            upsert_daily_commits(session, project.id, daily_dict)

            # TODOs
            replace_todos(session, project.id, facts.todos)

            # Languages
            replace_languages(session, project.id, facts.languages)

            # Generate summary (async in thread pool)
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(
                    generate_or_update_summary(
                        project_id=project.id,
                        head_sha=head_sha,
                        readme_excerpt=facts.project.readme_excerpt,
                        recent_commits=[],  # Would need to fetch
                        top_todos=[t.text for t in facts.todos[:10]],
                        last_commit_message=facts.project.last_commit_message,
                    )
                )
            finally:
                loop.close()


# Global orchestrator instance
_orchestrator: Optional[ScanOrchestrator] = None


def get_orchestrator() -> ScanOrchestrator:
    """Get the global scan orchestrator."""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = ScanOrchestrator()
    return _orchestrator