"""Pydantic schemas for API requests/responses."""
from __future__ import annotations

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


# Project schemas
class LanguageOut(BaseModel):
    name: str
    lines: int
    percentage: float


class TodoOut(BaseModel):
    id: int
    file: str
    line: int
    kind: str
    text: str


class DailyCommitOut(BaseModel):
    date: str
    count: int


class BranchOut(BaseModel):
    name: str
    is_current: bool


class ProjectBase(BaseModel):
    id: int
    name: str
    path: str
    remote_url: Optional[str] = None
    current_branch: Optional[str] = None
    branches: List[str] = []
    is_dirty: bool
    ahead: int
    behind: int
    last_commit_sha: Optional[str] = None
    last_commit_date: Optional[datetime] = None
    last_commit_author: Optional[str] = None
    last_commit_message: Optional[str] = None
    commits_7d: int
    commits_30d: int
    commits_90d: int
    status: str
    readme_excerpt: Optional[str] = None
    has_readme: bool
    manifest_type: Optional[str] = None
    manifest_data: str
    scanned_at: Optional[datetime] = None


class ProjectListItem(ProjectBase):
    """Project for list view."""
    languages: List[LanguageOut] = []
    todo_count: int = 0


class ProjectDetail(ProjectBase):
    """Project with full detail."""
    languages: List[LanguageOut] = []
    daily_commits: List[DailyCommitOut] = []
    todos: List[TodoOut] = []
    branches_detail: List[BranchOut] = []
    summary: Optional[str] = None


class ProjectFilter(BaseModel):
    status: Optional[str] = None
    language: Optional[str] = None
    q: Optional[str] = None
    limit: int = 50
    offset: int = 0


# Stats schemas
class StatsOut(BaseModel):
    projects_tracked: int
    committed_this_week: int
    stale_count: int
    total_todos: int


class LanguageStatsOut(BaseModel):
    name: str
    total_lines: int
    project_count: int
    percentage: float


# Scan schemas
class ScanStatusOut(BaseModel):
    is_running: bool
    is_complete: bool
    total_repos: int
    scanned_repos: int
    current_repo: Optional[str] = None
    errors: List[str] = []


class ScanTriggerOut(BaseModel):
    message: str


# Watched folder schemas
class WatchedFolderBase(BaseModel):
    path: str
    enabled: bool = True


class WatchedFolderCreate(WatchedFolderBase):
    pass


class WatchedFolderOut(WatchedFolderBase):
    id: int
    added_at: datetime


# Config schemas
class ConfigOut(BaseModel):
    host: str
    port: int
    folders: List[str]
    scan_interval_minutes: int
    ignore_globs: List[str]
    active_threshold_days: int
    idle_threshold_days: int
    ollama_url: str
    ollama_model: str
    editor_command: str


class ConfigUpdate(BaseModel):
    folders: Optional[List[str]] = None
    scan_interval_minutes: Optional[int] = None
    ignore_globs: Optional[List[str]] = None
    active_threshold_days: Optional[int] = None
    idle_threshold_days: Optional[int] = None
    ollama_url: Optional[str] = None
    ollama_model: Optional[str] = None
    editor_command: Optional[str] = None


# Open in editor
class OpenInEditorRequest(BaseModel):
    project_id: int