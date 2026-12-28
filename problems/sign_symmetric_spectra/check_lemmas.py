"""Test the statements of PROOF.md on random sign symmetric matrices.

Run from the repo root: uv run python problems/sign_symmetric_spectra/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys
from collections.abc import Iterator
from fractions import Fraction
from itertools import combinations
from math import atan2, comb, pi
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.sign_symmetric_spectra.search import BEST, FAMILY, good, minor

EDGE = 1e-7


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def sums(m: list[list[int]]) -> list[int]:
    n = len(m)
    return [sum(minor(m, a, a) for a in combinations(range(n), k)) for k in range(1, n + 1)]


def sign_symmetric(m: list[list[int]]) -> bool:
    n = len(m)
    return all(minor(m, a, b) * minor(m, b, a) >= 0 for k in range(1, n) for a, b in combinations(list(combinations(range(n), k)), 2))


def examples(n: int, number: int, rng: random.Random) -> Iterator[list[list[int]]]:
    """Random ones, and small changes of circulant ones."""
    while number:
        if rng.random() < 0.5:
            m = [[rng.randint(-9, 9) if rng.random() < 0.7 else 0 for _ in range(n)] for _ in range(n)]
        else:
            row = [rng.randint(-30, 30), rng.randint(-30, 30)] + [0] * (n - 2)
            m = [[row[(j - i) % n] + (rng.randint(-3, 3) if rng.random() < 0.2 else 0) for j in range(n)] for i in range(n)]
        if sign_symmetric(m):
            number -= 1
            yield m


def section_lemma(change: str = "") -> None:
    """The lemma, with whole numbers, and that A^2 is a Q-matrix when A is one."""
    rng = random.Random(3)
    for n, number in ((2, 500), (3, 2500), (4, 250)):
        for m in examples(n, number, rng):
            square = [[sum(m[i][h] * m[h][j] for h in range(n)) for j in range(n)] for i in range(n)]
            first, second = sums(m), sums(square)
            for k in range(1, n + 1):
                need((comb(n, k) - (change == "smaller factor")) * second[k - 1] >= first[k - 1] ** 2, "the lemma")
            need(min(first) <= 0 or min(second) > 0, "section 3")


def section_order_three(change: str = "") -> None:
    """Theorems 1 and 2."""
    rng = random.Random(5)
    seen = {1: 0, 0: 0, -1: 0}
    low = 5 / 36 if change == "smaller sector" else 1 / 6
    for m in examples(3, 12000, rng):
        values = np.linalg.eigvals(np.array(m, dtype=float))
        upper = [z for z in values if z.imag > 1e-3]
        if len(upper) != 1:
            continue
        angle = atan2(upper[0].imag, upper[0].real) / pi
        det = sums(m)[2]
        sign = (det > 0) - (det < 0)
        seen[sign] += 1
        if sign > 0:
            need(angle < low + EDGE or angle >= 2 / 3 - EDGE, "Theorem 2, r > 0")
        elif sign < 0:
            need(angle <= 1 / 3 + EDGE or angle > 5 / 6 - EDGE, "Theorem 2, r < 0")
        else:
            need(angle <= 1 / 6 + EDGE or angle >= 5 / 6 - EDGE, "Theorem 2, r = 0")
        if min(sums(m)) > 0:
            need(angle < low + EDGE, "Theorem 1")
    need(min(seen.values()) > 20, "all three cases occur")
    for a in range(2, 30):
        for b in range(1, a):
            m = [[a, -b, 0], [0, a, -b], [-b, 0, a]]
            need(good(m), "Theorem 1, the circulant matrices")
            z = max(np.linalg.eigvals(np.array(m, dtype=float)), key=lambda t: t.imag)
            need(abs(z - complex(a + b / 2, b * 3**0.5 / 2)) < 1e-9, "Theorem 1, their eigenvalues")


def section_higher(change: str = "") -> None:
    """Theorem 4 for the orders 5 and 6, and Theorem 3 on the examples."""
    for n in (4, 5, 6):
        m = [[BEST[i][j] if max(i, j) < 4 else int(i == j) for j in range(n)] for i in range(n)]
        need(good(m), "Theorem 4, the direct sum")
        angle = max(abs(np.angle(np.linalg.eigvals(np.array(m, dtype=float))))) / pi
        need(1 / 6 < angle < ((n - 1) / (2 * n) if change != "bound of order three" else 1 / 6), "Theorems 3 and 4")


def characteristic(m: list[list[int]]) -> list[int]:
    """Highest coefficient first."""
    return [1] + [(-1) ** (k + 1) * x for k, x in enumerate(sums(m))]


def section_family(change: str = "") -> None:
    """Theorem 4: the minors and the characteristic polynomial as polynomials in d and s, and the two identities modulo the cubic in t."""

    def pairs(names: str) -> set[tuple[tuple[int, ...], tuple[int, ...]]]:
        return {(tuple(int(x) - 1 for x in a), tuple(int(x) - 1 for x in b)) for a, b in (name.split("-") for name in names.split())}

    # A minor has degree at most 4 in d and in s, a product of two at most 8. Nine values of each prove the formulas.
    for d in range(9):
        for s in range(9):
            m = [[1, 0, -1, 0], [-s * d, d, 0, s], [0, -d, d, 0], [-s * d, 0, d, 1]]
            products = dict.fromkeys(pairs("12-13 24-34"), d**2 * s) | dict.fromkeys(pairs("12-23 13-23 23-24 23-34"), d**3 * s) | dict.fromkeys(pairs("12-34"), d**2 * s**2)
            products |= dict.fromkeys(pairs("123-124 123-134 124-234 134-234"), d**3 * s * (1 - s)) | dict.fromkeys(pairs("124-134"), d**2 * s * (2 - s))
            if change == "a product forgotten":
                del products[(0, 1), (2, 3)]
            for k in (1, 2, 3):
                for a, b in combinations(list(combinations(range(4), k)), 2):
                    need(minor(m, a, b) * minor(m, b, a) == products.get((a, b), 0), "Theorem 4, the products of opposite minors")
            principal = [[minor(m, a, a) for a in combinations(range(4), k)] for k in (1, 2, 3, 4)]
            need(principal == [[1, d, d, 1], [d, d, 1, d**2, d, d], [d**2 * (1 - s), d, d, d**2 * (1 - s)], [d**2 * (1 - s) ** 2]], "Theorem 4, the principal minors")
            need(characteristic(m) == [1, -2 * (1 + d), d**2 + 4 * d + 1, -2 * d * (1 + d * (1 - s)), d**2 * (1 - s) ** 2], "Theorem 4, the characteristic polynomial")

    cubic = [Fraction(x, 529) for x in ((-12 if change == "another cubic" else -11), -50, -22)]

    def times(x: list[Fraction], y: list[Fraction]) -> list[Fraction]:
        """The product modulo t^3 = -(c0 + c1 t + c2 t^2); lowest coefficient first."""
        full = [Fraction(0)] * 5
        for i, a in enumerate(x):
            for j, b in enumerate(y):
                full[i + j] += a * b
        for top in (4, 3):
            for i, c in enumerate(cubic):
                full[top - 3 + i] -= full[top] * c
        return full[:3]

    def add(*terms: tuple[int, list[Fraction]]) -> list[Fraction]:
        return [sum((c * x[i] for c, x in terms), Fraction(0)) for i in range(3)]

    one, plus = [Fraction(1), Fraction(0), Fraction(0)], [Fraction(1), Fraction(1), Fraction(0)]
    d = [Fraction(x, 28792) for x in (14137, 33221, 53429)]
    u = [Fraction(x, 57584) for x in (50525, 41617, 309465)]
    r = add((2, one), (2, d), (-2, u))
    size = times(times(u, u), plus)
    need(add((1, size), (2, times(u, r))) == add((1, times(d, d)), (4, d), (1, one)), "Theorem 4, the first identity")
    need(times(size, r) == add((2, d)), "Theorem 4, the second identity")

    t = max(z.real for z in np.roots([529, -22, -50, -11]) if abs(z.imag) < 1e-9)
    edge = float(atan2(t**0.5, 1)) / pi
    need(abs(edge - 0.18013955) < 1e-8, "the value of phi")
    at = sum(float(c) * t**i for i, c in enumerate(d))
    last = 0.0
    for s in (0.5, 0.9, 0.99, 0.999, 0.9999):
        m = np.array([[1, 0, -1, 0], [-s * at, at, 0, s], [0, -at, at, 0], [-s * at, 0, at, 1]])
        angle = max(abs(np.angle(np.linalg.eigvals(m)))) / pi
        need(last < angle < edge, "Theorem 4, the arguments grow to phi")
        last = angle
    need(edge - last < 1e-4, "Theorem 4, the limit")
    need(good(FAMILY), "Theorem 4, the example")


SECTIONS = {
    "lemma": (section_lemma, ["smaller factor"]),
    "order three": (section_order_three, ["smaller sector"]),
    "family": (section_family, ["a product forgotten", "another cubic"]),
    "higher": (section_higher, ["bound of order three"]),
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
