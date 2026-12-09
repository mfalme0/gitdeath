"""Gitea API client for repository discovery."""
from __future__ import annotations

import logging
from typing import List, Optional

import httpx

from gitdeath.config import get_config
from gitdeath.scanner.git import is_git_repo

logger = logging.getLogger(__name__)


class GiteaRepo:
    """Represents a Gitea repository."""
    
    def __init__(
        self,
        name: str,
        full_name: str,
        clone_url: str,
        ssh_url: str,
        html_url: str,
        private: bool,
        fork: bool,
        default_branch: str,
        description: Optional[str] = None,
    ):
        self.name = name
        self.full_name = full_name
        self.clone_url = clone_url
        self.ssh_url = ssh_url
        self.html_url = html_url
        self.private = private
        self.fork = fork
        self.default_branch = default_branch
        self.description = description


class GiteaClient:
    """Client for interacting with Gitea API."""
    
    def __init__(self):
        config = get_config()
        self.base_url = config.gitea.url.rstrip("/")
        self.api_token = config.gitea.api_token
        self.username = config.gitea.username
        self.include_private = config.gitea.include_private
        self.include_forks = config.gitea.include_forks
        self.timeout = config.gitea.timeout_seconds
        
        self.headers = {
            "Accept": "application/json",
        }
        if self.api_token:
            self.headers["Authorization"] = f"token {self.api_token}"
    
    async def _request(self, method: str, endpoint: str, **kwargs) -> httpx.Response:
        """Make an HTTP request to Gitea API."""
        url = f"{self.base_url}/api/v1{endpoint}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.request(
                method,
                url,
                headers=self.headers,
                **kwargs,
            )
            response.raise_for_status()
            return response
    
    async def get_user_repos(self, username: str, page: int = 1, limit: int = 50) -> List[GiteaRepo]:
        """Get repositories for a user/organization."""
        repos = []
        page = page
        
        while True:
            response = await self._request(
                "GET",
                f"/users/{username}/repos",
                params={"page": page, "limit": limit},
            )
            data = response.json()
            
            if not data:
                break
            
            for repo_data in data:
                repo = GiteaRepo(
                    name=repo_data["name"],
                    full_name=repo_data["full_name"],
                    clone_url=repo_data["clone_url"],
                    ssh_url=repo_data["ssh_url"],
                    html_url=repo_data["html_url"],
                    private=repo_data.get("private", False),
                    fork=repo_data.get("fork", False),
                    default_branch=repo_data.get("default_branch", "main"),
                    description=repo_data.get("description"),
                )
                
                # Filter based on config
                if repo.private and not self.include_private:
                    continue
                if repo.fork and not self.include_forks:
                    continue
                
                repos.append(repo)
            
            if len(data) < limit:
                break
            page += 1
        
        return repos
    
    async def get_org_repos(self, org: str, page: int = 1, limit: int = 50) -> List[GiteaRepo]:
        """Get repositories for an organization."""
        repos = []
        page = page
        
        while True:
            response = await self._request(
                "GET",
                f"/orgs/{org}/repos",
                params={"page": page, "limit": limit},
            )
            data = response.json()
            
            if not data:
                break
            
            for repo_data in data:
                repo = GiteaRepo(
                    name=repo_data["name"],
                    full_name=repo_data["full_name"],
                    clone_url=repo_data["clone_url"],
                    ssh_url=repo_data["ssh_url"],
                    html_url=repo_data["html_url"],
                    private=repo_data.get("private", False),
                    fork=repo_data.get("fork", False),
                    default_branch=repo_data.get("default_branch", "main"),
                    description=repo_data.get("description"),
                )
                
                # Filter based on config
                if repo.private and not self.include_private:
                    continue
                if repo.fork and not self.include_forks:
                    continue
                
                repos.append(repo)
            
            if len(data) < limit:
                break
            page += 1
        
        return repos
    
    async def get_current_user(self) -> Optional[dict]:
        """Get current authenticated user info."""
        try:
            response = await self._request("GET", "/user")
            return response.json()
        except Exception:
            return None
    
    async def test_connection(self) -> bool:
        """Test connection to Gitea."""
        try:
            user = await self.get_current_user()
            return user is not None
        except Exception:
            return False
    
    async def discover_all_repos(self) -> List[GiteaRepo]:
        """Discover all accessible repositories based on config."""
        all_repos = []
        
        # If username specified, get user repos
        if self.username:
            repos = await self.get_user_repos(self.username)
            all_repos.extend(repos)
        
        # If no username, try to get current user's repos
        if not self.username:
            user = await self.get_current_user()
            if user and user.get("login"):
                repos = await self.get_user_repos(user["login"])
                all_repos.extend(repos)
        
        return all_repos


async def discover_gitea_repos() -> List[GiteaRepo]:
    """Discover repositories from configured Gitea instance."""
    config = get_config()
    
    if not config.gitea.enabled:
        logger.info("Gitea integration disabled")
        return []
    
    if not config.gitea.api_token:
        logger.warning("Gitea API token not configured")
        return []
    
    client = GiteaClient()
    
    try:
        connected = await client.test_connection()
        if not connected:
            logger.warning("Failed to connect to Gitea")
            return []
    except Exception as e:
        logger.error(f"Gitea connection test failed: {e}")
        return []
    
    repos = await client.discover_all_repos()
    logger.info(f"Discovered {len(repos)} repositories from Gitea")
    
    return repos