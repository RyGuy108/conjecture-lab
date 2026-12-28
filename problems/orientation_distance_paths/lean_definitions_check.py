"""Test of the definitions in ConjectureLab/Challenges/OrientationDistancePaths.lean on small graphs.

Run from the repo root:
    uv run python problems/orientation_distance_paths/lean_definitions_check.py

The Lean file defines IsOrientation, Iso, Reversal and the graph Do from scratch. This program writes the same four
definitions out in Python, word for word, and compares what they give with facts printed in the source (W. Goddard,
K. Kanakadandi, Discuss. Math. Graph Theory 27 (2007) 125-136):

  - a graph with m edges has 2^m orientations (p. 126);
  - Do(P_4) is K_4 without one edge (Figure 1); Do(P_2k) has 2^(2k-2) vertices (Theorem 6);
  - Do(P_2k+1) is bipartite with colour classes of 2^(2k-2) and 2^(2k-2) + 2^(k-1) vertices (Theorem 4);
  - the star with m edges has the path with m + 1 vertices as Do (Theorem 10);
  - the cycles C_3, ..., C_7 have 2, 4, 4, 9, 10 orientations up to isomorphism, and Do(C_n) has a leaf (section 3.3);
  - K_3, K_4, K_5 have 2, 4, 12 orientations up to isomorphism (section 4), and Do(K_3,3) has four mutually adjacent
    vertices and is not bipartite (section 4).

It was written before the challenge was frozen and before any Lean proof. It imports nothing from this folder.
"""

from __future__ import annotations

import sys
from itertools import combinations, permutations, product

Arcs = frozenset[tuple[int, int]]


def is_orientation(n: int, adj: set[tuple[int, int]], d: Arcs) -> bool:
    """Lean: for all u, v: ((D u v or D v u) iff G.Adj u v) and not (D u v and D v u)."""
    return all((((u, v) in d or (v, u) in d) == ((u, v) in adj)) and not ((u, v) in d and (v, u) in d) for u in range(n) for v in range(n))


def iso(n: int, d1: Arcs, d2: Arcs, maps: list[tuple[int, ...]]) -> bool:
    """Lean: some bijection s of the vertices has D u v iff D' (s u) (s v) for all u, v."""
    return any(all(((u, v) in d1) == ((s[u], s[v]) in d2) for u in range(n) for v in range(n)) for s in maps)


def reversal(n: int, d1: Arcs, d2: Arcs) -> bool:
    """Lean: there are u, v with D u v, and D' a b iff (D a b and not (a = u and b = v)) or (a = v and b = u)."""
    return any(
        all(((a, b) in d2) == (((a, b) in d1 and not (a == u and b == v)) or (a == v and b == u)) for a in range(n) for b in range(n))
        for (u, v) in d1
    )


def orientations(n: int, edges: list[tuple[int, int]]) -> list[Arcs]:
    return [frozenset((v, u) if flip else (u, v) for (u, v), flip in zip(edges, flips, strict=True)) for flips in product((False, True), repeat=len(edges))]


def distance_graph(n: int, edges: list[tuple[int, int]], every_map: bool) -> tuple[int, set[tuple[int, int]]]:
    """Do(G) as the Lean file defines it: the classes of Iso, and a != b joined when representatives are a reversal apart."""
    adj = {(u, v) for u, v in edges} | {(v, u) for u, v in edges}
    all_maps = list(permutations(range(n)))
    # A bijection that carries one orientation of G onto another keeps G, so only those can matter. With every_map the
    # definition is used as written, with all bijections.
    maps = all_maps if every_map else [s for s in all_maps if all(((s[u], s[v]) in adj) == ((u, v) in adj) for u in range(n) for v in range(n))]
    found = orientations(n, edges)
    assert all(is_orientation(n, adj, d) for d in found)
    name: dict[Arcs, int] = {}
    members: list[list[Arcs]] = []
    for d in found:
        if d in name:
            continue
        cls = {frozenset((s[u], s[v]) for u, v in d) for s in maps}
        cls = {x for x in cls if is_orientation(n, adj, x)}
        assert all(iso(n, d, x, maps) for x in cls)
        for x in cls:
            name[x] = len(members)
        members.append(sorted(cls, key=sorted))
    assert len(name) == len(found)
    joined = set()
    by_arcs = {d: i for i, d in enumerate(found)}
    for d in found:
        for u, v in d:
            other = (d - {(u, v)}) | {(v, u)}
            assert other in by_arcs and reversal(n, d, other)
            if name[d] != name[other]:
                joined.add((name[d], name[other]))
                joined.add((name[other], name[d]))
    return len(members), joined


def colourable(count: int, joined: set[tuple[int, int]], colours: int) -> bool:
    near = [[b for a, b in joined if a == x] for x in range(count)]
    order = sorted(range(count), key=lambda x: -len(near[x]))
    chosen: dict[int, int] = {}

    def go(i: int) -> bool:
        if i == count:
            return True
        x = order[i]
        used = {chosen[y] for y in near[x] if y in chosen}
        top = max(chosen.values(), default=-1)
        for c in range(min(colours, top + 2)):
            if c not in used:
                chosen[x] = c
                if go(i + 1):
                    return True
                del chosen[x]
        return False

    return go(0)


def path(n: int) -> list[tuple[int, int]]:
    return [(i, i + 1) for i in range(n - 1)]


def main() -> int:
    failures = []

    def need(condition: bool, what: str) -> None:
        print(("ok    " if condition else "FAIL  ") + what)
        if not condition:
            failures.append(what)

    # The definition of an orientation, over all relations on 3 and on 4 vertices.
    for n, edges in ((3, path(3)), (3, [(0, 1), (1, 2), (0, 2)]), (4, path(4)), (4, [(0, 1), (0, 2), (0, 3)])):
        adj = {(u, v) for u, v in edges} | {(v, u) for u, v in edges}
        pairs = [(u, v) for u in range(n) for v in range(n)]
        count = sum(is_orientation(n, adj, frozenset(p for p, keep in zip(pairs, bits, strict=True) if keep)) for bits in product((False, True), repeat=len(pairs)))
        need(count == 2 ** len(edges), f"{count} of the {2 ** len(pairs)} relations on {n} vertices are orientations of a graph with {len(edges)} edges")

    # Reversal as written, against "the two differ in the direction of exactly one edge".
    all4 = orientations(4, path(4))
    need(all(reversal(4, a, b) == (len(a - b) == 1) for a in all4 for b in all4), "Reversal: the two orientations of P_4 differ in the direction of exactly one edge")

    # All bijections against automorphisms only.
    for label, n, edges in (("P_4", 4, path(4)), ("P_5", 5, path(5)), ("C_5", 5, [(i, (i + 1) % 5) for i in range(5)]), ("K_4", 4, list(combinations(range(4), 2)))):
        need(distance_graph(n, edges, True) == distance_graph(n, edges, False), f"{label}: the same graph with all bijections and with automorphisms only")

    count, joined = distance_graph(4, path(4), True)
    need(count == 4 and len(joined) == 10, "Do(P_4) has 4 vertices and 5 edges, so it is K_4 without one edge")
    for k in (2, 3, 4):
        count, joined = distance_graph(2 * k, path(2 * k), False)
        need(count == 2 ** (2 * k - 2), f"Do(P_{2 * k}) has {count} vertices")
        chi = next(c for c in range(1, 6) if colourable(count, joined, c))
        need(chi == (3 if k == 2 else 4), f"Do(P_{2 * k}) has chromatic number {chi}")
    for k in (1, 2, 3):
        count, joined = distance_graph(2 * k + 1, path(2 * k + 1), False)
        need(count == 2 ** (2 * k - 1) + 2 ** (k - 1) and colourable(count, joined, 2), f"Do(P_{2 * k + 1}) has {count} vertices and is bipartite")
    for m in (2, 3, 4, 5):
        count, joined = distance_graph(m + 1, [(0, i) for i in range(1, m + 1)], False)
        degrees = sorted(sum(1 for a, _ in joined if a == x) for x in range(count))
        need(count == m + 1 and degrees == [1, 1] + [2] * (m - 1), f"Do of the star with {m} edges is the path with {m + 1} vertices")
    for n, expected in ((3, 2), (4, 4), (5, 4), (6, 9), (7, 10)):
        count, joined = distance_graph(n, [(i, (i + 1) % n) for i in range(n)], False)
        leaf = any(sum(1 for a, _ in joined if a == x) == 1 for x in range(count))
        need(count == expected and leaf, f"C_{n}: {count} orientations up to isomorphism, and Do has a leaf")
    for n, expected in ((3, 2), (4, 4), (5, 12)):
        count, joined = distance_graph(n, list(combinations(range(n), 2)), False)
        need(count == expected, f"K_{n}: {count} orientations up to isomorphism")
    count, joined = distance_graph(6, [(a, b) for a in range(3) for b in range(3, 6)], False)
    clique = any(all((a, b) in joined for a, b in combinations(q, 2)) for q in combinations(range(count), 4))
    need(clique and not colourable(count, joined, 2), f"Do(K_3,3) ({count} vertices) has four mutually adjacent vertices and is not bipartite")

    print("failures:", len(failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
