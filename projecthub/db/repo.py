"""High-level database operations."""
from __future__ import annotations

from datetime import datetime, timedelta
from typing import List, Optional, Sequence
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from projecthub.db.models import (
    Project,
    DailyCommit,
    Todo,
    Language,
    Scan,
    Summary,
    WatchedFolder,
)


# Project operations
def upsert_project(session: Session, project: Project) -> Project:
    """Insert or update a project."""
    existing = session.execute(
        select(Project).where(Project.path == project.path)
    ).scalar_one_or_none()

    if existing:
        # Update fields
        for key, value in project.__dict__.items():
            if key not in ("id", "created_at", "_sa_instance_state"):
                setattr(existing, key, value)
        existing.updated_at = datetime.utcnow()
        session.add(existing)
        return existing
    else:
        session.add(project)
        return project


def get_project(session: Session, project_id: int) -> Optional[Project]:
    """Get a project by ID."""
    return session.get(Project, project_id)


def get_project_by_path(session: Session, path: str) -> Optional[Project]:
    """Get a project by path."""
    return session.execute(select(Project).where(Project.path == path)).scalar_one_or_none()


def list_projects(
    session: Session,
    status: Optional[str] = None,
    language: Optional[str] = None,
    q: Optional[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> Sequence[Project]:
    """List projects with optional filters."""
    stmt = select(Project)

    if status:
        stmt = stmt.where(Project.status == status)

    if language:
        stmt = stmt.where(
            Project.id.in_(
                select(Language.project_id).where(Language.name == language)
            )
        )

    if q:
        q_lower = f"%{q.lower()}%"
        stmt = stmt.where(
            (func.lower(Project.name).like(q_lower))
            | (func.lower(Project.path).like(q_lower))
        )

    stmt = stmt.order_by(Project.updated_at.desc()).limit(limit).offset(offset)
    return session.execute(stmt).scalars().all()


def count_projects(
    session: Session,
    status: Optional[str] = None,
    language: Optional[str] = None,
    q: Optional[str] = None,
) -> int:
    """Count projects with optional filters."""
    stmt = select(func.count(Project.id))

    if status:
        stmt = stmt.where(Project.status == status)

    if language:
        stmt = stmt.where(
            Project.id.in_(
                select(Language.project_id).where(Language.name == language)
            )
        )

    if q:
        q_lower = f"%{q.lower()}%"
        stmt = stmt.where(
            (func.lower(Project.name).like(q_lower))
            | (func.lower(Project.path).like(q_lower))
        )

    return session.execute(stmt).scalar_one()


def get_projects_by_status(session: Session) -> dict[str, int]:
    """Get project counts grouped by status."""
    results = session.execute(
        select(Project.status, func.count(Project.id)).group_by(Project.status)
    ).all()
    return {status: count for status, count in results}


# Daily commits
def upsert_daily_commits(session: Session, project_id: int, commits: dict[str, int]) -> None:
    """Upsert daily commit counts."""
    for date_str, count in commits.items():
        existing = session.execute(
            select(DailyCommit).where(
                DailyCommit.project_id == project_id,
                DailyCommit.date == date_str,
            )
        ).scalar_one_or_none()

        if existing:
            existing.count = count
        else:
            session.add(DailyCommit(project_id=project_id, date=date_str, count=count))


def get_daily_commits(
    session: Session, project_id: int, days: int = 84
) -> List[DailyCommit]:
    """Get daily commits for the last N days."""
    cutoff = (datetime.utcnow() - timedelta(days=days)).strftime("%Y-%m-%d")
    return session.execute(
        select(DailyCommit)
        .where(DailyCommit.project_id == project_id, DailyCommit.date >= cutoff)
        .order_by(DailyCommit.date)
    ).scalars().all()


# TODOs
def replace_todos(session: Session, project_id: int, todos: List[Todo]) -> None:
    """Replace all TODOs for a project."""
    # Delete existing
    session.execute(
        select(Todo).where(Todo.project_id == project_id)
    ).delete()

    # Insert new
    for todo in todos:
        todo.project_id = project_id
        session.add(todo)


def get_todos(session: Session, project_id: int) -> List[Todo]:
    """Get TODOs for a project."""
    return session.execute(
        select(Todo).where(Todo.project_id == project_id).order_by(Todo.file, Todo.line)
    ).scalars().all()


def get_todo_counts_by_kind(session: Session, project_id: int) -> dict[str, int]:
    """Get TODO counts grouped by kind."""
    results = session.execute(
        select(Todo.kind, func.count(Todo.id))
        .where(Todo.project_id == project_id)
        .group_by(Todo.kind)
    ).all()
    return {kind: count for kind, count in results}


# Languages
def replace_languages(session: Session, project_id: int, languages: List[Language]) -> None:
    """Replace all languages for a project."""
    session.execute(
        select(Language).where(Language.project_id == project_id)
    ).delete()

    for lang in languages:
        lang.project_id = project_id
        session.add(lang)


def get_languages(session: Session, project_id: int) -> List[Language]:
    """Get languages for a project."""
    return session.execute(
        select(Language)
        .where(Language.project_id == project_id)
        .order_by(Language.lines.desc())
    ).scalars().all()


def get_all_languages_aggregated(session: Session) -> List[dict]:
    """Get aggregated language stats across all projects."""
    results = session.execute(
        select(
            Language.name,
            func.sum(Language.lines).label("total_lines"),
            func.count(func.distinct(Language.project_id)).label("project_count"),
        )
        .group_by(Language.name)
        .order_by(func.sum(Language.lines).desc())
    ).all()

    total = sum(r.total_lines for r in results) or 1
    return [
        {
            "name": r.name,
            "total_lines": r.total_lines,
            "project_count": r.project_count,
            "percentage": round(r.total_lines / total * 100, 1),
        }
        for r in results
    ]


# Scans
def create_scan(session: Session) -> Scan:
    """Create a new scan record."""
    scan = Scan()
    session.add(scan)
    session.commit()
    session.refresh(scan)
    return scan


def finish_scan(session: Session, scan_id: int, repos_found: int, repos_scanned: int, errors: List[str]) -> None:
    """Mark a scan as finished."""
    import json
    scan = session.get(Scan, scan_id)
    if scan:
        scan.finished_at = datetime.utcnow()
        scan.repos_found = repos_found
        scan.repos_scanned = repos_scanned
        scan.errors = json.dumps(errors)
        scan.status = "completed" if not errors else "failed"
        session.add(scan)
        session.commit()


def get_latest_scan(session: Session) -> Optional[Scan]:
    """Get the most recent scan."""
    return session.execute(select(Scan).order_by(Scan.started_at.desc())).scalar_one_or_none()


# Summaries
def upsert_summary(session: Session, project_id: int, head_sha: str, text: str) -> Summary:
    """Insert or update a summary."""
    existing = session.execute(
        select(Summary).where(Summary.project_id == project_id)
    ).scalar_one_or_none()

    if existing:
        existing.head_sha = head_sha
        existing.text = text
        existing.generated_at = datetime.utcnow()
        session.add(existing)
        return existing
    else:
        summary = Summary(project_id=project_id, head_sha=head_sha, text=text)
        session.add(summary)
        return summary


def get_summary(session: Session, project_id: int) -> Optional[Summary]:
    """Get summary for a project."""
    return session.execute(
        select(Summary).where(Summary.project_id == project_id)
    ).scalar_one_or_none()


# Watched folders
def list_watched_folders(session: Session) -> List[WatchedFolder]:
    """List all watched folders."""
    return session.execute(select(WatchedFolder).order_by(WatchedFolder.added_at)).scalars().all()


def add_watched_folder(session: Session, path: str) -> WatchedFolder:
    """Add a watched folder."""
    folder = WatchedFolder(path=path)
    session.add(folder)
    session.commit()
    session.refresh(folder)
    return folder


def remove_watched_folder(session: Session, folder_id: int) -> bool:
    """Remove a watched folder."""
    folder = session.get(WatchedFolder, folder_id)
    if folder:
        session.delete(folder)
        session.commit()
        return True
    return False


# Stats
def get_dashboard_stats(session: Session) -> dict:
    """Get dashboard statistics."""
    now = datetime.utcnow()
    week_ago = now - timedelta(days=7)
    two_weeks_ago = now - timedelta(days=14)

    total_projects = session.execute(select(func.count(Project.id))).scalar_one()

    committed_this_week = session.execute(
        select(func.count(func.distinct(DailyCommit.project_id))).where(
            DailyCommit.date >= week_ago.strftime("%Y-%m-%d"),
            DailyCommit.count > 0,
        )
    ).scalar_one()

    stale_count = session.execute(
        select(func.count(Project.id)).where(
            Project.status == "stale",
        )
    ).scalar_one()

    total_todos = session.execute(select(func.count(Todo.id))).scalar_one()

    return {
        "projects_tracked": total_projects,
        "committed_this_week": committed_this_week,
        "stale_count": stale_count,
        "total_todos": total_todos,
    }