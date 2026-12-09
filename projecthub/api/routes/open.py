"""Open in editor API route."""
from __future__ import annotations

import subprocess
import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from projecthub.api.deps import get_db, get_config_dep
from projecthub.api.schemas import OpenInEditorRequest
from projecthub.config import Config
from projecthub.db.repo import get_project

router = APIRouter(prefix="/api/projects", tags=["projects"])
logger = logging.getLogger(__name__)


@router.post("/{project_id}/open")
def open_in_editor(
    project_id: int,
    session: Session = Depends(get_db),
    config: Config = Depends(get_config_dep),
):
    """Open a project in the configured editor."""
    project = get_project(session, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    editor_cmd = config.editor_command
    if not editor_cmd:
        raise HTTPException(status_code=400, detail="No editor configured")

    try:
        # Run editor command with project path
        subprocess.Popen([editor_cmd, project.path], start_new_session=True)
        return {"message": f"Opening {project.path} in {editor_cmd}"}
    except FileNotFoundError:
        raise HTTPException(status_code=400, detail=f"Editor '{editor_cmd}' not found")
    except Exception as e:
        logger.error("Failed to open editor: %s", e)
        raise HTTPException(status_code=500, detail=f"Failed to open editor: {e}")