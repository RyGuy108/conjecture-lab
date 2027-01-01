"""Write configurations of voters whose yolk has half the radius of the ball that contains them, for verify.py.

Run from the repo root: uv run python problems/yolk_largest_radius/search.py [OUT]

All voters are whole-number points in the ball with centre 0 and radius sqrt(N). Configurations in a plane are written in the plane
x + y + z = 0 of space, where an equilateral triangle with centre 0 has whole-number corners. The others follow Theorem 3 of PROOF.md: a pole e and points
y_i with |y_i| = |e| and y_i.e = -|e|^2/2 that have -e/2 in their convex hull. The directions u_0 = -e, u_i = y_i + e and their weights show that the radius is
not smaller.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import lcm
from pathlib import Path

Point = tuple[int, int, int]


def dot(x: Point, y: Point) -> int:
    return sum(s * t for s, t in zip(x, y, strict=True))


def config(voters: list[Point], pole: Point, others: list[Point], weights: list[Fraction]) -> dict[str, object]:
    """weights: a_i >= 0 with sum 1 and sum a_i y_i = -e/2; then (1/2) u_0 + sum a_i u_i = 0."""
    whole = lcm(2, *(w.denominator for w in weights))
    directions = [tuple(-t for t in pole), *(tuple(s + t for s, t in zip(y, pole, strict=True)) for y in others)]
    return {
        "voters": voters,
        "square_of_radius": dot(pole, pole),
        "directions": directions,
        "weights": [whole // 2, *(int(w * whole) for w in weights)],
    }


def cross(x: Point, y: Point) -> Point:
    return (x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0])


def inside(y: list[Point], e: Point) -> list[Fraction]:
    """The weights a_i with sum 1 and sum a_i y_i = -e/2. All y_i lie in the plane x.e = -|e|^2/2 that contains -e/2, so the areas give them."""
    d = [tuple(2 * s + t for s, t in zip(p, e, strict=True)) for p in y]  # twice the vector from -e/2 to y_i
    areas = [dot(cross(d[(i + 1) % 3], d[(i + 2) % 3]), e) for i in range(3)]
    total = sum(areas)
    return [Fraction(a, total) for a in areas]


def records() -> list[dict[str, object]]:
    a, b, c = (4, -4, 0), (0, 4, -4), (-4, 0, 4)
    half = [Fraction(1, 2)] * 2
    out = [
        config([a, b, c], c, [a, b], half),
        # five voters, one of them anywhere in the segment beyond the side a b, so at four places
        config([a, b, c, c, (3, 0, -3)], c, [a, b], half),
        config([a, b, c, c, (3, -1, -2)], c, [a, b], half),
        # seven voters in the plane: two at each corner and one anywhere; one, one and three at the corners and two beyond the side a b
        config([a, a, b, b, c, c, (1, 0, -1)], c, [a, b], half),
        config([a, b, c, c, c, (3, 0, -3), (3, -1, -2)], c, [a, b], half),
        # seven voters in space at five places: the pole three times and four points of the circle
        config([(4, 4, 0)] * 3 + [(-4, 0, 4), (-4, 0, -4), (0, -4, 4), (0, -4, -4)], (4, 4, 0), [(-4, 0, 4), (0, -4, -4)], half),
    ]
    # nine voters in space at six places
    e, y = (3, 3, 0), [(-4, 1, 1), (1, -4, 1), (-3, 0, -3)]
    out.append(config([e] * 4 + [*y, (0, -3, 3), (-4, 1, -1)], e, y, inside(y, e)))
    # five voters: two at the pole and three points of the circle, of which no two have -e/2 between them
    out.append(config([e, e, *y], e, y, inside(y, e)))
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    found = records()
    for r in found:
        print(len(r["voters"]), "voters at", len(set(r["voters"])), "places, square of the radius", r["square_of_radius"], "weights", r["weights"], "voters", r["voters"])
    out.write_text("[\n" + ",\n".join(json.dumps(r) for r in found) + "\n]\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
