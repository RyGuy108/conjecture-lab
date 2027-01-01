"""Independently re-check configurations of voters whose yolk has exactly half the radius of a ball that contains all voters.

Run from the repo root:
    uv run python problems/yolk_largest_radius/verify.py            # result.json
    uv run python problems/yolk_largest_radius/verify.py PATH       # another record, e.g. a control

A plane is median for n voters, n odd, if each of its closed sides holds at least n/2 voters. The yolk is a smallest ball that meets every
median plane. For each configuration, a list of whole-number points in space with repetitions, and N = "square_of_radius", this script checks in
exact arithmetic that
  1. all voters are in the ball with centre 0 and radius sqrt(N);
  2. the ball with centre 0 and radius sqrt(N)/2 meets every median plane: the convex hull of every set of (n+1)/2 voters has a point in it, and
     each closed side of a median plane contains such a set;
  3. no smaller ball does. The "directions" u_i all have the same length, and with the positive "weights" l_i the sum of the l_i u_i is 0. The plane
     x.u_i = M_i, where M_i is the median of the numbers v.u_i over the voters v, is median. A ball with centre c and radius r that meets it has
     M_i <= c.u_i + r |u_i|. The weighted sum gives r >= sum l_i M_i / sum l_i |u_i|, which must be sqrt(N)/2.
If all voters lie in one plane, the yolk in that plane, with median lines, has the same radius (PROOF.md, section 1). Nothing is imported from
this folder.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import combinations
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"voters", "square_of_radius", "directions", "weights"}
MOST = 9
BIGGEST = 10**6
Vector = tuple[int, int, int]


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object) -> int:
    need(type(x) is int and -BIGGEST <= x <= BIGGEST, "a whole number of moderate size is needed")
    return x


def vector(x: object) -> Vector:
    need(type(x) is list and len(x) == 3, "a vector needs three coordinates")
    return tuple(whole(t) for t in x)


def dot(x: Vector, y: Vector) -> int:
    return sum(s * t for s, t in zip(x, y, strict=True))


def minus(x: Vector, y: Vector) -> Vector:
    return tuple(s - t for s, t in zip(x, y, strict=True))


def cross(x: Vector, y: Vector) -> Vector:
    return (x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0])


def square_of_distance(points: list[Vector]) -> Fraction:
    """The squared distance from 0 to the convex hull. If 0 is not in the hull, the closest point is in the hull of one, two or three independent
    points and is the foot of the perpendicular from 0 on their line or plane. If 0 is in the hull, it is in the hull of at most four of the points."""
    best = Fraction(min(dot(p, p) for p in points))
    for p, q in combinations(points, 2):
        d = minus(q, p)
        length, along = dot(d, d), -dot(p, d)
        if length and 0 <= along <= length:
            best = min(best, dot(p, p) - Fraction(along * along, length))
    for p, q, r in combinations(points, 3):
        normal = cross(minus(q, p), minus(r, p))
        size = dot(normal, normal)
        if size:
            # the foot of 0 on the plane is in the triangle if the triangles that it forms with the three sides all have the orientation of p, q, r
            if all(dot(cross(x, y), normal) >= 0 for x, y in ((p, q), (q, r), (r, p))):
                best = min(best, Fraction(dot(p, normal) ** 2, size))
    for p, q, r, s in combinations(points, 4):
        sides = [dot(cross(q, r), s), -dot(cross(p, r), s), dot(cross(p, q), s), -dot(cross(p, q), r)]
        if sum(sides) and (min(sides) >= 0 or max(sides) <= 0):
            best = Fraction(0)
    return best


def check_one(entry: object) -> str:
    need(type(entry) is dict and set(entry) == KEYS, "wrong keys")
    need(all(type(entry[k]) is list for k in ("voters", "directions", "weights")), "voters, directions and weights must be lists")
    voters = [vector(v) for v in entry["voters"]]
    count, size = len(voters), whole(entry["square_of_radius"])
    need(3 <= count <= MOST and count % 2 == 1, f"an odd number of voters from 3 to {MOST} is needed")
    need(size > 0 and all(dot(v, v) <= size for v in voters), "a voter is outside the ball")
    half = (count + 1) // 2
    for chosen in combinations(voters, half):
        need(4 * square_of_distance(list(chosen)) <= size, "a majority is more than half the radius away from the centre")
    directions = [vector(u) for u in entry["directions"]]
    weights = [whole(w) for w in entry["weights"]]
    need(2 <= len(directions) == len(weights) and min(weights) > 0, "each direction needs a positive weight")
    length = dot(directions[0], directions[0])
    need(length > 0 and all(dot(u, u) == length for u in directions), "the directions do not have the same length")
    need(all(sum(w * u[i] for w, u in zip(weights, directions, strict=True)) == 0 for i in range(3)), "the weighted directions do not add up to 0")
    total = sum(w * sorted(dot(v, u) for v in voters)[half - 1] for w, u in zip(weights, directions, strict=True))
    # total / (sum of the weights times sqrt(length)) >= sqrt(size) / 2
    need(total > 0 and 4 * total * total >= size * length * sum(weights) ** 2, "the directions do not show that the radius is so large")
    flat = all(dot(cross(minus(p, voters[0]), minus(q, voters[0])), minus(r, voters[0])) == 0 for p, q, r in combinations(voters, 3))
    return f"{count} voters at {len(set(voters))} places in {'a plane' if flat else 'space'}"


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
    print("CLAIM: the yolk radius is exactly half the radius of a ball that contains all voters for examples with " + "; ".join(kinds))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
