"""CV1 program 9: small facts quoted in PROOF.md, sections 7 and 8, and one example for a wording point.

  - the three recorded polygons against the shape and the table of section 7 (built here in floating point, rounded to 10 digits);
  - the large defect: 24 points, symmetric (twelve pairs (+-X, Y)), four decimals;
  - exact: a chain with X_1 < X_2 in which EVERY turn is to the left but which is not convex (the points do not go from left to right);
    so "every turn is to the left" alone does not describe the chains of Lemma 7;
  - numbers: 1 - 2 eps(5), 1 - 2 eps(6), (7/4) sin(4 pi/7), the value for n = 5, k = 1, 672/221, 24/7.
"""

from __future__ import annotations

import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path

from convex_polygon_fewer_vertices_fable_common import cross
from convex_polygon_fewer_vertices_fable_polygons import defect_polygon

FAIL = []


def check(cond: bool, what: str) -> None:
    if not cond:
        FAIL.append(what)
        print("FAIL:", what)


def main() -> None:
    record = json.loads((Path(sys.argv[1]) if len(sys.argv) > 1 else Path("problems/convex_polygon_fewer_vertices/result.json")).read_text())
    table = {
        77: (6, 4.793, [(1.416, 1.0411), (0.8266, 0.4562), (0.381, 0.1219)]),
        89: (4, 2.79, [(0.82, 0.39), (0.38, 0.05)]),
        135: (6, 4.7765, [(1.4111, 1.0326), (0.8373, 0.4645), (0.3727, 0.1205)]),
    }
    for entry in record["polygons"]:
        n = entry["n"]
        d, G, half = table[n]
        mine = defect_polygon(n, d, G, half)
        rec = [tuple(p) for p in entry["vertices"]]
        dist = min(max(abs(rec[(i + s) % n][0] - mine[i][0]) + abs(rec[(i + s) % n][1] - mine[i][1]) for i in range(n)) for s in range(n))
        check(dist <= 2, f"recorded {n}-gon is not the shape of the table up to rounding")
        print(f"recorded {n}-gon = shape of section 7 with the table values, largest difference {dist} units of the 10th digit")
    big = record["defects"][1]
    pts = [tuple(p) for p in big["points"]]
    check(len(pts) == 24 and big["denominator"] == 10000 and all((-x, y) in pts for x, y in pts) and all(x != 0 for x, _ in pts), "large defect: twelve pairs (+-X, Y), four decimals")
    print(f"large defect: {len(pts)} points, symmetric, denominator {big['denominator']}, G = {big['gap'] / big['denominator']}")
    # the example: g = 1; chain P0, P1, X_1, X_2, P3, P4 with X_1 < X_2 but X_2 to the right of P3
    g = F(1)
    chain = [(-g - 1, (g + 1) ** 2 / 2), (-g, g * g / 2), (F(115, 100), F(1)), (F(12, 10), F(2)), (g, g * g / 2), (g + 1, (g + 1) ** 2 / 2)]
    turns = [cross(chain[i - 1], chain[i], chain[i + 1]) for i in range(1, len(chain) - 1)]
    ordered = all(chain[i][0] < chain[i + 1][0] for i in range(len(chain) - 1))
    check(all(t > 0 for t in turns) and not ordered and chain[2][0] < chain[3][0], "example: all turns left, X_1 < X_2, not left to right")
    print(f"example chain {[(float(x), float(y)) for x, y in chain]}: turns {[float(t) for t in turns]} all positive, X_1 < X_2, but X_2 > g: not a convex chain")
    eps = lambda n: 4 / n * math.sin(math.pi / n) ** 2
    check(abs(1 - 2 * eps(5) - 1 / math.sqrt(5)) < 1e-14 and abs(1 - 2 * eps(6) - 2 / 3) < 1e-14, "formula at (5, 2) and (6, 2)")
    check(abs(1 - eps(5) - (5 + math.sqrt(5)) / 10) < 1e-14 and abs(1 - eps(6) - 5 / 6) < 1e-14, "formula at (5, 1) and (6, 1) = f_5(4), f_6(5) of the source")
    check(1.706 < 7 / 4 * math.sin(4 * math.pi / 7) < 1.707 and 1.7204 < 2.5 * math.sin(2 * math.pi / 5) * (1 - eps(5)) < 1.7205, "1.706..., 1.7204...")
    check(abs(672 / 221 - 3.0407) < 1e-4 and abs(24 / 7 - 3.4285) < 1e-4 and abs(1 - 3 * eps(6) - 0.5) < 1e-14, "672/221, 24/7, formula at (6, 3) is 1/2 (source: f_6(3) = 4/9)")
    print("numbers of sections 0, 5, 6, 8 agree")


if __name__ == "__main__":
    main()
    print("FAIL" if FAIL else "OK")
    sys.exit(1 if FAIL else 0)
