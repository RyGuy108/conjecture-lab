"""Test the steps of PROOF.md on random examples, from the definitions, with 40 digits.

Run from the repo root: uv run python problems/simplex_edge_lengthening/check_lemmas.py [--self-test]

This proves nothing; it looks for mistakes. --self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys
from itertools import combinations

import mpmath as mp

mp.mp.dps = 40
TINY = mp.mpf(10) ** -25
Array = list[list[mp.mpf]]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def random_points(rng: random.Random, n: int) -> list[list[mp.mpf]]:
    scale = [mp.mpf(10) ** rng.uniform(-2, 0) if rng.random() < 0.5 else mp.mpf(1) for _ in range(n)]
    return [[mp.mpf(rng.gauss(0, 1)) * s for s in scale] for _ in range(n + 1)]


def distances(points: list[list[mp.mpf]]) -> Array:
    return [[mp.sqrt(sum((a - b) ** 2 for a, b in zip(p, q, strict=True))) for q in points] for p in points]


def regular(n: int) -> Array:
    return [[mp.mpf(int(i != j)) for j in range(n + 1)] for i in range(n + 1)]


def change_edges(d: Array, f) -> Array:
    return [[f(x) if i != j else mp.mpf(0) for j, x in enumerate(row)] for i, row in enumerate(d)]


def cayley_menger(d: Array) -> mp.matrix:
    m = len(d)
    out = mp.matrix(m + 1, m + 1)
    for i in range(m):
        out[0, i + 1] = out[i + 1, 0] = 1
        for j in range(m):
            out[i + 1, j + 1] = d[i][j] ** 2
    return out


def volume(d: Array) -> mp.mpf:
    """Volume of the simplex with these edges; an error if there is none."""
    n = len(d) - 1
    if n == 0:
        return mp.mpf(1)
    square = mp.det(cayley_menger(d)) * (-1) ** (n + 1) / (mp.mpf(2) ** n * mp.factorial(n) ** 2)
    need(square > 0, "no simplex has these edges")
    return mp.sqrt(square)


def circumradius(d: Array) -> mp.mpf:
    big = cayley_menger(d)
    m = len(d)
    return mp.sqrt(-mp.det(big[1 : m + 1, 1 : m + 1]) / (2 * mp.det(big)))


def facet(d: Array, i: int) -> Array:
    return [[x for b, x in enumerate(row) if b != i] for a, row in enumerate(d) if a != i]


def altitudes(d: Array) -> list[mp.mpf]:
    return [(len(d) - 1) * volume(d) / volume(facet(d, i)) for i in range(len(d))]


def section_1(change: str = "") -> None:
    """Theorem 1, Theorem 2 and Corollary 2."""
    rng = random.Random(1)
    for n in (2, 3, 4, 5):
        unit = regular(n)
        v1, r1, h1 = volume(unit), circumradius(unit), altitudes(unit)[0]
        need(abs(r1**2 - mp.mpf(n) / (2 * n + 2)) < TINY and abs(h1**2 - mp.mpf(n + 1) / (2 * n)) < TINY, "regular simplex")
        inner = h1 / (n + 1)
        for _ in range(40):
            d = distances(random_points(rng, n))
            s = mp.mpf(rng.choice([0.05, 0.3, 0.5, 0.8, 0.95]))
            e = change_edges(d, lambda x, s=s: x**s)
            old, new = altitudes(d), altitudes(e)
            need(circumradius(e) <= circumradius(d) ** s * r1 ** (1 - s) * (1 + TINY), "Theorem 1 (a)")
            need(all(b >= a**s * h1 ** (1 - s) * (1 - TINY) for a, b in zip(old, new, strict=True)), "Theorem 1 (b)")
            need(volume(e) >= volume(d) ** s * v1 ** (1 - s) * (1 - TINY), "Theorem 1 (c)")
            small, great = 1 / sum(1 / x for x in old), 1 / sum(1 / x for x in new)
            need(great >= small**s * inner ** (1 - s) * (1 - TINY), "Theorem 1 (d)")
            edges = [d[i][j] for i, j in combinations(range(n + 1), 2)]
            mean = sum(edges) / len(edges)
            product = mp.mpf(1)
            for x in edges:
                product *= x
            need(volume(d) <= v1 * mp.root(product, len(edges)) ** n * (1 + TINY), "Corollary 2")
            t = mean * mp.mpf(10) ** rng.uniform(-2, 1)
            longer = volume(change_edges(d, lambda x, t=t: x + t))
            need(mp.root(longer, n) >= (mp.root(volume(d), n) + t * mp.root(v1, n)) * (1 - TINY), "Theorem 2")
            power = n + 1 if change else n
            need(longer / volume(d) >= (1 + t / mean) ** power * (1 - TINY), "Theorem 2, second statement")
        need(abs(volume(change_edges(unit, lambda x: x + 2)) / v1 - mp.mpf(3) ** n) < TINY * 3**n, "equality for the regular simplex")


def section_lemmas(change: str = "") -> None:
    """Lemmas 1, 2 and 3."""
    rng = random.Random(2)
    for _ in range(60):
        n = rng.randint(2, 5)
        d = distances(random_points(rng, n))
        big_r = circumradius(d)
        top = mp.mpf(0)
        for _ in range(20):
            l = [mp.mpf(rng.gauss(0, 1)) for _ in range(n + 1)]
            total = sum(l)
            if abs(total) < 0.1:
                continue
            l = [x / total for x in l]
            top = max(top, sum(l[i] * l[j] * d[i][j] ** 2 for i, j in combinations(range(n + 1), 2)))
        need(top <= big_r**2 * (1 + TINY), "Lemma 1, upper bound")
        # the best l solves D l = const
        squares = mp.matrix([[x**2 for x in row] for row in d])
        l = mp.lu_solve(squares, mp.ones(n + 1, 1))
        l = [x / sum(l) for x in l]
        value = sum(l[i] * l[j] * d[i][j] ** 2 for i, j in combinations(range(n + 1), 2))
        need(abs(value - big_r**2) < big_r**2 * mp.mpf(10) ** -15, "Lemma 1, value")
    for s in (mp.mpf("0.1"), mp.mpf("0.5"), mp.mpf("0.9")):
        a = [-mp.binomial(s, k) * (-1) ** k for k in range(1, 41)]
        need(abs(a[0] - s) < TINY and min(a) > 0, "Lemma 2, a_k")
        g = [x / a[1] for x in a[1:]]
        need(all(g[j] ** 2 <= g[j - 1] * g[j + 1] for j in range(1, len(g) - 1)), "Lemma 2, log-convexity")
        root = [mp.mpf(1)]  # square root of the series G
        for k in range(1, len(g)):
            root.append((g[k] - sum(root[i] * root[k - i] for i in range(1, k))) / 2)
        need(min(root) >= 0, "Lemma 2, the coefficients of kappa")
    for _ in range(300):
        m, k = rng.randint(3, 6), rng.randint(1, 6)
        rows = []
        for _ in range(m):
            v = [mp.mpf(rng.gauss(0, 1)) for _ in range(k)]
            size = mp.sqrt(sum(x * x for x in v))
            rows.append([x / size for x in v])
        c = [[sum(x * y for x, y in zip(p, q, strict=True)) if i != j else mp.mpf(1) for j, q in enumerate(rows)] for i, p in enumerate(rows)]
        s = mp.mpf(rng.uniform(0.02, 0.98))
        l = [mp.mpf(1) / m + mp.mpf(rng.gauss(0, 0.3)) for _ in range(m)]
        l = [x / sum(l) for x in l]
        left = sum(l[i] * l[j] * (1 - (mp.mpf(1) / m + (1 - mp.mpf(1) / m) * c[i][j])) ** s for i in range(m) for j in range(m) if i != j)
        need(left <= 1 - mp.mpf(1) / m - (mp.mpf("0.02") if change else 0) + TINY, "Lemma 3")


def hyperbolic(rng: random.Random, n: int, m: int) -> Array:
    scale = [mp.mpf(10) ** rng.uniform(-1.5, 0.3) for _ in range(n)]
    points = [[mp.mpf(rng.gauss(0, 1)) * s for s in scale] for _ in range(m)]
    first = [mp.sqrt(1 + sum(x * x for x in p)) for p in points]
    return [
        [mp.acosh(max(mp.mpf(1), first[i] * first[j] - sum(x * y for x, y in zip(points[i], points[j], strict=True)))) if i != j else mp.mpf(0) for j in range(m)]
        for i in range(m)
    ]


def section_2(change: str = "") -> None:
    """Theorem 3 and Proposition 4."""
    rng = random.Random(3)
    for _ in range(120):
        n, m = rng.randint(1, 4), rng.randint(2, 6)
        d = hyperbolic(rng, n, m)
        t = mp.mpf(10) ** rng.uniform(-2, 0.7)
        new = mp.matrix([[-mp.cosh(d[i][j] + t) if i != j else mp.mpf(-1) for j in range(m)] for i in range(m)])
        old = mp.matrix([[-mp.cosh(x) for x in row] for row in d])
        values = mp.eigsy(new, eigvals_only=True)
        need(values[0] < 0 and all(x > 0 for x in values[1:]), "Theorem 3 (a), signature")
        rest = new - mp.exp(t) * old
        need(mp.eigsy(rest, eigvals_only=True)[0] > 0, "Theorem 3 (a), Q is positive definite")
    for _ in range(150):
        n = rng.randint(2, 4)
        d = hyperbolic(rng, n, n + 1)
        t = mp.mpf(10) ** rng.uniform(-2, 0.5)
        old = mp.matrix([[mp.cosh(x) for x in row] for row in d])
        new = mp.matrix([[mp.cosh(d[i][j] + t) if i != j else mp.mpf(1) for j in range(n + 1)] for i in range(n + 1)])
        a = mp.matrix([mp.mpf(rng.random()) ** 3 for _ in range(n + 1)])
        before, after = (a.T * old * a)[0], (a.T * new * a)[0]
        jacobian = mp.sqrt(mp.det(new) / mp.det(old)) * mp.sqrt(before / after) ** (n + 1)
        need(jacobian > (mp.mpf("1.5") if change else 1), "Theorem 3 (b), the Jacobian")
    beyond = 0
    for _ in range(150):
        m, n = rng.randint(3, 6), rng.randint(2, 4)
        radius = mp.mpf(rng.uniform(0.05, 1.5))
        units = []
        for _ in range(m):
            v = [mp.mpf(rng.gauss(0, 1)) for _ in range(n)]
            size = mp.sqrt(sum(x * x for x in v))
            units.append([x / size for x in v])
        d = [
            [mp.acos(mp.cos(radius) ** 2 + mp.sin(radius) ** 2 * sum(x * y for x, y in zip(p, q, strict=True))) if i != j else mp.mpf(0) for j, q in enumerate(units)]
            for i, p in enumerate(units)
        ]
        bound = mp.asin(mp.cos(radius) ** 2)
        for factor in (1, mp.mpf("1.3")):
            gram = mp.matrix([[mp.cos(d[i][j] + factor * bound) if i != j else mp.mpf(1) for j in range(m)] for i in range(m)])
            least = mp.eigsy(gram, eigvals_only=True)[0]
            if factor == 1:
                need(least > 0, "Proposition 4")
            else:
                beyond += least < 0
    need(beyond > 5, "the bound of Proposition 4 is never needed")


SECTIONS = {"1": section_1, "1, lemmas": section_lemmas, "2": section_2}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, section in SECTIONS.items():
        if "--self-test" in args:
            try:
                section("wrong")
            except Wrong as error:
                print(f"section {name}: the wrong statement was noticed ({error})")
            else:
                print(f"section {name}: a wrong statement was not noticed", file=sys.stderr)
                return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"section {name}: {error}", file=sys.stderr)
                return 1
            print(f"section {name}: no mistake found")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
