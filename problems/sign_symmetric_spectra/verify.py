"""Independently re-check sign symmetric P-matrices of order 4 with an eigenvalue whose argument is larger than pi/6.

Run from the repo root:
    uv run python problems/sign_symmetric_spectra/verify.py            # result.json
    uv run python problems/sign_symmetric_spectra/verify.py PATH       # another record, e.g. a control

An entry has a matrix of whole numbers, a point "near" = [x, y, d], meaning z = (x + iy)/d, and a fraction q "slope_above" with 3 q^2 > 1. The
script computes every minor by the expansion over permutations and checks that the principal ones are positive and that A[a|b] A[b|a] >= 0 for
all a, b. It takes the characteristic polynomial p from the sums of the principal minors. As p'/p is the sum of the 1/(z - root), p has a root
at distance at most r = n |p(z)/p'(z)| from z. The script checks with fractions that Im > q Re > 0 on the whole disc of radius r about z.
Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import combinations, permutations
from math import prod
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
ORDER = 4

Complex = tuple[Fraction, Fraction]


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole_list(x: object, n: int) -> bool:
    return type(x) is list and len(x) == n and all(type(y) is int for y in x)


def minor(m: list[list[int]], a: tuple[int, ...], b: tuple[int, ...]) -> int:
    total = 0
    for p in permutations(range(len(a))):
        turned = sum(x > y for x, y in combinations(p, 2))
        total += (-1) ** turned * prod(m[row][b[at]] for row, at in zip(a, p, strict=True))
    return total


def times(x: Complex, y: Complex) -> Complex:
    return x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0]


def value(coefficients: list[int], z: Complex) -> Complex:
    """Highest coefficient first."""
    out = (Fraction(0), Fraction(0))
    for c in coefficients:
        real, imaginary = times(out, z)
        out = real + c, imaginary
    return out


def check(record: object) -> list[str]:
    need(type(record) is list and 1 <= len(record) <= 20, "the record must be a non-empty list")
    out = []
    for entry in record:
        need(type(entry) is dict and set(entry) == {"matrix", "near", "slope_above"}, "wrong keys")
        m, near, slope = entry["matrix"], entry["near"], entry["slope_above"]
        need(type(m) is list and len(m) == ORDER and all(whole_list(row, ORDER) for row in m), "not a matrix of whole numbers of order 4")
        need(whole_list(near, 3) and near[2] > 0 and whole_list(slope, 2) and slope[0] > 0 and slope[1] > 0, "bad point or slope")
        need(3 * slope[0] ** 2 > slope[1] ** 2, "the slope is not larger than that of pi/6")
        polynomial = [1]
        for k in range(1, ORDER + 1):
            sets = list(combinations(range(ORDER), k))
            principal = [minor(m, a, a) for a in sets]
            need(min(principal) > 0, "a principal minor is not positive")
            need(all(minor(m, a, b) * minor(m, b, a) >= 0 for a, b in combinations(sets, 2)), "the matrix is not sign symmetric")
            polynomial.append((-1) ** k * sum(principal))
        z = (Fraction(near[0], near[2]), Fraction(near[1], near[2]))
        at = value(polynomial, z)
        slope_at = value([c * (ORDER - i) for i, c in enumerate(polynomial[:-1])], z)
        size = slope_at[0] ** 2 + slope_at[1] ** 2
        need(size > 0, "the derivative is zero at the point")
        radius_squared = Fraction(ORDER**2 * (at[0] ** 2 + at[1] ** 2), size)
        q = Fraction(slope[0], slope[1])
        # On the disc Re >= x - r and Im - q Re >= y - q x - r (1 + q^2)^(1/2).
        need(z[0] > 0 and radius_squared < z[0] ** 2, "the disc is not to the right of 0")
        distance = z[1] - q * z[0]
        need(distance > 0 and radius_squared * (1 + q**2) < distance**2, "the disc is not in the region")
        out.append(f"{m} is a sign symmetric P-matrix with an eigenvalue L for which Im L > {slope[0]}/{slope[1]} Re L > 0, so |arg L| > pi/6")
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        lines = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for line in lines:
        print(f"CLAIM: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
