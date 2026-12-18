"""Independently re-check the recorded C6-free graphs: each gives ex(n, C6) >= edge_count.

Run from the repo root:
    uv run python problems/ex_c6_small/verify.py            # the recorded result
    uv run python problems/ex_c6_small/verify.py PATH       # another input, e.g. a control

Input: {"graphs": [{"n": N, "edges": [[u, v], ...], "edge_count": E, ...}, ...]}.
For every graph this checks that n is a positive int, every edge is a pair of distinct ints
in range(n), no edge repeats (in either orientation), the number of edges is exactly
edge_count, and the graph has no 6-cycle (as a subgraph, not necessarily induced).
The 6-cycle test is a brute force over ordered 6-tuples written independently of search.py:
for each edge {a, b} it looks for a simple path a - x1 - x2 - x3 - x4 - b of length 5 that
avoids a and b in its interior, by nested loops over neighbour sets.
Exit 0 iff every graph passes. Integer arithmetic only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def has_c6(n: int, adj: list[set[int]], edges: set[tuple[int, int]]) -> tuple[int, ...] | None:
    for a, b in sorted(edges):
        for x1 in adj[a]:
            if x1 == b:
                continue
            for x2 in adj[x1]:
                if x2 in (a, b):
                    continue
                for x3 in adj[x2]:
                    if x3 in (a, b, x1):
                        continue
                    for x4 in adj[x3]:
                        if x4 in (a, b, x1, x2):
                            continue
                        if b in adj[x4]:
                            return (a, x1, x2, x3, x4, b)
    return None


def check_graph(g: object) -> str | None:
    """Return None if g passes, else a reason."""
    if not isinstance(g, dict):
        return "graph record is not an object"
    n, edges, count = g.get("n"), g.get("edges"), g.get("edge_count")
    if type(n) is not int or n < 1:
        return "n must be a positive int"
    if type(count) is not int:
        return "edge_count must be an int"
    if not isinstance(edges, list):
        return "edges must be a list"
    seen: set[tuple[int, int]] = set()
    adj: list[set[int]] = [set() for _ in range(n)]
    for e in edges:
        if not isinstance(e, list) or len(e) != 2 or any(type(x) is not int for x in e):
            return f"bad edge {e!r}"
        u, v = e
        if not (0 <= u < n and 0 <= v < n) or u == v:
            return f"edge out of range or a loop: {e!r}"
        key = (min(u, v), max(u, v))
        if key in seen:
            return f"repeated edge {e!r}"
        seen.add(key)
        adj[u].add(v)
        adj[v].add(u)
    if len(seen) != count:
        return f"{len(seen)} edges, but edge_count says {count}"
    cyc = has_c6(n, adj, seen)
    if cyc is not None:
        return f"contains the 6-cycle {cyc}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        print(f"cannot read {path}: {exc}", file=sys.stderr)
        return 1
    graphs = data.get("graphs") if isinstance(data, dict) else None
    if not isinstance(graphs, list) or not graphs:
        print("no graphs in input", file=sys.stderr)
        return 1
    for g in graphs:
        why = check_graph(g)
        if why is not None:
            print(f"FAIL: {why}", file=sys.stderr)
            return 1
        known = g.get("best_known_lower") if isinstance(g, dict) else None
        note = ""
        if type(known) is int:
            rel = "beats" if g["edge_count"] > known else ("matches" if g["edge_count"] == known else "is below")
            note = f" ({rel} the published lower bound {known})"
        print(f"OK: n = {g['n']}: C6-free with {g['edge_count']} edges, so ex(n, C6) >= {g['edge_count']}{note}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
