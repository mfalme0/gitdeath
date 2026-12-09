"""Scan API routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from projecthub.api.deps import get_db, get_scanner
from projecthub.api.schemas import ScanStatusOut, ScanTriggerOut
from projecthub.scanner.orchestrator import ScanOrchestrator, ScanProgress

router = APIRouter(prefix="/api/scan", tags=["scan"])


@router.post("", response_model=ScanTriggerOut)
def trigger_scan(
    scanner: ScanOrchestrator = Depends(get_scanner),
):
    """Trigger a new scan."""
    if scanner.is_scanning():
        raise HTTPException(status_code=409, detail="Scan already in progress")

    scanner.trigger_scan()
    return ScanTriggerOut(message="Scan started")


@router.get("/status", response_model=ScanStatusOut)
def get_scan_status(
    scanner: ScanOrchestrator = Depends(get_scanner),
):
    """Get current scan status."""
    progress = scanner.progress
    if not progress:
        return ScanStatusOut(
            is_running=False,
            is_complete=False,
            total_repos=0,
            scanned_repos=0,
        )

    return ScanStatusOut(
        is_running=progress.is_running,
        is_complete=progress.is_complete,
        total_repos=progress.total_repos,
        scanned_repos=progress.scanned_repos,
        current_repo=progress.current_repo,
        errors=progress.errors,
    )


@router.get("/history")
def get_scan_history(
    limit: int = 10,
    session: Session = Depends(get_db),
):
    """Get scan history."""
    from projecthub.db.models import Scan

    scans = session.execute(
        select(Scan).order_by(Scan.started_at.desc()).limit(limit)
    ).scalars().all()

    return [
        {
            "id": s.id,
            "started_at": s.started_at,
            "finished_at": s.finished_at,
            "repos_found": s.repos_found,
            "repos_scanned": s.repos_scanned,
            "errors": s.errors,
            "status": s.status,
        }
        for s in scans
    ]