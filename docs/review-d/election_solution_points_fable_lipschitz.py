"""Task J2c, program 5: statement (7) of section 4 of problems/election_solution_points/PROOF.md and its new reason,
tested from the definitions of STATEMENT.md in the plane.  FLOATING POINT (numpy): evidence, not proof.

Definitions (majority rule, n voters).  y beats z if more than half of the voters are strictly closer to y than to z.
 f(x)   = least d >= 0 such that for every y other than x some point z with |z - x| <= d is not beaten by y.
 eps(x) = least e >= 0 such that for every y at least half of the voters have |v - x| <= |v - y| + e.

From the definition, f(x) = sup over y != x of g_x(y), g_x(y) = distance from x to the set N(y) of the points that y
does not beat.  N(y) is the union, over the sets T of ceil(n/2) voters, of the intersections of the closed discs
D(v, |v - y|), v in T.  The distance from x to such an intersection is found from candidates: x itself, the nearest
point of one circle, the crossing points of two circles (each accepted only if it lies in all discs of T), and y.
eps(x) = sup over y of the (floor(n/2)+1)-th largest of the numbers |v - x| - |v - y|.

Both suprema over y are taken by branch and bound on squares.  For eps the bound "value at the centre + half
diagonal" follows from the definition (each gain is 1-Lipschitz in y).  For f the same bound is used; it needs that
g_x is 1-Lipschitz in y, which follows from Lemma 1 of PROOF.md (g_x(y) is the distance from y to the complement of
the win set), a part that was reviewed before; the value returned is in any case a lower bound for f(x) by the
definition alone.  The bound is also tested here on random pairs y, y'.

Checked, for voters n = 3, 4, 5 (random, and the five voters of section 5) and points x, x' at distances from 0.01
to 60 (also pairs far out on a ray, where the ratio is close to 1):
  eps(x) <= f(x);  |eps(x) - eps(x')| <= |x - x'|;  |f(x) - f(x')| <= |x - x'|     (tolerance 2e-4)
and the two facts the new reason uses: x is not beaten by x (no voter is strictly closer to x than to x), so
g_{x'}(x) <= |x - x'|, and D(x', d + |x - x'|) contains D(x, d).
"""
import itertools
import math
import sys
import time

import numpy as np

T0 = time.time()
rng = np.random.default_rng(5)
FAIL = []
COUNT = {}
TOL = 2e-4


def need(cond, what):
    COUNT[what] = COUNT.get(what, 0) + 1
    if not cond:
        FAIL.append(what)


def g_vals(W, x, Y):
    """g_x(y) for the rows y of Y."""
    n = len(W)
    tsize = (n + 1) // 2
    K = len(Y)
    rho = np.linalg.norm(Y[:, None, :] - W[None, :, :], axis=2)  # K x n, radii |v - y|
    dx = np.linalg.norm(x - W, axis=1)
    dyx = np.linalg.norm(Y - x, axis=1)
    tol = 1e-9
    best = np.full(K, np.inf)
    for T in itertools.combinations(range(n), tsize):
        dT = dyx.copy()  # y itself lies in every disc of T
        inside = np.stack([dx[i] <= rho[:, i] + tol for i in T], axis=1)
        dT = np.where(inside.all(axis=1), 0.0, dT)
        for a, i in enumerate(T):
            if dx[i] == 0:
                continue
            P = W[i] + rho[:, i, None] * (x - W[i]) / dx[i]
            ok = ~inside[:, a]
            for j in T:
                if j != i:
                    ok &= np.linalg.norm(P - W[j], axis=1) <= rho[:, j] + tol
            dT = np.where(ok, np.minimum(dT, dx[i] - rho[:, i]), dT)
        for i, j in itertools.combinations(T, 2):
            D = np.linalg.norm(W[j] - W[i])
            if D == 0:
                continue
            u = (W[j] - W[i]) / D
            nrm = np.array([-u[1], u[0]])
            ell = (rho[:, i] ** 2 - rho[:, j] ** 2 + D * D) / (2 * D)
            h2 = rho[:, i] ** 2 - ell ** 2
            real = h2 >= -1e-12
            h = np.sqrt(np.clip(h2, 0, None))
            for sg in (1.0, -1.0):
                P = W[i] + ell[:, None] * u + sg * h[:, None] * nrm
                ok = real.copy()
                for k in T:
                    if k != i and k != j:
                        ok &= np.linalg.norm(P - W[k], axis=1) <= rho[:, k] + tol
                dT = np.where(ok, np.minimum(dT, np.linalg.norm(P - x, axis=1)), dT)
        best = np.minimum(best, dT)
    return best


def gain_kth(W, x, Y):
    n = len(W)
    R = np.linalg.norm(x - W, axis=1)
    gains = R[None, :] - np.linalg.norm(Y[:, None, :] - W[None, :, :], axis=2)
    return -np.sort(-gains, axis=1)[:, n // 2]


def sup_bb(value, W, x, tol=2e-5):
    """sup over y of value(y) for a function that is 1-Lipschitz in y and <= 0 outside the discs about the voters
    through x; returns (lower, upper)."""
    R = np.linalg.norm(x - W, axis=1)
    lo = (W - R[:, None]).min(axis=0)
    hi = (W + R[:, None]).max(axis=0)
    half = float((hi - lo).max()) / 2
    cells = ((lo + hi) / 2)[None, :]
    best = 0.0
    offs = np.array([(-1, -1), (-1, 1), (1, -1), (1, 1)], dtype=float)
    while True:
        hd = half * math.sqrt(2)
        vals = value(W, x, cells)
        best = max(best, float(vals.max()))
        if hd < tol:
            return best, best + hd
        cells = cells[vals + hd >= best]
        half /= 2
        cells = (cells[:, None, :] + half * offs[None, :, :]).reshape(-1, 2)


def f_and_eps(W, x):
    f_lo, f_hi = sup_bb(g_vals, W, x)
    e_lo, e_hi = sup_bb(gain_kth, W, x)
    return f_lo, e_lo


TOVEY = np.array([(4, 8), (6, 3), (11, 14), (1, 5), (9, 2.5)], dtype=float)
configs = [TOVEY]
for n in (3, 3, 3, 4, 5, 5):
    configs.append(rng.uniform(0, 10, size=(n, 2)))

worst_f = worst_e = 0.0
npairs = 0
for W in configs:
    n = len(W)
    cen = W.mean(axis=0)
    pts = [cen, cen + rng.normal(size=2) * 2, cen + rng.normal(size=2) * 6]
    base = pts[1]
    u = rng.normal(size=2)
    u /= np.linalg.norm(u)
    pts += [base + 0.01 * u, base + 0.3 * u, cen + 40 * u, cen + 41 * u, cen + 41 * u + 0.5 * np.array([-u[1], u[0]]), W[0], W[0] + 0.2 * u]
    vals = [f_and_eps(W, x) for x in pts]
    for (f, e), x in zip(vals, pts):
        need(e <= f + TOL, "eps(x) <= f(x)")
    for a in range(len(pts)):
        for b in range(a + 1, len(pts)):
            dist = float(np.linalg.norm(pts[a] - pts[b]))
            df = abs(vals[a][0] - vals[b][0])
            de = abs(vals[a][1] - vals[b][1])
            need(df <= dist + TOL, "|f(x) - f(x')| <= |x - x'|")
            need(de <= dist + TOL, "|eps(x) - eps(x')| <= |x - x'|")
            if dist > 0.2:
                worst_f = max(worst_f, df / dist)
                worst_e = max(worst_e, de / dist)
            npairs += 1
    # the two facts of the new reason
    for a in range(len(pts)):
        x = pts[a]
        need(int((np.linalg.norm(W - x, axis=1) < np.linalg.norm(W - x, axis=1)).sum()) == 0, "no voter is strictly closer to x than to x: x does not beat x")
        for b in range(len(pts)):
            if a != b:
                gx = float(g_vals(W, pts[b], x[None, :])[0])  # y = x in the definition of f(x')
                need(gx <= float(np.linalg.norm(x - pts[b])) + 1e-9, "g_{x'}(x) <= |x - x'|: the case y = x")
    # g_x is 1-Lipschitz in y (used only for the upper side of the branch and bound for f)
    x = pts[1]
    Y1 = cen + rng.normal(size=(400, 2)) * 4
    Y2 = Y1 + rng.normal(size=(400, 2)) * rng.choice([0.01, 0.1, 1.0], size=(400, 1))
    d12 = np.linalg.norm(Y1 - Y2, axis=1)
    need(bool((np.abs(g_vals(W, x, Y1) - g_vals(W, x, Y2)) <= d12 + 1e-7).all()), "g_x(y) is 1-Lipschitz in y on random pairs")
    print(f"n = {n}: f, eps at the centroid: {vals[0][0]:.5f}, {vals[0][1]:.5f}; far out on a ray (distance 40, 41): f {vals[5][0]:.4f}, {vals[6][0]:.4f}; eps {vals[5][1]:.4f}, {vals[6][1]:.4f}")

# disc inclusion, exact in integers for a sample: |z - x| <= d  =>  |z - x'| <= d + |x - x'|  (triangle inequality)
import random
random.seed(2)
for _ in range(20000):
    x = (random.randint(-9, 9), random.randint(-9, 9))
    xp = (random.randint(-9, 9), random.randint(-9, 9))
    z = (random.randint(-9, 9), random.randint(-9, 9))
    a2 = (z[0] - x[0]) ** 2 + (z[1] - x[1]) ** 2     # |z - x|^2 =: d^2
    b2 = (x[0] - xp[0]) ** 2 + (x[1] - xp[1]) ** 2   # |x - x'|^2
    c2 = (z[0] - xp[0]) ** 2 + (z[1] - xp[1]) ** 2   # |z - x'|^2
    # c <= a + b  <=>  c^2 - a^2 - b^2 <= 2ab  <=>  (lhs <= 0) or lhs^2 <= 4 a^2 b^2
    lhs = c2 - a2 - b2
    need(lhs <= 0 or lhs * lhs <= 4 * a2 * b2, "D(x', d + |x - x'|) contains D(x, d) (integers, exact)")

# a test of the program itself: for three voters the least finagle radius is the radius of the inner Soddy circle of
# the triangle (the formula in report_finagle_radius of the author's program epscore5.c, which was read, not run;
# its source, Wuffle, Feld, Owen and Grofman 1989, was not opened).  Minimise f, computed from the definition, over x.
W = np.array([(0, 0), (7, 1), (2, 5)], dtype=float)
sa, sb, sc = np.linalg.norm(W[1] - W[2]), np.linalg.norm(W[0] - W[2]), np.linalg.norm(W[0] - W[1])
sp = (sa + sb + sc) / 2
al, be, ga = 1 / (sp - sa), 1 / (sp - sb), 1 / (sp - sc)
soddy = 1 / (al + be + ga + 2 * math.sqrt(al * be + al * ga + be * ga))
xm = W.mean(axis=0)
fm = sup_bb(g_vals, W, xm, tol=5e-6)[0]
h = 0.5
while h > 1e-4:
    moved = True
    while moved:
        moved = False
        for k in range(12):
            c = xm + h * np.array([math.cos(k * math.pi / 6), math.sin(k * math.pi / 6)])
            fc = sup_bb(g_vals, W, c, tol=5e-6)[0]
            if fc < fm - 1e-12:
                fm, xm, moved = fc, c, True
    h /= 2
print(f"three voters (0,0), (7,1), (2,5): least f found from the definition {fm:.6f} at ({xm[0]:.4f}, {xm[1]:.4f}); inner Soddy radius {soddy:.6f}")
need(abs(fm - soddy) < 1e-4, "self-test: least f for three voters = inner Soddy radius")

print("pairs of points:", npairs, "; largest |f(x)-f(x')|/|x-x'|: %.5f" % worst_f, "; largest |eps(x)-eps(x')|/|x-x'|: %.5f" % worst_e)
for k in sorted(COUNT):
    print(f"{COUNT[k]:7d} checks: {k}")
print("time %.1f s" % (time.time() - T0))
if FAIL:
    print("failed:", sorted(set(FAIL)))
    print("FAIL")
    sys.exit(1)
print("OK")
