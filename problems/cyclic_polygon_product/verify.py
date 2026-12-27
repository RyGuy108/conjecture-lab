"""Prove the one-variable inequalities of PROOF.md, Lemma 9 and Lemma 8(i), in rational arithmetic.

Run from the repo root:
    uv run python problems/cyclic_polygon_product/verify.py            # result.json
    uv run python problems/cyclic_polygon_product/verify.py PATH       # another record, e.g. a control

The record gives, for each of the six cases A to F, the number of equal parts into which the range of q is cut and a positive margin.
This script fixes the inequalities and their ranges itself and shows, for each part [u, v], that the left side is at least the margin on
all of [u, v]. Sines and cosines are enclosed by partial sums of their alternating series and pi by two decimals; all numbers are
Fractions, rounded outwards to multiples of 10^-15. The theorem on polygons is the written proof; this script proves the part of it
that is left to a computation. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from fractions import Fraction as F
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
PI_LOW, PI_HIGH = F(314159265, 10**8), F(314159266, 10**8)
UNIT = 10**15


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


def down(x: F) -> F:
    return F(x.numerator * UNIT // x.denominator, UNIT)


def up(x: F) -> F:
    return -down(-x)


def inverse(x: F) -> F:
    return F(x.denominator, x.numerator)


def series(x: F, first: int) -> tuple[F, F]:
    """Bounds for sin x (first = 1) or cos x (first = 0), 0 <= x <= 2: the terms fall in size from the second one on."""
    need(0 <= x <= 2, "argument outside [0, 2]")
    term, k, total = x if first else F(1), first, F(0)
    sums = []
    while k < 24:
        total += term
        sums.append(total)
        term = -term * x * x * F(1, (k + 1) * (k + 2))
        k += 2
    return down(min(sums[-2:])), up(max(sums[-2:]))


def sin(x: F) -> tuple[F, F]:
    return series(x, 1)


def cos(x: F) -> tuple[F, F]:
    return series(x, 0)


def last_term(nu: int, v: F) -> F:
    """Upper bound on [0, v], v < pi/2, of sin q (1 + ((nu-4)/2) sin^2(q/2)), which increases."""
    return sin(v)[1] * (1 + F(nu - 4, 2) * sin(v * F(1, 2))[1] ** 2)


def tan_half_low(u: F) -> F:
    return down(sin(u * F(1, 2))[0] * inverse(cos(u * F(1, 2))[1]))


def bound_l(a: F, nu: int) -> Callable[[F, F], F]:
    """(14): (a-1)(pi-q) - a^2/(nu tan(q/2)) - sin q (1 + ((nu-4)/2) sin^2(q/2)) on [u, v]"""
    return lambda u, v: (a - 1) * (PI_LOW - v) - a * a * inverse(nu * tan_half_low(u)) - last_term(nu, v)


def bound_m(n: int) -> Callable[[F, F], F]:
    """(15): 2k sin(y) - (k/2) sin(2y) - 4/(n tan(q/2)) - sin q (1 + ((n-4)/2) sin^2(q/2)), k = n-2, y = (pi-q)/k, on [u, v]"""
    k = n - 2

    def bound(u: F, v: F) -> F:
        y = (PI_LOW - v) * F(1, k)  # the first two terms increase with pi - q
        return 2 * k * sin(y)[0] - F(k, 2) * sin(2 * y)[1] - 4 * inverse(n * tan_half_low(u)) - last_term(n, v)

    return bound


def bound_small(u: F, v: F) -> F:
    """The right side of (16) on [u, v]: every subtracted term is bounded from above."""
    first = F(3, 2) * (PI_LOW - v)
    second = F(25, 4) * inverse((PI_LOW + u) * (F(1, 2) + u * u * F(1, 24)))
    third = v - v**3 * F(1, 6) + v**5 * F(1, 120)  # increases on [0, 1]
    fourth = (PI_HIGH - 3 * u) * v * v * F(1, 8)
    return first - second - third - fourth


# name, bound on a part, ends of the range: rational numbers that enclose the range of Lemma 9
CASES: list[tuple[str, Callable[[F, F], F], F, F]] = [
    ("A", bound_l(F(3), 5), F(1), F(4, 3)),
    ("B", bound_m(5), PI_LOW * F(1, 4), F(1)),
    ("C", bound_l(F(3), 6), F(7, 10), F(1)),
    ("D", bound_m(6), PI_LOW * F(1, 5), F(7, 10)),
    ("E", bound_l(F(5, 2), 7), PI_LOW * F(1, 6), F(7, 10)),
    ("F", bound_small, F(0), PI_HIGH * F(1, 6)),
]


def check(record: object) -> None:
    need(type(record) is dict and set(record) == {"cases"}, "wrong keys")
    cases = record["cases"]
    need(type(cases) is list and len(cases) == len(CASES), "there must be six cases")
    for case, (name, bound, start, end) in zip(cases, CASES):
        need(type(case) is dict and set(case) == {"case", "parts", "margin"} and case["case"] == name, f"expected case {name}")
        parts, margin = case["parts"], case["margin"]
        need(whole(parts) and 1 <= parts <= 5000, f"case {name}: parts must be an integer from 1 to 5000")
        need(type(margin) is list and len(margin) == 2 and all(whole(x) and x > 0 for x in margin), f"case {name}: bad margin")
        ends = [start + (end - start) * F(i, parts) for i in range(parts + 1)]
        for u, v in zip(ends, ends[1:]):
            need(down(bound(u, v)) >= F(margin[0], margin[1]), f"case {name}: no proof near q = {round(1000 * u)}/1000")
    # Lemma 8(i): 3 sin t - sin(2t)/2 - 2t > 0 at t = 4/3; sin(8/3) = sin(pi - 8/3)
    t = F(4, 3)
    need(3 * sin(t)[0] - sin(PI_HIGH - 2 * t)[1] * F(1, 2) - 2 * t > F(2, 100), "Lemma 8(i)")
    # Lemma 7: C = sin(2/3) satisfies C (6 + C) > 4
    c = sin(F(2, 3))[0]
    need(c * (6 + c) > 4, "Lemma 7")


CLAIM = "each of the six one-variable inequalities of Lemma 9 in PROOF.md holds on its whole range"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print("Lemma 8(i) at t = 4/3 and the constant in Lemma 7: as stated")
    print(f"CLAIM: {CLAIM}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
