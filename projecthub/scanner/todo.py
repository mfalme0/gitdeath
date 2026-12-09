"""TODO/FIXME/HACK comment extraction."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from projecthub.scanner.git import get_file_list, get_file_content


@dataclass
class TodoItem:
    """A TODO/FIXME/HACK comment."""
    file: str
    line: int
    kind: str
    text: str


# Pattern to match TODO/FIXME/HACK comments
# Matches: // TODO: something, # FIXME: something, /* HACK: something */, etc.
TODO_PATTERN = re.compile(
    r"""
    (?:                         # Comment start
        //                      # Line comment (JS, TS, Java, C++, etc.)
        | #                     # Line comment (Python, Ruby, Shell, etc.)
        | /\*                   # Block comment start (C, CSS, etc.)
        | <!--                  # HTML comment
        | ;                     # Line comment (Lisp, Assembly, etc.)
        | %                     # Line comment (LaTeX, Erlang, etc.)
        | --                    # Line comment (SQL, Lua, Haskell, etc.)
    )
    \s*                         # Optional whitespace
    (TODO|FIXME|HACK|XXX|BUG|NOTE|OPTIMIZE|REVIEW)  # Keywords
    [:\)\s]                     # Colon, parenthesis, or whitespace
    \s*                         # Optional whitespace
    (.+)                        # The comment text
    """,
    re.IGNORECASE | re.VERBOSE,
)

# Also match block comment endings
BLOCK_END_PATTERN = re.compile(r"\*/|-->")

MAX_TODOS_PER_PROJECT = 500


def extract_todos_from_content(content: str, file_path: str) -> List[TodoItem]:
    """Extract TODOs from file content."""
    todos = []
    lines = content.splitlines()

    in_block_comment = False
    block_start_line = 0

    for i, line in enumerate(lines, start=1):
        # Check for block comment start/end
        if "/*" in line and "*/" not in line:
            in_block_comment = True
            block_start_line = i
        elif "*/" in line:
            in_block_comment = False

        # Skip if we're in a block comment but not at the start
        if in_block_comment and i != block_start_line:
            continue

        # Search for TODO patterns
        matches = TODO_PATTERN.finditer(line)
        for match in matches:
            kind = match.group(1).upper()
            text = match.group(2).strip()

            # Clean up trailing block comment end
            text = BLOCK_END_PATTERN.sub("", text).strip()

            if text:
                todos.append(TodoItem(
                    file=file_path,
                    line=i,
                    kind=kind,
                    text=text[:500],  # Limit text length
                ))

    return todos


def extract_todos(repo_path: Path, max_todos: int = MAX_TODOS_PER_PROJECT) -> List[TodoItem]:
    """Extract all TODOs from a repository."""
    files = get_file_list(repo_path)
    all_todos = []

    for file_rel in files:
        content = get_file_content(repo_path, file_rel)
        if content is None:
            continue

        todos = extract_todos_from_content(content, file_rel)
        all_todos.extend(todos)

        if len(all_todos) >= max_todos:
            break

    return all_todos[:max_todos]