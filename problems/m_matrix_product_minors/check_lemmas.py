"""Test the statements of PROOF.md on random M-matrices with fractions, and the formulas of section 3.

Run from the repo root: uv run python problems/m_matrix_product_minors/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys
from collections.abc import Iterator
from fractions import Fraction
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.m_matrix_product_minors.search import family

Matrix = list[list[Fraction]]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def times(a: Matrix, b: Matrix) -> Matrix:
    columns = list(zip(*b, strict=True))
    return [[sum((x * y for x, y in zip(row, column, strict=True) if x and y), Fraction(0)) for column in columns] for row in a]


def inverse(m: Matrix) -> Matrix:
    n = len(m)
    rows = [[*row, *(Fraction(int(i == j)) for j in range(n))] for i, row in enumerate(m)]
    for i in range(n):
        pivot = rows[i][i]
        rows[i] = [x / pivot for x in rows[i]]
        for j in range(n):
            if j != i and rows[j][i]:
                factor = rows[j][i]
                rows[j] = [x - factor * y for x, y in zip(rows[j], rows[i], strict=True)]
    return [row[n:] for row in rows]


def random_m_matrix(n: int, rng: random.Random) -> Matrix:
    """(D - N)E with N >= 0 and row sums of D - N positive, D and E diagonal; sparse, with entries of very different size."""
    size = rng.choice([1, 5, 50])
    m = [[Fraction(-rng.randint(0, size) if i != j and rng.random() < 0.6 else 0) for j in range(n)] for i in range(n)]
    for i in range(n):
        m[i][i] = -sum(m[i]) + Fraction(1, rng.choice([1, 10, 1000]))
    scale = [Fraction(rng.choice([1, 2, 10, 100])) for _ in range(n)]
    m = [[x * y for x, y in zip(row, scale, strict=True)] for row in m]
    return m if rng.random() < 0.5 else [list(row) for row in zip(*m, strict=True)]


def edges(c: Matrix) -> set[tuple[int, int]]:
    return {(i, j) for i, j in combinations(range(len(c)), 2) if c[i][i] * c[j][j] > c[i][j] * c[j][i]}


def products(number: int) -> Iterator[tuple[Matrix, Matrix, Matrix]]:
    """Random products, and products near the extremal ones."""
    rng = random.Random(6)
    for case in range(number):
        n = rng.randint(3, 6)
        a, b = random_m_matrix(n, rng), random_m_matrix(n, rng)
        if case % 4 == 0 and n >= 4:
            a, b = ([[Fraction(x) for x in row] for row in m] for m in family(n))
            for m in (a, b):
                for i in range(n):
                    for j in range(n):
                        if i != j and m[i][j]:
                            m[i][j] *= Fraction(rng.randint(5, 20), 10)
        yield a, b, times(a, b)


def section_statements(change: str = "") -> None:
    """Lemmas 1 and 2, (1) to (3) and Theorem 1."""
    least: dict[int, int] = {}
    for a, b, c in products(6000):
        n = len(a)
        need(all(x >= 0 for m in (a, b) for row in inverse(m) for x in row), "the examples are M-matrices")
        graph = edges(c)
        degree = [sum(v in e for e in graph) for v in range(n)]
        for i in range(n):
            need(c[i][i] >= a[i][i] * b[i][i] > 0, "(1)")
        for i, j in combinations(range(n), 2):
            if (i, j) not in graph:
                need(c[i][j] > 0 and c[j][i] > 0, "(2), (3)")
        for bits in range(1, 2**n - 1):
            s = [v for v in range(n) if bits >> v & 1]
            t = [v for v in range(n) if not bits >> v & 1]
            block = [c[i][j] for i in s for j in t]
            need(min(block) < 0 or max(block) == 0, "Lemma 1")
            need(any((min(i, j), max(i, j)) in graph for i in s for j in t), "Theorem 1, connected")
        z = [sum(row) for row in inverse(b)]
        need(sum(z[i] * c[i][j] * z[j] for i in range(n) for j in range(n)) <= sum(c[i][i] * z[i] ** 2 for i in range(n)), "Lemma 2")
        neighbours = {next(iter(set(e) - {v})) for v in range(n) if degree[v] == 1 for e in graph if v in e}
        need(len(neighbours) <= 1, "Theorem 1, vertices of degree 1")
        need(len(graph) >= n + (change == "one more"), "Theorem 1, number of edges")
        least[n] = min(least.get(n, 99), len(graph))
    need(all(least[n] == n for n in (4, 5, 6)), "the examples reach the bound")


def section_family(change: str = "") -> None:
    """The entries of M and the estimates in section 3."""
    for n in range(4, 17):
        a, whole = ([[Fraction(x) for x in row] for row in m] for m in family(n))
        b = [[x / 4 if j >= 3 else x for j, x in enumerate(row)] for row in whole]
        c, s, t, big = times(a, b), n - 3, n * n, 2 * n**3
        m = [[c[i][j] - big**2 if i and j else c[i][j] for j in range(n)] for i in range(n)]
        need(m[0] == [1] + [-big] * (n - 1) and all(m[i][0] == -big for i in range(1, n)), "row and column 0")
        need([m[1][1], m[1][2], m[2][1], m[2][2]] == [1, -2 * t, 0, 1], "the entries of M at 1, 2")
        for k in range(s):
            need([m[1][3 + k], m[3 + k][1], m[2][3 + k], m[3 + k][2]] == [t * (s - k), -1, k - s, t - k], "the entries of M in the rows and columns 1, 2")
            for l in range(s):
                need(m[3 + k][3 + l] == k * (s - l) + (Fraction(1, 4) if k == l and change != "no quarter" else 0), "the other entries of M")
        need(all(abs(m[i][j]) <= n**3 for i in range(1, n) for j in range(1, n)) and all(m[i][i] < n * n for i in range(1, n)), "size of the entries")
        for i, j in combinations(range(1, n), 2):
            d = m[i][i] + m[j][j] - m[i][j] - m[j][i]
            need(d == 2 + 2 * t if (i, j) == (1, 2) else 2 * d <= -1, "the numbers d")
        need(edges(c) == {(0, j) for j in range(1, n)} | {(1, 2)}, "Theorem 2")


SECTIONS = {"statements": (section_statements, ["one more"]), "family": (section_family, ["no quarter"])}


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
