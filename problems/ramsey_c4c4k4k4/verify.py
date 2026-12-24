"""Independently re-check a (C4, C4, K4, K4)-colouring of K_n, which proves R(C4, C4, K4, K4) >= n + 1.

Run from the repo root:
    uv run python problems/ramsey_c4c4k4k4/verify.py            # the recorded result
    uv run python problems/ramsey_c4c4k4k4/verify.py PATH       # another input, e.g. a control

Input: JSON with "n" (int), "forbidden" (must be ["C4", "C4", "K4", "K4"]), "rows" (n strings
of length n: '-' on the diagonal, otherwise the colour 0..3 of the edge ij) and "lower_bound"
(must equal n + 1). Exit 0 only if the rows are a symmetric colouring of every edge of K_n,
colours 0 and 1 contain no 4-cycle (not necessarily induced) and colours 2 and 3 contain no K4.

Method (different from the search, which counts copies through each edge with bit masks):
a graph has a 4-cycle exactly when two distinct vertices have at least two common
neighbours, so for colours 0 and 1 we intersect neighbour sets of every pair. For colours 2
and 3 we look, for every edge uv of that colour, for an edge of that colour inside the common
neighbourhood of u and v. Integers and sets only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
FORBIDDEN = ["C4", "C4", "K4", "K4"]


def parse(data: object) -> list[list[int]] | str:
    """Return the colour matrix (diagonal -1) or an error message."""
    if not isinstance(data, dict):
        return "input is not a JSON object"
    n = data.get("n")
    if type(n) is not int or n < 1:
        return "n must be a positive int"
    if data.get("forbidden") != FORBIDDEN:
        return f"forbidden must be {FORBIDDEN}"
    lb = data.get("lower_bound")
    if type(lb) is not int or lb != n + 1:
        return "lower_bound must be the int n + 1"
    rows = data.get("rows")
    if not isinstance(rows, list) or len(rows) != n:
        return "rows must be a list of n strings"
    m = []
    for i, r in enumerate(rows):
        if not isinstance(r, str) or len(r) != n:
            return f"row {i} is not a string of length n"
        row = []
        for j, ch in enumerate(r):
            if i == j:
                if ch != "-":
                    return f"diagonal entry {i} is not '-'"
                row.append(-1)
            elif ch in "0123":
                row.append(int(ch))
            else:
                return f"entry ({i}, {j}) is not a colour 0..3"
        m.append(row)
    for i in range(n):
        for j in range(i + 1, n):
            if m[i][j] != m[j][i]:
                return f"entries ({i}, {j}) and ({j}, {i}) differ"
    return m


def find_c4(adj: list[set[int]]) -> tuple[int, int, int, int] | None:
    n = len(adj)
    for u in range(n):
        for v in range(u + 1, n):
            common = sorted(adj[u] & adj[v])
            if len(common) >= 2:
                return (u, common[0], v, common[1])
    return None


def find_k4(adj: list[set[int]]) -> tuple[int, int, int, int] | None:
    n = len(adj)
    for u in range(n):
        for v in adj[u]:
            if v <= u:
                continue
            common = adj[u] & adj[v]
            for x in common:
                for y in adj[x] & common:
                    if x < y:
                        return (u, v, x, y)
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        print(f"verify.py: cannot read {path}: {e}", file=sys.stderr)
        return 1
    m = parse(data)
    if isinstance(m, str):
        print(f"verify.py: {path}: {m}", file=sys.stderr)
        return 1
    n = len(m)
    for c in range(4):
        adj = [{j for j in range(n) if m[i][j] == c} for i in range(n)]
        hit = find_c4(adj) if c < 2 else find_k4(adj)
        if hit is not None:
            # plain re-check of the reported copy before rejecting
            a, b, x, y = hit
            if c < 2:
                ok = b in adj[a] and x in adj[b] and y in adj[x] and a in adj[y]
            else:
                ok = all(q in adj[p] for p, q in ((a, b), (a, x), (a, y), (b, x), (b, y), (x, y)))
            kind = FORBIDDEN[c]
            print(f"verify.py: {path}: colour {c} contains {kind} on {hit} (re-checked: {ok})", file=sys.stderr)
            return 1
    print(f"verify.py: OK: {n}-vertex colouring with no C4 in colours 0, 1 and no K4 in colours 2, 3; "
          f"R(C4, C4, K4, K4) >= {n + 1}")
    print(f"CLAIM: R({', '.join(data['forbidden'])}) >= {data['lower_bound']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
