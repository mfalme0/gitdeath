"""SQLAlchemy 2.0 database models."""
from __future__ import annotations

from datetime import datetime
from typing import Optional, List
from sqlalchemy import ForeignKey, Index, String, Text, Integer, DateTime, Float
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

__all__ = [
    "Base",
    "Project",
    "DailyCommit",
    "Todo",
    "Language",
    "Scan",
    "Summary",
    "WatchedFolder",
]


class Base(DeclarativeBase):
    pass


class Project(Base):
    """A git repository project."""

    __tablename__ = "projects"
    __table_args__ = (
        Index("ix_projects_path", "path", unique=True),
        Index("ix_projects_status", "status"),
    )

    id: Mapped[Optional[int]] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255))
    path: Mapped[str] = mapped_column(String(500), unique=True)
    remote_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Git state
    current_branch: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    branches: Mapped[str] = mapped_column(Text, default="[]")  # JSON list of branch names
    is_dirty: Mapped[bool] = mapped_column(default=False)
    ahead: Mapped[int] = mapped_column(default=0)
    behind: Mapped[int] = mapped_column(default=0)

    # Last commit
    last_commit_sha: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    last_commit_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    last_commit_author: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    last_commit_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Commit counts
    commits_7d: Mapped[int] = mapped_column(default=0)
    commits_30d: Mapped[int] = mapped_column(default=0)
    commits_90d: Mapped[int] = mapped_column(default=0)

    # Status
    status: Mapped[str] = mapped_column(String(20), default="unknown")  # active, idle, stale, unknown

    # README
    readme_excerpt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    has_readme: Mapped[bool] = mapped_column(default=False)

    # Manifest
    manifest_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    manifest_data: Mapped[str] = mapped_column(Text, default="{}")  # JSON

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    scanned_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    daily_commits: Mapped[List["DailyCommit"]] = relationship(back_populates="project", lazy="selectin")
    todos: Mapped[List["Todo"]] = relationship(back_populates="project", lazy="selectin")
    languages: Mapped[List["Language"]] = relationship(back_populates="project", lazy="selectin")
    summary: Mapped[Optional["Summary"]] = relationship(back_populates="project", lazy="selectin")


class DailyCommit(Base):
    """Daily commit count for a project."""

    __tablename__ = "daily_commits"
    __table_args__ = (
        Index("ix_daily_commits_project_date", "project_id", "date", unique=True),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    date: Mapped[str] = mapped_column(String(10))  # YYYY-MM-DD
    count: Mapped[int] = mapped_column(default=0)

    project: Mapped["Project"] = relationship(back_populates="daily_commits", lazy="selectin")


class Todo(Base):
    """A TODO/FIXME/HACK comment."""

    __tablename__ = "todos"
    __table_args__ = (
        Index("ix_todos_project", "project_id"),
        Index("ix_todos_kind", "kind"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    file: Mapped[str] = mapped_column(String(500))
    line: Mapped[int] = mapped_column(Integer)
    kind: Mapped[str] = mapped_column(String(20))  # TODO, FIXME, HACK
    text: Mapped[str] = mapped_column(Text)

    project: Mapped["Project"] = relationship(back_populates="todos", lazy="selectin")


class Language(Base):
    """Language statistics for a project."""

    __tablename__ = "languages"
    __table_args__ = (
        Index("ix_languages_project", "project_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(50))
    lines: Mapped[int] = mapped_column(Integer)
    percentage: Mapped[float] = mapped_column(Float, default=0.0)

    project: Mapped["Project"] = relationship(back_populates="languages", lazy="selectin")


class Scan(Base):
    """A scan run record."""

    __tablename__ = "scans"
    __table_args__ = (
        Index("ix_scans_started_at", "started_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    repos_found: Mapped[int] = mapped_column(default=0)
    repos_scanned: Mapped[int] = mapped_column(default=0)
    errors: Mapped[str] = mapped_column(Text, default="[]")  # JSON list of error strings
    status: Mapped[str] = mapped_column(String(20), default="running")  # running, completed, failed


class Summary(Base):
    """AI-generated summary for a project."""

    __tablename__ = "summaries"
    __table_args__ = (
        Index("ix_summaries_project", "project_id", unique=True),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"), unique=True)
    head_sha: Mapped[str] = mapped_column(String(64))
    text: Mapped[str] = mapped_column(Text)
    generated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    project: Mapped["Project"] = relationship(back_populates="summary", lazy="selectin")


class WatchedFolder(Base):
    """A watched folder configuration."""

    __tablename__ = "watched_folders"
    __table_args__ = (
        Index("ix_watched_folders_path", "path", unique=True),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    path: Mapped[str] = mapped_column(String(500), unique=True)
    enabled: Mapped[bool] = mapped_column(default=True)
    added_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)