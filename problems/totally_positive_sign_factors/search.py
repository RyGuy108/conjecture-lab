"""Write matrices A as products (S P1)(S P2)(S P3 E) of three totally positive sign equivalent matrices, by the steps of PROOF.md.

Run from the repo root: uv run python problems/totally_positive_sign_factors/search.py [OUT]
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import comb, gcd, lcm
from pathlib import Path

Matrix = list[list[Fraction]]
Minor = Callable[[tuple[int, ...], tuple[int, ...]], Fraction]

EXAMPLES: dict[str, list[list[int]]] = {
    "exchange of two coordinates": [[0, 1], [1, 0]],
    "minus the identity": [[-1, 0], [0, -1]],
    "rank one": [[0, 0], [-1, 1]],
    "cyclic permutation": [[0, 1, 0], [0, 0, 1], [1, 0, 0]],
    "reversal": [[0, 0, 1], [0, 1, 0], [1, 0, 0]],
    "rank two": [[1, -2, 3], [-4, 5, -6], [7, -8, 9]],
    "signs": [[0, 0, 0, -1], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0]],
    "Hadamard matrix": [[1, 1, 1, 1], [1, -1, 1, -1], [1, 1, -1, -1], [1, -1, -1, 1]],
}


def minors(m: Matrix) -> Minor:
    rows = tuple(tuple(row) for row in m)

    @cache
    def minor(a: tuple[int, ...], b: tuple[int, ...]) -> Fraction:
        if not a:
            return Fraction(1)
        return sum(((-1) ** k * rows[a[0]][c] * minor(a[1:], b[:k] + b[k + 1 :]) for k, c in enumerate(b) if rows[a[0]][c]), Fraction(0))

    return minor


def is_tp(m: Matrix) -> bool:
    n, minor = len(m), minors(m)
    return all(minor(a, b) >= 0 for k in range(1, n + 1) for a in combinations(range(n), k) for b in combinations(range(n), k))


def times(*factors: Matrix) -> Matrix:
    out = factors[0]
    for m in factors[1:]:
        columns = list(zip(*m, strict=True))
        out = [[sum((x * y for x, y in zip(row, column, strict=True)), Fraction(0)) for column in columns] for row in out]
    return out


def diagonal(values: list[Fraction] | list[int]) -> Matrix:
    return [[Fraction(x) if i == j else Fraction(0) for j in range(len(values))] for i, x in enumerate(values)]


def transposed(m: Matrix) -> Matrix:
    return [list(row) for row in zip(*m, strict=True)]


def inverse(m: Matrix) -> Matrix:
    every, minor = tuple(range(len(m))), minors(m)
    det = minor(every, every)
    return [[(-1) ** (i + j) * minor(every[:j] + every[j + 1 :], every[:i] + every[i + 1 :]) / det for j in every] for i in every]


def powers(nodes: range) -> Matrix:
    """x^j for increasing positive x: strictly totally positive."""
    return [[Fraction(x) ** j for j in range(len(nodes))] for x in nodes]


def split(low: Matrix) -> tuple[Matrix, Matrix]:
    """Lemma 1."""
    n, t = len(low), 1
    while True:
        second = [[Fraction(comb(i, j) * t ** (i - j)) if i >= j else Fraction(0) for j in range(n)] for i in range(n)]
        first = times(low, second)
        if is_tp(first):
            return first, second
        t += 1


def factors(a: Matrix) -> tuple[Matrix, Matrix, Matrix, list[int]]:
    """P1, P2, P3 and the diagonal of E, for a matrix A that is not 0."""
    n = len(a)
    every, sign, minor = tuple(range(n)), diagonal([(-1) ** i for i in range(n)]), minors(a)
    pivots: tuple[int, ...] = ()
    for j in every:
        if any(minor(rows, (*pivots, j)) for rows in combinations(every, len(pivots) + 1)):
            pivots += (j,)
    r, start = len(pivots), 1
    while True:
        x = powers(range(start, start + n))
        product = minors(times(x, a))
        if all(product(every[:k], pivots[:k]) for k in range(1, r + 1)):
            break
        start += 1
    e = [1] * n
    for k in range(1, r + 1):
        value = product(every[:k], pivots[:k])
        for j in pivots[:k]:
            value *= e[j] * (-1) ** j
        if value < 0:
            e[pivots[k - 1]] = -1
    t = 1
    while True:
        y_inverse = times(sign, diagonal([Fraction(1, t**i) for i in every]), powers(range(1, n + 1)), sign)
        z = minors(times(sign, x, a, diagonal(e), y_inverse))
        lead = [z(every[:k], every[:k]) for k in range(n + 1)]
        if min(lead[: r + 1]) > 0:
            break
        t += 1
    low = [[z((*every[:j], i), every[: j + 1]) / lead[j + 1] if j < r and i >= j else Fraction(int(i == j)) for j in every] for i in every]
    up = [[z(every[: i + 1], (*every[:i], j)) / lead[i + 1] if i < r and j >= i else Fraction(int(i == j)) for j in every] for i in every]
    middle = diagonal([lead[k + 1] / lead[k] if k < r else Fraction(0) for k in every])
    low_1, low_2 = split(low)
    up_4, up_3 = split(transposed(up))
    p1 = times(sign, inverse(x), sign, low_1)
    p2 = times(sign, inverse(low_2), sign, middle, sign, inverse(transposed(up_3)), sign)
    return p1, p2, times(transposed(up_4), inverse(y_inverse)), e


def whole(m: Matrix) -> tuple[list[list[int]], Fraction]:
    """A positive multiple of m with whole entries, and the factor."""
    d = lcm(*(x.denominator for row in m for x in row))
    out = [[int(x * d) for x in row] for row in m]
    g = gcd(*(x for row in out for x in row))
    return [[x // g for x in row] for row in out], Fraction(d, g)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    lines = []
    for a in EXAMPLES.values():
        *ps, e = factors([[Fraction(x) for x in row] for row in a])
        scaled = [whole(p) for p in ps]
        scale = scaled[0][1] * scaled[1][1] * scaled[2][1]
        lines.append("  " + json.dumps({"a": a, "p": [p for p, _ in scaled], "e": e, "scale": [scale.numerator, scale.denominator]}))
    out.write_text("[\n" + ",\n".join(lines) + "\n]\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
