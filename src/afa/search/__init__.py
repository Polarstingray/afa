from .astar import AStar


def _astar(h):
    return lambda d: AStar(d, h)


REGISTRY = {
    "dijkstra": _astar('zero'),
    "astar-length_diff": _astar("length_diff"),
    "astar-seed": _astar("seed"),
}