"""CLI entrypoint for ProjectHub."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.table import Table

from projecthub.config import get_config, save_config
from projecthub.db.session import create_db_and_tables, run_migrations, session_scope
from projecthub.scanner.orchestrator import get_orchestrator
from projecthub.scanner.discovery import discover_all_repos
from projecthub.scanner.extract import extract_project_facts
from projecthub.db.repo import upsert_project, upsert_daily_commits, replace_todos, replace_languages

console = Console()


@click.group()
@click.version_option(version="0.1.0", prog_name="ProjectHub")
def cli():
    """Local dashboard for all your side projects."""
    pass


@cli.command()
@click.option("--host", "-h", default=None, help="Host to bind to")
@click.option("--port", "-p", default=None, type=int, help="Port to bind to")
@click.option("--reload", is_flag=True, help="Enable auto-reload")
def serve(host: Optional[str], port: Optional[int], reload: bool):
    """Start the ProjectHub web server."""
    import uvicorn

    config = get_config()
    host = host or config.host
    port = port or config.port

    console.print(f"Starting ProjectHub on http://{host}:{port}")
    uvicorn.run(
        "projecthub.main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info",
    )


@cli.command()
@click.option("--force", "-f", is_flag=True, help="Force scan even if unchanged")
def scan(force: bool):
    """Scan all watched folders for repositories."""
    config = get_config()

    if not config.folders:
        console.print("[yellow]No watched folders configured. Add folders first.[/yellow]")
        return

    console.print("Discovering repositories...")
    repos = discover_all_repos()
    console.print(f"Found {len(repos)} repositories")

    if not repos:
        return

    orchestrator = get_orchestrator()
    if orchestrator.is_scanning():
        console.print("[yellow]Scan already in progress[/yellow]")
        return

    # Run scan synchronously for CLI
    with console.status("Scanning...") as status:
        errors = []
        scanned = 0

        for repo_path in repos:
            status.update(f"Scanning {repo_path.name}...")

            # Check incremental unless forced
            if not force and not orchestrator.incremental.has_changed(repo_path):
                console.print(f"  [dim]Skipping unchanged: {repo_path.name}[/dim]")
                continue

            facts = extract_project_facts(repo_path)
            if not facts:
                errors.append(f"{repo_path}: Failed to extract facts")
                continue

            with session_scope() as session:
                project = upsert_project(session, facts.project)
                session.flush()

                upsert_daily_commits(session, project.id, {dc.date: dc.count for dc in facts.daily_commits})
                replace_todos(session, project.id, facts.todos)
                replace_languages(session, project.id, facts.languages)

                # Update incremental state
                from projecthub.scanner.git import get_head_sha
                head_sha = get_head_sha(repo_path) or ""
                orchestrator.incremental.update_state(str(repo_path.resolve()), head_sha, "")

            scanned += 1

        console.print(f"[green]Scanned {scanned} repositories[/green]")
        if errors:
            console.print(f"[red]{len(errors)} errors:[/red]")
            for e in errors:
                console.print(f"  [red]{e}[/red]")


@cli.command()
@click.option("--list", "-l", "list_folders", is_flag=True, help="List watched folders")
@click.option("--add", "-a", default=None, help="Add a folder to watch")
@click.option("--remove", "-r", default=None, help="Remove a folder by path")
def folders(list_folders: bool, add: Optional[str], remove: Optional[str]):
    """Manage watched folders."""
    config = get_config()

    if list_folders or (not add and not remove):
        if not config.folders:
            console.print("No watched folders configured.")
        else:
            table = Table(title="Watched Folders")
            table.add_column("Path", style="cyan")
            for folder in config.folders:
                table.add_row(folder)
            console.print(table)

    if add:
        path = Path(add).expanduser().resolve()
        if not path.exists():
            console.print(f"[red]Path does not exist: {path}[/red]")
            return

        if str(path) not in config.folders:
            config.folders.append(str(path))
            save_config(config)
            console.print(f"[green]Added: {path}[/green]")
        else:
            console.print(f"[yellow]Already watching: {path}[/yellow]")

    if remove:
        path = Path(remove).expanduser().resolve()
        path_str = str(path)
        if path_str in config.folders:
            config.folders.remove(path_str)
            save_config(config)
            console.print(f"[green]Removed: {path}[/green]")
        else:
            console.print(f"[yellow]Not watching: {path}[/yellow]")


@cli.command()
@click.option("--show", "-s", is_flag=True, help="Show current config")
@click.option("--set", "set_key", default=None, help="Set a config value (key=value)")
def config(show: bool, set_key: Optional[str]):
    """Manage configuration."""
    config = get_config()

    if show:
        table = Table(title="Configuration")
        table.add_column("Key", style="cyan")
        table.add_column("Value", style="white")
        for key, value in config.model_dump().items():
            table.add_row(key, str(value))
        console.print(table)

    if set_key:
        if "=" not in set_key:
            console.print("[red]Format: key=value[/red]")
            return

        key, value = set_key.split("=", 1)
        if hasattr(config, key):
            # Try to convert to appropriate type
            field_type = type(getattr(config, key))
            try:
                if field_type == bool:
                    value = value.lower() in ("true", "1", "yes", "on")
                elif field_type == int:
                    value = int(value)
                elif field_type == list:
                    value = json.loads(value)
                setattr(config, key, value)
                save_config(config)
                console.print(f"[green]Set {key} = {value}[/green]")
            except Exception as e:
                console.print(f"[red]Invalid value: {e}[/red]")
        else:
            console.print(f"[red]Unknown config key: {key}[/red]")


@cli.command()
def init_db():
    """Initialize the database."""
    create_db_and_tables()
    run_migrations()
    console.print("[green]Database initialized[/green]")


@cli.command()
def version():
    """Show version."""
    from projecthub import __version__
    console.print(f"ProjectHub {__version__}")


if __name__ == "__main__":
    cli()