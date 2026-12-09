"""Stats API routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlmodel import Session

from projecthub.api.deps import get_db
from projecthub.api.schemas import StatsOut
from projecthub.db.repo import get_dashboard_stats, get_projects_by_status

router = APIRouter(prefix="/api/stats", tags=["stats"])


@router.get("", response_model=StatsOut)
def get_stats(
    session: Session = Depends(get_db),
):
    """Get dashboard statistics."""
    stats = get_dashboard_stats(session)
    return stats


@router.get("/by-status")
def get_status_counts(
    session: Session = Depends(get_db),
):
    """Get project counts grouped by status."""
    counts = get_projects_by_status(session)
    # Ensure all statuses are present
    for status in ["active", "idle", "stale", "unknown"]:
        if status not in counts:
            counts[status] = 0
    return counts