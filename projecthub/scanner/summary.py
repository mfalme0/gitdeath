"""AI summary generation via Ollama."""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Optional

import httpx

from projecthub.config import get_config
from projecthub.db.models import Summary
from projecthub.db.repo import get_summary, upsert_summary
from projecthub.db.session import session_scope

logger = logging.getLogger(__name__)


@dataclass
class SummaryInput:
    """Input for summary generation."""
    readme_excerpt: Optional[str]
    recent_commits: list[str]  # Last 15 commit messages
    top_todos: list[str]  # Top TODO texts


def build_prompt(input_data: SummaryInput) -> str:
    """Build the prompt for Ollama."""
    parts = [
        "Summarize this project in ONE sentence (max 160 chars).",
        "Focus on: what it does, current state, what needs attention.",
        "Be concise and specific. No fluff.",
        "",
    ]

    if input_data.readme_excerpt:
        parts.append(f"README excerpt:\n{input_data.readme_excerpt[:1000]}")
        parts.append("")

    if input_data.recent_commits:
        parts.append("Recent commits:")
        for msg in input_data.recent_commits[:15]:
            parts.append(f"  - {msg}")
        parts.append("")

    if input_data.top_todos:
        parts.append("Top TODOs:")
        for todo in input_data.top_todos[:10]:
            parts.append(f"  - {todo}")
        parts.append("")

    parts.append("One-sentence summary:")
    return "\n".join(parts)


async def generate_summary_ollama(input_data: SummaryInput) -> Optional[str]:
    """Generate summary using Ollama."""
    config = get_config()
    prompt = build_prompt(input_data)

    try:
        async with httpx.AsyncClient(timeout=config.ollama_timeout_seconds) as client:
            response = await client.post(
                f"{config.ollama_url}/api/generate",
                json={
                    "model": config.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": 100,
                    },
                },
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "").strip()
    except httpx.ConnectError:
        logger.warning("Ollama not reachable at %s", config.ollama_url)
        return None
    except httpx.TimeoutException:
        logger.warning("Ollama request timed out")
        return None
    except Exception as e:
        logger.warning("Ollama error: %s", e)
        return None


def get_fallback_summary(last_commit_message: Optional[str]) -> str:
    """Get fallback summary from last commit."""
    if last_commit_message:
        # Truncate to 160 chars
        msg = last_commit_message.strip()
        if len(msg) > 160:
            msg = msg[:157] + "..."
        return msg
    return "No summary available"


async def generate_or_update_summary(
    project_id: int,
    head_sha: str,
    readme_excerpt: Optional[str],
    recent_commits: list[str],
    top_todos: list[str],
    last_commit_message: Optional[str],
) -> str:
    """Generate or retrieve cached summary."""
    # Check cache
    with session_scope() as session:
        existing = get_summary(session, project_id)
        if existing and existing.head_sha == head_sha:
            return existing.text

    # Generate new summary
    input_data = SummaryInput(
        readme_excerpt=readme_excerpt,
        recent_commits=recent_commits,
        top_todos=top_todos,
    )

    summary_text = await generate_summary_ollama(input_data)

    if summary_text is None:
        summary_text = get_fallback_summary(last_commit_message)

    # Cache it
    with session_scope() as session:
        upsert_summary(session, project_id, head_sha, summary_text)

    return summary_text