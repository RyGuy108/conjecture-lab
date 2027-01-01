"""Write the records for verify.py and verify_chain.py.

result.json: the numbers s_n for n = 3 to 14 to 8 decimals, and matrices A for which t slightly above 2 + s_n fails.
chain.json: for n = 15 to 99 a number slightly below r_n, where 2 + s_n = 2 cosh(pi / r_n), and the two parameters for all larger n.
Both use that the matrix M_n(t) of PROOF.md, section 3, is positive definite exactly for t < 2 + s_n. They do not count alternating sign matrices.

Run from the repo root:
    uv run python problems/kwong_definite_solutions/search.py [RESULT] [CHAIN]
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

import mpmath as mp

DIGITS = 10**8
LAST = 14
WITNESSES = {3: "8.001", 4: "4.001", 5: "3.0206", 6: "2.6213", 7: "2.4178", 8: "2.2998"}
GRID = 10**4
FROM = 100
RATIO = [21, 25]


def positive_definite(c: mp.mpf | Fraction, n: int) -> bool:
    """Whether M_n(2c) is positive definite: its orthogonal polynomials have positive squares. Works for fractions and for mpmath numbers."""
    one = c - c + 1
    f = [one / (1 + c)]
    for m in range(1, n):
        f.append(-f[0] * sum(comb(2 * m, 2 * j) * f[m - j] for j in range(1, m + 1)))
    moment = [(-1) ** m * x for m, x in enumerate(f)]
    old, now, before = [], [one], one
    for k in range(n):
        # A polynomial of degree k has only the powers k, k - 2, ...; now[i] belongs to the power k - 2i.
        size = sum(x * moment[k - i] for i, x in enumerate(now))
        if size <= 0:
            return False
        later = now + [0 * one] * (k % 2)
        if k:
            for i, x in enumerate(old):
                later[i + 1] -= x * size / before
        old, now, before = now, later, size
    return True


def first_zero(n: int, high: int) -> int:
    """The least whole m for which M_n(2 + m / DIGITS) is not positive definite."""
    low = 0
    while high - low > 1:
        middle = (low + high) // 2
        if positive_definite(1 + Fraction(middle, 2 * DIGITS), n):
            low = middle
        else:
            high = middle
    return high


def radius(n: int) -> int:
    """A whole number m with m / GRID < r_n, close to r_n for n <= 40."""
    with mp.workdps(40 + 5 * n):

        def below(m: int) -> bool:
            return not positive_definite(mp.cosh(mp.pi * GRID / m), n)

        if n > 40:
            m = int((n - 1.9 * n ** (1 / 3)) * GRID)
            assert below(m)
            return m
        low, high = GRID * n // 2, GRID * n
        while high - low > 1:
            middle = (low + high) // 2
            if below(middle):
                low = middle
            else:
                high = middle
        return low - 1


def determinant(m: list[list[Fraction]]) -> Fraction:
    n, det, m = len(m), Fraction(1), [list(row) for row in m]
    for k in range(n):
        if m[k][k] == 0:
            return Fraction(0)
        det *= m[k][k]
        for i in range(k + 1, n):
            factor = m[i][k] / m[k][k]
            m[i] = [x - factor * y for x, y in zip(m[i], m[k], strict=True)]
    return det


def nodes(n: int, t: Fraction) -> list[int]:
    """Whole numbers a_i in arithmetic progression, nearly equal, for which det[1/(a_i^2 + a_j^2 + t a_i a_j)] < 0."""
    base = n
    while True:
        a = [base + i for i in range(n)]
        if determinant([[1 / (x * x + y * y + t * x * y) for y in a] for x in a]) < 0:
            return a
        base += max(1, base // 4)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    result = Path(args[0]) if args else Path(__file__).with_name("result.json")
    chain = Path(args[1]) if len(args) > 1 else Path(__file__).with_name("chain.json")
    zeros: list[list[int]] = []
    below = 7 * DIGITS
    for n in range(3, LAST + 1):
        below = first_zero(n, below)
        zeros.append([n, below])
    failing = [{"a": nodes(n, Fraction(t)), "t": t} for n, t in WITNESSES.items()]
    lines = ['{"digits": 8,', f' "zeros": {json.dumps(zeros)},', ' "failing": [', ",\n".join("  " + json.dumps(x) for x in failing), " ]}"]
    result.write_text("\n".join(lines) + "\n")
    radii = [[n, radius(n)] for n in range(LAST + 1, FROM)]
    rows = [", ".join(json.dumps(x) for x in radii[i : i + 8]) for i in range(0, len(radii), 8)]
    chain.write_text('{"digits": 4,\n "radii": [\n  ' + ",\n  ".join(rows) + f'],\n "uniform": {{"from": {FROM}, "ratio": {RATIO}}}}}\n')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
