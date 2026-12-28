"""Referee's own tests of PROOF.md (polygon_squared_distances). Imports nothing from the problem folder.

Each block tests formulas from the definitions (points, centroid, perimeter), not from the printed formula.
Exact blocks use Fraction / int / sympy; numeric blocks use floats with stated tolerances.
"""

from __future__ import annotations

import itertools
import math
import random
import sys
import time
from fractions import Fraction as Fr
from math import isqrt

import numpy as np
import sympy as sp

T0 = time.time()
FAILS: list[str] = []


def check(cond: bool, msg: str) -> None:
    if not cond:
        FAILS.append(msg)
        print("  FAIL:", msg, flush=True)


def done(name: str, extra: str = "") -> None:
    print(f"[{time.time() - T0:6.1f}s] {name} {extra}", flush=True)


# ---------------------------------------------------------------- definitions
def S_def(points):
    """Sum of squared distances from the centroid (any number type)."""
    n = len(points)
    gx = sum(p[0] for p in points) / n
    gy = sum(p[1] for p in points) / n
    return sum((p[0] - gx) ** 2 + (p[1] - gy) ** 2 for p in points)


def T_def(points):
    return sum((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 for p, q in itertools.combinations(points, 2))


def per_float(poly):
    return sum(math.dist(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def bound(n):
    return Fr(n * n - 1, 8 * n * n)  # for S with P = 1


# ---------------------------------------------------------------- block 1: section 1 identities (exact)
def block1():
    rng = random.Random(11)
    for _ in range(2000):
        n = rng.randint(2, 9)
        pts = [(Fr(rng.randint(-50, 50), rng.randint(1, 7)), Fr(rng.randint(-50, 50), rng.randint(1, 7))) for _ in range(n)]
        S = S_def(pts)
        check(T_def(pts) == n * S, "T_n = n S")
        z = (Fr(rng.randint(-50, 50), 3), Fr(rng.randint(-50, 50), 5))
        g = (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n)
        lhs = sum((p[0] - z[0]) ** 2 + (p[1] - z[1]) ** 2 for p in pts)
        check(lhs == S + n * ((z[0] - g[0]) ** 2 + (z[1] - g[1]) ** 2), "sum|x-z|^2 = S + n|z-g|^2")
    # k = 2: n points on a segment of length 1/2 (perimeter 1 by the convention), both ends occupied
    for _ in range(3000):
        n = rng.randint(2, 12)
        pts = [(Fr(0), Fr(0)), (Fr(1, 2), Fr(0))] + [(Fr(rng.randint(0, 500), 1000), Fr(0)) for _ in range(n - 2)]
        check(S_def(pts) >= Fr(1, 8), "k = 2: S >= 1/8")
        check(Fr(1, 8) > bound(n), "1/8 > (1 - 1/n^2)/8")
    done("block 1: T=nS, parallel-axis identity, k=2 (exact, 5000 cases)")


# ---------------------------------------------------------------- block 2: section 2 (exact)
def block2():
    # polynomial identities
    t1, t2, x, y, d, c, n, q = sp.symbols("t1 t2 x y d c n q", real=True)
    u = t1 - t2
    cc = t1 + t2
    e1 = sp.expand((t1 - x) ** 2 + (t2 + x) ** 2 + x**2 - (cc**2 / 2 + u**2 / 6) - 3 * (x - u / 3) ** 2)
    check(e1 == 0, "a^2+b^2+x^2 = c^2/2+u^2/6+3(x-u/3)^2")
    e2 = sp.simplify((n - 1) * d**2 + (y - d) ** 2 - (1 - 1 / n) * y**2 - n * (d - y / n) ** 2)
    check(e2 == 0, "(n-1)d^2+(y-d)^2 = (1-1/n)y^2 + n(d-y/n)^2")
    check(sp.expand(c**2 / 2 + (1 - c) ** 2 / 6 - sp.Rational(1, 8) - sp.Rational(2, 3) * (c - sp.Rational(1, 4)) ** 2) == 0, "end u^2=R^2")
    check(sp.expand(c**2 / 2 + q * (1 - 2 * c) / 4 - (c - q / 2) ** 2 / 2 - q * (2 - q) / 8) == 0, "end u=0")
    check(sp.simplify((1 - 1 / n) * (2 - (1 - 1 / n)) - (1 - 1 / n**2)) == 0, "q(2-q) = 1-1/n^2")

    rng = random.Random(22)
    cnt = 0
    for _ in range(6000):
        # rational triangle v1=(0,0), v2=(c,0), v3=(t1,y) with rational side lengths
        s = Fr(rng.randint(1, 60), rng.randint(1, 60))
        t = Fr(rng.randint(1, 60), rng.randint(1, 60))
        yy = Fr(rng.randint(1, 40), rng.randint(1, 9))
        a1 = yy * (1 - s * s) / (2 * s)
        h1 = yy * (1 + s * s) / (2 * s)
        a2 = yy * (1 - t * t) / (2 * t)
        h2 = yy * (1 + t * t) / (2 * t)
        base = a1 + a2
        if base <= 0:
            continue
        v1, v2, v3 = (Fr(0), Fr(0)), (base, Fr(0)), (a1, yy)
        check((v3[0] - v1[0]) ** 2 + yy**2 == h1**2 and (v3[0] - v2[0]) ** 2 + yy**2 == h2**2, "rational sides")
        P = base + h1 + h2
        n = rng.randint(3, 15)
        cP, uP = base / P, (a1 - a2) / P
        RP = 1 - cP
        # ellipse formula for y^2 from the coordinates
        check((yy / P) ** 2 == (RP**2 - cP**2) * (1 - uP**2 / RP**2) / 4, "y^2 on the ellipse")
        check(RP**2 - cP**2 == 1 - 2 * cP and cP < Fr(1, 2) and uP**2 <= RP**2, "R^2-c^2 = 1-2c, c<1/2, u^2<=R^2")
        rhs3 = cP**2 / 2 + uP**2 / 6 + (1 - Fr(1, n)) * (1 - 2 * cP) * (1 - uP**2 / RP**2) / 4
        check(rhs3 >= bound(n), "(3) >= (1-1/n^2)/8")
        # the structured configuration: extras at H=(h,0) with the centroid above H
        h = (base + a1) / 3
        if 0 < h < base:
            pts = [v1, v2, v3] + [(h, Fr(0))] * (n - 3)
            gx = sum(p[0] for p in pts) / n
            check(gx == h, "centroid above H")
            check(S_def(pts) / P**2 == rhs3, "(3) is an equality in the structured configuration")
            cnt += 1
        # extras at an arbitrary point of the base: (3) as an inequality
        h = base * Fr(rng.randint(0, 100), 100)
        pts = [v1, v2, v3] + [(h, Fr(0))] * (n - 3)
        check(S_def(pts) / P**2 >= rhs3, "(3) with extras anywhere on the base")
        # extras anywhere on the boundary: Theorem 1 itself, exactly
        sides = [(v1, v2), (v2, v3), (v3, v1)]
        pts = [v1, v2, v3]
        for _ in range(n - 3):
            p0, p1 = sides[rng.randrange(3)]
            lam = Fr(rng.randint(0, 50), 50)
            pts.append((p0[0] + lam * (p1[0] - p0[0]), p0[1] + lam * (p1[1] - p0[1])))
        check(S_def(pts) / P**2 >= bound(n), "(2) on a rational triangle with extras on its sides")
        if n == 3:
            eq = base == h1 == h2
            check((S_def(pts) / P**2 == bound(3)) == eq, "n=3 equality iff equilateral (rational triangles are never equilateral)")
    # exact grid for (3) and its minimum
    for n in range(3, 61):
        qn = 1 - Fr(1, n)
        best = None
        for i in range(0, 200):
            cP = Fr(i, 400)
            RP = 1 - cP
            for j in range(0, 21):
                u2 = RP**2 * Fr(j, 20)
                val = cP**2 / 2 + u2 / 6 + qn * (1 - 2 * cP) * (1 - u2 / RP**2) / 4
                check(val >= bound(n), "(3) grid")
                if best is None or val < best[0]:
                    best = (val, cP, u2)
        # minimiser must be u = 0 and c nearest to (n-1)/(2n) on the grid
        check(best[2] == 0 and abs(best[1] - Fr(n - 1, 2 * n)) <= Fr(1, 400), f"grid minimiser n={n}")
    # the extremal configuration, exactly (only y^2 enters)
    for n in range(3, 201):
        cP = Fr(n - 1, 2 * n)
        y2 = Fr(1, 4 * n)
        leg2 = (cP / 2) ** 2 + y2
        check(leg2 == Fr(n + 1, 4 * n) ** 2, "leg = (n+1)/(4n)")
        check(cP + 2 * Fr(n + 1, 4 * n) == 1, "perimeter 1")
        # points: (-c/2,0),(c/2,0),(0,y), n-3 at origin; y-coordinates are multiples of y
        xs = [-cP / 2, cP / 2, Fr(0)] + [Fr(0)] * (n - 3)
        lam = [Fr(0), Fr(0), Fr(1)] + [Fr(0)] * (n - 3)
        mx, ml = sum(xs) / n, sum(lam) / n
        S = sum((v - mx) ** 2 for v in xs) + y2 * sum((v - ml) ** 2 for v in lam)
        check(S == bound(n), "S at the limit triangle")
        check(ml == Fr(1, n), "d = y/n")
        # distance e from g=(0,y/n) to the leg through (-c/2,0),(0,y): e/y rational
        e_over_y = (cP / 2) * (1 - Fr(1, n)) / Fr(n + 1, 4 * n)
        check(e_over_y == Fr((n - 1) ** 2, n * (n + 1)), "e formula")
        check((e_over_y > Fr(1, n)) == (n >= 4) and (n != 3 or e_over_y == Fr(1, 3)), "e > d iff n >= 4")
    done("block 2: section 2 identities, (3) as equality/inequality, limit triangle (exact)", f"structured cases: {cnt}")


# ---------------------------------------------------------------- block 3: section 3 formulas
def block3():
    a, b, d, m, ell, th = sp.symbols("a b d m ell theta", positive=True)
    x1, y1, x2, y2 = sp.symbols("x1 y1 x2 y2", real=True)
    cr = (x2 - x1) * (d - y1) - (y2 - y1) * (0 - x1)
    dist2 = cr**2 / ((x2 - x1) ** 2 + (y2 - y1) ** 2)
    F = x1**2 + (y1 - d) ** 2 + x2**2 + (y2 - d) ** 2 + m * dist2
    at = {x1: -a, y1: 0, x2: b, y2: 0}
    g1 = [sp.simplify(sp.diff(F, v).subs(at)) for v in (x1, y1)]
    g2 = [sp.simplify(sp.diff(F, v).subs(at)) for v in (x2, y2)]
    c = a + b
    check(sp.simplify(g1[0] + 2 * a) == 0 and sp.simplify(g1[1] + 2 * d + 2 * m * d * b / c) == 0, "grad_1 F")
    check(sp.simplify(g2[0] - 2 * b) == 0 and sp.simplify(g2[1] + 2 * d + 2 * m * d * a / c) == 0, "grad_2 F")
    # grad_1 P with v_k = v_1 + ell (cos th, sin th), v_2 = (b, 0)
    kx, ky = -a + ell * sp.cos(th), ell * sp.sin(th)
    Pp = sp.sqrt((x1 - b) ** 2 + y1**2) + sp.sqrt((x1 - kx) ** 2 + (y1 - ky) ** 2)
    gp = [sp.simplify(sp.diff(Pp, v).subs({x1: -a, y1: 0})) for v in (x1, y1)]
    check(sp.simplify(gp[0] + 1 + sp.cos(th)) == 0 and sp.simplify(gp[1] + sp.sin(th)) == 0, "grad_1 P")
    # consequence used in section 4
    c1, c2, s1, s2 = sp.symbols("c1 c2 s1 s2", real=True)
    aa, bb = (1 + c1) / 2, (1 + c2) / 2
    diff = 2 * d * (1 + m * bb / (aa + bb)) - 2 * d * (1 + m * aa / (aa + bb)) - d * m * (c2 - c1) / (aa + bb)
    check(sp.simplify(diff) == 0, "s1 - s2 = dm(c2-c1)/c")
    check(sp.expand((1 + c1) ** 2 / 2 + (1 - c1**2) / 2 - 1 - c1) == 0, "(1+c)^2/2 + s^2/2 = 1+c")

    # numeric: gradient of P, Euler identity, and what (5) says, on random strictly convex polygons
    rng = random.Random(33)
    worst = 0.0
    for _ in range(400):
        k = rng.randint(3, 9)
        poly = random_convex(rng, k)
        z = (rng.uniform(-1, 1), rng.uniform(-1, 1))
        total = 0.0
        for j in range(k):
            p, v, nx = poly[j - 1], poly[j], poly[(j + 1) % k]
            grad = []
            for i in (0, 1):
                hh = 1e-6
                up = list(poly)
                dn = list(poly)
                up[j] = tuple(v[t] + hh * (t == i) for t in (0, 1))
                dn[j] = tuple(v[t] - hh * (t == i) for t in (0, 1))
                grad.append((per_float(up) - per_float(dn)) / (2 * hh))
            theta = angle_at(p, v, nx)
            worst = max(worst, abs(math.hypot(*grad) - 2 * math.cos(theta / 2)))
            # bisector direction, outward
            bis = unit((unit(sub(v, p))[0] + unit(sub(v, nx))[0], unit(sub(v, p))[1] + unit(sub(v, nx))[1]))
            worst = max(worst, abs(grad[0] - 2 * math.cos(theta / 2) * bis[0]), abs(grad[1] - 2 * math.cos(theta / 2) * bis[1]))
            total += (v[0] - z[0]) * grad[0] + (v[1] - z[1]) * grad[1]
            # if 2(v - z') = grad then z' has distance sin(theta)/2 from both side lines and (v-z').grad = 1+cos(theta)
            zz = (v[0] - grad[0] / 2, v[1] - grad[1] / 2)
            worst = max(worst, abs(line_dist(zz, p, v) - math.sin(theta) / 2), abs(line_dist(zz, v, nx) - math.sin(theta) / 2))
            worst = max(worst, abs((v[0] - zz[0]) * grad[0] + (v[1] - zz[1]) * grad[1] - 1 - math.cos(theta)))
        worst = max(worst, abs(total - per_float(poly)) / per_float(poly))
    check(worst < 1e-6, f"grad P / Euler / (5): worst error {worst:.2e}")
    # distance used in (7): z=(0,d), v1=(-a,0), ray from v1 at angle theta
    for _ in range(2000):
        av, dv, tv = rng.uniform(0.01, 2), rng.uniform(0.01, 2), rng.uniform(0.01, math.pi - 0.01)
        v1 = (-av, 0.0)
        vk = (-av + math.cos(tv), math.sin(tv))
        signed = av * math.sin(tv) - dv * math.cos(tv)
        inside = cross(v1, vk, (0.0, dv)) < 0  # z to the right of the ray v1 -> vk, i.e. on the side of v2
        if inside:
            check(abs(line_dist((0.0, dv), v1, vk) - signed) < 1e-9, "distance a s1 - d c1")
    done("block 3: gradients of F and P (sympy), Euler identity, (5), distance in (7)", f"worst numeric error {worst:.1e}")


def sub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def unit(v):
    r = math.hypot(*v)
    return (v[0] / r, v[1] / r)


def cross(o, p, q):
    return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])


def line_dist(z, p, q):
    return abs(cross(p, q, z)) / math.dist(p, q)


def angle_at(p, v, q):
    a, b = sub(p, v), sub(q, v)
    return math.atan2(abs(a[0] * b[1] - a[1] * b[0]), a[0] * b[0] + a[1] * b[1])


def hull(points):
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def random_convex(rng, k):
    while True:
        style = rng.random()
        if style < 0.5:
            angs = sorted(rng.uniform(0, 2 * math.pi) for _ in range(k))
            ax, ay = rng.uniform(0.2, 2), rng.uniform(0.2, 2)
            pts = [(ax * math.cos(t), ay * math.sin(t)) for t in angs]
        else:
            pts = hull([(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(3 * k)])[:]
            if len(pts) != k:
                continue
        if len(pts) == k and all(cross(pts[i - 1], pts[i], pts[(i + 1) % k]) > 1e-4 for i in range(k)):
            return pts


# ---------------------------------------------------------------- block 4: critical points of F/P^2 by Newton (sections 3 and 4 jointly)
def build(k):
    vx = sp.symbols(f"vx0:{k}", real=True)
    vy = sp.symbols(f"vy0:{k}", real=True)
    zx, zy, m = sp.symbols("zx zy m", real=True)
    crs = (vx[1] - vx[0]) * (zy - vy[0]) - (vy[1] - vy[0]) * (zx - vx[0])
    F = sum((vx[j] - zx) ** 2 + (vy[j] - zy) ** 2 for j in range(k)) + m * crs**2 / ((vx[1] - vx[0]) ** 2 + (vy[1] - vy[0]) ** 2)
    P = sum(sp.sqrt((vx[j] - vx[(j + 1) % k]) ** 2 + (vy[j] - vy[(j + 1) % k]) ** 2) for j in range(k))
    var = [*vx, *vy, zx, zy]
    gF = [sp.diff(F, v) for v in var]
    gP = [sp.diff(P, v) for v in var]
    HF = [[sp.diff(e, v) for v in var] for e in gF]
    HP = [[sp.diff(e, v) for v in var] for e in gP]
    return sp.lambdify([var, m], [F, P, gF, gP, HF, HP], "numpy", cse=True)


def block4():
    rng = random.Random(44)
    found = {}
    least = 9.0
    worst_eq = 0.0
    nvalid = 0
    nconv = 0
    for k in (4, 5, 6):
        fun = build(k)
        for m in (0, 1, 2, 3, 5):
            tries = 150 if k < 6 else 80
            for trial in range(tries):
                poly = random_convex(rng, k)
                if trial % 3 == 0:  # near a regular polygon / rhombus-like start
                    poly = [(math.cos(2 * math.pi * j / k) * (1 + 0.3 * rng.random()), math.sin(2 * math.pi * j / k) * (0.4 + rng.random())) for j in range(k)]
                gx, gy = sum(p[0] for p in poly) / k, sum(p[1] for p in poly) / k
                x = np.array([p[0] for p in poly] + [p[1] for p in poly] + [gx + 0.1 * rng.gauss(0, 1), gy + 0.1 * rng.gauss(0, 1)])
                ok = False
                for _ in range(80):
                    # normalise: perimeter 1, v-centroid 0
                    Fv, Pv, gF, gP, HF, HP = fun(x, m)
                    mx_, my_ = x[:k].mean(), x[k : 2 * k].mean()
                    x[:k] -= mx_
                    x[k : 2 * k] -= my_
                    x[2 * k] -= mx_
                    x[2 * k + 1] -= my_
                    x = x / Pv
                    Fv, Pv, gF, gP, HF, HP = fun(x, m)
                    gF, gP, HF, HP = np.array(gF, float), np.array(gP, float), np.array(HF, float), np.array(HP, float)
                    if not np.all(np.isfinite(HF)) or not np.all(np.isfinite(HP)):
                        break
                    g = gF / Pv**2 - 2 * Fv * gP / Pv**3
                    H = HF / Pv**2 - 2 * (np.outer(gF, gP) + np.outer(gP, gF)) / Pv**3 - 2 * Fv * HP / Pv**3 + 6 * Fv * np.outer(gP, gP) / Pv**4
                    if np.max(np.abs(g)) < 1e-12:
                        ok = True
                        break
                    # g is scale-invariant, so H x = -g always: forbid the pure scaling solution
                    tx = np.array([1.0] * k + [0.0] * k + [1.0, 0.0])
                    ty = np.array([0.0] * k + [1.0] * k + [0.0, 1.0])
                    rot = np.concatenate([-x[k : 2 * k], x[:k], [-x[2 * k + 1], x[2 * k]]])
                    cons = np.array([x / np.linalg.norm(x), tx / np.linalg.norm(tx), ty / np.linalg.norm(ty), rot / np.linalg.norm(rot)])
                    step = np.linalg.lstsq(np.vstack([H, 10 * cons]), np.concatenate([-g, np.zeros(4)]), rcond=1e-10)[0]
                    nrm = np.linalg.norm(step)
                    if nrm > 0.3:
                        step *= 0.3 / nrm
                    x = x + step
                if not ok:
                    continue
                nconv += 1
                v = [(x[j], x[k + j]) for j in range(k)]
                z = (x[2 * k], x[2 * k + 1])
                crs = [cross(v[j - 1], v[j], v[(j + 1) % k]) for j in range(k)]
                if all(c < 0 for c in crs):  # make counterclockwise by a reflection in the line v1 v2 order
                    continue  # orientation with v1 v2 fixed matters only by symmetry; skip clockwise copies
                if not all(c > 1e-7 for c in crs):
                    continue
                turn = sum(math.pi - angle_at(v[j - 1], v[j], v[(j + 1) % k]) for j in range(k))
                if abs(turn - 2 * math.pi) > 1e-6:
                    continue
                if not all(cross(v[j], v[(j + 1) % k], z) > 1e-9 for j in range(k)):
                    continue
                e = sub(v[1], v[0])
                tpar = ((z[0] - v[0][0]) * e[0] + (z[1] - v[0][1]) * e[1]) / (e[0] ** 2 + e[1] ** 2)
                if m > 0 and not (1e-6 < tpar < 1 - 1e-6):
                    continue
                nvalid += 1
                Fv, Pv = float(fun(x, m)[0]), float(fun(x, m)[1])
                val = Fv / Pv**2
                least = min(least, val)
                check(val >= 0.125 - 1e-9, f"critical point with k={k}, m={m} has F/P^2 = {val:.12f} < 1/8")
                found.setdefault((k, m), set()).add(round(val, 7))
                # the equations of section 3 in the scale L = 1
                w = Pv / (2 * Fv)
                vs = [(p[0] * w, p[1] * w) for p in v]
                zs = (z[0] * w, z[1] * w)
                Ps = Pv * w
                th = [angle_at(vs[j - 1], vs[j], vs[(j + 1) % k]) for j in range(k)]
                Q = sum(1 + math.cos(t) for t in th)
                check(Ps <= Q + 1e-8 and Q <= 4 + 1e-8, f"(8) and Q<=4: P={Ps}, Q={Q}")
                first = 0 if m == 0 else 2
                rr = [math.sin(th[j]) for j in range(first, k)]
                worst_eq = max(worst_eq, max(rr) - min(rr))
                for j in range(first, k):
                    worst_eq = max(worst_eq, abs(math.dist(vs[j], zs) - math.cos(th[j] / 2)))
                if m == 0:
                    worst_eq = max(worst_eq, abs(Ps - Q))
                else:
                    foot = (vs[0][0] + tpar * (vs[1][0] - vs[0][0]), vs[0][1] + tpar * (vs[1][1] - vs[0][1]))
                    a_, b_, d_ = math.dist(vs[0], foot), math.dist(vs[1], foot), math.dist(zs, foot)
                    c_ = a_ + b_
                    c1, s1, c2, s2 = math.cos(th[0]), math.sin(th[0]), math.cos(th[1]), math.sin(th[1])
                    worst_eq = max(worst_eq, abs(2 * a_ - 1 - c1), abs(2 * b_ - 1 - c2), abs(2 * d_ * (1 + m * b_ / c_) - s1), abs(2 * d_ * (1 + m * a_ / c_) - s2))
                    two_r = rr[0]
                    worst_eq = max(worst_eq, abs(two_r - (s1 + c1 * (s1 - 2 * d_))), abs(two_r - (s2 + c2 * (s2 - 2 * d_))))
    check(worst_eq < 1e-6, f"equations (5),(6),(7) at critical points: worst {worst_eq:.2e}")
    summary = {key: (len(vals), min(vals)) for key, vals in sorted(found.items())}
    done("block 4: Newton critical points of F/P^2, k=4..6, m in {0,1,2,3,5}", f"converged {nconv}, valid critical points {nvalid}, least F/P^2 = {least:.9f}, worst equation error {worst_eq:.1e}\n      (k,m): (distinct values, least) = {summary}")


# ---------------------------------------------------------------- block 5: section 4
def block5():
    hfun = lambda t: (1 - math.cos(t)) / t  # noqa: E731
    N = 4000
    grid = [math.pi * i / N for i in range(1, N + 1)]
    hv = [hfun(t) for t in grid]
    peak = max(range(N), key=lambda i: hv[i])
    check(all(hv[i] <= hv[i + 1] + 1e-15 for i in range(peak)) and all(hv[i] >= hv[i + 1] - 1e-15 for i in range(peak, N - 1)), "h unimodal")
    check(N // 2 < peak + 1 < N, "maximum of h between pi/2 and pi")
    check(abs(hv[N // 2 - 1] - 2 / math.pi) < 1e-12 and abs(hv[-1] - 2 / math.pi) < 1e-12, "h(pi/2) = h(pi) = 2/pi")
    suffix_min = hv[:]
    for i in range(N - 2, -1, -1):
        suffix_min[i] = min(hv[i], suffix_min[i + 1])
    check(all(hv[i] <= suffix_min[i] + 1e-15 for i in range(N // 2)), "(9)")
    # (9) is false beyond pi/2 (so the hypothesis x <= pi/2 is needed)
    check(any(hv[i] > suffix_min[i] + 1e-9 for i in range(N // 2, N)), "(9) needs x <= pi/2")
    # m = 0: exact solution set of p(pi-f) + (k-p)f = 2pi, f/pi rational
    for k in range(4, 400):
        for p in range(0, k + 1):
            if k == 2 * p:
                sols = [Fr(i, 200) for i in range(1, 100)] if p == 2 else []
            else:
                sols = [Fr(2 - p, k - 2 * p)]
            for fr in sols:
                okf = (0 < fr < Fr(1, 2)) or (p == 0 and fr == Fr(1, 2))
                if not okf:
                    continue
                check(p <= 2, f"m=0: p={p} feasible for k={k}")
                f = math.pi * float(fr)
                Q = p * (1 + math.cos(f)) + (k - p) * (1 - math.cos(f))
                check(Q <= 4 + 1e-12, f"m=0: Q={Q} for k={k}, p={p}")
    # m > 0: (10) on a fine grid and at random; feasibility of p >= 3
    rng = random.Random(55)
    worst = -9.0
    for M in range(2, 60):
        for p in range(0, M + 1):
            fs = [math.pi / 2 * i / 1500 for i in range(1, 1501)] + [rng.uniform(0, math.pi / 2) for _ in range(300)] + [1e-9, 1e-6, math.pi / 2 - 1e-9]
            for f in fs:
                if p > 0 and f >= math.pi / 2:
                    continue
                G = p * (math.pi - f) + (M - p) * f
                if G >= 2 * math.pi:
                    continue
                lhs = p * (1 + math.cos(f)) + (M - p) * (1 - math.cos(f))
                rhs = 2 - 2 * math.cos(G / 2)
                if p <= 2:
                    worst = max(worst, lhs - rhs)
                    check(lhs <= rhs + 1e-12, f"(10): M={M}, p={p}, f={f}")
                    # whole Q with theta1 = theta2 = G/2, and with theta1 < theta2, theta1+theta2 = G < pi
                    Qs = [2 + 2 * math.cos(G / 2) + lhs]
                    if G < math.pi:
                        dl = rng.uniform(0, G / 2)
                        t1_, t2_ = G / 2 - dl, G / 2 + dl
                        check(math.sin(t1_) <= math.sin(t2_) + 1e-15, "sin order")
                        Qs.append(2 + math.cos(t1_) + math.cos(t2_) + lhs)
                    check(max(Qs) <= 4 + 1e-12, f"Q <= 4: M={M}, p={p}, f={f}")
                else:
                    check(p == 3 and M == 3, f"p={p}, M={M} feasible")
                    xx = math.pi - f
                    check(math.pi / 2 < xx < 2 * math.pi / 3 and math.sin(1.5 * xx) < 0.71 and math.sin(xx) > 0.86, "p=3 contradiction")
    # (10) fails for p = 3, M = 3 (so the separate argument there is needed)
    f = 0.34 * math.pi
    G = 3 * (math.pi - f)
    check(3 * (1 + math.cos(f)) > 2 - 2 * math.cos(G / 2), "p=3: (10) itself fails near x = 2pi/3, so the separate argument is needed")
    # second case: theta1 < theta2 and sin theta1 < sin theta2 imply theta1 + theta2 < pi
    for _ in range(200000):
        t1_, t2_ = sorted((rng.uniform(0, math.pi), rng.uniform(0, math.pi)))
        if math.sin(t1_) < math.sin(t2_):
            check(t1_ + t2_ < math.pi + 1e-12, "theta1 + theta2 < pi")
    # the sub-inequalities of p = 1
    for i in range(1, 2000):
        f = math.pi / 2 * i / 2000
        check(2 * math.sin(f / 2) ** 2 <= 2 * math.sin(f / 2) and 1 - math.cos(f) <= math.sin(f) + 1e-15, "p=1, N=1,2")
        for Nn in range(3, 30):
            if Nn * f < math.pi:
                check(Nn * (1 - math.cos(f)) <= 2 * math.sin(Nn * f / 2) + 1e-15, "p=1, N>=3")
    done("block 5: (9), case lists for m = 0 and m > 0, (10)", f"largest lhs - rhs of (10): {worst:.2e}")


# ---------------------------------------------------------------- block 6: Theorem 1 attacked directly
def ratio_D(corners, extras, n):
    """S / (bound * P^2) for the member of D given by strictly convex corners and extras (side, t). inf if not strictly convex."""
    k = len(corners)
    P = 0.0
    for j in range(k):
        if cross(corners[j - 1], corners[j], corners[(j + 1) % k]) <= 0:
            return math.inf
        # positive turns alone also allow star polygons: every other corner must be strictly left of each side
        for i in range(k):
            if i != j and i != (j + 1) % k and cross(corners[j], corners[(j + 1) % k], corners[i]) <= 0:
                return math.inf
        P += math.dist(corners[j], corners[(j + 1) % k])
    pts = list(corners)
    for side, t in extras:
        p, q = corners[side], corners[(side + 1) % k]
        pts.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return S_def(pts) / P**2 / float(bound(n))


def block6():
    rng = random.Random(66)
    least = math.inf
    count = 0
    # random members of D, including squashed and clustered ones
    for _ in range(60000):
        k = rng.randint(3, 9)
        poly = random_convex(rng, k)
        sq = rng.choice([1.0, 1.0, 1e-2, 1e-5, 1e-9])
        poly = [(p[0], p[1] * sq) for p in poly]
        n = k + rng.randint(0, 8)
        extras = [(rng.randrange(k), rng.choice([0.0, 1.0, 0.5, rng.random(), rng.random()])) for _ in range(n - k)]
        r = ratio_D(poly, extras, n)
        if r < math.inf:
            count += 1
            least = min(least, r)
            check(r >= 1 - 1e-9, f"random member of D below the bound: {r}")
    done("block 6a: random members of D (squashed, clustered)", f"{count} cases, least S/(bound P^2) = {least:.6f}")
    # adversarial families
    least_f = math.inf
    for n in range(3, 40):
        B = float(bound(n))
        cs = (n - 1) / (2 * n)
        # isosceles triangles, extras at the midpoint of the base and nearby; scan base and apex shift
        for i in range(1, 400):
            c = 0.5 * i / 400
            for sh in (0.0, 1e-3, 0.05, 0.3):
                leg_sum = 1 - c
                # apex on the ellipse with foci (+-c/2, 0), at horizontal offset sh*leg_sum/2
                ux = sh * leg_sum / 2
                yv = math.sqrt(max(0.0, (leg_sum**2 - c**2) / 4 * (1 - (2 * ux) ** 2 / leg_sum**2)))
                if yv <= 0:
                    continue
                corners = [(-c / 2, 0.0), (c / 2, 0.0), (ux, yv)]
                for off in (0.5, 0.5 + 1e-4, 0.4, 0.0):
                    r = ratio_D(corners, [(0, off)] * (n - 3), n)
                    least_f = min(least_f, r)
                    check(r >= 1 - 1e-12, f"isosceles family n={n}: {r}")
                # extras on the legs instead
                r = ratio_D(corners, [(1, 0.5)] * (n - 3), n)
                check(r >= 1 - 1e-12, "extras on a leg")
        # needle: two ends and n-2 points near the middle (Novotny's n/8 example): k = 3 with tiny height
        for hgt in (1e-3, 1e-6, 1e-9):
            corners = [(-0.25, 0.0), (0.25, 0.0), (0.0, hgt)]
            r = ratio_D(corners, [(0, 0.5)] * (n - 3), n)
            check(r >= 1 - 1e-12, "needle")
        # rhombi, rectangles, kites with extras at tangent points
        if n >= 4:
            for i in range(1, 50):
                al = math.pi / 2 * i / 50
                corners = [(-math.cos(al), 0.0), (0.0, -math.sin(al)), (math.cos(al), 0.0), (0.0, math.sin(al))]
                r = ratio_D(corners, [(0, math.cos(al) ** 2)] * (n - 4), n)  # foot of the centre on a side
                check(r >= 1 - 1e-12, "rhombus")
                if n == 4:
                    check(abs(r * B - 0.125) < 1e-12, "every rhombus has S/P^2 = 1/8")
        # regular polygons
        corners = [(math.cos(2 * math.pi * j / n), math.sin(2 * math.pi * j / n)) for j in range(n)]
        check(ratio_D(corners, [], n) >= 1 - 1e-12, "regular polygon")
        _ = cs
    done("block 6b: families (isosceles scans, needles, rhombi, regular)", f"least ratio {least_f:.9f}")
    # stochastic descent over D for n = 3..8, every k
    best = {}
    for n in range(3, 9):
        for k in range(3, n + 1):
            for rep in range(5):
                corners = random_convex(rng, k)
                extras = [(rng.randrange(k), rng.random()) for _ in range(n - k)]
                if rep == 4:  # start near the limit triangle, the n-3 other points on a flat arc or on the base
                    cb, yb = (n - 1) / (2 * n), 1 / (2 * math.sqrt(n))
                    arc = [(0.02 * (2 * i - (k - 3) + 1), -1e-3 + 2e-4 * (2 * i - (k - 3) + 1) ** 2) for i in range(k - 3)]
                    corners = [(-cb / 2, 0.0), *arc, (cb / 2, 0.0), (0.0, yb)]
                    extras = [(k - 3 if k > 3 else 0, 0.5) for _ in range(n - k)]
                    if k == 3:
                        extras = [(0, 0.5 + 0.01 * rng.gauss(0, 1)) for _ in range(n - k)]
                cur = ratio_D(corners, extras, n)
                if cur == math.inf:
                    continue
                sig = 0.2 if rep < 4 else 0.01
                for it in range(12000):
                    nc = [(p[0] + sig * rng.gauss(0, 1), p[1] + sig * rng.gauss(0, 1)) for p in corners]
                    ne = []
                    for side, t in extras:
                        t2 = t + sig * rng.gauss(0, 1)
                        if rng.random() < 0.02:
                            side, t2 = rng.randrange(k), rng.random()
                        while t2 > 1:
                            side, t2 = (side + 1) % k, t2 - 1
                        while t2 < 0:
                            side, t2 = (side - 1) % k, t2 + 1
                        ne.append((side, t2))
                    val = ratio_D(nc, ne, n)
                    if val < cur:
                        corners, extras, cur = nc, ne, val
                        sig *= 1.3
                    else:
                        sig *= 0.93
                    if sig < 1e-9:
                        sig = 1e-3 * rng.random()
                check(cur >= 1 - 1e-9, f"descent found a member of D below the bound: n={n}, k={k}, ratio {cur}")
                best[n] = min(best.get(n, math.inf), cur)
    done("block 6c: stochastic descent over D, n = 3..8, k = 3..n, 4 random starts + 1 near the limit triangle each", "least ratio per n: " + ", ".join(f"{n}: {v:.7f}" for n, v in best.items()))
    # exact: strictly convex integer polygons near the limit triangle, own parameters
    close = {}
    for n in range(3, 41):
        U = 10**16
        half, height = n * (n - 1) * U, isqrt(4 * n**3 * U * U)
        for trial in range(40):
            sag = rng.randint(10**3, 10**13)
            w = rng.randint(10**6, 10**14)
            qd = rng.randint(1, 10**4)
            mm = n - 3
            arc = [[w * (2 * i - mm + 1), qd * (2 * i - mm + 1) ** 2 - sag] for i in range(mm)]
            dx, dy = rng.randint(-(10**12), 10**12), rng.randint(-(10**12), 10**12)
            poly = [[-half, 0], *arc, [half, 0], [dx, height + dy]]
            if not all(cross(poly[i - 1], poly[i], poly[(i + 1) % n]) > 0 for i in range(n)):
                continue
            if not all(cross(poly[i], poly[(i + 1) % n], poly[j]) > 0 for i in range(n) for j in range(n) if j not in (i, (i + 1) % n)):
                continue
            T = sum((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 for p, q in itertools.combinations(poly, 2))
            SC = 10**40
            sides2 = [(poly[i][0] - poly[(i + 1) % n][0]) ** 2 + (poly[i][1] - poly[(i + 1) % n][1]) ** 2 for i in range(n)]
            lo = sum(isqrt(s2 * SC * SC) for s2 in sides2)
            hi = lo + n
            # exact comparison of 8 n T with (n^2-1) P^2: bracket P between lo/SC and hi/SC
            if 8 * n * T * SC * SC < (n * n - 1) * lo * lo:
                check(False, f"EXACT COUNTEREXAMPLE to (1): n={n}, polygon {poly}")
            # the sandwich is far tighter than any gap here, so >= with hi is also expected
            check(8 * n * T * SC * SC >= (n * n - 1) * hi * hi, f"n={n}: within 1e-50 of the bound?")
            rel = Fr(8 * n * T * SC * SC, (n * n - 1) * lo * lo) - 1
            close[n] = min(close.get(n, 1.0), float(rel))
    done("block 6d: exact integer polygons near the limit triangle, n = 3..40", f"T/(bound P^2) - 1 ranges down to {min(close.values()):.2e}; all >= 0")


# ---------------------------------------------------------------- block 7: Theorem 2
def closed_per(pts):
    return sum(math.dist(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts)))


def tconst(n):
    return 0.25 if n % 2 == 0 else 1 / (4 * math.cos(math.pi / (2 * n)) ** 2)


def sconst(n):
    return Fr(n, 4) if n % 2 == 0 else Fr(n + 1, 4)


def block7():
    rng = random.Random(77)
    # Laplace eigenvalues of the n-cycle from the matrix
    for n in range(3, 80):
        L = np.zeros((n, n))
        for i in range(n):
            L[i, i] += 2
            L[i, (i + 1) % n] -= 1
            L[i, (i - 1) % n] -= 1
        mu = np.linalg.eigvalsh(L)[-1]
        check(abs(mu - 1 / tconst(n)) < 1e-10, f"largest eigenvalue n={n}")
        if n % 2:
            check(abs(2 + 2 * math.cos(math.pi / n) - 4 * math.cos(math.pi / (2 * n)) ** 2) < 1e-12, "2+2cos(pi/n) = 4cos^2(pi/2n)")
    # exact on a line: all integer configurations in {0..q}^n
    cases = 0
    for n, q in ((3, 6), (4, 5), (5, 4), (6, 3), (7, 2), (8, 2), (9, 1), (10, 1), (11, 1), (12, 1)):
        for xs in itertools.product(range(q + 1), repeat=n):
            if xs[0] != 0:
                continue  # translation
            P = sum(abs(xs[i] - xs[(i + 1) % n]) for i in range(n))
            if P == 0:
                continue
            D1 = sum(abs(p - r) for p, r in itertools.combinations(xs, 2))
            T = sum((p - r) ** 2 for p, r in itertools.combinations(xs, 2))
            cases += 1
            check(D1 >= sconst(n) * P, f"s(n) on a line: {xs}")
            if n % 2 == 0:
                check(4 * T >= P * P, f"t(n) on a line: {xs}")
            else:
                check(T >= tconst(n) * P * P * (1 - 1e-12), f"t(n) on a line (odd): {xs}")
    # examples
    for n in range(3, 60):
        two = [(float(i % 2), 0.0) for i in range(n)]
        P = closed_per(two)
        D1 = sum(math.dist(p, r) for p, r in itertools.combinations(two, 2))
        check(abs(D1 / P - float(sconst(n))) < 1e-12, f"example for s({n})")
        if n % 2 == 0:
            check(abs(T_def(two) / P**2 - 0.25) < 1e-12, "example for t, n even")
        else:
            check(abs(P - (n - 1)) < 1e-12, "odd: P = (n-1) dist")
            vals = []
            for j in range(1, n):
                star = [(math.cos(2 * math.pi * j * i / n), math.sin(2 * math.pi * j * i / n)) for i in range(n)]
                vals.append(T_def(star) / closed_per(star) ** 2)
            j0 = (n - 1) // 2
            check(abs(vals[j0 - 1] - tconst(n)) < 1e-11 and min(vals) >= tconst(n) - 1e-11, f"star polygon for t({n})")
            star = [(math.cos(i * math.pi * (n - 1) / n), math.sin(i * math.pi * (n - 1) / n)) for i in range(n)]
            check(abs(T_def(star) / closed_per(star) ** 2 - tconst(n)) < 1e-11, "the star of PROOF.md")
    # random and adversarial closed polygons in dimensions 1, 2, 3, 5
    least_t, least_s = {}, {}
    for n in range(3, 14):
        for _ in range(4000):
            dim = rng.choice([1, 2, 2, 3, 5])
            style = rng.random()
            if style < 0.4:
                pts = [tuple(rng.gauss(0, 1) for _ in range(dim)) for _ in range(n)]
            elif style < 0.7:  # near two alternating points
                e = [rng.gauss(0, 1) for _ in range(dim)]
                pts = [tuple((i % 2) * e[t] + 1e-3 * rng.gauss(0, 1) for t in range(dim)) for i in range(n)]
            else:  # near a star polygon, embedded
                j = rng.randint(1, n - 1)
                pts = [tuple(([math.cos(2 * math.pi * j * i / n), math.sin(2 * math.pi * j * i / n)] + [0.0] * 5)[t] * (dim > 1 or t == 0) + 1e-3 * rng.gauss(0, 1) for t in range(dim)) for i in range(n)]
            P = sum(math.dist(pts[i], pts[(i + 1) % n]) for i in range(n))
            T = sum(math.dist(p, r) ** 2 for p, r in itertools.combinations(pts, 2))
            D1 = sum(math.dist(p, r) for p, r in itertools.combinations(pts, 2))
            least_t[n] = min(least_t.get(n, 9.0), T / P**2 / tconst(n))
            least_s[n] = min(least_s.get(n, 9.0), D1 / P / float(sconst(n)))
            check(T >= tconst(n) * P * P * (1 - 1e-12), f"t({n})")
            check(D1 >= float(sconst(n)) * P * (1 - 1e-12), f"s({n})")
    # descent for both functionals in the plane
    for n in range(3, 10):
        for which in ("t", "s"):
            for rep in range(2):
                pts = [(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(n)]

                def val(pp):
                    P = closed_per(pp)
                    if which == "t":
                        return T_def(pp) / P**2 / tconst(n)
                    return sum(math.dist(p, r) for p, r in itertools.combinations(pp, 2)) / P / float(sconst(n))

                cur, sig = val(pts), 0.3
                for it in range(4000):
                    npts = [(p[0] + sig * rng.gauss(0, 1), p[1] + sig * rng.gauss(0, 1)) for p in pts]
                    v = val(npts)
                    if v < cur:
                        pts, cur, sig = npts, v, sig * 1.3
                    else:
                        sig *= 0.93
                    if sig < 1e-10:
                        sig = 1e-3
                check(cur >= 1 - 1e-9, f"descent below {which}({n}): {cur}")
                if which == "t":
                    least_t[n] = min(least_t[n], cur)
                else:
                    least_s[n] = min(least_s[n], cur)
    done("block 7: Theorem 2 (eigenvalues, exhaustive integer lines, examples, random, descent)",
         f"line cases {cases}; least T/(t P^2): {min(least_t.values()):.6f}; least D/(s P): {min(least_s.values()):.6f}\n      per n (t): "
         + ", ".join(f"{n}: {v:.5f}" for n, v in least_t.items()) + "\n      per n (s): " + ", ".join(f"{n}: {v:.5f}" for n, v in least_s.items()))


if __name__ == "__main__":
    which = sys.argv[1:] or ["1", "2", "3", "4", "5", "6", "7"]
    for name in which:
        globals()[f"block{name}"]()
    print(f"\nTOTAL {time.time() - T0:.1f}s; failures: {len(FAILS)}")
    for f in FAILS[:30]:
        print("  ", f)
    raise SystemExit(1 if FAILS else 0)
