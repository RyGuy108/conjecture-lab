"""Independently re-check a K_{2,2,2}-free 2-colouring of K_n, which proves R(K222, K222) >= n + 1.

Run from the repo root:
    uv run python problems/octahedron_ramsey_k222/verify.py            # the recorded result
    uv run python problems/octahedron_ramsey_k222/verify.py PATH       # another input, e.g. a control

Input: JSON with "n" (int), "red" (n strings of '0'/'1': the red adjacency matrix; every
other pair of distinct vertices is blue) and "lower_bound" (must equal n + 1). Exit 0 only if
the matrix is a well-formed colouring of K_n and neither the red graph nor the blue graph
contains the octahedron K_{2,2,2} as a (not necessarily induced) subgraph.

Algorithm (different code from the bitmask counter in c/oct.h): a copy is a 4-cycle
b c b' c' (its parts {b,b'} and {c,c'}) together with two further distinct vertices a, a'
adjacent to all four. We enumerate pairs b < b', then pairs c < c' in their common
neighbourhood, and look for two vertices in the common neighbourhood of all four. Plain
Python sets and integers only.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def find_octahedron(adj: list[set[int]]) -> list[int] | None:
    """Return [a, a2, b, b2, c, c2] for a K_{2,2,2} subgraph (parts in pairs), or None."""
    n = len(adj)
    for b, b2 in combinations(range(n), 2):
        common = adj[b] & adj[b2]
        for c, c2 in combinations(sorted(common), 2):
            rest = common & adj[c] & adj[c2]
            if len(rest) >= 2:
                a, a2 = sorted(rest)[:2]
                return [a, a2, b, b2, c, c2]
    return None


def check_copy(adj: list[set[int]], c: list[int]) -> bool:
    """Plain re-check of a reported copy: 6 distinct vertices and all 12 cross-part edges."""
    if len(set(c)) != 6:
        return False
    parts = [c[0:2], c[2:4], c[4:6]]
    for i in range(3):
        for j in range(i + 1, 3):
            for x in parts[i]:
                for y in parts[j]:
                    if y not in adj[x]:
                        return False
    return True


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
        c = find_octahedron(adj)
        if c is not None:
            assert check_copy(adj, c)
            print(f"REJECT {path}: {name} K_{{2,2,2}} with parts {c[0:2]}, {c[2:4]}, {c[4:6]}")
            return 1
    print(f"OK {path}: colouring of K_{n} with no monochromatic K_{{2,2,2}}, so R(K222,K222) >= {n + 1}")
    print(f"CLAIM: R(K_{{2,2,2}},K_{{2,2,2}}) >= {n + 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
