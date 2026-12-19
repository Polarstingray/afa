
"""Wagner-Fischer dynamic programming against every entry"""
from __future__ import annotations

import time

from .base import Result, SearchStats


def edit_distance(a: str, b: str) -> tuple[int, int]:
    """return (distance, cells_filled)."""
    prev = list(range(len(b) + 1))
    cells = len(b) + 1
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1]))
        cells += len(b) + 1
        prev = cur
    return prev[-1], cells


class BruteForce:
    name = "bruteforce"

    def __init__(self, dictionary: list[str]):
        self.dictionary = dictionary

    def search(self, query: str, k: int):
        t0 = time.perf_counter()
        stats = SearchStats()
        scored = []
        for entry in self.dictionary:
            d, cells = edit_distance(query, entry)
            stats.nodes_expanded += cells
            scored.append(Result(entry, d))
        scored.sort(key=lambda r: (r.cost, r.entry))
        stats.seconds = time.perf_counter() - t0
        return scored[:k], stats
