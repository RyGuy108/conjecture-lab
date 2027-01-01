"""CV1 program 3: Theorem 1 of PROOF.md on polygons with whole-number coordinates, exactly.

For every claimed pair (n, k) with n <= 14 (k = 1: n >= 4; k = 2: n >= 6; k = 3: n >= 10; k = 4: n >= 13) and many convex n-gons:
the largest area of the hull of n - k vertices (all sets of k dropped vertices, area by the shoelace formula of the kept vertices)
is compared with A (1 - k eps(n)), eps(n) enclosed between fractions.
  certified "holds":   best >= A (1 - k eps_low)
  certified "violated": best <  A (1 - k eps_high)
Families: random points on a circle (rational parametrisation) under affine maps; near-regular; clustered vertices and nearly flat
corners; points on a parabola (thin); a regular (n-1)-gon with a small corner cut off; one-defect polygons of section 7.
Also Lemma 4 / section 5: a random polygon with at most m vertices inside P never beats the best hull of m vertices of P (exact).
Last: a floating-point hill climb that tries to make the ratio smaller than the formula, with an exact check of its end point.
"""

from __future__ import annotations

import itertools
import math
import random
import sys
from fractions import Fraction as F

from convex_polygon_fewer_vertices_fable_common import area2, eps_bounds, hull, strictly_convex_ccw

random.seed(31)
FAIL = []
SCALE = 10**9


def check(cond: bool, what: str) -> None:
    if not cond:
        FAIL.append(what)
        print("FAIL:", what)


def to_int(pts):
    return [(round(x * SCALE), round(y * SCALE)) for x, y in pts]


def family(n: int, kind: str):
    """A strictly convex counterclockwise n-gon with whole-number coordinates, or None."""
    if kind == "circle":
        ang = sorted(random.uniform(0, 2 * math.pi) for _ in range(n))
        pts = [(math.cos(t), math.sin(t)) for t in ang]
    elif kind == "near_regular":
        size = random.choice([1e-2, 1e-4, 1e-6])
        pts = [(math.cos(2 * math.pi * i / n) + random.gauss(0, size), math.sin(2 * math.pi * i / n) + random.gauss(0, size)) for i in range(n)]
    elif kind == "regular_rounded":
        pts = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    elif kind == "clustered":
        centres = [random.uniform(0, 2 * math.pi) for _ in range(3)]
        ang = sorted(random.choice(centres) + random.gauss(0, 10 ** random.uniform(-5, -2)) if random.random() < 0.6 else random.uniform(0, 2 * math.pi) for _ in range(n))
        pts = [(math.cos(t), math.sin(t)) for t in ang]
    elif kind == "parabola":
        xs = sorted(random.uniform(-1, 1) ** 3 for _ in range(n))
        pts = [(x, x * x) for x in reversed(xs)]  # right to left along y = x^2 is clockwise seen from above; fixed below
        pts = pts[::-1]
    elif kind == "cut_corner":  # regular (n-1)-gon, one corner cut off
        m = n - 1
        reg = [(math.cos(2 * math.pi * i / m), math.sin(2 * math.pi * i / m)) for i in range(m)]
        t = random.choice([1e-1, 1e-2, 1e-3])
        v, u, w = reg[0], reg[-1], reg[1]
        pts = [(v[0] + t * (u[0] - v[0]), v[1] + t * (u[1] - v[1])), (v[0] + t * (w[0] - v[0]), v[1] + t * (w[1] - v[1]))] + reg[1:]
        pts = pts[:1] + pts[1:]
    elif kind == "flat_corner":  # a vertex almost on a side
        m = n - 1
        ang = sorted(random.uniform(0, 2 * math.pi) for _ in range(m))
        base = [(math.cos(t), math.sin(t)) for t in ang]
        a, b = base[0], base[1]
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        h = 10 ** random.uniform(-6, -3)
        nx, ny = b[1] - a[1], -(b[0] - a[0])
        pts = [a, (mid[0] + h * nx, mid[1] + h * ny)] + base[1:]
    else:  # defect: points on a circle with equal steps and d points in a gap, as in section 7
        d = random.choice([1, 2])
        G = random.uniform(1.0, d + 0.9)
        f = 2 * math.pi / (n - d - 1 + G)
        pts = [(math.cos(math.pi / 2 + G * f / 2 + j * f), math.sin(math.pi / 2 + G * f / 2 + j * f)) for j in range(n - d)]
        g = G / 2
        xs = sorted((random.uniform(-g, g) for _ in range(d)), reverse=True)
        extra = [(x * f, 1 - random.uniform(0.2, 0.9) * (x * x / 2 + (g * g - x * x) / 2 * random.uniform(0, 0.5)) * f * f) for x in xs]
        pts = pts + extra
    if kind != "regular_rounded" and random.random() < 0.7:
        a, b, c, d2 = 1 + random.random() * 3, random.uniform(-2, 2), random.uniform(-2, 2), 1 + random.random() * 3
        if a * d2 - b * c > 0.2:
            pts = [(a * x + b * y, c * x + d2 * y) for x, y in pts]
    ip = to_int(pts)
    if area2(ip) < 0:
        ip = ip[::-1]
    return ip if strictly_convex_ccw(ip) else None


def best_kept_area2(pts, k: int) -> int:
    """Largest twice-area of the polygon of the kept vertices over all sets of k dropped vertices (brute force, shoelace)."""
    n = len(pts)
    best = -1
    for kept in itertools.combinations(range(n), n - k):
        s = 0
        px, py = pts[kept[-1]]
        for i in kept:
            qx, qy = pts[i]
            s += px * qy - qx * py
            px, py = qx, qy
        if s > best:
            best = s
    return best


def verdict(pts, k: int) -> tuple[str, F]:
    n = len(pts)
    A2 = area2(pts)
    best = best_kept_area2(pts, k)
    lo, hi = eps_bounds(n)
    if n in (4, 6):  # eps(4) = 1/2 and eps(6) = 1/6 exactly; then equality (affinely regular polygons) is decided exactly
        exact = F(1, 2) if n == 4 else F(1, 6)
        assert lo <= exact <= hi
        lo = hi = exact
    margin = F(best, A2) - (1 - k * (lo + hi) / 2)
    if best >= A2 * (1 - k * lo):
        return "holds", margin
    if best < A2 * (1 - k * hi):
        return "violated", margin
    return "undecided", margin


def claimed_pairs(nmax: int):
    N = {1: 4, 2: 6, 3: 10, 4: 13}
    return [(n, k) for k in N for n in range(N[k], nmax + 1)]


def main_test() -> None:
    kinds = ["circle", "near_regular", "regular_rounded", "clustered", "parabola", "cut_corner", "flat_corner", "defect"]
    per = {1: 14, 2: 12, 3: 8, 4: 5}
    total = 0
    least = {}
    by_kind = dict.fromkeys(kinds, 0)
    for n, k in claimed_pairs(14):
        for kind in kinds:
            done = 0
            tries = 0
            while done < per[k] and tries < 200:
                tries += 1
                pts = family(n, kind)
                if pts is None:
                    continue
                done += 1
                total += 1
                by_kind[kind] += 1
                v, margin = verdict(pts, k)
                check(v == "holds", f"Theorem 1 at (n, k) = ({n}, {k}), family {kind}: {v}, margin {float(margin):.3e}, polygon {pts}")
                key = (n, k)
                if key not in least or margin < least[key][0]:
                    least[key] = (margin, kind)
                if kind == "regular_rounded":
                    break
    print(f"exact: Theorem 1 certified on {total} convex polygons with whole-number coordinates, all claimed (n, k) with n <= 14")
    print("  polygons per family:", ", ".join(f"{a} {b}" for a, b in by_kind.items()))
    worst = min(least.items(), key=lambda kv: kv[1][0])
    print(f"  least margin best/A - (1 - k eps(n)): {float(worst[1][0]):.3e} at (n, k) = {worst[0]} ({worst[1][1]})")
    check(worst[1][0] > -F(1, 10**8), "margin")


def not_claimed() -> None:
    """Pairs where Theorem 2 (a) says the formula fails: the cut-corner family must give certified violations."""
    for n, k in [(7, 3), (9, 4), (10, 4), (12, 5), (13, 5), (15, 6), (16, 6)]:
        assert 2 * k < n <= 3 * k - 2
        m = n - 1
        reg = [(math.cos(2 * math.pi * i / m), math.sin(2 * math.pi * i / m)) for i in range(m)]
        t = 1e-3
        v, u, w = reg[0], reg[-1], reg[1]
        pts = to_int([(v[0] + t * (u[0] - v[0]), v[1] + t * (u[1] - v[1])), (v[0] + t * (w[0] - v[0]), v[1] + t * (w[1] - v[1]))] + reg[1:])
        check(strictly_convex_ccw(pts), "cut corner polygon is convex")
        res, margin = verdict(pts, k)
        check(res == "violated", f"Theorem 2 (a) at ({n}, {k}): {res}")
        print(f"  exact: ({n}, {k}), regular {m}-gon with a corner cut: best/A - (1 - k eps(n)) = {float(margin):+.6f} ({res})")
    # pairs the proof leaves open (RESULT.md): n = 3k - 1, 3k for k = 3, 4: look, do not claim
    for n, k in [(8, 3), (9, 3), (11, 4), (12, 4)]:
        worst = None
        for kind in ["circle", "near_regular", "cut_corner", "defect", "clustered"]:
            for _ in range(6):
                pts = family(n, kind)
                if pts is None:
                    continue
                res, margin = verdict(pts, k)
                if worst is None or margin < worst[0]:
                    worst = (margin, res, kind)
        print(f"  exact, not claimed by Theorem 1: ({n}, {k}): least margin seen {float(worst[0]):+.3e} ({worst[1]}, {worst[2]})")


def lemma4_test() -> None:
    cases = 0
    for _ in range(300):
        n = random.randint(4, 9)
        pts = family(n, random.choice(["circle", "clustered", "parabola"]))
        if pts is None:
            continue
        m = random.randint(3, n)
        best = best_kept_area2(pts, n - m) if m < n else area2(pts)
        for _ in range(20):
            inner = []
            for _ in range(random.randint(3, m)):
                w = [random.randint(0, 20) ** random.choice([1, 3]) for _ in range(n)]
                if random.random() < 0.3:  # points on the boundary
                    i = random.randrange(n)
                    w = [0] * n
                    w[i], w[(i + 1) % n] = random.randint(0, 9), random.randint(1, 9)
                tot = sum(w)
                if tot == 0:
                    continue
                inner.append((F(sum(wi * p[0] for wi, p in zip(w, pts)), tot), F(sum(wi * p[1] for wi, p in zip(w, pts)), tot)))
            h = hull(inner)
            if len(h) < 3:
                continue
            check(area2(h) <= best, "a polygon with at most m vertices inside P beats the best hull of m vertices")
            cases += 1
    print(f"exact: section 5 (vertices can be moved to vertices of P): {cases} polygons inside, none larger than the best hull of vertices")


def hill_climb() -> None:
    """Float search (numpy) for a polygon below the formula, from random starts and from perturbed regular polygons; exact check of each end point."""
    import numpy as np

    rng = np.random.default_rng(5)
    for n, k, iters in [(6, 2, 12000), (7, 2, 12000), (8, 2, 8000), (10, 3, 6000), (11, 3, 6000), (13, 4, 2500), (14, 4, 2000)]:
        kept = np.array(list(itertools.combinations(range(n), n - k)))
        nxt = np.roll(kept, -1, axis=1)
        target = 1 - 4 * k / n * math.sin(math.pi / n) ** 2
        idx = np.arange(n)

        def margin_of(p):
            x, y = p[:, 0], p[:, 1]
            turns = (x - x[idx - 1]) * (y[(idx + 1) % n] - y) - (y - y[idx - 1]) * (x[(idx + 1) % n] - x)
            A2 = float(np.sum(x * y[(idx + 1) % n] - x[(idx + 1) % n] * y))
            if A2 <= 0 or turns.min() <= 1e-9 * A2:
                return None
            areas = np.sum(x[kept] * y[nxt] - x[nxt] * y[kept], axis=1)
            return float(areas.max()) / A2 - target

        lowest = None
        ends = 0
        for start in range(4):
            if start < 2:
                ang = np.sort(rng.uniform(0, 2 * math.pi, n))
                p = np.stack([2 * np.cos(ang), np.sin(ang)], axis=1)
            else:  # perturbed regular polygon
                ang = 2 * math.pi * np.arange(n) / n
                p = np.stack([np.cos(ang), np.sin(ang)], axis=1) + rng.normal(0, 0.03, (n, 2))
            cur = margin_of(p)
            if cur is None:
                continue
            step = 0.1
            for it in range(iters):
                trial = p.copy()
                if it % 3 == 0:
                    trial += rng.normal(0, step, (n, 2))
                else:
                    trial[rng.integers(n)] += rng.normal(0, step, 2)
                v = margin_of(trial)
                if v is not None and v < cur:
                    p, cur = trial, v
                elif it % 150 == 149:
                    step = max(step * 0.8, 1e-7)
            ip = to_int([(float(a), float(b)) for a, b in p])
            if strictly_convex_ccw(ip):
                ends += 1
                res, margin = verdict(ip, k)
                check(res == "holds", f"hill climb end point violates Theorem 1 at ({n}, {k}): {res} {float(margin)} {ip}")
                if lowest is None or margin < lowest:
                    lowest = margin
        print(f"  hill climb ({n}, {k}): {ends} end points, least exact margin {float(lowest):+.3e} (float search, exact check; 0 is the regular polygon)")


if __name__ == "__main__":
    main_test()
    not_claimed()
    lemma4_test()
    hill_climb()
    print("FAIL" if FAIL else "OK")
    sys.exit(1 if FAIL else 0)
