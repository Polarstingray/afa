
"""Benchmark the implemented search algorithms on generated typos.

every algo answers the same typos for each dict size. records the nodes expanded, the time, 
and whether the intended word is in the top k results. 
"""

from __future__ import annotations
import argparse
import csv
import importlib.util
import random
import sys
from pathlib import Path
from statistics import mean, median
import typo_gen

from afa import dictionary
from afa.search import REGISTRY

HERE = Path(__file__).resolve().parent
TYPOS = {"substitute": typo_gen.adj_sub, "transpose": typo_gen.transpose, "delete": typo_gen.delete}

FIELDS = ["source", "dict_size", "algo", "k", "seed", "query_id", "typo",
          "nodes_expanded", "seconds", "hit"]


def implemented() -> list[str]:
    """implemented registered algorithms"""
    names = []
    for name, make in REGISTRY.items():
        try:
            make(["ab"]).search("a", 1)
        except NotImplementedError:
            print(f"skipping {name}: not implemented", file=sys.stderr)
            continue
        names.append(name)
    return names


def make_queries(targets: list[str], n: int, rng: random.Random) -> list[tuple[str, str, str]]:
    """returns tuples of queries with typos"""
    queries = []
    attempts = 0
    while len(queries) < n:
        attempts += 1
        if attempts > 100 * n:
            raise SystemExit("could not generate enough typos from this dictionary")
        target = rng.choice(targets)
        kind = rng.choice(list(TYPOS))
        query = TYPOS[kind](target, rng)
        if query != target:
            queries.append((kind, query, target))
    return queries


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Benchmark afa search algorithms")
    p.add_argument("--source", choices=["path", "history", "file"], default="path")
    p.add_argument("--file", help="word file (--source file) or history file (--source history)")
    p.add_argument("--sizes", type=int, nargs="+", default=[100, 500, 1000],
                   help="dictionary sizes; the full dictionary is always added")
    p.add_argument("-n", "--queries", type=int, default=100)
    p.add_argument("-k", type=int, default=5)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", type=Path, default=HERE / "results.csv")
    args = p.parse_args(argv)

    if args.queries < 1 or args.k < 1 or min(args.sizes) < 1:
        p.error("--sizes, --queries and -k must be positive")

    words = dictionary.load(args.source, args.file)
    if not words:
        print("dictionary is empty", file=sys.stderr)
        return 1

    rng = random.Random(args.seed)
    rng.shuffle(words)
    sizes = sorted({s for s in args.sizes if s < len(words)} | {len(words)})
    queries = make_queries(words[:sizes[0]], args.queries, rng)
    algos = implemented()

    rows = []
    mismatches = 0
    print(f"{'size':>6} {'algo':<20} {'mean nodes':>12} {'mean ms':>9} {'median ms':>10} {'top-' + str(args.k):>6}")
    for size in sizes:
        subset = sorted(words[:size])
        searchers = {name: REGISTRY[name](subset) for name in algos}
        first_results: dict[int, list] = {}
        for name, searcher in searchers.items():
            mine = []
            for i, (kind, query, target) in enumerate(queries):
                results, stats = searcher.search(query, args.k)
                # exact algorithms must all return the same answer
                if results != first_results.setdefault(i, results):
                    mismatches += 1
                mine.append({"source": args.source, "dict_size": size, "algo": name,
                             "k": args.k, "seed": args.seed, "query_id": i, "typo": kind,
                             "nodes_expanded": stats.nodes_expanded, "seconds": stats.seconds,
                             "hit": int(any(r.entry == target for r in results))})
            rows += mine
            print(f"{size:>6} {name:<20} {mean(r['nodes_expanded'] for r in mine):>12.0f} "
                  f"{mean(r['seconds'] for r in mine) * 1000:>9.2f} "
                  f"{median(r['seconds'] for r in mine) * 1000:>10.2f} "
                  f"{mean(r['hit'] for r in mine):>6.0%}")

    with args.out.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} rows to {args.out}", file=sys.stderr)

    if mismatches:
        print(f"ERROR: {mismatches} results differ between algorithms", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
