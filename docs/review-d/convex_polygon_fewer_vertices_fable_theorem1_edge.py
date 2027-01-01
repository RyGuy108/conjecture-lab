"""CV1 program 8: Theorem 1 at the edge of its range, on the most dangerous polygons known (one defect), exactly.

For pairs (n, k) with n the least whole number >= 24k/7, the extra pairs N_k of section 4, and a few larger ones, the least loss over
all sets of exactly k vertices is computed with the dynamic programme of program 5 (whole numbers) and compared with k eps(n) A:
  "holds"    least loss <= k eps_low(n) A   (a hull of n - k vertices with area >= A (1 - k eps(n)) exists)
  "violated" least loss >  k eps_high(n) A  (would refute Theorem 1)
Polygons (built in floating point, rounded to whole numbers, then everything exact): the one-defect shapes of section 7 with the three
defects of its table and with random defects, a regular (n-1)-gon with a corner cut off, random points of a circle.
Then, for k = 30 and the defect of the 89-gon: the verdict for n = 85..104 (where does this polygon stop being a counterexample?).
"""

from __future__ import annotations

import math
import random
import sys
from fractions import Fraction as F

from convex_polygon_fewer_vertices_fable_common import area2, eps_bounds, strictly_convex_ccw
from convex_polygon_fewer_vertices_fable_polygons import defect_polygon, least_loss_exact_k

random.seed(99)
FAIL = []
TABLE = [
    (6, 4.793, [(1.416, 1.0411), (0.8266, 0.4562), (0.381, 0.1219)]),
    (4, 2.79, [(0.82, 0.39), (0.38, 0.05)]),
    (6, 4.7765, [(1.4111, 1.0326), (0.8373, 0.4645), (0.3727, 0.1205)]),
    (4, 2.76, [(0.84, 0.40), (0.36, 0.04)]),
]


def check(cond: bool, what: str) -> None:
    if not cond:
        FAIL.append(what)
        print("FAIL:", what)


def verdict(pts, k: int):
    n = len(pts)
    A2 = area2(pts)
    val, _ = least_loss_exact_k(pts, k)
    lo, hi = eps_bounds(n)
    ratio = F(val, A2) / (k * hi)
    if val <= k * lo * A2:
        return "holds", ratio
    if val > k * hi * A2:
        return "violated", ratio
    return "undecided", ratio


def random_defect(d_half: int):
    """A symmetric defect with 2 d_half points: G and (X, Y), Y below the parabola X^2/2 shifted so that the chain can be convex."""
    d = 2 * d_half
    G = random.uniform(1.0, d + 0.9)
    g = G / 2
    xs = sorted(random.uniform(0.05, g * 0.98) for _ in range(d_half))
    half = [(x, x * x / 2 - random.uniform(0.0, 1.0) * (g * g - x * x) / 2 * random.uniform(0, 1)) for x in xs]
    return d, G, half


def polygons_for(n: int, k: int):
    out = []
    for d, G, half in TABLE:
        if n >= 2 * d + 3:
            out.append(("table defect d=%d G=%g" % (d, G), defect_polygon(n, d, G, half)))
    tries = 0
    while len(out) < 10 and tries < 400:
        tries += 1
        d, G, half = random_defect(random.choice([1, 2, 3]))
        if n < 2 * d + 3:
            continue
        out.append(("random defect d=%d G=%.3f" % (d, G), defect_polygon(n, d, G, half)))
    m = n - 1
    reg = [(math.cos(2 * math.pi * i / m), math.sin(2 * math.pi * i / m)) for i in range(m)]
    for t in (1e-1, 1e-3):
        v, u, w = reg[0], reg[-1], reg[1]
        pts = [(v[0] + t * (u[0] - v[0]), v[1] + t * (u[1] - v[1])), (v[0] + t * (w[0] - v[0]), v[1] + t * (w[1] - v[1]))] + reg[1:]
        out.append((f"regular {m}-gon, corner cut {t}", [(round(1e10 * x), round(1e10 * y)) for x, y in pts]))
    ang = sorted(random.uniform(0, 2 * math.pi) for _ in range(n))
    out.append(("random on a circle", [(round(1e10 * math.cos(a)), round(1e10 * math.sin(a))) for a in ang]))
    return [(name, p) for name, p in out if strictly_convex_ccw(p)]


def main() -> None:
    N = [4, 6, 10, 13, 17, 20, 24, 27, 30, 34, 37, 41]
    pairs = []
    for k in range(2, 17):
        n_first = -((-24 * k) // 7)
        pairs.append((n_first, k))
        if k <= 12 and N[k - 1] < n_first:
            pairs.append((N[k - 1], k))
    pairs += [(72, 21), (103, 30), (96, 28)]
    total = 0
    least = None
    for n, k in sorted(set(pairs)):
        assert 24 * k <= 7 * n or (k <= 12 and n >= N[k - 1])
        for name, pts in polygons_for(n, k):
            res, ratio = verdict(pts, k)
            total += 1
            check(res == "holds", f"Theorem 1 at ({n}, {k}) on '{name}': {res}, least loss/(k eps A) = {float(ratio):.9f}")
            if least is None or ratio > least[0]:
                least = (ratio, n, k, name)
    print(f"exact: Theorem 1 holds on {total} polygons (one-defect shapes, cut corners, random) for {len(set(pairs))} pairs at the edge of the range, 6 <= n <= 103")
    print(f"  closest to a violation: least loss/(k eps_high A) = {float(least[0]):.8f} at (n, k) = ({least[1]}, {least[2]}) on '{least[3]}' (1 or more would be a violation)")
    print("  the defect of the 89-gon (d = 4, G = 2.79), k = 30, n = 85..104 (Theorem 1 claims n >= 103; Theorem 2 (b) claims n = 89):")
    line = []
    for n in range(85, 105):
        pts = defect_polygon(n, 4, 2.79, [(0.82, 0.39), (0.38, 0.05)])
        if not strictly_convex_ccw(pts):
            line.append(f"{n}: not convex")
            continue
        res, ratio = verdict(pts, 30)
        line.append(f"{n}: {float(ratio):.5f}")
        if n >= 103:
            check(res == "holds", f"Theorem 1 at ({n}, 30)")
        if n == 89:
            check(res == "violated", "the 89-gon")
    print("    " + ", ".join(line))


if __name__ == "__main__":
    main()
    print("FAIL" if FAIL else "OK")
    sys.exit(1 if FAIL else 0)
