"""Write the record for verify.py: least sets for some boards, built as in PROOF.md, Lemma 1, by a flow.

Run from the repo root: uv run python problems/rook_total_domination/search.py [K_TO] [OUT]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import networkx as nx

BOARDS = [(5, 10, 3), (9, 9, 3), (12, 12, 3), (13, 13, 3), (12, 15, 5), (20, 20, 7)]


def least(n: int, m: int, a: int, b: int) -> int:
    k = a + b
    t = max(a * n, b * m, -(-(a * (a + 2) * n + b * (b + 2) * m) // (k + 2)))  # Lemma 3: nothing smaller is enough
    while t + a * ((t - a * n) // 2) + b * ((t - b * m) // 2) < a * n + b * m:
        t += 1
    return t


def f(n: int, m: int, k: int) -> int:
    return min(least(n, m, a, k - a) for a in range(k + 1))


def build(n: int, m: int, k: int, a: int) -> list[list[int]] | None:
    """The set of Lemma 1 for this a and T = f, or None if its conditions fail."""
    b, t = k - a, f(n, m, k)
    if least(n, m, a, b) != t or not 1 <= a < k:
        return None
    high_rows, high_columns = (t - a * n) // 2, (t - b * m) // 2
    y = t - a * (n - high_rows) - b * (m - high_columns)
    if not (b <= high_rows <= n and a <= high_columns <= m and 0 <= y <= high_rows * high_columns):
        return None
    # lower bounds are turned into demands; row i is ("r", i) and high for i < high_rows
    graph = nx.DiGraph()
    demand: dict[object, int] = {}

    def arc(u: object, v: object, low: int, up: int) -> None:
        demand[u] = demand.get(u, 0) + low
        demand[v] = demand.get(v, 0) - low
        graph.add_edge(u, v, capacity=up - low)

    for i in range(n):
        arc("source", ("r", i), *((a + 2, m) if i < high_rows else (a, a)))
    for j in range(m):
        arc(("c", j), "sink", *((b + 2, n) if j < high_columns else (b, b)))
    for i in range(n):
        for j in range(m):
            if i < high_rows or j < high_columns:
                arc(("r", i), ("c", j), 0, 1)
    arc("sink", "source", t, t)
    nx.set_node_attributes(graph, demand, "demand")
    flow = nx.network_simplex(graph)[1]
    return [[i, j] for i in range(n) for j in range(m) if flow[("r", i)].get(("c", j), 0)]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    k_to = int(args[0]) if args else 20
    out = Path(args[1]) if len(args) > 1 else Path(__file__).with_name("result.json")
    sets = []
    for n, m, k in BOARDS:
        cells = next(c for c in (build(n, m, k, a) for a in range(1, k)) if c)
        sets.append({"n": n, "m": m, "k": k, "size": len(cells), "cells": cells})
        print(f"{n} x {m}, k = {k}: {len(cells)}")
    boards = sum(
        -(-(2 * k + 1) * n // 3) - n for k in range(2, k_to + 1) for n in range(2 * k + 2, 6 * k + 12)
    )
    out.write_text(json.dumps({"sets": sets, "k_to": k_to, "boards": boards}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
