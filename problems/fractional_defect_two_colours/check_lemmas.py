"""Test the numbered statements of PROOF.md on small cases, computed from the definitions. Not a proof.

    uv run python problems/fractional_defect_two_colours/check_lemmas.py               # a few seconds
    uv run python problems/fractional_defect_two_colours/check_lemmas.py --self-test   # wrong variants must be noticed

Exact arithmetic (Fractions). The first failed statement is printed and the exit code is 1.
"""

from __future__ import annotations

import random
import sys
from collections.abc import Iterator
from fractions import Fraction
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))
from problems.fractional_defect_two_colours import search  # noqa: E402

HALF = Fraction(1, 2)


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


def crossing(e: tuple[int, int], f: tuple[int, int]) -> bool:
    (a, b), (c, d) = sorted([e, f])
    return a < c < b < d


def outerplanar(n: int, rng: random.Random, share: float) -> list[tuple[int, int]]:
    """A connected graph on 0..n-1 whose edges, as chords of a circle, do not cross; from random chords, one at a time."""
    pairs = list(combinations(range(n), 2))
    while True:
        rng.shuffle(pairs)
        edges: list[tuple[int, int]] = []
        for e in pairs:
            if not any(crossing(e, f) for f in edges):
                edges.append(e)
        edges = [e for e in edges if rng.random() < share]
        if len(distances(n, edges)) == n:
            return edges


def distances(n: int, edges: list[tuple[int, int]]) -> dict[int, int]:
    d = {0: 0}
    while True:
        more = {y: d[x] + 1 for e in edges for x, y in (e, e[::-1]) if x in d and y not in d and d[x] == max(d.values())}
        if not more:
            return d
        d.update(more)


def graphs() -> Iterator[tuple[int, list[tuple[int, int]]]]:
    rng = random.Random(20261227)
    for n in range(2, 6):  # every connected outerplanar graph with this cyclic order
        pairs = list(combinations(range(n), 2))
        for size in range(n - 1, 2 * n - 2):
            for edges in combinations(pairs, size):
                if not any(crossing(e, f) for e, f in combinations(edges, 2)) and len(distances(n, list(edges))) == n:
                    yield n, list(edges)
    for k in range(400):
        yield (n := 6 + k % 9), outerplanar(n, rng, (1.0, 0.9, 0.75)[k % 3])


def section_1(change: str = "") -> None:
    fulls = 0
    for n, edges in graphs():
        d = distances(n, edges)
        near = {v: {x for e in edges for x in e if v in e and x != v} for v in range(n)}
        for a, b in edges:
            need(all(d[x] >= min(d[a], d[b]) + 1 + (change == "lemma 1") for x in range(a + 1, b)), f"Lemma 1, {edges}")
        same = {v: sorted(x for x in near[v] if d[x] == d[v]) for v in range(n)}
        children = {v: {x for x in near[v] if d[x] == d[v] + 1} for v in range(n)}
        need(all(abs(d[a] - d[b]) <= 1 for a, b in edges), "layers")
        for v in range(n):
            below, above = [x for x in same[v] if x < v], [x for x in same[v] if x > v]
            need(len(below) <= 1 and len(above) <= 1, f"Lemma 2, number, {edges}, v = {v}")
            need(all(x < w for x in children[v] for w in above), f"Lemma 2, above, {edges}, v = {v}")
            need(all(x > u for x in children[v] for u in below), f"Lemma 2, below, {edges}, v = {v}")
        key = {y: (max if change == "key" else min)({y} | children[y]) for y in range(n)}
        order = sorted(range(n), key=lambda y: (key[y], y))
        rank = {y: i + 1 for i, y in enumerate(order)}
        top = max(len(near[v]) for v in range(n))
        big = 2 * top + 2
        s = {y: Fraction(big) ** (rank[y] - n) / (4 * top) for y in range(n)}
        r = {y: s[y] if d[y] % 2 == 0 else 1 - s[y] for y in range(n)}

        def overlap(x: int, y: int) -> Fraction:
            return min(r[x], r[y]) + min(1 - r[x], 1 - r[y])

        for x, y in edges:
            expected = 1 - abs(s[x] - s[y]) if d[x] == d[y] else s[x] + s[y]
            need(overlap(x, y) == 1 - abs(r[x] - r[y]) == expected, f"overlaps, {edges}")
        for v in range(n):
            defect = sum(overlap(v, x) for x in near[v])
            if len(same[v]) < 2:
                need(defect <= Fraction(3, 2), f"not full, {edges}, v = {v}")
                continue
            fulls += 1
            _, w = same[v]
            other = [x for x in near[v] if d[x] != d[v]]
            need(all(rank[x] < rank[w] for x in [v, *other]), f"Lemma 3, {edges}, v = {v}")
            need(len(other) <= top - 2, "number of neighbours in other layers")
            bound = 2 - s[w] * (1 - Fraction(1 + 2 * len(other), big))
            need(defect <= bound < 2, f"(3), {edges}, v = {v}")
    need(fulls > 500, "too few full vertices for a test")


def board_defect(matrix: list[list[Fraction]], i: int, j: int) -> Fraction:
    x = matrix[i][j]
    cells = [(i, t) for t in range(len(matrix[0])) if t != j] + [(t, j) for t in range(len(matrix)) if t != i]
    return sum((min(x, matrix[a][b]) + min(1 - x, 1 - matrix[a][b]) for a, b in cells), Fraction(0))


def section_2(change: str = "") -> None:
    need(max(board_defect(search.BASE, i, j) for i in range(3) for j in range(5)) == Fraction(206, 69), "Lemma 4, defect")
    need(search.has_property(search.BASE), "Lemma 4, property")
    need(not search.has_property([[x if x else Fraction(1, 2) for x in row] for row in search.BASE]), "a wrong base is accepted")
    matrix = search.BASE
    for step in range(5):
        m, n = len(matrix), len(matrix[0])
        rows = [sum(row) for row in matrix]
        good = [i for i in range(m) if abs(rows[i] - n * HALF) < HALF]
        chosen = good[: (m + 1) // 2] if change != "unbalanced" else sorted(range(m), key=lambda i: -abs(rows[i] - n * HALF))[: (m + 1) // 2]
        need(len(chosen) == (m + 1) // 2, "number of balanced rows")
        plain = [[*row, Fraction(i in chosen), Fraction(i not in chosen)] for i, row in enumerate(matrix)]
        for i in range(m):
            for j in range(n):
                need(board_defect(plain, i, j) == board_defect(matrix, i, j) + 1, "Lemma 5, old cells")
            inside = i in chosen
            first = rows[i] + Fraction(m + 1, 2) - 1 if inside else n - rows[i] + Fraction(m - 1, 2) - 1
            second = n - rows[i] + Fraction(m + 1, 2) - 1 if inside else rows[i] + Fraction(m - 1, 2) - 1
            need(board_defect(plain, i, n) == first and board_defect(plain, i, n + 1) == second, "Lemma 5, new cells")
            need(max(first, second) < (m + n) * HALF, "Lemma 5, bound")
        bigger = search.two_more_columns(matrix)
        need(search.has_property(bigger) and len(bigger[0]) == n + 2, "Lemma 5, property")
        matrix = search.transpose(bigger) if step % 2 else bigger
        need(search.has_property(matrix), "transpose")


SECTIONS = {"section 1": (section_1, ["lemma 1", "key"]), "section 2": (section_2, ["unbalanced"])}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {str(error)[:80]}")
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
