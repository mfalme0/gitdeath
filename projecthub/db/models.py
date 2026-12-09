"""SQLModel database models."""
from __future__ import annotations

from datetime import datetime
from typing import Optional, List
from sqlmodel import Field, Relationship, SQLModel, Index


class Project(SQLModel, table=True):
    """A git repository project."""

    __tablename__ = "projects"
    __table_args__ = (
        Index("ix_projects_path", "path", unique=True),
        Index("ix_projects_status", "status"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    path: str
    remote_url: Optional[str] = None

    # Git state
    current_branch: Optional[str] = None
    branches: str = "[]"  # JSON list of branch names
    is_dirty: bool = False
    ahead: int = 0
    behind: int = 0

    # Last commit
    last_commit_sha: Optional[str] = None
    last_commit_date: Optional[datetime] = None
    last_commit_author: Optional[str] = None
    last_commit_message: Optional[str] = None

    # Commit counts
    commits_7d: int = 0
    commits_30d: int = 0
    commits_90d: int = 0

    # Status
    status: str = "unknown"  # active, idle, stale, unknown

    # README
    readme_excerpt: Optional[str] = None
    has_readme: bool = False

    # Manifest
    manifest_type: Optional[str] = None  # package.json, pyproject.toml, etc.
    manifest_data: str = "{}"  # JSON

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    scanned_at: Optional[datetime] = None

    # Relationships
    daily_commits: List["DailyCommit"] = Relationship(back_populates="project")
    todos: List["Todo"] = Relationship(back_populates="project")
    languages: List["Language"] = Relationship(back_populates="project")
    summary: Optional["Summary"] = Relationship(back_populates="project")


class DailyCommit(SQLModel, table=True):
    """Daily commit count for a project."""

    __tablename__ = "daily_commits"
    __table_args__ = (
        Index("ix_daily_commits_project_date", "project_id", "date", unique=True),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="projects.id", ondelete="CASCADE")
    date: str  # YYYY-MM-DD
    count: int = 0

    project: Optional[Project] = Relationship(back_populates="daily_commits")


class Todo(SQLModel, table=True):
    """A TODO/FIXME/HACK comment."""

    __tablename__ = "todos"
    __table_args__ = (
        Index("ix_todos_project", "project_id"),
        Index("ix_todos_kind", "kind"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="projects.id", ondelete="CASCADE")
    file: str
    line: int
    kind: str  # TODO, FIXME, HACK
    text: str

    project: Optional[Project] = Relationship(back_populates="todos")


class Language(SQLModel, table=True):
    """Language statistics for a project."""

    __tablename__ = "languages"
    __table_args__ = (
        Index("ix_languages_project", "project_id"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="projects.id", ondelete="CASCADE")
    name: str
    lines: int
    percentage: float = 0.0

    project: Optional[Project] = Relationship(back_populates="languages")


class Scan(SQLModel, table=True):
    """A scan run record."""

    __tablename__ = "scans"
    __table_args__ = (
        Index("ix_scans_started_at", "started_at"),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    started_at: datetime = Field(default_factory=datetime.utcnow)
    finished_at: Optional[datetime] = None
    repos_found: int = 0
    repos_scanned: int = 0
    errors: str = "[]"  # JSON list of error strings
    status: str = "running"  # running, completed, failed


class Summary(SQLModel, table=True):
    """AI-generated summary for a project."""

    __tablename__ = "summaries"
    __table_args__ = (
        Index("ix_summaries_project", "project_id", unique=True),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="projects.id", ondelete="CASCADE", unique=True)
    head_sha: str
    text: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)

    project: Optional[Project] = Relationship(back_populates="summary")


class WatchedFolder(SQLModel, table=True):
    """A watched folder configuration."""

    __tablename__ = "watched_folders"
    __table_args__ = (
        Index("ix_watched_folders_path", "path", unique=True),
    )

    id: Optional[int] = Field(default=None, primary_key=True)
    path: str
    enabled: bool = True
    added_at: datetime = Field(default_factory=datetime.utcnow)