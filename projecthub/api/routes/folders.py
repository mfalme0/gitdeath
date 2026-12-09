"""Watched folders API routes."""
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from projecthub.api.deps import get_db, get_config_dep
from projecthub.api.schemas import WatchedFolderCreate, WatchedFolderOut
from projecthub.config import Config
from projecthub.db.repo import (
    list_watched_folders,
    add_watched_folder,
    remove_watched_folder,
)
from projecthub.config import save_config

router = APIRouter(prefix="/api/folders", tags=["folders"])


@router.get("", response_model=List[WatchedFolderOut])
def list_folders(
    session: Session = Depends(get_db),
):
    """List all watched folders."""
    folders = list_watched_folders(session)
    return [
        WatchedFolderOut(
            id=f.id,
            path=f.path,
            enabled=f.enabled,
            added_at=f.added_at,
        )
        for f in folders
    ]


@router.post("", response_model=WatchedFolderOut, status_code=status.HTTP_201_CREATED)
def add_folder(
    folder: WatchedFolderCreate,
    session: Session = Depends(get_db),
    config: Config = Depends(get_config_dep),
):
    """Add a watched folder."""
    # Add to database
    db_folder = add_watched_folder(session, folder.path)

    # Add to config
    if folder.path not in config.folders:
        config.folders.append(folder.path)
        save_config(config)

    return WatchedFolderOut(
        id=db_folder.id,
        path=db_folder.path,
        enabled=db_folder.enabled,
        added_at=db_folder.added_at,
    )


@router.delete("/{folder_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_folder(
    folder_id: int,
    session: Session = Depends(get_db),
    config: Config = Depends(get_config_dep),
):
    """Remove a watched folder."""
    folder = remove_watched_folder(session, folder_id)
    if not folder:
        raise HTTPException(status_code=404, detail="Folder not found")

    # Remove from config
    if folder.path in config.folders:
        config.folders.remove(folder.path)
        save_config(config)