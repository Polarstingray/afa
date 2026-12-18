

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


SEED_LEN = 3


def _seed_table(g: EditGraph) -> list[list[int]]:
    """f[k][p] = fewest seeds among seeds k.. that cannot be matched exactly, in order, in query[p:]"""
    table = getattr(g, "_seed_table", None)
    if table is not None:
        return table
    q, c = g.query, g.candidate
    n, L = len(q), SEED_LEN
    count = len(c) // L  # a trailing partial chunk is not a seed
    f = [[0] * (n + 1) for _ in range(count + 1)]
    for k in range(count - 1, -1, -1):
        seed = c[k * L:(k + 1) * L]
        nxt, row = f[k + 1], f[k]
        matched = n + 1  # best result of matching seed k at some position >= p
        for p in range(n, -1, -1):
            if q.startswith(seed, p):
                matched = min(matched, nxt[p + L])
            row[p] = min(1 + nxt[p], matched)
    g._seed_table = f
    return f


def seed(s: State, g: EditGraph) -> int:
    """seed heuristic: cut cand into consecutive seeds 
    a seed w/ no exact match in remaining query costs at least 1 edit"""
    i, j = s
    f = _seed_table(g)
    k = min((j + SEED_LEN - 1) // SEED_LEN, len(f) - 1)  # first seed starting at or after j
    return f[k][i]


HEURISTICS = {"zero": zero, "length_diff": length_diff, "seed": seed}
