"""Write result.json: grids of rates, and vectors of rates that show that the conditions of PROOF.md cannot be weakened much.

Run from the repo root: uv run python problems/stratified_sampling_precedence/search.py [OUT]

The vectors have the form (c, t, ..., t) of PROOF.md, Theorem 2. For each c the least t is taken for which the condition
max + 2 * mean is just above 3/2, and then the least number of rates, in steps of 10, for which simple random sampling wins.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

GRIDS = [[2, 40], [3, 24], [4, 16], [5, 12], [6, 12], [7, 8], [8, 8]]
MARGIN = Fraction(1, 100)
SCALE = 1000


def advantage(high: int, low: int, n: int) -> int:
    """P(X > Y) - P(X < Y), times a positive number, for the rates high/SCALE once and low/SCALE n - 1 times."""
    m, whole = high + (n - 1) * low, n * SCALE
    one = [comb(n - 1, j) * low**j * (SCALE - low) ** (n - 1 - j) for j in range(n)]
    x = [(one[j] if j < n else 0) * (SCALE - high) + (one[j - 1] if j else 0) * high for j in range(n + 1)]
    y = [comb(n, j) * m**j * (whole - m) ** (n - j) for j in range(n + 1)]
    total, below, out = sum(y), 0, 0
    for j in range(n + 1):
        out += x[j] * (2 * below + y[j] - total)
        below += y[j]
    return out


def losing(high: int) -> list[int]:
    """[high, low, n] with max + 2 * mean < 3/2 + MARGIN and a negative advantage."""
    for n in range(10, 1000, 10):
        for low in range(1, high):
            top = Fraction(high, SCALE) + 2 * Fraction(high + (n - 1) * low, n * SCALE)
            if Fraction(3, 2) < top < Fraction(3, 2) + MARGIN and advantage(high, low, n) < 0:
                return [high, low, n]
    raise ValueError("nothing found")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    record = {
        "grids": GRIDS,
        "max_plus_mean": [1, 1],
        "max_plus_twice_mean": [3, 2],
        "margin": [MARGIN.numerator, MARGIN.denominator],
        "scale": SCALE,
        "losing": [losing(high) for high in (1000, 900, 800, 700, 600)],
    }
    out.write_text(json.dumps(record) + "\n")
    print(f"wrote {out.name}: {record['losing']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
