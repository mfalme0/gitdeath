"""Config API routes for AI provider settings."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from gitdeath.api.deps import get_db, get_config_dep
from gitdeath.config import AIProvider, Config, AIProviderConfig, save_config

router = APIRouter(prefix="/api/config", tags=["config"])


@router.get("/ai", response_model=AIProviderConfig)
def get_ai_config(
    config: Config = Depends(get_config_dep),
):
    """Get current AI provider configuration."""
    return config.ai


@router.put("/ai", response_model=AIProviderConfig)
def update_ai_config(
    ai_config: AIProviderConfig,
    config: Config = Depends(get_config_dep),
):
    """Update AI provider configuration."""
    config.ai = ai_config
    save_config(config)
    return config.ai


@router.post("/ai/test")
async def test_ai_connection(
    provider: str = "ollama",
    config: Config = Depends(get_config_dep),
):
    """Test connection to AI provider."""
    from gitdeath.config import AIProvider
    from gitdeath.scanner.summary import (
        generate_summary_ollama,
        generate_summary_gemini,
        generate_summary_nvidia,
    )
    from gitdeath.scanner.summary import SummaryInput

    ai_config = config.ai
    provider = AIProvider(provider)
    
    test_input = SummaryInput(
        readme_excerpt="Test project for connection testing.",
        recent_commits=["Initial commit", "Add feature X"],
        top_todos=["Add tests", "Improve docs"],
    )

    try:
        if provider == AIProvider.OLLAMA:
            from gitdeath.scanner.summary import generate_summary_ollama
            result = await generate_summary_ollama(
                SummaryInput(
                    readme_excerpt="Test",
                    recent_commits=["test"],
                    top_todos=["test"],
                ),
                get_config(),
            )
        elif provider == AIProvider.GEMINI:
            from gitdeath.scanner.summary import generate_summary_gemini
            result = await generate_summary_gemini(
                SummaryInput(
                    readme_excerpt="Test",
                    recent_commits=["test"],
                    top_todos=["test"],
                ),
                get_config(),
            )
        elif provider == AIProvider.NVIDIA:
            from gitdeath.scanner.summary import generate_summary_nvidia
            result = await generate_summary_nvidia(
                SummaryInput(
                    readme_excerpt="Test",
                    recent_commits=["test"],
                    top_todos=["test"],
                ),
                get_config(),
            )
        else:
            raise HTTPException(status_code=400, detail=f"Unknown provider: {provider}")

        if result:
            return {"success": True, "message": f"Connected to {provider.value}", "sample": result[:100]}
        else:
            return {"success": False, "message": f"Connected to {provider.value} but got empty response"}

    except Exception as e:
        return {"success": False, "message": f"Connection failed: {str(e)}"}