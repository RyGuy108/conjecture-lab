"""Write the realizations of Theorem 1 (PROOF.md) for all connected posets with at most 4 points, and the digraph of Theorem 2, for verify.py.

Run from the repo root: uv run python problems/neighbourhood_realization_posets/search.py [OUT]
"""

from __future__ import annotations

import json
import sys
from collections.abc import Hashable, Iterator, Mapping, Sequence
from itertools import combinations, permutations, product
from pathlib import Path

STAR = "*"
Out = Mapping[Hashable, Sequence[Hashable]]
TRIANGLE: Out = {0: (1,), 1: (2,), 2: (0,)}
# j = 0, k = 1, k' = 2, a = 3, b = 4, c = 5
WITHOUT = [(0, 1), (0, 2), (0, 3), (0, 4), (1, 3), (1, 4), (1, 5), (2, 4), (2, 5)]


def with_star(graph: Out) -> dict[Hashable, Sequence[Hashable]]:
    """Add a vertex that nothing points to, with the out-neighbours of one old vertex."""
    return {**graph, STAR: graph[next(iter(graph))]}


def product_graph(less: set[tuple[int, int]], parts: Sequence[Out]) -> dict[tuple[Hashable, ...], list[tuple[Hashable, ...]]]:
    """The digraph G of Theorem 1 for the order `less` on 0..n-1 and realizations parts[p] of the H_p."""
    n = len(parts)
    big = [with_star(g) for g in parts]
    out = {}
    for y in product(*big):
        out[y] = [tuple(u if q == p else STAR if (q, p) in less else y[q] for q in range(n)) for p in range(n) for u in big[p][y[p]]]
    return out


def posets(n: int) -> Iterator[set[tuple[int, int]]]:
    """All transitive acyclic digraphs on 0..n-1 whose arcs go upwards."""
    pairs = list(combinations(range(n), 2))
    for bits in product((0, 1), repeat=len(pairs)):
        less = {p for p, b in zip(pairs, bits, strict=True) if b}
        if all((a, d) in less for a, b in less for c, d in less if b == c):
            yield less


def key(n: int, less: set[tuple[int, int]]) -> list[tuple[int, int]]:
    return min(sorted((p[a], p[b]) for a, b in less) for p in permutations(range(n)))


def joined(n: int, less: set[tuple[int, int]]) -> bool:
    part = list(range(n))
    for a, b in less:
        old, new = part[a], part[b]
        part = [new if x == old else x for x in part]
    return len(set(part)) == 1


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else Path(__file__).with_name("result.json")
    entries, seen = [], set()
    for n in range(1, 5):
        for less in posets(n):
            name = (n, *key(n, less))
            if not joined(n, less) or name in seen:
                continue
            seen.add(name)
            graph = product_graph(less, [TRIANGLE] * n)
            number = {y: i for i, y in enumerate(graph)}
            entries.append({"poset": {"points": n, "arcs": sorted(less)}, "realization": [[number[z] for z in zs] for zs in graph.values()]})
    record = {"posets": entries, "none": [{"points": 6, "arcs": WITHOUT}]}
    path.write_text(json.dumps(record, separators=(",", ":")) + "\n")
    print(f"{len(entries)} posets, 1 digraph without realization")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
