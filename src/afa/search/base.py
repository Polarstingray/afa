from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class Result:
    entry: str
    cost: int


@dataclass
class SearchStats:
    nodes_expanded: int = 0
    seconds: float = 0.0


class Searcher(Protocol):
    name: str

    def __init__(self, dictionary: list[str]): ...

    def search(self, query: str, k: int) -> tuple[list[Result], SearchStats]:
        """Top-k entries by edit distance; ties broken alphabetically for determinism."""
        ...
