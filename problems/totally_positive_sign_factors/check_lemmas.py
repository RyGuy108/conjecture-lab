"""Test the statements of PROOF.md with fractions.

Run from the repo root: uv run python problems/totally_positive_sign_factors/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.totally_positive_sign_factors.search import (
    Matrix,
    diagonal,
    factors,
    inverse,
    is_tp,
    minors,
    times,
)


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def sign_matrix(n: int) -> Matrix:
    return diagonal([(-1) ** i for i in range(n)])


def random_tp(n: int, rng: random.Random) -> Matrix:
    """A product of bidiagonal matrices with entries >= 0; invertible."""
    out = diagonal([rng.randint(1, 4) for _ in range(n)])
    for _ in range(rng.randint(0, 2 * n)):
        i, step = rng.randrange(n - 1), diagonal([1] * n)
        if rng.random() < 0.5:
            step[i + 1][i] = Fraction(rng.randint(0, 5))
        else:
            step[i][i + 1] = Fraction(rng.randint(0, 5))
        out = times(out, step)
    return out


def section_three(change: str = "") -> None:
    """The construction of section 2 on matrices of every rank, signed permutations among them."""
    rng = random.Random(4)
    ranks = set()
    for n, number in ((2, 120), (3, 120), (4, 40), (5, 4)):
        for _ in range(number):
            r, kind = rng.randint(1, n), rng.random()
            if kind < 0.4:
                left = [[Fraction(rng.randint(-3, 3)) for _ in range(r)] for _ in range(n)]
                a = times(left, [[Fraction(rng.randint(-3, 3)) for _ in range(n)] for _ in range(r)])
            elif kind < 0.7:
                p = rng.sample(range(n), n)
                a = [[Fraction(rng.choice((-1, 1)) if p[i] == j and i < r else 0) for j in range(n)] for i in range(n)]
            else:
                a = [[Fraction(rng.randint(-9, 9) if rng.random() < 0.5 else 0) for _ in range(n)] for _ in range(n)]
            if not any(x for row in a for x in row):
                continue
            p1, p2, p3, e = factors(a)
            s = sign_matrix(n)
            need(is_tp(p1) and is_tp(p2) and is_tp(p3), "the three matrices are TP")
            need(times(s, p1, s, p2, *([s] if change != "without the last S" else []), p3, diagonal(e)) == a, "the product is A")
            every = tuple(range(n))
            ranks.add((n, n if minors(a)(every, every) else 0))
    need(len(ranks) == 8, "singular and invertible matrices of each order occur")


def section_facts(change: str = "") -> None:
    """Facts (ii) and (v), and inequality (1) in the proof of Lemma 2."""
    rng = random.Random(5)
    for _ in range(300):
        n = rng.randint(2, 4)
        m = random_tp(n, rng)
        s = sign_matrix(n)
        need(is_tp(m), "the example is TP")
        need(is_tp(times(s, inverse(m), s) if change != "inverse without signs" else inverse(m)), "(ii)")
        need(all(minors(m)(a, a) > 0 for k in range(1, n + 1) for a in combinations(range(n), k)), "(v)")
        a = [[Fraction(rng.randint(-1, 1)) for _ in range(n)] for _ in range(n)]
        minor = minors(a)
        pivots: tuple[int, ...] = ()
        for j in range(n):
            if any(minor(rows, (*pivots, j)) for rows in combinations(range(n), len(pivots) + 1)):
                pivots += (j,)
        for k in range(1, len(pivots) + 1):
            for columns in combinations(range(n), k):
                if columns != pivots[:k] and any(minor(rows, columns) for rows in combinations(range(n), k)):
                    need(sum(columns) > sum(pivots[:k]), "(1)")


def section_two(change: str = "") -> None:
    """Section 3: B^-1 D1 A D3 = D2 C has no solution with B and C TP, for random B and all signs."""
    rng = random.Random(6)
    for _ in range(300):
        n = rng.randint(2, 4)
        a = diagonal([1] * n)
        if change != "identity":
            a[0], a[1] = a[1], a[0]
        b = random_tp(n, rng)
        back, s = inverse(b), sign_matrix(n)
        need(is_tp(times(s, back, s)), "B' is TP")
        for d1, d3 in product(product((1, -1), repeat=n), repeat=2):
            signed = times(back, diagonal(list(d1)), a, diagonal(list(d3)))
            one_sign = all(min(row) >= 0 or max(row) <= 0 for row in signed)
            need(not (one_sign and is_tp([[abs(x) for x in row] for row in signed])), "two factors")


SECTIONS = {"three": (section_three, ["without the last S"]), "facts": (section_facts, ["inverse without signs"]), "two": (section_two, ["identity"])}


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
