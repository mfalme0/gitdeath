# ProjectHub

A local, self-hosted dashboard that scans folders on your machine and keeps an up-to-date picture of all your side projects. No manual data entry required.

## Features

- **Automatic Discovery**: Point it at parent folders (e.g., `~/projects`, `~/work/side`) and it finds every git repository
- **Rich Project Data**: Branch status, commit history, languages, TODOs, README excerpts, manifest detection
- **Smart Status**: Active (≤7 days), Idle (7-14 days), Stale (>14 days) - configurable thresholds
- **Incremental Scans**: Only re-scans repos that have changed since last scan
- **AI Summaries**: Optional one-sentence summaries via local Ollama (fully works without it)
- **Web Dashboard**: Clean, accessible React frontend served by FastAPI
- **Single Command**: Run with `python -m projecthub` on port 8787

## Quick Start

```bash
# Install dependencies
pip install -e ".[dev]"

# Install frontend dependencies
cd projecthub/frontend && npm install && cd ../..

# Build frontend
cd projecthub/frontend && npm run build && cd ../..

# Initialize database
python -m projecthub init-db

# Add watched folders
python -m projecthub folders --add ~/projects

# Start server
python -m projecthub serve
```

Then open http://127.0.0.1:8787 in your browser.

## Configuration

Create `~/.config/projecthub/config.toml` (copy from `config.example.toml`):

```toml
folders = ["~/projects", "~/work/side"]
scan_interval_minutes = 30
active_threshold_days = 7
idle_threshold_days = 14
ollama_url = "http://127.0.0.1:11434"
ollama_model = "llama3.1:8b"
editor_command = "code"
```

All settings can also be set via environment variables with `PROJECTHUB_` prefix (e.g., `PROJECTHUB_PORT=9000`).

## CLI Commands

```bash
# Start web server
python -m projecthub serve [--host HOST] [--port PORT] [--reload]

# Scan all watched folders
python -m projecthub scan [--force]

# Manage watched folders
python -m projecthub folders --list
python -m projecthub folders --add ~/projects
python -m projecthub folders --remove ~/old-projects

# View/modify config
python -m projecthub config --show
python -m projecthub config --set scan_interval_minutes=60

# Initialize database
python -m projecthub init-db

# Show version
python -m projecthub version
```

## Systemd Service (Auto-start)

```bash
# Copy service file
cp projecthub.service ~/.config/systemd/user/projecthub.service

# Enable and start
systemctl --user daemon-reload
systemctl --user enable --now projecthub

# Check status
systemctl --user status projecthub

# View logs
journalctl --user -u projecthub -f
```

## Dashboard Pages

- **Projects**: Grid of all projects with filtering, search, and stats
- **Activity**: Language breakdown across all projects
- **Needs Attention**: Stale projects, dirty working trees, missing READMEs, many TODOs
- **Watched Folders**: Manage scanned directories
- **Settings**: Configure scan intervals, thresholds, Ollama, editor
- **Project Detail**: Click any project card for commits chart, branches, TODOs, README, languages

## Development

```bash
# Backend linting
ruff check projecthub/

# Type checking
mypy projecthub/

# Run tests
pytest

# Frontend dev server (with API proxy)
cd projecthub/frontend && npm run dev
```

## Architecture

```
projecthub/
├── main.py              # FastAPI app factory
├── config.py            # Configuration management
├── __main__.py          # CLI entrypoint
├── scheduler.py         # APScheduler background jobs
├── db/
│   ├── models.py        # SQLModel tables
│   ├── session.py       # Engine, sessions, migrations
│   └── repo.py          # High-level DB operations
├── scanner/
│   ├── discovery.py     # Find git repos in watched folders
│   ├── git.py           # Git subprocess wrapper
│   ├── extract.py       # Fact extraction orchestration
│   ├── incremental.py   # Incremental scan state
│   ├── language.py      # Language detection
│   ├── todo.py          # TODO/FIXME/HACK extraction
│   ├── manifest.py      # Manifest file detection
│   ├── readme.py        # README extraction
│   ├── summary.py       # Ollama AI summaries
│   └── orchestrator.py  # Scan coordination
├── api/
│   ├── routes/          # API endpoints
│   ├── schemas.py       # Pydantic models
│   └── deps.py          # FastAPI dependencies
└── frontend/            # React + Vite + TypeScript
    └── src/
        ├── components/  # Reusable UI components
        ├── pages/       # Page components
        ├── hooks/       # Custom React hooks
        └── api.ts       # API client
```

## Data Model (SQLite)

- `projects` - Repository metadata and git state
- `daily_commits` - Daily commit counts (12 weeks)
- `todos` - TODO/FIXME/HACK comments (capped at 500/project)
- `languages` - Language line counts per project
- `scans` - Scan run history
- `summaries` - AI-generated summaries (cached by HEAD SHA)
- `watched_folders` - Configured watch directories

## Requirements

- Python 3.12+
- Node.js 18+ (for frontend build)
- Git in PATH
- Optional: Ollama running locally for AI summaries

## License

MIT