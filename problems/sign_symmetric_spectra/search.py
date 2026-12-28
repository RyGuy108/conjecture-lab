"""Look for sign symmetric P-matrices of order 4 with an eigenvalue of large argument, and write the best ones for verify.py.

Run from the repo root: uv run python problems/sign_symmetric_spectra/search.py [OUT]

A simple random walk on matrices of whole numbers with four zeros, started from a matrix that a longer search with floating-point numbers had found.
The third matrix comes from the family in PROOF.md, section 4.
"""

from __future__ import annotations

import json
import random
import sys
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import numpy as np

START = [[7, 0, -7, 0], [-6, 10, 0, 7], [0, -10, 9, 0], [-6, 0, 9, 8]]
BEST = [[8, 0, -10, 0], [-8, 12, 0, 10], [0, -14, 12, 0], [-7, 0, 9, 9]]
FAMILY = [[2000, 0, -2000, 0], [-2495, 2500, 0, 1996], [0, -2500, 2500, 0], [-2495, 0, 2500, 2000]]  # 2000 A(5/4, 499/500) of PROOF.md, section 4
STEPS, LARGEST = 4000, 40


def minor(m: list[list[int]], a: tuple[int, ...], b: tuple[int, ...]) -> int:
    if not a:
        return 1
    return sum((-1) ** k * m[a[0]][c] * minor(m, a[1:], b[:k] + b[k + 1 :]) for k, c in enumerate(b))


def good(m: list[list[int]]) -> bool:
    n = len(m)
    for k in range(1, n + 1):
        sets = list(combinations(range(n), k))
        if any(minor(m, a, a) <= 0 for a in sets) or any(minor(m, a, b) * minor(m, b, a) < 0 for a, b in combinations(sets, 2)):
            return False
    return True


def slope(m: list[list[int]]) -> tuple[float, complex]:
    return max((abs(z.imag) / z.real, complex(z.real, abs(z.imag))) for z in np.linalg.eigvals(np.array(m, dtype=float)))


def walk(start: list[list[int]]) -> list[list[int]]:
    rng, best = random.Random(1), start
    for _ in range(STEPS):
        m = [list(row) for row in best]
        for _ in range(rng.randint(1, 3)):
            i, j = rng.randrange(4), rng.randrange(4)
            m[i][j] = max(-LARGEST, min(LARGEST, m[i][j] + rng.choice((-2, -1, 1, 2))))
        if good(m) and slope(m)[0] > slope(best)[0]:
            best = m
    return best


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    lines = []
    for m in (START, BEST, FAMILY):
        value, z = slope(m)
        point = [round(z.real * 10**9), round(z.imag * 10**9), 10**9]
        bound = Fraction(int(value * 1000), 1000)
        lines.append("  " + json.dumps({"matrix": m, "near": point, "slope_above": [bound.numerator, bound.denominator]}))
    out.write_text("[\n" + ",\n".join(lines) + "\n]\n")
    if not args:
        best = walk(BEST)
        print(f"the walk ends at {best} with Im/Re = {slope(best)[0]:.5f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
