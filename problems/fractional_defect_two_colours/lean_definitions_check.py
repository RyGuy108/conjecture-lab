"""Test of the definitions in ConjectureLab/Challenges/FractionalDefectTwoColours.lean, before any Lean proof.

The Lean definitions (Colouring, defect, D, Outerplanar, and the graph in the second part of Claim) are written
out again here in Python, as literally as possible, and what they give is compared with facts printed in the source
(W. Goddard, H. Xu, "Colorings with fractional defect", arXiv:1702.01442v2) and, for Outerplanar, with a planarity
test from a library. This is a test of the definitions on small cases, not a proof of anything. It uses nothing
else from this folder. Exact arithmetic throughout.

Run: uv run python problems/fractional_defect_two_colours/lean_definitions_check.py
"""

from __future__ import annotations

import sys
from fractions import Fraction as Fr
from itertools import combinations, permutations, product

import networkx as nx

Adj = set[tuple[int, int]]  # symmetric: both (u, v) and (v, u)
Usage = list[tuple[Fr, ...]]  # usage[v][j]


def sym(edges: list[tuple[int, int]]) -> Adj:
    return {(u, v) for u, v in edges} | {(v, u) for u, v in edges}


def is_colouring(usage: Usage, k: int) -> bool:
    """Lean: structure Colouring: every usage is non-negative and the usages on a vertex add up to 1."""
    return all(len(row) == k and all(x >= 0 for x in row) and sum(row) == 1 for row in usage)


def defect(n: int, adj: Adj, usage: Usage, v: int) -> Fr:
    """Lean: defect G f v = sum over all w of (if G.Adj v w then sum over j of min (usage v j) (usage w j) else 0)."""
    total = Fr(0)
    for w in range(n):
        if (v, w) in adj:
            total += sum((min(a, b) for a, b in zip(usage[v], usage[w], strict=True)), Fr(0))
    return total


def largest(n: int, adj: Adj, usage: Usage) -> Fr:
    """Lean: the supremum over v of defect G f v (for n >= 1)."""
    return max(defect(n, adj, usage, v) for v in range(n))


def two(reds: list[Fr | int]) -> Usage:
    """A colouring with two colours from the usage r(v) of the first one."""
    return [(Fr(r), 1 - Fr(r)) for r in reds]


def grid_least(n: int, adj: Adj, k: int, q: int) -> Fr:
    """The least value of the largest defect over the colourings whose usages are multiples of 1/q. D(G, k) is the
    infimum over all colourings, so it is at most this, and equal to it when some best colouring has such usages."""
    vectors = [tuple(Fr(a, q) for a in parts) for parts in product(range(q + 1), repeat=k) if sum(parts) == q]
    best: Fr | None = None
    for choice in product(vectors, repeat=n):
        value = largest(n, adj, list(choice))
        if best is None or value < best:
            best = value
    assert best is not None
    return best


def outerplanar(n: int, adj: Adj) -> bool:
    """Lean: Outerplanar G: some numbering e of the vertices by 0..n-1 has no a, b, c, d with G.Adj a b, G.Adj c d
    and e a < e c < e b < e d."""
    arcs = sorted(adj)
    for e in permutations(range(n)):
        if not any(e[a] < e[c] < e[b] < e[d] for a, b in arcs for c, d in arcs):
            return True
    return False


def outerplanar_by_library(n: int, adj: Adj) -> bool:
    """A graph is outerplanar exactly if it stays planar when one new vertex is joined to all others."""
    g = nx.Graph()
    g.add_nodes_from(range(n + 1))
    g.add_edges_from((u, v) for u, v in adj if u < v)
    g.add_edges_from((n, v) for v in range(n))
    return nx.check_planarity(g)[0]


def box_complete(m: int, n: int) -> tuple[int, Adj]:
    """Lean: completeGraph (Fin m) □ completeGraph (Fin n). By Mathlib's boxProd_adj, x and y are adjacent exactly
    if (x.1 ≠ y.1 and x.2 = y.2) or (x.2 ≠ y.2 and x.1 = y.1). The vertex (i, j) has the number i * n + j."""
    adj: Adj = set()
    for i1, j1, i2, j2 in product(range(m), range(n), range(m), range(n)):
        if (i1 != i2 and j1 == j2) or (j1 != j2 and i1 == i2):
            adj.add((i1 * n + j1, i2 * n + j2))
    return m * n, adj


def board(matrix: list[list[Fr | int]]) -> tuple[int, Adj, Usage]:
    m, n = len(matrix), len(matrix[0])
    count, adj = box_complete(m, n)
    return count, adj, two([matrix[i][j] for i in range(m) for j in range(n)])


def complete(n: int) -> Adj:
    return sym(list(combinations(range(n), 2)))


def cycle(n: int) -> Adj:
    return sym([(i, (i + 1) % n) for i in range(n)])


def fan(n: int) -> Adj:
    """F_n of the source: the path 1, ..., n and a new vertex 0 joined to all of it."""
    return sym([(i, i + 1) for i in range(1, n)] + [(0, i) for i in range(1, n + 1)])


def wheel(n: int) -> Adj:
    """W_n of the source: the cycle 1, ..., n and a hub 0."""
    return sym([(i, i % n + 1) for i in range(1, n + 1)] + [(0, i) for i in range(1, n + 1)])


def main() -> int:
    failures = 0

    def check(what: str, ok: bool) -> None:
        nonlocal failures
        print(("ok    " if ok else "FAIL  ") + what)
        failures += 0 if ok else 1

    # Source, p. 1: "if vertex v receives 1/3 red and 2/3 blue, while its neighbor w receives 2/5 red, 2/5 blue,
    # and 1/5 white, then w contributes 1/3 + 2/5 to the defect of v, and vice versa."
    usage = [(Fr(1, 3), Fr(2, 3), Fr(0)), (Fr(2, 5), Fr(2, 5), Fr(1, 5))]
    edge = sym([(0, 1)])
    check("p. 1: the example with three colours is a colouring", is_colouring(usage, 3))
    check("p. 1: w contributes 1/3 + 2/5 to the defect of v, and vice versa",
          defect(2, edge, usage, 0) == Fr(1, 3) + Fr(2, 5) == defect(2, edge, usage, 1))

    # p. 2: K_3, "color one vertex red, one vertex blue, and the third vertex any combination": defect 1.
    check("p. 2: K_3 with red, blue and any third vertex has defect 1",
          all(largest(3, complete(3), two([1, 0, Fr(t, 7)])) == 1 for t in range(8)))

    # Monochromatic vertices: the defect is the number of neighbours with the same colour (p. 1).
    ok = True
    for bits in product((0, 1), repeat=5):
        col = two(list(bits))
        ok &= all(defect(5, cycle(5), col, v) == sum(1 for w in range(5) if (v, w) in cycle(5) and bits[w] == bits[v])
                  for v in range(5))
    check("p. 1: for monochromatic vertices the defect is the usual one (C_5, all 32 colourings)", ok)

    # Proposition 2 (p. 6): F_n, r(h) = 1, r(v_i) = x for i a multiple of 3 and 0 otherwise, x = 2/(floor(n/3)+1):
    # "every vertex v_i has defect at most 2 - x, and vertex h has defect floor(n/3) x", both equal to the value.
    ok = True
    for n in range(3, 13):
        x = Fr(2, n // 3 + 1)
        col = two([1] + [x if i % 3 == 0 else 0 for i in range(1, n + 1)])
        adj = fan(n)
        ok &= defect(n + 1, adj, col, 0) == (n // 3) * x == Fr(2 * (n // 3), n // 3 + 1)
        ok &= all(defect(n + 1, adj, col, i) <= 2 - x for i in range(1, n + 1))
        ok &= largest(n + 1, adj, col) == Fr(2 * (n // 3), n // 3 + 1)
    check("Proposition 2: the colouring of the fan F_n has defect 2 floor(n/3)/(floor(n/3)+1), n = 3..12", ok)

    # Proposition 3 (p. 6-7): W_n with a least independent dominating set of the cycle.
    ok = True
    for n in range(3, 11):
        size = -(-n // 3)
        x = Fr(2, size + 1)
        ring = cycle(n)
        dom = next(s for s in combinations(range(n), size)
                   if all((a, b) not in ring for a in s for b in s)
                   and all(v in s or any((v, a) in ring for a in s) for v in range(n)))
        col = two([1] + [x if i - 1 in dom else 0 for i in range(1, n + 1)])
        ok &= largest(n + 1, wheel(n), col) == Fr(2 * size, size + 1)
    check("Proposition 3: the colouring of the wheel W_n has defect 2 ceil(n/3)/(ceil(n/3)+1), n = 3..10", ok)

    # Lemma 8 (p. 14): colour (i, j) red if i and j have the same parity: defect ceil(m/2) + ceil(n/2) - 2.
    ok = True
    for m, n in product(range(1, 8), repeat=2):
        count, adj, col = board([[1 if (i + j) % 2 == 0 else 0 for j in range(n)] for i in range(m)])
        ok &= largest(count, adj, col) == -(-m // 2) + -(-n // 2) - 2
    check("Lemma 8: the parity colouring of K_m [] K_n has defect ceil(m/2) + ceil(n/2) - 2, m, n = 1..7", ok)

    # Lemma 10 (p. 15) and the two matrices on p. 16.
    f = Fr
    m35 = [[0, f(8, 13), 0], [0, 0, f(8, 13)], [1, f(11, 13), 0], [1, 0, f(11, 13)], [f(6, 13), 1, 1]]
    m37 = [[1, 0, 1], [f(4, 11), 1, 1], [0, f(8, 11), 0], [1, 1, f(4, 11)], [f(1, 11), 0, 1], [0, f(8, 11), 0],
           [1, 0, f(1, 11)]]
    m39 = [[f(2, 3), 0, 0], [0, f(2, 3), 0], [0, 0, f(2, 3)], [0, 1, 1], [0, 1, 1], [1, 0, 1], [1, 0, 1], [1, 1, 0],
           [1, 1, 0]]
    for name, matrix, value in (("Lemma 10: the matrix for K_3 [] K_5 has defect 38/13", m35, f(38, 13)),
                                ("p. 16: the matrix for K_3 [] K_7 has defect 42/11", m37, f(42, 11)),
                                ("p. 16: the matrix for K_3 [] K_9 has defect 14/3", m39, f(14, 3))):
        count, adj, col = board(matrix)
        transposed = [list(row) for row in zip(*matrix, strict=True)]
        count2, adj2, col2 = board(transposed)
        check(name + ", also transposed", largest(count, adj, col) == value == largest(count2, adj2, col2))

    # D(G, k) as the least largest defect, over colourings with usages on a grid.
    hajos = sym([(0, 1), (1, 2), (0, 2), (0, 3), (1, 3), (1, 4), (2, 4), (0, 5), (2, 5)])
    count33, adj33 = box_complete(3, 3)
    for name, n, adj, k, q, value in (
        ("p. 2: K_3 with two colours: 1", 3, complete(3), 2, 6, f(1)),
        ("Proposition 1: K_3 with three colours: 0", 3, complete(3), 3, 2, f(0)),
        ("Proposition 1: K_4 with two colours: 1", 4, complete(4), 2, 4, f(1)),
        ("Proposition 1: K_5 with two colours: 2", 5, complete(5), 2, 3, f(2)),
        ("Proposition 1: K_4 with three colours: 1", 4, complete(4), 3, 2, f(1)),
        ("p. 4: the odd cycle C_5 with two colours: 1", 5, cycle(5), 2, 4, f(1)),
        ("Proposition 2: the fan F_3: 1", 4, fan(3), 2, 4, f(1)),
        ("Proposition 2: the fan F_6: 4/3", 7, fan(6), 2, 3, f(4, 3)),
        ("Proposition 3: the wheel W_4: 4/3", 5, wheel(4), 2, 3, f(4, 3)),
        ("p. 2: the Hajos graph: 4/3", 6, hajos, 2, 3, f(4, 3)),
        ("Lemma 9: K_3 [] K_3: 2", count33, adj33, 2, 2, f(2)),
    ):
        check(f"least largest defect on the grid with step 1/{q}, {name}", grid_least(n, adj, k, q) == value)

    # Outerplanar: against a planarity test, for every graph with at most 6 vertices up to isomorphism.
    ok, count, yes = True, 0, 0
    for g in nx.graph_atlas_g():
        n = g.number_of_nodes()
        if n == 0 or n > 6:
            continue
        adj = sym(list(g.edges()))
        mine = outerplanar(n, adj)
        ok &= mine == outerplanar_by_library(n, adj)
        count += 1
        yes += mine
    check(f"Outerplanar agrees with 'planar after adding a vertex joined to all' on all {count} graphs with 1 to 6 "
          f"vertices ({yes} of them outerplanar)", ok and count == 208)
    check("K_4 and K_2,3 are not outerplanar; K_4 minus an edge is",
          not outerplanar(4, complete(4)) and not outerplanar(5, sym([(a, b) for a in (0, 1) for b in (2, 3, 4)]))
          and outerplanar(4, complete(4) - {(0, 1), (1, 0)}))
    check("p. 6: 'The fan is outerplanar', F_1 to F_7", all(outerplanar(n + 1, fan(n)) for n in range(1, 8)))
    check("the wheels W_3 to W_6 are not outerplanar", not any(outerplanar(n + 1, wheel(n)) for n in range(3, 7)))

    print(f"failures: {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
