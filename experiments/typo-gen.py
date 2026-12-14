

"""typo generator"""
from __future__ import annotations

import random

_ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"] # key rows on keyboard


def _build_adj() -> dict[str, str]:
    pos = {c: (r, i) for r, row in enumerate(_ROWS) for i, c in enumerate(row)}
    adj = {}
    for c, (r, i) in pos.items():
        adj[c] = "".join(o for o, (r2, i2) in pos.items()
                         if o != c and abs(r - r2) <= 1 and abs(i - i2) <= 1)
    return adj

ADJACENT = _build_adj()


def adj_sub(w: str, rng: random.Random) -> str:
    idx = [i for i, c in enumerate(w) if c in ADJACENT]
    if not idx:
        return w
    i = rng.choice(idx)
    return w[:i] + rng.choice(ADJACENT[w[i]]) + w[i + 1:]



def transpose(w: str, rng: random.Random) -> str:
    if len(w) < 2:
        return w
    i = rng.randrange(len(w) - 1)
    return w[:i] + w[i + 1] + w[i] + w[i + 2:]


def delete(w: str, rng: random.Random) -> str:
    if len(w) < 2:
        return w
    i = rng.randrange(len(w))
    return w[:i] + w[i + 1:]


def make_typo(w: str, rng: random.Random) -> str:
    return rng.choice([adjacent_sub, transpose, delete])(w, rng)







