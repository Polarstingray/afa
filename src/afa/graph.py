

"""edit graph for one (query, candidate) pair.

a state (i, j) means i chars of the query and j chars 
of the candidate have been consumed. 
edges:
  (i, j)->(i+1, j)   delete query char (cost 1)
  (i, j)->(i, j+1)   insert candidate char (cost 1)
  (i, j)->(i+1, j+1) match (0) / substitute (1)
cheapest path from (0, 0) to (len(query), len(candidate)) is the edit distance
"""
from __future__ import annotations

from typing import Iterator

State = tuple[int, int]


class EditGraph:
    def __init__(self, query: str, candidate: str):
        self.query = query
        self.candidate = candidate
        self.start: State = (0, 0)
        self.goal: State = (len(query), len(candidate))

    def is_goal(self, s: State) -> bool:
        return s == self.goal

    def successors(self, s: State) -> Iterator[tuple[State, int]]:
        i, j = s
        n, m = self.goal
        if i < n:
            yield (i + 1, j), 1
        if j < m:
            yield (i, j + 1), 1
        if i < n and j < m:
            yield (i + 1, j + 1), 0 if self.query[i] == self.candidate[j] else 1
