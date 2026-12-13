"""Load the candidate dictionary: $PATH binaries, shell history, or a word file."""
from __future__ import annotations

import os
from pathlib import Path


def from_path() -> list[str]:
    names: set[str] = set()
    for d in os.environ.get("PATH", "").split(os.pathsep):
        try:
            for e in os.scandir(d):
                if e.is_file() and os.access(e.path, os.X_OK):
                    names.add(e.name)
        except OSError:
            continue
    return sorted(names)


def from_history(path: str | None = None) -> list[str]:
    """Unique first words from a bash/zsh history file."""
    p = Path(path) if path else Path.home() / ".bash_history"
    if not p.exists():
        return []
    words: set[str] = set()
    for line in p.read_text(errors="ignore").splitlines():
        if line.startswith(": "):  # zsh extended history: ": ts:0;cmd"
            line = line.split(";", 1)[-1]
        parts = line.split()
        if parts:
            words.add(parts[0])
    return sorted(words)


def from_file(path: str) -> list[str]:
    return sorted({l.strip() for l in Path(path).read_text().splitlines() if l.strip()})


def load(source: str, arg: str | None = None) -> list[str]:
    if source == "path":
        return from_path()
    if source == "history":
        return from_history(arg)
    if source == "file":
        if not arg:
            raise ValueError("--source file requires --file PATH")
        return from_file(arg)
    raise ValueError(f"unknown source: {source}")
