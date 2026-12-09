"""Tests for status determination logic."""
from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from projecthub.scanner.extract import determine_status


def test_determine_status_active():
    """Test active status (under 7 days)."""
    recent = datetime.utcnow() - timedelta(days=3)
    assert determine_status(recent, 7, 14) == "active"


def test_determine_status_idle():
    """Test idle status (7-14 days)."""
    idle = datetime.utcnow() - timedelta(days=10)
    assert determine_status(idle, 7, 14) == "idle"


def test_determine_status_stale():
    """Test stale status (over 14 days)."""
    stale = datetime.utcnow() - timedelta(days=20)
    assert determine_status(stale, 7, 14) == "stale"


def test_determine_status_boundaries():
    """Test exact boundary conditions."""
    now = datetime.utcnow()

    # Exactly 7 days ago -> idle (not < 7)
    assert determine_status(now - timedelta(days=7), 7, 14) == "idle"
    # Exactly 14 days ago -> stale (not < 14)
    assert determine_status(now - timedelta(days=14), 7, 14) == "stale"
    # 6 days 23 hours -> active
    assert determine_status(now - timedelta(days=6, hours=23), 7, 14) == "active"
    # 13 days 23 hours -> idle
    assert determine_status(now - timedelta(days=13, hours=23), 7, 14) == "idle"


def test_determine_status_none():
    """Test unknown status for None date."""
    assert determine_status(None, 7, 14) == "unknown"


def test_custom_thresholds():
    """Test with custom thresholds."""
    now = datetime.utcnow()

    assert determine_status(now - timedelta(days=2), 3, 10) == "active"
    assert determine_status(now - timedelta(days=5), 3, 10) == "idle"
    assert determine_status(now - timedelta(days=12), 3, 10) == "stale"