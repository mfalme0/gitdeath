"""Language detection by file extension."""
from __future__ import annotations

from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

from projecthub.scanner.git import get_file_list, get_file_content


# Extension to language mapping (subset of linguist)
EXTENSION_MAP = {
    # JavaScript/TypeScript
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".mts": "TypeScript",
    ".cts": "TypeScript",

    # Python
    ".py": "Python",
    ".pyw": "Python",
    ".pyi": "Python",

    # Rust
    ".rs": "Rust",

    # Go
    ".go": "Go",

    # Java
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".scala": "Scala",
    ".groovy": "Groovy",

    # C/C++
    ".c": "C",
    ".h": "C",
    ".cpp": "C++",
    ".hpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".hxx": "C++",

    # C#
    ".cs": "C#",

    # Ruby
    ".rb": "Ruby",
    ".rake": "Ruby",
    ".gemspec": "Ruby",

    # PHP
    ".php": "PHP",
    ".phtml": "PHP",

    # Swift
    ".swift": "Swift",

    # Shell
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".fish": "Shell",

    # Web
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "Sass",
    ".less": "Less",
    ".vue": "Vue",
    ".svelte": "Svelte",

    # Config/Data
    ".json": "JSON",
    ".yaml": "YAML",
    ".yml": "YAML",
    ".toml": "TOML",
    ".xml": "XML",
    ".md": "Markdown",
    ".markdown": "Markdown",
    ".rst": "reStructuredText",

    # Docker
    "Dockerfile": "Dockerfile",
    ".dockerignore": "Dockerfile",

    # SQL
    ".sql": "SQL",

    # Lua
    ".lua": "Lua",

    # R
    ".r": "R",
    ".R": "R",

    # Dart
    ".dart": "Dart",

    # Elixir
    ".ex": "Elixir",
    ".exs": "Elixir",

    # Haskell
    ".hs": "Haskell",
    ".lhs": "Haskell",

    # OCaml
    ".ml": "OCaml",
    ".mli": "OCaml",

    # F#
    ".fs": "F#",
    ".fsx": "F#",

    # Clojure
    ".clj": "Clojure",
    ".cljs": "Clojure",
    ".cljc": "Clojure",

    # Erlang
    ".erl": "Erlang",
    ".hrl": "Erlang",

    # Perl
    ".pl": "Perl",
    ".pm": "Perl",

    # PowerShell
    ".ps1": "PowerShell",

    # Terraform
    ".tf": "HCL",
    ".tfvars": "HCL",

    # Protobuf
    ".proto": "Protobuf",

    # GraphQL
    ".graphql": "GraphQL",
    ".gql": "GraphQL",

    # Assembly
    ".asm": "Assembly",
    ".s": "Assembly",

    # Makefile
    "Makefile": "Makefile",
    "makefile": "Makefile",

    # CMake
    "CMakeLists.txt": "CMake",
    ".cmake": "CMake",

    # Bazel
    "BUILD": "Starlark",
    "BUILD.bazel": "Starlark",
    ".bzl": "Starlark",

    # Zig
    ".zig": "Zig",

    # V
    ".v": "V",

    # Nim
    ".nim": "Nim",

    # Crystal
    ".cr": "Crystal",

    # Julia
    ".jl": "Julia",

    # Raku
    ".raku": "Raku",
    ".rakumod": "Raku",

    # Solidity
    ".sol": "Solidity",

    # Vyper
    ".vy": "Vyper",
}


# Files/folders to ignore for language detection
VENDORED_DIRS = {
    "node_modules",
    "vendor",
    "dist",
    "build",
    "target",
    ".git",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "venv",
    ".venv",
    "env",
    ".env",
    "bower_components",
    "jspm_packages",
    "packages",
    "third_party",
    "external",
    "deps",
    "_build",
    "deps",
    "Pods",
    "Carthage",
    ".gradle",
    "gradle",
    "out",
    "bin",
    "obj",
}


VENDORED_FILES = {
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "Cargo.lock",
    "go.sum",
    "composer.lock",
    "Gemfile.lock",
    "Pipfile.lock",
    "poetry.lock",
    "requirements.txt",
    "requirements-dev.txt",
    "requirements-test.txt",
    "constraints.txt",
    "yarn.lock",
    "package-lock.json",
    "pnpm-lock.yaml",
    ".lock",
}


def is_vendored(path: Path) -> bool:
    """Check if a file path is in a vendored directory or is a vendored file."""
    parts = path.parts
    for part in parts:
        if part in VENDORED_DIRS:
            return True
    if path.name in VENDORED_FILES:
        return True
    # Check for minified files
    if path.name.endswith(".min.js") or path.name.endswith(".min.css"):
        return True
    return False


def detect_language(file_path: Path) -> Optional[str]:
    """Detect language from file extension or name."""
    # Check exact filename first (e.g., Dockerfile, Makefile)
    if file_path.name in EXTENSION_MAP:
        return EXTENSION_MAP[file_path.name]

    # Check extension
    suffix = file_path.suffix.lower()
    if suffix in EXTENSION_MAP:
        return EXTENSION_MAP[suffix]

    # Check double extension (e.g., .d.ts)
    if len(file_path.suffixes) >= 2:
        double_ext = "".join(file_path.suffixes[-2:]).lower()
        if double_ext in EXTENSION_MAP:
            return EXTENSION_MAP[double_ext]

    return None


def count_lines(content: str) -> int:
    """Count non-empty lines in content."""
    return sum(1 for line in content.splitlines() if line.strip())


def analyze_repo_languages(repo_path: Path) -> List[Tuple[str, int]]:
    """Analyze languages in a repository. Returns list of (language, lines)."""
    files = get_file_list(repo_path)
    lang_lines = Counter()

    for file_rel in files:
        file_path = Path(file_rel)
        if is_vendored(file_path):
            continue

        lang = detect_language(file_path)
        if not lang:
            continue

        content = get_file_content(repo_path, file_rel)
        if content is None:
            continue

        lines = count_lines(content)
        if lines > 0:
            lang_lines[lang] += lines

    # Sort by lines descending
    return sorted(lang_lines.items(), key=lambda x: x[1], reverse=True)