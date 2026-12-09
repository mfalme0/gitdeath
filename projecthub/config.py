"""Configuration management for ProjectHub."""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List, Optional

import tomli_w
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Use standard library tomllib (Python 3.11+) or tomli backport
if sys.version_info >= (3, 11):
    import tomllib as tomli
else:
    import tomli


class Config(BaseSettings):
    """ProjectHub configuration."""

    model_config = SettingsConfigDict(
        env_prefix="PROJECTHUB_",
        env_nested_delimiter="__",
        extra="ignore",
    )

    # Server
    host: str = "127.0.0.1"
    port: int = 8787

    # Watched folders (expanded paths)
    folders: List[str] = Field(default_factory=list)

    # Scan interval in minutes
    scan_interval_minutes: int = 30

    # Ignore globs for discovery
    ignore_globs: List[str] = Field(
        default_factory=lambda: [
            "node_modules",
            ".venv",
            "venv",
            "target",
            "dist",
            "build",
            ".git",
            "__pycache__",
            ".pytest_cache",
            ".mypy_cache",
            ".ruff_cache",
        ]
    )

    # Status thresholds (days)
    active_threshold_days: int = 7
    idle_threshold_days: int = 14

    # Ollama
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.1:8b"
    ollama_timeout_seconds: int = 30

    # Editor command (e.g., "code", "cursor", "vim")
    editor_command: str = "code"

    # Database path
    db_path: str = "~/.local/share/projecthub/projecthub.db"

    @field_validator("folders", mode="before")
    @classmethod
    def expand_folders(cls, v: List[str]) -> List[str]:
        return [os.path.expanduser(p) for p in v]

    @field_validator("db_path", mode="before")
    @classmethod
    def expand_db_path(cls, v: str) -> str:
        return os.path.expanduser(v)


_config: Optional[Config] = None


def get_config() -> Config:
    """Get the global config instance."""
    global _config
    if _config is None:
        _config = _load_config()
    return _config


def _load_config() -> Config:
    """Load config from file, env, and defaults."""
    config_path = _config_file_path()
    data = {}

    if config_path.exists():
        with config_path.open("rb") as f:
            data = tomli.load(f)

    # Environment variables take precedence via pydantic-settings
    return Config(**data)


def _config_file_path() -> Path:
    """Get the config file path."""
    xdg_config = os.environ.get("XDG_CONFIG_HOME")
    if xdg_config:
        return Path(xdg_config) / "projecthub" / "config.toml"
    return Path.home() / ".config" / "projecthub" / "config.toml"


def save_config(config: Config) -> None:
    """Save config to file."""
    config_path = _config_file_path()
    config_path.parent.mkdir(parents=True, exist_ok=True)

    # Save all fields (exclude_unset=True doesn't work well with mutable defaults like lists)
    data = config.model_dump()
    with config_path.open("wb") as f:
        tomli_w.dump(data, f)

    # Update the global cached config
    global _config
    _config = config