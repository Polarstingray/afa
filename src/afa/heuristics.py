

"""Heuristics h(state, graph) -> lower bound on remaining edit cost"""

from __future__ import annotations

from .graph import EditGraph, State


def zero(s: State, g: EditGraph) -> int:
    """h = 0 (for Dijkstra)"""
    return 0


def length_diff(s: State, g: EditGraph) -> int:
    """|remaining query - remaining candidate|, at least that many are needed"""
    i, j = s
    n, m = g.goal
    return abs((n - i) - (m - j))


def seed(s: State, g: EditGraph) -> int:
    raise NotImplementedError("seed heuristic not implemented yet")


HEURISTICS = {"zero": zero, "length_diff": length_diff, "seed": seed}
