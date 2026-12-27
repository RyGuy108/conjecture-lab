"""Referee, part 1: exact checks of the recorded triangle, of E*, and of the claimed maxima.

Independent of the problem folder: reads only result.json (path given as argument).
"""
import json
import math
import sys
import time
from fractions import Fraction as Fr

import mpmath as mp

T0 = time.time()
BAD = []


def check(name, cond, info=""):
    print(("  ok   " if cond else "  FAIL ") + name + (" " + str(info) if info else ""))
    if not cond:
        BAD.append(name)


def sqrt_lo_hi(n, s=10**40):
    lo = math.isqrt(n * s * s)
    return Fr(lo, s), Fr(lo + 1, s)


# ---------------------------------------------------------------- A: recorded triangle, integers only
print("A. recorded triangle (exact integers, rational square-root bounds)")
rec = json.load(open(sys.argv[1]))
U = rec["unit"]
tri = [tuple(p) for p in rec["triangle"]]


def cr(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


area2 = cr(tri[0], tri[1], tri[2])
if area2 < 0:
    tri = tri[::-1]
    area2 = -area2
lo_x = min(p[0] for p in tri) // U - 1
hi_x = max(p[0] for p in tri) // U + 2
lo_y = min(p[1] for p in tri) // U - 1
hi_y = max(p[1] for p in tri) // U + 2
inside, onb = [], []
for x in range(lo_x, hi_x + 1):
    for y in range(lo_y, hi_y + 1):
        P = (x * U, y * U)
        c = [cr(tri[i], tri[(i + 1) % 3], P) for i in range(3)]
        if min(c) > 0:
            inside.append((x, y))
        elif min(c) == 0:
            onb.append((x, y))
print("  interior lattice points:", inside, " on boundary:", onb)
check("exactly one interior lattice point", len(inside) == 1)
sq = sorted([(tri[1][0] - tri[2][0]) ** 2 + (tri[1][1] - tri[2][1]) ** 2,
             (tri[2][0] - tri[0][0]) ** 2 + (tri[2][1] - tri[0][1]) ** 2,
             (tri[0][0] - tri[1][0]) ** 2 + (tri[0][1] - tri[1][1]) ** 2])
check("acute (circumcircle is the smallest enclosing circle)", sq[0] + sq[1] > sq[2])
b = [sqrt_lo_hi(s) for s in sq]
per_lo, per_hi = sum(x[0] for x in b), sum(x[1] for x in b)
L_lo, L_hi = b[2]
# w = area2/L, r = area2/perimeter, 2R = abc/area2, d = L  (all in units of 1/U)
wr_lo = (Fr(area2) / L_hi - 2 * Fr(area2) / per_lo) / U
wr_hi = (Fr(area2) / L_lo - 2 * Fr(area2) / per_hi) / U
rd_lo = (b[0][0] * b[1][0] * b[2][0] / area2 - L_hi) / U
rd_hi = (b[0][1] * b[1][1] * b[2][1] / area2 - L_lo) / U
w_lo = Fr(area2) / L_hi / U
print("  w      in [%.15f, ...]" % float(w_lo))
print("  w - 2r in [%.15f, %.15f]" % (float(wr_lo), float(wr_hi)))
print("  2R - d in [%.15f, %.15f]" % (float(rd_lo), float(rd_hi)))
r2, r6 = sqrt_lo_hi(2), sqrt_lo_hi(6)
conj_w_hi = (5 * r2[1] + r6[1]) / 12          # sqrt2 (5 + sqrt3)/12
conj_r_hi = (7 * r2[1] - 3 * r6[0]) / 6       # sqrt2 (7/6 - sqrt3/2)
print("  conjectured maxima: %.15f  %.15f" % (float(conj_w_hi), float(conj_r_hi)))
check("w - 2r > 79805/100000 > conjectured maximum", wr_lo > Fr(79805, 100000) > conj_w_hi)
check("2R - d > 42767/100000 > conjectured maximum", rd_lo > Fr(42767, 100000) > conj_r_hi)
check("recorded gaps are the ones in the claim", rec["width_gap"] == [79805, 100000] and rec["radius_gap"] == [42767, 100000])
print("  side^2 spread (max-min)/max: %.3e" % ((sq[2] - sq[0]) / sq[2]))


# ---------------------------------------------------------------- B: E* exactly in Q(sqrt3)
class Q3:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a, self.b = Fr(a), Fr(b)

    @staticmethod
    def of(x):
        return x if isinstance(x, Q3) else Q3(x)

    def __add__(self, o):
        o = Q3.of(o)
        return Q3(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self):
        return Q3(-self.a, -self.b)

    def __sub__(self, o):
        return self + (-Q3.of(o))

    def __rsub__(self, o):
        return Q3.of(o) - self

    def __mul__(self, o):
        o = Q3.of(o)
        return Q3(self.a * o.a + 3 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def inv(self):
        n = self.a * self.a - 3 * self.b * self.b
        return Q3(self.a / n, -self.b / n)

    def __truediv__(self, o):
        return self * Q3.of(o).inv()

    def __eq__(self, o):
        o = Q3.of(o)
        return self.a == o.a and self.b == o.b

    def sign(self):
        a, b = self.a, self.b
        if b == 0:
            return (a > 0) - (a < 0)
        if a == 0:
            return (b > 0) - (b < 0)
        if a > 0 and b > 0:
            return 1
        if a < 0 and b < 0:
            return -1
        t = a * a - 3 * b * b
        if a > 0:
            return 1 if t > 0 else -1
        return 1 if t < 0 else -1

    def __float__(self):
        return float(self.a) + float(self.b) * math.sqrt(3)


print("B. E* of Theorem 1, exactly in Q(sqrt3)")
H = Q3(0, Fr(1, 2))  # sqrt3/2


def rot120(v):
    x, y = v
    return (-x / 2 - H * y, H * x - y / 2)


def dot(u, p):
    return u[0] * p[0] + u[1] * p[1]


nC = (Q3(Fr(-1, 2), -1), Q3(0, Fr(1, 2)))  # w0 * u_C
nA = rot120(nC)
nB = rot120(nA)
check("|w0 u_C|^2 = 4 + sqrt3", dot(nC, nC) == Q3(4, 1))
check("three rotations by 120 degrees close up", rot120(nB)[0] == nC[0] and rot120(nB)[1] == nC[1])
check("u_C, u_A, u_B counterclockwise", (nC[0] * nA[1] - nC[1] * nA[0]).sign() > 0)
P = {"C": (-1, 0), "A": (-1, -1), "B": (0, 1)}
N = {"C": nC, "A": nA, "B": nB}
lev = {k: dot(N[k], P[k]) for k in "CAB"}
tot = lev["C"] + lev["A"] + lev["B"]
check("sum of w0 u_i.p_i = 4 + sqrt3 = w0^2 (altitude w0)", tot == Q3(4, 1), "(%s + %s sqrt3)" % (tot.a, tot.b))


def meet(i, j):
    (a, b), (c, d) = N[i], N[j]
    det = a * d - b * c
    return ((lev[i] * d - b * lev[j]) / det, (a * lev[j] - lev[i] * c) / det)


corner = {"C": meet("A", "B"), "A": meet("B", "C"), "B": meet("C", "A")}
for k in "CAB":
    print("  corner opposite side %s: (%.6f, %.6f)" % (k, float(corner[k][0]), float(corner[k][1])))
w0f = math.sqrt(4 + math.sqrt(3))
ins, bnd, outmin = [], [], None
for x in range(-5, 6):
    for y in range(-5, 6):
        s = {k: lev[k] - dot(N[k], (x, y)) for k in "CAB"}
        sg = [s[k].sign() for k in "CAB"]
        if min(sg) > 0:
            ins.append((x, y))
        elif min(sg) == 0:
            bnd.append(((x, y), [k for k in "CAB" if s[k].sign() == 0]))
        else:
            m = -min(float(s[k]) for k in "CAB") / w0f
            outmin = m if outmin is None else min(outmin, m)
print("  interior:", ins, " boundary:", bnd, " nearest outside point is outside by %.4f" % outmin)
check("0 is the only interior lattice point of E*", ins == [(0, 0)])
check("p_C, p_A, p_B each on exactly one side line, the named one (so in its relative interior)",
      sorted(bnd) == sorted([((-1, 0), ["C"]), ((-1, -1), ["A"]), ((0, 1), ["B"])]))
check("other lattice points outside by more than 0.1", outmin > 0.1)
cf = {k: (float(corner[k][0]), float(corner[k][1])) for k in "CAB"}
exp = {"C": (-0.41277, 1.51349), "A": (1.31927, -0.64120), "B": (-1.41277, -1.06385)}
print("  printed corners of PROOF.md vs exact: max difference %.2e" %
      min(max(abs(cf[k][i] - e[i]) for i in (0, 1)) for k in "CAB" for e in exp.values() if abs(cf[k][0] - e[0]) < 1e-3))
got = sorted(cf.values())
want = sorted([(-1.41277, -1.06385), (1.31927, -0.64120), (-0.41277, 1.51349)])
check("corners agree with PROOF.md to 1e-5", all(abs(g[i] - w[i]) < 1.1e-5 for g, w in zip(got, want) for i in (0, 1)))
# the recorded triangle against E*: turn by 90 degrees, shrink by 1 - 1e-6
recf = sorted((p[0] / U, p[1] / U) for p in tri)
best = None
for name, f in (("id", lambda p: p), ("rot90", lambda p: (-p[1], p[0])), ("rot180", lambda p: (-p[0], -p[1])),
                ("rot270", lambda p: (p[1], -p[0])), ("mirror x", lambda p: (-p[0], p[1])), ("mirror y", lambda p: (p[0], -p[1])),
                ("swap", lambda p: (p[1], p[0])), ("antiswap", lambda p: (-p[1], -p[0]))):
    img = sorted(f(p) for p in cf.values())
    dmax = max(abs(a[i] - b_[i]) for a, b_ in zip(img, recf) for i in (0, 1))
    if best is None or dmax < best[1]:
        best = (name, dmax)
print("  recorded triangle = image of E* under '%s' up to %.2e (shrink factor 1 - 1e-6 expected)" % best)
check("recorded triangle is a slightly smaller copy of an image of E*", best[1] < 5e-6)

# ---------------------------------------------------------------- C: the claimed maxima
print("C. claimed maxima to 30 digits")
mp.mp.dps = 40
s3 = mp.sqrt(3)
w0 = mp.sqrt(4 + s3)
va, vb = w0 / 3, mp.mpf(2) / 3 * (2 - s3) * w0
ca, cb = mp.sqrt(2) / 12 * (5 + s3), mp.sqrt(2) * (mp.mpf(7) / 6 - s3 / 2)
print("  w0 = %s" % mp.nstr(w0, 30))
print("  w0/3 = %s   conjectured %s" % (mp.nstr(va, 30), mp.nstr(ca, 20)))
print("  (2/3)(2-sqrt3) w0 = %s   conjectured %s" % (mp.nstr(vb, 30), mp.nstr(cb, 20)))
print("  altitude of E_1 (sqrt2/4)(5+sqrt3) = %s ; 1+sqrt2 = %s" % (mp.nstr(mp.sqrt(2) / 4 * (5 + s3), 12), mp.nstr(1 + mp.sqrt(2), 12)))
check("w0/3 > conjectured and (2/3)(2-sqrt3)w0 > conjectured", va > ca and vb > cb)
check("conjectured values are consistent with (3),(4) at the width of E_1",
      abs(ca - mp.sqrt(2) / 4 * (5 + s3) / 3) < mp.mpf(10) ** -30 and abs(cb - mp.mpf(2) / 3 * (2 - s3) * mp.sqrt(2) / 4 * (5 + s3)) < mp.mpf(10) ** -30)
# equilateral triangles through the three points: altitude as a function of the direction, by brute force
best = (0, 0)
pts = [(-1, 0), (-1, -1), (0, 1)]
for k in range(3600000):
    pass_ = None
    break
lo, hi = mp.mpf(0), 2 * mp.pi


def alt(t):
    return sum(mp.cos(t + 2 * mp.pi * i / 3) * p[0] + mp.sin(t + 2 * mp.pi * i / 3) * p[1] for i, p in enumerate(pts))


grid = max(range(3600), key=lambda k: alt(2 * mp.pi * k / 3600))
topt = mp.findroot(lambda t: mp.diff(alt, t), 2 * mp.pi * grid / 3600)
print("  largest altitude of an equilateral triangle with side lines through p_C, p_A, p_B: %s at direction %s deg" %
      (mp.nstr(alt(topt), 30), mp.nstr(topt * 180 / mp.pi, 12)))
check("it equals sqrt(4 + sqrt3)", abs(alt(topt) - w0) < mp.mpf(10) ** -30)
uC = (float(nC[0]) / w0f, float(nC[1]) / w0f)
check("and the direction is u_C of Theorem 1", abs(mp.cos(topt) - uC[0]) < 1e-12 and abs(mp.sin(topt) - uC[1]) < 1e-12)
print("part 1: %d failed checks, %.1f s" % (len(BAD), time.time() - T0))
sys.exit(1 if BAD else 0)
