"""Projects API routes."""
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlmodel import Session

from projecthub.api.deps import get_db, get_config_dep
from projecthub.api.schemas import (
    ProjectListItem,
    ProjectDetail,
    ProjectFilter,
    LanguageStatsOut,
)
from projecthub.db.repo import (
    list_projects,
    count_projects,
    get_project,
    get_daily_commits,
    get_todos,
    get_languages,
    get_all_languages_aggregated,
    get_summary,
)
from projecthub.config import Config

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("", response_model=List[ProjectListItem])
def list_projects_endpoint(
    status: Optional[str] = Query(None, description="Filter by status: active, idle, stale, unknown"),
    language: Optional[str] = Query(None, description="Filter by language"),
    q: Optional[str] = Query(None, description="Search query"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    session: Session = Depends(get_db),
    config: Config = Depends(get_config_dep),
):
    """List projects with optional filters."""
    projects = list_projects(session, status=status, language=language, q=q, limit=limit, offset=offset)

    result = []
    for p in projects:
        # Get languages
        langs = get_languages(session, p.id)
        lang_out = [
            {"name": l.name, "lines": l.lines, "percentage": l.percentage}
            for l in langs
        ]

        # Get TODO count
        from projecthub.db.repo import get_todo_counts_by_kind
        todo_counts = get_todo_counts_by_kind(session, p.id)
        total_todos = sum(todo_counts.values())

        # Parse branches
        import json
        try:
            branches = json.loads(p.branches)
        except json.JSONDecodeError:
            branches = []

        result.append(ProjectListItem(
            id=p.id,
            name=p.name,
            path=p.path,
            remote_url=p.remote_url,
            current_branch=p.current_branch,
            branches=branches,
            is_dirty=p.is_dirty,
            ahead=p.ahead,
            behind=p.behind,
            last_commit_sha=p.last_commit_sha,
            last_commit_date=p.last_commit_date,
            last_commit_author=p.last_commit_author,
            last_commit_message=p.last_commit_message,
            commits_7d=p.commits_7d,
            commits_30d=p.commits_30d,
            commits_90d=p.commits_90d,
            status=p.status,
            readme_excerpt=p.readme_excerpt,
            has_readme=p.has_readme,
            manifest_type=p.manifest_type,
            manifest_data=p.manifest_data,
            scanned_at=p.scanned_at,
            languages=lang_out,
            todo_count=total_todos,
        ))

    return result


@router.get("/count")
def count_projects_endpoint(
    status: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    session: Session = Depends(get_db),
):
    """Get total count of projects matching filters."""
    count = count_projects(session, status=status, language=language, q=q)
    return {"count": count}


@router.get("/{project_id}", response_model=ProjectDetail)
def get_project_endpoint(
    project_id: int,
    session: Session = Depends(get_db),
):
    """Get full project detail."""
    project = get_project(session, project_id)
    if not project:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Project not found")

    # Get languages
    langs = get_languages(session, project.id)
    lang_out = [
        {"name": l.name, "lines": l.lines, "percentage": l.percentage}
        for l in langs
    ]

    # Get daily commits (12 weeks = 84 days)
    daily = get_daily_commits(session, project.id, days=84)
    daily_out = [{"date": d.date, "count": d.count} for d in daily]

    # Get TODOs
    todos = get_todos(session, project.id)
    todo_out = [
        {"id": t.id, "file": t.file, "line": t.line, "kind": t.kind, "text": t.text}
        for t in todos
    ]

    # Get branches
    import json
    try:
        branches_list = json.loads(project.branches)
    except json.JSONDecodeError:
        branches_list = []
    branches_out = [
        {"name": b, "is_current": b == project.current_branch}
        for b in branches_list
    ]

    # Get summary
    summary_obj = get_summary(session, project.id)
    summary_text = summary_obj.text if summary_obj else None

    return ProjectDetail(
        id=project.id,
        name=project.name,
        path=project.path,
        remote_url=project.remote_url,
        current_branch=project.current_branch,
        branches=branches_list,
        is_dirty=project.is_dirty,
        ahead=project.ahead,
        behind=project.behind,
        last_commit_sha=project.last_commit_sha,
        last_commit_date=project.last_commit_date,
        last_commit_author=project.last_commit_author,
        last_commit_message=project.last_commit_message,
        commits_7d=project.commits_7d,
        commits_30d=project.commits_30d,
        commits_90d=project.commits_90d,
        status=project.status,
        readme_excerpt=project.readme_excerpt,
        has_readme=project.has_readme,
        manifest_type=project.manifest_type,
        manifest_data=project.manifest_data,
        scanned_at=project.scanned_at,
        languages=lang_out,
        daily_commits=daily_out,
        todos=todo_out,
        branches_detail=branches_out,
        summary=summary_text,
    )


@router.get("/languages/stats", response_model=List[LanguageStatsOut])
def get_language_stats(
    session: Session = Depends(get_db),
):
    """Get aggregated language statistics across all projects."""
    stats = get_all_languages_aggregated(session)
    return stats