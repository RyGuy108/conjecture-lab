"""Compute pc(n), the number of concave partitions of n, for n <= N and write the record.

    uv run python problems/concave_partition_growth_constant/search.py [OUT] [--n N]

Method (not the one verify.py uses): a concave partition is a convex lattice chain from (0, H) to (W, 0) whose edges are
primitive vectors (u, -v) (PROOF.md, Lemma 1). The chain is built steepest edge first; each new edge (u, -v) goes below
and to the right of what is there, which lifts the old chain by v and adds v new rows at the bottom: v * X points under
the old chain (X its width) plus sum_{i=1}^{v} ceil(u i / v) under the new edge. State: (X, colength so far).
Also prints ln pc(n) / (n^(1/3) (ln n)^(2/3)) at a few n (floating point, evidence only).
"""

from __future__ import annotations

import json
import math
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent


def table(top: int) -> list[int]:
    edges = []
    for u in range(1, top + 1):
        for v in range(1, top + 1):
            if math.gcd(u, v) != 1:
                continue
            rows = sum(-(-u * i // v) for i in range(1, v + 1))
            if rows > top:
                break
            edges.append((Fraction(v, u), u, v, rows))
    edges.sort(key=lambda e: e[0], reverse=True)  # steepest first
    f = [[0] * (top + 1) for _ in range(top + 1)]  # f[X][m]
    f[0][0] = 1
    for _, u, v, rows in edges:
        for width in range(top + 1 - u):
            cost = v * width + rows
            if cost > top:
                break
            src, dst = f[width], f[width + u]
            for m in range(top + 1 - cost):
                dst[m + cost] += src[m]
    return [sum(f[x][m] for x in range(top + 1)) for m in range(top + 1)]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    top = 150
    if "--n" in args:
        i = args.index("--n")
        top = int(args[i + 1])
        args = args[:i] + args[i + 2 :]
    out = Path(args[0]) if args else HERE / "result.json"
    pc = table(top)
    out.write_text(json.dumps({"n_max": top, "brute_max": min(top, 32), "pc": pc}) + "\n")
    for n in (20, 50, 100, 150):
        if n <= top:
            print(f"n = {n}: pc = {pc[n]}, ln pc / (n^(1/3) (ln n)^(2/3)) = {math.log(pc[n]) / (n ** (1 / 3) * math.log(n) ** (2 / 3)):.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
