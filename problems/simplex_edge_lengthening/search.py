"""Count the simplices with small integer edges and write result.json; also look for a volume ratio below the bound.

Run from the repo root: uv run python problems/simplex_edge_lengthening/search.py [PATH]

The simplices are recognised by Cholesky factors in floating point, with another matrix than in verify.py (from the last corner).
verify.py repeats the count with integers.
"""

from __future__ import annotations

import json
import math
import random
import sys
from itertools import combinations, product
from pathlib import Path

RANGES = [(2, 40, 1), (3, 7, 1), (3, 7, 5), (4, 3, 1), (5, 2, 1)]


def volume(edges: list[float], n: int) -> float:
    """n! times the volume, or 0."""
    d = [[0.0] * (n + 1) for _ in range(n + 1)]
    for (i, j), x in zip(combinations(range(n + 1), 2), edges, strict=True):
        d[i][j] = d[j][i] = float(x)
    low = [[0.0] * n for _ in range(n)]
    out = 1.0
    for i in range(n):
        for j in range(i + 1):
            entry = (d[n][i] ** 2 + d[n][j] ** 2 - d[i][j] ** 2) / 2 - sum(low[i][k] * low[j][k] for k in range(j))
            if i == j:
                if entry <= 1e-9:
                    return 0.0
                low[i][i] = math.sqrt(entry)
                out *= low[i][i]
            else:
                low[i][j] = entry / low[j][j]
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else Path(__file__).with_name("result.json")
    entries = []
    for n, longest, t in RANGES:
        m = n * (n + 1) // 2
        entries.append([n, longest, t, sum(volume(list(v), n) > 0 for v in product(range(1, longest + 1), repeat=m))])
    rng, least = random.Random(1), math.inf
    for _ in range(4000):
        n = rng.randint(2, 6)
        scale = [10 ** rng.uniform(-2, 0) for _ in range(n)]
        points = [[rng.gauss(0, s) for s in scale] for _ in range(n + 1)]
        edges = [math.dist(p, q) for p, q in combinations(points, 2)]
        t = 10 ** rng.uniform(-2, 1)
        old, new = volume(edges, n), volume([x + t for x in edges], n)
        if old > 1e-6:
            least = min(least, new / old / (1 + t * len(edges) / sum(edges)) ** n)
    print(f"{entries}; least (volume ratio)/(bound) in 4000 random simplices: {least:.6f}")
    path.write_text(json.dumps({"entries": sorted(entries)}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
