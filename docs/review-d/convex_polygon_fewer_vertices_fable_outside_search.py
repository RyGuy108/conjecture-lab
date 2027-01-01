"""CV2 program 3 (floating point: evidence only): a search for a convex n-gon that beats the upper bound of Theorem 3 (a).

Nothing is imported from the repository. For a convex n-gon P and k sides to give up, let
    best(P) = the least area of a polygon bounded by the lines of n - k of the sides of P (any k sides, adjacent ones too),
    Q(P)    = (best(P)/A - 1)/(k c(n)).
Section 10 shows Q(P) <= 1 for k = 1, n >= 5 and for k >= 2, n >= 5k - 1, with Q = 1 only for affinely regular P
(the polygons of its proof are of this kind: Case 2 drops non-adjacent sides, Case 1 drops one side and repeats).
The program climbs Q by random moves of corners, from regular and from random starting polygons. A value Q > 1 + 1e-9
in the range of the theorem would be a counterexample to the proof; outside the range it is information.
It also reports Q_apart, the same with pairwise non-adjacent sides only.
"""
import math
import random
import sys
from itertools import combinations


def c(n):
    return math.tan(math.pi / n) * math.tan(2 * math.pi / n) / n


def det(a, b):
    return a[0] * b[1] - a[1] * b[0]


def convex(pts):
    n = len(pts)
    for i in range(n):
        p, q, r = pts[i - 2], pts[i - 1], pts[i]
        if (q[0] - p[0]) * (r[1] - q[1]) - (q[1] - p[1]) * (r[0] - q[0]) <= 1e-9:
            return False
    return True


def area(pts):
    return 0.5 * sum(det(pts[i - 1], pts[i]) for i in range(len(pts)))


SUBSETS = {}


def subsets(n, k):
    if (n, k) not in SUBSETS:
        out = []
        for S in combinations(range(n), k):
            kept = [i for i in range(n) if i not in S]
            apart = all((S[j] - S[j - 1]) % n not in (1, n - 1) for j in range(k)) if k > 1 else True
            out.append((kept, apart))
        SUBSETS[(n, k)] = out
    return SUBSETS[(n, k)]


def quality(pts, k):
    """(Q, Q_apart)"""
    n = len(pts)
    e = [(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]) for i in range(n)]
    A = area(pts)
    best, best_apart = float("inf"), float("inf")
    for kept, apart in subsets(n, k):
        m = len(kept)
        corners = []
        for j in range(m):
            a, b = kept[j - 1], kept[j]
            d = det(e[a], e[b])
            if d <= 1e-12:
                corners = None
                break
            t = det((pts[b][0] - pts[a][0], pts[b][1] - pts[a][1]), e[b]) / d
            corners.append((pts[a][0] + t * e[a][0], pts[a][1] + t * e[a][1]))
        if corners is None:
            continue
        v = area(corners)
        if v < best:
            best = v
        if apart and v < best_apart:
            best_apart = v
    scale = k * c(n) * A
    return (best - A) / scale, (best_apart - A) / scale


def regular(n, rng, noise):
    return [(math.cos(2 * math.pi * i / n) + rng.gauss(0, noise), math.sin(2 * math.pi * i / n) + rng.gauss(0, noise)) for i in range(n)]


def random_polygon(rng, n):
    while True:
        angles = sorted(rng.uniform(0, 2 * math.pi) for _ in range(n))
        a, b = rng.uniform(0.3, 1), rng.uniform(0.3, 1)
        pts = [(a * math.cos(t), b * math.sin(t)) for t in angles]
        if convex(pts):
            return pts


def climb(rng, pts, k, steps, which):
    value = quality(pts, k)[which]
    size = 0.05
    n = len(pts)
    for step in range(steps):
        i = rng.randrange(n)
        new = list(pts)
        new[i] = (pts[i][0] + rng.gauss(0, size), pts[i][1] + rng.gauss(0, size))
        if not convex(new):
            continue
        v = quality(new, k)[which]
        if v > value and math.isfinite(v):
            pts, value = new, v
        elif step % 40 == 39:
            size = max(size * 0.8, 1e-7)
    return pts, value


def main():
    rng = random.Random(11)
    ok = True
    # (n, k, in the range of Theorem 3 (a)?, steps, starts)
    plan = [(5, 1, True, 4000, 8), (6, 1, True, 4000, 8), (8, 1, True, 4000, 8), (9, 2, True, 5000, 10), (10, 2, True, 3000, 8), (11, 2, True, 2000, 6), (14, 3, True, 500, 4),
            (7, 2, False, 4000, 8), (8, 2, False, 4000, 8), (13, 3, False, 500, 4), (12, 4, False, 300, 4)]
    for n, k, inside, steps, starts in plan:
        top, top_apart = -1.0, -1.0
        for s in range(starts):
            start = regular(n, rng, rng.choice((0.003, 0.02, 0.08))) if s % 2 == 0 else random_polygon(rng, n)  # never the regular polygon itself
            if not convex(start):
                start = regular(n, rng, 0.0)
            pts, v = climb(rng, start, k, steps, 0)
            top = max(top, v)
            pts, v = climb(rng, start, k, steps // 2, 1)
            if math.isfinite(v):
                top_apart = max(top_apart, v)
        reg = quality(regular(n, rng, 0.0), k)
        line = f"(n, k) = ({n}, {k}) {'in range ' if inside else 'OUT of range'}: regular Q = {reg[0]:.9f}; largest Q found from other starts = {top:.9f}; largest Q_apart found = {top_apart:.9f}"
        if inside and top > 1 + 1e-7:
            ok = False
            line += "   <-- beats the bound"
        print(line, flush=True)
    print("floating point only: evidence, not proof")
    print("OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
