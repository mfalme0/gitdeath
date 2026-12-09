"""Manifest file detection and parsing."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from projecthub.scanner.git import get_file_list, get_file_content


MANIFEST_FILES = [
    "package.json",
    "pyproject.toml",
    "Cargo.toml",
    "go.mod",
    "build.gradle.kts",
    "build.gradle",
    "pom.xml",
    "Dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "composer.json",
    "Gemfile",
    "requirements.txt",
    "setup.py",
    "setup.cfg",
    "Makefile",
    "CMakeLists.txt",
    "meson.build",
    "Cargo.lock",
    "go.sum",
    "yarn.lock",
    "pnpm-lock.yaml",
    "package-lock.json",
]


def detect_manifests(repo_path: Path) -> List[str]:
    """Detect which manifest files exist in the repo."""
    files = get_file_list(repo_path)
    file_set = set(files)
    return [m for m in MANIFEST_FILES if m in file_set]


def parse_package_json(content: str) -> Dict[str, Any]:
    """Parse package.json."""
    try:
        data = json.loads(content)
        return {
            "name": data.get("name"),
            "version": data.get("version"),
            "description": data.get("description"),
            "main": data.get("main"),
            "scripts": list(data.get("scripts", {}).keys()),
            "dependencies": list(data.get("dependencies", {}).keys()),
            "devDependencies": list(data.get("devDependencies", {}).keys()),
            "keywords": data.get("keywords", []),
            "license": data.get("license"),
        }
    except json.JSONDecodeError:
        return {}


def parse_pyproject_toml(content: str) -> Dict[str, Any]:
    """Parse pyproject.toml (basic)."""
    import re
    data = {}

    # Extract basic fields with regex (toml parsing would be better but adds dependency)
    patterns = {
        "name": r'name\s*=\s*"([^"]+)"',
        "version": r'version\s*=\s*"([^"]+)"',
        "description": r'description\s*=\s*"([^"]+)"',
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, content)
        if match:
            data[key] = match.group(1)

    # Dependencies (simplified)
    deps = []
    in_deps = False
    for line in content.splitlines():
        if line.strip().startswith("[project.dependencies]") or line.strip().startswith("[tool.poetry.dependencies]"):
            in_deps = True
            continue
        if in_deps and line.strip().startswith("["):
            in_deps = False
            continue
        if in_deps and "=" in line:
            dep = line.split("=")[0].strip()
            if dep and not dep.startswith("#"):
                deps.append(dep)

    data["dependencies"] = deps
    return data


def parse_cargo_toml(content: str) -> Dict[str, Any]:
    """Parse Cargo.toml (basic)."""
    import re
    data = {}

    patterns = {
        "name": r'name\s*=\s*"([^"]+)"',
        "version": r'version\s*=\s*"([^"]+)"',
        "description": r'description\s*=\s*"([^"]+)"',
        "edition": r'edition\s*=\s*"([^"]+)"',
    }

    for key, pattern in patterns.items():
        match = re.search(pattern, content)
        if match:
            data[key] = match.group(1)

    # Dependencies
    deps = []
    in_deps = False
    for line in content.splitlines():
        if line.strip() == "[dependencies]":
            in_deps = True
            continue
        if in_deps and line.strip().startswith("["):
            in_deps = False
            continue
        if in_deps and "=" in line:
            dep = line.split("=")[0].strip()
            if dep and not dep.startswith("#"):
                deps.append(dep)

    data["dependencies"] = deps
    return data


def parse_go_mod(content: str) -> Dict[str, Any]:
    """Parse go.mod."""
    data = {}
    lines = content.splitlines()

    for line in lines:
        line = line.strip()
        if line.startswith("module "):
            data["module"] = line[7:].strip()
        elif line.startswith("go "):
            data["go_version"] = line[3:].strip()

    return data


def parse_dockerfile(content: str) -> Dict[str, Any]:
    """Parse Dockerfile (basic)."""
    data = {"base_image": None, "exposed_ports": [], "commands": []}
    for line in content.splitlines():
        line = line.strip()
        if line.startswith("FROM "):
            data["base_image"] = line[5:].strip()
        elif line.startswith("EXPOSE "):
            ports = line[7:].strip().split()
            data["exposed_ports"].extend(ports)
        elif line and not line.startswith("#"):
            data["commands"].append(line.split()[0])
    return data


def parse_docker_compose(content: str) -> Dict[str, Any]:
    """Parse docker-compose.yml (basic)."""
    try:
        import yaml
        data = yaml.safe_load(content)
        if not data:
            return {}
        return {
            "version": data.get("version"),
            "services": list(data.get("services", {}).keys()),
            "networks": list(data.get("networks", {}).keys()),
            "volumes": list(data.get("volumes", {}).keys()),
        }
    except Exception:
        return {}


def parse_manifest(manifest_file: str, content: str) -> Dict[str, Any]:
    """Parse a manifest file based on its name."""
    parsers = {
        "package.json": parse_package_json,
        "pyproject.toml": parse_pyproject_toml,
        "Cargo.toml": parse_cargo_toml,
        "go.mod": parse_go_mod,
        "Dockerfile": parse_dockerfile,
        "docker-compose.yml": parse_docker_compose,
        "docker-compose.yaml": parse_docker_compose,
    }

    parser = parsers.get(manifest_file)
    if parser:
        return parser(content)
    return {}


def analyze_manifests(repo_path: Path) -> Dict[str, Any]:
    """Analyze all manifest files in a repository."""
    manifests = detect_manifests(repo_path)
    result = {"files": manifests, "parsed": {}}

    for manifest in manifests:
        content = get_file_content(repo_path, manifest)
        if content:
            result["parsed"][manifest] = parse_manifest(manifest, content)

    # Determine primary manifest type
    priority = [
        "package.json",
        "pyproject.toml",
        "Cargo.toml",
        "go.mod",
        "build.gradle.kts",
        "build.gradle",
        "pom.xml",
        "composer.json",
        "Gemfile",
        "Dockerfile",
        "docker-compose.yml",
    ]

    for m in priority:
        if m in manifests:
            result["primary"] = m
            break

    return result