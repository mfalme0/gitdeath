"""Tests for status determination logic."""
from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from projecthub.config import Config
from projecthub.scanner.extract import determine_status


def test_determine_status_active():
    """Test active status (under 7 days)."""
    config = Config(active_threshold_days=7, idle_threshold_days=14)
    recent = datetime.utcnow() - timedelta(days=3)
    assert determine_status(recent) == "active"


def test_determine_status_idle():
    """Test idle status (7-14 days)."""
    config = Config(active_threshold_days=7, idle_threshold_days=14)
    idle = datetime.utcnow() - timedelta(days=10)
    assert determine_status(idle) == "idle"


def test_determine_status_stale():
    """Test stale status (over 14 days)."""
    config = Config(active_threshold_days=7, idle_threshold_days=14)
    stale = datetime.utcnow() - timedelta(days=20)
    assert determine_status(stale) == "stale"


def test_determine_status_boundaries():
    """Test exact boundary conditions."""
    config = Config(active_threshold_days=7, idle_threshold_days=14)
    now = datetime.utcnow()

    # Exactly 7 days ago -> idle (not < 7)
    assert determine_status(now - timedelta(days=7)) == "idle"
    # Exactly 14 days ago -> stale (not < 14)
    assert determine_status(now - timedelta(days=14)) == "stale"
    # 6 days 23 hours -> active
    assert determine_status(now - timedelta(days=6, hours=23)) == "active"
    # 13 days 23 hours -> idle
    assert determine_status(now - timedelta(days=13, hours=23)) == "idle"


def test_determine_status_none():
    """Test unknown status for None date."""
    assert determine_status(None) == "unknown"


def test_custom_thresholds():
    """Test with custom thresholds."""
    config = Config(active_threshold_days=3, idle_threshold_days=10)
    now = datetime.utcnow()

    assert determine_status(now - timedelta(days=2)) == "active"
    assert determine_status(now - timedelta(days=5)) == "idle"
    assert determine_status(now - timedelta(days=12)) == "stale"