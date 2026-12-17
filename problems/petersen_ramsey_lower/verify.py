"""Independently re-check a Petersen-free 2-colouring of K_n, which proves R(P,P) >= n + 1.

Run from the repo root:
    uv run python problems/petersen_ramsey_lower/verify.py            # the recorded result
    uv run python problems/petersen_ramsey_lower/verify.py PATH       # another input, e.g. a control

Input: JSON with "n" (int), "red" (n strings of '0'/'1': the red adjacency matrix; every other
pair of distinct vertices is blue) and "lower_bound" (must equal n + 1). Exit 0 only if the
matrix is a well-formed colouring of K_n and neither the red graph nor the blue graph contains
the Petersen graph as a (not necessarily induced) subgraph.

Algorithm (different from the C backtracking in c/pet.h, which embeds Petersen vertices one
at a time): a Petersen subgraph is an outer 5-cycle a0 a1 a2 a3 a4 plus distinct vertices
b0..b4 with a_i b_i and b_i b_{i+2} edges (indices mod 5). Rotation and reflection of the
labels are automorphisms of P, so every copy has a labelling with a0 = min(a0..a4) and
a1 < a4. We enumerate those 5-cycles and, for each, search the inner pentagram among the
common neighbourhoods. Integers and sets only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def find_petersen(adj: list[set[int]]) -> list[int] | None:
    """Return [a0..a4, b0..b4] for a Petersen subgraph of the graph, or None."""
    n = len(adj)
    for a0 in range(n):
        for a1 in adj[a0]:
            if a1 <= a0:
                continue
            for a2 in adj[a1]:
                if a2 <= a0 or a2 == a1:
                    continue
                for a3 in adj[a2]:
                    if a3 <= a0 or a3 in (a1, a2):
                        continue
                    for a4 in adj[a3] & adj[a0]:
                        if a4 <= a1 or a4 in (a2, a3):
                            continue
                        rim = (a0, a1, a2, a3, a4)
                        found = inner(adj, rim)
                        if found is not None:
                            return list(rim) + found
    return None


def inner(adj: list[set[int]], rim: tuple[int, ...]) -> list[int] | None:
    rimset = set(rim)
    cand = [adj[a] - rimset for a in rim]
    # pentagram b0-b2-b4-b1-b3-b0
    for b0 in cand[0]:
        for b2 in cand[2] & adj[b0]:
            for b4 in cand[4] & adj[b2]:
                if b4 == b0:
                    continue
                for b1 in cand[1] & adj[b4]:
                    if b1 in (b0, b2):
                        continue
                    for b3 in cand[3] & adj[b1] & adj[b0]:
                        if b3 in (b2, b4):
                            continue
                        return [b0, b1, b2, b3, b4]
    return None


def check_copy(adj: list[set[int]], c: list[int]) -> bool:
    """Plain re-check of a reported copy: 10 distinct vertices and all 15 Petersen edges."""
    a, b = c[:5], c[5:]
    if len(set(c)) != 10:
        return False
    edges = [(a[i], a[(i + 1) % 5]) for i in range(5)]
    edges += [(a[i], b[i]) for i in range(5)]
    edges += [(b[i], b[(i + 2) % 5]) for i in range(5)]
    return all(y in adj[x] for x, y in edges)


def parse(data: object) -> tuple[int, list[set[int]], list[set[int]]]:
    if not isinstance(data, dict):
        raise ValueError("record is not an object")
    n = data.get("n")
    red = data.get("red")
    lb = data.get("lower_bound")
    if type(n) is not int or n < 1 or n > 64:
        raise ValueError("n must be an int in 1..64")
    if type(lb) is not int or lb != n + 1:
        raise ValueError("lower_bound must be the int n + 1")
    if not isinstance(red, list) or len(red) != n:
        raise ValueError("red must be a list of n rows")
    for row in red:
        if not isinstance(row, str) or len(row) != n or set(row) - {"0", "1"}:
            raise ValueError("each row must be a 0/1 string of length n")
    for i in range(n):
        if red[i][i] != "0":
            raise ValueError(f"diagonal entry {i} is not 0")
        for j in range(n):
            if red[i][j] != red[j][i]:
                raise ValueError(f"matrix not symmetric at {i},{j}")
    radj = [{j for j in range(n) if red[i][j] == "1"} for i in range(n)]
    badj = [{j for j in range(n) if j != i and red[i][j] == "0"} for i in range(n)]
    return n, radj, badj


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        n, radj, badj = parse(json.loads(path.read_text()))
    except (ValueError, json.JSONDecodeError, OSError) as e:
        print(f"REJECT {path}: {e}")
        return 1
    for name, adj in (("red", radj), ("blue", badj)):
        c = find_petersen(adj)
        if c is not None:
            assert check_copy(adj, c)
            print(f"REJECT {path}: {name} Petersen subgraph, outer {c[:5]}, inner {c[5:]}")
            return 1
    print(f"OK {path}: no monochromatic Petersen subgraph in this colouring of K_{n}, so R(P,P) >= {n + 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
