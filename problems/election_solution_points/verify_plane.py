"""Independently re-check bounds for the epsilon radius of five voters in the plane, an example from the literature.

Run from the repo root:
    uv run python problems/election_solution_points/verify_plane.py            # plane_example.json
    uv run python problems/election_solution_points/verify_plane.py PATH       # another record, e.g. a control

For majority rule with five voters, eps(x) is the least e >= 0 such that for every y at least three voters v have |v - x| <= |v - y| + e.
All coordinates and bounds are whole numbers in units of 1/"unit". This script checks, in whole numbers, that
  1. for each entry x, y, b of "lower" at least three voters have |v - x| - |v - y| >= b; then no e < b is large enough, so eps(x) >= b;
  2. for each entry x, b of "upper" every three of the voters include two, v and w, with |v - x| + |w - x| - |v - w| <= 2 b. For every y the two gains
     |v - x| - |v - y| and |w - x| - |w - y| have a sum of at most this number, so one of them is at most b, and no three voters gain more than b
     each. So eps(x) <= b;
  3. the last x of "lower" is the midpoint of the two x of "upper", and its bound is more than the mean of their bounds, so eps is not convex.
Square roots are enclosed between whole numbers with twenty further digits. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from math import isqrt
from pathlib import Path

RECORDED = Path(__file__).with_name("plane_example.json")
VOTERS = 5
MAJORITY = 3
BIGGEST = 10**6
FINE = 10**20
Point = tuple[int, int]


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object, low: int = -BIGGEST) -> int:
    need(type(x) is int and low <= x <= BIGGEST, "a whole number of moderate size is needed")
    return x


def point(x: object) -> Point:
    need(type(x) is list and len(x) == 2, "a point needs two coordinates")
    return whole(x[0]), whole(x[1])


def table(x: object, keys: set[str], count: int) -> list[dict[str, object]]:
    need(type(x) is list and len(x) == count, f"a list of {count} entries is needed")
    need(all(type(row) is dict and set(row) == keys for row in x), "wrong keys in an entry")
    return x


def apart(v: Point, w: Point) -> tuple[int, int]:
    """Two whole numbers with low <= FINE |v - w| <= high."""
    square = ((v[0] - w[0]) ** 2 + (v[1] - w[1]) ** 2) * FINE * FINE
    low = isqrt(square)
    return low, low + (low * low < square)


def decimal(t: int, unit: int) -> str:
    """The fraction t/unit as a decimal number, for a unit that is a power of ten."""
    digits = len(str(unit)) - 1
    whole_part, rest = divmod(abs(t), unit)
    tail = str(rest).zfill(digits).rstrip("0") if digits else ""
    return ("-" if t < 0 else "") + str(whole_part) + ("." + tail if tail else "")


def check(record: object) -> str:
    need(type(record) is dict and set(record) == {"unit", "voters", "lower", "upper"}, "wrong keys")
    unit = whole(record["unit"], 1)
    need(str(unit) == "1" + "0" * (len(str(unit)) - 1), "the unit must be a power of ten")
    need(type(record["voters"]) is list and len(record["voters"]) == VOTERS, f"{VOTERS} voters are needed")
    voters = [point(v) for v in record["voters"]]
    lower = [(point(r["x"]), point(r["y"]), whole(r["bound"], 1)) for r in table(record["lower"], {"x", "y", "bound"}, 4)]
    upper = [(point(r["x"]), whole(r["bound"], 1)) for r in table(record["upper"], {"x", "bound"}, 2)]
    for x, y, b in lower:
        need(sum(apart(v, x)[0] - apart(v, y)[1] >= b * FINE for v in voters) >= MAJORITY, "fewer than three voters gain so much")
    for x, b in upper:
        for three in combinations(voters, MAJORITY):
            pairs = [apart(v, x)[1] + apart(w, x)[1] - apart(v, w)[0] for v, w in combinations(three, 2)]
            need(min(pairs) <= 2 * b * FINE, "three voters may all gain more than the upper bound")
    (p, b), (q, c) = upper
    middle, _, a = lower[-1]
    need(p != q and (p[0] + q[0], p[1] + q[1]) == (2 * middle[0], 2 * middle[1]), "the last point is not the midpoint of the two")
    need(2 * a > b + c, "the bounds do not contradict convexity")

    def at(x: Point) -> str:
        return f"({decimal(x[0], unit)}, {decimal(x[1], unit)})"

    return (
        f"for majority rule with the five voters {', '.join(at(v) for v in voters)} the epsilon radius is at least "
        + ", ".join(f"{decimal(b, unit)} at {at(x)}" for x, _, b in lower)
        + ", and at most "
        + " and ".join(f"{decimal(b, unit)} at {at(x)}" for x, b in upper)
        + ", so it is not convex"
    )


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        statement = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: {statement}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
