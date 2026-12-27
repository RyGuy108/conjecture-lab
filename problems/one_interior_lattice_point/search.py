"""Find the largest equilateral triangle with exactly one interior lattice point, and write result.json.

Run from the repo root: uv run python problems/one_interior_lattice_point/search.py [PATH]

An equilateral triangle that cannot be enlarged has a lattice point on each side. For the normals u_0, u_1, u_2 at the angles v, v + 120,
v + 240 degrees and points p_i on the sides its altitude is the sum of u_i . p_i. The program goes through all triples of lattice points near 0 on a grid
of directions v, keeps the triangles in which 0 is the only interior lattice point, and turns the best one to its best direction. It uses floating point:
it proposes the triangle, and verify.py checks it with integers. The recorded triangle is the best one, shrunk by the factor 1 - 10^-6
about its centre and rounded to integer corners over UNIT. The constants of the box check are the ones PROOF.md uses.
"""

from __future__ import annotations

import json
import math
import sys
from itertools import product
from pathlib import Path

UNIT = 10**9
SHRINK = 1 - 1e-6
NEAR = [p for p in product(range(-2, 3), repeat=2) if p != (0, 0) and p[0] ** 2 + p[1] ** 2 <= 5]
WIDER = [p for p in product(range(-4, 5), repeat=2) if p != (0, 0)]
Point = tuple[float, float]
Triple = tuple[tuple[int, int], tuple[int, int], tuple[int, int]]


def normals(v: float) -> list[Point]:
    return [(math.cos(v + 2 * math.pi * i / 3), math.sin(v + 2 * math.pi * i / 3)) for i in range(3)]


def altitude(v: float, points: Triple) -> float:
    return sum(u[0] * p[0] + u[1] * p[1] for u, p in zip(normals(v), points, strict=True))


def admissible(v: float, points: Triple) -> bool:
    """0 is interior and no other lattice point is."""
    u = normals(v)
    level = [a[0] * p[0] + a[1] * p[1] for a, p in zip(u, points, strict=True)]
    if min(level) <= 0:
        return False
    return not any(all(a[0] * x + a[1] * y < h - 1e-9 for a, h in zip(u, level, strict=True)) for x, y in WIDER)


def best() -> tuple[float, float, Triple]:
    steps = 60
    top = (0.0, 0.0, ((0, 0), (0, 0), (0, 0)))
    for k in range(steps + 1):
        v = math.pi / 6 * k / steps
        for points in product(NEAR, repeat=3):
            value = altitude(v, points)
            if value > top[0] and value < 3 and admissible(v, points):
                top = (value, v, points)
    # the altitude is a sine wave in v, x cos v + y sin v: go to its top
    _, v, points = top
    x, y = altitude(0.0, points), altitude(math.pi / 2, points)
    v = math.atan2(y, x)
    if not admissible(v, points):
        raise RuntimeError("the best direction for these three points is not admissible")
    return altitude(v, points), v, points


def corners(v: float, points: Triple) -> list[list[int]]:
    u = normals(v)
    level = [a[0] * p[0] + a[1] * p[1] for a, p in zip(u, points, strict=True)]
    out = []
    for i in range(3):
        (a, b), (c, d) = u[(i + 1) % 3], u[(i + 2) % 3]
        g, h = level[(i + 1) % 3], level[(i + 2) % 3]
        det = a * d - b * c
        out.append(((g * d - b * h) / det, (a * h - g * c) / det))
    cx, cy = sum(p[0] for p in out) / 3, sum(p[1] for p in out) / 3
    return [[round((cx + SHRINK * (x - cx)) * UNIT), round((cy + SHRINK * (y - cy)) * UNIT)] for x, y in out]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else Path(__file__).with_name("result.json")
    value, v, points = best()
    print(f"altitude {value:.12f} (sqrt(4 + sqrt 3) = {math.sqrt(4 + math.sqrt(3)):.12f}) at {math.degrees(v):.6f} degrees, points {points}")
    record = {
        "unit": UNIT,
        "triangle": corners(v, points),
        "width_gap": [79805, 100000],
        "radius_gap": [42767, 100000],
        "boxes": {"tolerance": [7, 100], "disc": [199, 250], "reach": [8, 5], "weights": [[9, 10], [24, 25], [9, 25]]},
    }
    path.write_text(json.dumps(record, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
