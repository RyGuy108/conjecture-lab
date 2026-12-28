"""Referee, part 4: sections 4 and 5 end to end on sets near E*, the largest equilateral triangle, and a search for sets beating the claimed maxima.

Floating point; evidence, not proof. Nothing is imported from the problem folder.
"""
import math
import random
import sys
import time
from itertools import combinations, permutations, product

import numpy as np

T0 = time.time()
BAD = []
SQ3 = math.sqrt(3.0)
W0 = math.sqrt(4 + SQ3)
CMAX = 2 / 3 * (2 - SQ3) * W0
WMAX = 1 + math.sqrt(2)
RHO = 0.80307
D60 = math.pi / 3
rng = random.Random(4)


def check(name, cond, info=""):
    print(("  ok   " if cond else "  FAIL ") + name + (" " + str(info) if info else ""))
    if not cond:
        BAD.append(name)


def sub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def dot(p, q):
    return p[0] * q[0] + p[1] * q[1]


def crs(p, q):
    return p[0] * q[1] - p[1] * q[0]


def hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and crs(sub(lower[-1], lower[-2]), sub(p, lower[-1])) <= 1e-13:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and crs(sub(upper[-1], upper[-2]), sub(p, upper[-1])) <= 1e-13:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def halfplanes(poly):
    out = []
    m = len(poly)
    for i in range(m):
        p, q = poly[i], poly[(i + 1) % m]
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        n = ((q[1] - p[1]) / ln, -(q[0] - p[0]) / ln)
        out.append((n, n[0] * p[0] + n[1] * p[1]))
    return out


def width(poly, hp):
    return min(b - min(n[0] * v[0] + n[1] * v[1] for v in poly) for n, b in hp)


def diameter(poly):
    return max(math.dist(p, q) for p, q in combinations(poly, 2))


def inradius(hp):
    best = None
    for i, j, k in combinations(range(len(hp)), 3):
        (a, p), (b, q), (c, s) = hp[i], hp[j], hp[k]
        det = a[0] * (b[1] - c[1]) - a[1] * (b[0] - c[0]) + (b[0] * c[1] - b[1] * c[0])
        if abs(det) < 1e-12:
            continue
        zx = (p * (b[1] - c[1]) - a[1] * (q - s) + (q * c[1] - b[1] * s)) / det
        zy = (a[0] * (q - s) - p * (b[0] - c[0]) + (b[0] * s - q * c[0])) / det
        r = p - a[0] * zx - a[1] * zy
        if r <= 0 or (best and r <= best[0]):
            continue
        if all(n[0] * zx + n[1] * zy + r <= bb + 1e-10 for n, bb in hp):
            best = (r, (zx, zy), (i, j, k))
    return best


def mincircle(poly):
    best = (math.inf, None, None)
    for p, q in combinations(poly, 2):
        z = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        rad = math.dist(p, q) / 2
        if rad < best[0] and all(math.dist(z, x) <= rad + 1e-11 for x in poly):
            best = (rad, z, [p, q])
    for p, q, s in combinations(poly, 3):
        b, c = sub(q, p), sub(s, p)
        d = 2 * crs(b, c)
        if abs(d) < 1e-12:
            continue
        z = (p[0] + (c[1] * dot(b, b) - b[1] * dot(c, c)) / d, p[1] + (b[0] * dot(c, c) - c[0] * dot(b, b)) / d)
        rad = math.dist(z, p)
        if rad < best[0] - 1e-11 and all(math.dist(z, x) <= rad + 1e-11 for x in poly):
            best = (rad, z, [p, q, s])
    return best


def interior_lattice(poly, hp, eps=1e-10, stop=99):
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    out = []
    for x in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
        for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
            if all(b - n[0] * x - n[1] * y > eps for n, b in hp):
                out.append((x, y))
                if len(out) >= stop:
                    return out
    return out


def tri_from_lines(ns, bs):
    out = []
    for i in range(3):
        a, b, p, q = ns[(i + 1) % 3], ns[(i + 2) % 3], bs[(i + 1) % 3], bs[(i + 2) % 3]
        det = crs(a, b)
        out.append(((p * b[1] - q * a[1]) / det, (q * a[0] - p * b[0]) / det))
    return out


def angle_at(a, b, c):
    return math.atan2(abs(crs(sub(b, a), sub(c, a))), dot(sub(b, a), sub(c, a)))


def four(poly):
    """w, r, R, d from the definitions"""
    hp = halfplanes(poly)
    return width(poly, hp), inradius(hp)[0], mincircle(poly)[0], diameter(poly)


# E* from its definition in Theorem 1
a0 = math.atan2(SQ3 / 2, -(1 + 2 * SQ3) / 2)
UE = [(math.cos(a0 + 2 * D60 * i), math.sin(a0 + 2 * D60 * i)) for i in range(3)]  # u_C, u_A, u_B
PE = [(-1.0, 0.0), (-1.0, -1.0), (0.0, 1.0)]
ESTAR = tri_from_lines(UE, [dot(u, p) for u, p in zip(UE, PE)])
w, r, R, d = four(ESTAR)
print("E* from the definitions: w = %.12f, w - 2r = %.12f, 2R - d = %.12f, interior lattice points %s" %
      (w, w - 2 * r, 2 * R - d, interior_lattice(ESTAR, halfplanes(ESTAR))))
check("E*: w = w0, w - 2r = w0/3, 2R - d = (2/3)(2 - sqrt3) w0, one interior lattice point",
      abs(w - W0) < 1e-12 and abs(w - 2 * r - W0 / 3) < 1e-12 and abs(2 * R - d - CMAX) < 1e-12 and interior_lattice(ESTAR, halfplanes(ESTAR)) == [(0, 0)])

# ------------------------------------------------------------------ largest equilateral triangle with exactly one interior lattice point
print("Largest equilateral triangle with exactly one interior lattice point (all directions and centres)")
t1 = time.time()
LP = np.array([(x, y) for x in range(-3, 4) for y in range(-3, 4)], dtype=float)


def second_smallest(theta, zx, zy):
    """largest inradius for which the triangle with centre z has exactly one interior lattice point; zx, zy arrays"""
    m = None
    for i in range(3):
        c, s = math.cos(theta + 2 * D60 * i), math.sin(theta + 2 * D60 * i)
        v = c * (LP[:, 0][None, :] - zx[:, None]) + s * (LP[:, 1][None, :] - zy[:, None])
        m = v if m is None else np.maximum(m, v)
    return np.partition(m, 1, axis=1)[:, 1]


g = np.linspace(-0.5, 0.5, 81)
ZX, ZY = [a.ravel() for a in np.meshgrid(g, g)]
cands = []
for k in range(0, 301):
    th = math.radians(0.1 * k)
    val = second_smallest(th, ZX, ZY)
    i = int(np.argmax(val))
    cands.append((float(val[i]), th, float(ZX[i]), float(ZY[i])))
cands.sort(reverse=True)
best = None
for val, th, zx, zy in cands[:25]:
    step = 0.01
    cur = (val, th, zx, zy)
    while step > 1e-12:
        improved = False
        for _ in range(400):
            t2, x2, y2 = cur[1] + rng.gauss(0, step), cur[2] + rng.gauss(0, step), cur[3] + rng.gauss(0, step)
            v2 = float(second_smallest(t2, np.array([x2]), np.array([y2]))[0])
            if v2 > cur[0]:
                cur = (v2, t2, x2, y2)
                improved = True
        if not improved:
            step /= 2
    if best is None or cur[0] > best[0]:
        best = cur
print("  grid maximum of the inradius %.6f; after refinement %.10f at direction %.5f deg, centre (%.6f, %.6f); w0/3 = %.10f; %.1f s" %
      (cands[0][0], best[0], math.degrees(best[1]), best[2], best[3], W0 / 3, time.time() - t1))
check("no equilateral triangle found with one interior lattice point and inradius above w0/3", best[0] <= W0 / 3 + 1e-9)
check("the search comes within 5e-6 of w0/3", abs(best[0] - W0 / 3) < 5e-6)

# ------------------------------------------------------------------ sections 4 and 5 end to end near E*
print("Sections 4 and 5 on sets near E* with exactly one interior lattice point")


def near_estar(cut):
    mag = 10 ** rng.uniform(-5, -2.3)
    cen = (sum(p[0] for p in ESTAR) / 3, sum(p[1] for p in ESTAR) / 3)
    lam = 1 - mag * rng.uniform(0, 4)
    al = rng.gauss(0, mag)
    sh = (rng.gauss(0, mag), rng.gauss(0, mag))
    T = []
    for p in ESTAR:
        x, y = p[0] - cen[0], p[1] - cen[1]
        x, y = lam * (x * math.cos(al) - y * math.sin(al)), lam * (x * math.sin(al) + y * math.cos(al))
        T.append((x + cen[0] + sh[0] + rng.gauss(0, mag), y + cen[1] + sh[1] + rng.gauss(0, mag)))
    if not cut:
        return T
    pts = []
    for j in range(3):
        for o in (1, 2):
            e = rng.uniform(0, 0.006) * rng.choice([0, 1, 1])
            q = T[(j + o) % 3]
            pts.append((T[j][0] + e * (q[0] - T[j][0]), T[j][1] + e * (q[1] - T[j][1])))
    return hull(pts)


def lemma4_triples(T, us, bs, A, z, o):
    """ordered lattice triples (p_0, p_1, p_2), not o, counterclockwise, squared sides 1, 2, 5, p_i on or beyond the line A_j A_k seen from A_i;
    returns (points, names, G) with names[i] in 'ABC' and G the largest of 0 and the weights of each A_j"""
    near = [(x, y) for x in range(math.floor(z[0]) - 3, math.floor(z[0]) + 5) for y in range(math.floor(z[1]) - 3, math.floor(z[1]) + 5)
            if (x, y) != o and math.dist((x, y), z) <= 1.6]
    out = []
    for ps in permutations(near, 3):
        opp = [round(math.dist(ps[(i + 1) % 3], ps[(i + 2) % 3]) ** 2) for i in range(3)]
        if sorted(opp) != [1, 2, 5] or crs(sub(ps[1], ps[0]), sub(ps[2], ps[0])) <= 0:
            continue
        good = True
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            sp = crs(sub(A[k], A[j]), sub(ps[i], A[j]))
            sa = crs(sub(A[k], A[j]), sub(A[i], A[j]))
            if sp * sa > 1e-10:  # strictly on the side of A_i
                good = False
        if not good:
            continue
        names = ["ABC"[{2: 0, 1: 1, 5: 2}[x]] for x in opp]
        G = {"A": 0.0, "B": 0.0, "C": 0.0}
        gs = []
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            v = (us[i][1], -us[i][0])
            gg = dot(sub(ps[i], A[k]), v) / dot(sub(A[j], A[k]), v)
            gs.append(gg)
            G[names[j]] = max(G[names[j]], gg)
            G[names[k]] = max(G[names[k]], 1 - gg)
        out.append((ps, names, G, gs))
    return out


stat = dict(tried=0, feasible=0, hyp=0, notriple=0, chain=0)
ok4 = True
worst = dict(X=-1e9, five=-1e9, eight=-1e9, a=-1e9, G=(0, 0, 0))
for trial in range(60000):
    stat["tried"] += 1
    K = near_estar(cut=True)
    if len(K) < 3:
        continue
    hp = halfplanes(K)
    lat = interior_lattice(K, hp, eps=1e-12, stop=2)
    if len(lat) != 1:
        continue
    stat["feasible"] += 1
    o = lat[0]
    w = width(K, hp)
    r, z, act = inradius(hp)
    worst["a"] = max(worst["a"], w - 2 * r - W0 / 3)
    us = [hp[i][0] for i in act]
    bs = [hp[i][1] for i in act]
    if min(crs(us[0], us[1]), crs(us[1], us[2]), crs(us[2], us[0])) <= 1e-9:
        continue
    T = tri_from_lines(us, bs)
    Hs = [bs[i] - dot(us[i], T[i]) for i in range(3)]
    A = [max(K, key=lambda v, i=i: bs[i] - dot(us[i], v)) for i in range(3)]
    bary = [[(bs[m] - dot(us[m], A[i])) / Hs[m] for m in range(3)] for i in range(3)]
    e = [1 - w / Hs[i] for i in range(3)]
    s = sum(e)
    dev = max(abs(angle_at(T[i], T[(i + 1) % 3], T[(i + 2) % 3]) - D60) for i in range(3))
    hyp = (abs(r - RHO) <= 0.0065 and dev <= 0.0149 and abs(r - RHO) + 1.6 * dev <= 0.029
           and all(sum(bary[i]) - bary[i][i] <= e[i] + 1e-12 and e[i] <= 0.0125 for i in range(3))
           and all(math.dist((x, y), z) >= 0.796 for x in range(o[0] - 2, o[0] + 3) for y in range(o[1] - 2, o[1] + 3) if (x, y) != o))
    if not hyp:
        continue
    stat["hyp"] += 1
    trs = [t for t in lemma4_triples(T, us, bs, A, z, o) if t[2]["A"] <= 0.99 and t[2]["B"] <= 1.05 and t[2]["C"] <= 0.45]
    if not trs:
        stat["notriple"] += 1
        ok4 = False
        continue
    for ps, names, G, gs in trs:
        stat["chain"] += 1
        ls = [r / Hs[i] for i in range(3)]
        S = sum(ls[i] * dot(us[i], ps[i]) for i in range(3))
        en = {names[i]: e[i] for i in range(3)}
        ln = {names[i]: ls[i] for i in range(3)}
        yn = {names[i]: w / Hs[i] for i in range(3)}
        X = G["A"] * en["A"] + G["B"] * en["B"] + G["C"] * en["C"]
        mid = sum(gs[i] * bary[(i + 1) % 3][i] + (1 - gs[i]) * bary[(i + 2) % 3][i] for i in range(3))
        ok4 &= abs((r - S) - sum(ls[i] * (bs[i] - dot(us[i], ps[i])) for i in range(3))) < 1e-10
        ok4 &= r - S <= r * mid + 1e-10 and mid <= X + 1e-10
        worst["X"] = max(worst["X"], (r - S) - r * X)
        five = S * S - (2 * ln["A"] ** 2 + 3 * ln["B"] ** 2 - ln["C"] ** 2 + SQ3 / 9)
        worst["five"] = max(worst["five"], five)
        eight = w * w * (1 - X) ** 2 - (2 * yn["A"] ** 2 + 3 * yn["B"] ** 2 - yn["C"] ** 2 + SQ3 / 9 * (3 - s) ** 2)
        worst["eight"] = max(worst["eight"], eight)
        ok4 &= five <= 1e-10 and eight <= 1e-10
        if G["A"] > worst["G"][0]:
            worst["G"] = (G["A"], G["B"], G["C"])
print("  %(tried)d sets tried, %(feasible)d with one interior lattice point, %(hyp)d meet the assumptions of Lemma 4, %(notriple)d without the three points, %(chain)d chains" % stat)
print("  largest (r - S) - rX: %.2e; largest lhs - rhs of (5): %.2e, of the first line of (8): %.2e; largest w - 2r - w0/3: %.2e; G at the largest G_A: %.3f %.3f %.3f"
      % (worst["X"], worst["five"], worst["eight"], worst["a"], *worst["G"]))
check("section 4: Lemma 4 gives the points with G_A <= 0.99, G_B <= 1.05, G_C <= 0.45, and the chain to (8) holds", ok4 and stat["hyp"] > 500 and worst["a"] <= 1e-9)

stat = dict(tried=0, feasible=0, hyp=0, notriple=0, chain=0)
ok5 = True
worst = dict(ten=-1e9, f=-1e9, b=-1e9)
for trial in range(60000):
    stat["tried"] += 1
    S3 = near_estar(cut=False)
    if crs(sub(S3[1], S3[0]), sub(S3[2], S3[0])) <= 0:
        continue
    hp = halfplanes(S3)
    lat = interior_lattice(S3, hp, eps=1e-12, stop=2)
    if len(lat) != 1:
        continue
    stat["feasible"] += 1
    o = lat[0]
    R, zc, sup = mincircle(S3)
    d = diameter(S3)
    worst["b"] = max(worst["b"], 2 * R - d - CMAX)
    if len(sup) != 3:
        continue
    # side i opposite corner i: its outer normal
    us, bs = [], []
    for i in range(3):
        p, q = S3[(i + 1) % 3], S3[(i + 2) % 3]
        ln_ = math.dist(p, q)
        n = ((q[1] - p[1]) / ln_, -(q[0] - p[0]) / ln_)
        us.append(n)
        bs.append(dot(n, p))
    rr, z, _ = inradius(hp)
    ang = [angle_at(S3[i], S3[(i + 1) % 3], S3[(i + 2) % 3]) for i in range(3)]
    dev = max(abs(a - D60) for a in ang)
    hyp = abs(rr - RHO) <= 0.0065 and dev <= 0.0149 and abs(rr - RHO) + 1.6 * dev <= 0.029 and all(
        math.dist((x, y), z) >= 0.796 for x in range(o[0] - 2, o[0] + 3) for y in range(o[1] - 2, o[1] + 3) if (x, y) != o)
    if not hyp:
        continue
    stat["hyp"] += 1
    trs = lemma4_triples(S3, us, bs, S3, z, o)
    if not trs:
        stat["notriple"] += 1
        ok5 = False
        continue
    for ps, names, G, gs in trs:
        stat["chain"] += 1
        sn = {names[i]: math.sin(ang[i]) for i in range(3)}
        P = sn["A"] * sn["B"] * sn["C"]
        N = 2 * sn["A"] ** 2 + 3 * sn["B"] ** 2 - sn["C"] ** 2 + 2 * P
        F = crs(sub(S3[1], S3[0]), sub(S3[2], S3[0])) / 2
        ok5 &= abs(F - 2 * R * R * P) < 1e-10
        ok5 &= 2 * F <= sum(2 * R * math.sin(ang[i]) * dot(us[i], ps[i]) for i in range(3)) + 1e-10
        ten = 4 * R * R * P * P - N
        f = (1 - max(sn.values())) * math.sqrt(N) / P
        worst["ten"] = max(worst["ten"], ten)
        ok5 &= ten <= 1e-10 and 2 * R - d <= f + 1e-10
        if max(ang) - D60 < 0.0028:
            worst["f"] = max(worst["f"], f - CMAX)
            ok5 &= f <= CMAX + 1e-12
print("  %(tried)d triangles tried, %(feasible)d with one interior lattice point, %(hyp)d meet the assumptions of Lemma 4, %(notriple)d without the three points, %(chain)d chains" % stat)
print("  largest 4R^2P^2 - N: %.2e; largest f - c: %.2e; largest 2R - d - c: %.2e" % (worst["ten"], worst["f"], worst["b"]))
check("section 5: the three points exist, 4R^2P^2 <= N, (10), and f <= c", ok5 and stat["hyp"] > 500 and worst["b"] <= 1e-9)

# ------------------------------------------------------------------ search for sets that beat the claimed maxima
print("Search: polygons with exactly one interior lattice point, hill climbing on w - 2r, on 2R - d and on w")
LAT_NEAR = [(x, y) for x in range(-2, 3) for y in range(-2, 3)]


def value(poly, which):
    hp = halfplanes(poly)
    if len(interior_lattice(poly, hp, eps=1e-10, stop=2)) != 1:
        return None
    if which == 0:
        return width(poly, hp) - 2 * inradius(hp)[0]
    if which == 1:
        return 2 * mincircle(poly)[0] - diameter(poly)
    return width(poly, hp)


def random_start(k):
    for _ in range(100000):
        sc = rng.uniform(0.6, 1.6)
        c = (rng.uniform(-.5, .5), rng.uniform(-.5, .5))
        if k == 3 and rng.random() < 0.5:
            th = rng.uniform(0, 2 * math.pi)
            poly = [(c[0] + sc * math.cos(th + 2 * D60 * i + rng.gauss(0, .15)), c[1] + sc * math.sin(th + 2 * D60 * i + rng.gauss(0, .15))) for i in range(3)]
        else:
            poly = hull([(c[0] + sc * rng.gauss(0, 1), c[1] + sc * rng.gauss(0, 1)) for _ in range(k)])
        if len(poly) == k and value(poly, 0) is not None:
            return poly


def climb(poly, which, iters):
    cur, val = poly, value(poly, which)
    sig = 0.05
    for it in range(iters):
        mv = rng.random()
        if mv < 0.55:
            i = rng.randrange(len(cur))
            cand = list(cur)
            cand[i] = (cur[i][0] + rng.gauss(0, sig), cur[i][1] + rng.gauss(0, sig))
        elif mv < 0.8:  # turn about a lattice point
            c = rng.choice(LAT_NEAR)
            a = rng.gauss(0, sig)
            ca, sa = math.cos(a), math.sin(a)
            cand = [(c[0] + ca * (p[0] - c[0]) - sa * (p[1] - c[1]), c[1] + sa * (p[0] - c[0]) + ca * (p[1] - c[1])) for p in cur]
        elif mv < 0.9:  # scale about a lattice point
            c = rng.choice(LAT_NEAR)
            f = 1 + rng.gauss(0, sig)
            cand = [(c[0] + f * (p[0] - c[0]), c[1] + f * (p[1] - c[1])) for p in cur]
        else:
            sh = (rng.gauss(0, sig), rng.gauss(0, sig))
            cand = [(p[0] + sh[0], p[1] + sh[1]) for p in cur]
        cand = hull(cand)
        v = value(cand, which) if len(cand) >= 3 else None
        if v is not None and v > val:
            cur, val = cand, v
            sig = min(0.2, sig * 1.25)
        else:
            sig = max(1e-10, sig * 0.985)
    return val, cur


t1 = time.time()
names = ("w - 2r", "2R - d", "w")
claimed = (W0 / 3, CMAX, WMAX)
plan = [(3, 0, 70), (3, 1, 70), (3, 2, 25), (4, 0, 22), (4, 1, 22), (5, 0, 10), (5, 1, 10), (6, 0, 6), (6, 1, 6)]
overall = {0: [], 1: [], 2: []}
for k, which, runs in plan:
    res = []
    for run in range(runs):
        start = random_start(k)
        if run < 4 and which < 2:  # near-extremal starts: E* pushed about, with extra corners on its sides for k > 3
            base = [(p[0] * 0.97 + rng.gauss(0, .01), p[1] * 0.97 + rng.gauss(0, .01)) for p in ESTAR]
            extra = [((base[i][0] + base[(i + 1) % 3][0]) / 2, (base[i][1] + base[(i + 1) % 3][1]) / 2) for i in range(k - 3)]
            cand = hull(base + [(p[0] * 1.002, p[1] * 1.002) for p in extra])
            if value(cand, 0) is not None:
                start = cand
        val, poly = climb(start, which, 2600)
        res.append((val, poly))
    res.sort(key=lambda t: -t[0])
    res[:3] = [climb(poly, which, 9000) for _, poly in res[:3]]  # polish the best three
    res.sort(key=lambda t: -t[0])
    overall[which] += res
    top = res[0][0]
    close = sum(1 for v, _ in res if abs(v - claimed[which]) < 1e-4)
    rest = [v for v, _ in res if v < claimed[which] - 1e-3]
    print("  %d corners, %s: %d runs, best %.8f (claimed maximum %.8f, difference %+.2e), %d runs within 1e-4 of it, best of the others %s" %
          (k, names[which], runs, top, claimed[which], top - claimed[which], close, ("%.4f" % max(rest)) if rest else "-"))
for which in (0, 1, 2):
    top = max(v for v, _ in overall[which])
    check("no set found with %s above %.8f (largest found %.8f)" % (names[which], claimed[which], top), top <= claimed[which] + 1e-7)
bw = max(overall[0], key=lambda t: t[0])
print("  best set for w - 2r:", [(round(p[0], 5), round(p[1], 5)) for p in bw[1]])
br = max(overall[1], key=lambda t: t[0])
print("  best set for 2R - d:", [(round(p[0], 5), round(p[1], 5)) for p in br[1]])
print("  search time %.1f s" % (time.time() - t1))

print("part 4: %d failed checks, %.1f s" % (len(BAD), time.time() - T0))
sys.exit(1 if BAD else 0)
