"""Referee, part 2: every numbered formula and lemma of PROOF.md, tested from the definitions (floating point; evidence, not proof).

Nothing is imported from the problem folder.
"""
import math
import random
import sys
import time
from itertools import combinations, product

T0 = time.time()
BAD = []
SQ3 = math.sqrt(3.0)
W0 = math.sqrt(4 + SQ3)
CMAX = 2 / 3 * (2 - SQ3) * W0
WMAX = 1 + math.sqrt(2)
RHO = 0.80307
D60 = math.pi / 3
rng = random.Random(20261227)


def check(name, cond, info=""):
    print(("  ok   " if cond else "  FAIL ") + name + (" " + str(info) if info else ""))
    if not cond:
        BAD.append(name)


# ------------------------------------------------------------------ plane geometry from the definitions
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
        while len(lower) >= 2 and crs(sub(lower[-1], lower[-2]), sub(p, lower[-1])) <= 1e-14:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and crs(sub(upper[-1], upper[-2]), sub(p, upper[-1])) <= 1e-14:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def halfplanes(poly):
    """outer unit normal n and level b of each edge (n.x <= b inside), polygon counterclockwise"""
    out = []
    m = len(poly)
    for i in range(m):
        p, q = poly[i], poly[(i + 1) % m]
        ln = math.hypot(q[0] - p[0], q[1] - p[1])
        n = ((q[1] - p[1]) / ln, -(q[0] - p[0]) / ln)
        out.append((n, dot(n, p)))
    return out


def width(poly):
    return min(b - min(dot(n, v) for v in poly) for n, b in halfplanes(poly))


def diameter(poly):
    return max(math.dist(p, q) for p, q in combinations(poly, 2))


def inradius(poly):
    """largest disc: maximise r subject to n_k.z + r <= b_k; the optimum is at a vertex given by three edges"""
    hp = halfplanes(poly)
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
        d = 2 * crs(sub(q, p), sub(s, p))
        if abs(d) < 1e-12:
            continue
        b, c = sub(q, p), sub(s, p)
        z = (p[0] + (c[1] * dot(b, b) - b[1] * dot(c, c)) / d, p[1] + (b[0] * dot(c, c) - c[0] * dot(b, b)) / d)
        rad = math.dist(z, p)
        if rad < best[0] - 1e-11 and all(math.dist(z, x) <= rad + 1e-11 for x in poly):
            best = (rad, z, [p, q, s])
    return best


def interior_lattice(poly, eps=1e-11):
    hp = halfplanes(poly)
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    out = []
    for x in range(math.floor(min(xs)), math.ceil(max(xs)) + 1):
        for y in range(math.floor(min(ys)), math.ceil(max(ys)) + 1):
            if all(b - n[0] * x - n[1] * y > eps for n, b in hp):
                out.append((x, y))
    return out


def angles_of(tri):
    out = []
    for i in range(3):
        a, b, c = tri[i], tri[(i + 1) % 3], tri[(i + 2) % 3]
        out.append(math.atan2(abs(crs(sub(b, a), sub(c, a))), dot(sub(b, a), sub(c, a))))
    return out


def tri_from_lines(ns, bs):
    """corner i is opposite side i"""
    out = []
    for i in range(3):
        a, b, p, q = ns[(i + 1) % 3], ns[(i + 2) % 3], bs[(i + 1) % 3], bs[(i + 2) % 3]
        det = crs(a, b)
        out.append(((p * b[1] - q * a[1]) / det, (q * a[0] - p * b[0]) / det))
    return out


def random_polygon(k):
    c = (rng.uniform(-1, 1), rng.uniform(-1, 1))
    return hull([(c[0] + rng.gauss(0, 1), c[1] + rng.gauss(0, 1)) for _ in range(k)])


def h(v):
    return (1 - math.sin(v)) / (2 * math.sin(v) ** 2 * math.cos(v))


# ------------------------------------------------------------------ Lemma 1, set-ups A and B, (1) (2) (3)
print("Lemma 1 and (1), (2), (3) on random polygons")
worst = {"a": 0.0, "b": 0.0, "12": 0.0, "3": 0.0}
nA = nB = npar = 0
ok = True
for trial in range(4000):
    K = random_polygon(rng.choice([3, 3, 4, 5, 6, 8, 12]))
    if len(K) < 3:
        continue
    w, d = width(K), diameter(K)
    r, z, act = inradius(K)
    R, zc, sup = mincircle(K)
    worst["a"] = max(worst["a"], (w - 2 * r) / (w / 3))
    worst["b"] = max(worst["b"], (2 * R - d) / ((2 / 3) * (2 - SQ3) * w))
    hp = halfplanes(K)
    ns = [hp[i][0] for i in act]
    bs = [hp[i][1] for i in act]
    cyc = [crs(ns[0], ns[1]), crs(ns[1], ns[2]), crs(ns[2], ns[0])]
    if min(cyc) > 1e-7:  # 0 is a positive combination of the three normals: set-up A with a triangle T
        nA += 1
        T = tri_from_lines(ns, bs)
        Hs = [bs[i] - dot(ns[i], T[i]) for i in range(3)]
        A = [max(K, key=lambda v, i=i: bs[i] - dot(ns[i], v)) for i in range(3)]
        dA = [bs[i] - dot(ns[i], A[i]) for i in range(3)]
        ok &= all(dA[i] >= w - 1e-9 and Hs[i] >= dA[i] - 1e-9 for i in range(3))  # (1)
        ok &= abs(sum(1 / x for x in Hs) - 1 / r) < 1e-8 * (1 / r)
        s = sum(1 - w / x for x in Hs)
        worst["12"] = max(worst["12"], abs(w / r - (3 - s)))  # (2)
        ok &= s >= -1e-9 and w <= 3 * r + 1e-9
        ok &= all(min(bs[i] - dot(ns[i], v) for i in range(3)) >= -1e-9 for v in K)  # K inside T
    else:
        npar += 1
        if min(abs(c) for c in cyc) < 1e-9:
            ok &= abs(w - 2 * r) < 1e-7
    if len(sup) == 3:
        ang = angles_of(sup)
        V = max(ang)
        if V < math.pi / 2 - 1e-6:
            nB += 1
            ok &= V >= D60 - 1e-9
            ok &= w >= 2 * R * 2 * math.sin(V) ** 2 * math.cos(V) - 1e-9
            ok &= 2 * R - d <= 2 * R * (1 - math.sin(V)) + 1e-9
            ok &= (2 * R - d) / w <= h(V) + 1e-9
            worst["3"] = max(worst["3"], (2 * R - d) / w / h(V))
    else:
        ok &= abs(2 * R - d) < 1e-9
print("  set-up A with a triangle: %d, other: %d; set-up B with an acute triangle: %d" % (nA, npar, nB))
print("  max (w-2r)/(w/3) = %.6f, max (2R-d)/((2/3)(2-sqrt3)w) = %.6f, max |w/r-(3-s)| = %.1e, max ratio in (3) = %.6f" %
      (worst["a"], worst["b"], worst["12"], worst["3"]))
check("(1), (2), (3) and Lemma 1 on 4000 random polygons", ok and worst["a"] <= 1 + 1e-9 and worst["b"] <= 1 + 1e-9 and worst["12"] < 1e-8)
okh = True
for k in range(1, 3000):
    v = D60 + (math.pi / 2 - D60) * k / 3000 * 0.999
    fd = (math.log(h(v + 1e-6)) - math.log(h(v - 1e-6))) / 2e-6
    fo = -math.tan(math.pi / 4 + v / 2) - 2 / math.tan(v) + math.tan(v)
    okh &= abs(fd - fo) < 1e-4 * max(1, abs(fo)) and fo < 0
check("derivative of log h as printed, and negative on [60, 90) degrees; h(60) = (2/3)(2 - sqrt3)", okh and abs(h(D60) - (2 / 3) * (2 - SQ3)) < 1e-15)
# equality in (3) without K being a triangle: an equilateral triangle with a small bump on one side
E = [(0.0, 0.0), (1.0, 0.0), (0.5, SQ3 / 2)]
Kb = hull(E + [(0.5, -0.01)])
print("  equilateral triangle plus the point (0.5, -0.01): (2R-d)/w = %.12f, bound %.12f, corners %d" %
      ((2 * mincircle(Kb)[0] - diameter(Kb)) / width(Kb), (2 / 3) * (2 - SQ3), len(Kb)))

# ------------------------------------------------------------------ Lemma 2, (4), (5)
print("Lemma 2, (4), (5)")
ok = True
worst_gap = 0.0
worst_eq = 0.0
for trial in range(20000):
    tri = [(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(3)]
    if crs(sub(tri[1], tri[0]), sub(tri[2], tri[0])) < 0:
        tri = tri[::-1]
    F = crs(sub(tri[1], tri[0]), sub(tri[2], tri[0])) / 2
    if F < 1e-3:
        continue
    hp = halfplanes(tri)  # edge i joins corners i, i+1: it is the side opposite corner i+2
    side = [(i + 1) % 3 for i in range(3)]  # side index s -> edge index: edge (s+1) joins corners s+1, s+2
    us = [hp[(s + 1) % 3][0] for s in range(3)]
    ls = [math.dist(tri[(s + 1) % 3], tri[(s + 2) % 3]) for s in range(3)]
    ok &= crs(us[0], us[1]) > 0 and crs(us[1], us[2]) > 0 and crs(us[2], us[0]) > 0  # counterclockwise normals
    ok &= abs(sum(ls[i] * us[i][0] for i in range(3))) < 1e-9 and abs(sum(ls[i] * us[i][1] for i in range(3))) < 1e-9
    ps = [(rng.gauss(0, 2), rng.gauss(0, 2)) for _ in range(3)]
    D = crs(sub(ps[1], ps[0]), sub(ps[2], ps[0])) / 2
    dk = [math.dist(ps[(k + 1) % 3], ps[(k + 2) % 3]) for k in range(3)]
    rhs = 0.5 * sum((ls[(k + 1) % 3] ** 2 + ls[(k + 2) % 3] ** 2 - ls[k] ** 2) * dk[k] ** 2 for k in range(3)) + 8 * F * D
    lhs = sum(ls[i] * dot(us[i], ps[i]) for i in range(3)) ** 2
    worst_gap = max(worst_gap, (lhs - rhs) / max(1, abs(rhs)))
    # largest value when the points are turned together, by brute force over the angle
    def val(t):
        c, s_ = math.cos(t), math.sin(t)
        return sum(ls[i] * (us[i][0] * (c * ps[i][0] - s_ * ps[i][1]) + us[i][1] * (s_ * ps[i][0] + c * ps[i][1])) for i in range(3))
    if trial % 20 == 0:
        t = max((2 * math.pi * k / 720 for k in range(720)), key=lambda t: abs(val(t)))
        step = 2 * math.pi / 720
        for _ in range(60):
            step /= 2
            t = max((t - step, t, t + step), key=lambda t: abs(val(t)))
        worst_eq = max(worst_eq, abs(val(t) ** 2 - rhs) / max(1, abs(rhs)))
        # the opposite sign of the area term must fail somewhere
print("  max (lhs - rhs)/max(1,|rhs|) = %.2e ; max |largest turned value^2 - rhs| (relative) = %.2e" % (worst_gap, worst_eq))
check("(4) holds, and its right side is the largest value under turning (sign of 8FD as printed)", ok and worst_gap < 1e-9 and worst_eq < 1e-8)
pC, pA, pB = (-1.0, 0.0), (-1.0, -1.0), (0.0, 1.0)
check("d_A^2 = 2, d_B^2 = 1, d_C^2 = 5, D = +1/2 in the order C, A, B",
      (dot(sub(pB, pC), sub(pB, pC)), dot(sub(pA, pC), sub(pA, pC)), dot(sub(pA, pB), sub(pA, pB))) == (2.0, 1.0, 5.0)
      and crs(sub(pA, pC), sub(pB, pC)) / 2 == 0.5)
ok5 = True
worst5 = -1e9
for trial in range(20000):
    # a triangle of perimeter 1 with sides named C, A, B in counterclockwise order of the normals
    g = [rng.uniform(0.05, 3.0) for _ in range(3)]
    tot = sum(g)
    g = [x * math.pi / tot for x in g]
    sn = [math.sin(x) for x in g]
    lC, lA, lB = (x / sum(sn) for x in sn)  # sides opposite the angles g_C, g_A, g_B
    t0 = rng.uniform(0, 2 * math.pi)
    aC = t0
    aA = aC + math.pi - g[2]  # sides C and A meet at the corner opposite B
    aB = aA + math.pi - g[0]
    uC, uA, uB = [(math.cos(a), math.sin(a)) for a in (aC, aA, aB)]
    ok5 &= abs(lC * uC[0] + lA * uA[0] + lB * uB[0]) < 1e-12 and abs(lC * uC[1] + lA * uA[1] + lB * uB[1]) < 1e-12
    lhs = (lC * dot(uC, pC) + lA * dot(uA, pA) + lB * dot(uB, pB)) ** 2
    rhs = 2 * lA ** 2 + 3 * lB ** 2 - lC ** 2 + SQ3 / 9
    worst5 = max(worst5, lhs - rhs)
print("  max of lhs - rhs in (5): %.3e (0 expected only for the equilateral triangle in the best direction)" % worst5)
check("(5) for 20000 triangles of perimeter 1 in all directions", ok5 and worst5 <= 1e-12)

# ------------------------------------------------------------------ (6)
print("(6): the weights")
ok = True
for trial in range(5000):
    z = (rng.uniform(-.5, .5), rng.uniform(-.5, .5))
    t0 = rng.uniform(0, 2 * math.pi)
    us = [(math.cos(t0 + 2 * D60 * i), math.sin(t0 + 2 * D60 * i)) for i in range(3)]
    Ecor = tri_from_lines(us, [RHO + dot(u, z) for u in us])
    ok &= all(abs(math.dist(c, z) - 2 * RHO) < 1e-9 for c in Ecor)
    p = (rng.uniform(-3, 3), rng.uniform(-3, 3))
    for i in range(3):
        v = sub(Ecor[(i + 1) % 3], Ecor[(i + 2) % 3])  # along side i
        g = dot(sub(p, Ecor[(i + 2) % 3]), v) / dot(v, v)  # p projects to g*corner(i+1) + (1-g)*corner(i+2)
        ok &= abs(g - (0.5 + (us[i][1] * (p[0] - z[0]) - us[i][0] * (p[1] - z[1])) / (2 * SQ3 * RHO))) < 1e-9
        ok &= abs((RHO - dot(us[i], sub(p, z))) - (RHO + dot(us[i], z) - dot(us[i], p))) < 1e-12
check("(6) against the corners of E computed from its side lines", ok)

# ------------------------------------------------------------------ Lemma 3, independent box check (float intervals)
print("Lemma 3: my own box check over angle in [0, 30] degrees and z in [-1/2, 1/2]^2 (float intervals, padded)")
PTS = [(x, y) for x, y in product(range(-3, 4), repeat=2) if (x, y) != (0, 0)]
SMALL = [p for p in PTS if abs(p[0]) <= 2 and abs(p[1]) <= 2]
TRIPLES = []
for p, q, s in product(SMALL, repeat=3):
    opp = [(q[0] - s[0]) ** 2 + (q[1] - s[1]) ** 2, (s[0] - p[0]) ** 2 + (s[1] - p[1]) ** 2, (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2]
    if sorted(opp) == [1, 2, 5] and crs(sub(q, p), sub(s, p)) > 0:
        TRIPLES.append(((p, q, s), tuple({2: 0, 1: 1, 5: 2}[o] for o in opp)))  # name of index i: 0=A, 1=B, 2=C
PAD = 1e-12
SIDE = 2 * SQ3 * RHO


def trig_range(f, a, b, crit0):
    """range of cos (crit0 = 0) or sin (crit0 = pi/2) on [a, b]"""
    vals = [f(a), f(b)]
    k = math.ceil((a - crit0) / math.pi)
    while crit0 + k * math.pi <= b:
        vals.append(f(crit0 + k * math.pi))
        k += 1
    return min(vals) - PAD, max(vals) + PAD


def imul(a, b):
    v = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return min(v), max(v)


def settle(v0, v1, x0, x1, y0, y1, tol, disc, reach, lim):
    us = []
    for i in range(3):
        a, b = v0 + 2 * D60 * i, v1 + 2 * D60 * i
        us.append((trig_range(math.cos, a, b, 0.0), trig_range(math.sin, a, b, math.pi / 2)))
    dx = {p: (p[0] - x1, p[0] - x0) for p in PTS}
    dy = {p: (p[1] - y1, p[1] - y0) for p in PTS}
    far2 = {p: max(dx[p][0] ** 2, dx[p][1] ** 2) + max(dy[p][0] ** 2, dy[p][1] ** 2) for p in PTS}
    if any(f < disc * disc - PAD for f in far2.values()):
        return 1
    depth = {}
    for p in PTS:
        depth[p] = [RHO - (imul(c, dx[p])[1] + imul(s, dy[p])[1]) - PAD for c, s in us]
        if min(depth[p]) > tol:
            return 1
    for pts, names in TRIPLES:
        if any(depth[pts[i]][j] <= tol for i in range(3) for j in range(3) if i != j):
            continue
        if any(far2[p] > reach * reach - PAD for p in pts):
            continue
        good = True
        for i, p in enumerate(pts):
            c, s = us[i]
            lo = imul(s, dx[p])[0] - imul(c, dy[p])[1]
            hi = imul(s, dx[p])[1] - imul(c, dy[p])[0]
            if 0.5 + hi / SIDE + PAD > lim[names[(i + 1) % 3]] or 0.5 - lo / SIDE + PAD > lim[names[(i + 2) % 3]]:
                good = False
                break
        if good:
            return 2
    return 0


def box_check(tol, disc, reach, lim, vmax=math.pi / 6):
    todo = [(vmax * m / 60, vmax * (m + 1) / 60, -0.5 + x / 20, -0.5 + (x + 1) / 20, -0.5 + y / 20, -0.5 + (y + 1) / 20)
            for m in range(60) for x in range(20) for y in range(20)]
    cnt = [0, 0, 0]
    while todo:
        b = todo.pop()
        res = settle(*b, tol, disc, reach, lim)
        cnt[res] += 1
        if res == 0:
            v0, v1, x0, x1, y0, y1 = b
            if v1 - v0 < 1e-7 and x1 - x0 < 1e-7:
                return cnt, b
            if 2.2 * (v1 - v0) > (x1 - x0):
                vm = (v0 + v1) / 2
                todo += [(v0, vm, x0, x1, y0, y1), (vm, v1, x0, x1, y0, y1)]
            else:
                xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
                todo += [(v0, v1, a0, a1, b0, b1) for a0, a1 in ((x0, xm), (xm, x1)) for b0, b1 in ((y0, ym), (ym, y1))]
    return cnt, None


t1 = time.time()
cnt, stuck = box_check(0.07, 0.796, 1.6, (0.90, 0.96, 0.36))
print("  boxes cut further / first case / second case: %s ; unsettled box: %s ; %.1f s" % (cnt, stuck, time.time() - t1))
check("Lemma 3 as stated (0.07, 0.796, 1.6, weights 0.90 0.96 0.36), all angles in [0, 30] degrees", stuck is None)
t1 = time.time()
cnt, stuck = box_check(0.07, 0.5, 1.6, (0.90, 0.96, 0.36))
print("  with 1/2 in place of 0.796: %s ; unsettled: %s ; %.1f s" % (cnt, stuck, time.time() - t1))
check("Lemma 3 with 1/2 in place of 0.796 (the remark after the lemma)", stuck is None)
# controls of my own check: it must fail when the statement is made too strong
for label, args in (("tolerance 0.09", (0.09, 0.796, 1.6, (0.90, 0.96, 0.36))), ("weight A 0.80", (0.07, 0.796, 1.6, (0.80, 0.96, 0.36))),
                    ("weight C 0.30", (0.07, 0.796, 1.6, (0.90, 0.96, 0.30))), ("reach 1.4", (0.07, 0.796, 1.4, (0.90, 0.96, 0.36)))):
    t1 = time.time()
    cnt, stuck = box_check(*args)
    print("  control, %s: %s (%.1f s)" % (label, "cannot be settled, as it should" if stuck else "settled", time.time() - t1))
# pointwise look at the angles just below 30 degrees (the strip where sin(v + 240 degrees) turns)
okp = True
for trial in range(200000):
    v = math.pi / 6 - rng.uniform(0, 1.2e-4)
    z = (rng.uniform(-.5, .5), rng.uniform(-.5, .5))
    okp &= settle(v, v, z[0], z[0], z[1], z[1], 0.07, 0.796, 1.6, (0.90, 0.96, 0.36)) != 0
check("Lemma 3 at 200000 random points with angle in (30 - 0.007, 30] degrees", okp)

print("part 2a: %d failed checks, %.1f s" % (len(BAD), time.time() - T0))
sys.exit(1 if BAD else 0)
