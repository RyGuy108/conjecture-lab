"""Write the record for verify.py: mirror points that are not gap positions, and a set of four intervals without a centre of symmetry.

Run from the repo root: uv run python problems/rational_gap_measures/search.py [OUT]

"exponents" holds for N = 2, 3, ... the least k with 3^-k < 1/N (PROOF.md, section 3, case (a)). "polynomial" holds the coefficients, lowest
degree first, of an admissible polynomial T of degree 4, and "ends" holds rational intervals round the 8 end points of T^(-1)[-1, 1].
All fractions are written [numerator, denominator].
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

LARGEST = 2000
POLYNOMIAL = [Fraction(4, 3), Fraction(0), Fraction(-6), Fraction(-4, 3), Fraction(2)]  # T' = 4 z (z + 1) (2z - 3)
CRITICAL = [Fraction(-1), Fraction(0), Fraction(3, 2)]
WIDTH = 2**20


def value(p: list[Fraction], x: Fraction) -> Fraction:
    out = Fraction(0)
    for a in reversed(p):
        out = out * x + a
    return out


def enclose(level: int, low: Fraction, high: Fraction) -> list[list[int]]:
    """An interval of width at most 1/WIDTH in [low, high] in which T - level changes its sign once."""
    sign = value(POLYNOMIAL, low) > level
    while (high - low) * WIDTH > 1:
        middle = (low + high) / 2
        if (value(POLYNOMIAL, middle) > level) == sign:
            low = middle
        else:
            high = middle
    return [[low.numerator, low.denominator], [high.numerator, high.denominator]]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    exponents = []
    k = 1
    for n in range(2, LARGEST + 1):
        while 3**k <= n:
            k += 1
        exponents.append(k)
    cuts = [Fraction(-4), *CRITICAL, Fraction(4)]
    ends = []
    for i, (low, high) in enumerate(zip(cuts, cuts[1:], strict=False)):  # T falls, rises, falls and rises
        for level in (1, -1) if i % 2 == 0 else (-1, 1):
            ends.append(enclose(level, low, high))
    record = {"exponents": exponents, "polynomial": [[a.numerator, a.denominator] for a in POLYNOMIAL], "ends": ends}
    print(f"N from 2 to {LARGEST}; end points near {[round(a[0][0] / a[0][1], 4) for a in ends]}")
    out.write_text(json.dumps(record) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
