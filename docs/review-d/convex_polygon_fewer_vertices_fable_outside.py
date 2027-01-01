"""CV2 program 2: sections 9 and 10 on convex polygons with rational corners, exact fractions throughout.

Nothing is imported from the repository. For each polygon (several kinds: points on an ellipse, corners of hulls of random
integer points, rounded regular polygons with noise) it computes from the definitions
  - T_i as the area of the triangle cut out by the lines of sides i-1, i, i+1 (by intersecting the lines), and checks
    T_i = 1/kappa_i when b_i > 0, and that the two lines do not meet beyond side i when b_i <= 0;
  - for every set S of k sides (k = 1, 2, 3; adjacent sides allowed) the polygon bounded by the lines of the other sides,
    if bounded, and its area; for sets of pairwise non-adjacent sides with finite T_i it checks area = A + sum T_i and that
    the polygon is convex with n - k sides; it checks bounded <=> all turns between consecutive kept lines are < pi;
  - Lemma 8 with random rational z of sum 0;
  - Lemma 9 and its two steps (sum kappa >= 2 cos(theta) sum 1/E, sum 1/E >= n/(eps A)) against rational enclosures;
  - Case 2 and Case 1 of section 10 separately (with enclosures of s): if all t_i >= s, pairwise non-adjacent sides reach
    the bound; if some t_i < s, dropping that side and k - 1 others gives strictly less than the bound;
  - Theorem 3 (a), upper bound: for k = 1 (n >= 5) min T_i <= c(n) A; for (n, k) with k >= 2, n >= 5k - 1 the least area
    over all sets S is <= A (1 + k c(n)). It also counts how often the sets of pairwise NON-adjacent sides alone reach
    the bound (that is what Case 2 of the proof uses), inside and outside the range n >= 5k - 1 (information).
Irrational constants c(n), eps(n), cos(2 pi/n) are enclosed between fractions (pi to 50 digits, alternating series).
"""
from fractions import Fraction as F
from itertools import combinations
import math
import random
import sys

PI_LO = F(314159265358979323846264338327950288419716939937510, 10**50)
PI_HI = PI_LO + F(1, 10**50)
SCALE = 10**40


def outward(a, b):
    return F(a.numerator * SCALE // a.denominator, SCALE), F(-((-b.numerator * SCALE) // b.denominator), SCALE)


def sincos(num, den):
    lo, hi = PI_LO * num / den, PI_HI * num / den
    assert 0 < lo and hi < F(14, 10)

    def series(x, first, terms, shift):
        t, s = first(x), F(0)
        for j in range(terms):
            s += t
            t = -t * x * x / ((2 * j + 1 + shift) * (2 * j + 2 + shift))
        return s
    sin = (series(lo, lambda x: x, 14, 1), series(hi, lambda x: x, 15, 1))
    cos = (series(hi, lambda x: F(1), 14, 0), series(lo, lambda x: F(1), 15, 0))
    assert cos[0] > 0
    return outward(*sin), outward(*cos)


CONST = {}


def consts(n):
    """enclosures of c(n), eps(n), cos(2 pi/n)"""
    if n not in CONST:
        (s1, c1), (s2, c2) = sincos(1, n), sincos(2, n)
        c = (s1[0] * s2[0] / (c1[1] * c2[1] * n), s1[1] * s2[1] / (c1[0] * c2[0] * n))
        eps = (4 * s1[0] ** 2 / n, 4 * s1[1] ** 2 / n)
        if n == 6:  # exact values, so that affinely regular hexagons with rational corners (equality) can be tested
            c, eps, c2 = (F(1, 6), F(1, 6)), (F(1, 6), F(1, 6)), (F(1, 2), F(1, 2))
        CONST[n] = (c, eps, c2)
    return CONST[n]


def det(a, b):
    return a[0] * b[1] - a[1] * b[0]


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def area2(pts):
    return sum(det(pts[i - 1], pts[i]) for i in range(len(pts)))


def strictly_convex(pts):
    n = len(pts)
    if any(det(sub(pts[i - 1], pts[i - 2]), sub(pts[i], pts[i - 1])) <= 0 for i in range(n)):
        return False
    return all(det(sub(pts[i], pts[0]), sub(pts[i + 1], pts[0])) > 0 for i in range(1, n - 1))


def meet(p, d, q, e):
    """line p + t d meets line q + u e"""
    t = det(sub(q, p), e) / det(d, e)
    return (p[0] + t * d[0], p[1] + t * d[1])


# polygon generators -------------------------------------------------------------------------

def on_ellipse(rng, n):
    seen = set()
    while len(seen) < n:
        seen.add((rng.randrange(4), F(rng.randrange(0, 414), 1000)))
    pts = []
    for q, t in sorted(seen):
        x, y = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        for _ in range(q):
            x, y = -y, x
        pts.append((x, y))
    while True:
        a, b, c, d = (F(rng.randint(-9, 9), rng.randint(1, 5)) for _ in range(4))
        if a * d - b * c > 0:
            break
    return [(a * x + b * y, c * x + d * y) for x, y in pts]


def clustered(rng, n):
    """points on a circle in two or three tight clusters: many nearly parallel neighbours, long and short sides"""
    seen = set()
    centres = [(rng.randrange(4), rng.randrange(0, 380)) for _ in range(rng.choice((2, 3)))]
    while len(seen) < n:
        q, base = rng.choice(centres)
        seen.add((q, F(base + rng.randrange(0, 30), 1000) + F(rng.randrange(0, 1000), 10**6)))
    pts = []
    for q, t in sorted(seen):
        x, y = (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
        for _ in range(q):
            x, y = -y, x
        pts.append((x, y))
    return pts if strictly_convex(pts) else None


def hull_subset(rng, n):
    cloud = []
    radius = rng.choice((30, 300, 10**4))
    while len(cloud) < 60:
        x, y = rng.randint(-radius, radius), rng.randint(-radius, radius)
        if x * x + y * y <= radius * radius:
            cloud.append((x, y))
    cloud = sorted(set(cloud))

    def half(points):
        out = []
        for p in points:
            while len(out) >= 2 and det(sub(out[-1], out[-2]), sub(p, out[-1])) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    hull = half(cloud) + half(cloud[::-1])
    if len(hull) < n:
        return None
    keep = sorted(rng.sample(range(len(hull)), n))
    return [(F(hull[i][0]), F(hull[i][1])) for i in keep]


def near_regular(rng, n):
    big, noise = 10**6, rng.choice((0, 3, 300, 30000, 200000))
    pts = [(F(round(big * math.cos(2 * math.pi * i / n)) + rng.randint(-noise, noise)), F(round(big * math.sin(2 * math.pi * i / n)) + rng.randint(-noise, noise))) for i in range(n)]
    return pts if strictly_convex(pts) else None


# the checks ----------------------------------------------------------------------------------

ok = True
stats = {}


def check(cond, text):
    global ok
    if not cond:
        ok = False
        print("FAIL:", text)


def count(key, by=1):
    stats[key] = stats.get(key, 0) + by


def kept_polygon(pts, e, kept):
    """corners of the region bounded by the lines of the kept sides, or None if some turn is >= pi"""
    m = len(kept)
    if any(det(e[kept[j - 1]], e[kept[j]]) <= 0 for j in range(m)):
        return None
    return [meet(pts[kept[j - 1]], e[kept[j - 1]], pts[kept[j]], e[kept[j]]) for j in range(m)]


def one_polygon(rng, pts, kinds):
    n = len(pts)
    assert strictly_convex(pts)
    e = [sub(pts[(i + 1) % n], pts[i]) for i in range(n)]
    a = [det(e[i - 1], e[i]) for i in range(n)]
    b = [det(e[i - 1], e[(i + 1) % n]) for i in range(n)]
    E = [x / 2 for x in a]
    A = area2(pts) / 2
    check(A > 0 and all(x > 0 for x in a), "convex")
    kappa = [2 * b[i] / (a[i] * a[(i + 1) % n]) for i in range(n)]
    # T_i from the definition: intersect the lines of sides i-1 and i+1
    T = []
    for i in range(n):
        j = (i + 1) % n
        if b[i] == 0:
            T.append(None)
            count("parallel neighbours")
            continue
        w = meet(pts[i], e[i - 1], pts[j], e[j])
        side = det(e[i], sub(w, pts[i]))  # negative: on the outer side of e_i
        if b[i] > 0:
            check(side < 0, "b_i > 0 but the lines meet on the inner side")
            t = -side / 2
            check(t == 1 / kappa[i], "T_i = 1/kappa_i")
            T.append(t)
        else:
            check(side > 0, "b_i < 0 but the lines meet beyond the side")
            T.append(None)
            count("lines meet on the other side")
    inv = [0 if t is None else 1 / t for t in T]
    check(all(inv[i] == max(kappa[i], 0) for i in range(n)), "1/T_i = max(kappa_i, 0)")
    if any(t is None for t in T):
        count("polygons with some infinite T_i")
    # Lemma 8
    for _ in range(3):
        z = [F(rng.randint(-50, 50), rng.randint(1, 7)) for _ in range(n - 1)]
        z.append(-sum(z))
        check(sum(kappa[i] * z[i] ** 2 for i in range(n)) >= 2 * sum(z[i - 1] * z[i] / E[i] for i in range(n)), "Lemma 8")
        count("Lemma 8 cases")
    # Lemma 9 and its steps (n >= 5)
    c, eps, cos2 = consts(n)
    sum_inv_E = sum(1 / x for x in E)
    check(sum(kappa) >= 2 * cos2[1] * sum_inv_E, "sum kappa >= 2 cos(theta) sum 1/E")
    check(sum_inv_E * A * eps[0] >= n, "sum 1/E >= n/(eps A)  (from Lemma 1)")
    check(sum(inv) * A * c[0] >= n, "Lemma 9")
    count("Lemma 9 cases")
    ratio9 = float(sum(inv) * A * c[0] / n)
    stats["least Lemma 9 quotient"] = min(stats.get("least Lemma 9 quotient", 9e9), ratio9)
    if sum(inv) * A * c[0] == n:
        count("polygons with equality in Lemma 9 (n = 6, affinely regular)")
        check(n == 6 and len(set(T)) == 1 and len(set(E)) == 1 and len(set(b)) == 1, "equality in Lemma 9 only with all E_i, b_i, T_i equal")
    # k = 1
    finite = [t for t in T if t is not None]
    check(finite and min(finite) <= c[0] * A, "Theorem 3 (a) upper bound, k = 1")
    # dropping k sides
    for k in kinds:
        if n - k < 3:
            continue
        best_all, best_apart = None, None
        for S in combinations(range(n), k):
            kept = [i for i in range(n) if i not in S]
            poly = kept_polygon(pts, e, kept)
            apart = all((S[j] - S[j - 1]) % n != 1 and (S[j - 1] - S[j]) % n != 1 for j in range(k)) if k > 1 else True
            all_finite = all(T[i] is not None for i in S)
            if apart:
                # the claim of "Dropping sides": bounded exactly when all T_i are finite, and then the area is A + sum T_i
                check((poly is not None) == all_finite, "pairwise non-adjacent: bounded <=> all T_i finite")
            if poly is None:
                continue
            check(strictly_convex(poly), "the kept lines bound a convex polygon with n - k corners")
            area = area2(poly) / 2
            check(area > A, "area grows")
            if apart:
                check(area == A + sum(T[i] for i in S), "area = A + sum T_i")
                count("area formula cases")
                if best_apart is None or area < best_apart:
                    best_apart = area
            if best_all is None or area < best_all:
                best_all = area
        bound = A * (1 + k * c[0])
        in_range = (k == 1 and n >= 5) or (k >= 2 and n >= 5 * k - 1)
        tag = f"(n, k) = ({n}, {k})"
        if in_range and k >= 2:
            # Case 2 of section 10 alone: if every t_i = T_i/(c(n) A) is >= s, pairwise non-adjacent sides reach the bound
            cb = consts(n - 1)[0]
            s_hi = (k - (k - 1) * cb[0] / c[1]) / (1 + (k - 1) * cb[0])
            s_lo = (k - (k - 1) * cb[1] / c[0]) / (1 + (k - 1) * cb[1])
            check(F(2 * k, n) <= s_lo and s_hi < 1, f"Lemma 10 at {tag}")
            if all(t is None or t >= s_hi * c[1] * A for t in T):
                count(f"in range {tag}: polygons certainly in Case 2")
                check(best_apart is not None and best_apart <= bound, f"Case 2 of section 10 at {tag}")
            elif any(t is not None and t < s_lo * c[0] * A for t in T):
                count(f"in range {tag}: polygons certainly in Case 1")
                # Case 1: drop a side with t_i < s, then k - 1 further sides of the (n-1)-gon
                reached = False
                for i in range(n):
                    if T[i] is not None and T[i] < s_lo * c[0] * A:
                        for S in combinations([j for j in range(n) if j != i], k - 1):
                            kept = [j for j in range(n) if j != i and j not in S]
                            poly = kept_polygon(pts, e, kept)
                            if poly is not None and area2(poly) / 2 < bound:
                                reached = True
                                break
                    if reached:
                        break
                check(reached, f"Case 1 of section 10 at {tag}: strictly below the bound")
        if in_range:
            check(best_all is not None and best_all <= bound, f"Theorem 3 (a) upper bound {tag}")
            count(f"in range {tag}: polygons")
            if best_apart is None or best_apart > bound:
                count(f"in range {tag}: non-adjacent sets alone miss the bound")
            q = float((best_all / A - 1) / (k * c[0]))
            key = f"in range {tag}: largest (least area/A - 1)/(k c)"
            stats[key] = max(stats.get(key, 0), q)
        else:
            count(f"out of range {tag}: polygons")
            if best_all is None or best_all > A * (1 + k * c[1]):
                count(f"out of range {tag}: no set of k sides reaches the bound")
            if best_apart is None or best_apart > A * (1 + k * c[1]):
                count(f"out of range {tag}: non-adjacent sets alone miss the bound")


def main():
    rng = random.Random(20270101)
    plan = [(5, (1, 2)), (6, (1, 2)), (7, (1, 2)), (8, (1, 2)), (9, (1, 2)), (10, (1, 2)), (11, (2,)), (12, (2, 3)), (13, (3,)), (14, (3,))]
    reps = {5: 60, 6: 60, 7: 60, 8: 60, 9: 90, 10: 60, 11: 30, 12: 14, 13: 10, 14: 12}
    made = 0
    for n, kinds in plan:
        for r in range(reps[n]):
            for gen in (on_ellipse, clustered, hull_subset, near_regular):
                pts = None
                for _ in range(50):
                    pts = gen(rng, n)
                    if pts is not None:
                        break
                if pts is None:
                    continue
                one_polygon(rng, pts, kinds)
                made += 1
    # an affinely regular hexagon with integer corners: equality in Lemma 9 and in Theorem 3 (a) for k = 1 (upper bound only)
    hexagon = [(F(x), F(y)) for x, y in ((2, 0), (3, 2), (2, 5), (0, 6), (-1, 4), (0, 1))]
    # image of the regular hexagon (1,0),(1,1),(0,1),(-1,0),(-1,-1),(0,-1) under a linear map
    base = [(1, 0), (1, 1), (0, 1), (-1, 0), (-1, -1), (0, -1)]
    hexagon = [(F(3 * x + y), F(x + 2 * y)) for x, y in base]
    n = 6
    e = [sub(hexagon[(i + 1) % n], hexagon[i]) for i in range(n)]
    a = [det(e[i - 1], e[i]) for i in range(n)]
    b = [det(e[i - 1], e[(i + 1) % n]) for i in range(n)]
    A = area2(hexagon) / 2
    Ts = [a[i] * a[(i + 1) % n] / (2 * b[i]) for i in range(n)]
    check(all(t == A / 6 for t in Ts), "affinely regular hexagon: all T_i = c(6) A = A/6")
    check(sum(1 / t for t in Ts) * A * F(1, 6) == n, "affinely regular hexagon: equality in Lemma 9")
    one_polygon(rng, hexagon, (1, 2))
    print(f"polygons: {made + 1}")
    for key in sorted(stats):
        print(f"  {key}: {stats[key]}")
    print("OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
