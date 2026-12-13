"""A* over one EditGraph per dictionary entry, sharing a single priority queue."""
from __future__ import annotations

import heapq
import time

from ..graph import EditGraph
from ..heuristics import HEURISTICS
from .base import Result, SearchStats


class AStar:
    """A* with a variable admissible heuristic

    queue priority is g + h. search stops once cheapest remaining entry
    costs more than kth best result, so every tie at that cost is found
    """

    def __init__(self, dictionary: list[str], heuristic: str = "length_diff"):
        self.dictionary = dictionary
        self.heuristic = HEURISTICS[heuristic]
        self.name = f"astar-{heuristic}"

    def search(self, query: str, k: int) -> tuple[list[Result], SearchStats]:
        t0 = time.perf_counter()
        stats = SearchStats()
        if k <= 0:
            return [], stats

        graphs = [EditGraph(query, entry) for entry in self.dictionary]

        # best known cost (entry index, state)
        best_g = {(n, graph.start): 0 for n, graph in enumerate(graphs)}

        # (f, g, entry index, state)
        frontier = [(self.heuristic(graph.start, graph), 0, n, graph.start) for n, graph in enumerate(graphs)]

        heapq.heapify(frontier)

        found: list[Result] = []

        while frontier:
            f, g, n, state = heapq.heappop(frontier)

            # no remaining path can beat or tie the k-th result
            if len(found) >= k and f > found[k - 1].cost:
                break

            # ignore outdated entries
            if g > best_g[n, state]:
                continue

            stats.nodes_expanded += 1
            graph = graphs[n]

            if graph.is_goal(state):
                found.append(Result(graph.candidate, g))
                continue

            # expand
            for succ, cost in graph.successors(state):
                succ_g = g + cost
                if succ_g < best_g.get((n, succ), float("inf")):
                    best_g[n, succ] = succ_g
                    priority = succ_g + self.heuristic(succ, graph)
                    heapq.heappush(frontier, (priority, succ_g, n, succ))

        found.sort(key=lambda r: (r.cost, r.entry))
        stats.seconds = time.perf_counter() - t0
        return found[:k], stats
