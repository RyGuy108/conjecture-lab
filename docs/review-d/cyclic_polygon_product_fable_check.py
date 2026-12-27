"""Referee's own check of problems/cyclic_polygon_product (PROOF.md). Imports nothing from the repository.

Every quantity is computed from the definitions: a polygon is a list of points on the unit circle, its sides are
distances between consecutive points, its area is the shoelace sum. Two back ends: Python floats for bulk random
search, mpmath (40 digits) for near-boundary cases, and mpmath interval arithmetic for the six one-variable
inequalities of Lemma 9.

    uv run python referee_check.py
"""

from __future__ import annotations

import math
import random
import time

import mpmath as mpm
from mpmath import iv, mpf

mpm.mp.dps = 40
iv.dps = 30
START = time.time()
FAILS: list[str] = []


class FL:
    sin, cos, tan, asin, sqrt, log, exp = math.sin, math.cos, math.tan, math.asin, math.sqrt, math.log, math.exp
    pi = math.pi
    tol = 1e-10


class MP:
    sin, cos, tan, asin, sqrt, log, exp = mpm.sin, mpm.cos, mpm.tan, mpm.asin, mpm.sqrt, mpm.log, mpm.exp
    pi = +mpm.pi
    tol = mpf(10) ** -30


def set_dps(d: int) -> None:
    mpm.mp.dps = d
    MP.pi = +mpm.pi


def exact_pi_sum(t):
    """Float angles as mpf, the largest one changed so that the sum is pi at the working precision."""
    u = [mpf(x) for x in t]
    k = max(range(len(u)), key=lambda i: u[i])
    u[k] += MP.pi - mpm.fsum(u)
    return u


def report(name: str, ok: bool, text: str) -> None:
    if not ok:
        FAILS.append(name)
    print(f"[{'ok' if ok else 'FAIL'}] {name}: {text}   (t={time.time() - START:.1f}s)", flush=True)


# ---------- geometry from the definitions ----------


def polygon(t, M):
    """Sides and area of the polygon whose vertices lie on the unit circle with half central angles t (sum pi)."""
    pts, ang = [], 0 * t[0]
    for x in t:
        pts.append((M.cos(ang), M.sin(ang)))
        ang += 2 * x
    n = len(t)
    sides, twice = [], 0
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        sides.append(M.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2))
        twice += x0 * y1 - x1 * y0
    return sides, twice / 2


def rho(t, M):
    """A divided by the right side of (1); the Theorem says rho <= 1."""
    n = len(t)
    sides, area = polygon(t, M)
    s = sum(sides) / 2
    logprod = sum(M.log(s - a) for a in sides)
    return area * n * M.tan(M.pi / n) * ((n - 2) / n) ** 2 / M.exp(2 * logprod / n) if M is FL else (
        area * n * M.tan(M.pi / n) * (mpf(n - 2) / n) ** 2 / M.exp(2 * logprod / n)
    )


def random_angles(n: int, rng: random.Random, zeros: int = 0, family: str = "") -> list[float]:
    family = family or rng.choice(["g", "g", "g", "big", "diam", "near", "two", "tiny"])
    k = n - zeros
    if family == "g":
        shape = rng.choice([0.2, 0.5, 1.0, 3.0, 20.0, 200.0])
        w = [rng.gammavariate(shape, 1) + 1e-9 for _ in range(k)]
        t = [x * math.pi / sum(w) for x in w]
    elif family in ("big", "diam"):
        t1 = math.pi / 2 if family == "diam" else rng.uniform(math.pi / 2, math.pi - 0.01)
        w = [rng.gammavariate(rng.choice([0.3, 1.0, 5.0]), 1) + 1e-9 for _ in range(k - 1)]
        t = [t1] + [x * (math.pi - t1) / sum(w) for x in w]
    elif family == "near":
        eps = 10 ** rng.uniform(-4, -0.5)
        w = [1 + eps * rng.uniform(-1, 1) for _ in range(k)]
        t = [x * math.pi / sum(w) for x in w]
    elif family == "two":
        j = rng.randrange(1, k)
        u = rng.uniform(0.02, 50)
        w = [1.0] * j + [u] * (k - j)
        t = [x * math.pi / sum(w) for x in w]
    else:  # some very short sides
        w = [rng.uniform(0.5, 1.5) if rng.random() < 0.5 else 10 ** rng.uniform(-7, -2) for _ in range(k)]
        w[0] = w[1] = w[2] = 1.0
        t = [x * math.pi / sum(w) for x in w]
    t = t + [0.0] * zeros
    rng.shuffle(t)
    return t


# ---------- the Theorem ----------


def test_theorem(rng: random.Random) -> None:
    worst, count = 0.0, 0
    for _ in range(50000):
        n = rng.choice([5, 5, 5, 6, 6, 7, 8, 9, 10, 12, 16, 25, 40])
        t = random_angles(n, rng)
        r = rho(t, FL)
        count += 1
        worst = max(worst, r)
    report("Theorem, random (float)", worst <= 1 + 1e-9, f"{count} polygons n=5..40, max A/RHS = {worst:.12f}")

    # extremal families at 100 digits (a thin sliver has s - a_1 of order eps^3)
    set_dps(100)
    worst_mp, count = mpf(0), 0
    for n in (5, 6, 7, 8, 11, 20):
        for k in range(1, 13):
            eps = mpf(10) ** -k
            fams = [
                [MP.pi - (n - 1) * eps] + [eps] * (n - 1),  # thin sliver, centre outside
                [MP.pi / 2] + [MP.pi / 2 / (n - 1)] * (n - 1),  # a diameter
                [MP.pi / 2 + eps] + [(MP.pi / 2 - eps) / (n - 1)] * (n - 1),
                [(MP.pi - (n - 4) * eps) / 4] * 4 + [eps] * (n - 4),  # near a square
                [(MP.pi - (n - 3) * eps) / 3] * 3 + [eps] * (n - 3),  # near a triangle
                [MP.pi / n + eps * ((-1) ** i) * (1 if i < 2 * (n // 2) else 0) for i in range(n)],  # near regular
                [MP.pi / n + eps, MP.pi / n - eps] + [MP.pi / n] * (n - 2),
                [(MP.pi - eps) / (n - 1)] * (n - 1) + [eps],  # regular (n-1)-gon and a short side
            ]
            for t in fams:
                assert abs(sum(t) - MP.pi) < mpf(10) ** -90 and min(t) > 0
                r = rho(t, MP)
                count += 1
                worst_mp = max(worst_mp, r)
    report("Theorem, extremal families (mpmath, 100 digits)", worst_mp < 1, f"{count} polygons, max A/RHS = 1 - {mpm.nstr(1 - worst_mp, 5)}")
    set_dps(40)

    # second-order behaviour at the regular polygon: 1 - rho ~ const * eps^2 > 0
    lines = []
    ok = True
    for n in (5, 6, 9):
        vals = []
        for k in (3, 6, 9):
            eps = mpf(10) ** -k
            best = None
            for trial in range(30):
                noise = [mpf(rng.uniform(-1, 1)) for _ in range(n)]
                mean = sum(noise) / n
                t = [MP.pi / n + eps * (x - mean) for x in noise]
                size = sum((x - mean) ** 2 for x in noise)
                val = (1 - rho(t, MP)) / (eps**2 * size)
                best = val if best is None else min(best, val)
            vals.append(best)
            ok = ok and best > 0
        lines.append(f"n={n}: " + ", ".join(mpm.nstr(v, 4) for v in vals))
    report("Theorem, near regular", ok, "min (1-rho)/|perturbation|^2 for eps=1e-3,1e-6,1e-9: " + "; ".join(lines))

    # hill climb on rho
    out = []
    ok = True
    for n in (5, 6, 7, 9):
        best_all = 0.0
        for start in range(4):
            t = random_angles(n, rng, family="g")
            cur = rho(t, FL)
            step = 0.3
            for it in range(6000):
                i, j = rng.sample(range(n), 2)
                delta = step * rng.uniform(-1, 1) * min(t[i], t[j] if t[j] > 0 else 1) if rng.random() < 0.5 else step * rng.uniform(-1, 1) * 0.1
                u = list(t)
                u[i] += delta
                u[j] -= delta
                if min(u) < 0:
                    continue
                r = rho(u, FL)
                if r > cur:
                    t, cur = u, r
                if it % 1500 == 1499:
                    step /= 3
            spread = max(t) - min(t)
            best_all = max(best_all, cur)
            ok = ok and cur <= 1 + 1e-9 and spread < 0.05
        out.append(f"n={n}: {best_all:.10f}")
    report("Theorem, hill climb from random starts", ok, "largest A/RHS reached, all ending near the regular polygon: " + ", ".join(out))

    # n = 4 equality and n = 3 reversal (as STATEMENT.md says)
    bad4, low3 = mpf(0), mpf(10)
    for _ in range(200):
        t4 = [mpf(x) for x in random_angles(4, rng, family="g")]
        t4[0] += MP.pi - sum(t4)
        bad4 = max(bad4, abs(rho(t4, MP) - 1))
        t3 = [mpf(x) for x in random_angles(3, rng, family="g")]
        t3[0] += MP.pi - sum(t3)
        low3 = min(low3, rho(t3, MP))
    report("n = 4 equality, n = 3 reversed", bad4 < mpf(10) ** -30 and low3 >= 1 - mpf(10) ** -30, f"max |rho-1| for n=4: {mpm.nstr(bad4, 3)}; min rho for n=3: {mpm.nstr(low3, 12)}")


# ---------- section 1: the polygon from its sides, smoothness, Lemma 1 ----------


def solve_sides(a):
    """R and t from side lengths (mpmath), by bisection on u = a_max / (2R)."""
    big = max(a)
    i_big = a.index(big)
    r = [x / big for x in a]
    inside = sum(mpm.asin(x) for x in r) >= mpm.pi

    def f(u):
        if inside:
            return sum(mpm.asin(x * u) for x in r) - mpm.pi
        return mpm.asin(u) - sum(mpm.asin(x * u) for k, x in enumerate(r) if k != i_big)

    lo, hi = mpf(0), mpf(1)  # f(lo) < 0 <= f(hi) in both cases
    for _ in range(int(3.33 * mpm.mp.dps) + 10):
        mid = (lo + hi) / 2
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    u = (lo + hi) / 2
    t = [mpm.asin(x * u) for x in r]
    if not inside:
        t[i_big] = mpm.pi - t[i_big]
    return big / (2 * u), t


def area_from_sides(a):
    R, t = solve_sides(a)
    _, area = polygon(t, MP)
    return R * R * area, R, t


def test_section_1(rng: random.Random) -> None:
    # the solver reproduces the angles; (3), (4); Lemma 1; dA/da_i = R cos t_i
    set_dps(90)  # at t_1 = pi/2 the bisection loses half of the digits
    worst_solve = worst_34 = worst_l1 = worst_da = mpf(0)
    cases = 0
    for trial in range(120):
        n = rng.choice([4, 5, 5, 6, 7, 9])
        fam = rng.choice(["g", "big", "diam", "g", "tiny"]) if trial % 3 else "big"
        t = [mpf(x) for x in random_angles(n, rng, family=fam)]
        t[0] += MP.pi - sum(t)
        if min(t) < mpf(10) ** -6:
            continue
        scale = mpf(rng.uniform(0.3, 3))
        sides, area = polygon(t, MP)
        a = [scale * x for x in sides]
        A0, R, t_back = area_from_sides(a)
        worst_solve = max(worst_solve, max(abs(x - y) for x, y in zip(t, t_back)), abs(R - scale), abs(A0 - scale**2 * area))
        # (3) and (4) with R = 1
        s = sum(sides) / 2
        q, d = t[0] + t[1], (t[0] - t[1]) / 2
        X = sum(MP.sin(y) for y in t[2:])
        worst_34 = max(
            worst_34,
            abs(s - (X + 2 * MP.sin(q / 2) * MP.cos(d))),
            abs((s - sides[0]) * (s - sides[1]) - (X**2 - 4 * MP.cos(q / 2) ** 2 * MP.sin(d) ** 2)),
            abs(area - (sum(MP.sin(2 * y) for y in t[2:]) / 2 + MP.sin(q) * (1 - 2 * MP.sin(d) ** 2))),
        )
        # Lemma 1 for a random pair, from the side lengths alone
        i, j = rng.sample(range(n), 2)
        if abs(a[i] - a[j]) < mpf(10) ** -3:
            continue
        h = mpf(10) ** -15
        vals = []
        for z in (h, -h):
            b = list(a)
            b[i] += z
            b[j] -= z
            vals.append((b[i] * b[j], area_from_sides(b)[0]))
        slope = (vals[0][1] - vals[1][1]) / (vals[0][0] - vals[1][0])
        worst_l1 = max(worst_l1, abs(slope - MP.tan((t[i] + t[j]) / 2) / 2))
        b = list(a)
        b[i] += h
        c = list(a)
        c[i] -= h
        worst_da = max(worst_da, abs((area_from_sides(b)[0] - area_from_sides(c)[0]) / (2 * h) - R * MP.cos(t[i])))
        cases += 1
    ok = max(worst_solve, worst_34) < mpf(10) ** -30 and max(worst_l1, worst_da) < mpf(10) ** -12
    report(
        "Section 1 and Lemma 1 (mpmath, from side lengths)",
        ok,
        f"{cases} polygons incl. centre outside and a diameter: solver error {mpm.nstr(worst_solve, 3)}, (3),(4) error {mpm.nstr(worst_34, 3)}, "
        f"|dA/dp - T/2| <= {mpm.nstr(worst_l1, 3)}, |dA/da_i - R cos t_i| <= {mpm.nstr(worst_da, 3)}",
    )

    # one side of length 0: one-sided derivative of A along a_1 - z, a_2 = z at z = 0, against T/2 with t_2 = 0
    worst0 = mpf(0)
    for trial in range(30):
        n = rng.choice([4, 5, 6])
        t = [mpf(x) for x in random_angles(n, rng, family=rng.choice(["g", "big"]))]
        t[0] += MP.pi - sum(t)
        if min(t) < mpf(10) ** -4:
            continue
        sides, area = polygon(t, MP)
        a = list(sides)  # n positive sides, R = 1; add a side of length 0 as the partner of side 0
        h = mpf(10) ** -16
        moved = [a[0] - h, h] + a[1:]
        A1 = area_from_sides(moved)[0]
        slope = (A1 - area) / ((a[0] - h) * h)
        worst0 = max(worst0, abs(slope - MP.tan(t[0] / 2) / 2))
    report("Lemma 1 at a side of length 0 (one-sided)", worst0 < mpf(10) ** -10, f"|slope - tan(t_1/2)/2| <= {mpm.nstr(worst0, 3)}")
    set_dps(40)

    # Jacobian of (2): det = +-2^n R^(n-1) D with D = sum_i sin t_i prod_{j != i} cos t_j; the proof needs D != 0
    worst_det, min_d = mpf(0), mpf(10)
    for trial in range(300):
        n = rng.choice([3, 4, 5, 6, 8])
        zeros = rng.choice([0, 0, 1, 2]) if n >= 5 else 0
        t = [mpf(x) for x in random_angles(n, rng, zeros=zeros, family=rng.choice(["g", "big", "diam", "tiny", "near"]))]
        fix = max(range(n), key=lambda k: t[k])
        t[fix] += MP.pi - sum(t)
        R = mpf(rng.uniform(0.5, 2))
        J = mpm.zeros(n + 1, n + 1)
        for k in range(n):
            J[k, 0] = 2 * MP.sin(t[k])
            J[k, k + 1] = 2 * R * MP.cos(t[k])
            J[n, k + 1] = 1
        D = sum(MP.sin(t[k]) * mpm.fprod(MP.cos(t[j]) for j in range(n) if j != k) for k in range(n))
        det = mpm.det(J)
        worst_det = max(worst_det, abs(abs(det) - 2**n * R ** (n - 1) * D))
        min_d = min(min_d, D)
    report("Smoothness: Jacobian of (2)", worst_det < mpf(10) ** -25 and min_d > 0, f"300 points incl. t_i = 0, t_1 = pi/2, t_1 > pi/2: |det| = 2^n R^(n-1) D, min D = {mpm.nstr(min_d, 4)} > 0")

    # uniqueness of the polygon: count the solutions of (2) on a grid in u = a_max/(2R), both branches (float)
    bad = 0
    for trial in range(400):
        n = rng.choice([3, 4, 5, 6, 8])
        t = random_angles(n, rng, family=rng.choice(["g", "big", "tiny"]))
        sides, _ = polygon(t, FL)
        big = max(sides)
        r = sorted(x / big for x in sides)
        r[-1] = 1.0
        grid = [k / 4000 for k in range(1, 4000)] + [1 - 10.0**-k for k in range(4, 12)]
        grid.sort()
        f_in = [sum(math.asin(x * u) for x in r) - math.pi for u in grid]
        f_out = [math.asin(u) - sum(math.asin(x * u) for x in r[:-1]) for u in grid]
        roots = sum(1 for p, q in zip(f_in, f_in[1:]) if (p < 0) != (q < 0)) + sum(1 for p, q in zip(f_out, f_out[1:]) if (p < 0) != (q < 0))
        end_in = abs(sum(math.asin(x) for x in r) - math.pi) < 1e-7  # t_1 = pi/2 exactly: both branches meet at u = 1
        if roots != 1 and not end_in:
            bad += 1
    report("Uniqueness of the cyclic polygon (grid, float)", bad == 0, f"400 side lists, {bad} with a number of solutions other than 1")


# ---------- section 2 ----------


def test_section_2(rng: random.Random) -> None:
    # Lemma 2.  Floats only away from B = pi (the bracket is of order (pi-B)^3 there); B is the sum as computed.
    worst, recheck = 1.0, []
    for _ in range(60000):
        k = rng.choice([1, 2, 3, 3, 4, 5, 8, 12])
        B0 = rng.choice([rng.uniform(0.01, math.pi - 1e-2), rng.uniform(2.5, math.pi - 1e-2), 10 ** rng.uniform(-2, 0)])
        w = [rng.gammavariate(rng.choice([0.2, 1, 10]), 1) + 1e-12 for _ in range(k)]
        t = [x * B0 / sum(w) for x in w]
        if rng.random() < 0.2 and k > 2:
            t[rng.randrange(k)] = 0.0
        B = math.fsum(t)
        left = sum(math.sin(x) for x in t) ** 2
        right = math.tan(B / 2) * (sum(math.sin(2 * x) for x in t) / 2 + math.sin(B))
        rel = (right - left) / right
        worst = min(worst, rel)
        if rel < 1e-6 and len(recheck) < 3000:
            recheck.append(t)
    set_dps(100)
    worst_re = mpf(1)
    for t in recheck:
        u = [mpf(x) for x in t]
        B = mpm.fsum(u)
        left = mpm.fsum(MP.sin(x) for x in u) ** 2
        right = MP.tan(B / 2) * (mpm.fsum(MP.sin(2 * x) for x in u) / 2 + MP.sin(B))
        worst_re = min(worst_re, (right - left) / right)
    report("Lemma 2, random (float, the near-equal ones again at 100 digits)", worst > -1e-7 and worst_re > -mpf(10) ** -80, f"60000 angle lists, zeros included: min (right-left)/right = {worst:.2e} in floats; {len(recheck)} lists below 1e-6 recomputed: min {mpm.nstr(worst_re, 3)}")
    worst_mp, eq, strict = mpf(1), mpf(0), mpf(1)
    for _ in range(3000):
        k = rng.choice([1, 2, 3, 4, 6])
        B0 = mpf(rng.choice([rng.uniform(0.01, 3.14), 10 ** rng.uniform(-12, -2), math.pi])) - (mpf(10) ** rng.uniform(-14, -1) if rng.random() < 0.5 else 0)
        if B0 >= MP.pi or B0 <= 0:
            continue
        w = [mpf(rng.gammavariate(rng.choice([0.2, 1, 10]), 1)) + mpf(10) ** -20 for _ in range(k)]
        t = [x * B0 / mpm.fsum(w) for x in w]
        B = mpm.fsum(t)
        if B >= MP.pi:
            continue
        left = mpm.fsum(MP.sin(x) for x in t) ** 2
        right = MP.tan(B / 2) * (mpm.fsum(MP.sin(2 * x) for x in t) / 2 + MP.sin(B))
        rel = (right - left) / right
        worst_mp = min(worst_mp, rel)
        if k <= 2:
            eq = max(eq, abs(rel))
        else:
            strict = min(strict, rel)
    report("Lemma 2, extreme sums (mpmath, 100 digits)", worst_mp > -mpf(10) ** -60 and eq < mpf(10) ** -50, f"lists with B from 1e-12 up to pi - 1e-14: min rel. gap {mpm.nstr(worst_mp, 3)}; equality for one or two angles to {mpm.nstr(eq, 3)}; min for three or more: {mpm.nstr(strict, 3)}")
    set_dps(40)

    # Lemma 3 and Lemma 4 from coordinates, sides of length 0 included.  Floats screen; the near-equal or negative ones are recomputed.
    w3, w4 = 1.0, 0.0
    count = 0
    again3, again4 = [], []
    for _ in range(25000):
        n = rng.choice([3, 4, 5, 5, 6, 7, 9, 13])
        zeros = rng.choice([0, 0, 1, 2]) if n >= 6 else (rng.choice([0, 1]) if n == 5 else 0)
        t = random_angles(n, rng, zeros=zeros)
        sides, area = polygon(t, FL)
        s = sum(sides) / 2
        b = [s - x for x in sides]
        for _pair in range(3):
            i, j = rng.sample(range(n), 2)
            gap = (area - b[i] * b[j] * math.tan((t[i] + t[j]) / 2)) / area
            w3 = min(w3, gap)
            if gap < 1e-5 and len(again3) < 40000:
                again3.append((t, i, j))
        if n >= 4:
            ratio = area**2 / (math.prod(b) * s ** (4 - n))
            w4 = max(w4, ratio)
            if ratio > 1 - 1e-5 and len(again4) < 40000:
                again4.append(t)
        count += 1
    set_dps(120)
    w3m, eq3, w4m, eq4, top4 = mpf(1), mpf(0), mpf(0), mpf(0), mpf(0)
    for t, i, j in again3:
        u = exact_pi_sum(t)
        sides, area = polygon(u, MP)
        s = mpm.fsum(sides) / 2
        gap = (area - (s - sides[i]) * (s - sides[j]) * MP.tan((u[i] + u[j]) / 2)) / area
        w3m = min(w3m, gap)
        if sum(1 for k, x in enumerate(u) if x > 0 and k not in (i, j)) <= 2:  # Lemma 2 with at most two positive angles
            eq3 = max(eq3, abs(gap))
    for t in again4:
        u = exact_pi_sum(t)
        sides, area = polygon(u, MP)
        s = mpm.fsum(sides) / 2
        ratio = area**2 / (mpm.fprod(s - x for x in sides) * s ** (4 - len(u)))
        w4m = max(w4m, ratio)
        if sum(1 for x in u if x > 0) == 4:
            eq4 = max(eq4, abs(ratio - 1))
        else:
            top4 = max(top4, ratio)
    report("Lemma 3 (zeros allowed; floats, then 120 digits)", w3m > -mpf(10) ** -60 and eq3 < mpf(10) ** -60, f"{count} polygons, 3 pairs each: float min (A - b_i b_j T)/A = {w3:.2e}; {len(again3)} cases below 1e-5 recomputed: min {mpm.nstr(w3m, 3)}; equality when at most two of the other sides are positive, to {mpm.nstr(eq3, 3)}")
    report("Lemma 4 (zeros allowed; floats, then 120 digits)", w4m <= 1 + mpf(10) ** -60 and eq4 < mpf(10) ** -60, f"float max A^2/(prod b_i s^(4-n)) = {w4:.10f}; {len(again4)} cases above 1 - 1e-5 recomputed: max 1 + {mpm.nstr(w4m - 1, 3)}; with exactly 4 positive sides equal to {mpm.nstr(eq4, 3)}; with 5 or more positive sides max 1 - {mpm.nstr(1 - top4, 3)}")
    # Lemma 3 and 4 on thin polygons, all pairs, at 200 digits
    set_dps(200)
    w3m, w4m = mpf(1), mpf(0)
    for n in (5, 6, 8):
        for k in range(1, 15):
            eps = mpf(10) ** -k
            for t in ([MP.pi - (n - 1) * eps] + [eps] * (n - 1), [(MP.pi - (n - 4) * eps) / 4] * 4 + [eps] * (n - 4), [MP.pi / 2 - eps, MP.pi / 2 - eps] + [2 * eps / (n - 2)] * (n - 2), [mpf(0), eps] + [(MP.pi - eps) / (n - 2)] * (n - 2), [MP.pi / 2, MP.pi / 2 - 2 * eps, eps, eps] + [mpf(0)] * (n - 4), [MP.pi / 2 + eps] + [(MP.pi / 2 - eps) / (n - 1)] * (n - 1)):
                assert abs(mpm.fsum(t) - MP.pi) < mpf(10) ** -190
                sides, area = polygon(t, MP)
                s = mpm.fsum(sides) / 2
                b = [s - x for x in sides]
                assert min(b) > 0 and area > 0
                for i in range(n):
                    for j in range(i + 1, n):
                        w3m = min(w3m, (area - b[i] * b[j] * MP.tan((t[i] + t[j]) / 2)) / area)
                w4m = max(w4m, area**2 / (mpm.fprod(b) * s ** (4 - n)))
    report("Lemma 3, 4 on thin polygons, eps down to 1e-14 (mpmath, 200 digits)", w3m > -mpf(10) ** -100 and w4m <= 1 + mpf(10) ** -100, f"min Lemma-3 gap {mpm.nstr(w3m, 3)}, max Lemma-4 ratio 1 + {mpm.nstr(w4m - 1, 3)}")
    set_dps(40)



# ---------- Proposition 6, sections 3 to 5 ----------


def O_formula(nu, q, d2, rest, M):
    """(8) with sin^2 d = d2."""
    X = sum(M.sin(y) for y in rest)
    return nu / 4 * M.tan(q / 2) * X * X - sum(M.sin(2 * y) for y in rest) / 2 - M.sin(q) * (1 + (nu - 4) / 2 * d2)


def L_fun(a, nu, q, M):
    return (a - 1) * (M.pi - q) - a * a / (nu * M.tan(q / 2)) - M.sin(q) * (1 + (nu - 4) / 2 * M.sin(q / 2) ** 2)


def M_fun(n, q, M):
    y = (M.pi - q) / (n - 2)
    return 2 * (n - 2) * M.sin(y) - (n - 2) / 2 * M.sin(2 * y) - 4 / (n * M.tan(q / 2)) - M.sin(q) * (1 + (n - 4) / 2 * M.sin(q / 2) ** 2)


def table_bound(n, q, M):
    if q >= 1:
        return "A", L_fun(3, 5, q, M)
    if n == 5:
        return "B", M_fun(5, q, M)
    if q >= 0.7:
        return "C", L_fun(3, 6, q, M)
    if n == 6:
        return "D", M_fun(6, q, M)
    if q >= M.pi / 6:
        return "E", L_fun(2.5, 7, q, M)
    return "F", L_fun(2.5, 1 + M.pi / q, q, M)


def prop6_gap(t, M=FL):
    """min over sides a_2 < a_1 (a_1 a longest side) of ((n/4) b_1 b_2 T - A)/A, with the pair."""
    n = len(t)
    sides, area = polygon(t, M)
    s = sum(sides) / 2
    i1 = max(range(n), key=lambda k: sides[k])
    best = None
    for j in range(n):
        if j != i1 and sides[j] < sides[i1] * (1 - 1e-9):
            g = (n / 4 * (s - sides[i1]) * (s - sides[j]) * M.tan((t[i1] + t[j]) / 2) - area) / area
            if best is None or g < best[0]:
                best = (g, i1, j)
    return best


def test_prop6(rng: random.Random) -> None:
    worst = {}
    count = 0
    for _ in range(50000):
        n = rng.choice([5, 5, 5, 6, 6, 7, 8, 10, 14, 30])
        zeros = rng.choice([0, 0, 0, 1, 2]) if n >= 6 else rng.choice([0, 0, 1])
        t = random_angles(n, rng, zeros=zeros)
        got = prop6_gap(t)
        if got is None:
            continue
        count += 1
        if n not in worst or got[0] < worst[n][0]:
            worst[n] = (got[0], t[got[1]] + t[got[2]])
    ok = all(v[0] > 0 for v in worst.values())
    report("Proposition 6, random (float, zeros allowed)", ok, f"{count} polygons; min ((n/4) b1 b2 T - A)/A by n: " + ", ".join(f"{n}: {v[0]:.4f} (q={v[1]:.3f})" for n, v in sorted(worst.items())))

    # adversarial: minimise the gap by local search, sides of length 0 allowed (weights may hit 0)
    out, ok = [], True
    for n in (5, 6, 7, 8, 12):
        best = (9.0, None)
        for start in range(6):
            t = random_angles(n, rng, zeros=rng.choice([0, 1]), family=rng.choice(["g", "near", "two"]))
            cur = prop6_gap(t)
            if cur is None:
                continue
            cur = cur[0]
            step = 0.3
            for it in range(5000):
                i, j = rng.sample(range(n), 2)
                u = list(t)
                move = min(step * rng.random() * (u[i] + 1e-3), u[i]) if rng.random() < 0.9 else u[i]
                u[i] -= move
                u[j] += move
                got = prop6_gap(u)
                if got is not None and got[0] < cur:
                    t, cur = u, got[0]
                if it % 1250 == 1249:
                    step /= 3
            if cur < best[0]:
                best = (cur, sorted(t, reverse=True))
        ok = ok and best[0] > 0
        out.append(f"n={n}: {best[0]:.5f} at t/pi = [" + " ".join(f"{x / math.pi:.3f}" for x in best[1]) + "]")
    report("Proposition 6, local search for a small gap", ok, "; ".join(out))

    # the candidates suggested by the search: a regular (n-1)-gon with one more side of length 0, at 40 digits
    vals = []
    ok = True
    for n in (5, 6, 7, 8, 20, 200):
        t = [MP.pi / (n - 1)] * (n - 1) + [mpf(0)]
        sides, area = polygon(t, MP)
        s = sum(sides) / 2
        g = (mpf(n) / 4 * (s - sides[0]) * s * MP.tan(t[0] / 2) - area) / area
        ok = ok and g > 0
        vals.append(f"{n}: {mpm.nstr(g, 6)}")
    report("Proposition 6 at a regular (n-1)-gon plus a side 0", ok, ", ".join(vals))


def test_section_4(rng: random.Random) -> None:
    worst_id = worst_11 = 0.0
    min_k, min_drop, steps = 9.0, 9.0, 0
    min_margin = 9.0
    for trial in range(30000):
        n = rng.choice([5, 5, 5, 6, 7, 9, 13])
        q = rng.choice([4 / 3, rng.uniform(4 / 3, 1.4), rng.uniform(4 / 3, math.pi - 1e-3)])
        B = math.pi - q
        k = n - 2
        zeros = rng.randrange(0, k - 1)
        w = [rng.gammavariate(rng.choice([0.2, 1, 5, 100]), 1) + 1e-9 for _ in range(k - zeros)]
        rest = sorted([x * B / sum(w) for x in w] + [0.0] * zeros, reverse=True)
        d2 = math.sin(rng.uniform(0, q / 2)) ** 2
        while rest[1] > 0:
            y, z, more = rest[0], rest[1], rest[2:]
            m, x, c, v = (y + z) / 2, math.cos((y - z) / 2), math.cos((y + z) / 2), sum(more) / 2
            X0, wv = sum(math.sin(u) for u in more), m + v
            new = sorted([y + z, 0.0] + more, reverse=True)
            drop = O_formula(n, q, d2, rest, FL) - O_formula(n, q, d2, new, FL)
            K = ((x + c) * ((n - 4) / 4 * math.cos(wv) * math.sin(m) - math.sin(v)) + n / 4 * X0 * math.cos(wv)) / math.sin(wv)
            worst_id = max(worst_id, abs(drop - 4 * math.sin(m) * (x - c) * K))
            min_k = min(min_k, K)
            if x - c > 1e-6:
                min_drop = min(min_drop, drop / (4 * math.sin(m) * (x - c)))
            if v > 1e-9:
                C, S = math.cos(wv), math.sin(m) / m
                min_margin = min(min_margin, K * math.sin(wv) / v - (-(1 + c) + C * S * (6 + c) / 2))
            rest = new
            steps += 1
        worst_11 = max(worst_11, abs(O_formula(n, q, d2, rest, FL) - (n - 4) / 2 * math.sin(q) * (math.sin(q / 2) ** 2 - d2)))
    ok = worst_id < 1e-9 and worst_11 < 1e-9 and min_k > 0 and min_drop > 0 and min_margin > -1e-9
    report("Section 4: (9), Lemma 7, (10), (11) for q >= 4/3", ok, f"{steps} merging steps: (9) to {worst_id:.1e}, (11) to {worst_11:.1e}, min K = {min_k:.5f}, min of K from differences of O = {min_drop:.5f}, min slack of (10) = {min_margin:.2e}")

    # local search for a small K sin(w)/v with q >= 4/3 (the two largest angles m+e >= m-e >= all others, n-4 others)
    best = 9.0
    for start in range(40):
        n = rng.choice([5, 5, 6, 7, 9])

        def value(p):
            q, m, e, others = p
            if not (4 / 3 <= q < math.pi) or e < 0 or e > m or any(o < 0 or o > m - e + 1e-15 for o in others):
                return None
            v = sum(others) / 2
            wv = m + v
            if abs(2 * wv - (math.pi - q)) > 1e-12 or v <= 0:
                return None
            x, c = math.cos(e), math.cos(m)
            K = ((x + c) * ((n - 4) / 4 * math.cos(wv) * math.sin(m) - math.sin(v)) + n / 4 * sum(math.sin(o) for o in others) * math.cos(wv)) / math.sin(wv)
            return K * math.sin(wv) / v

        for attempt in range(300):
            q = rng.choice([4 / 3, rng.uniform(4 / 3, 2.5)])
            B = math.pi - q
            small = rng.uniform(0, 1)
            others = [rng.random() for _ in range(n - 4)]
            # others <= m - e, two largest m+e, m-e, total B
            e_frac = rng.random() ** 3
            top = rng.random()
            base = [1.0 + e_frac, 1.0 - e_frac] + [o * (1 - e_frac) * top * small ** rng.choice([0, 1]) for o in others]
            ang = [x * B / sum(base) for x in base]
            m, e = (ang[0] + ang[1]) / 2, (ang[0] - ang[1]) / 2
            val = value((q, m, e, ang[2:]))
            if val is not None:
                best = min(best, val)
    report("Lemma 7, search for a small K sin(w)/v with q >= 4/3", best > 0, f"smallest value found {best:.5f} (must be > 0)")

    # information only: how far below 4/3 does K stay positive?  and is the order of merging needed?
    first_bad = None
    for q10000 in range(13333, 2000, -25):
        q = q10000 / 10000
        B = math.pi - q
        bad = False
        for n in (5, 6, 7, 9):
            for trial in range(400):
                e_frac = rng.random() ** 4
                base = [1.0 + e_frac, 1.0 - e_frac] + [rng.random() * (1 - e_frac) for _ in range(n - 4)]
                ang = [x * B / sum(base) for x in base]
                m, e, more = (ang[0] + ang[1]) / 2, (ang[0] - ang[1]) / 2, ang[2:]
                v = sum(more) / 2
                wv = m + v
                K = ((math.cos(e) + math.cos(m)) * ((n - 4) / 4 * math.cos(wv) * math.sin(m) - math.sin(v)) + n / 4 * sum(math.sin(o) for o in more) * math.cos(wv)) / math.sin(wv)
                if K <= 0:
                    bad = True
        if bad:
            first_bad = q
            break
    print(f"      info: scanning q downwards from 4/3, K <= 0 first seen at q = {first_bad} (Lemma 7 claims nothing there)")
    neg = 0
    for trial in range(20000):
        n = rng.choice([5, 6, 7, 9])
        q = rng.uniform(4 / 3, 3.0)
        B = math.pi - q
        w = [rng.gammavariate(rng.choice([0.2, 1, 5]), 1) + 1e-9 for _ in range(n - 2)]
        ang = [x * B / sum(w) for x in w]
        i, j = rng.sample(range(n - 2), 2)
        y, z = max(ang[i], ang[j]), min(ang[i], ang[j])
        more = [ang[k] for k in range(n - 2) if k not in (i, j)]
        m, e, v = (y + z) / 2, (y - z) / 2, sum(more) / 2
        wv = m + v
        K = ((math.cos(e) + math.cos(m)) * ((n - 4) / 4 * math.cos(wv) * math.sin(m) - math.sin(v)) + n / 4 * sum(math.sin(o) for o in more) * math.cos(wv)) / math.sin(wv)
        neg += K <= 0
    print(f"      info: merging an arbitrary pair instead of the two largest, q >= 4/3: K <= 0 in {neg} of 20000 trials")


def test_section_5(rng: random.Random) -> None:
    counts = {c: 0 for c in "ABCDEF"}
    slack = {c: 9.0 for c in "ABCDEF"}
    worst_12 = worst_d = worst_mono = worst_13 = 9.0
    worst_8 = 0.0
    tried = 0
    while tried < 60000:
        n = rng.choice([5, 5, 5, 5, 6, 6, 6, 7, 7, 8, 9, 12, 20, 40])
        zeros = rng.choice([0, 0, 0, 1]) if n >= 5 else 0
        fam = rng.choice(["g", "near", "two", "tiny", "sq"])
        if fam == "sq":  # near a regular (n-1)-gon with one short side, the tight place for n = 5, 6
            eps = 10 ** rng.uniform(-6, -0.5)
            w = [1 + eps * rng.uniform(-1, 1) for _ in range(n - 1)] + [eps * rng.random()]
            t = [x * math.pi / sum(w) for x in w]
        else:
            t = random_angles(n, rng, zeros=zeros, family=fam)
        tried += 1
        sides, area = polygon(t, FL)
        s = sum(sides) / 2
        i1 = max(range(n), key=lambda k: sides[k])
        js = [j for j in range(n) if j != i1 and sides[j] < sides[i1] * (1 - 1e-9)]
        if not js:
            continue
        j = rng.choice(js)
        q, d = t[i1] + t[j], (t[i1] - t[j]) / 2
        if q > 4 / 3:
            continue
        rest = [t[k] for k in range(n) if k not in (i1, j)]
        O_geo = n / 4 * (s - sides[i1]) * (s - sides[j]) * math.tan(q / 2) - area  # (7), R = 1
        worst_8 = max(worst_8, abs(O_geo - O_formula(n, q, math.sin(d) ** 2, rest, FL)))
        half = math.sin(q / 2) ** 2
        On = O_formula(n, q, half, rest, FL)
        worst_12 = min(worst_12, n - (1 + math.pi / q))
        worst_d = min(worst_d, O_geo - On)
        worst_mono = min(worst_mono, On - O_formula(n - rng.random(), q, half, rest, FL))
        for a in (0.5, 2.0, 2.5, 3.0):
            for nu in (n, max(4.0, n - 1.5)):
                rhs = sum(a * math.sin(y) - math.sin(2 * y) / 2 for y in rest) - a * a / (nu * math.tan(q / 2)) - math.sin(q) * (1 + (nu - 4) / 2 * half)
                worst_13 = min(worst_13, O_formula(nu, q, half, rest, FL) - rhs)
        name, bound = table_bound(n, q, FL)
        counts[name] += 1
        slack[name] = min(slack[name], On - bound, bound)
    ok = worst_8 < 1e-9 and min(worst_12, worst_d, worst_mono, worst_13) > -1e-9 and all(counts.values()) and all(v > -1e-9 for v in slack.values())
    report(
        "Section 5 chain O >= O_n >= table bound > 0 (float)",
        ok,
        f"(8) to {worst_8:.1e}; min n-(1+pi/q) = {worst_12:.2e}; min O-O_n = {worst_d:.2e}; O_n monotone in n: {worst_mono:.2e}; (13): {worst_13:.2e}; "
        + "cases " + ", ".join(f"{c}: {counts[c]} (min of O_n-bound and bound: {slack[c]:.4f})" for c in "ABCDEF"),
    )

    # Lemma 8
    low8, conv, f43 = mpf(9), mpf(9), None
    for i in range(0, 2001):
        tt = mpf(4) / 3 * i / 2000
        for a in (mpf(1) / 100, mpf(1) / 2, 1, 2, mpf(5) / 2, mpf(299) / 100, 3):
            low8 = min(low8, a * MP.sin(tt) - MP.sin(2 * tt) / 2 - (a - 1) * tt)
        if tt <= 1:
            conv = min(conv, -2 * MP.sin(tt) + 2 * MP.sin(2 * tt))
    f43 = 3 * MP.sin(mpf(4) / 3) - MP.sin(mpf(8) / 3) / 2 - mpf(8) / 3
    over = mpf("3.05") * MP.sin(mpf(4) / 3) - MP.sin(mpf(8) / 3) / 2 - mpf("2.05") * mpf(4) / 3
    report("Lemma 8", low8 >= 0 and conv >= 0 and f43 > 0, f"min of g(t)-(a-1)t on the grid = {mpm.nstr(low8, 3)} (at t = 0), value at a = 3, t = 4/3: {mpm.nstr(f43, 8)}; min g'' on [0,1] for a = 2: {mpm.nstr(conv, 3)}; (for a = 3.05 the value at 4/3 is {mpm.nstr(over, 3)})")


# ---------- Lemma 9: grid values and an independent interval-arithmetic proof ----------


def test_lemma_9() -> None:
    pi = MP.pi
    cases = [
        ("A", lambda q: L_fun(3, 5, q, MP), mpf(1), mpf(4) / 3, "25/1000"),
        ("B", lambda q: M_fun(5, q, MP), pi / 4, mpf(1), "20/1000"),
        ("C", lambda q: L_fun(3, 6, q, MP), mpf(7) / 10, mpf(1), "26/1000"),
        ("D", lambda q: M_fun(6, q, MP), pi / 5, mpf(7) / 10, "52/1000"),
        ("E", lambda q: L_fun(mpf(5) / 2, 7, q, MP), pi / 6, mpf(7) / 10, "22/1000"),
        ("F", lambda q: L_fun(mpf(5) / 2, 1 + pi / q, q, MP), mpf(10) ** -12, pi / 6, "19/1000"),
    ]
    out, ok = [], True
    for name, f, lo, hi, margin in cases:
        vals = [(f(lo + (hi - lo) * i / 4000), lo + (hi - lo) * i / 4000) for i in range(4001)]
        low, at = min(vals)
        ok = ok and low > 0
        out.append(f"{name}: {mpm.nstr(low, 5)} at q={mpm.nstr(at, 5)} (recorded margin {margin})")
    report("Lemma 9, least values on a grid of 4001 points (mpmath)", ok, "; ".join(out))

    def rhs16(q):
        return mpf(3) / 2 * (pi - q) - mpf(25) / 4 / ((pi + q) * (mpf(1) / 2 + q * q / 24)) - (q - q**3 / 6 + q**5 / 120) - (pi - 3 * q) * q * q / 8

    low16, worst = mpf(9), mpf(9)
    for i in range(0, 4001):
        q = pi / 6 * i / 4000
        r = rhs16(q)
        low16 = min(low16, r)
        if i:
            worst = min(worst, L_fun(mpf(5) / 2, 1 + pi / q, q, MP) - r)
    report("(16)", low16 > 0 and worst >= 0, f"least value of its right side on [0, pi/6]: {mpm.nstr(low16, 5)}; min of L(5/2, 1+pi/q, q) minus that right side: {mpm.nstr(worst, 3)}")

    # independent proof on whole intervals with mpmath's interval arithmetic (outward rounding), 3000 parts each
    def iL(a, nu, q):
        return (a - 1) * (iv.pi - q) - a * a / (nu * iv.tan(q / 2)) - iv.sin(q) * (1 + (nu - 4) / 2 * iv.sin(q / 2) ** 2)

    def iM(n, q):
        y = (iv.pi - q) / (n - 2)
        return 2 * (n - 2) * iv.sin(y) - iv.mpf(n - 2) / 2 * iv.sin(2 * y) - 4 / (n * iv.tan(q / 2)) - iv.sin(q) * (1 + iv.mpf(n - 4) / 2 * iv.sin(q / 2) ** 2)

    def i16(q):
        return iv.mpf(3) / 2 * (iv.pi - q) - iv.mpf(25) / 4 / ((iv.pi + q) * (iv.mpf(1) / 2 + q * q / 24)) - (q - q**3 / 6 + q**5 / 120) - (iv.pi - 3 * q) * q * q / 8

    icases = [
        ("A", lambda q: iL(iv.mpf(3), 5, q), iv.mpf(1), iv.mpf(4) / 3),
        ("B", lambda q: iM(5, q), iv.pi / 4, iv.mpf(1)),
        ("C", lambda q: iL(iv.mpf(3), 6, q), iv.mpf(7) / 10, iv.mpf(1)),
        ("D", lambda q: iM(6, q), iv.pi / 5, iv.mpf(7) / 10),
        ("E", lambda q: iL(iv.mpf(5) / 2, 7, q), iv.pi / 6, iv.mpf(7) / 10),
        ("F: right side of (16) on [0, pi/6]", i16, iv.mpf(0), iv.pi / 6),
        ("F: L(5/2, 1+pi/q, q) itself on [1/100, pi/6]", lambda q: iL(iv.mpf(5) / 2, 1 + iv.pi / q, q), iv.mpf(1) / 100, iv.pi / 6),
    ]
    out, ok = [], True
    parts = 3000
    for name, f, lo, hi in icases:
        least = None
        for i in range(parts):
            u = lo + (hi - lo) * i / parts
            v = lo + (hi - lo) * (i + 1) / parts
            box = iv.mpf([u.a, v.b])  # contains the whole part, also at the ends lo.a and hi.b
            val = f(box).a
            least = val if least is None else min(least, val)
        ok = ok and least > 0
        out.append(f"{name}: > {mpm.nstr(mpf(least), 4)}")
    report("Lemma 9 on whole intervals, own interval arithmetic (mpmath.iv, 3000 parts)", ok, "; ".join(out))


def main() -> int:
    rng = random.Random(20261227)
    test_theorem(rng)
    test_section_1(rng)
    test_section_2(rng)
    test_prop6(rng)
    test_section_4(rng)
    test_section_5(rng)
    test_lemma_9()
    print(f"total time {time.time() - START:.1f} s; failures: {FAILS if FAILS else 'none'}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
