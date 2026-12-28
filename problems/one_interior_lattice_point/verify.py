"""Re-check, with integers, the counterexample and the box check of PROOF.md.

Run from the repo root:
    uv run python problems/one_interior_lattice_point/verify.py            # result.json
    uv run python problems/one_interior_lattice_point/verify.py PATH       # another record, e.g. a control

Part 1, the counterexample. The record has a triangle with integer corners; the lattice is N Z^2, so that everything is scaled by N.
The script checks that exactly one lattice point is interior, that the angles are acute (so that the circumcircle is the smallest
enclosing circle), and that w - 2r and 2R - d are above the two recorded values, which must be above the conjectured maxima
(sqrt2/12)(5 + sqrt3) and sqrt2 (7/6 - sqrt3/2). Square roots are bounded on both sides with integer square roots.

Part 2, the box check (PROOF.md, section 3). E is the equilateral triangle with incentre z, inradius 80307/100000 and outer normals u_0, u_1, u_2 at
the angles v, v + 120, v + 240 degrees. For all v from 0 to 30 degrees and all z in [-1/2, 1/2]^2 the script shows: either some lattice
point p != 0 has |p - z| < disc, or is deeper than `tolerance` inside all three sides of E; or there are lattice points p_0, p_1, p_2 != 0, with
|p_i - z| <= reach, such that p_i is deeper than `tolerance` inside the two sides other than i, the triangle p_0 p_1 p_2 is counterclockwise with
squared sides 1, 2, 5, and the weights of PROOF.md, (6), are at most weights = [A, B, C]. Here the side A is the one whose p lies opposite the squared
side 2, B opposite 1, C opposite 5.
The set of all (v, z) is cut into boxes, and a box that is not settled is halved. The direction is given by t = tan(v/2), which
makes cos and sin rational; sqrt3 is bounded on both sides; every rounding goes outwards. A box is settled only if the inequalities
hold with the least favourable values in it. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from functools import cache
from itertools import product
from math import isqrt
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
FINER = 10**20
W = 1 << 60  # cos and sin are integers over W
Z = 20480  # z is an integer over Z
ROOT3 = (isqrt(3 * W * W), isqrt(3 * W * W) + 1)
STRIPS = 60
T_END = (67, 250)  # tan 15 degrees = 2 - sqrt3 < 67/250
DEEPEST = 12  # halvings of a direction strip
RHO = (80307, 100000)

Interval = tuple[int, int]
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


def fraction(x: object, name: str) -> Point:
    need(type(x) is list and len(x) == 2 and all(type(y) is int for y in x), f"{name} must be [p, q] with integers")
    p, q = x
    need(0 < p <= 10**12 and 0 < q <= 10**12, f"{name} is out of range")
    return p, q


def at_most(a: Point, b: Point) -> bool:
    return a[0] * b[1] <= b[0] * a[1]


# Part 1


def root(square: int) -> Interval:
    """sqrt(square) between two integers over FINER."""
    low = isqrt(square * FINER * FINER)
    return low, low + 1


def check_triangle(unit: object, corners: object, width: Point, radius: Point) -> None:
    need(type(unit) is int and 1 <= unit <= 10**30, "unit must be a positive integer")
    need(type(corners) is list and len(corners) == 3, "triangle must have three corners")
    need(all(type(p) is list and len(p) == 2 and all(type(x) is int for x in p) for p in corners), "corners are pairs of integers")
    need(all(abs(x) <= 10 * unit for p in corners for x in p), "corner too far away")
    (ax, ay), (bx, by), (cx, cy) = corners
    area2 = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    need(area2 > 0, "corners must be in counterclockwise order")
    inside = 0
    for x, y in product(range(-10, 11), repeat=2):
        px, py = x * unit, y * unit
        if all((qx - rx) * (py - ry) - (qy - ry) * (px - rx) > 0 for (rx, ry), (qx, qy) in zip(corners, [*corners[1:], corners[0]], strict=True)):
            inside += 1
    need(inside == 1, f"{inside} interior lattice points")
    squares = sorted([(bx - cx) ** 2 + (by - cy) ** 2, (cx - ax) ** 2 + (cy - ay) ** 2, (ax - bx) ** 2 + (ay - by) ** 2])
    need(squares[0] + squares[1] > squares[2], "not acute")
    sides = [root(s) for s in squares]
    low, high = sum(s[0] for s in sides), sum(s[1] for s in sides)
    longest = sides[2][1]
    # w = area2/longest side and r = area2/perimeter: w - 2r >= area2 FINER (1/longest - 2/low) > unit * width
    need(area2 * FINER * (low - 2 * longest) * width[1] > unit * width[0] * longest * low, "w - 2r is not above the recorded value")
    # 2R = abc/area2: 2R - d >= a b c/(area2 FINER^3) - longest/FINER > unit * radius
    abc = sides[0][0] * sides[1][0] * sides[2][0]
    need((abc - longest * area2 * FINER**2) * radius[1] > unit * radius[0] * area2 * FINER**3, "2R - d is not above the recorded value")
    need(high >= low, "rounding")


def above_conjecture(width: Point, radius: Point) -> None:
    root2, root3 = (isqrt(2 * W * W), isqrt(2 * W * W) + 1), ROOT3
    # width > sqrt2 (5 + sqrt3)/12
    need(width[0] * 12 * W * W > width[1] * root2[1] * (5 * W + root3[1]), "not above the conjectured maximum of w - 2r")
    # radius > sqrt2 (7 - 3 sqrt3)/6
    need(radius[0] * 6 * W * W > radius[1] * root2[1] * (7 * W - 3 * root3[0]), "not above the conjectured maximum of 2R - d")


# Part 2


def direction(m: int, parts: int) -> tuple[Interval, Interval]:
    """cos v and sin v over W, rounded both ways, for tan(v/2) = (m/parts) * T_END."""
    p, q = m * T_END[0], parts * T_END[1]
    c, s, whole = (q * q - p * p) * W, 2 * p * q * W, q * q + p * p
    return (c // whole, -(-c // whole)), (s // whole, -(-s // whole))


def times(a: Interval, b: Interval) -> Interval:
    every = [x * y for x in a for y in b]
    return min(every), max(every)


def plus(a: Interval, b: Interval) -> Interval:
    return a[0] + b[0], a[1] + b[1]


def turned(c: Interval, s: Interval, i: int) -> tuple[Interval, Interval]:
    """cos and sin of v + 120 i degrees, over 2 W^2."""
    if i == 0:
        return (2 * W * c[0], 2 * W * c[1]), (2 * W * s[0], 2 * W * s[1])
    sign = 1 if i == 1 else -1
    half_c, half_s = (-W * c[1], -W * c[0]), (-W * s[1], -W * s[0])
    root_c, root_s = times(ROOT3, c), times(ROOT3, s)
    if sign == 1:
        return plus(half_c, (-root_s[1], -root_s[0])), plus(half_s, root_c)
    return plus(half_c, root_s), plus(half_s, (-root_c[1], -root_c[0]))


@cache
def normals(m: int, parts: int) -> list[tuple[Interval, Interval]]:
    """Bounds for u_0, u_1, u_2 on the strip from m to m + 1: the values at its two ends, as cos and sin are monotone there.

    The one exception: the last strip goes a little beyond v = 30 degrees, and sin(v + 240 degrees) has its least value -1 at 30 degrees.
    """
    ends = [direction(m, parts), direction(m + 1, parts)]
    out = []
    for i in range(3):
        (c1, s1), (c2, s2) = turned(*ends[0], i), turned(*ends[1], i)
        out.append(((min(c1[0], c2[0]), max(c1[1], c2[1])), (min(s1[0], s2[0]), max(s1[1], s2[1]))))
    p, q = (m + 1) * T_END[0], parts * T_END[1]
    if (2 * q - p) ** 2 <= 3 * q * q:  # p/q >= 2 - sqrt3 = tan 15 degrees: the strip reaches v = 30 degrees
        cosine, sine = out[2]
        out[2] = cosine, (-2 * W * W, sine[1])
    return out


NEAR = [(x, y) for x, y in product(range(-3, 4), repeat=2) if (x, y) != (0, 0)]


def triples() -> list[tuple[tuple[Point, Point, Point], tuple[int, int, int]]]:
    """Counterclockwise lattice triangles with squared sides 1, 2, 5 near 0, and the positions of A, B, C."""
    small = [p for p in NEAR if p[0] ** 2 + p[1] ** 2 <= 5]
    out = []
    for p, q, r in product(small, repeat=3):
        opposite = [(q[0] - r[0]) ** 2 + (q[1] - r[1]) ** 2, (r[0] - p[0]) ** 2 + (r[1] - p[1]) ** 2, (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2]
        if sorted(opposite) == [1, 2, 5] and (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]) > 0:
            out.append(((p, q, r), (opposite.index(2), opposite.index(1), opposite.index(5))))
    return out


def check_boxes(tolerance: Point, disc: Point, reach: Point, weights: list[Point]) -> tuple[int, int, int]:
    whole = 2 * W * W * Z  # depths are integers over this
    depth_needed = -(-tolerance[0] * whole // tolerance[1])
    rho = RHO[0] * whole // RHO[1]
    # side of E = 2 sqrt3 rho, bounded on both sides, over `whole`
    side = (2 * ROOT3[0] * rho // W, 2 * ROOT3[1] * (rho + 1) // W + 1)
    lists = triples()
    cell = Z // 20
    todo = [(m, STRIPS, x * cell, y * cell, cell) for m in range(STRIPS) for x in range(-10, 10) for y in range(-10, 10)]
    boxes = far = held = 0
    while todo:
        m, parts, x, y, size = todo.pop()
        boxes += 1
        gap = {p: ((p[0] * Z - x - size, p[0] * Z - x), (p[1] * Z - y - size, p[1] * Z - y)) for p in NEAR}
        square = {p: max(a * a for a in g[0]) + max(a * a for a in g[1]) for p, g in gap.items()}
        if any(s * disc[1] ** 2 < disc[0] ** 2 * Z * Z for s in square.values()):
            far += 1
            continue
        u = normals(m, parts)
        depth = {p: [rho - plus(times(c, g[0]), times(s, g[1]))[1] for c, s in u] for p, g in gap.items()}
        if any(min(d) > depth_needed for d in depth.values()):
            far += 1
            continue
        for points, names in lists:
            if any(depth[points[i]][j] <= depth_needed for i in range(3) for j in range(3) if i != j):
                continue
            if any(square[p] * reach[1] ** 2 > reach[0] ** 2 * Z * Z for p in points):
                continue
            limit = {names[k]: weights[k] for k in range(3)}
            good = True
            for i, p in enumerate(points):
                c, s = u[i]
                # along = (u_iy, -u_ix).(p - z); the corner i+1 has weight 1/2 + along/side, the corner i+2 has 1/2 - along/side
                along = plus(times(s, gap[p][0]), times((-c[1], -c[0]), gap[p][1]))
                for j, value in ((i + 1) % 3, along[1]), ((i + 2) % 3, -along[0]):
                    a, b = limit[j]  # need 1/2 + value/side <= a/b, that is 2 b value <= (2a - b) side
                    good = good and 2 * b * value <= (2 * a - b) * side[0 if 2 * a >= b else 1]
            if good:
                held += 1
                break
        else:
            need(parts < STRIPS << DEEPEST and size > 1, "a box could not be settled")
            # the strip has width about 2 * 67/250 / parts; halve the longer edge
            if 536 * Z > 250 * parts * size:
                todo += [(2 * m, 2 * parts, x, y, size), (2 * m + 1, 2 * parts, x, y, size)]
            else:
                half = size // 2
                todo += [(m, parts, x + a * half, y + b * half, half) for a in (0, 1) for b in (0, 1)]
    return boxes, far, held


def check(record: object) -> list[str]:
    need(type(record) is dict and set(record) == {"unit", "triangle", "width_gap", "radius_gap", "boxes"}, "wrong keys")
    width, radius = fraction(record["width_gap"], "width_gap"), fraction(record["radius_gap"], "radius_gap")
    above_conjecture(width, radius)
    check_triangle(record["unit"], record["triangle"], width, radius)
    b = record["boxes"]
    need(type(b) is dict and set(b) == {"tolerance", "disc", "reach", "weights"}, "wrong keys in boxes")
    tolerance, disc, reach = (fraction(b[k], k) for k in ("tolerance", "disc", "reach"))
    need(type(b["weights"]) is list and len(b["weights"]) == 3, "weights must have three entries")
    weights = [fraction(x, "weights") for x in b["weights"]]
    # what PROOF.md uses
    need(at_most((7, 100), tolerance), "PROOF.md needs a tolerance of at least 7/100")
    need(at_most(disc, (199, 250)), "PROOF.md needs disc at most 199/250")
    need(at_most(reach, (8, 5)), "PROOF.md needs reach at most 8/5")
    need(all(at_most(x, y) for x, y in zip(weights, [(9, 10), (24, 25), (9, 25)], strict=True)), "PROOF.md needs weights at most 9/10, 24/25, 9/25")
    need(T_END[0] > 0 and (2 * T_END[1] - T_END[0]) ** 2 < 3 * T_END[1] ** 2, "the strips do not reach 30 degrees")
    boxes, far, held = check_boxes(tolerance, disc, reach, weights)
    print(f"{boxes} boxes: {far} with another interior lattice point, {held} with the three points, {boxes - far - held} cut further")
    a, bb, c = (f"{p}/{q}" for p, q in weights)
    return [
        f"there is a triangle with exactly one interior lattice point, w - 2r > {width[0]}/{width[1]} and 2R - d > {radius[0]}/{radius[1]}",
        f"for every position of E the statement of PROOF.md, Lemma 3, holds with weights at most {a}, {bb}, {c}",
    ]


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
