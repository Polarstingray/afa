from __future__ import annotations

import argparse
import sys

from . import dictionary
from .search import REGISTRY


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="afa", description="Fuzzy command completion via edit-graph search")
    p.add_argument("query")
    p.add_argument("-k", type=int, default=5)
    p.add_argument("-a", "--algo", choices=sorted(REGISTRY), default="bruteforce")
    p.add_argument("--source", choices=["path", "history", "file"], default="path")
    p.add_argument("--file", help="word file (--source file) or history file (--source history)")
    p.add_argument("--stats", action="store_true")
    args = p.parse_args(argv)

    words = dictionary.load(args.source, args.file)
    if not words:
        print("dictionary is empty", file=sys.stderr)
        return 1
    try:
        results, stats = REGISTRY[args.algo](words).search(args.query, args.k)
    except NotImplementedError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    for r in results:
        print(f"{r.cost}\t{r.entry}")
    if args.stats:
        print(f"[{args.algo}] dict={len(words)} expanded={stats.nodes_expanded} time={stats.seconds * 1000:.2f}ms",
              file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
