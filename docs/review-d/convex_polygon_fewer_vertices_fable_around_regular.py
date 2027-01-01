"""CV2 program 4 (floating point: evidence only): the least area of a convex polygon with at most m = n - k sides around
a regular n-gon, searched among ALL supporting lines, not only the lines of sides (Lemma 11), and Theorem 3 (b) directly.

Nothing is imported from the repository. Two independent searches for the least area:
  S1 (structured): m - 1 sides along sides of P (every choice) and one free supporting line, whose direction runs through
      a grid that contains all side directions, followed by a golden-section refinement. By the lemma of DePano quoted in
      arXiv:2108.00326 (Lemma 2.1) a least polygon of this form exists; the search does not depend on that lemma being
      true, since every polygon it evaluates contains P and so gives an upper bound for the least area.
  S2 (free): all m directions free, random starts, coordinate descent over supporting lines.
For each (n, k) it prints tau = (n - 2k) tan(pi/n) + k tan(2 pi/n), the two least areas found and whether tau < 2 + pi/2.
Lemma 11 claims least = tau when tau < 2 + pi/2: a value below tau - 1e-7 there makes the program FAIL.
Where tau >= 2 + pi/2 the lemma says nothing; the values are printed as information.
Last part: the 11-gon of Theorem 3 (b) (regular 10-gon plus a corner near the midpoint of a side), least 6-gon around it.
"""
import math
import random
import sys
from itertools import combinations

import numpy as np

TWO_PI = 2 * math.pi
LIMIT = 2 + math.pi / 2


def regular(n):
    r = 1 / math.cos(math.pi / n)
    return np.array([(r * math.cos(math.pi * (2 * i + 1) / n), r * math.sin(math.pi * (2 * i + 1) / n)) for i in range(n)])


def side_normals(pts):
    n = len(pts)
    out = []
    for i in range(n):
        e = pts[(i + 1) % n] - pts[i]
        out.append(math.atan2(-e[0], e[1]) % TWO_PI)  # outer normal of a counterclockwise polygon: (e_y, -e_x)
    return out


def support(pts, theta):
    theta = np.atleast_1d(theta)
    return (np.cos(theta)[:, None] * pts[:, 0][None, :] + np.sin(theta)[:, None] * pts[:, 1][None, :]).max(axis=1)


def area_normals(pts, angles):
    """area of the polygon bounded by the supporting lines of pts with these normal angles; inf if not bounded"""
    ang = np.sort(np.mod(np.asarray(angles, dtype=float), TWO_PI))
    gaps = np.diff(np.append(ang, ang[0] + TWO_PI))
    if gaps.max() >= math.pi - 1e-9:
        return math.inf
    keep = np.append(True, np.diff(ang) > 1e-12)
    if not keep.all():
        ang = ang[keep]
        if len(ang) < 3:
            return math.inf
    h = support(pts, ang)
    a, b = ang, np.roll(ang, -1)
    ha, hb = h, np.roll(h, -1)
    s = np.sin(b - a)
    x = (ha * np.sin(b) - hb * np.sin(a)) / s
    y = (hb * np.cos(a) - ha * np.cos(b)) / s
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def structured(pts, m, grid=241):
    """S1: m - 1 flush sides and one free line (or m flush sides, when the free line falls on a side direction)"""
    normals = side_normals(pts)
    n = len(pts)
    best, arg = math.inf, None
    base = np.linspace(0, TWO_PI, grid, endpoint=False)
    thetas = np.sort(np.concatenate([base, np.array(normals)]))
    cos_t, sin_t = np.cos(thetas), np.sin(thetas)
    h_t = support(pts, thetas)
    for chosen in combinations(range(n), m - 1):
        fixed = [normals[i] for i in chosen]
        order = sorted(range(m - 1), key=lambda j: fixed[j])
        ang = [fixed[j] for j in order]
        gaps = [(ang[(j + 1) % (m - 1)] - ang[j]) % TWO_PI for j in range(m - 1)]
        wide = [j for j in range(m - 1) if gaps[j] >= math.pi - 1e-9]
        if len(wide) > 1:
            continue
        h = support(pts, np.array(ang))
        # corners between consecutive flush lines (only valid where the gap is < pi)
        corner = []
        for j in range(m - 1):
            a, b = ang[j], ang[(j + 1) % (m - 1)]
            s = math.sin(b - a)
            corner.append(None if abs(s) < 1e-12 or gaps[j] >= math.pi - 1e-9 else ((h[j] * math.sin(b) - h[(j + 1) % (m - 1)] * math.sin(a)) / s, (h[(j + 1) % (m - 1)] * math.cos(a) - h[j] * math.cos(b)) / s))
        for j in (wide if wide else range(m - 1)):
            a, b = ang[j], ang[(j + 1) % (m - 1)]
            rel = np.mod(thetas - a, TWO_PI)
            mask = (rel > 1e-9) & (rel < gaps[j] - 1e-9) & (rel < math.pi - 1e-9) & (gaps[j] - rel < math.pi - 1e-9)
            if not mask.any():
                continue
            ct, st, ht = cos_t[mask], sin_t[mask], h_t[mask]
            # X = line a meets the free line, Y = free line meets line b
            sa = st * math.cos(a) - ct * math.sin(a)  # sin(theta - a)
            sb = math.sin(b) * ct - math.cos(b) * st  # sin(b - theta)
            ha, hb = h[j], h[(j + 1) % (m - 1)]
            xX = (ha * st - ht * math.sin(a)) / sa
            yX = (ht * math.cos(a) - ha * ct) / sa
            xY = (ht * math.sin(b) - hb * st) / sb
            yY = (hb * ct - ht * math.cos(b)) / sb
            # polygon: corners after b ... up to the corner before a, then X, Y
            rest = [corner[(j + 1 + i) % (m - 1)] for i in range(m - 2)]
            if any(c is None for c in rest):
                continue
            total = xX * yY - xY * yX
            total = total + (xY * rest[0][1] - rest[0][0] * yY) + (rest[-1][0] * yX - xX * rest[-1][1])
            for i in range(len(rest) - 1):
                total = total + (rest[i][0] * rest[i + 1][1] - rest[i + 1][0] * rest[i][1])
            areas = 0.5 * total
            i = int(np.argmin(areas))
            if areas[i] < best - 1e-12:
                theta = float(thetas[mask][i])
                # golden-section refinement of the free direction
                lo, hi = theta - TWO_PI / grid, theta + TWO_PI / grid
                f = lambda t: area_normals(pts, ang + [t])
                g = (math.sqrt(5) - 1) / 2
                c, d = hi - g * (hi - lo), lo + g * (hi - lo)
                fc, fd = f(c), f(d)
                for _ in range(40):
                    if fc < fd:
                        hi, d, fd = d, c, fc
                        c = hi - g * (hi - lo)
                        fc = f(c)
                    else:
                        lo, c, fc = c, d, fd
                        d = lo + g * (hi - lo)
                        fd = f(d)
                value = min(float(areas[i]), fc, fd)
                if value < best:
                    best, arg = value, (chosen, theta)
    return best, arg


def free(pts, m, rng, starts, sweeps=25):
    """S2: coordinate descent over m free supporting directions"""
    normals = side_normals(pts)
    best = math.inf
    for s in range(starts):
        if s % 3 == 0:
            ang = sorted(rng.sample(normals, m)) if m <= len(normals) else None
            ang = [a + rng.gauss(0, 0.05) for a in ang]
        elif s % 3 == 1:
            off = rng.uniform(0, TWO_PI)
            ang = [off + TWO_PI * j / m + rng.gauss(0, 0.2) for j in range(m)]
        else:
            ang = sorted(rng.uniform(0, TWO_PI) for _ in range(m))
        value = area_normals(pts, ang)
        width = 0.5
        for sweep in range(sweeps):
            improved = False
            for j in range(m):
                cands = [ang[j] + width * t for t in (-1, -0.5, -0.25, -0.1, 0.1, 0.25, 0.5, 1)] + [a for a in normals if abs(((a - ang[j] + math.pi) % TWO_PI) - math.pi) < 2 * width]
                for cnd in cands:
                    trial = ang[:j] + [cnd] + ang[j + 1:]
                    v = area_normals(pts, trial)
                    if v < value - 1e-13:
                        ang, value, improved = trial, v, True
            if not improved:
                width *= 0.5
                if width < 1e-6:
                    break
        best = min(best, value)
    return best


def main():
    rng = random.Random(5)
    ok = True
    cases = [  # (n, k, role)
        (8, 1, "a"), (9, 1, "a"), (10, 1, "a"), (12, 1, "a"), (9, 2, "a"), (10, 2, "a"), (11, 2, "a"), (12, 2, "a"), (14, 3, "a"),
        (10, 4, "b"), (11, 4, "b"), (12, 4, "b"), (12, 5, "b"), (13, 5, "b"),
        (5, 1, "-"), (6, 1, "-"), (7, 1, "-"), (5, 2, "-"), (6, 2, "-"), (7, 2, "-"), (8, 2, "-"), (6, 3, "-"), (7, 3, "-"), (8, 3, "-"), (9, 3, "-"), (8, 4, "-"), (9, 4, "-"), (10, 5, "-"),
    ]
    print("role a: pair of Theorem 3 (a); b: pair (N, k-1) used by Theorem 3 (b); -: outside both")
    for n, k, role in cases:
        m = n - k
        pts = regular(n)
        tau = (n - 2 * k) * math.tan(math.pi / n) + k * math.tan(2 * math.pi / n)
        flush = min(area_normals(pts, [TWO_PI * i / n for i in chosen]) for chosen in combinations(range(n), m))
        s1, arg = structured(pts, m)
        s2 = free(pts, m, rng, 12 if n <= 10 else 6)
        least = min(s1, s2, flush)
        applies = tau < LIMIT
        verdict = "least = tau" if abs(least - tau) < 1e-7 else ("least < tau" if least < tau else "least > tau ??")
        if applies and least < tau - 1e-7:
            ok = False
            verdict += "   <-- contradicts Lemma 11"
        if abs(flush - tau) > 1e-9:
            ok = False
            verdict += "   <-- flush minimum is not tau"
        if role in "ab" and not applies:
            ok = False
            verdict += "   <-- condition of Lemma 11 fails for a pair that needs it"
        print(f"({n:2d},{k}) role {role}  tau = {tau:.6f} ({'<' if applies else '>='} 2 + pi/2)  flush {flush:.6f}  S1 {s1:.6f}  S2 {s2:.6f}  {verdict}", flush=True)
    # Theorem 3 (b) directly for (n, k) = (11, 5): regular 10-gon plus one corner just outside the midpoint of a side
    for depth in (1e-2, 1e-3, 1e-4):
        base = regular(10)
        mid = (base[0] + base[1]) / 2
        e = base[1] - base[0]
        out = np.array([e[1], -e[0]]) / np.hypot(*e)
        pts = np.vstack([base[:1], (mid + depth * out)[None, :], base[1:]])
        x, y = pts[:, 0], pts[:, 1]
        A = 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
        s1, _ = structured(pts, 6)
        s2 = free(pts, 6, rng, 6)
        ratio = min(s1, s2) / A
        c = lambda q: math.tan(math.pi / q) * math.tan(2 * math.pi / q) / q
        line = f"Theorem 3 (b), (n, k) = (11, 5), corner {depth:g} outside: least 6-gon/area = {ratio:.6f};  1 + 5 c(11) = {1 + 5 * c(11):.6f};  1 + 4 c(10) = {1 + 4 * c(10):.6f}"
        if depth <= 1e-3 and not ratio > 1 + 5 * c(11):
            ok = False
            line += "   <-- not larger"
        print(line, flush=True)
    print("floating point only: evidence, not proof")
    print("OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
