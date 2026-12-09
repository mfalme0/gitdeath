"""AI summary generation via multiple providers (Ollama, Gemini, NVIDIA)."""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from typing import Optional

import httpx

from gitdeath.config import AIProvider, get_config
from gitdeath.db.models import Summary
from gitdeath.db.repo import get_summary, upsert_summary
from gitdeath.db.session import session_scope

logger = logging.getLogger(__name__)


@dataclass
class SummaryInput:
    """Input for summary generation."""
    readme_excerpt: Optional[str]
    recent_commits: list[str]  # Last 15 commit messages
    top_todos: list[str]  # Top TODO texts


def build_prompt(input_data: SummaryInput) -> str:
    """Build the prompt for AI providers."""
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


async def generate_summary_ollama(input_data: SummaryInput, config) -> Optional[str]:
    """Generate summary using Ollama."""
    prompt = build_prompt(input_data)
    ai_config = config.ai

    try:
        async with httpx.AsyncClient(timeout=ai_config.ollama_timeout_seconds) as client:
            response = await client.post(
                f"{ai_config.ollama_url}/api/generate",
                json={
                    "model": ai_config.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.3,
                        "num_predict": ai_config.summary_max_tokens,
                    },
                },
            )
            response.raise_for_status()
            data = response.json()
            return data.get("response", "").strip()
    except httpx.ConnectError:
        logger.warning("Ollama not reachable at %s", ai_config.ollama_url)
        return None
    except httpx.TimeoutException:
        logger.warning("Ollama request timed out")
        return None
    except Exception as e:
        logger.warning("Ollama error: %s", e)
        return None


async def generate_summary_gemini(input_data: SummaryInput, config) -> Optional[str]:
    """Generate summary using Google Gemini API."""
    prompt = build_prompt(input_data)
    ai_config = config.ai

    if not ai_config.gemini_api_key:
        logger.warning("Gemini API key not configured")
        return None

    try:
        async with httpx.AsyncClient(timeout=ai_config.gemini_timeout_seconds) as client:
            response = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{ai_config.gemini_model}:generateContent",
                params={"key": ai_config.gemini_api_key},
                json={
                    "contents": [{
                        "parts": [{"text": prompt}]
                    }],
                    "generationConfig": {
                        "temperature": 0.3,
                        "maxOutputTokens": ai_config.summary_max_tokens,
                    },
                },
            )
            response.raise_for_status()
            data = response.json()
            # Extract text from Gemini response
            candidates = data.get("candidates", [])
            if candidates:
                content = candidates[0].get("content", {})
                parts = content.get("parts", [])
                if parts:
                    return parts[0].get("text", "").strip()
            return None
    except httpx.TimeoutException:
        logger.warning("Gemini request timed out")
        return None
    except Exception as e:
        logger.warning("Gemini error: %s", e)
        return None


async def generate_summary_nvidia(input_data: SummaryInput, config) -> Optional[str]:
    """Generate summary using NVIDIA API."""
    prompt = build_prompt(input_data)
    ai_config = config.ai

    if not ai_config.nvidia_api_key:
        logger.warning("NVIDIA API key not configured")
        return None

    try:
        async with httpx.AsyncClient(timeout=ai_config.nvidia_timeout_seconds) as client:
            response = await client.post(
                f"{ai_config.nvidia_base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {ai_config.nvidia_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": ai_config.nvidia_model,
                    "messages": [
                        {"role": "system", "content": "You are a concise technical summarizer."},
                        {"role": "user", "content": prompt},
                    ],
                    "temperature": 0.3,
                    "max_tokens": ai_config.summary_max_tokens,
                },
            )
            response.raise_for_status()
            data = response.json()
            choices = data.get("choices", [])
            if choices:
                return choices[0].get("message", {}).get("content", "").strip()
            return None
    except httpx.TimeoutException:
        logger.warning("NVIDIA request timed out")
        return None
    except Exception as e:
        logger.warning("NVIDIA error: %s", e)
        return None


def get_fallback_summary(last_commit_message: Optional[str]) -> str:
    """Get fallback summary from last commit."""
    if last_commit_message:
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
    """Generate or retrieve cached summary using configured AI provider."""
    # Check cache
    with session_scope() as session:
        existing = get_summary(session, project_id)
        if existing and existing.head_sha == head_sha:
            return existing.text

    # Generate new summary
    config = get_config()
    input_data = SummaryInput(
        readme_excerpt=readme_excerpt,
        recent_commits=recent_commits,
        top_todos=top_todos,
    )

    # Select provider based on config
    ai_config = config.ai
    provider = ai_config.active_provider

    summary_text = None

    if provider == AIProvider.OLLAMA:
        summary_text = await generate_summary_ollama(input_data, config)
    elif provider == AIProvider.GEMINI:
        summary_text = await generate_summary_gemini(input_data, config)
    elif provider == AIProvider.NVIDIA:
        summary_text = await generate_summary_nvidia(input_data, config)

    if summary_text is None:
        summary_text = get_fallback_summary(last_commit_message)

    # Cache it
    with session_scope() as session:
        upsert_summary(session, project_id, head_sha, summary_text)

    return summary_text