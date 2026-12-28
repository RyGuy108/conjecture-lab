"""Referee, part 3: the constants, Lemma 4, and the chains of sections 4 and 5 (floating point; evidence, not proof).

Nothing is imported from the problem folder.
"""
import math
import random
import sys
import time
from itertools import combinations, permutations, product

T0 = time.time()
BAD = []
SQ3 = math.sqrt(3.0)
W0 = math.sqrt(4 + SQ3)
CMAX = 2 / 3 * (2 - SQ3) * W0
WMAX = 1 + math.sqrt(2)
RHO = 0.80307
D60 = math.pi / 3
rng = random.Random(11)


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


def unit(a):
    return (math.cos(a), math.sin(a))


def tri_from_lines(ns, bs):
    out = []
    for i in range(3):
        a, b, p, q = ns[(i + 1) % 3], ns[(i + 2) % 3], bs[(i + 1) % 3], bs[(i + 2) % 3]
        det = crs(a, b)
        out.append(((p * b[1] - q * a[1]) / det, (q * a[0] - p * b[0]) / det))
    return out


def angle_at(a, b, c):
    return math.atan2(abs(crs(sub(b, a), sub(c, a))), dot(sub(b, a), sub(c, a)))


def h(v):
    return (1 - math.sin(v)) / (2 * math.sin(v) ** 2 * math.cos(v))


# ------------------------------------------------------------------ constants
print("Constants, recomputed")
qmax = WMAX / W0 - 1
smax_true = qmax / (2 / 3 + qmax)
s_used = 0.00838 / (2 / 3 + 0.00838)
print("  q < %.8f (text 0.00838);  s <= q/(2/3+q) < %.8f with q = 0.00838, %.8f with the true q (text 0.01242)" % (qmax, s_used, smax_true))
r_lo, r_hi = W0 / 3, WMAX / (3 - 0.01242)
print("  section 4: r in [%.7f, %.7f] (text 0.7980, 0.8081); |r - rho| <= %.6f (text 0.0051)" % (r_lo, r_hi, max(RHO - r_lo, r_hi - RHO)))
s = 0.01242
dev_big = math.acos(1 - 1 / (2 * (1 - s) ** 2)) - D60     # sides 1-s, 1-s, 1: the angle opposite 1
dev_small = D60 - math.acos(1 - (1 - s) ** 2 / 2)         # sides 1, 1, 1-s: the angle opposite 1-s
print("  section 4: largest deviation of an angle from 60 degrees for sides in [1-s, 1]: +%.7f, -%.7f (text 0.0149)" % (dev_big, dev_small))
c029 = max(RHO - r_lo, r_hi - RHO) + 1.6 * dev_big
print("  section 4: |r - rho| + 1.6 * deviation = %.6f (with the text's 0.0051, 0.0149: %.6f; limit 0.029)" % (c029, 0.0051 + 1.6 * 0.0149))
check("0.029 is on the safe side in section 4", c029 < 0.029 and 0.0051 + 1.6 * 0.0149 < 0.029)
tan_diff = (RHO + 0.0065) / math.tan(math.pi / 6 - 0.0149 / 2) - SQ3 * RHO
tan_diff_lo = SQ3 * RHO - (RHO - 0.0065) / math.tan(math.pi / 6 + 0.0149 / 2)
text_form = 0.0065 * 1.7321 + 0.8096 * (0.0149 / 2) / math.sin(math.radians(29.5)) ** 2
print("  Lemma 4: |r' cot(g/2) - sqrt3 rho| <= %.6f above, %.6f below; the text's expression = %.6f (text < 0.0362)" % (tan_diff, tan_diff_lo, text_form))
check("0.0362 is on the safe side", max(tan_diff, tan_diff_lo, text_form) < 0.0362)
tl = SQ3 * RHO + tan_diff
print("  Lemma 4: tangent length <= %.6f (text 1.4273); side <= %.6f (text 2.86); 2.86 * 0.0125 = %.6f, true bound %.6f (text 0.0363)" %
      (tl, 2 * tl, 2.86 * 0.0125, 2 * tl * 0.0125))
check("0.0363 is on the safe side", 2.86 * 0.0125 < 0.0363 and tl < 1.4273 and 2 * tl < 2.86)
alt_max = 2 * tl * math.sin(D60 + 0.0149)
print("  Lemma 4: altitude <= side * sin(largest angle) <= %.5f (text 2.5); depth of A_j A_k <= 0.0125 * 2.5 = %.5f (text 0.0313)" % (alt_max, 0.0125 * 2.5))
Mp = 2 * SQ3 * RHO
dM = 2 * 0.0362 + 2 * 0.0363
dN = 1.6 * 0.0149 + 0.0362 + 0.0363
print("  Lemma 4: M' = %.6f; |M - M'| <= %.4f (text 0.145); M >= %.4f (text 2.6369); |N - N'| <= %.5f (text 0.0964)" % (Mp, dM, Mp - 0.145, dN))
slope = 0.0313 / 2.6
reach_end = math.sqrt(1.6 ** 2 - (RHO - 0.0065 - 0.033) ** 2) - (SQ3 * RHO - 0.0362 - 0.0363)
print("  Lemma 4: slope <= 0.0313/2.6 = %.6f (text 0.0121); the line leaves the disc of radius 1.6 at most %.5f beyond A_j (text 0.1)" % (slope, reach_end))
c033 = 0.0313 + 0.1 * 0.0121
c033b = 0.0125 * alt_max + reach_end * 0.0125 * alt_max / (Mp - 0.145)
print("  Lemma 4: depth of the line in the disc <= 0.0313 + 0.1 * 0.0121 = %.6f, with sharper inputs %.6f (text 0.033; needed < 0.041)" % (c033, c033b))
check("0.033 is on the safe side", c033 < 0.033 and reach_end < 0.1)
c09 = (0.0964 + 0.96 * 0.145) / 2.6369
c09b = (dN + 0.96 * dM) / (Mp - dM)
print("  Lemma 4: |g - g'| <= (0.0964 + 0.96 * 0.145)/2.6369 = %.6f (text 0.09)" % c09)
check("0.09 is on the safe side", c09 < 0.09 and c09b < 0.09)
print("  (8): 2 sqrt3/3 = %.6f, so the linear terms are %.4f, %.4f, +%.4f (text -5.154, -7.154, +0.846); squares <= 3 + sqrt3/9 = %.5f (text 3.2)" %
      (2 * SQ3 / 3, -4 - 2 * SQ3 / 3, -6 - 2 * SQ3 / 3, 2 - 2 * SQ3 / 3, 3 + SQ3 / 9))
print("  (8)/(9): 2 w0^2 = %.5f (text 11.464); 2 w0^2 (1 + q) <= %.5f (text 11.561)" % (2 * W0 ** 2, 2 * W0 ** 2 * (1 + 0.00838)))
co = (11.561 * 0.99 - 5.154, 11.561 * 1.05 - 7.154, 11.561 * 0.45 + 0.846)
print("  (9): coefficients of e_A, e_B, e_C: %.5f, %.5f, %.5f (text <= 6.30); 6.30*1.5 = %.3f; 7.2*0.00838 = %.4f; total %.4f (text 9.52) < 11.464" %
      (co + (6.30 * 1.5, 7.2 * 0.00838, 9.45 + 7.2 * 0.00838)))
check("(9): constants on the safe side", max(co) <= 6.30 and 9.45 + 7.2 * 0.00838 <= 9.52 and 2 * W0 ** 2 >= 11.464 and 2 * W0 ** 2 * 1.00838 <= 11.561)
v28 = WMAX * h(D60 + 0.0028)
lo, hi = 0.0, 0.01
for _ in range(80):
    mid = (lo + hi) / 2
    if WMAX * h(D60 + mid) > CMAX:
        lo = mid
    else:
        hi = mid
print("  section 5: (1+sqrt2) h(60deg + 0.0028) = %.7f (text < 0.42747), c = %.7f; the true limit for x is %.6f (text 0.0028)" % (v28, CMAX, lo))
check("section 5: x < 0.0028", v28 < 0.42747 < CMAX)
ratio = math.sin(D60 + 0.0028) / math.sin(D60 - 0.0056)
print("  section 5: sin(60deg+0.0028)/sin(60deg-0.0056) = %.6f (text 1.0050); altitudes in [%.5f, %.5f] (text 2.3941, 2.4264); r' in [%.5f, %.5f] (text 0.7980, 0.8089)" %
      (ratio, W0, 1.0050 * WMAX, W0 / 3, 1.0050 * WMAX / 3))
check("section 5: |r' - rho| < 0.0065 and 0.0065 + 1.6*0.0056 < 0.029", max(RHO - 0.7980, 0.8089 - RHO) < 0.0065 and 0.0065 + 1.6 * 0.0056 < 0.029 and ratio < 1.0050)
N0 = 0.75 * (4 + SQ3)
print("  section 5: (sqrt3/2)/(2 N(60)) = %.6f (text 0.10072); 7 times it = %.5f (text 0.706); 0.0056/sin^2(60deg-0.0056) = %.6f (text 0.0076)" %
      (SQ3 / 2 / (2 * N0), 7 * SQ3 / 2 / (2 * N0), 0.0056 / math.sin(D60 - 0.0056) ** 2))
print("  section 5: largest change of sin(2A) for |A - 60deg| <= 0.0056: %.6f (text 0.0057); 0.0057*9 + 1.32*0.031 = %.5f (text 0.1); 2P <= %.4f (text 1.32)" %
      (max(abs(math.sin(2 * D60 + 0.0112) - math.sin(2 * D60)), abs(math.sin(2 * D60 - 0.0112) - math.sin(2 * D60))), 0.0057 * 9 + 1.32 * 0.031, 2 * (SQ3 / 2) ** 3))

# ------------------------------------------------------------------ Lemma 4 on random and extreme triangles T and points A_i
print("Lemma 4: its inequalities on sampled T, A_i and points p (the lattice plays no part in these)")
mx = dict(depthdiff=0.0, tan=0.0, tandiff=0.0, side=0.0, alt=0.0, adepth=0.0, aoff=0.0, slope=0.0, linedepth=-1.0, dM=0.0, dN=0.0, dg=0.0, Mmin=9.0)
inner_ok = True
n_inner = n_w = 0
patterns = [(1, -1, 0), (1, 0, -1), (0, 1, -1), (-1, 1, 0), (-1, 0, 1), (0, -1, 1), (1, -.5, -.5), (-.5, 1, -.5), (-.5, -.5, 1), (-1, .5, .5), (.5, -1, .5), (.5, .5, -1)]
for trial in range(6000):
    if trial % 3 == 0:
        pt = rng.choice(patterns)
        dl = [0.0149 * x for x in pt]
    else:
        a_, b_ = rng.uniform(-0.0149, 0.0149), rng.uniform(-0.0149, 0.0149)
        if abs(a_ + b_) > 0.0149:
            continue
        dl = [a_, b_, -a_ - b_]
    cap = min(0.0065, 0.029 - 1.6 * max(abs(x) for x in dl))
    rp = RHO + (rng.choice([-cap, cap]) if trial % 2 == 0 else rng.uniform(-cap, cap))
    g = [D60 + x for x in dl]
    th = rng.uniform(0, 2 * math.pi)
    ph = [th, th + math.pi - g[2], th + 2 * math.pi - g[2] - g[0]]
    us = [unit(a) for a in ph]
    T = tri_from_lines(us, [rp] * 3)
    assert all(abs(angle_at(T[i], T[(i + 1) % 3], T[(i + 2) % 3]) - g[i]) < 1e-9 for i in range(3))
    m = rng.randrange(3)
    es = [None] * 3
    for t in range(3):
        es[(m + t) % 3] = unit(ph[m] + 2 * D60 * t)
    E = tri_from_lines(es, [RHO] * 3)
    mx["depthdiff"] = max(mx["depthdiff"], abs(rp - RHO) + 1.6 * max(math.dist(us[i], es[i]) for i in range(3)))
    for j in range(3):
        t_len = math.sqrt(dot(T[j], T[j]) - rp * rp)
        mx["tan"] = max(mx["tan"], t_len)
        mx["tandiff"] = max(mx["tandiff"], abs(t_len - SQ3 * RHO))
        assert abs(t_len - rp / math.tan(g[j] / 2)) < 1e-9
    Hs = [rp - dot(us[i], T[i]) for i in range(3)]
    mx["side"] = max(mx["side"], max(math.dist(T[i], T[(i + 1) % 3]) for i in range(3)))
    mx["alt"] = max(mx["alt"], max(Hs))
    A = []
    for j in range(3):
        e = 0.0125 if trial % 2 == 0 else rng.uniform(0, 0.0125)
        lam = rng.choice([0.0, 1.0, rng.random()])
        co = [0.0] * 3
        co[j] = 1 - e
        co[(j + 1) % 3] = e * lam
        co[(j + 2) % 3] = e * (1 - lam)
        A.append((sum(co[t] * T[t][0] for t in range(3)), sum(co[t] * T[t][1] for t in range(3))))
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        v = (us[i][1], -us[i][0])
        vE = (es[i][1], -es[i][0])
        dj, dk = rp - dot(us[i], A[j]), rp - dot(us[i], A[k])
        mx["adepth"] = max(mx["adepth"], dj, dk)
        mx["aoff"] = max(mx["aoff"], abs(dot(sub(A[j], T[j]), v)), abs(dot(sub(A[k], T[k]), v)))
        M = dot(sub(A[j], A[k]), v)
        Mq = dot(sub(E[j], E[k]), vE)
        assert abs(Mq - 2 * SQ3 * RHO) < 1e-9
        mx["dM"] = max(mx["dM"], abs(M - Mq))
        mx["Mmin"] = min(mx["Mmin"], M)
        mx["slope"] = max(mx["slope"], abs(dj - dk) / M)
        # the line through A_j, A_k inside the disc of radius 1.6 about z = 0
        dirv = sub(A[j], A[k])
        for t in [x / 40 for x in range(-20, 61)]:
            q = (A[k][0] + t * dirv[0], A[k][1] + t * dirv[1])
            if dot(q, q) <= 1.6 ** 2:
                mx["linedepth"] = max(mx["linedepth"], rp - dot(us[i], q))
        for _ in range(6):
            # weights
            rad, an = 1.6 * math.sqrt(rng.random()) if rng.random() < .5 else 1.6, rng.uniform(0, 2 * math.pi)
            p = (rad * math.cos(an), rad * math.sin(an))
            Nq = dot(sub(p, E[k]), vE)
            gq = Nq / Mq
            if 0.04 <= gq <= 0.96:
                Nn = dot(sub(p, A[k]), v)
                mx["dN"] = max(mx["dN"], abs(Nn - Nq))
                mx["dg"] = max(mx["dg"], abs(Nn / M - gq))
                n_w += 1
            # a point of the disc that is just deeper than 0.07 below the sides j and k of E is strictly inside the lines A_i A_k and A_i A_j
            dEj, dEk = RHO - dot(es[j], p), RHO - dot(es[k], p)
            if dEj > 0.07 and dEk > 0.07:
                n_inner += 1
                s1 = crs(sub(A[k], A[i]), sub(p, A[i])) * crs(sub(A[k], A[i]), sub(A[j], A[i]))  # line A_i A_k, inner side = side of A_j
                s2 = crs(sub(A[j], A[i]), sub(p, A[i])) * crs(sub(A[j], A[i]), sub(A[k], A[i]))
                inner_ok &= s1 > 0 and s2 > 0
        # the same, aimed at the worst place: points of the disc with E-depth 0.0701 below side j
        for t in [x / 25 for x in range(-50, 51)]:
            p = (-(RHO - 0.0701) * es[j][0] * -1, 0)
            p = ((RHO - 0.0701) * es[j][0] + t * 1.6 * es[j][1], (RHO - 0.0701) * es[j][1] - t * 1.6 * es[j][0])
            if dot(p, p) <= 1.6 ** 2 and RHO - dot(es[k], p) > 0.07:
                n_inner += 1
                s1 = crs(sub(A[k], A[i]), sub(p, A[i])) * crs(sub(A[k], A[i]), sub(A[j], A[i]))
                inner_ok &= s1 > 0
print("  largest values seen (bound of the text): depth difference %.5f (0.029); tangent length %.5f (1.4273), its difference from sqrt3 rho %.5f (0.0362);"
      % (mx["depthdiff"], mx["tan"], mx["tandiff"]))
print("  side %.5f (2.86); altitude %.5f (2.5); depth of A_j %.5f (0.0313); A_j from its corner along the side %.5f (0.0363); slope %.5f (0.0121);"
      % (mx["side"], mx["alt"], mx["adepth"], mx["aoff"], mx["slope"]))
print("  depth of the line inside the disc %.5f (0.033); |M - M'| %.5f (0.145), smallest M %.5f (2.6369); |N - N'| %.5f (0.0964); |g - g'| %.5f (0.09) on %d points"
      % (mx["linedepth"], mx["dM"], mx["Mmin"], mx["dN"], mx["dg"], n_w))
check("all numbers of Lemma 4 within the printed bounds",
      mx["depthdiff"] <= 0.029 and mx["tan"] < 1.4273 and mx["tandiff"] < 0.0362 and mx["side"] < 2.86 and mx["alt"] <= 2.5 and mx["adepth"] < 0.0313
      and mx["aoff"] < 0.0363 and mx["slope"] < 0.0121 and mx["linedepth"] < 0.033 and mx["dM"] < 0.145 and mx["Mmin"] > 2.6369 and mx["dN"] < 0.0964 and mx["dg"] < 0.09)
check("points of the disc deeper than 0.07 below two sides of E are strictly inside the two lines through A_i (%d points)" % n_inner, inner_ok)

# ------------------------------------------------------------------ (7), (8), (9) as inequalities between numbers
print("(7), (8), (9) on random numbers")
ok = True
for trial in range(200000):
    q = rng.uniform(0, 0.00838)
    sm = q / (2 / 3 + q)
    ok &= sm <= 1.5 * q + 1e-15 and sm < 0.01242
    w = W0 * (1 + q)
    # the middle of (7): s = 3 - w/r with 2r <= w - w0/3
    r = (w - W0 / 3) / 2 * rng.uniform(0.999, 1.0)
    if 3 - w / r >= 0:
        ok &= 3 - w / r <= sm + 1e-12
    e = [rng.random() for _ in range(3)]
    sc = rng.uniform(0, sm) / sum(e) if trial % 2 else sm / sum(e)
    eA, eB, eC = (x * sc for x in e)
    if trial % 7 == 0:
        eA, eB, eC = rng.choice([(sm, 0, 0), (0, sm, 0), (0, 0, sm)])
    s_ = eA + eB + eC
    mid = 2 * (1 - eA) ** 2 + 3 * (1 - eB) ** 2 - (1 - eC) ** 2 + SQ3 / 9 * (3 - s_) ** 2
    right = W0 ** 2 - 5.154 * eA - 7.154 * eB + 0.846 * eC + 3.2 * s_ ** 2
    ok &= mid <= right + 1e-13
    X = rng.uniform(0, 1.05 * s_)
    ok &= w * w * (1 - X) ** 2 >= W0 ** 2 + 11.464 * q - 11.561 * X - 1e-13
    ok &= (11.561 * 0.99 - 5.154) * eA + (11.561 * 1.05 - 7.154) * eB + (11.561 * 0.45 + 0.846) * eC + 3.2 * s_ ** 2 <= 6.30 * s_ + 3.2 * s_ ** 2 + 1e-15
    ok &= 6.30 * sm + 3.2 * sm ** 2 <= 9.52 * q + 1e-15
check("(7), second line of (8), the line after it, and (9)", ok)

# ------------------------------------------------------------------ (10), (11)
print("(10), (11)")


def fN(A, B, C):
    sA, sB, sC = math.sin(A), math.sin(B), math.sin(C)
    P = sA * sB * sC
    return 2 * sA ** 2 + 3 * sB ** 2 - sC ** 2 + 2 * P, P


def logf(A, B, C):
    N, P = fN(A, B, C)
    return math.log(1 - math.sin(max(A, B, C))) + 0.5 * math.log(N) - math.log(P)


N60, P60 = fN(D60, D60, D60)
check("at 60 degrees N = (3/4)(4 + sqrt3), P = 3 sqrt3/8, f = c",
      abs(N60 - 0.75 * (4 + SQ3)) < 1e-14 and abs(P60 - 3 * SQ3 / 8) < 1e-14 and abs(math.exp(logf(D60, D60, D60)) - CMAX) < 1e-14)
ok = True
worst_d = -1e9
worst_f = -1e9
Nlo, Nhi = 9, 0
for trial in range(200000):
    x = 0.0028 * (rng.random() if trial % 3 else 1.0)
    # (a, b, -a-b) with largest entry x
    other = rng.uniform(-2 * x, x)
    trip = [x, other, -x - other]
    if trip[2] > x:
        continue
    rng.shuffle(trip)
    a, b = trip[0], trip[1]
    t = rng.random()
    A, B, C = D60 + t * a, D60 + t * b, D60 - t * (a + b)
    V = max(A, B, C)
    N, P = fN(A, B, C)
    Nlo, Nhi = min(Nlo, N), max(Nhi, N)
    br = a / math.tan(A) + b / math.tan(B) - (a + b) / math.tan(C)
    Np = 2 * a * math.sin(2 * A) + 3 * b * math.sin(2 * B) + (a + b) * math.sin(2 * C) + 2 * P * br
    d11 = -x * math.cos(V) / (1 - math.sin(V)) + Np / (2 * N) - br
    hh = 1e-5
    if 0.05 < t < 0.95:
        fd = (logf(D60 + (t + hh) * a, D60 + (t + hh) * b, D60 - (t + hh) * (a + b)) - logf(D60 + (t - hh) * a, D60 + (t - hh) * b, D60 - (t - hh) * (a + b))) / (2 * hh)
        ok &= abs(fd - d11) < 1e-6 * x + 1e-10
    worst_d = max(worst_d, d11 / x)
    worst_f = max(worst_f, (math.exp(logf(D60 + a, D60 + b, D60 - a - b)) - CMAX) / x)
print("  largest (11)/x seen: %.4f (text < -2.9); largest (f - c)/x at the end of the segment: %.4f; N between %.4f and %.4f (text 4.27, 4.33)" % (worst_d, worst_f, Nlo, Nhi))
check("(11) is the derivative of log f, is below -2.9 x, and f < c for 0 < x < 0.0028", ok and worst_d < -2.9 and worst_f < 0 and 4.27 < Nlo and Nhi < 4.33)
# beyond the range of the proof: is f < c for all triangles with angles in [50, 75] degrees?
worst = -1e9
for i in range(-300, 301):
    for j in range(-300, 301):
        a, b = i * 0.0008, j * 0.0008
        if (i, j) != (0, 0) and max(a, b, -a - b) < 0.26 and min(a, b, -a - b) > -0.26:
            worst = max(worst, math.exp(logf(D60 + a, D60 + b, D60 - a - b)) - CMAX)
print("  (not needed by the proof) largest f - c on a grid of angle triples within 0.26 of 60 degrees: %.3e" % worst)

print("part 3: %d failed checks, %.1f s" % (len(BAD), time.time() - T0))
sys.exit(1 if BAD else 0)
