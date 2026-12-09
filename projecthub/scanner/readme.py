"""README extraction."""
from __future__ import annotations

from pathlib import Path
from typing import Optional, Tuple

from projecthub.scanner.git import get_file_list, get_file_content


README_NAMES = [
    "README.md",
    "README.markdown",
    "README.rst",
    "README.txt",
    "README",
    "Readme.md",
    "readme.md",
]


def find_readme(repo_path: Path) -> Optional[str]:
    """Find the README file in a repo."""
    files = get_file_list(repo_path)
    file_set = set(files)

    for name in README_NAMES:
        if name in file_set:
            return name
    return None


def extract_readme(repo_path: Path) -> Tuple[bool, Optional[str]]:
    """Extract README content (first ~2000 chars)."""
    readme_file = find_readme(repo_path)
    if not readme_file:
        return False, None

    content = get_file_content(repo_path, readme_file)
    if not content:
        return True, None

    # Limit to ~2000 chars
    excerpt = content[:2000]
    return True, excerpt