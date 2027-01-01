"""Independently prove for some 2 x 2 matrices S and even p at which points S attains its norm from l_2 to l_p.

Run from the repo root:
    uv run python problems/norm_attaining_points/verify.py            # result.json
    uv run python problems/norm_attaining_points/verify.py PATH       # another record, e.g. a control

An entry has S, p and a list of "directions" z = [x, y], one of each pair z, -z. With F(z) = (Sz)_1^p + (Sz)_2^p and N(z) = x^2 + y^2 the script takes
v = F(z) / N(z)^(p/2) at the first direction and forms D = v N^(p/2) - F, a homogeneous polynomial of degree p in x and y, with fractions. It divides D
by (x b - y a)^2 for each direction [a, b]; every division must leave no rest. It then shows that the quotient Q is positive for all (x, y) != 0: Q(0, 1) > 0
and Q(1, t) > 0 for one t, and Q(1, t) has no real zero, by Sturm's theorem. So D >= 0, and D = 0 exactly at the directions.
So S attains its norm exactly at the unit vectors in these directions, two for each. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")

Poly = list[Fraction]


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def pair(x: object, message: str) -> tuple[int, int]:
    if type(x) is not list or len(x) != 2 or any(type(y) is not int or abs(y) > 1000 for y in x):
        raise Refused(message)
    return x[0], x[1]


def divide(d: Poly, a: int, b: int) -> Poly:
    """d[k] is the coefficient of x^(n-k) y^k. Division by b x - a y."""
    n = len(d) - 1
    out = []
    if b != 0:
        carry = Fraction(0)
        for k in range(n):
            carry = Fraction(d[k] + a * carry, b)
            out.append(carry)
        need(d[n] + a * carry == 0, "a division leaves a rest")
    else:
        need(d[0] == 0, "a division leaves a rest")
        out = [Fraction(-d[k + 1], a) for k in range(n)]
    return out


def real_zeros(q: Poly) -> int:
    """The number of different real zeros of a polynomial that is not 0; q[k] is the coefficient of t^k."""

    def trim(p: Poly) -> Poly:
        while p and p[-1] == 0:
            p = p[:-1]
        return p

    chain = [trim(q), trim([k * c for k, c in enumerate(q)][1:])]
    while chain[-1]:
        rest, by = list(chain[-2]), chain[-1]
        while len(rest) >= len(by):
            factor, shift = Fraction(rest[-1], by[-1]), len(rest) - len(by)
            rest = trim([c - (factor * by[k - shift] if k >= shift else 0) for k, c in enumerate(rest)][:-1])
        chain.append([-c for c in rest])
    chain.pop()

    def changes(signs: list[bool]) -> int:
        return sum(signs[i] != signs[i + 1] for i in range(len(signs) - 1))

    right = [p[-1] > 0 for p in chain]
    left = [(p[-1] > 0) == (len(p) % 2 == 1) for p in chain]
    return changes(left) - changes(right)


def check(record: object) -> str:
    need(type(record) is list and 1 <= len(record) <= 100, "the record must be a non-empty list")
    shown, seen = [], set()
    for entry in record:
        need(type(entry) is dict and set(entry) == {"s", "p", "directions"}, "wrong keys")
        p, directions = entry["p"], entry["directions"]
        need(type(p) is int and 4 <= p <= 20 and p % 2 == 0, "p must be even and larger than 2")
        need(type(entry["s"]) is list and len(entry["s"]) == 2, "bad matrix")
        rows = [pair(row, "bad matrix") for row in entry["s"]]
        need(rows[0][0] * rows[1][1] != rows[0][1] * rows[1][0], "S is not invertible")
        need((tuple(rows), p) not in seen, "a case occurs twice")
        seen.add((tuple(rows), p))
        need(type(directions) is list and len(directions) >= 1, "no directions")
        points = [pair(z, "bad direction") for z in directions]
        need(all(z != (0, 0) for z in points), "bad direction")
        need(all(a * d != b * c for i, (a, b) in enumerate(points) for c, d in points[:i]), "two directions are parallel")
        x, y = points[0]
        value = Fraction(sum((a * x + b * y) ** p for a, b in rows), (x * x + y * y) ** (p // 2))
        d = [(value * comb(p // 2, k // 2) if k % 2 == 0 else Fraction(0)) - sum(comb(p, k) * a ** (p - k) * b**k for a, b in rows) for k in range(p + 1)]
        for a, b in points:
            d = divide(divide(d, a, b), a, b)
        need(d[0] > 0 and d[-1] > 0 and (len(d) == 1 or real_zeros(d) == 0), "the quotient is not positive everywhere")
        shown.append(f"{[list(row) for row in rows]}, p = {p}: {2 * len(points)}")
    return "the numbers of unit vectors at which these matrices attain their norm from l_2 to l_p are exactly: " + "; ".join(shown)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        line = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
