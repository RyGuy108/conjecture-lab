"""Test the numbered statements of PROOF.md on small cases, computed from the definitions. Not a proof.

    uv run python problems/rook_total_domination/check_lemmas.py               # some seconds
    uv run python problems/rook_total_domination/check_lemmas.py --self-test   # wrong variants must be noticed

Exact arithmetic. The first failed statement is printed and the exit code is 1.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[2]))
from problems.rook_total_domination import search  # noqa: E402

BRUTE = [(2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (2, 8), (3, 3), (3, 4), (3, 5), (4, 4)]


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


def neighbours(x: np.ndarray) -> np.ndarray:
    """Number of neighbours in the set, for every cell, from the definition"""
    n, m = x.shape
    out = np.zeros((n, m), dtype=int)
    for i in range(n):
        for j in range(m):
            out[i, j] = sum(x[i, t] for t in range(m) if t != j) + sum(x[t, j] for t in range(n) if t != i)
    return out


def values(n: int, m: int) -> list[int | None]:
    """gamma_kt for k = 0, 1, ..., n + m - 2 by a run through all sets of cells"""
    cells = n * m
    sets = np.arange(1 << cells, dtype=np.int64)
    bits = [(sets >> c) & 1 for c in range(cells)]
    size = sum(bits)
    worst = np.full(1 << cells, n + m)
    for i in range(n):
        for j in range(m):
            near = sum(bits[i * m + t] for t in range(m) if t != j) + sum(bits[t * m + j] for t in range(n) if t != i)
            worst = np.minimum(worst, near)
    return [int(size[worst >= k].min()) for k in range(n + m - 1)]


def lower_bound(change: str = "") -> None:
    for n, m in BRUTE:
        exact = values(n, m)
        for k in range(1, n + m - 1):
            need(exact[k] >= search.f(n, m, k) + (change == "f + 1"), f"Theorem A, {n} x {m}, k = {k}")
            if m >= k and 3 * m >= (2 * k + 1) * n:
                need(exact[k] == k * n == search.f(n, m, k), f"Theorem C, {n} x {m}, k = {k}")
    rng = random.Random(1)
    seen = 0
    for _ in range(4000):
        n, m = rng.randint(2, 9), rng.randint(2, 9)
        share = rng.uniform(0.15, 0.9)
        x = np.array([[int(rng.random() < share) for _ in range(m)] for _ in range(n)])
        near = neighbours(x)
        need((near == x.sum(1)[:, None] + x.sum(0)[None, :] - 2 * x).all(), "(1)")
        k = int(near.min())
        if k < 1:
            continue
        # leave out cells as long as the set stays total k-dominating: small sets test the bound best
        for i, j in rng.sample([(i, j) for i in range(n) for j in range(m)], n * m):
            if x[i, j]:
                x[i, j] = 0
                if neighbours(x).min() < k:
                    x[i, j] = 1
        rows, columns, total = x.sum(1), x.sum(0), int(x.sum())
        a = min(k, int(rows.min()))
        b = k - a
        if a == k:
            continue
        need(columns.min() >= b and total >= max(a * n, b * m), "(2) and (3)")
        r1, r2 = int((rows == a + 1).sum()), int((rows >= a + 2).sum())
        c1, c2 = int((columns == b + 1).sum()), int((columns >= b + 2).sum())
        low = [(i, j) for i in range(n) for j in range(m) if x[i, j] and rows[i] <= a + 1 and columns[j] <= b + 1]
        y = len(low)
        need(all(rows[i] == a + 1 and columns[j] == b + 1 for i, j in low), "place of the y cells")
        need(y <= min(r1 * c1, (a + 1) * r1, (b + 1) * c1), "(5)")
        need(total >= a * (n - r2) + r1 + b * (m - c2) + c1 - y, "(6)")
        p, q = total - a * n, total - b * m
        need(p >= r1 + 2 * r2 and q >= c1 + 2 * c2, "P and Q")
        need(total + a * (p // 2) + b * (q // 2) >= a * n + b * m, "(4)")
        seen += 1
    need(seen > 800, "too few sets for a test")
    for a in range(7):
        for b in range(7):
            for r1 in range(1, 16):
                for c1 in range(1, 16):
                    y = min(r1 * c1, (a + 1) * r1, (b + 1) * c1)
                    need(a * (r1 - 1) + 2 * r1 + b * (c1 - 1) + 2 * c1 - 2 * y >= (3 if change == "(8)" else 2), "(8) >= 1")


def enough(t: int, n: int, m: int, a: int, b: int) -> bool:
    """(2), (3), (4)"""
    return t >= a * n and t >= b * m and t + a * ((t - a * n) // 2) + b * ((t - b * m) // 2) >= a * n + b * m


def construction(change: str = "") -> None:
    built = 0
    for k in range(2, 7):
        for n in range(2 * k + 2, 2 * k + 7, 2):
            for m in range(n, min(3 * n, 2 * n + 4), 3):
                f = search.f(n, m, k)
                options = [search.build(n, m, k, a) for a in range(1, k)]
                if not any(options):
                    x = np.zeros((n, m), dtype=int)
                    x[:, :k] = 1  # Lemma 2
                    need(f == k * n, f"no construction for {n} x {m}, k = {k}")
                    options = [np.argwhere(x).tolist()]
                for cells in filter(None, options):
                    x = np.zeros((n, m), dtype=int)
                    for i, j in cells:
                        x[i, j] = 1
                    need(len(cells) == f and neighbours(x).min() >= k + (change == "k + 1"), f"Lemma 1, {n} x {m}, k = {k}")
                    built += 1
    need(built > 60, "too few constructions")


def large_boards(change: str = "") -> None:
    rng = random.Random(3)
    for _ in range(4000):
        k = rng.randint(2, 40)
        n = 6 * k + 12 + rng.choice([0, 0, 1, 2, 3, 7, 50, 1000]) - (4 * k + 8 if change == "small n" else 0)
        m = n + rng.choice([0, 1, 2, rng.randint(0, 2 * n), rng.randint(0, 2 * k * n)])
        real = [Fraction(a * (a + 2) * n + (k - a) * (k - a + 2) * m, k + 2) for a in range(k + 1)]
        big = n + m
        top = Fraction((k + 2) * m, big) - 1  # A
        need(top >= Fraction(k, 2), "A >= k/2")
        rounded = [search.least(n, m, a, k - a) for a in range(k + 1)] if k <= 12 else None
        for a, t in enumerate(real):
            b, e = k - a, a - top
            need(t - a * n == b * (1 - e) * big / (k + 2) and t - b * m == a * (1 + e) * big / (k + 2), "(12)")
            need(t - real[0] == (e**2 - top**2) * big / (k + 2), "(12), square")
            if rounded:
                need(enough(rounded[a], n, m, a, b) and not enough(rounded[a] - 1, n, m, a, b), "f_a")
                need(rounded[a] >= t, "Lemma 3, lower")
                need(rounded[a] < t + 2 or t < a * n or t < b * m, "Lemma 3, upper")
        if not rounded:
            continue
        f = min(rounded)
        need(k * n == rounded[k], "Lemma 2")
        if 3 * m >= (2 * k + 1) * n:
            need(f == k * n, "Theorem C")
        for a in range(k):
            if rounded[a] == f:
                b, e = k - a, a - top
                need(a >= 1 and abs(e) < Fraction(2, 3), "size of e")
                r, c = (f - a * n) // 2, (f - b * m) // 2
                y = f - a * (n - r) - b * (m - c)
                need(2 * b <= r <= n and 2 * a <= c <= m and 0 <= y < k + 2 <= r * c, "conditions of Lemma 1")
    for k in range(2, 12):
        n = 10**6
        limit = Fraction(k * k + 4 * k + k % 2, 2 * (k + 2))
        need(abs(Fraction(search.f(n, n, k), n) - limit) < Fraction(3, n), "Corollary D")


SECTIONS = {
    "Theorem A": (lower_bound, ["f + 1", "(8)"]),
    "Lemmas 1 and 2": (construction, ["k + 1"]),
    "section 3": (large_boards, ["small n"]),
}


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
