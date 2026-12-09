"""Fact extraction for a single repository."""
from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from projecthub.config import get_config
from projecthub.scanner.git import (
    get_remote_url,
    get_current_branch,
    get_branches,
    get_status,
    get_last_commit,
    get_commit_counts,
    get_daily_commits,
    get_recent_commits,
    get_head_sha,
)
from projecthub.scanner.language import analyze_repo_languages
from projecthub.scanner.todo import extract_todos, TodoItem
from projecthub.scanner.manifest import analyze_manifests
from projecthub.scanner.readme import extract_readme
from projecthub.scanner.summary import generate_or_update_summary
from projecthub.db.models import Project, DailyCommit, Todo, Language

logger = logging.getLogger(__name__)


@dataclass
class ExtractedFacts:
    """All facts extracted from a repository."""
    project: Project
    daily_commits: List[DailyCommit]
    todos: List[Todo]
    languages: List[Language]


def determine_status(last_commit_date: Optional[datetime], active_threshold: int = 7, idle_threshold: int = 14) -> str:
    """Determine project status from last commit date."""
    if not last_commit_date:
        return "unknown"

    now = datetime.utcnow()
    days_since = (now - last_commit_date).days

    if days_since < active_threshold:
        return "active"
    elif days_since < idle_threshold:
        return "idle"
    else:
        return "stale"


def extract_project_facts(repo_path: Path) -> Optional[ExtractedFacts]:
    """Extract all facts from a repository."""
    try:
        # Basic info
        name = repo_path.name
        path_str = str(repo_path.resolve())
        remote_url = get_remote_url(repo_path)

        # Git state
        current_branch = get_current_branch(repo_path)
        branches = get_branches(repo_path)
        is_dirty, ahead, behind = get_status(repo_path)

        # Last commit
        last_commit = get_last_commit(repo_path)
        last_commit_sha = last_commit["sha"] if last_commit else None
        last_commit_date = (
            datetime.utcfromtimestamp(last_commit["date"]) if last_commit else None
        )
        last_commit_author = last_commit["author"] if last_commit else None
        last_commit_message = last_commit["message"] if last_commit else None

        # Commit counts
        commit_counts = get_commit_counts(repo_path, [7, 30, 90])

        # Status
        config = get_config()
        status = determine_status(last_commit_date, config.active_threshold_days, config.idle_threshold_days)

        # README
        has_readme, readme_excerpt = extract_readme(repo_path)

        # Manifest
        manifest_data = analyze_manifests(repo_path)
        manifest_type = manifest_data.get("primary")

        # Create project object
        project = Project(
            name=name,
            path=path_str,
            remote_url=remote_url,
            current_branch=current_branch,
            branches=str(branches),
            is_dirty=is_dirty,
            ahead=ahead,
            behind=behind,
            last_commit_sha=last_commit_sha,
            last_commit_date=last_commit_date,
            last_commit_author=last_commit_author,
            last_commit_message=last_commit_message,
            commits_7d=commit_counts.get(7, 0),
            commits_30d=commit_counts.get(30, 0),
            commits_90d=commit_counts.get(90, 0),
            status=status,
            readme_excerpt=readme_excerpt,
            has_readme=has_readme,
            manifest_type=manifest_type,
            manifest_data=str(manifest_data).replace("'", '"'),
            scanned_at=datetime.utcnow(),
        )

        # Daily commits
        daily_data = get_daily_commits(repo_path, weeks=12)
        daily_commits = [
            DailyCommit(date=date, count=count)
            for date, count in daily_data.items()
        ]

        # TODOs
        todo_items = extract_todos(repo_path)
        todos = [
            Todo(file=t.file, line=t.line, kind=t.kind, text=t.text)
            for t in todo_items
        ]

        # Languages
        lang_data = analyze_repo_languages(repo_path)
        total_lines = sum(lines for _, lines in lang_data)
        languages = []
        for name, lines in lang_data[:10]:  # Top 10
            percentage = (lines / total_lines * 100) if total_lines > 0 else 0
            languages.append(Language(name=name, lines=lines, percentage=round(percentage, 1)))

        return ExtractedFacts(
            project=project,
            daily_commits=daily_commits,
            todos=todos,
            languages=languages,
        )

    except Exception as e:
        logger.exception("Failed to extract facts from %s", repo_path)
        return None


async def extract_and_summarize(repo_path: Path, project_id: int) -> Optional[ExtractedFacts]:
    """Extract facts and generate summary."""
    facts = extract_project_facts(repo_path)
    if not facts:
        return None

    # Generate summary
    head_sha = get_head_sha(repo_path) or ""
    recent_commits_data = get_recent_commits(repo_path, limit=15)
    recent_commit_messages = [c["message"] for c in recent_commits_data]
    top_todo_texts = [t.text for t in facts.todos[:10]]

    summary_text = await generate_or_update_summary(
        project_id=project_id,
        head_sha=head_sha,
        readme_excerpt=facts.project.readme_excerpt,
        recent_commits=recent_commit_messages,
        top_todos=top_todo_texts,
        last_commit_message=facts.project.last_commit_message,
    )

    # Update project with summary
    facts.project.readme_excerpt = summary_text

    return facts