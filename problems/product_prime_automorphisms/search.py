"""List all graphs with 2 to 6 vertices with three values each, for verify.py.

Run from the repo root: uv run python problems/product_prime_automorphisms/search.py [OUT]
"""

from __future__ import annotations

import json
import sys
from itertools import combinations, permutations
from pathlib import Path


def graphs(n: int) -> list[tuple[tuple[int, int], ...]]:
    """All graphs on 0..n-1 up to isomorphism, by following all permutations of each edge set not seen before."""
    pairs = list(combinations(range(n), 2))
    place = {e: i for i, e in enumerate(pairs)}
    moves = [[place[tuple(sorted((p[a], p[b])))] for a, b in pairs] for p in permutations(range(n))]
    seen = bytearray(1 << len(pairs))
    out = []
    for mask in range(1 << len(pairs)):
        if not seen[mask]:
            chosen = [i for i in range(len(pairs)) if mask >> i & 1]
            out.append(tuple(pairs[i] for i in chosen))
            for move in moves:
                seen[sum(1 << move[i] for i in chosen)] = 1
    return out


def powers(n: int, p: int, fixed: int) -> list[tuple[int, ...]]:
    """All permutations f of 0..n-1 with f^p = 1 and so many fixed points."""
    out = []
    for f in permutations(range(n)):
        g = tuple(range(n))
        for _ in range(p):
            g = tuple(f[x] for x in g)
        if g == tuple(range(n)) and sum(f[v] == v for v in range(n)) == fixed:
            out.append(f)
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    entries = []
    for n in range(2, 7):
        maps = {"two": powers(n, 2, 0), "one": powers(n, 2, 1), "three": powers(n, 3, 0)}
        for edges in graphs(n):
            have = set(edges)
            values = {name: any(all(tuple(sorted((f[a], f[b]))) in have for a, b in edges) for f in fs) for name, fs in maps.items()}
            entries.append({"vertices": n, "edges": edges, **values})
    out.write_text(json.dumps({"largest": 12, "graphs": entries}, separators=(",", ":")) + "\n")
    print(f"{len(entries)} graphs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
