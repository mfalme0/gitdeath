"""APScheduler background job management."""
from __future__ import annotations

import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from projecthub.config import get_config
from projecthub.scanner.orchestrator import get_orchestrator

logger = logging.getLogger(__name__)

_scheduler: BackgroundScheduler | None = None


def scan_job() -> None:
    """Background scan job."""
    logger.info("Running scheduled scan...")
    orchestrator = get_orchestrator()
    if not orchestrator.is_scanning():
        orchestrator.trigger_scan()
    else:
        logger.warning("Scan already in progress, skipping scheduled scan")


def start_scheduler() -> None:
    """Start the background scheduler."""
    global _scheduler

    if _scheduler is not None:
        return

    config = get_config()

    _scheduler = BackgroundScheduler()
    _scheduler.add_job(
        scan_job,
        trigger=IntervalTrigger(minutes=config.scan_interval_minutes),
        id="periodic_scan",
        name="Periodic repository scan",
        replace_existing=True,
    )

    _scheduler.start()
    logger.info(f"Scheduler started with interval {config.scan_interval_minutes} minutes")


def stop_scheduler() -> None:
    """Stop the background scheduler."""
    global _scheduler

    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
        logger.info("Scheduler stopped")