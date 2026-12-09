"""Git subprocess wrapper with timeouts and error handling."""
from __future__ import annotations

import subprocess
import shlex
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

from projecthub.config import get_config


@dataclass
class GitResult:
    """Result of a git command."""
    stdout: str
    stderr: str
    returncode: int
    success: bool


class GitError(Exception):
    """Git command error."""
    def __init__(self, message: str, stderr: str = "", returncode: int = -1):
        super().__init__(message)
        self.stderr = stderr
        self.returncode = returncode


DEFAULT_TIMEOUT = 30


def run_git(
    args: List[str],
    cwd: Path,
    timeout: int = DEFAULT_TIMEOUT,
    capture_stderr: bool = True,
) -> GitResult:
    """Run a git command."""
    cmd = ["git"] + args
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        return GitResult(
            stdout=result.stdout.strip(),
            stderr=result.stderr.strip() if capture_stderr else "",
            returncode=result.returncode,
            success=result.returncode == 0,
        )
    except subprocess.TimeoutExpired:
        raise GitError(f"git {' '.join(args)} timed out after {timeout}s", returncode=-1)
    except FileNotFoundError:
        raise GitError("git not found in PATH", returncode=-1)
    except Exception as e:
        raise GitError(f"git {' '.join(args)} failed: {e}", returncode=-1)


def is_git_repo(path: Path) -> bool:
    """Check if a path is a git repository."""
    return (path / ".git").exists()


def get_remote_url(path: Path) -> Optional[str]:
    """Get the remote origin URL."""
    result = run_git(["config", "--get", "remote.origin.url"], path)
    if result.success and result.stdout:
        return result.stdout
    return None


def get_current_branch(path: Path) -> Optional[str]:
    """Get the current branch name."""
    result = run_git(["branch", "--show-current"], path)
    if result.success and result.stdout:
        return result.stdout
    # Check for detached HEAD
    result = run_git(["rev-parse", "--abbrev-ref", "HEAD"], path)
    if result.success and result.stdout != "HEAD":
        return result.stdout
    return None


def get_branches(path: Path) -> List[str]:
    """Get list of local branch names."""
    result = run_git(["branch", "--format=%(refname:short)"], path)
    if result.success:
        return [b for b in result.stdout.split("\n") if b]
    return []


def get_status(path: Path) -> Tuple[bool, int, int]:
    """Get working tree status: (is_dirty, ahead, behind)."""
    # Porcelain status for dirty check
    result = run_git(["status", "--porcelain"], path)
    is_dirty = bool(result.stdout.strip()) if result.success else False

    # Ahead/behind
    ahead = 0
    behind = 0
    branch = get_current_branch(path)
    if branch:
        # @{{u}} is git shorthand for upstream branch; escape braces for f-string
        result = run_git(["rev-list", "--left-right", "--count", f"{branch}...@{{u}}"], path)
        if result.success and result.stdout:
            parts = result.stdout.split("\t")
            if len(parts) == 2:
                ahead = int(parts[0])
                behind = int(parts[1])

    return is_dirty, ahead, behind


def get_last_commit(path: Path) -> Optional[dict]:
    """Get last commit info."""
    result = run_git(
        ["log", "-1", "--format=%H|%ct|%an|%s"],
        path,
    )
    if result.success and result.stdout:
        parts = result.stdout.split("|", 3)
        if len(parts) == 4:
            return {
                "sha": parts[0],
                "date": int(parts[1]),
                "author": parts[2],
                "message": parts[3],
            }
    return None


def get_commit_counts(path: Path, since_days: List[int]) -> dict[int, int]:
    """Get commit counts for various time windows."""
    counts = {}
    for days in since_days:
        since = f"{days} days ago"
        result = run_git(
            ["log", "--oneline", f"--since={since}", "--format=%H"],
            path,
        )
        if result.success:
            counts[days] = len([l for l in result.stdout.split("\n") if l])
        else:
            counts[days] = 0
    return counts


def get_daily_commits(path: Path, weeks: int = 12) -> dict[str, int]:
    """Get daily commit counts for the last N weeks."""
    since = f"{weeks} weeks ago"
    result = run_git(
        ["log", f"--since={since}", "--format=%ad", "--date=short"],
        path,
    )
    counts: dict[str, int] = {}
    if result.success:
        for line in result.stdout.split("\n"):
            line = line.strip()
            if line:
                counts[line] = counts.get(line, 0) + 1
    return counts


def get_recent_commits(path: Path, limit: int = 15) -> List[dict]:
    """Get recent commit messages."""
    result = run_git(
        ["log", f"-{limit}", "--format=%H|%ct|%an|%s"],
        path,
    )
    commits = []
    if result.success:
        for line in result.stdout.split("\n"):
            line = line.strip()
            if line:
                parts = line.split("|", 3)
                if len(parts) == 4:
                    commits.append({
                        "sha": parts[0],
                        "date": int(parts[1]),
                        "author": parts[2],
                        "message": parts[3],
                    })
    return commits


def get_head_sha(path: Path) -> Optional[str]:
    """Get the current HEAD SHA."""
    result = run_git(["rev-parse", "HEAD"], path)
    if result.success and result.stdout:
        return result.stdout
    return None


def get_working_tree_hash(path: Path) -> str:
    """Get a hash representing the working tree state (tracked files + unstaged changes)."""
    import hashlib
    
    # Hash staged files (index)
    result = run_git(["ls-files", "-s"], path)
    parts = []
    if result.success and result.stdout:
        parts.append(result.stdout)
    
    # Hash unstaged changes
    result = run_git(["diff", "--name-only"], path)
    if result.success and result.stdout:
        parts.append("unstaged:" + result.stdout)
    
    # Hash untracked files
    result = run_git(["ls-files", "--others", "--exclude-standard"], path)
    if result.success and result.stdout:
        parts.append("untracked:" + result.stdout)
    
    if parts:
        combined = "\n".join(parts)
        return hashlib.sha256(combined.encode()).hexdigest()[:16]
    return ""


def get_file_list(path: Path) -> List[str]:
    """Get list of all tracked files."""
    result = run_git(["ls-files"], path)
    if result.success:
        return [f for f in result.stdout.split("\n") if f]
    return []


def get_file_content(path: Path, file_path: str) -> Optional[str]:
    """Get content of a file from the index."""
    result = run_git(["show", f"HEAD:{file_path}"], path)
    if result.success:
        return result.stdout
    return None


def get_diff_stat(path: Path) -> Tuple[int, int]:
    """Get lines added/removed in working tree."""
    result = run_git(["diff", "--numstat"], path)
    added = 0
    removed = 0
    if result.success:
        for line in result.stdout.split("\n"):
            if line:
                parts = line.split("\t")
                if len(parts) >= 2:
                    try:
                        added += int(parts[0]) if parts[0] != "-" else 0
                        removed += int(parts[1]) if parts[1] != "-" else 0
                    except ValueError:
                        pass
    return added, removed