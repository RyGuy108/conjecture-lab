"""Independently re-check two finite facts about sets whose gaps have rational equilibrium measure.

Run from the repo root:
    uv run python problems/rational_gap_measures/verify.py            # result.json
    uv run python problems/rational_gap_measures/verify.py PATH       # another record, e.g. a control

  1. For every N from 2 to the end of the list "exponents" the recorded k satisfies 3^-k < 1/N, and 2/N - 3^-k is not a power 3^-m with a
     whole number m >= 1. By PROOF.md, Lemma 3 (d), a set whose gaps have the positions 1/3, 1/9, 1/27, ... is therefore no inverse image of a
     set under a real polynomial of degree N.
  2. The polynomial T of degree 4 has 8 different real solutions of T = 1 or T = -1, one in each recorded interval, and they are the end points
     of four disjoint intervals that make up T^(-1)[-1, 1]. The sum of the first and the last end point differs from the sum of the second and
     the seventh, so this set has no centre of symmetry, and it is no inverse image of any set under a polynomial of degree 2.
Fractions are written [numerator, denominator] in lowest terms. All arithmetic is exact, and nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LONGEST = 5000


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object) -> bool:
    return type(x) is int


def fraction(x: object) -> Fraction:
    need(type(x) is list and len(x) == 2 and all(whole(y) for y in x) and x[1] > 0, "a fraction is a pair of whole numbers")
    out = Fraction(x[0], x[1])
    need([out.numerator, out.denominator] == x, "a fraction is not in lowest terms")
    return out


def check_exponents(exponents: object) -> int:
    need(type(exponents) is list and 1 <= len(exponents) <= LONGEST, "exponents must be a non-empty list")
    for n, k in enumerate(exponents, 2):
        need(whole(k) and 1 <= k <= 100, f"N = {n}: bad exponent")
        need(3**k > n, f"N = {n}: 3^-{k} is not below 1/N")
        mirror = Fraction(2, n) - Fraction(1, 3**k)
        # Once 3^k > N holds this cannot fail: 2/N = 3^-k + 3^-m forces k = m and N = 3^k (found by account D). It is
        # kept as a second look at the claim. A power 3^-m, m >= 1, has numerator 1 and a denominator above 1 with no prime factor but 3.
        rest = mirror.denominator
        while rest % 3 == 0:
            rest //= 3
        need(not (mirror.numerator == 1 and mirror.denominator > 1 and rest == 1), f"N = {n}: the mirror point is a power of 1/3")
    return len(exponents) + 1


def check_intervals(polynomial: object, ends: object) -> str:
    need(type(polynomial) is list and len(polynomial) == 5, "a polynomial of degree 4 is needed")
    p = [fraction(a) for a in polynomial]
    need(p[4] > 0, "the leading coefficient must be positive")

    def at(x: Fraction) -> Fraction:
        return p[0] + x * (p[1] + x * (p[2] + x * (p[3] + x * p[4])))

    need(type(ends) is list and len(ends) == 8, "8 end points are needed")
    boxes = []
    for pair in ends:
        need(type(pair) is list and len(pair) == 2, "an interval needs two ends")
        low, high = fraction(pair[0]), fraction(pair[1])
        need(low < high, "an interval is empty")
        boxes.append((low, high))
    need(all(left[1] < right[0] for left, right in zip(boxes, boxes[1:], strict=False)), "the intervals must be disjoint and in order")
    # From the left T comes down from infinity, so it takes the values 1, -1, -1, 1, 1, -1, -1, 1 in this order. Each box shows one solution,
    # and T^2 = 1 has at most 8.
    for (low, high), level, falls in zip(boxes, (1, -1, -1, 1, 1, -1, -1, 1), (True, True, False, False) * 2, strict=True):
        a, b = at(low) - level, at(high) - level
        need((a > 0 > b) if falls else (a < 0 < b), "no change of sign as described")
    outer = (boxes[0][0] + boxes[7][0], boxes[0][1] + boxes[7][1])
    inner = (boxes[1][0] + boxes[6][0], boxes[1][1] + boxes[6][1])
    need(outer[1] < inner[0] or inner[1] < outer[0], "the set may be symmetric")
    return " ".join(str(a) for a in reversed(p))


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text(), object_pairs_hook=no_repeats)
        need(type(record) is dict and set(record) == {"exponents", "polynomial", "ends"}, "wrong keys")
        last = check_exponents(record["exponents"])
        text = check_intervals(record["polynomial"], record["ends"])
    except (Refused, ValueError, OSError, RecursionError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: for every N from 2 to {last} there is k with 3^-k < 1/N for which 2/N - 3^-k is not of the form 3^-m with m >= 1")
    print(f"CLAIM: for the polynomial T with the coefficients {text} the set T^(-1)[-1, 1] consists of four disjoint real intervals and has no centre of symmetry")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
