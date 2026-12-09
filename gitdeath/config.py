"""Configuration management for gitdeath."""
from __future__ import annotations

import os
import sys
from enum import Enum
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


class AIProvider(str, Enum):
    """AI provider for summary generation."""
    OLLAMA = "ollama"
    GEMINI = "gemini"
    NVIDIA = "nvidia"


class AIProviderConfig(BaseSettings):
    """Configuration for a specific AI provider."""
    
    # Provider name
    provider: AIProvider = AIProvider.OLLAMA
    
    # Ollama settings
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.1:8b"
    ollama_timeout_seconds: int = 30
    
    # Gemini settings
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-1.5-flash"
    gemini_timeout_seconds: int = 30
    
    # NVIDIA settings
    nvidia_api_key: Optional[str] = None
    nvidia_model: str = "nemotron-3-ultra"
    nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"
    nvidia_timeout_seconds: int = 60
    
    # Active provider
    active_provider: AIProvider = AIProvider.OLLAMA
    
    # Summary settings
    summary_timeout_seconds: int = 30
    summary_max_tokens: int = 200
    
    model_config = SettingsConfigDict(
        env_prefix="GITDEATH_AI_",
        env_nested_delimiter="__",
        extra="ignore",
    )


class GiteaProviderConfig(BaseSettings):
    """Configuration for Gitea instance."""
    
    # Enable Gitea integration
    enabled: bool = False
    
    # Gitea server URL (e.g., "https://git.example.com")
    url: str = "http://127.0.0.1:3000"
    
    # API token (create in Gitea user settings -> Applications -> Generate Token)
    api_token: Optional[str] = None
    
    # Username/organization to scan (optional - scans all accessible if empty)
    username: Optional[str] = None
    
    # Include private repos
    include_private: bool = True
    
    # Include forks
    include_forks: bool = False
    
    # Timeout for API requests
    timeout_seconds: int = 30
    
    model_config = SettingsConfigDict(
        env_prefix="GITDEATH_GITEA_",
        env_nested_delimiter="__",
        extra="ignore",
    )


class AIProvider(str, Enum):
    """AI provider for summary generation."""
    OLLAMA = "ollama"
    GEMINI = "gemini"
    NVIDIA = "nvidia"


class AIProviderConfig(BaseSettings):
    """Configuration for a specific AI provider."""
    
    # Provider name
    provider: AIProvider = AIProvider.OLLAMA
    
    # Ollama settings
    ollama_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "llama3.1:8b"
    ollama_timeout_seconds: int = 30
    
    # Gemini settings
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-1.5-flash"
    gemini_timeout_seconds: int = 30
    
    # NVIDIA settings
    nvidia_api_key: Optional[str] = None
    nvidia_model: str = "nemotron-3-ultra"
    nvidia_base_url: str = "https://integrate.api.nvidia.com/v1"
    nvidia_timeout_seconds: int = 60
    
    # Active provider
    active_provider: AIProvider = AIProvider.OLLAMA
    
    # Summary settings
    summary_timeout_seconds: int = 30
    summary_max_tokens: int = 200
    
    model_config = SettingsConfigDict(
        env_prefix="GITDEATH_AI_",
        env_nested_delimiter="__",
        extra="ignore",
    )


class Config(BaseSettings):
    """gitdeath configuration."""

    model_config = SettingsConfigDict(
        env_prefix="GITDEATH_",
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

    # AI Provider settings
    ai: AIProviderConfig = Field(default_factory=AIProviderConfig)
    
    # Gitea settings
    gitea: GiteaProviderConfig = Field(default_factory=GiteaProviderConfig)

    # Editor command (e.g., "code", "cursor", "vim")
    editor_command: str = "code"

    # Database path
    db_path: str = "~/.local/share/gitdeath/gitdeath.db"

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
        return Path(xdg_config) / "gitdeath" / "config.toml"
    return Path.home() / ".config" / "gitdeath" / "config.toml"


def save_config(config: Config) -> None:
    """Save config to file."""
    config_path = _config_file_path()
    config_path.parent.mkdir(parents=True, exist_ok=True)

    # Save all fields, but filter out None values since TOML doesn't support None
    data = config.model_dump()
    
    def remove_none_values(obj):
        """Recursively remove None values from dict."""
        if isinstance(obj, dict):
            return {k: remove_none_values(v) for k, v in obj.items() if v is not None}
        elif isinstance(obj, list):
            return [remove_none_values(item) for item in obj if item is not None]
        else:
            return obj
    
    data = remove_none_values(data)
    
    with config_path.open("wb") as f:
        tomli_w.dump(data, f)

    # Update the global cached config
    global _config
    _config = config