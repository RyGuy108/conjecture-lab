"""Test the steps of PROOF.md on small cases, from the definitions, with exact arithmetic.

Run from the repo root: uv run python problems/symmetric_hitting_times/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction
from itertools import combinations, product

import networkx as nx

Near = list[set[int]]
Table = list[list[Fraction]]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def graph(n: int, edges: list[tuple[int, int]]) -> Near:
    near: Near = [set() for _ in range(n)]
    for u, v in edges:
        near[u].add(v)
        near[v].add(u)
    return near


def inverse(a: Table) -> Table:
    n = len(a)
    m = [[*map(Fraction, row), *(Fraction(int(i == j)) for j in range(n))] for i, row in enumerate(a)]
    for i in range(n):
        at = next(j for j in range(i, n) if m[j][i] != 0)
        m[i], m[at] = m[at], m[i]
        first = m[i][i]
        m[i] = [x / first for x in m[i]]
        for j in range(n):
            if j != i and m[j][i] != 0:
                factor = m[j][i]
                m[j] = [x - factor * y for x, y in zip(m[j], m[i], strict=True)]
    return [row[n:] for row in m]


def laplacian(near: Near) -> list[list[int]]:
    n = len(near)
    return [[len(near[u]) if u == v else -int(v in near[u]) for v in range(n)] for u in range(n)]


def hitting_times(near: Near) -> Table:
    """From the definition: for each v the linear system for the other vertices."""
    n, out = len(near), [[Fraction(0)] * len(near) for _ in near]
    for v in range(n):
        rest = [u for u in range(n) if u != v]
        inv = inverse([[Fraction(int(u == w)) - Fraction(int(w in near[u]), len(near[u])) for w in rest] for u in rest])
        for u, row in zip(rest, inv, strict=True):
            out[u][v] = sum(row, Fraction(0))
    return out


def resistances(near: Near) -> tuple[Table, Table]:
    """L^+ and the effective resistances."""
    n = len(near)
    lap = laplacian(near)
    plus = inverse([[Fraction(lap[i][j]) + Fraction(1, n) for j in range(n)] for i in range(n)])
    plus = [[x - Fraction(1, n) for x in row] for row in plus]
    return plus, [[plus[u][u] + plus[v][v] - 2 * plus[u][v] for v in range(n)] for u in range(n)]


def criterion(near: Near, r: Table, change: str = "") -> bool:
    m = sum(map(len, near)) // 2
    return all(sum(r[u][v] for v in near[u]) == 2 - Fraction(len(near[u]), 2 * m if change == "2m" else m) for u in range(len(near)))


def section_criterion(change: str = "") -> None:
    """Section 1 for all connected graphs with 2 to 5 vertices and some with 6 and 7, and the criterion for all up to 7."""
    rng = random.Random(4)
    symmetric = 0
    for g in nx.graph_atlas_g():
        n = g.number_of_nodes()
        if n < 2 or not nx.is_connected(g):
            continue
        near = graph(n, list(g.edges()))
        plus, r = resistances(near)
        fits = criterion(near, r, change)
        d = [len(x) for x in near]
        need(sum(r[u][v] for u in range(n) for v in near[u]) == 2 * (n - 1), "(2)")
        need(not fits or len(set(d)) == 1, "graphs with at most 7 vertices that fit the criterion are regular")
        symmetric += fits
        if n > 5 and rng.random() > 0.1 and not fits:
            continue
        h, m = hitting_times(near), sum(d) // 2
        s = [sum(p * q for p, q in zip(row, d, strict=True)) for row in plus]
        need(all(h[u][v] == s[u] - s[v] + 2 * m * (plus[v][v] - plus[u][v]) for u in range(n) for v in range(n)), "(1)")
        need(fits == all(h[u][v] == h[v][u] for u, v in combinations(range(n), 2)), "Theorem 1")
    need(symmetric > 10, "number of graphs with symmetric hitting times")


def copies(x: Near, p: int, q: int) -> Near:
    """G(X; p, q); the vertices are the pairs (x, place), and the places from q on belong to the further vertices."""
    n, places = len(x), p + q
    edges = [(u * places + c, v * places + c) for u in range(n) for v in x[u] if u < v for c in range(q)]
    edges += [(u * places + c, u * places + e) for u in range(n) for c in range(q) for e in range(q, places)]
    return graph(n * places, edges)


def multipartite(parts: int, size: int) -> Near:
    points = list(product(range(parts), range(size)))
    return graph(len(points), [(i, j) for (i, u), (j, v) in combinations(enumerate(points), 2) if u[0] != v[0]])


def section_copies(change: str = "") -> None:
    """Section 2: the sums of resistances and the condition (*), on small graphs X."""
    circle = [graph(n, [(i, (i + 1) % n) for i in range(n)]) for n in (3, 4, 5)]
    cases = [(x, p, q) for x in [graph(2, [(0, 1)]), *circle, multipartite(3, 2)] for p in (1, 2) for q in (1, 2, 3)]
    for x, p, q in [*cases, (multipartite(4, 2), 2, 7)]:
        size, k, near = len(x), len(x[0]), copies(x, p, q)
        lap = laplacian(x)
        shifted = inverse([[Fraction(lap[i][j] + (p if i == j else 0)) for j in range(size)] for i in range(size)])
        t = sum(shifted[i][i] for i in range(size))
        _, r = resistances(near)
        places = p + q
        for u in range(len(near)):
            further = u % places >= q
            need(len(near[u]) == (q if further else k + p), "section 2, degrees")
            if further:
                need(sum(r[u][v] for v in near[u]) == 1 + (q if change == "q copies" else q - 1) * t / size, "section 2, sum at a further vertex")
        inside = sum(r[u][v] for u in range(len(near)) for v in near[u] if u < v and u % places < q and v % places < q)
        need(inside == (q - 1) * (size - p * t) + size - 1, "section 2, sum over the edges inside the copies")
        need(criterion(near, r) == ((q - 1) * t == size - Fraction(2, k + 2 * p)), "(*)")


def section_family(change: str = "") -> None:
    """Section 3: condition (*) and the degrees for a = 4, ..., 200; the eigenvalues for small complete multipartite graphs."""
    for parts, size in ((3, 2), (4, 2), (3, 3), (5, 2)):
        lap = laplacian(multipartite(parts, size))
        trace = [sum(inverse([[Fraction(x + (s if i == j else 0)) for j, x in enumerate(row)] for i, row in enumerate(lap)])[i][i] for i in range(len(lap))) for s in (1, 2)]
        n = parts * size
        need(trace == [Fraction(1, s) + Fraction(n - parts, n - size + s) + Fraction(parts - 1, n + s) for s in (1, 2)], "section 3, eigenvalues")
    for a in range(4, 201):
        b, q = a * (a - 3) // 2 + (1 if change == "larger parts" else 0), (a - 3) * (a * a - 2) // 2
        need(2 * q == (a - 3) * (a * a - 2), "section 3, q is an integer")
        n, k, p = a * b, (a - 1) * b, b
        t = Fraction(1, p) + Fraction(a * (b - 1), k + p) + Fraction(a - 1, n + p)
        need((q - 1) * t == n - Fraction(2, k + 2 * p), "section 3, (*)")
        need(k + p == q + a - 3, "section 3, degrees")
        need((a - 1) * (a * a - 2 * a - 4) * (a**3 - 2 * a * a - a - 2) == a**3 * (a + 1) * (a - 3) ** 2 - 8 == a**6 - 5 * a**5 + 3 * a**4 + 9 * a**3 - 8, "section 3, polynomials")


SECTIONS = {"criterion": (section_criterion, ["2m"]), "copies": (section_copies, ["q copies"]), "family": (section_family, ["larger parts"])}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {error}")
                else:
                    print(f"FAIL: the wrong variant {change!r} of {name} was not noticed")
                    return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"FAIL {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
