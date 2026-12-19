import pytest

from afa.search.bruteforce import BruteForce, edit_distance


@pytest.mark.parametrize("a,b,d", [("", "", 0), ("kitten", "sitting", 3), ("git", "git", 0), ("gti", "git", 2), ("ls", "", 2)])
def test_edit_distance(a, b, d):
    assert edit_distance(a, b)[0] == d


def test_topk_ranked():
    res, _ = BruteForce(["git", "gist", "grep", "ls"]).search("gti", 2)
    assert [r.entry for r in res][0] == "git"