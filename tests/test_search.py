import random

import pytest

from afa.graph import EditGraph
from afa.heuristics import HEURISTICS
from afa.search import REGISTRY
from afa.search.bruteforce import edit_distance

DICT = sorted(["git", "gist", "grep", "gzip", "docker", "dock", "ls", "less", "cat", "cut",
               "curl", "code", "python", "pytest", "pip", "pidof", "tar", "top", "touch"])


@pytest.mark.parametrize("a,b,d", [("gti", "git", 2), ("", "abc", 3), ("abc", "abc", 0),
                                   ("kitten", "sitting", 3), ("dokcer", "docker", 2)])
def test_edit_distance(a, b, d):
    assert edit_distance(a, b)[0] == d


def test_edit_distance_cells():
    assert edit_distance("abc", "de")[1] == 4 * 3


def test_graph_successors_and_goal():
    g = EditGraph("ab", "a")
    assert g.goal == (2, 1) and g.is_goal((2, 1))
    assert sorted(g.successors((0, 0))) == [((0, 1), 1), ((1, 0), 1), ((1, 1), 0)]
    assert list(g.successors((2, 1))) == []


def test_algorithms_agree():
    rng = random.Random(1)
    searchers = {n: make(DICT) for n, make in REGISTRY.items()}
    for _ in range(30):
        w = rng.choice(DICT)
        i = rng.randrange(len(w))
        q = w[:i] + rng.choice("abcxyz") + w[i + 1:]
        answers = {n: s.search(q, 4)[0] for n, s in searchers.items()}
        ref = answers["bruteforce"]
        assert all(a == ref for a in answers.values()), (q, answers)


def test_ties_alphabetical_and_k():
    res, _ = REGISTRY["astar-seed"](DICT).search("cat", 3)
    assert len(res) == 3
    assert res == sorted(res, key=lambda r: (r.cost, r.entry))
    assert REGISTRY["dijkstra"](DICT).search("cat", 0)[0] == []


@pytest.mark.parametrize("name", ["zero", "length_diff", "seed"])
def test_heuristics_admissible(name):
    """h(s) never exceeds the true remaining cost from s to the goal."""
    h = HEURISTICS[name]
    for q, c in [("gti", "git"), ("dokcer", "docker"), ("pytest", "pyton"), ("abcabc", "abcxbcabc"), ("", "abcdef")]:
        g = EditGraph(q, c)
        n, m = g.goal
        # exact remaining cost via DP from the goal backwards
        rem = {(n, m): 0}
        for i in range(n, -1, -1):
            for j in range(m, -1, -1):
                if (i, j) != (n, m):
                    rem[i, j] = min(w + rem[s] for s, w in g.successors((i, j)))
        for (i, j), cost in rem.items():
            assert h((i, j), g) <= cost, (name, q, c, i, j)


            
