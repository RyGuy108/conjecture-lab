"""Independent re-check of problems/election_solution_points (PROOF.md), written for a review.

Run from the repository root:
    uv run python docs/review-d/election_solution_points_fable_check.py

Nothing is imported from the repository. Two files are read as data:
    problems/election_solution_points/result.json
    problems/election_solution_points/plane_example.json

What is exact (whole numbers and fractions) and what is floating point:
  exact : formula (1), the ray identity in the proof of Lemma 1, (2)/(A), the inequality in the
          equality case of Theorem 2, Part A and Part B of Theorem 3, the embedding step to R^m,
          the table and the bounds of section 5, the example of Tovey (2011).
  float : everything that needs the value of a radius at a point (Lemmas 1 to 4 on examples,
          Theorems 1, 2, 4, 5 on examples). These are evidence, not proof.

The last line printed is "CHECKS <n> FAILURES <k>"; the exit code is 1 if k > 0.
"""

from __future__ import annotations

import json
import random
import sys
import time
from fractions import Fraction as Fr
from itertools import combinations
from math import atan2, asin, cos, hypot, isqrt, pi, sin, sqrt

DATA = "problems/election_solution_points/"
TWO_PI = 2 * pi
CHECKS = 0
FAILS = 0
NOTICED = 0


def check(cond: bool, label: str, detail: str = "") -> bool:
    global CHECKS, FAILS
    CHECKS += 1
    if not cond:
        FAILS += 1
        print(f"  FAIL {label} {detail}")
    return bool(cond)


def noticed(cond: bool, label: str) -> None:
    """A deliberately wrong variant: cond says that the wrong variant was noticed."""
    global NOTICED
    if check(cond, "wrong variant not noticed: " + label):
        NOTICED += 1


def section(title: str) -> None:
    print(f"[{time.time() - T0:6.1f}s] {title}")


# ----------------------------------------------------------------------------------------------
# simple games
# ----------------------------------------------------------------------------------------------

def antichain(sets):
    out = []
    for s in sorted({frozenset(s) for s in sets}, key=len):
        if not any(t <= s for t in out):
            out.append(s)
    return [tuple(sorted(s)) for s in out]


def majority(n):
    return [tuple(c) for c in combinations(range(n), n // 2 + 1)]


def weighted(n, rng):
    w = [rng.randint(1, 4) for _ in range(n)]
    tot = sum(w)
    q = rng.randint(tot // 2 + 1, tot)
    return antichain(c for k in range(1, n + 1) for c in combinations(range(n), k) if sum(w[i] for i in c) >= q)


def unweighted(n, rng):
    gens = [frozenset(range(n))]
    for _ in range(rng.randint(2, 7)):
        s = frozenset(i for i in range(n) if rng.random() < 0.55)
        if s and all(s & g for g in gens):
            gens.append(s)
    return antichain(gens)


def random_game(n, rng):
    kind = rng.choice(("majority", "majority", "weighted", "unweighted"))
    if kind == "majority":
        return majority(n)
    return weighted(n, rng) if kind == "weighted" else unweighted(n, rng)


def is_proper(mins):
    return all(set(a) & set(b) for a in mins for b in mins)


def wins(members, mins):
    return any(all(i in members for i in s) for s in mins)


def sq(p, q):
    return sum((a - b) * (a - b) for a, b in zip(p, q))


def dot(p, q):
    return sum(a * b for a, b in zip(p, q))


def beats(V, mins, y, z):
    """y beats z: the voters strictly closer to y than to z form a winning set (the definition)."""
    return wins({i for i, v in enumerate(V) if sq(v, y) < sq(v, z)}, mins)


# ----------------------------------------------------------------------------------------------
# 1. exact: (1), the ray identity of Lemma 1, (2)/(A)
# ----------------------------------------------------------------------------------------------

def exact_formulas(rng):
    section("exact: (1), ray identity of Lemma 1, (2)/(A), pointwise variant is false")
    n1 = n2 = n3 = n4 = 0
    pointwise_false = 0
    for _ in range(300):
        m = rng.choice((2, 2, 3))
        n = rng.randint(3, 6)
        mins = random_game(n, rng)
        assert is_proper(mins)
        V = [tuple(Fr(rng.randint(-9, 9)) for _ in range(m)) for _ in range(n)]
        for _ in range(20):
            x = tuple(Fr(rng.randint(-40, 40), rng.randint(1, 4)) for _ in range(m))
            y = tuple(Fr(rng.randint(-40, 40), rng.randint(1, 4)) for _ in range(m))
            w = tuple(rng.randint(-6, 6) for _ in range(m))
            if y == x or not any(w):
                continue
            ww = dot(w, w)
            tau = Fr(rng.randint(1, 60), rng.randint(1, 40))
            # (1): x + tau w is in Win_S(x)  <=>  tau |w|^2 < 2 min_{i in S} (v_i - x).w
            z = tuple(a + tau * b for a, b in zip(x, w))
            for S in mins[:5]:
                lhs = all(sq(V[i], z) < sq(V[i], x) for i in S)
                rhs = tau * ww < 2 * min(dot(V[i], w) - dot(x, w) for i in S)
                n1 += check(lhs == rhs, "(1) for Win_S")
            # (1) for the whole game, with M(w) = max_S min_{i in S} v_i.w
            Mw = max(min(dot(V[i], w) for i in S) for S in mins)
            n1 += check(beats(V, mins, z, x) == (tau * ww < 2 * (Mw - dot(x, w))), "(1) for Win")
            # winning-set form of M: {i : v_i.w > c} is winning <=> M(w) > c
            c = Fr(rng.randint(-200, 200), 7)
            n1 += check(wins({i for i in range(n) if dot(V[i], w) > c}, mins) == (Mw > c), "M and winning sets")
            # (2)/(A): M_S(w) + M_S'(-w) <= 0 for all winning S, S'
            for S in mins[:5]:
                for S2 in mins[:5]:
                    n2 += check(min(dot(V[i], w) for i in S) + min(-dot(V[i], w) for i in S2) <= 0, "(2)")
            # Lemma 1, ray identity: with z = y - tau w and z' = x + (2 (y - x).w/|w|^2 - tau) w,
            # y beats z  <=>  z' beats x   (z' is the mirror image of x + y - z in the chord)
            z = tuple(a - tau * b for a, b in zip(y, w))
            coeff = 2 * (dot(y, w) - dot(x, w)) / ww - tau
            if coeff > 0:
                z2 = tuple(a + coeff * b for a, b in zip(x, w))
                n3 += check(beats(V, mins, y, z) == beats(V, mins, z2, x), "ray identity of Lemma 1")
            # the pointwise variant "y beats z <=> x + y - z beats x" is said to be false
            z3 = tuple(a + b - c2 for a, b, c2 in zip(x, y, z))
            n4 += 1
            pointwise_false += beats(V, mins, y, z) != beats(V, mins, z3, x)
    print(f"  (1): {n1} exact comparisons; (2): {n2}; ray identity: {n3}; pointwise variant differs in {pointwise_false} of {n4}")
    noticed(pointwise_false > 0, "single-point version of Lemma 1")
    # wrong variant: an improper game (two disjoint winning sets) must violate (2)
    V = [(Fr(0), Fr(0)), (Fr(5), Fr(1)), (Fr(2), Fr(7))]
    bad = [(0,), (1,)]
    viol = any(min(dot(V[i], w) for i in S) + min(-dot(V[i], w) for i in S2) > 0
               for w in ((1, 0), (-1, 0), (0, 1), (3, -2)) for S in bad for S2 in bad)
    noticed(viol and not is_proper(bad), "(2) for an improper game")
    # wrong variant: factor 1 instead of 2 in (1)
    wrong = 0
    for _ in range(200):
        V = [tuple(Fr(rng.randint(-9, 9)) for _ in range(2)) for _ in range(5)]
        mins = majority(5)
        x = (Fr(rng.randint(-9, 9)), Fr(rng.randint(-9, 9)))
        w = (rng.randint(-5, 5), rng.randint(1, 5))
        tau = Fr(rng.randint(1, 30), 10)
        z = tuple(a + tau * b for a, b in zip(x, w))
        Mw = max(min(dot(V[i], w) for i in S) for S in mins)
        wrong += beats(V, mins, z, x) != (tau * dot(w, w) < (Mw - dot(x, w)))
    noticed(wrong > 0, "(1) with the factor 2 left out")


# ----------------------------------------------------------------------------------------------
# plane geometry in floating point: epsilon radius, win set as arcs, finagle radius
# ----------------------------------------------------------------------------------------------

def pair_opt(v1, R1, v2, R2):
    """max over y of min(R1 - |y - v1|, R2 - |y - v2|) and a point where it is attained."""
    D = hypot(v1[0] - v2[0], v1[1] - v2[1])
    if R1 <= R2 - D:
        return R1, v1
    if R2 <= R1 - D:
        return R2, v2
    e = (R1 + R2 - D) / 2
    t = (R1 - e) / D
    return e, (v1[0] + t * (v2[0] - v1[0]), v1[1] + t * (v2[1] - v1[1]))


def gmin(pts, Rs, y):
    return min(R - hypot(p[0] - y[0], p[1] - y[1]) for p, R in zip(pts, Rs))


def ternary_opt(pts, Rs, iters=60):
    """Slow and simple: the function y -> min_i (R_i - |y - v_i|) is concave, so nested ternary search finds its maximum."""
    lo1 = min(p[0] for p in pts) - 1e-9
    hi1 = max(p[0] for p in pts) + 1e-9
    lo2 = min(p[1] for p in pts) - 1e-9
    hi2 = max(p[1] for p in pts) + 1e-9

    def inner(a):
        lo, hi = lo2, hi2
        for _ in range(iters):
            m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            if gmin(pts, Rs, (a, m1)) < gmin(pts, Rs, (a, m2)):
                lo = m1
            else:
                hi = m2
        b = (lo + hi) / 2
        return gmin(pts, Rs, (a, b)), b

    lo, hi = lo1, hi1
    for _ in range(iters):
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if inner(m1)[0] < inner(m2)[0]:
            lo = m1
        else:
            hi = m2
    a = (lo + hi) / 2
    val, b = inner(a)
    return val, (a, b)


def triple_opt(p, R):
    """The same for three discs: either a pair decides, or the three circles of radius R_i - e pass through one point."""
    best = None
    for i, j in ((0, 1), (0, 2), (1, 2)):
        e, y = pair_opt(p[i], R[i], p[j], R[j])
        if best is None or e < best[0]:
            best = (e, y, 3 - i - j)
    e, y, k = best
    if R[k] - hypot(p[k][0] - y[0], p[k][1] - y[1]) >= e - 1e-12:
        return e, y
    (x1, y1), (x2, y2), (x3, y3) = p
    a11, a12, a21, a22 = 2 * (x2 - x1), 2 * (y2 - y1), 2 * (x3 - x1), 2 * (y3 - y1)
    det = a11 * a22 - a12 * a21
    if abs(det) < 1e-9:
        return ternary_opt(p, R)
    c1 = x2 * x2 + y2 * y2 - x1 * x1 - y1 * y1 - R[1] ** 2 + R[0] ** 2
    c2 = x3 * x3 + y3 * y3 - x1 * x1 - y1 * y1 - R[2] ** 2 + R[0] ** 2
    d1, d2 = 2 * (R[1] - R[0]), 2 * (R[2] - R[0])
    Ax, Ay = (c1 * a22 - a12 * c2) / det, (a11 * c2 - a21 * c1) / det
    Bx, By = (d1 * a22 - a12 * d2) / det, (a11 * d2 - a21 * d1) / det
    ux, uy = Ax - x1, Ay - y1
    qa = Bx * Bx + By * By - 1
    qb = 2 * (Bx * ux + By * uy + R[0])
    qc = ux * ux + uy * uy - R[0] ** 2
    roots = []
    if abs(qa) < 1e-12:
        if abs(qb) > 1e-12:
            roots = [-qc / qb]
    else:
        disc = qb * qb - 4 * qa * qc
        if disc >= 0:
            s = sqrt(disc)
            roots = [(-qb - s) / (2 * qa), (-qb + s) / (2 * qa)]
    good = []
    for r in roots:
        if r <= e + 1e-9 and min(R) - r >= -1e-9:
            yy = (Ax + Bx * r, Ay + By * r)
            if max(abs(R[i] - r - hypot(p[i][0] - yy[0], p[i][1] - yy[1])) for i in range(3)) < 1e-7:
                good.append((r, yy))
    if not good:
        return ternary_opt(p, R)
    return max(good)


def coalition_opt(pts, Rs):
    """Largest e such that the discs D(v_i, R_i - e) have a common point (Helly: every three), and such a point."""
    k = len(pts)
    if k == 1:
        return Rs[0], pts[0]
    if k == 2:
        return pair_opt(pts[0], Rs[0], pts[1], Rs[1])
    best = None
    for T in combinations(range(k), 3):
        e, y = triple_opt([pts[i] for i in T], [Rs[i] for i in T])
        if best is None or e < best[0]:
            best = (e, y)
    if k > 3 and gmin(pts, Rs, best[1]) < best[0] - 1e-7:
        return ternary_opt(pts, Rs)
    return best


def eps_all(V, mins, x):
    """For each minimal winning S: the radius and the centre of the largest disc in Win_S(x)."""
    R = [hypot(v[0] - x[0], v[1] - x[1]) for v in V]
    out = []
    cache = {}
    for S in mins:
        if len(S) <= 3:
            out.append(coalition_opt([V[i] for i in S], [R[i] for i in S]) + (S,))
            continue
        best = None
        for T in combinations(S, 3):
            if T not in cache:
                cache[T] = triple_opt([V[i] for i in T], [R[i] for i in T])
            if best is None or cache[T][0] < best[0]:
                best = cache[T]
        if gmin([V[i] for i in S], [R[i] for i in S], best[1]) < best[0] - 1e-7:
            best = ternary_opt([V[i] for i in S], [R[i] for i in S])
        out.append(best + (S,))
    return out


def eps_val(V, mins, x):
    return max(0.0, max(e for e, _, _ in eps_all(V, mins, x)))


def eps_one(V, S, x):
    return coalition_opt([V[i] for i in S], [hypot(V[i][0] - x[0], V[i][1] - x[1]) for i in S])[0]


def active_voter(V, mins, ux, uy):
    best, who = -1e300, -1
    for S in mins:
        m, mi = 1e300, -1
        for i in S:
            t = V[i][0] * ux + V[i][1] * uy
            if t < m:
                m, mi = t, i
        if m > best:
            best, who = m, mi
    return best, who


def crit_angles(V, c):
    out = []
    n = len(V)
    for i in range(n):
        vecs = [(V[i][0] - c[0], V[i][1] - c[1])] + [(V[i][0] - V[j][0], V[i][1] - V[j][1]) for j in range(i + 1, n)]
        for dx, dy in vecs:
            if dx * dx + dy * dy > 1e-24:
                t = atan2(dy, dx) + pi / 2
                out.append(t % TWO_PI)
                out.append((t + pi) % TWO_PI)
    out.sort()
    res = []
    for t in out:
        if not res or t - res[-1] > 1e-11:
            res.append(t)
    return res


def star_arcs(V, mins, c, flip):
    """Boundary of the star set {c + t d : 0 < t < rho(d)}, rho(d) = 2 (v_a - c).d, where a is the voter with
    v_a.u = M(u) for u = d (flip False: this is Win(c), by (1)) or u = -d (flip True: the points not beaten by c).
    Each piece is an arc of the circle about v_a through c."""
    angs = crit_angles(V, c)
    arcs = []
    for k, a in enumerate(angs):
        b = angs[k + 1] if k + 1 < len(angs) else angs[0] + TWO_PI
        if b - a < 1e-11:
            continue
        mid = (a + b) / 2
        dx, dy = cos(mid), sin(mid)
        _, i = active_voter(V, mins, -dx, -dy) if flip else active_voter(V, mins, dx, dy)
        if 2 * ((V[i][0] - c[0]) * dx + (V[i][1] - c[1]) * dy) > 1e-13:
            ends = []
            for t in (a, b):
                ex, ey = cos(t), sin(t)
                s = max(0.0, 2 * ((V[i][0] - c[0]) * ex + (V[i][1] - c[1]) * ey))
                ends += [c[0] + s * ex, c[1] + s * ey]
            arcs.append((V[i][0], V[i][1], hypot(V[i][0] - c[0], V[i][1] - c[1]), a, b - a, ends[0], ends[1], ends[2], ends[3], i))
    return arcs


def dist_arcs(pt, c, arcs):
    """Distance from pt to the union of the arcs and the point c."""
    px, py = pt
    best = hypot(px - c[0], py - c[1])
    for vx, vy, R, a, wdt, ax, ay, bx, by, _ in arcs:
        dx, dy = px - vx, py - vy
        L = hypot(dx, dy)
        if L > 1e-300:
            qx, qy = vx + R * dx / L - c[0], vy + R * dy / L - c[1]
            if qx * qx + qy * qy > 1e-24 and (atan2(qy, qx) - a) % TWO_PI <= wdt:
                d = abs(R - L)
                if d < best:
                    best = d
                continue
        d = min(hypot(px - ax, py - ay), hypot(px - bx, py - by))
        if d < best:
            best = d
    return best


def in_win(V, mins, R, y):
    return wins({i for i, v in enumerate(V) if hypot(v[0] - y[0], v[1] - y[1]) < R[i]}, mins)


DIRS12 = [(cos(TWO_PI * k / 12), sin(TWO_PI * k / 12)) for k in range(12)]
DIRS16 = [(cos(TWO_PI * k / 16 + 0.1), sin(TWO_PI * k / 16 + 0.1)) for k in range(16)]


def climb(fun, y, v, step, tol, dirs=DIRS12):
    while step > tol:
        for dx, dy in dirs:
            yn = (y[0] + step * dx, y[1] + step * dy)
            vn = fun(yn)
            if vn > v + 1e-15:
                y, v = yn, vn
                break
        else:
            step *= 0.5
    return v, y


def finagle_all(V, mins, x, tol=1e-8):
    """Local maxima of y -> distance from y to the complement of Win(x), started in every Win_S(x). By Lemma 1 the
    largest is f(x). Returns a list of (radius, centre), largest first."""
    arcs = star_arcs(V, mins, x, False)
    if not arcs:
        return [(0.0, x)]
    R = [hypot(v[0] - x[0], v[1] - x[1]) for v in V]

    def D(y):
        d = dist_arcs(y, x, arcs)
        return d if in_win(V, mins, R, y) else -d

    seeds = sorted(((D(y), y) for e, y, _ in eps_all(V, mins, x) if e > 1e-12), reverse=True)
    if not seeds:
        return [(0.0, x)]
    out = []
    top = seeds[0][0]
    for d0, y in seeds[:8]:
        if d0 < 0.3 * top:
            break
        if any(hypot(y[0] - yy[0], y[1] - yy[1]) < 1e-6 for _, yy in out):
            continue
        v, yy = climb(D, y, d0, max(d0, 1e-3) / 2, tol)
        if not any(hypot(yy[0] - z[0], yy[1] - z[1]) < 1e-5 for _, z in out):
            out.append((v, yy))
    out.sort(reverse=True)
    return out


def finagle_val(V, mins, x, tol=1e-8):
    return finagle_all(V, mins, x, tol)[0][0]


def random_voters(n, rng, span=8):
    while True:
        V = [(float(rng.randint(-span, span)), float(rng.randint(-span, span))) for _ in range(n)]
        if len(set(V)) == n:
            return V


def definition_level(V, mins, x, y):
    """From the definition: the largest e for which {i : |v_i - x| - |v_i - y| > e'} is winning for all e' < e."""
    gains = sorted(((hypot(v[0] - x[0], v[1] - x[1]) - hypot(v[0] - y[0], v[1] - y[1]), i) for i, v in enumerate(V)), reverse=True)
    members = set()
    for g, i in gains:
        members.add(i)
        if wins(members, mins):
            return g
    raise AssertionError("the grand coalition must win")


# ----------------------------------------------------------------------------------------------
# 2. Lemma 2 and Lemma 1 on examples (float), the bound (5), (7), examples from the literature
# ----------------------------------------------------------------------------------------------

def lemmas_1_2(rng):
    section("float: evaluator self-test, Lemma 2 from the definition, Lemma 1 as an equality of two distances")
    # the closed form for three discs against the slow concave search
    worst = 0.0
    for _ in range(300):
        p = [(rng.uniform(-8, 8), rng.uniform(-8, 8)) for _ in range(3)]
        x = (rng.uniform(-8, 8), rng.uniform(-8, 8))
        R = [hypot(q[0] - x[0], q[1] - x[1]) for q in p]
        e1, y1 = triple_opt(p, R)
        e2, _ = ternary_opt(p, R, 50)
        worst = max(worst, abs(e1 - e2))
        check(abs(e1 - e2) < 1e-6, "three discs: closed form against concave search", f"{e1} {e2}")
        check(abs(gmin(p, R, y1) - e1) < 1e-9, "three discs: the centre attains the value")
    print(f"  three discs, closed form against search: largest difference {worst:.2e}")
    # Lemma 2: eps(x) from the definition (sup over y of the level at which the gaining voters stop being winning)
    n_def = 0
    for _ in range(40):
        n = rng.randint(3, 6)
        mins = random_game(n, rng)
        V = random_voters(n, rng)
        x = (rng.uniform(-9, 9), rng.uniform(-9, 9))
        allv = eps_all(V, mins, x)
        e = max(0.0, max(t[0] for t in allv))
        top = max(allv)
        check(abs(definition_level(V, mins, x, top[1]) - top[0]) < 1e-9, "Lemma 2: the centre found gives the value by the definition")
        over = max(definition_level(V, mins, x, (rng.uniform(-12, 12), rng.uniform(-12, 12))) for _ in range(1500))
        near = max(definition_level(V, mins, x, (top[1][0] + rng.gauss(0, 0.3), top[1][1] + rng.gauss(0, 0.3))) for _ in range(300))
        check(max(over, near) <= e + 1e-9, "Lemma 2: no y gives more than the computed epsilon radius", f"{over} {near} {e}")
        n_def += 1800
    print(f"  Lemma 2: {n_def} points y tried against the definition, none above the computed value")
    # Lemma 1 for whole balls: for every y, dist(x, points not beaten by y) = dist(y, complement of Win(x))
    worst = 0.0
    n_pos = 0
    for _ in range(60):
        n = rng.randint(3, 6)
        mins = random_game(n, rng)
        V = random_voters(n, rng)
        x = (rng.uniform(-9, 9), rng.uniform(-9, 9))
        R = [hypot(v[0] - x[0], v[1] - x[1]) for v in V]
        arcs_x = star_arcs(V, mins, x, False)
        for _ in range(60):
            y = (rng.uniform(-11, 11), rng.uniform(-11, 11))
            d2 = dist_arcs(y, x, arcs_x) if in_win(V, mins, R, y) else 0.0
            d1 = dist_arcs(x, y, star_arcs(V, mins, y, True)) if beats(V, mins, y, x) else 0.0
            worst = max(worst, abs(d1 - d2))
            n_pos += d2 > 0
            check(abs(d1 - d2) < 1e-8, "Lemma 1: the two distances agree", f"{d1} {d2}")
    print(f"  Lemma 1 (balls): 3600 pairs (x, y), {n_pos} with y in Win(x), largest difference {worst:.2e}")
    # the star set used for "the points not beaten by y", against the definition of "beats"
    for _ in range(40):
        n = rng.randint(3, 6)
        mins = random_game(n, rng)
        V = random_voters(n, rng)
        y = (rng.uniform(-9, 9), rng.uniform(-9, 9))
        for _ in range(60):
            t, s = rng.uniform(0, TWO_PI), rng.uniform(0.01, 25)
            dx, dy = cos(t), sin(t)
            _, a = active_voter(V, mins, -dx, -dy)
            rho = 2 * ((V[a][0] - y[0]) * dx + (V[a][1] - y[1]) * dy)
            if abs(s - rho) > 1e-6:
                check(beats(V, mins, y, (y[0] + s * dx, y[1] + s * dy)) == (s > rho), "the points not beaten by y as a star set about y")
    # the distance to the arcs against brute force on the definition of "beats" (rays from x, 3000 directions)
    worst = 0.0
    for _ in range(4):
        n = rng.randint(3, 5)
        mins = random_game(n, rng)
        V = random_voters(n, rng)
        x = (rng.uniform(-6, 6), rng.uniform(-6, 6))
        R = [hypot(v[0] - x[0], v[1] - x[1]) for v in V]
        arcs = star_arcs(V, mins, x, False)
        bpts = []
        K = 3000
        for k in range(K):
            ux, uy = cos(TWO_PI * k / K), sin(TWO_PI * k / K)
            lo, hi = 0.0, 60.0  # bisection on the definition: x + t u beats x for t < r
            if not beats(V, mins, (x[0] + 1e-7 * ux, x[1] + 1e-7 * uy), x):
                continue
            for _ in range(30):
                mid = (lo + hi) / 2
                if beats(V, mins, (x[0] + mid * ux, x[1] + mid * uy), x):
                    lo = mid
                else:
                    hi = mid
            bpts.append((x[0] + hi * ux, x[1] + hi * uy))
        for _ in range(25):
            y = (rng.uniform(-9, 9), rng.uniform(-9, 9))
            if not in_win(V, mins, R, y) or not bpts:
                continue
            brute = min(hypot(y[0] - x[0], y[1] - x[1]), min(hypot(y[0] - b[0], y[1] - b[1]) for b in bpts))
            d = dist_arcs(y, x, arcs)
            worst = max(worst, abs(brute - d))
            check(abs(brute - d) < 2e-2, "arcs of Win(x) against rays from the definition", f"{brute} {d}")
    print(f"  arcs against brute-force boundary: largest difference {worst:.2e} (boundary sampled in 3000 directions)")
    # wrong variant: the arcs of the points not beaten by y, without the reflection u -> -u
    # (for majority rule with an odd number of voters the two sets have the same boundary, so four voters are used)
    bad = 0
    for _ in range(40):
        V = random_voters(4, rng)
        mins = majority(4)
        x = (rng.uniform(-9, 9), rng.uniform(-9, 9))
        y = (rng.uniform(-9, 9), rng.uniform(-9, 9))
        R = [hypot(v[0] - x[0], v[1] - x[1]) for v in V]
        if in_win(V, mins, R, y):
            d2 = dist_arcs(y, x, star_arcs(V, mins, x, False))
            d1 = dist_arcs(x, y, star_arcs(V, mins, y, False))
            bad += abs(d1 - d2) > 1e-6
    noticed(bad > 0, "Lemma 1 with Win(y) in place of the points not beaten by y")


def growth_and_lipschitz(rng):
    section("float: the bound (5), (7) eps <= f and both 1-Lipschitz")
    for _ in range(200):
        n = rng.randint(3, 6)
        V = random_voters(n, rng)
        mins = random_game(n, rng)
        x = (rng.uniform(-40, 40), rng.uniform(-40, 40))
        best = None
        for i in range(n):  # nearest point of the hull: on a segment between two voters, if x is outside the hull
            for j in range(i, n):
                ax, ay = V[i]
                bx, by = V[j]
                den = (bx - ax) ** 2 + (by - ay) ** 2
                t = 0.0 if den == 0 else max(0.0, min(1.0, ((x[0] - ax) * (bx - ax) + (x[1] - ay) * (by - ay)) / den))
                c = (ax + t * (bx - ax), ay + t * (by - ay))
                d = hypot(x[0] - c[0], x[1] - c[1])
                if best is None or d < best[0]:
                    best = (d, c)
        D, c = best
        if not all((v[0] - c[0]) * (x[0] - c[0]) + (v[1] - c[1]) * (x[1] - c[1]) <= 1e-9 for v in V):
            continue  # x is inside the hull; (5) says nothing new there
        H = max(hypot(a[0] - b[0], a[1] - b[1]) for a in V for b in V)
        rho = D * D / (D + 2 * H)
        check(all(hypot(v[0] - x[0], v[1] - x[1]) - hypot(v[0] - c[0], v[1] - c[1]) >= rho - 1e-10 for v in V), "(5)")
        check(eps_val(V, mins, x) >= rho - 1e-9, "eps(x) >= D^2/(D + 2H)")
    for _ in range(300):
        n = rng.randint(3, 6)
        V = random_voters(n, rng)
        mins = random_game(n, rng)
        x = (rng.uniform(-9, 9), rng.uniform(-9, 9))
        x2 = (x[0] + rng.gauss(0, 2), x[1] + rng.gauss(0, 2))
        check(abs(eps_val(V, mins, x) - eps_val(V, mins, x2)) <= hypot(x[0] - x2[0], x[1] - x2[1]) + 1e-9, "(7): eps is 1-Lipschitz")
    n_f = 0
    ratio = 0.0
    for _ in range(40):
        n = rng.randint(3, 5)
        V = random_voters(n, rng)
        mins = random_game(n, rng)
        x = (rng.uniform(-7, 7), rng.uniform(-7, 7))
        x2 = (x[0] + rng.gauss(0, 1), x[1] + rng.gauss(0, 1))
        f1, f2 = finagle_val(V, mins, x, 1e-7), finagle_val(V, mins, x2, 1e-7)
        check(f1 >= eps_val(V, mins, x) - 1e-9, "(7): eps <= f")
        check(abs(f1 - f2) <= hypot(x[0] - x2[0], x[1] - x2[1]) + 1e-5, "(7): f is 1-Lipschitz", f"{f1} {f2}")
        # no random disc centre does better than the finagle radius found
        arcs = star_arcs(V, mins, x, False)
        R = [hypot(v[0] - x[0], v[1] - x[1]) for v in V]
        over = 0.0
        for _ in range(1500):
            y = (rng.uniform(-10, 10), rng.uniform(-10, 10))
            if in_win(V, mins, R, y):
                over = max(over, dist_arcs(y, x, arcs))
        check(over <= f1 + 1e-6, "no random centre gives a larger disc in Win(x) than the one found", f"{over} {f1}")
        n_f += 1
        ratio = max(ratio, f1 / max(eps_val(V, mins, x), 1e-12)) if f1 > 1e-6 else ratio
    print(f"  (5) at up to 200 points outside the hull; eps 1-Lipschitz at 300 pairs; eps <= f and f 1-Lipschitz at {n_f} pairs; largest f/eps seen {ratio:.3f}")


def literature_examples(rng):
    section("examples from the sources: Tovey (2011) p. 4, three voters (inner Soddy circle)")
    # Tovey 2011: voters (-M, 0), (0, 0), (M, 0), x = (0, 1): f(x) = 1 and eps(x) = (1 + sqrt(M^2 + 1) - M)/2
    for M in (2, 5, 30):
        V = [(Fr(-M), Fr(0)), (Fr(0), Fr(0)), (Fr(M), Fr(0))]
        mins = majority(3)
        o = (Fr(0), Fr(0))
        ok1 = ok2 = True
        for _ in range(400):
            z = (Fr(rng.randint(-80, 80), rng.randint(1, 9)), Fr(rng.randint(-80, 80), rng.randint(1, 9)))
            if z != o:
                ok1 &= beats(V, mins, o, z)      # (0,0) beats every other point: no d < 1 is admissible at x = (0, 1)
                ok2 &= not beats(V, mins, z, o)  # nothing beats (0,0): d = 1 is admissible
        check(ok1 and ok2, "Tovey 2011: (0,0) is a core point and beats all other points (exact)")
        Vf = [(float(-M), 0.0), (0.0, 0.0), (float(M), 0.0)]
        x = (0.0, 1.0)
        check(abs(finagle_val(Vf, mins, x) - 1.0) < 1e-6, "Tovey 2011: f(x) = 1 by the largest disc in Win(x)", str(finagle_val(Vf, mins, x)))
        want = (1 + sqrt(M * M + 1) - M) / 2
        check(abs(eps_val(Vf, mins, x) - want) < 1e-12, "Tovey 2011: eps(x) = (1 + sqrt(M^2+1) - M)/2", f"{eps_val(Vf, mins, x)} {want}")
    # three voters: the least epsilon radius is the radius of the inner Soddy circle of the triangle
    # (the formula is the one in the program epscore5.c for the "finagle radius of first three points")
    for V in ([(0.0, 0.0), (7.0, 0.0), (2.0, 5.0)], [(-8.16, 0.34), (10.31, 0.48), (0.8, 2.06)], [(0.0, 0.0), (6.0, 0.0), (3.0, 3.0 * sqrt(3))]):
        mins = majority(3)
        a = hypot(V[1][0] - V[2][0], V[1][1] - V[2][1])
        b = hypot(V[0][0] - V[2][0], V[0][1] - V[2][1])
        c = hypot(V[0][0] - V[1][0], V[0][1] - V[1][1])
        s = (a + b + c) / 2
        al, be, ga = 1 / (s - a), 1 / (s - b), 1 / (s - c)
        soddy = 1 / (al + be + ga + 2 * sqrt(al * be + al * ga + be * ga))
        cen = (sum(v[0] for v in V) / 3, sum(v[1] for v in V) / 3)
        e, xe = minimise(lambda z: eps_val(V, mins, z), cen, 1.0, 1e-10)
        f, xf = minimise(lambda z: finagle_val(V, mins, z, 1e-9), xe, 0.05, 1e-6)
        check(abs(e - soddy) < 1e-7, "three voters: least eps is the inner Soddy radius", f"{e} {soddy}")
        check(abs(f - soddy) < 1e-4, "three voters: least f is the inner Soddy radius", f"{f} {soddy}")
        print(f"  triangle: Soddy radius {soddy:.6f}, least eps {e:.6f} at ({xe[0]:.4f}, {xe[1]:.4f}), least f {f:.6f} at ({xf[0]:.4f}, {xf[1]:.4f})")


def minimise(fun, x, step, tol, dirs=DIRS16):
    v = fun(x)
    while step > tol:
        for dx, dy in dirs:
            xn = (x[0] + step * dx, x[1] + step * dy)
            vn = fun(xn)
            if vn < v - 1e-15:
                x, v = xn, vn
                break
        else:
            step *= 0.5
    return v, x


DIRS360 = [(cos(TWO_PI * k / 360), sin(TWO_PI * k / 360)) for k in range(360)]


def least_norm(grads):
    """The point of least norm among the vectors and the segments between two of them."""
    best = None
    cands = list(grads)
    for i in range(len(grads)):
        for j in range(i + 1, len(grads)):
            (a1, a2), (b1, b2) = grads[i], grads[j]
            d1, d2 = b1 - a1, b2 - a2
            den = d1 * d1 + d2 * d2
            if den > 0:
                t = -(a1 * d1 + a2 * d2) / den
                if 0 < t < 1:
                    cands.append((a1 + t * d1, a2 + t * d2))
    for c in cands:
        if best is None or c[0] * c[0] + c[1] * c[1] < best[0] * best[0] + best[1] * best[1]:
            best = c
    return best


def eps_descent(V, mins, x, tol=1e-12):
    """Descent for F = max_S F_S: a pattern search, then steps in the direction that lowers all nearly largest F_S
    at once (minus the shortest vector in the convex hull of their gradients), then a pattern search again."""
    F, x = minimise(lambda z: eps_val(V, mins, z), x, 1.0, 1e-2)
    step = 0.1
    h = 1e-6
    for _ in range(3000):
        if step < tol or F < 1e-10:
            break
        allv = [(e, S) for e, _, S in eps_all(V, mins, x)]
        F = max(0.0, max(e for e, _ in allv))
        tau = min(step, F / 2)
        grads = []
        for e, S in allv:
            if e >= F - tau:
                grads.append(((eps_one(V, S, (x[0] + h, x[1])) - eps_one(V, S, (x[0] - h, x[1]))) / (2 * h),
                              (eps_one(V, S, (x[0], x[1] + h)) - eps_one(V, S, (x[0], x[1] - h))) / (2 * h)))
        p = least_norm(grads)
        norm = hypot(p[0], p[1])
        moved = False
        t = step
        if norm > 1e-9:
            g = (-p[0] / norm, -p[1] / norm)
            if max(a * g[0] + b * g[1] for a, b in grads) < -1e-10:
                while t > tol / 8:
                    xn = (x[0] + t * g[0], x[1] + t * g[1])
                    Fn = eps_val(V, mins, xn)
                    if Fn < F - 1e-16:
                        x, F, moved = xn, Fn, True
                        break
                    t /= 2
        step = min(1.0, 2 * t) if moved else step / 2
    if F >= 1e-10:
        F, x = minimise(lambda z: eps_val(V, mins, z), x, 1e-6, 1e-13)
    return F, x


def spread_out(pts, S):
    """Exact: the points v_i - x, i in S, do not lie in an open half plane through 0 (so Win_S(x) is empty)."""
    P = [pts[i] for i in S]
    if any(p == (0, 0) for p in P):
        return True
    for a in P:
        if all(a[0] * q[1] - a[1] * q[0] > 0 or (a[0] * q[1] - a[1] * q[0] == 0 and a[0] * q[0] + a[1] * q[1] > 0) for q in P):
            return False
    return True


def core_points(rng):
    section("core points: exact test (x in the convex hull of every winning set) against the float radii")
    n_core = n_pts = games_with = 0
    for _ in range(40):
        n = rng.randint(2, 6)
        mins = random_game(n, rng)
        V = random_voters(n, rng, 5)
        Vi = [(int(2 * v[0]), int(2 * v[1])) for v in V]
        found = 0
        for a in range(-12, 13):
            for b in range(-12, 13):       # x = (a/2, b/2)
                pts = [(v[0] - a, v[1] - b) for v in Vi]
                core = all(spread_out(pts, S) for S in mins)
                e = eps_val(V, mins, (a / 2, b / 2))
                if not check(core == (e < 1e-8), "eps(x) = 0 exactly at the core points", f"{core} {e}"):
                    continue
                found += core
                n_pts += 1
                if core and found <= 3:
                    check(finagle_val(V, mins, (a / 2, b / 2)) < 1e-8, "f(x) = 0 at a core point")
        n_core += found
        games_with += found > 0
        if n % 2 == 1 and mins == majority(n):
            check(found <= 1, "majority rule, odd number of voters: at most one core point", str(found))
    print(f"  40 games, {n_pts} half-integer points, {n_core} core points in {games_with} games")


# ----------------------------------------------------------------------------------------------
# 3. Lemma 3, Lemma 4, Theorems 1, 4, 5 on examples (float)
# ----------------------------------------------------------------------------------------------

def angdiff(a, b):
    return abs((a - b + pi) % TWO_PI - pi)


def lemma3(rng):
    section("float: Lemma 3 (also for the two extreme directions of e), for eps and for f")
    n_eps = n_f = 0
    least_gain = 1e9
    wrong_dec = 0
    for _ in range(150):
        n = rng.randint(3, 6)
        mins = random_game(n, rng)
        V = random_voters(n, rng)
        x = (rng.uniform(-9, 9), rng.uniform(-9, 9))
        allv = sorted(eps_all(V, mins, x), reverse=True)
        d, y, S = allv[0]
        L = hypot(y[0] - x[0], y[1] - x[1])
        if d < 1e-6 or L <= d + 1e-9:
            continue
        if len(allv) > 1 and allv[0][0] - allv[1][0] < 1e-9 and allv[0][2] != allv[1][2]:
            pass  # several critical pairs: the lemma is used for the one chosen
        th0 = atan2(y[1] - x[1], y[0] - x[0])
        al = asin(min(1.0, d / L))
        for frac in (0.0, 0.5, -0.5, 1.0, -1.0):
            beta = frac * (pi / 2 - al)
            for s in (0.02, 0.3, 2.0):
                e = (s * cos(th0 + pi + beta), s * sin(th0 + pi + beta))
                x2 = (x[0] + e[0], x[1] + e[1])
                gain = eps_one(V, S, x2) - d      # the proof finds the larger disc in O_N(x + e) for the same N
                least_gain = min(least_gain, gain)
                check(gain > 0, "Lemma 3 for eps: a larger disc for the same coalition", f"gain {gain} frac {frac} s {s}")
                check(eps_val(V, mins, x2) > d, "Lemma 3 for eps")
                n_eps += 1
        # wrong variant: e pointing to the disc; then the radius for this coalition must be able to go down
        e = (0.3 * cos(th0), 0.3 * sin(th0))
        wrong_dec += eps_one(V, S, (x[0] + e[0], x[1] + e[1])) < d
    print(f"  eps: {n_eps} shifts, least gain {least_gain:.3e}; shift towards the disc lowers the radius in {wrong_dec} cases")
    noticed(wrong_dec > 0, "Lemma 3 with e pointing towards the critical disc")
    least_gain = 1e9
    for _ in range(14):
        n = rng.randint(3, 5)
        mins = random_game(n, rng)
        V = random_voters(n, rng)
        x = (rng.uniform(-7, 7), rng.uniform(-7, 7))
        d, y = finagle_all(V, mins, x, 1e-10)[0]
        L = hypot(y[0] - x[0], y[1] - x[1])
        if d < 1e-3 or L <= d + 1e-6:
            continue
        th0 = atan2(y[1] - x[1], y[0] - x[0])
        al = asin(min(1.0, d / L))
        for frac in (0.0, 0.6, -0.6, 1.0, -1.0):
            beta = frac * (pi / 2 - al)
            s = 0.3
            x2 = (x[0] + s * cos(th0 + pi + beta), x[1] + s * sin(th0 + pi + beta))
            gain = finagle_val(V, mins, x2, 1e-10) - d
            least_gain = min(least_gain, gain)
            check(gain > 1e-9, "Lemma 3 for f", f"gain {gain} frac {frac}")
            n_f += 1
    print(f"  f: {n_f} shifts of length 0.3, least gain {least_gain:.3e}")


def hull_distance(x, pts):
    best = 1e300
    for i in range(len(pts)):
        for j in range(i, len(pts)):
            ax, ay = pts[i]
            bx, by = pts[j]
            den = (bx - ax) ** 2 + (by - ay) ** 2
            t = 0.0 if den == 0 else max(0.0, min(1.0, ((x[0] - ax) * (bx - ax) + (x[1] - ay) * (by - ay)) / den))
            best = min(best, hypot(x[0] - ax - t * (bx - ax), x[1] - ay - t * (by - ay)))
    inside = len(pts) >= 3 and not any(
        all((q[0] - x[0]) * dx + (q[1] - x[1]) * dy > 1e-12 for q in pts) for dx, dy in DIRS360)
    return 0.0 if inside else best


def lemma4_theorem1(rng):
    section("float: Theorem 1/5 (descents from several starts), Lemma 4 and Step 1 at the minimum, for eps")
    n_games = n_core = n_cov = 0
    worst_spread = 0.0
    least_margin = 1e9
    least_min = 1e9
    largest_core = 0.0
    for g in range(36):
        n = rng.randint(3, 6)
        mins = random_game(n, rng)
        V = random_voters(n, rng)
        ends = []
        for _ in range(3):
            x0 = (rng.uniform(-10, 10), rng.uniform(-10, 10))
            ends.append(eps_descent(V, mins, x0))
        Fmin = min(e for e, _ in ends)
        n_games += 1
        if Fmin < 1e-6:
            n_core += 1
            largest_core = max(largest_core, max(e for e, _ in ends))
            check(all(e < 1e-6 for e, _ in ends), "Theorem 1 (ii): with core points every descent ends at radius 0", str([e for e, _ in ends]))
            for _, x in ends:   # and the end is at a core point: in the convex hull of every winning set
                check(max(hull_distance(x, [V[i] for i in S]) for S in mins) < 1e-2, "the descent ends at a core point")
            continue
        least_min = min(least_min, Fmin)
        best = min(ends)
        spread = max(hypot(x[0] - best[1][0], x[1] - best[1][1]) for _, x in ends)
        worst_spread = max(worst_spread, spread)
        check(spread < 1e-5 and max(e for e, _ in ends) - Fmin < 1e-8, "Theorem 1 (i): all descents end at one point", f"game {g} spread {spread} values {[e for e, _ in ends]}")
        d, x = best
        # Theorem 5: F(x') > F(x) for other points, near and far
        ok = True
        for _ in range(400):
            r = 10 ** rng.uniform(-4, 1.3)
            t = rng.uniform(0, TWO_PI)
            ok &= eps_val(V, mins, (x[0] + r * cos(t), x[1] + r * sin(t))) > d - 1e-9
        check(ok, "Theorem 5: no other point with a value below the local minimum")
        # Lemma 4: every direction e has a critical pair with C_y in {u : e.u <= 0}; Step 1: |y - x| > d
        crit = [(e, y) for e, y, _ in eps_all(V, mins, x) if e >= d - 1e-6]
        cones = []
        for e, y in crit:
            L = hypot(y[0] - x[0], y[1] - x[1])
            least_margin = min(least_margin, L - d)
            check(L > d + 1e-6, "Lemma 4, Step 1: |y - x| > d for a critical pair", f"{L} {d}")
            cones.append((atan2(y[1] - x[1], y[0] - x[0]) + pi, pi / 2 - asin(min(1.0, d / L))))
        covered = all(any(angdiff(TWO_PI * k / 720, c) <= w + 0.01 for c, w in cones) for k in range(720))
        check(covered, "Lemma 4: every direction is covered by a critical pair", f"game {g}, {len(crit)} critical pairs")
        n_cov += 1
        # Step 2: the closed arcs K_y of the critical pairs lie in one open half circle
        arcs = [(c - pi, pi / 2 - w) for c, w in cones]
        # consequence of Lemma 4 (take e = q): the arcs of the critical pairs do not all lie in one open half circle q.u > 0
        check(not any(all(angdiff(TWO_PI * k / 720, c) + w < pi / 2 - 0.01 for c, w in arcs) for k in range(720)),
              "at a minimum the critical arcs do not lie in one open half circle", f"game {g}")
        # (A): no direction u lies in one critical arc and -u in another
        check(all(angdiff(c1 + pi, c2) > w1 + w2 - 1e-6 for c1, w1 in arcs for c2, w2 in arcs), "K and -K are disjoint", f"game {g}")
        # wrong variant of Lemma 4: with one critical pair left out the cover must fail sometimes (counted below)
        if len(cones) >= 2:
            LEFT_OUT.append(all(any(angdiff(TWO_PI * k / 720, c) <= w + 0.01 for c, w in cones[1:]) for k in range(720)))
    print(f"  {n_games} games, 3 starts each; {n_core} with core points (largest end value {largest_core:.1e}); without core: least minimum "
          f"{least_min:.4f}, largest distance between ends {worst_spread:.2e}; Lemma 4 at {n_cov} minima; least |y - x| - d {least_margin:.3f}")
    noticed(any(not t for t in LEFT_OUT), "Lemma 4 with one critical pair left out")


LEFT_OUT: list[bool] = []


def grid_topology(F, xs, ys):
    """Necessary conditions for Theorem 4 on a grid, for a 1-Lipschitz function, free of grid effects:
    (a) all nodes with F <= c lie in one 4-connected component of the nodes with F <= c + sqrt(2) s;
    (b) all nodes with F > c are joined to the frame within the nodes with F > c - sqrt(2) s.
    Returns the number of levels tested and the number of violations."""
    nx, ny = len(xs), len(ys)
    s = xs[1] - xs[0]
    slack = sqrt(2) * s * 1.0000001
    frame_min = min(min(F[0]), min(F[-1]), min(r[0] for r in F), min(r[-1] for r in F))
    fmin = min(min(r) for r in F)
    levels, bad = 0, 0

    def component(start, ok):
        seen = {start}
        stack = [start]
        while stack:
            i, j = stack.pop()
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                if 0 <= a < nx and 0 <= b < ny and (a, b) not in seen and ok(a, b):
                    seen.add((a, b))
                    stack.append((a, b))
        return seen

    top = frame_min - 2 * slack
    for k in range(1, 13):
        c = fmin + (top - fmin) * k / 12
        if c <= fmin:
            continue
        levels += 1
        low = [(i, j) for i in range(nx) for j in range(ny) if F[i][j] <= c]
        if low:
            comp = component(low[0], lambda a, b: F[a][b] <= c + slack)
            bad += any(p not in comp for p in low)
        comp = component((0, 0), lambda a, b: F[a][b] > c - slack)
        bad += any(F[i][j] > c and (i, j) not in comp for i in range(nx) for j in range(ny))
    return levels, bad


def theorem4(rng):
    section("float: Theorem 4 on grids (connected, no holes), for eps and for f; two wrong functions")
    tot_levels = tot_bad = 0
    for _ in range(30):
        n = rng.randint(3, 6)
        mins = random_game(n, rng)
        V = random_voters(n, rng)
        xs = [-14 + 28 * i / 44 for i in range(45)]
        F = [[eps_val(V, mins, (a, b)) for b in xs] for a in xs]
        lv, bad = grid_topology(F, xs, xs)
        tot_levels += lv
        tot_bad += bad
    check(tot_bad == 0, "Theorem 4 for eps on grids", f"{tot_bad} violations")
    print(f"  eps: 30 games, grid 45 x 45, {tot_levels} levels, {tot_bad} violations")
    tot_levels = tot_bad = 0
    for _ in range(3):
        n = rng.choice((3, 5))
        mins = majority(n)
        V = random_voters(n, rng, 6)
        xs = [-10 + 20 * i / 20 for i in range(21)]
        F = [[finagle_val(V, mins, (a, b), 1e-6) for b in xs] for a in xs]
        lv, bad = grid_topology(F, xs, xs)
        tot_levels += lv
        tot_bad += bad
    check(tot_bad == 0, "Theorem 4 for f on grids", f"{tot_bad} violations")
    print(f"  f: 3 games (majority rule), grid 21 x 21, {tot_levels} levels, {tot_bad} violations")
    xs = [-14 + 28 * i / 44 for i in range(45)]
    two_wells = [[min(hypot(a + 5, b), hypot(a - 5, b) + 1) for b in xs] for a in xs]
    ring = [[abs(hypot(a, b) - 6) for b in xs] for a in xs]
    noticed(grid_topology(two_wells, xs, xs)[1] > 0, "a function with two local minima passes the grid test")
    noticed(grid_topology(ring, xs, xs)[1] > 0, "a function whose low set is a ring passes the grid test")


def theorem1_finagle(rng):
    section("float: Theorem 1 for f (descents from three starts)")
    worst = 0.0
    for _ in range(2):
        n = rng.choice((3, 5))
        mins = majority(n)
        V = random_voters(n, rng, 6)
        ends = []
        for _ in range(3):
            x0 = (rng.uniform(-6, 6), rng.uniform(-6, 6))
            ends.append(minimise(lambda z: finagle_val(V, mins, z, 1e-8), x0, 1.0, 1e-4, DIRS12))
        best = min(ends)
        spread = max(hypot(x[0] - best[1][0], x[1] - best[1][1]) for _, x in ends)
        worst = max(worst, spread)
        check(spread < 2e-2 and max(e for e, _ in ends) - best[0] < 1e-4, "Theorem 1 for f: the descents end at one point", f"{ends}")
        d, x = best
        ok = True
        for _ in range(150):
            r = 10 ** rng.uniform(-2, 1.0)
            t = rng.uniform(0, TWO_PI)
            ok &= finagle_val(V, mins, (x[0] + r * cos(t), x[1] + r * sin(t)), 1e-7) > d - 1e-4
        check(ok, "Theorem 5 for f: no other point with a value below the minimum found")
    print(f"  f: 2 games, 3 starts each, largest distance between ends {worst:.2e} (pattern search, tolerance 2e-2)")


# ----------------------------------------------------------------------------------------------
# 4. Theorem 2
# ----------------------------------------------------------------------------------------------

def area_formula(V, mins, x, power=2):
    """(6) in the plane: (1/2) * integral of max(r_x(u), 0)^2 du, in closed form on every arc."""
    tot = 0.0
    for vx, vy, R, a, wdt, *_ in star_arcs(V, mins, x, False):
        phi = atan2(vy - x[1], vx - x[0])
        t0, t1 = a - phi, a + wdt - phi
        if power == 2:   # r = 2 R cos(t): (1/2) r^2 = 2 R^2 cos^2 t
            tot += R * R * ((t1 - t0) + (sin(2 * t1) - sin(2 * t0)) / 2)
        else:            # the wrong variant: integral of r
            tot += 2 * R * (sin(t1) - sin(t0))
    return tot


def theorem2(rng):
    section("Theorem 2: (6) against counting, convexity, the equality case (exact), wrong variants")
    for _ in range(4):
        n = rng.randint(3, 5)
        mins = random_game(n, rng)
        V = random_voters(n, rng, 6)
        x = (rng.uniform(-5, 5), rng.uniform(-5, 5))
        R = [hypot(v[0] - x[0], v[1] - x[1]) for v in V]
        K = 360
        lo, hi = -22.0, 22.0
        h = (hi - lo) / K
        cnt = sum(in_win(V, mins, R, (lo + (i + 0.5) * h, lo + (j + 0.5) * h)) for i in range(K) for j in range(K))
        area = cnt * h * h
        want = area_formula(V, mins, x)
        check(abs(area - want) < 0.02 * max(1.0, want), "(6) in the plane against counting squares", f"{area} {want}")
        if want > 1:
            noticed(abs(area - area_formula(V, mins, x, 1)) > 0.02 * want, "(6) with the first power of r")
    # (6) in space: integral over the sphere against counting cubes
    V3 = [(float(rng.randint(-5, 5)), float(rng.randint(-5, 5)), float(rng.randint(-5, 5))) for _ in range(5)]
    mins = majority(5)
    x3 = (0.5, -0.25, 1.0)
    tot = 0.0
    NT, NP = 160, 320
    for a in range(NT):
        th = pi * (a + 0.5) / NT
        for b in range(NP):
            ph = TWO_PI * (b + 0.5) / NP
            u = (sin(th) * cos(ph), sin(th) * sin(ph), cos(th))
            Mu = sorted(dot(v, u) for v in V3)[2]   # the median
            r = 2 * (Mu - dot(x3, u))
            if r > 0:
                tot += r ** 3 * sin(th)
    vol_formula = tot * (pi / NT) * (TWO_PI / NP) / 3
    K = 64
    lo, hi = -16.0, 16.0
    h = (hi - lo) / K
    R2 = [sq(v, x3) for v in V3]
    cnt = 0
    for i in range(K):
        for j in range(K):
            for k in range(K):
                z = (lo + (i + 0.5) * h, lo + (j + 0.5) * h, lo + (k + 0.5) * h)
                cnt += sum(sq(v, z) < r2 for v, r2 in zip(V3, R2)) >= 3
    vol_count = cnt * h ** 3
    check(abs(vol_formula - vol_count) < 0.03 * vol_count, "(6) in space against counting cubes", f"{vol_formula} {vol_count}")
    print(f"  (6) in space: formula {vol_formula:.2f}, counted {vol_count:.2f}")
    # convexity of vol, and one strong point
    gaps = []
    for _ in range(60):
        n = rng.randint(3, 6)
        mins = random_game(n, rng)
        V = random_voters(n, rng)
        x0 = (rng.uniform(-9, 9), rng.uniform(-9, 9))
        x1 = (rng.uniform(-9, 9), rng.uniform(-9, 9))
        mid = ((x0[0] + x1[0]) / 2, (x0[1] + x1[1]) / 2)
        gap = (area_formula(V, mins, x0) + area_formula(V, mins, x1)) / 2 - area_formula(V, mins, mid)
        gaps.append(gap)
        check(gap >= -1e-9, "Theorem 2: vol is midpoint convex", str(gap))
    for _ in range(6):
        n = rng.choice((3, 5))
        mins = majority(n)
        V = random_voters(n, rng)
        ends = [minimise(lambda z: area_formula(V, mins, z), (rng.uniform(-8, 8), rng.uniform(-8, 8)), 1.0, 1e-7) for _ in range(3)]
        best = min(ends)
        spread = max(hypot(x[0] - best[1][0], x[1] - best[1][1]) for _, x in ends)
        check(spread < 1e-3, "Theorem 2: descents on vol end at one point", f"{spread}")
    # equality case, exact: g(t) = max(t, 0)^m; for m >= 2, g((t0 + t1)/2) < (g(t0) + g(t1))/2 unless t0 = t1 or both <= 0
    def g(t, m):
        return max(t, Fr(0)) ** m
    strict_m1_fails = 0
    for _ in range(4000):
        t0 = Fr(rng.randint(-50, 50), rng.randint(1, 9))
        t1 = Fr(rng.randint(-50, 50), rng.randint(1, 9))
        for m in (2, 3, 4, 7):
            lhs, rhs = g((t0 + t1) / 2, m), (g(t0, m) + g(t1, m)) / 2
            if t0 == t1 or (t0 <= 0 and t1 <= 0):
                check(lhs == rhs, "equality case: equality when t0 = t1 or both <= 0")
            else:
                check(lhs < rhs, "equality case: strict inequality otherwise", f"{t0} {t1} {m}")
        if t0 != t1 and t0 >= 0 and t1 >= 0:
            strict_m1_fails += g((t0 + t1) / 2, 1) == (g(t0, 1) + g(t1, 1)) / 2
    noticed(strict_m1_fails > 0, "the strict inequality of the equality case for m = 1")
    # with core points the strong points are the core points: two voters, majority rule (both must agree)
    V = [(0.0, 0.0), (4.0, 0.0)]
    mins = majority(2)
    check(area_formula(V, mins, (1.0, 0.0)) == 0.0 and area_formula(V, mins, (3.0, 0.0)) == 0.0 and area_formula(V, mins, (1.0, 0.5)) > 0,
          "two voters: every point between them has an empty win set")
    print(f"  convexity gaps: least {min(gaps):.3e}")


# ----------------------------------------------------------------------------------------------
# 5. Theorem 3 (exact)
# ----------------------------------------------------------------------------------------------

PREC = 10 ** 30


def root_bounds(n: Fr) -> tuple[Fr, Fr]:
    """Fractions lo <= sqrt(n) <= hi, 30 digits apart."""
    num = n.numerator * n.denominator * PREC * PREC
    lo = isqrt(num)
    hi = lo if lo * lo == num else lo + 1
    return Fr(lo, n.denominator * PREC), Fr(hi, n.denominator * PREC)


def gain_bounds(v, x, y):
    """Bounds for |v - x| - |v - y| with exact fractions."""
    lx, hx = root_bounds(sq(v, x))
    ly, hy = root_bounds(sq(v, y))
    return lx - hy, hx - ly


def theorem3_part_a(rec, rng):
    section("exact: Theorem 3, Part A ((8), the triangle of vectors w, the conclusion at random points)")
    V = [tuple(Fr(t) for t in v) for v in rec["voters"]]
    want = {(-96, 0, 40), (-96, 0, -40), (48, 84, 40), (48, 84, -40), (48, -84, 40), (48, -84, -40), (8, 0, 0), (-4, 7, 0), (-4, -7, 0)}
    check({tuple(v) for v in rec["voters"]} == want and len(rec["voters"]) == 9, "the nine voters of the record are those of Theorem 3")
    a = Fr(*rec["radius"])
    check(a == Fr(93, 20), "a = 93/20")
    cu = rec["centre_unit"]
    Y = [tuple(Fr(t, cu) for t in y) for y in rec["centres"]]
    check(Y == [(Fr(113, 10), 0, 0), (Fr(-561, 100), 10, 0), (Fr(-59, 10), Fr(-491, 50), 0)], "the three centres are those of PROOF.md")
    zero = (Fr(0),) * 3

    def sets_for(radius):
        out = []
        for y in Y:
            S = []
            for i, v in enumerate(V):
                lo, hi = gain_bounds(v, zero, y)      # |v| - |v - y|
                assert lo >= radius or hi < radius, "undecided"
                if lo >= radius:
                    S.append(i)
            out.append(S)
        return out

    sets = sets_for(a)
    margins = []
    for k, S in enumerate(sets):
        check(len(S) >= 5, f"(8): five voters for centre {k + 1}", str(S))
        margins.append(min(float(gain_bounds(V[i], zero, Y[k])[0] - a) for i in S))
        print(f"  centre {k + 1}: voters {[rec['voters'][i] for i in S]}, least margin {margins[-1]:.6f}")
    noticed(any(len(S) < 5 for S in sets_for(Fr(4651, 1000))), "(8) with a = 4.651")
    # the triangle {w : w.y_k <= a for k = 1, 2, 3}
    P = [(y[0], y[1]) for y in Y]
    dets = [P[i][0] * P[(i + 1) % 3][1] - P[i][1] * P[(i + 1) % 3][0] for i in range(3)]
    check(all(d > 0 for d in dets) or all(d < 0 for d in dets), "0 is inside the triangle y1 y2 y3")
    worst = Fr(0)
    for i in range(3):
        (p1, p2), (q1, q2) = P[i], P[(i + 1) % 3]
        det = p1 * q2 - p2 * q1
        w = (a * (q2 - p2) / det, a * (p1 - q1) / det)       # solves w.p = w.q = a
        check(w[0] * p1 + w[1] * p2 == a and w[0] * q1 + w[1] * q2 == a, "corner of the triangle of vectors w")
        r1, r2 = P[(i + 2) % 3]
        check(w[0] * r1 + w[1] * r2 <= a, "the corner satisfies the third inequality")
        n2 = w[0] ** 2 + w[1] ** 2
        check(n2 < 1, "the corner lies inside the unit circle", str(float(n2)))
        check(n2 == a * a * sq(P[i], P[(i + 1) % 3]) / det ** 2, "|w| = a |y_j - y_k| / |det(y_j, y_k)|")
        worst = max(worst, n2)
    print(f"  largest |w|^2 at a corner: {float(worst):.6f}")
    # directly: for rational unit vectors w some k has w.y_k >= a
    for _ in range(3000):
        p, q = rng.randint(-60, 60), rng.randint(-60, 60)
        if p == 0 and q == 0:
            continue
        w = (Fr(p * p - q * q, p * p + q * q), Fr(2 * p * q, p * p + q * q))
        check(max(w[0] * y[0] + w[1] * y[1] for y in P) >= a, "a unit vector w with w.y_k < a for all k")
    noticed(max(Fr(-1) * y[0] for y in P) < Fr(6), "the triangle for a = 6 (direction (-1, 0) would not be covered)")
    # the conclusion of Part A at random rational points x of the plane x3 = 0, exactly:
    # some k has five voters v with |v - x| - |v - (x + y_k)| >= a
    for _ in range(1500):
        scale = rng.choice((1, 1, 10, 100))
        x = (Fr(rng.randint(-2000, 2000), 100) * scale / 10, Fr(rng.randint(-2000, 2000), 100) * scale / 10, Fr(0))
        best = 0
        for y in Y:
            xy = tuple(p + q for p, q in zip(x, y))
            best = max(best, sum(gain_bounds(v, x, xy)[0] >= a for v in V))
        check(best >= 5, "Part A at a point of the plane", str(x))
    # wrong variant: off the plane the three centres do not give the bound at p = (0, 0, 4)
    p = tuple(Fr(t) for t in rec["point"])
    best = 0
    for y in Y:
        xy = tuple(s + t for s, t in zip(p, y))
        best = max(best, sum(gain_bounds(v, p, xy)[1] >= a for v in V))
    noticed(best < 5, "Part A at the point (0, 0, 4), which is not in the plane")


def cover_check(voters, p, a, half, unit, tree, witnesses):
    """Part B with my own walk through the tree. All lengths in units of 1/unit; a is a fraction.
    Returns (dead, witnessed, problems)."""
    P = tuple(t * unit for t in p)
    VS = [tuple(t * unit for t in v) for v in voters]
    R2 = [sq(P, v) for v in VS]
    problems = []
    for v, r2 in zip(voters, R2):
        for t in v:  # the ball about v through p lies in the cube: |t| + |p - v| <= half
            if not (half >= abs(t) and (half - abs(t)) ** 2 * unit * unit >= r2):
                problems.append("first cube too small")
    state = {"pos": 0, "wit": 0, "dead": 0, "seen": 0, "vol": 0}
    a2 = a * a * unit * unit

    def walk(c, h):
        if state["pos"] >= len(tree):
            problems.append("tree ends early")
            return
        letter = tree[state["pos"]]
        state["pos"] += 1
        if letter == "s":
            if h % 2:
                problems.append("odd half side")
                return
            g = h // 2
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        walk((c[0] + sx * g, c[1] + sy * g, c[2] + sz * g), g)
            return
        state["vol"] += (2 * h) ** 3
        if letter == "d":
            far = 0
            for v, r2 in zip(VS, R2):
                near = tuple(min(max(t, s - h), s + h) for t, s in zip(v, c))   # nearest point of the cube to v
                far += sq(near, v) >= r2
            if far < 5:
                problems.append("a cube marked d may meet Win(p)")
            state["dead"] += 1
        elif letter == "w":
            if state["wit"] >= len(witnesses):
                problems.append("witness missing")
                return
            z = tuple(witnesses[state["wit"]])
            state["wit"] += 1
            if sum(sq(z, v) >= r2 for v, r2 in zip(VS, R2)) < 5:
                problems.append("a witness beats p")
            far2 = sum(max(abs(t - (s - h)), abs(t - (s + h))) ** 2 for t, s in zip(z, c))   # farthest corner
            if not far2 < a2:
                problems.append("a witness is too far from a corner of its cube")
            state["seen"] += 1
        else:
            problems.append("unknown letter")

    walk((0, 0, 0), half * unit)
    if state["pos"] != len(tree):
        problems.append("letters left over")
    if state["wit"] != len(witnesses):
        problems.append("witnesses left over")
    if state["vol"] != (2 * half * unit) ** 3:
        problems.append("the cubes do not fill the first cube")
    return state["dead"], state["seen"], problems


def theorem3_part_b(rec):
    section("exact: Theorem 3, Part B (my own walk through the list of cubes), wrong variants")
    voters = [tuple(v) for v in rec["voters"]]
    p = tuple(rec["point"])
    a = Fr(*rec["radius"])
    half, unit, tree, wit = rec["half_side"], rec["unit"], rec["tree"], rec["witnesses"]
    check(all(type(t) is int for z in wit for t in z) and all(len(z) == 3 for z in wit), "witnesses are whole-number triples")
    dead, seen, problems = cover_check(voters, p, a, half, unit, tree, wit)
    check(not problems, "Part B: the list of cubes", str(problems[:3]))
    check((dead, seen) == (588, 652), "588 cubes of the first kind and 652 of the second", f"{dead} {seen}")
    check(tree.count("s") * 7 + 1 == dead + seen, "leaves = 7 * splits + 1")
    print(f"  cubes: {dead} without a point of Win(p), {seen} with a witness, {tree.count('s')} splits; half side {half}, unit 1/{unit}")
    noticed(bool(cover_check(voters, (0, 0, 0), a, half, unit, tree, wit)[2]), "Part B at the point (0, 0, 0)")
    noticed(bool(cover_check(voters, p, Fr(23, 5), half, unit, tree, wit)[2]), "Part B with the radius 4.6")
    noticed(bool(cover_check(voters, p, a, half // 2, unit, tree, wit)[2]), "Part B with the first cube of half side 128")
    i = tree.index("w")
    noticed(bool(cover_check(voters, p, a, half, unit, tree[:i] + "d" + tree[i + 1:], wit)[2]), "Part B with a witness cube called empty")
    i = tree.rindex("d")
    noticed(bool(cover_check(voters, p, a, half, unit, tree[:i] + "w" + tree[i + 1:], wit)[2]), "Part B with an empty cube called witnessed")
    noticed(bool(cover_check(voters, p, a, half, unit, tree[:-1], wit)[2]), "Part B with the last cube left out")
    noticed(bool(cover_check(voters, p, a, half, unit, tree, wit[:-1])[2]), "Part B with the last witness left out")
    moved = [list(z) for z in wit]
    moved[0][0] += 8 * unit
    noticed(bool(cover_check(voters, p, a, half, unit, tree, moved)[2]), "Part B with a witness moved by 8")
    shifted = voters[:-1] + [(-4, -7, 1)]
    noticed(bool(cover_check(shifted, p, a, half, unit, tree, wit)[2]), "Part B with one voter moved by 1")


def attack_part_b(rec, rng):
    section("float: an attack on Theorem 3 by search (lower bounds for eps, hence for f, at 0 and at (0, 0, 4))")
    V = [tuple(float(t) for t in v) for v in rec["voters"]]
    a = rec["radius"][0] / rec["radius"][1]
    dirs = [(dx, dy, dz) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) if (dx, dy, dz) != (0, 0, 0)]

    def best_fifth(x, starts):
        R = [sqrt(sq(v, x)) for v in V]

        def g5(y):   # the fifth largest of |v - x| - |v - y|: five voters gain at least this much, so eps(x) >= g5(y)
            return sorted((r - sqrt(sq(v, y)) for v, r in zip(V, R)), reverse=True)[4]

        top = (-1e9, None)
        for y in starts:
            val, step = g5(y), 2.0
            while step > 1e-7:
                for d in dirs:
                    yn = (y[0] + step * d[0], y[1] + step * d[1], y[2] + step * d[2])
                    vn = g5(yn)
                    if vn > val + 1e-14:
                        y, val = yn, vn
                        break
                else:
                    step /= 2
            top = max(top, (val, y))
        return top

    for x, label in (((0.0, 0.0, 0.0), "0"), (tuple(float(t) for t in rec["point"]), "p")):
        starts = [(x[0] + rng.gauss(0, 12), x[1] + rng.gauss(0, 12), x[2] + rng.gauss(0, 8)) for _ in range(120)]
        val, y = best_fifth(x, starts)
        print(f"  at {label}: largest fifth gain found {val:.4f} at y = ({y[0]:.3f}, {y[1]:.3f}, {y[2]:.3f})")
        if label == "0":
            check(val >= a, "the search finds eps(0) >= 93/20, as Part A says", str(val))
        else:
            check(val < a, "the search finds no y that shows eps(p) >= 93/20", str(val))


def step_to_rm(rec, rng):
    section("exact: the step to R^m, more voters")
    V3 = [tuple(Fr(t) for t in v) for v in rec["voters"]]
    V4 = [v + (Fr(0),) for v in V3]
    mins = majority(9)
    n = both = 0
    for _ in range(3000):
        x = tuple(Fr(rng.randint(-30, 30), rng.randint(1, 3)) for _ in range(3))
        z = tuple(Fr(rng.randint(-30, 30), rng.randint(1, 3)) for _ in range(3))
        t = Fr(rng.randint(-20, 20), rng.randint(1, 4))
        up = beats(V4, mins, z + (t,), x + (Fr(0),))
        down = beats(V3, mins, z, x)
        check((not up) or down, "if z + y' beats x in R^4 then z beats x in R^3")
        n += 1
        both += up
    print(f"  embedding: {n} cases, {both} with z + y' beating x")
    for h in range(1, 6):
        for k in range(10):
            check((2 * k * h > 9 * h) == (k >= 5), "9h voters: more than half iff at least five places")


# ----------------------------------------------------------------------------------------------
# 6. section 5: the printed example
# ----------------------------------------------------------------------------------------------

TOVEY_VOTERS = [(4000, 8000), (6000, 3000), (11000, 14000), (1000, 5000), (9000, 2500)]   # units of 1/1000
TABLE = [   # x, printed eps, y, three voters with printed |v - x| and |v - y|, eps "computed" in PROOF.md
    ((5504, 4998), 261, (3750, 7500), [((4000, 8000), 3358, 559), ((11000, 14000), 10547, 9737), ((1000, 5000), 4504, 3717)], 0.7988),
    ((6065, 5935), 235, (5250, 3500), [((6000, 3000), 2936, 901), ((1000, 5000), 5151, 4507), ((9000, 2500), 4518, 3881)], 0.6436),
    ((5469, 4525), 251, (3500, 7500), [((4000, 8000), 3773, 707), ((11000, 14000), 10971, 9925), ((1000, 5000), 4494, 3536)], 1.0059),
]


def fr_pt(p):
    return tuple(Fr(t, 1000) for t in p)


def three_discs_meet(c, r, steps):
    """The test of Tovey (2010), section 3, for three open discs; steps = 2 stops after steps 1 and 2.
    Step 4 is read as: the point of circle i nearest to the third centre lies in the other circle."""
    d = [[hypot(c[i][0] - c[j][0], c[i][1] - c[j][1]) for j in range(3)] for i in range(3)]
    if min(r) < 0:
        return False
    for i, j in ((0, 1), (0, 2), (1, 2)):
        if d[i][j] >= r[i] + r[j]:
            return False
    for k in range(3):
        i, j = [t for t in range(3) if t != k]
        if d[k][i] < r[i] and d[k][j] < r[j]:
            return True
    if steps == 2:
        return False
    for i, j in ((0, 1), (0, 2), (1, 2)):   # a disc inside another: then two discs decide, and they meet
        if d[i][j] + r[i] <= r[j] or d[i][j] + r[j] <= r[i]:
            return True
    # step 3: the two points where circles 0 and 1 cross
    ca = (r[1] ** 2 + d[0][1] ** 2 - r[0] ** 2) / (2 * r[1] * d[0][1])
    sa = sqrt(max(0.0, 1 - ca * ca))
    x1, y1 = (c[0][0] - c[1][0]) * r[1] / d[0][1], (c[0][1] - c[1][1]) * r[1] / d[0][1]
    for sgn in (1, -1):
        ex, ey = c[1][0] + ca * x1 + sgn * sa * y1, c[1][1] + ca * y1 - sgn * sa * x1
        if hypot(ex - c[2][0], ey - c[2][1]) < r[2]:
            return True
    # step 4
    for i, j in ((1, 0), (0, 1)):
        px, py = c[i][0] + (c[2][0] - c[i][0]) * r[i] / d[i][2], c[i][1] + (c[2][1] - c[i][1]) * r[i] / d[i][2]
        if hypot(px - c[j][0], py - c[j][1]) < r[j]:
            return True
    return False


def eps_by_bisection(V, x, steps):
    R = [hypot(v[0] - x[0], v[1] - x[1]) for v in V]
    lo, hi = 0.0, 100.0
    for _ in range(60):
        mid = (lo + hi) / 2
        beaten = any(three_discs_meet([V[i] for i in T], [R[i] - mid for i in T], steps) for T in combinations(range(len(V)), 3))
        if beaten:
            lo = mid
        else:
            hi = mid
    return hi


def section5(plane, rng):
    section("section 5: the example of Tovey (2010) with five voters (exact table, float values)")
    check([tuple(v) for v in plane["voters"]] == TOVEY_VOTERS and plane["unit"] == 1000, "plane_example.json has the five voters of the paper")
    VQ = [fr_pt(v) for v in TOVEY_VOTERS]
    Vf = [(v[0] / 1000, v[1] / 1000) for v in TOVEY_VOTERS]
    mins = majority(5)
    for x, printed, y, rows, computed in TABLE:
        xq, yq = fr_pt(x), fr_pt(y)
        diffs = []
        for v, dx, dy in rows:
            vq = fr_pt(v)
            lx, hx = root_bounds(sq(vq, xq))
            ly, hy = root_bounds(sq(vq, yq))
            check(abs(lx - Fr(dx, 1000)) <= Fr(1, 2000) and abs(ly - Fr(dy, 1000)) <= Fr(1, 2000), "a printed distance of the table of section 5", f"{v} {float(lx)} {float(ly)}")
            diffs.append(lx - hy)
        check(min(diffs) > Fr(printed, 1000) * 2, "the least of the three differences is more than twice the value printed in the paper", str(float(min(diffs))))
        # so by the definition eps(x) >= min(diffs): three of five voters gain at least that much at y
        gains = sorted((gain_bounds(v, xq, yq)[0] for v in VQ), reverse=True)
        check(gains[2] == min(diffs), "these three voters are the three who gain most at y")
        xf = (x[0] / 1000, x[1] / 1000)
        e = eps_val(Vf, mins, xf)
        check(abs(e - computed) < 6e-5, "the value 'eps(x), computed' of the table", f"{e}")
        check(float(min(diffs)) <= e + 1e-9, "the lower bound of the table is below the value computed")
        e4 = eps_by_bisection(Vf, xf, 4)
        e2 = eps_by_bisection(Vf, xf, 2)
        check(abs(e4 - e) < 1e-9, "the four-step test of the paper gives the same value as my evaluator", f"{e4} {e}")
        check(int(e2 * 1000) == printed, "steps 1 and 2 alone give the printed value, cut after three digits", f"{e2}")
        # the same number, exactly: the best that y = one of the voters can do (third largest gain)
        best_lo, best_hi = Fr(-10**6), Fr(-10**6)
        for w in VQ:
            b = sorted((gain_bounds(v, xq, w) for v in VQ), reverse=True)[2]
            best_lo, best_hi = max(best_lo, b[0]), max(best_hi, b[1])
        check(Fr(printed, 1000) <= best_lo and best_hi < Fr(printed + 1, 1000), "exactly: with y restricted to the five voters the value is the printed one", f"{float(best_lo)}")
        check(abs(float(best_lo) - e2) < 1e-9, "steps 1 and 2 alone amount to y restricted to the voters")
        print(f"  x = ({xf[0]}, {xf[1]}): printed {printed / 1000}, least difference of the table {float(min(diffs)):.4f}, eps {e:.4f}, "
              f"four steps {e4:.4f}, steps 1-2 only {e2:.4f}")
    # the record: lower bounds, upper bounds, the midpoint
    for row in plane["lower"]:
        xq, yq, b = fr_pt(row["x"]), fr_pt(row["y"]), Fr(row["bound"], 1000)
        check(sum(gain_bounds(v, xq, yq)[0] >= b for v in VQ) >= 3, "a lower bound of plane_example.json", str(row))
        check(eps_val(Vf, mins, (float(xq[0]), float(xq[1]))) >= float(b), "float value above the recorded lower bound")
    check([tuple(r["x"]) for r in plane["lower"][:3]] == [t[0] for t in TABLE] and [r["bound"] for r in plane["lower"]] == [798, 643, 1005, 4415],
          "the record has the three places of the paper and the bounds 0.798, 0.643, 1.005, 4.415")
    for row in plane["upper"]:
        xq, b = fr_pt(row["x"]), Fr(row["bound"], 1000)
        ok = True
        for T in combinations(VQ, 3):
            ok &= any(root_bounds(sq(v, xq))[1] + root_bounds(sq(w, xq))[1] - root_bounds(sq(v, w))[0] <= 2 * b for v, w in combinations(T, 2))
        check(ok, "an upper bound of plane_example.json", str(row))
        e = eps_val(Vf, mins, (float(xq[0]), float(xq[1])))
        check(e <= float(b) + 1e-9, "float value below the recorded upper bound", f"{e}")
        print(f"  eps{tuple(float(t) for t in xq)} = {e:.4f} <= {float(b)}")
    (p, q), mid = [r["x"] for r in plane["upper"]], plane["lower"][3]["x"]
    check([p[0] + q[0], p[1] + q[1]] == [2 * mid[0], 2 * mid[1]] and 2 * 4415 > 3521 + 5221, "midpoint and 4.415 > (3.521 + 5.221)/2 = 4.371")
    emid = eps_val(Vf, mins, (mid[0] / 1000, mid[1] / 1000))
    print(f"  eps(2, 0.5) = {emid:.4f}; so eps is not convex")
    # wrong variants for the exact bounds
    xq = fr_pt((5504, 4998))
    noticed(sum(gain_bounds(v, xq, fr_pt((3752, 7481)))[0] >= Fr(800, 1000) for v in VQ) < 3, "the lower bound 0.800 at the first place")
    xq = fr_pt((2000, 2000))
    bad = all(any(root_bounds(sq(v, xq))[1] + root_bounds(sq(w, xq))[1] - root_bounds(sq(v, w))[0] <= 2 * Fr(3519, 1000) for v, w in combinations(T, 2)) for T in combinations(VQ, 3))
    noticed(not bad, "the upper bound 3.519 at (2, 2)")
    # the only local minimum
    ends = []
    for x0 in [(t[0][0] / 1000, t[0][1] / 1000) for t in TABLE] + [(6.2, 6.4), (2.0, 2.0), (9.0, 9.0), (5.0, 1.0), (12.0, 3.0)]:
        ends.append(eps_descent(Vf, mins, x0))
    best = min(ends)
    spread = max(hypot(x[0] - best[1][0], x[1] - best[1][1]) for _, x in ends)
    check(spread < 1e-5, "descents from the three printed places and five others end at one point", f"{ends}")
    check(abs(best[0] - 0.44254) < 6e-6 and hypot(best[1][0] - 5.1784, best[1][1] - 5.7557) < 6e-5, "the minimum is near (5.1784, 5.7557) with value 0.44254", str(best))
    print(f"  least eps {best[0]:.7f} at ({best[1][0]:.6f}, {best[1][1]:.6f}); all eight descents end within {spread:.1e}")
    for x, printed, _, _, _ in TABLE:
        xf = (x[0] / 1000, x[1] / 1000)
        e0 = eps_val(Vf, mins, xf)
        t = atan2(best[1][1] - xf[1], best[1][0] - xf[0])
        e1 = eps_val(Vf, mins, (xf[0] + 0.01 * cos(t), xf[1] + 0.01 * sin(t)))
        check(e1 < e0 - 1e-4, "a printed place is not a local minimum of eps: the value falls towards the true minimum", f"{e0} {e1}")
    # fine grid around the places: grid test of Theorem 4 for this example
    xs = [3.0 + 5.0 * i / 100 for i in range(101)]
    F = [[eps_val(Vf, mins, (a, b)) for b in xs] for a in xs]
    lv, bad = grid_topology(F, xs, xs)
    check(bad == 0 and lv > 0, "level sets of eps for the five voters on a 101 x 101 grid: connected, no holes", f"{bad}")
    strict = 0
    for i in range(1, 100):
        for j in range(1, 100):
            strict += all(F[i][j] < F[i + a][j + b] for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0))
    check(strict == 1, "exactly one strict local minimum on the 101 x 101 grid over [3, 8]^2", str(strict))
    # information: with steps 1 and 2 only the printed places are not local minima either; the value falls at unit rate
    falls = 0
    for x, printed, _, _, _ in TABLE:
        xf = (x[0] / 1000, x[1] / 1000)
        base = eps_by_bisection(Vf, xf, 2)
        falls += min(eps_by_bisection(Vf, (xf[0] + 0.001 * dx, xf[1] + 0.001 * dy), 2) for dx, dy in DIRS16) < base - 5e-4
    check(falls == 3, "with steps 1 and 2 only, the value still falls next to each printed place", str(falls))
    print(f"  grid: {lv} levels, {bad} violations, {strict} strict local minimum; with steps 1 and 2 only the value falls next to {falls} of 3 printed places")


# ----------------------------------------------------------------------------------------------

def main() -> int:
    rng = random.Random(20261228)
    with open(DATA + "result.json") as fh:
        rec = json.load(fh)
    with open(DATA + "plane_example.json") as fh:
        plane = json.load(fh)
    exact_formulas(rng)
    lemmas_1_2(rng)
    growth_and_lipschitz(rng)
    literature_examples(rng)
    core_points(rng)
    lemma3(rng)
    lemma4_theorem1(rng)
    theorem4(rng)
    theorem1_finagle(rng)
    theorem2(rng)
    theorem3_part_a(rec, rng)
    theorem3_part_b(rec)
    attack_part_b(rec, rng)
    step_to_rm(rec, rng)
    section5(plane, rng)
    print(f"[{time.time() - T0:6.1f}s] done; wrong variants noticed: {NOTICED}")
    print(f"CHECKS {CHECKS} FAILURES {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    T0 = time.time()
    raise SystemExit(main())
