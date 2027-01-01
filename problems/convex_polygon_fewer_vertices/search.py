"""Write the record for verify.py: three polygons, two defects, and the ranges of two finite checks.

Run from the repo root: uv run python problems/convex_polygon_fewer_vertices/search.py [OUT]
    uv run python problems/convex_polygon_fewer_vertices/search.py --climb [STEPS]     # look for a defect with four points

The numbers in SHAPES and in SECOND_DEFECT were found by local optimisation (a sequence of linear programs, once, before this folder was made); `--climb`
is a simpler search that comes close to the first defect. Nothing here has to be right: verify.py checks the record with whole numbers.
"""

from __future__ import annotations

import json
import random
import sys
from itertools import pairwise
from pathlib import Path

from mpmath import cos, floor, mp, mpf, pi, sin

DIGITS = 10
# n, k, the number G of steps in the gap, and the points (+-X, Y) of the defect (PROOF.md, section 7)
SHAPES = [
    (77, 26, "4.793", [("1.416", "1.0411"), (".8266", ".4562"), (".381", ".1219")]),
    (89, 30, "2.79", [(".82", ".39"), (".38", ".05")]),
    (135, 45, "4.7765", [("1.4111", "1.0326"), (".8373", ".4645"), (".3727", ".1205")]),
]
# denominator, G and the points (+-X, Y) times the denominator, and a fraction below 3 delta/D (PROOF.md, section 8)
FIRST_DEFECT = (100, 276, [(84, 40), (36, 4)], (76, 25))
SECOND_DEFECT = (
    10000,
    144231,
    [
        (66824, 223586),
        (61652, 189340),
        (55064, 150823),
        (49576, 121710),
        (43713, 93967),
        (37822, 69725),
        (32066, 49349),
        (26210, 32095),
        (20394, 18396),
        (14570, 8098),
        (8742, 1234),
        (2908, -2202),
    ],
    (1549, 500),
)
FIRST_ORDERS = [4, 6, 10, 13, 17, 20, 24, 27, 30, 34, 37, 41]


def polygon(n: int, k: int, gap: str, pairs: list[tuple[str, str]]) -> dict[str, object]:
    with mp.workdps(40):
        d, g = 2 * len(pairs), mpf(gap)
        step, scale = 2 * pi / (n - d - 1 + g), mpf(10) ** DIGITS
        arc = [(cos(pi / 2 + g * step / 2 + j * step), sin(pi / 2 + g * step / 2 + j * step)) for j in range(n - d)]
        right = [(mpf(x) * step, 1 - mpf(y) * step**2) for x, y in pairs]
        points = [*arc, *right, *((-x, y) for x, y in reversed(right))]
        ear = 2 * sin(step) * (1 - cos(step)) * scale**2
        return {"n": n, "k": k, "penalty": int(floor(ear)), "vertices": [[int(floor(c * scale + mpf(1) / 2)) for c in p] for p in points]}


def defect(denominator: int, gap: int, pairs: list[tuple[int, int]], ratio: tuple[int, int]) -> dict[str, object]:
    points = [[-x, y] for x, y in pairs] + [[x, y] for x, y in reversed(pairs)]
    return {"denominator": denominator, "gap": gap, "points": points, "ratio": list(ratio)}


def threshold(gap: float, pairs: list[tuple[float, float]]) -> float:
    """3 delta/D for a defect with the points (+-X, Y), in floating point; 0 if the chain is not convex."""
    g = gap / 2
    half = [(x, y) for x, y in reversed(pairs)] + [(g, g * g / 2), (g + 1, (g + 1) ** 2 / 2)]
    chain = [(-x, y) for x, y in reversed(half)] + half

    def turn(a: int, b: int, c: int) -> float:
        (px, py), (qx, qy), (rx, ry) = chain[a], chain[b], chain[c]
        return (qx - px) * (ry - py) - (qy - py) * (rx - px)

    if any(turn(i, i + 1, i + 2) < 1e-9 for i in range(len(chain) - 2)) or any(p[0] >= q[0] for p, q in pairwise(chain)):
        return 0.0
    best = [0.0]
    for j in range(1, len(chain)):
        best.append(max(best[i] + (j - i - 1) - sum(turn(i, t, t + 1) for t in range(i + 1, j)) for i in range(j)))
    return 3 * (2 * len(pairs) + 1 - gap) / best[-1]


def climb(steps: int) -> None:
    rng = random.Random(1)
    now = [2.8, 0.9, 0.45, 0.3, 0.05]
    value, size = threshold(now[0], [(now[1], now[2]), (now[3], now[4])]), 0.1
    for _ in range(steps):
        new = [x + size * rng.gauss(0, 1) * (rng.random() < 0.5) for x in now]
        other = threshold(new[0], [(new[1], new[2]), (new[3], new[4])])
        if other > value:
            now, value, size = new, other, size * 1.5
        else:
            size = max(size * 0.97, 1e-6)
    print(f"G = {now[0]:.4f}, points (+-{now[1]:.4f}, {now[2]:.4f}), (+-{now[3]:.4f}, {now[4]:.4f}): 3 delta/D = {value:.5f}")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "--climb":
        climb(int(args[1]) if len(args) > 1 else 20000)
        return 0
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    parts = {
        "polygons": [polygon(*shape) for shape in SHAPES],
        "defects": [defect(*FIRST_DEFECT), defect(*SECOND_DEFECT)],
        "first_orders": FIRST_ORDERS,
        "outside_orders": [9, 40],
    }
    lines = ["{"]
    for key in ("polygons", "defects"):
        lines += [f' "{key}": [', ",\n".join("  " + json.dumps(entry) for entry in parts[key]), " ],"]
    lines += [f' "first_orders": {json.dumps(parts["first_orders"])},', f' "outside_orders": {json.dumps(parts["outside_orders"])}', "}"]
    out.write_text("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
