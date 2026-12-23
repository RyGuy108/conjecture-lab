"""Independently re-check a vertex Folkman witness: Small Folkman numbers for arrowing K2 and K3.

Run from the repo root:
    uv run python problems/small_folkman_numbers/verify.py            # the recorded result
    uv run python problems/small_folkman_numbers/verify.py PATH       # another input, e.g. a control

Input: a JSON file
    {"n": N, "edges": [[u, v], ...], "forbidden": "C4" | "J4", "arrows": [3, 3],
     "claim": "Fv(3,3;C4) <= N"}
with vertices 0..N-1. Exit 0 only if all of the following hold:

  1. the edge list is a simple graph on 0..N-1 (integers only, no loops, no repeated edge);
  2. the graph has no subgraph isomorphic to the forbidden graph, checked by brute force over
     every 4-set of vertices (C4: none of the three 4-cycles on the 4-set is present;
     J4 = K4 minus an edge: at most 4 of the 6 pairs of the 4-set are edges);
  3. every 2-colouring of the vertices has a monochromatic triangle (G ->v (3,3)), checked by
     exhaustive backtracking over colourings (see `has_good_colouring`);
  4. the claim string is exactly "Fv(3,3;<forbidden>) <= N".

This file does not import search.py or any other code in problems/, and uses integers only.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def load(path: Path) -> tuple[int, list[set[int]], str]:
    data = json.loads(path.read_text())
    if not isinstance(data, dict):
        raise ValueError("top level must be an object")
    n = data.get("n")
    if type(n) is not int or n < 1 or n > 200:
        raise ValueError("n must be an integer in 1..200")
    forbidden = data.get("forbidden")
    if forbidden not in ("C4", "J4"):
        raise ValueError("forbidden must be 'C4' or 'J4'")
    arrows = data.get("arrows")
    if not isinstance(arrows, list) or len(arrows) != 2 or any(type(a) is not int or a != 3 for a in arrows):
        raise ValueError("arrows must be [3, 3]")
    if data.get("claim") != f"Fv(3,3;{forbidden}) <= {n}":
        raise ValueError("claim string does not match n and forbidden")
    edges = data.get("edges")
    if not isinstance(edges, list):
        raise ValueError("edges must be a list")
    adj: list[set[int]] = [set() for _ in range(n)]
    for e in edges:
        if not isinstance(e, list) or len(e) != 2:
            raise ValueError(f"bad edge {e!r}")
        u, v = e
        if type(u) is not int or type(v) is not int:
            raise ValueError(f"non-integer vertex in edge {e!r}")
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError(f"vertex out of range in edge {e!r}")
        if u == v:
            raise ValueError(f"loop {e!r}")
        if v in adj[u]:
            raise ValueError(f"repeated edge {e!r}")
        adj[u].add(v)
        adj[v].add(u)
    return n, adj, forbidden


def contains_forbidden(n: int, adj: list[set[int]], forbidden: str) -> tuple[int, ...] | None:
    """Return a 4-set carrying the forbidden subgraph, or None. Brute force over all 4-sets."""
    for a, b, c, d in combinations(range(n), 4):
        if forbidden == "C4":
            # The three distinct 4-cycles on {a, b, c, d}.
            for w, x, y, z in ((a, b, c, d), (a, b, d, c), (a, c, b, d)):
                if x in adj[w] and y in adj[x] and z in adj[y] and w in adj[z]:
                    return (w, x, y, z)
        else:
            pairs = sum(1 for u, v in combinations((a, b, c, d), 2) if v in adj[u])
            if pairs >= 5:
                return (a, b, c, d)
    return None


def triangles(n: int, adj: list[set[int]]) -> list[tuple[int, int, int]]:
    return [
        (a, b, c)
        for a, b, c in combinations(range(n), 3)
        if b in adj[a] and c in adj[a] and c in adj[b]
    ]


def has_good_colouring(n: int, tris: list[tuple[int, int, int]]) -> tuple[list[int] | None, int]:
    """Exhaustive search for a 2-colouring of 0..n-1 with no monochromatic triangle.

    Depth-first search with forced moves. Vertex 0 gets colour 0 only (swapping the two
    colours maps good colourings to good colourings, so this loses nothing). After each
    assignment, every triangle through the newly coloured vertex is examined: if all three
    vertices have one colour the branch is dead; if two have colour c and the third is
    uncoloured, the third must get 1 - c in every good extension, so it is assigned that colour
    (a forced move, which removes no good colouring). The branching vertex is the smallest
    uncoloured one and both colours are tried, so a None answer means no good colouring
    exists. Returns (colouring or None, number of branch nodes).
    """
    through: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for a, b, c in tris:
        through[a].append((b, c))
        through[b].append((a, c))
        through[c].append((a, b))
    colour = [-1] * n
    trail: list[int] = []
    nodes = 0

    def assign(v: int, c: int) -> bool:
        """Colour v with c and propagate forced moves; False on a monochromatic triangle."""
        colour[v] = c
        trail.append(v)
        queue = [v]
        while queue:
            u = queue.pop()
            cu = colour[u]
            for x, y in through[u]:
                cx, cy = colour[x], colour[y]
                if cx == cu and cy == cu:
                    return False
                if cx == cu and cy == -1:
                    colour[y] = 1 - cu
                    trail.append(y)
                    queue.append(y)
                elif cy == cu and cx == -1:
                    colour[x] = 1 - cu
                    trail.append(x)
                    queue.append(x)
        return True

    def undo(mark: int) -> None:
        while len(trail) > mark:
            colour[trail.pop()] = -1

    def dfs(start: int) -> bool:
        nonlocal nodes
        v = start
        while v < n and colour[v] != -1:
            v += 1
        if v == n:
            return True
        for c in ((0,) if v == 0 else (0, 1)):
            nodes += 1
            mark = len(trail)
            if assign(v, c) and dfs(v + 1):
                return True
            undo(mark)
        return False

    if dfs(0):
        # Final independent re-check of the colouring found.
        for a, b, c in tris:
            if colour[a] == colour[b] == colour[c]:
                raise AssertionError("internal error: colouring has a monochromatic triangle")
        return list(colour), nodes
    return None, nodes


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        n, adj, forbidden = load(path)
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print(f"verify.py: {path}: rejected input: {exc}", file=sys.stderr)
        return 1
    bad = contains_forbidden(n, adj, forbidden)
    if bad is not None:
        print(f"verify.py: {path}: contains {forbidden} on vertices {bad}", file=sys.stderr)
        return 1
    tris = triangles(n, adj)
    good, nodes = has_good_colouring(n, tris)
    if good is not None:
        print(f"verify.py: {path}: 2-colouring with no monochromatic triangle: {good}", file=sys.stderr)
        return 1
    print(
        f"verify.py: {path}: OK: {n} vertices, {forbidden}-free, {len(tris)} triangles, "
        f"every 2-colouring has a monochromatic triangle ({nodes} search nodes)"
    )
    print(f"CLAIM: Fv(3,3;{forbidden}) <= {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
