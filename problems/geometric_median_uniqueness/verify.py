"""Independently re-check profiles at which the rule of PROOF.md does not choose the geometric median.

Run from the repo root:
    uv run python problems/geometric_median_uniqueness/verify.py            # result.json
    uv run python problems/geometric_median_uniqueness/verify.py PATH       # another record, e.g. a control

The rule (PROOF.md, section 1) chooses a point x if there are vectors p_i, with p_i the unit vector from x to the ideal point z_i when z_i is not x,
such that sum_i w_i p_i = 0 for w_i = 1 + eps chi a_i, a_i = sum_j (p_i.p_j)^2, chi = the product over j < k of (|p_j|^2 |p_k|^2 - (p_j.p_k)^2)^2.
Each recorded profile is a list of whole-number points z_i of the same length. This script checks in whole numbers that
  1. the z_i add up to 0. As they have the same length, the unit vectors from 0 to them add up to 0, so 0 is a geometric median; it is the only one,
     because the z_i are not on a line (two points of the same length that are on a line with 0 are parallel, see 2);
  2. no two z_i are parallel, so chi > 0 at x = 0;
  3. sum_i a_i z_i, with a_i = sum_j (z_i.z_j)^2, is the recorded vector "push" and is not 0.
At x = 0 the only possible p_i are z_i/|z_i|. By 1 the sum of the w_i p_i is a positive multiple of eps chi times "push", so it is not 0 for any
eps > 0, and the rule does not choose the geometric median 0. That the rule has the three axioms and one outcome for each profile that is not on a
line, for small eps, is proved in PROOF.md. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"voters", "push"}
BIGGEST = 10**4
Vector = list[int]


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole_numbers(x: object, count: int, most: int) -> Vector:
    need(type(x) is list and len(x) == count, "a vector has the wrong number of coordinates")
    need(all(type(t) is int and -most <= t <= most for t in x), "a coordinate is not a whole number of moderate size")
    return x


def dot(x: Vector, y: Vector) -> int:
    return sum(s * t for s, t in zip(x, y, strict=True))


def spans_a_plane(points: list[Vector]) -> bool:
    """Whether all points are in the span of the first two, which are independent: all 3 x 3 Gram determinants with them vanish."""
    u, v = points[:2]
    for w in points[2:]:
        a, b, c = dot(u, u), dot(v, v), dot(w, w)
        d, e, f = dot(u, v), dot(u, w), dot(v, w)
        if a * b * c + 2 * d * e * f - a * f * f - b * e * e - c * d * d != 0:
            return False
    return True


def check_one(entry: object) -> str:
    need(type(entry) is dict and set(entry) == KEYS, "wrong keys")
    rows = entry["voters"]
    need(type(rows) is list and 5 <= len(rows) <= 40 and type(rows[0]) is list, "5 to 40 ideal points are needed")
    dimension = len(rows[0])
    need(2 <= dimension <= 10, "the dimension must be from 2 to 10")
    points = [whole_numbers(z, dimension, BIGGEST) for z in rows]
    size = dot(points[0], points[0])
    need(size > 0 and all(dot(z, z) == size for z in points), "the ideal points do not have the same distance from 0")
    need(all(sum(z[i] for z in points) == 0 for i in range(dimension)), "the unit vectors do not add up to 0")
    need(all(dot(y, z) ** 2 != size * size for y, z in combinations(points, 2)), "two ideal points are parallel")
    total = [0] * dimension
    for y in points:
        weight = sum(dot(y, z) ** 2 for z in points)
        total = [t + weight * c for t, c in zip(total, y, strict=True)]
    need(any(total), "the weighted forces balance at the geometric median")
    need(whole_numbers(entry["push"], dimension, 10**30) == total, "the recorded weighted sum is wrong")
    return f"{len(points)} agents in {'a plane' if spans_a_plane(points) else 'dimension ' + str(dimension)}"


def check(record: object) -> list[str]:
    need(type(record) is list and 1 <= len(record) <= 50, "the record must be a non-empty list")
    return [check_one(entry) for entry in record]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rows = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    kinds = list(dict.fromkeys(rows))
    print("CLAIM: for every eps > 0 the rule of PROOF.md does not choose the geometric median 0 for examples with " + "; ".join(kinds))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
