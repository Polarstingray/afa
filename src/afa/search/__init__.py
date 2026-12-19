from .astar import AStar
from .bruteforce import BruteForce


def _astar(h):
    return lambda d: AStar(d, h)

def _bruteforce():
    return lambda d: BruteForce(d)

REGISTRY = {
    "bruteforce": _bruteforce(),
    "dijkstra": _astar('zero'),
    "astar-length_diff": _astar("length_diff"),
    "astar-seed": _astar("seed"),
}
