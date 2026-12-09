"""Scanner package."""
from gitdeath.scanner.orchestrator import ScanOrchestrator, get_orchestrator, ScanProgress
from gitdeath.scanner.discovery import discover_all_repos, find_repos
from gitdeath.scanner.extract import extract_project_facts, extract_and_summarize, ExtractedFacts
from gitdeath.scanner.incremental import IncrementalTracker, RepoState
from gitdeath.scanner.git import run_git, is_git_repo, GitError, GitResult
from gitdeath.scanner.gitea import GiteaClient, GiteaRepo, discover_gitea_repos

__all__ = [
    "ScanOrchestrator",
    "get_orchestrator",
    "ScanProgress",
    "discover_all_repos",
    "find_repos",
    "extract_project_facts",
    "extract_and_summarize",
    "ExtractedFacts",
    "IncrementalTracker",
    "RepoState",
    "run_git",
    "is_git_repo",
    "GitError",
    "GitResult",
    "GiteaClient",
    "GiteaRepo",
    "discover_gitea_repos",
]