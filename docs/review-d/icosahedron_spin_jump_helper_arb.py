#!/usr/bin/env python3
"""Re-check, in Arb balls, of a sample of the interval computation of problems/icosahedron_spin_jump/single_jump.

Written for the review by account D by a helper agent on the model claude-fable-5-2 (the authors ran on Claude Opus).
Account D (the same model) read the block of definitions at the top, x_read, x_replay, x_box, x_slab, ldl_positive,
newton_kantorovich, t_patch and t_overlaps, and ran the whole program; ClassSystem, family and p_patch were read by
the helper only. The helper read the authors' programs before it wrote this one: separate code, not a blind one.
It imports nothing from problems/. It reads the record files as data: the T and P records in single_jump/records and the
X records in a work folder of run.py (--xdir). Everything else is taken from the definitions in PROOF_LOWFIELD.md.

    PY=python                                  # one with python-flint 0.9.0 and numpy; neither is in the repo's environment
    $PY icosahedron_spin_jump_helper_arb.py X --xdir DIR --slabs 0,31,61,62
    $PY icosahedron_spin_jump_helper_arb.py T --slabs 0,28,56
    $PY icosahedron_spin_jump_helper_arb.py P --slabs 0,23,46
    $PY icosahedron_spin_jump_helper_arb.py --self-test --xdir DIR         # wrong inputs that must fail

What is proved for each record that passes (ball arithmetic, 128 bits; floating point only proposes numbers):

X  (Proposition X, Lemma L3). The bisection record of a slab is replayed with exact fractions; the leaves are a
   partition of [slab] x [0,49/128] x [0,5/8] x [0,9] (complete tree, and the volumes add up). For every accepted box
   with its 12 recorded multipliers: at the 16 corners p, psi~(p, y) > 0 for all y orthogonal to m*, where
   U(h) = H_h(s_c) for an exact 4-theta state s_c chosen HERE (not the authors' one), whose energy is summed over the
   30 edges. Method: the 13 x 13 matrix of (y, 1) -> 2 psi~(p, y) + PEN (m*.y)^2 on all of R^12 x R is positive
   definite (LDL^T in balls). On y orthogonal to m* the penalty vanishes, so this implies the inequality; no basis of
   the orthogonal space is used, unlike x.cpp and check_x.py. Boxes of kind S: the lower corner is outside the triangle.
   Kind A: alpha > sum |m_v| at the four corners in (u,w). For the slab with the cut: psi~ - cut > 0 and
   (2.93808 - HX)(4.7228 - M_c) <= cut. Tube boxes need no inequality here (they are handled by the T columns).
T  (Proposition T, Lemmas L5 and L6). For every recorded alpha patch of every column of a slab: (a) Newton-Kantorovich
   in the l1 algebra for system 3 with polynomials of degree 3 found here, (b) x.x^ + y.y^ > 0, (c) the 12 x 12 matrix
   with tau = 3/8 positive definite, (d) DG without n3 invertible on the patch and (DG^-1)_(n3,n3) < 0 at t = 0.
   Also, for all 57 slabs: consecutive alpha patches of a column overlap in an interval of positive length (exact).
P  (Proposition P, Lemmas L5, L7, L8). The 4-theta family of the slab (reduced system, degree 6) with the conditions
   on cos t_3, cos t_4, sin t_3, sin t_4 and condition (c); for every recorded patch: Lemma L5 for system 2 (degree 6),
   (b), (c), a vertex with m_v != 0 and (x_v, y_v) != 0, alpha_0 > 0 and alpha_0 within the recorded band, then
   F - F_3 > 0 on the tile (first slab: its quotient by t_0^6 for 0 <= t_0 <= 1), or for a tile of the corner V the
   Hessian in (t_1, t_2) positive definite, and for a tile that contains e3 that the zero at e3 is the 4-theta state.

Not done here: the gluing (glue.py), Corollary L10, and all records outside the sample.
"""

import argparse
import gzip
import math
import os
import struct
import sys
import time
from fractions import Fraction as Fr

import numpy as np
from flint import arb, arb_mat, arb_poly, ctx, fmpq

ctx.prec = 128
HERE = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(HERE, "..", "..", "problems", "icosahedron_spin_jump", "single_jump", "records")
INF = math.inf
TAU = Fr(3, 8)
PEN = 2.0**44  # penalty for (m*.y)^2; any positive number is allowed


class Fail(Exception):
    pass


# ---------------------------------------------------------------- rigorous helpers
def up(x):
    """a float >= |x| for a ball x (the conversion is faithful, so one step upward is enough)"""
    return math.nextafter(float(x.abs_upper()), INF)


def usum(xs):
    """a float >= the sum of nonnegative floats (fsum is correctly rounded)"""
    return math.nextafter(math.fsum(xs), INF)


def Q(x):
    """ball of a float (exact), an integer or a fraction"""
    if isinstance(x, Fr):
        return arb(fmpq(x.numerator, x.denominator))
    return arb(x)


def _selfcheck_arith():
    a, b = arb(1, 1e-3), arb(1.0005, 1e-3)  # overlapping balls: no comparison may be certain
    assert not (a < b) and not (a > b) and not (a <= b) and not (a >= b)
    assert arb(1) < arb(2) and not (arb(2) < arb(1)) and arb(0) >= 0 and not (arb(0) > 0)
    rnd = np.random.default_rng(1)
    for _ in range(2000):
        x = arb(float(rnd.normal()) * 10.0 ** float(rnd.integers(-20, 20))) / 3 + arb(0, 1e-30)
        assert arb(up(x)) >= x.abs_upper()
    assert usum([0.1] * 10) >= 1.0


_selfcheck_arith()

# ---------------------------------------------------------------- geometry (PROOF_LOWFIELD.md, section 1)
PHI = (1 + arb(5).sqrt()) / 2
NRM = (PHI * PHI + 1).sqrt()
NV, RAW = [], []  # N_v in balls; the same vectors in Z[phi] as pairs (a, b) = a + b phi, before the division
for _c in range(3):
    for _s in (-1, 1):
        for _t in (-1, 1):
            _v = [arb(0), arb(_s), _t * PHI]
            _r = [(0, 0), (_s, 0), (0, _t)]
            NV.append([_v[(i - _c) % 3] / NRM for i in range(3)])
            RAW.append([_r[(i - _c) % 3] for i in range(3)])


def zdot(p, q):  # in Z[phi], phi^2 = phi + 1
    a = b = 0
    for (a1, b1), (a2, b2) in zip(p, q):
        a += a1 * a2 + b1 * b2
        b += a1 * b2 + a2 * b1 + b1 * b2
    return (a, b)


# (F1): A_uv = 1 iff N_u.N_v = -1/sqrt 5 iff the product of the raw vectors is -phi, since |raw|^2 = phi sqrt 5
ADJ = [[int(zdot(RAW[u], RAW[v]) == (0, -1)) for v in range(12)] for u in range(12)]
assert all(sum(r) == 5 for r in ADJ) and all(ADJ[u][v] == ADJ[v][u] for u in range(12) for v in range(12))
NBR = [[v for v in range(12) if ADJ[u][v]] for u in range(12)]
EDGES = [(u, v) for u in range(12) for v in NBR[u] if u < v]
assert len(EDGES) == 30
NF = np.array([[float(x.mid()) for x in r] for r in NV])
AF = np.array(ADJ, float)
U3 = 1 / (PHI * PHI)  # e3 = (phi^-2, 0, 1)
E3LEN = (1 + U3 * U3).sqrt()
# layers: the exact values N_v.e3 (times the norm) in Z[phi]: raw_x (2 - phi) + raw_z
_lev = [zdot([RAW[v][0], RAW[v][2]], [(2, -1), (1, 0)]) for v in range(12)]
_vals = sorted(set(_lev), key=lambda p: p[0] + p[1] * 1.6180339887)
assert len(_vals) == 4 and all(_lev.count(x) == 3 for x in _vals)
_ball = lambda p: p[0] + p[1] * PHI
assert all(_ball(_vals[i]) < _ball(_vals[i + 1]) for i in range(3))  # certain order c_1 < c_2 < c_3 < c_4
LAY = [_vals.index(x) for x in _lev]
ME3 = [NV[v][0] * U3 + NV[v][2] for v in range(12)]  # m_v at e3
AZC, AZS = [], []  # unit azimuth vectors around e3; first axis (1, 0, -u3)/|e3| in the mirror plane w = 0
for v in range(12):
    _p = (NV[v][0] - NV[v][2] * U3) / E3LEN
    _q = NV[v][1]
    _l = (_p * _p + _q * _q).sqrt()
    AZC.append(_p / _l)
    AZS.append(_q / _l)
AZCF = np.array([float(x.mid()) for x in AZC])
AZSF = np.array([float(x.mid()) for x in AZS])
# J exactly from the graph; K by rounding, and both must be the matrices printed in (F5)
JT = [[sum(1 for u in NBR[[v for v in range(12) if LAY[v] == i][0]] if LAY[u] == j) for j in range(4)] for i in range(4)]
KT = [[0] * 4 for _ in range(4)]
for i in range(4):
    v = [x for x in range(12) if LAY[x] == i][0]
    for j in range(4):
        sx = sum(AZCF[u] for u in NBR[v] if LAY[u] == j)
        sy = sum(AZSF[u] for u in NBR[v] if LAY[u] == j)
        KT[i][j] = round(sx * AZCF[v] + sy * AZSF[v])
assert JT == [[0, 1, 2, 2], [1, 2, 0, 2], [2, 0, 2, 1], [2, 2, 1, 0]]
assert KT == [[0, -1, -1, 1], [-1, -1, 0, -1], [-1, 0, -1, -1], [1, -1, -1, 0]]
JF, KF = np.array(JT, float), np.array(KT, float)
C0F = np.array(sorted(float((ME3[[v for v in range(12) if LAY[v] == i][0]] / E3LEN).mid()) for i in range(4)))


def theta_float(h, cache={}):
    """floats: the four angles of the 4-theta critical point at the field h, continued from h = 0"""
    key = float(h)
    if key not in cache:
        t = np.arccos(C0F)
        for x in np.linspace(0, key, int(key / 0.05) + 2):
            for _ in range(12):
                c, s = np.cos(t), np.sin(t)
                g = -s * (JF @ c) + c * (KF @ s) + x * s
                H = np.outer(s, s) * JF + np.outer(c, c) * KF + np.diag(-c * (JF @ c) - s * (KF @ s) + x * c)
                t = t - np.linalg.solve(H, g)
        cache[key] = t
    return cache[key]


def test_state(hc, cache={}):
    """(F, M) in balls for an exact 4-theta state near the critical one at the field hc (an exact fraction):
    tan(t_i/2) is a float, the spins are (s_i az_v, c_i) with the exact azimuth vectors, the energy is the sum over
    the 30 edges minus hc M."""
    if hc not in cache:
        q = [arb(float(x)) for x in np.tan(theta_float(float(hc)) / 2)]
        c = [(1 - x * x) / (1 + x * x) for x in q]
        s = [2 * x / (1 + x * x) for x in q]
        sp = [(s[LAY[v]] * AZC[v], s[LAY[v]] * AZS[v], c[LAY[v]]) for v in range(12)]
        for a in sp:  # unit vectors, up to the width of the balls
            assert (a[0] * a[0] + a[1] * a[1] + a[2] * a[2] - 1).abs_upper() < 1e-30
        M = sum((a[2] for a in sp), arb(0))
        H0 = sum((sp[u][0] * sp[v][0] + sp[u][1] * sp[v][1] + sp[u][2] * sp[v][2] for u, v in EDGES), arb(0))
        cache[hc] = (H0 - Q(hc) * M, M)
    return cache[hc]


# ================================================================ X
def x_read(path):
    b = gzip.open(path).read()
    h0, h1, cut, dT, nc, n1, n2 = struct.unpack("<4d3q", b[:56])
    code = b[56 : 56 + nc]
    raw = np.frombuffer(b[56 + nc :], np.uint8)
    if len(raw) != 2 * n1 + 4 * n2 or n1 % 12 or n2 % 12:
        raise Fail("X record: wrong length")

    def dec(part, n, by):  # layout: byte plane, multiplier, box
        a = part.reshape(by, 12, n // 12).astype(np.int64)
        x = sum(a[j] << (8 * j) for j in range(by))
        x = np.where(x >= 1 << (8 * by - 1), x - (1 << (8 * by)), x)
        return x.T

    l16, l32 = dec(raw[: 2 * n1], n1, 2), dec(raw[2 * n1 :], n2, 4)
    return (Fr(h0), Fr(h1), Fr(cut)), code, l16, l32


def x_replay(hd, code, l16, l32):
    """the leaves of the bisection tree: lists of (centre, radius) with exact fractions; accepted ones with lam"""
    h0, h1, _ = hd
    U, W = Fr(49, 128), Fr(5, 8)
    st = []
    for a in range(4):
        for c in range(4):
            for k in range(12):
                st.append(
                    (
                        ((h0 + h1) / 2, U / 8 * (2 * a + 1), W / 8 * (2 * c + 1), Fr(3, 8) * (2 * k + 1)),
                        ((h1 - h0) / 2, U / 8, W / 8, Fr(3, 8)),
                    )
                )
    out = {"S": [], "A": [], "T": [], "acc": []}
    i16 = i32 = 0
    vol = Fr(0)
    for ch in code:
        if not st:
            raise Fail("X record: more codes than boxes")
        c, r = st.pop()
        ch = chr(ch)
        if ch in "0123":
            d = int(ch)
            r2 = r[:d] + (r[d] / 2,) + r[d + 1 :]
            st.append((c[:d] + (c[d] - r2[d],) + c[d + 1 :], r2))
            st.append((c[:d] + (c[d] + r2[d],) + c[d + 1 :], r2))  # the upper half is visited first
            continue
        vol += r[0] * r[1] * r[2] * r[3]
        if ch == "O":
            out["acc"].append((c, r, [Fr(int(k), 1 << 10) for k in l16[i16]]))
            i16 += 1
        elif ch == "Q":
            out["acc"].append((c, r, [Fr(int(k), 1 << 20) for k in l32[i32]]))
            i32 += 1
        elif ch in "SAT":
            out[ch].append((c, r))
        else:
            raise Fail("X record: unknown code")
    if st or i16 != len(l16) or i32 != len(l32):
        raise Fail("X record: not a complete tree")
    if vol != 16 * 12 * (h1 - h0) / 2 * (U / 8) * (W / 8) * Fr(3, 8):
        raise Fail("X record: the volumes of the leaves do not add up")
    for kind in out.values():  # all ends are exact doubles
        for box in kind:
            for x, y in zip(box[0], box[1]):
                assert Fr(float(x - y)) == x - y and Fr(float(x + y)) == x + y
    return out


MS = [NV[v][2] for v in range(12)]  # m* = N (0,0,1)^T
N0 = [NV[v][0] for v in range(12)]
N1 = [NV[v][1] for v in range(12)]
MMP = [[MS[i] * MS[j] * arb(PEN) for j in range(12)] for i in range(12)]


def x_box(c, r, lam, cut=Fr(0), state=None, reverse=False):
    """Lemma L3 for one box: True if psi~(p, y) - cut > 0 at the 16 corners for all y orthogonal to m*.
    reverse=True tests the opposite inequality (for the self-test)."""
    hc, uc, wc, ac = c
    F, M = state or test_state(hc)
    L = [Q(x) for x in lam]
    q = [L[v] * MS[v] + sum((MS[u] for u in NBR[v]), arb(0)) for v in range(12)]  # C m*
    kappa = sum((MS[v] * q[v] for v in range(12)), arb(0))
    if kappa > 0:
        sg = 1
    elif kappa < 0:
        sg = -1
    else:
        return False
    k16 = kappa / 16
    trL = sum(L, arb(0))
    dmc = [Q(uc) * N0[v] + Q(wc) * N1[v] for v in range(12)]
    sign = -1 if reverse else 1
    for su in (-1, 1):
        for sw in (-1, 1):
            pu, pw = Q(uc + su * r[1]), Q(wc + sw * r[2])
            dm = [pu * N0[v] + pw * N1[v] for v in range(12)]
            # quadratic part of 2 psi~ in y, plus the penalty; lower triangle
            R = [[None] * 12 for _ in range(12)]
            for i in range(12):
                for j in range(i + 1):
                    x = -(dm[i] * q[j] + q[i] * dm[j]) / 4
                    if sg < 0:
                        x += k16 * dm[i] * dm[j]
                    else:
                        x += k16 * (dm[i] * dmc[j] + dmc[i] * dm[j] - dmc[i] * dmc[j])
                    if ADJ[i][j]:
                        x += 1
                    if i == j:
                        x += L[i]
                    R[i][j] = sign * x + MMP[i][j]
            dg = [None] * 12
            for k in range(12):  # LDL^T
                d = R[k][k]
                if not d > 0:
                    return False
                dg[k] = d
                col = [R[i][k] for i in range(k + 1, 12)]
                for i in range(k + 1, 12):
                    l = col[i - k - 1] / d
                    R[i][k] = l
                    for j in range(k + 1, i + 1):
                        R[i][j] = R[i][j] - l * col[j - k - 1]
            for sh in (-1, 1):
                for sa in (-1, 1):
                    ph, pa = Q(hc + sh * r[0]), Q(ac + sa * r[3])
                    Uh = F - (ph - Q(hc)) * M + Q(cut)
                    if sg < 0:
                        k0 = pa * pa
                        g = [pa / 4 * q[v] - ph - k16 * pa * dm[v] for v in range(12)]
                    else:
                        k0 = 2 * pa * Q(ac) - Q(ac) * Q(ac)
                        g = [pa / 4 * q[v] - ph - k16 * (pa * dmc[v] + Q(ac) * (dm[v] - dmc[v])) for v in range(12)]
                    const = sign * (k16 * k0 - trL - 2 * Uh)
                    quad = arb(0)
                    y = [None] * 12
                    for i in range(12):
                        s = sign * g[i]
                        Ri = R[i]
                        for k in range(i):
                            s = s - Ri[k] * y[k]
                        y[i] = s
                        quad += s * s / dg[i]
                    if not const - quad > 0:
                        return False
    return True


def x_slab(xdir, k, every=1, log=print):
    t = time.time()
    hd, code, l16, l32 = x_read(os.path.join(xdir, "X", f"{k}.bin.gz"))
    h0, h1, cut = hd
    lv = x_replay(hd, code, l16, l32)
    HX = Fr(1485, 512)
    bad = 0
    for c, r in lv["S"]:  # certainly outside the triangle u phi^2 + w phi <= 1
        if not Q(c[1] - r[1]) * PHI * PHI + Q(c[2] - r[2]) * PHI > 1:
            bad += 1
    for c, r in lv["A"]:  # alpha > sum |m_v| on the box: the sum is convex in (u,w), so its corners suffice
        for su in (-1, 1):
            for sw in (-1, 1):
                s = sum((abs(Q(c[1] + su * r[1]) * N0[v] + Q(c[2] + sw * r[2]) * N1[v] + MS[v]) for v in range(12)), arb(0))
                if not Q(c[3] - r[3]) > s:
                    bad += 1
    if cut:
        if h1 != HX:
            raise Fail("the slab with the cut does not end at HX")
        for hc in {c[0] for c, r, lam in lv["acc"]}:
            if not Q(Fr(293808, 100000) - HX) * (Q(Fr(47228, 10000)) - test_state(hc)[1]) <= Q(cut):
                raise Fail("the cut is too small for the test state used here")
    nb = 0
    for i, (c, r, lam) in enumerate(lv["acc"]):
        if i % every:
            continue
        nb += 1
        if not x_box(c, r, lam, cut):
            bad += 1
            if bad < 5:
                log(f"   not proved: box {i} centre {[float(x) for x in c]} radius {[float(x) for x in r]}")
    log(
        f"X slab {k} [{float(h0)},{float(h1)}] cut {float(cut)}: accepted {len(lv['acc'])}, proved here {nb - bad} of {nb}"
        f" (every {every}), S {len(lv['S'])} A {len(lv['A'])} tube {len(lv['T'])}, failures {bad}   [{time.time() - t:.0f} s]"
    )
    return bad == 0


# ================================================================ polynomials in t (Kronecker substitution)
class Alg:
    """monomials of degree <= d in q variables; ball polynomials are arb_poly with t_i -> x^(b^i)"""

    cache = {}

    def __new__(cls, q, d, b):
        key = (q, d, b)
        if key not in cls.cache:
            self = super().__new__(cls)
            self.q, self.d, self.b = q, d, b
            mon = []

            def rec(pre, left):
                if len(pre) == q:
                    mon.append(tuple(pre))
                    return
                for e in range(left + 1):
                    rec(pre + [e], left - e)

            rec([], d)
            mon.sort(key=lambda m: (sum(m), m))
            self.mon = mon
            self.nm = len(mon)
            self.ix = {m: i for i, m in enumerate(mon)}
            self.ex = [sum(e * b**i for i, e in enumerate(m)) for m in mon]
            self.one = [self.ix[tuple(int(i == j) for i in range(q))] for j in range(q)]
            I, J, O = [], [], []
            for i, a in enumerate(mon):
                for j, c in enumerate(mon):
                    if sum(a) + sum(c) <= d:
                        I.append(i)
                        J.append(j)
                        O.append(self.ix[tuple(x + y for x, y in zip(a, c))])
            self.I, self.J, self.O = np.array(I), np.array(J), np.array(O)
            cls.cache[key] = self
        return cls.cache[key]

    def fmul(self, a, c):  # floats, truncated at degree d
        return np.bincount(self.O, weights=a[self.I] * c[self.J], minlength=self.nm)

    def poly(self, co):  # exact floats -> arb_poly
        l = [0.0] * (max(self.ex) + 1)
        for e, c in zip(self.ex, co):
            l[e] = float(c)
        return arb_poly(l)

    def lin(self, const, terms):  # const + sum terms[i] t_i
        l = [arb(0)] * (max([self.b**i for i in terms] + [0]) + 1)
        l[0] = const
        for i, x in terms.items():
            l[self.b**i] = x
        return arb_poly(l)

    def expo(self, e):
        return tuple(e // self.b**i % self.b for i in range(self.q))


def coeff_rows(polys):
    """arb_mat with the coefficients of the polynomials as rows (columns: all Kronecker indices that occur)"""
    co = [p.coeffs() for p in polys]
    L = max(len(c) for c in co)
    nz = [k for k in range(L) if any(k < len(c) and not c[k] == 0 for c in co)] or [0]
    return arb_mat([[c[k] if k < len(c) else arb(0) for k in nz] for c in co])


def perron(B, its=14):
    w = np.ones(len(B))
    for _ in range(its):
        w = B @ w + 0.01 * w.max()
        w = w / w.max()
    return np.maximum(w, 1e-7)


def wnorm(B, w):
    """a float >= max_i sum_j B_ij w_j / w_i for nonnegative floats (formed in balls)"""
    n = len(w)
    wa = [arb(float(x)) for x in w]
    return max(up(sum((arb(float(B[i][j])) * wa[j] for j in range(n) if B[i][j]), arb(0)) / wa[i]) for i in range(n))


def newton_kantorovich(n, nm, G, Dw, J, q2):
    """Lemma L5. G: the n polynomials G(X~); Dw: n x (n nm) ball matrix, column n k + j = coefficient of the
    monomial k of DG(X~)_ij; J: floats; q2(w) >= |Q_i(d,d')|_1 for |d_j|_1, |d'_j|_1 <= w_j.
    q2(w) takes the weights as balls and returns balls. Returns None or the weights, rho, a uniqueness radius, and the bounds."""
    Ja = arb_mat([[arb(float(x)) for x in r] for r in J])
    JG = Ja * coeff_rows(G)
    nc = JG.ncols()
    e = JG.entries()
    y = [usum([up(x) for x in e[i * nc : (i + 1) * nc]]) for i in range(n)]
    E = Ja * Dw
    for i in range(n):
        E[i, i] = E[i, i] - 1
    a = np.array([up(x) for x in E.entries()]).reshape(n, nm, n)
    B = np.array([[usum(a[i, :, j]) for j in range(n)] for i in range(n)])
    w = perron(B)
    Z1 = wnorm(B, w)
    if not Z1 < 1:
        return None
    wa = [arb(float(x)) for x in w]
    qb = q2(wa)  # balls >= |Q_j(d,d')|_1 for |d_i|_1, |d'_i|_1 <= w_i
    Z2 = max(up(sum((arb(abs(float(J[i][j]))) * qb[j] for j in range(n) if J[i][j]), arb(0)) / wa[i]) for i in range(n))
    Y = max(up(arb(y[i]) / arb(float(w[i]))) for i in range(n))
    r = Y / (1 - Z1) * 1.000001 + 1e-300
    for _ in range(60):
        ra = arb(r)
        if arb(Y) + arb(Z1) * ra + arb(Z2) * ra * ra <= ra:
            break
        r *= 1.5
    else:
        return None
    if not arb(Z1) + 2 * arb(Z2) * arb(r) < 1:
        return None
    rp = 0.99 * (1 - Z1) / (2 * Z2) if Z2 > 0 else 1.0
    if not (rp > r and arb(Z1) + 2 * arb(Z2) * arb(rp) < 1):
        rp = r
    return dict(w=w, r=r, rp=rp, Z1=Z1, Z2=Z2, Y=Y, B=B, B0=a[:, 0, :], J=J, Ja=Ja)


def ldl_positive(M):
    """is the symmetric ball matrix (lower triangle used) certainly positive definite?"""
    n = len(M)
    M = [row[:] for row in M]
    for k in range(n):
        d = M[k][k]
        if not d > 0:
            return False
        col = [M[i][k] for i in range(k + 1, n)]
        for i in range(k + 1, n):
            l = col[i - k - 1] / d
            for j in range(k + 1, i + 1):
                M[i][j] = M[i][j] - l * col[j - k - 1]
    return True


# ================================================================ the class problem (systems 2 and 3)
# unknowns: x 0..11, y 12..23, z 24..35, lam 36..47, n1 48, n2 49, (n3 50), om last
def class_float(K, h, u, w, alpha, X, xh, yh):
    """floats: gradient and Hessian of the Lagrangian of section 3"""
    n = 49 + K
    m = NF @ np.array([u, w, 1.0])
    lam = X[36:48]
    g = np.zeros(n)
    Jm = np.zeros((n, n))
    for j in range(3):
        b = slice(12 * j, 12 * j + 12)
        Jm[b, b] = AF + np.diag(lam)
        Jm[b, 36:48] = np.diag(X[b])
        Jm[36:48, b] = np.diag(X[b])
        g[b] = Jm[b, b] @ X[b]
        if j < K:
            g[b] += X[48 + j] * m
            Jm[b, 48 + j] = Jm[48 + j, b] = m
            g[48 + j] = m @ X[b]
    g[24:36] -= h
    g[36:48] = 0.5 * (X[0:12] ** 2 + X[12:24] ** 2 + X[24:36] ** 2 - 1)
    g[0:12] += X[-1] * yh
    g[12:24] -= X[-1] * xh
    Jm[0:12, -1] = Jm[-1, 0:12] = yh
    Jm[12:24, -1] = Jm[-1, 12:24] = -xh
    g[-1] = X[0:12] @ yh - X[12:24] @ xh
    if K == 3:
        g[50] -= alpha
    return g, Jm


def class_newton(K, h, u, w, alpha, X, hat=None):
    X = X.copy()
    xh, yh = hat if hat is not None else (X[0:12].copy(), X[12:24].copy())
    X[-1] = 0
    for _ in range(50):
        g, Jm = class_float(K, h, u, w, alpha, X, xh, yh)
        if np.abs(g).max() < 1e-13:
            break
        X = X - np.linalg.solve(Jm, g)
    if not np.abs(g).max() < 1e-10:
        raise Fail("no floating-point critical point")
    return X


def class_start(h, u, w):
    """floats: the critical point of system 2 continued from the ground state N B at h = 0"""
    e = np.array([u, w, 1.0])
    e /= np.linalg.norm(e)
    f = np.cross([0.0, 1.0, 0.0], e)
    f /= np.linalg.norm(f)
    g = np.cross(e, f)
    X = np.r_[NF @ f, NF @ g, NF @ e, np.full(12, 5**0.5), 0.0, 0.0, 0.0]
    for x in np.linspace(0, h, int(abs(h) / 0.1) + 2):
        X = class_newton(2, x, u, w, 0.0, X)
    return X


class ClassSystem:
    def __init__(self, alg, K, box, hat, alpha=None):
        """box = (hc, hr, uc, ur, wc, wr) floats; hat = (x^, y^) lists of floats or balls;
        alpha = (A, (g0, g1, g2), q) for system 3"""
        self.alg, self.K, self.n = alg, K, 49 + K
        hc, hr, uc, ur, wc, wr = [arb(float(x)) for x in box]
        self.box = [float(x) for x in box]
        self.h = alg.lin(hc, {0: hr})
        self.mc = [(NV[v][0] * uc + NV[v][1] * wc + NV[v][2], NV[v][0] * ur, NV[v][1] * wr) for v in range(12)]
        self.m = [alg.lin(c0, {1: c1, 2: c2}) for c0, c1, c2 in self.mc]
        self.xh = [x if isinstance(x, arb) else arb(float(x)) for x in hat[0]]
        self.yh = [x if isinstance(x, arb) else arb(float(x)) for x in hat[1]]
        self.xhf = np.array([float(x.mid()) for x in self.xh])
        self.yhf = np.array([float(x.mid()) for x in self.yh])
        self.alpha = alpha
        if K == 3:
            A, g, q = alpha
            self.al = alg.lin(arb(float(A)), {0: arb(float(g[0])), 1: arb(float(g[1])), 2: arb(float(g[2])), 3: arb(float(q))})

    def refine(self, X0):
        """floats: polynomial approximation of the zero (degree d) and an approximate inverse of DG at t = 0"""
        alg, K, n = self.alg, self.K, self.n
        nm = alg.nm
        hc, hr, uc, ur, wc, wr = self.box
        X = np.zeros((n, nm))
        X[:, 0] = X0
        hv = np.zeros(nm)
        hv[0], hv[alg.one[0]] = hc, hr
        mv = np.zeros((12, nm))
        mv[:, 0] = NF @ np.array([uc, wc, 1.0])
        mv[:, alg.one[1]] = NF[:, 0] * ur
        mv[:, alg.one[2]] = NF[:, 1] * wr
        A0 = 0.0
        if K == 3:
            A0, g, q = self.alpha
            av = np.zeros(nm)
            av[0] = A0
            for i in range(3):
                av[alg.one[i]] = g[i]
            av[alg.one[3]] = q
        _, Jm = class_float(K, hc, uc, wc, A0, X0, self.xhf, self.yhf)
        Ji = np.linalg.inv(Jm)
        for _ in range(alg.d + 3):
            G = np.zeros((n, nm))
            for j in range(3):
                G[12 * j : 12 * j + 12] = AF @ X[12 * j : 12 * j + 12]
                for v in range(12):
                    i = 12 * j + v
                    G[i] += alg.fmul(X[36 + v], X[i])
                    G[36 + v] += 0.5 * alg.fmul(X[i], X[i])
                    if j < K:
                        G[i] += alg.fmul(mv[v], X[48 + j])
                        G[48 + j] += alg.fmul(mv[v], X[i])
            G[24:36] -= hv
            G[36:48, 0] -= 0.5
            G[0:12] += np.outer(self.yhf, X[-1])
            G[12:24] -= np.outer(self.xhf, X[-1])
            G[-1] = self.yhf @ X[0:12] - self.xhf @ X[12:24]
            if K == 3:
                G[50] -= av
            X = X - Ji @ G
        return X, Ji

    def G(self, P):
        """the gradient of the Lagrangian at the polynomials P, in balls"""
        K = self.K
        om = P[-1]
        R = []
        for j in range(3):
            for v in range(12):
                r = P[36 + v] * P[12 * j + v]
                for u in NBR[v]:
                    r = r + P[12 * j + u]
                if j < K:
                    r = r + P[48 + j] * self.m[v]
                if j == 0:
                    r = r + om * self.yh[v]
                elif j == 1:
                    r = r - om * self.xh[v]
                else:
                    r = r - self.h
                R.append(r)
        for v in range(12):
            R.append((P[v] * P[v] + P[12 + v] * P[12 + v] + P[24 + v] * P[24 + v] - 1) * arb(0.5))
        for j in range(K):
            r = arb_poly([0])
            for v in range(12):
                r = r + self.m[v] * P[12 * j + v]
            R.append(r - self.al if j == 2 else r)
        r = arb_poly([0])
        for v in range(12):
            r = r + P[v] * self.yh[v] - P[12 + v] * self.xh[v]
        R.append(r)
        return R

    def D(self, X):
        """coefficients of the Hessian DG(X~), X the float coefficients: n x (n nm) ball matrix"""
        alg, K, n = self.alg, self.K, self.n
        nm = alg.nm
        M = [[0.0] * (n * nm) for _ in range(n)]
        o1, o2 = alg.one[1], alg.one[2]
        for v in range(12):
            for j in range(3):
                i = 12 * j + v
                for u in NBR[v]:
                    M[i][12 * j + u] = 1.0
                for k in range(nm):
                    M[i][n * k + i] = float(X[36 + v][k])
                    M[i][n * k + 36 + v] = M[36 + v][n * k + i] = float(X[i][k])
                if j < K:
                    for k, c in ((0, self.mc[v][0]), (o1, self.mc[v][1]), (o2, self.mc[v][2])):
                        M[i][n * k + 48 + j] = M[48 + j][n * k + i] = c
            M[v][n - 1] = M[n - 1][v] = self.yh[v]
            M[12 + v][n - 1] = M[n - 1][12 + v] = -self.xh[v]
        return arb_mat(M)

    @staticmethod
    def q2(w):
        out = [arb(0)] * len(w)
        for v in range(12):
            for j in range(3):
                out[12 * j + v] = w[36 + v] * w[12 * j + v]
            out[36 + v] = (w[v] * w[v] + w[12 + v] * w[12 + v] + w[24 + v] * w[24 + v]) / 2
        return out

    def validate(self, X0):
        X, Ji = self.refine(X0)
        P = [self.alg.poly(c) for c in X]
        G = self.G(P)
        Dw = self.D(X)
        V = newton_kantorovich(self.n, self.alg.nm, G, Dw, Ji, self.q2)
        if V is None:
            return None
        V.update(X=X, P=P, G=G, D=Dw)
        return V

    def gauge(self, V):
        """(b): x.x^ + y.y^ > 0 on the patch"""
        p = arb_poly([0])
        e = arb(0)
        w, r = V["w"], V["r"]
        for v in range(12):
            p = p + V["P"][v] * self.xh[v] + V["P"][12 + v] * self.yh[v]
            e += arb(r) * (arb(float(w[v])) * abs(self.xh[v]) + arb(float(w[12 + v])) * abs(self.yh[v]))
        c = p.coeffs()
        return bool(c[0] - arb(usum([up(x) for x in c[1:]])) - e > 0)

    def error_matrix(self, V):
        """floats R_ij >= |DG(X*) - DG(X~)|_ij in the l1 norm"""
        n = self.n
        w, r = V["w"], V["r"]
        R = np.zeros((n, n))
        for v in range(12):
            for j in range(3):
                i = 12 * j + v
                R[i, i] = w[36 + v] * r
                R[i, 36 + v] = R[36 + v, i] = w[i] * r
        return R * (1 + 1e-14) + 1e-300

    def dropped(self, V, i0):
        """(d), first part: DG without the row and column i0 is invertible on the patch for every X within the error"""
        n, nm = self.n, self.alg.nm
        keep = [i for i in range(n) if i != i0]
        D = V["D"]
        D0 = np.array([[float(D[i, j].mid()) for j in keep] for i in keep])
        J2 = np.linalg.inv(D0)
        Ja = arb_mat([[arb(float(x)) for x in r] for r in J2])
        E = Ja * arb_mat([[D[i, n * k + j] for k in range(nm) for j in keep] for i in keep])
        for i in range(n - 1):
            E[i, i] = E[i, i] - 1
        a = np.array([up(x) for x in E.entries()]).reshape(n - 1, nm, n - 1)
        B = np.array([[usum(a[i, :, j]) for j in range(n - 1)] for i in range(n - 1)])
        # floats: the product of nonnegative matrices is raised by more than its rounding errors, the sum by one step
        B = np.nextafter(B + ((np.abs(J2) @ self.error_matrix(V)[np.ix_(keep, keep)]) * (1 + 1e-13) + 1e-300), np.inf)
        return wnorm(B, perron(B)) < 1

    def sign_n3(self, V, reverse=False):
        """(d), second part: the (n3, n3) entry of DG(X*)^-1 at t = 0 is negative (reverse: is positive)"""
        J, w = V["J"], V["w"]
        B = np.nextafter(V["B0"] + ((np.abs(J) @ self.error_matrix(V)) * (1 + 1e-13) + 1e-300), np.inf)
        z = wnorm(B, w)
        if not z < 1:
            return False
        s = max(up(arb(abs(float(J[a, 50]))) / arb(float(w[a]))) for a in range(self.n))
        dev = arb(float(w[50])) * arb(z) / (1 - arb(z)) * arb(s)  # >= |(DG(X*)^-1 - J)_(n3,n3)| at t = 0
        if reverse:
            return bool(arb(float(J[50, 50])) - dev > 0)
        return bool(arb(float(J[50, 50])) + dev < 0)


def positive_c(alg, xs, ys, ls, ms, rmax):
    """(c): A + L + tau (m m^T + x x^T + y y^T) positive definite on the patch for all X within rmax of the polynomials"""
    tau = Q(TAU)
    C0 = [[None] * 12 for _ in range(12)]
    F = np.zeros((12, 12))
    for i in range(12):
        for j in range(i + 1):
            p = (xs[i] * xs[j] + ys[i] * ys[j] + ms[i] * ms[j]) * tau
            if i == j:
                p = p + ls[i]
            if ADJ[i][j]:
                p = p + 1
            c = p.coeffs()
            C0[i][j] = C0[j][i] = c[0]
            F[i, j] = F[j, i] = usum([up(x) for x in c[1:]])
    # |sum_k t^k C_k|_2 <= |F|_2 <= min(Frobenius norm, row sum norm) of the matrix F of the l1 norms
    fro = sum((arb(float(x)) * arb(float(x)) for x in F.ravel()), arb(0)).sqrt()
    row = max(usum(list(F[i])) for i in range(12))
    s = arb(min(up(fro), row)) + arb(rmax) * (1 + tau * (48 + 24 * arb(rmax)))
    return ldl_positive([[C0[i][j] - (s if i == j else 0) for j in range(12)] for i in range(12)])


# ================================================================ T
def t_read(k):
    C, A = [], []
    tail = None
    for line in gzip.open(os.path.join(REC, "T", f"{k}.txt.gz"), "rt"):
        t = line.split()
        tail = t
        if t[0] == "C":
            C.append([float(x) for x in t[1:12]] + [int(t[12])])
            A.append([])
        elif t[0] == "A":
            A[-1].append((float(t[1]), float(t[2])))
    if not (tail and tail[0] == "END" and int(tail[1]) == len(C) and all(len(a) == c[11] for a, c in zip(A, C))):
        raise Fail("T record: not complete")
    return C, A


ALG4 = None


def t_patch(box, g, Aq, X0, depth=0, flip=False):
    """Lemma L6 (a) to (d) on one patch; if the bounds here are too coarse, the patch is cut into 8 (u, w, alpha
    halved) and all parts must pass. Returns (text, float solution at the centre)."""
    alg = Alg(4, 3, 7)
    X0 = class_newton(3, box[0], box[2], box[4], Aq[0], X0)
    S = ClassSystem(alg, 3, box, (X0[:12].copy(), X0[12:24].copy()), (Aq[0], g, Aq[1]))
    V = S.validate(X0)
    why = None
    if V is None:
        why = "Lemma L5"
    elif not S.gauge(V):
        why = "(b)"
    elif not positive_c(alg, V["P"][0:12], V["P"][12:24], V["P"][36:48], S.m, float(V["w"].max()) * V["r"] * (1 + 1e-15)):
        why = "(c)"
    elif not S.dropped(V, 50):
        why = "(d) invertible"
    elif not S.sign_n3(V, reverse=flip):
        why = "(d) sign"
    if why is None:
        return "ok", X0
    if depth == 2 or flip:
        return why, X0
    hc, hr, uc, ur, wc, wr = box
    A0, q = Aq
    for a in (-1, 1):
        for b in (-1, 1):
            for c in (-1, 1):
                assert Fr(uc) + a * Fr(ur) / 2 == Fr(uc + a * ur / 2) and Fr(wc) + b * Fr(wr) / 2 == Fr(wc + b * wr / 2)
                # alpha = A0 + g.t + q t3 on the part: centre moved, q halved; 2^-40 covers the rounding of the centre
                al = (A0 + a * g[1] / 2 + b * g[2] / 2 + c * q / 2, q / 2 + 2.0**-40)
                Y = X0
                for x in np.linspace(0, 1, 4)[1:]:
                    Y = class_newton(3, hc, uc + a * ur / 2 * x, wc + b * wr / 2 * x, A0 + (al[0] - A0) * x, Y)
                r2, _ = t_patch((hc, hr, uc + a * ur / 2, ur / 2, wc + b * wr / 2, wr / 2), (g[0], g[1] / 2, g[2] / 2), al, Y, depth + 1)
                if not r2.startswith("ok"):
                    return r2, X0
    return "ok after split", X0


def t_overlaps():
    """all 57 slabs, exactly: the least overlap of consecutive alpha patches; and the patches of a column are in
    increasing order and reach both ends lo, hi of its interval (a Fail if not)"""
    least = None
    n = 0
    for k in range(57):
        C, A = t_read(k)
        for c, al in zip(C, A):
            if not (Fr(al[0][0]) - Fr(al[0][1]) <= Fr(c[9]) < Fr(c[10]) <= Fr(al[-1][0]) + Fr(al[-1][1])):
                raise Fail(f"T slab {k}: the alpha patches of a column do not cover its interval")
            if any(q <= 0 for _, q in al) or any(x >= y for (x, _), (y, _) in zip(al, al[1:])):
                raise Fail(f"T slab {k}: alpha patches not in increasing order")
            for (x, q), (y, p) in zip(al, al[1:]):
                o = (Fr(x) + Fr(q)) - (Fr(y) - Fr(p))
                least = o if least is None else min(least, o)
                n += 1
    if least.denominator & (least.denominator - 1):
        raise Fail("internal: the least overlap is not a binary fraction")
    return least, n


def t_slab(k, every=1, log=print):
    t = time.time()
    C, A = t_read(k)
    cnt = {}
    for a, (c, al) in enumerate(zip(C, A)):
        X = None
        last = None
        for i, q in enumerate(al):
            if (i + a) % every:
                continue
            try:
                if X is None:
                    X = class_start(c[0], c[2], c[4])
                    last = float((NF @ np.array([c[2], c[4], 1.0])) @ X[24:36])
                    X = np.r_[X[:50], 0.0, 0.0]
                for x in np.linspace(last, q[0], int(abs(q[0] - last) / 0.05) + 2)[1:]:
                    X = class_newton(3, c[0], c[2], c[4], x, X)
                last = q[0]
                r, X = t_patch(tuple(c[:6]), tuple(c[6:9]), q, X)
            except (Fail, np.linalg.LinAlgError) as e:
                r, X = f"no start ({e})", None
            cnt[r] = cnt.get(r, 0) + 1
            if not r.startswith("ok"):
                log(f"   not proved: T slab {k} column {c[:6]} patch {q}: {r}")
    ok = set(cnt) <= {"ok", "ok after split"}
    log(f"T slab {k}: columns {len(C)}, patches {sum(len(a) for a in A)}, every {every}: {cnt}   [{time.time() - t:.0f} s]")
    return ok


# ================================================================ P
def family(alg, hc, hr):
    """the 4-theta family on the slab h = hc + hr t0: Lemma L5 for the reduced system (c_i, s_i, mu_i), degree alg.d.
    Returns the polynomials, the error of each component, the uniqueness data, 3 Lag and the l1 error of F_3."""
    nm, d = alg.nm, alg.d
    t0mon = [alg.ix[(k,) + (0,) * (alg.q - 1)] for k in range(d + 1)]
    th = theta_float(hc)
    c, s = np.cos(th), np.sin(th)
    x0 = np.r_[c, s, -(KF @ s) / s]

    def jac(x):
        Jm = np.zeros((12, 12))
        Jm[:4, :4] = JF + np.diag(x[8:])
        Jm[4:8, 4:8] = KF + np.diag(x[8:])
        Jm[:4, 8:] = Jm[8:, :4] = np.diag(x[:4])
        Jm[4:8, 8:] = Jm[8:, 4:8] = np.diag(x[4:8])
        return Jm

    for _ in range(20):
        g = np.r_[JF @ x0[:4] + x0[8:] * x0[:4] - hc, KF @ x0[4:8] + x0[8:] * x0[4:8], 0.5 * (x0[:4] ** 2 + x0[4:8] ** 2 - 1)]
        x0 = x0 - np.linalg.solve(jac(x0), g)
    Ji = np.linalg.inv(jac(x0))
    X = np.zeros((12, nm))
    X[:, 0] = x0
    hv = np.zeros(nm)
    hv[0], hv[alg.one[0]] = hc, hr
    for _ in range(d + 3):
        G = np.zeros((12, nm))
        G[:4] = JF @ X[:4] - hv
        G[4:8] = KF @ X[4:8]
        for i in range(4):
            G[i] += alg.fmul(X[8 + i], X[i])
            G[4 + i] += alg.fmul(X[8 + i], X[4 + i])
            G[8 + i] = 0.5 * (alg.fmul(X[i], X[i]) + alg.fmul(X[4 + i], X[4 + i]))
            G[8 + i, 0] -= 0.5
        X = X - Ji @ G
    P = [alg.poly(co) for co in X]
    h = alg.lin(arb(float(hc)), {0: arb(float(hr))})

    def Gb(P):
        R = []
        for i in range(4):
            r = P[8 + i] * P[i] - h
            for j in range(4):
                if JT[i][j]:
                    r = r + P[j] * JT[i][j]
            R.append(r)
        for i in range(4):
            r = P[8 + i] * P[4 + i]
            for j in range(4):
                if KT[i][j]:
                    r = r + P[4 + j] * KT[i][j]
            R.append(r)
        return R + [(P[i] * P[i] + P[4 + i] * P[4 + i] - 1) * arb(0.5) for i in range(4)]

    G = Gb(P)
    M = [[0.0] * (12 * nm) for _ in range(12)]
    for i in range(4):
        for j in range(4):
            M[i][j] = float(JT[i][j])
            M[4 + i][4 + j] = float(KT[i][j])
        for k in range(nm):
            M[i][12 * k + i] += float(X[8 + i][k])
            M[4 + i][12 * k + 4 + i] += float(X[8 + i][k])
            M[i][12 * k + 8 + i] = M[8 + i][12 * k + i] = float(X[i][k])
            M[4 + i][12 * k + 8 + i] = M[8 + i][12 * k + 4 + i] = float(X[4 + i][k])
    Dw = arb_mat(M)

    def q2(w):
        out = [arb(0)] * 12
        for i in range(4):
            out[i] = w[8 + i] * w[i]
            out[4 + i] = w[8 + i] * w[4 + i]
            out[8 + i] = (w[i] * w[i] + w[4 + i] * w[4 + i]) / 2
        return out

    V = newton_kantorovich(12, nm, G, Dw, Ji, q2)
    if V is None:
        raise Fail("family: Lemma L5 fails")
    w, r = V["w"], V["r"]
    # 3 Lag(X~) = 3 [ (1/2) sum (J c c + K s s) - h sum c + sum mu_i G_mu_i ]
    E = arb_poly([0])
    for i in range(4):
        for j in range(4):
            if JT[i][j]:
                E = E + P[i] * P[j] * JT[i][j]
            if KT[i][j]:
                E = E + P[4 + i] * P[4 + j] * KT[i][j]
    E = E * arb(0.5)
    for i in range(4):
        E = E - h * P[i] + P[8 + i] * G[8 + i]
    # Lemma L8
    a = np.array([up(x) for x in Dw.entries()]).reshape(12, nm, 12)
    dv = [arb(float(w[i])) * arb(r) for i in range(12)]
    e = arb(0)
    for i in range(12):
        for j in range(12):
            s1 = usum(a[i, :, j])
            if s1:
                e += arb(s1) * dv[i] * dv[j] / 2
    for i in range(4):
        e += dv[8 + i] * (dv[i] * dv[i] + dv[4 + i] * dv[4 + i])  # 2 Lag_3(d), Lag_3 = sum mu (c^2 + s^2)/2
    eps = up(arb(float(w.max())) * arb(r))  # every component of the true family is within eps of its polynomial

    def lower(p):  # lower bound on |t0| <= 1 of a polynomial plus an error of two components
        co = p.coeffs()
        return co[0] - arb(usum([up(x) for x in co[1:]])) - 2 * arb(eps)

    shape = bool(lower(P[2]) > 0 and lower(P[3] - P[2]) > 0 and lower(P[6]) > 0 and lower(P[7]) > 0)
    xs = [P[4 + LAY[v]] * AZC[v] for v in range(12)]
    ys = [P[4 + LAY[v]] * AZS[v] for v in range(12)]
    zs = [P[LAY[v]] for v in range(12)]
    ls = [P[8 + LAY[v]] for v in range(12)]
    psd = positive_c(alg, xs, ys, ls, [arb_poly([x]) for x in ME3], eps)
    return dict(X=X, P=P, emb=(xs, ys, zs, ls), eps=eps, V=V, E=E * 3, err=up(3 * e), shape=shape, psd=psd, t0mon=t0mon)


def p_read(k):
    rows, F, tail = [], None, None
    for line in gzip.open(os.path.join(REC, "P", f"{k}.txt.gz"), "rt"):
        t = line.split()
        tail = t
        if t[0] == "F":
            F = [float(x) for x in t[1:]]
        elif t[0] == "P":
            rows.append([float(x) for x in t[1:]])
    if not (tail and tail[0] == "END" and int(tail[1]) == len(rows) and F):
        raise Fail("P record: not complete")
    return rows, F


def decode(alg, p):
    """coefficients of a Kronecker polynomial as a dict exponent -> ball"""
    out = {}
    for e, x in enumerate(p.coeffs()):
        if not x == 0:
            out[alg.expo(e)] = x
    return out


def dpoly(c, j):
    out = {}
    for k, x in c.items():
        if k[j]:
            l = list(k)
            l[j] -= 1
            out[tuple(l)] = x * k[j]
    return out


TT = Fr(2, 3)  # the tile is |t1|, |t2| <= 2/3 of its patch
ALPHA_TOL = Fr(1, 100)  # glue.py finds alpha_0 at least 0.245 inside the intervals of the T columns
ALPHA_EXCESS = []


def lipschitz(c, rho):
    """a ball >= sum_j rho_j sup |d/dt_j| over |t0| <= 1, |t1|, |t2| <= 2/3, by the l1 norm with weights"""
    T = Q(TT)
    tot = arb(0)
    for j in range(3):
        s = arb(0)
        for k, x in dpoly(c, j).items():
            s += arb(up(x)) * T ** (k[1] + k[2])
        tot += Q(rho[j]) * s
    return tot


def grid_values(c, lo0, n):
    """balls of the polynomial at the centres of the n^3 cells of [lo0,1] x [-2/3,2/3]^2, and the cell radii"""
    deg = max(sum(k) for k in c) if c else 0
    rho = ((1 - lo0) / (2 * n), TT / n, TT / n)
    vals = []
    for i in range(n):
        t0 = Q(lo0 + (1 - lo0) * Fr(2 * i + 1, 2 * n))
        pw = [arb(1)]
        for _ in range(deg):
            pw.append(pw[-1] * t0)
        c1 = {}
        for k, x in c.items():
            key = (k[1], k[2])
            c1[key] = c1.get(key, arb(0)) + pw[k[0]] * x
        for j in range(n):
            t1 = Q(TT * Fr(2 * j + 1 - n, n))
            pw1 = [arb(1)]
            for _ in range(deg):
                pw1.append(pw1[-1] * t1)
            c2 = [arb(0)] * (deg + 1)
            for (a, b), x in c1.items():
                c2[b] = c2[b] + pw1[a] * x
            for l in range(n):
                t2 = Q(TT * Fr(2 * l + 1 - n, n))
                s = arb(0)
                for b in range(deg, -1, -1):
                    s = s * t2 + c2[b]
                vals.append(s)
    return vals, rho


# sup over n of n(n-1)(2/3)^(n-2) and of (n (2/3)^(n-1))^2: the terms decrease from n = 6 and from n = 3 on
FAC = max(max(n * (n - 1) * TT ** (n - 2) for n in range(2, 60)), max(n * TT ** (n - 1) for n in range(1, 60)) ** 2)
assert FAC == Fr(160, 27)


def p_patch(row, fam, mode, as_plain=False, reverse=False):
    alg = Alg(3, 6, 19)
    box = tuple(row[:6])
    H = row[6] == 1 and not as_plain
    X0 = class_start(box[0], box[2], box[4])
    if row[6] == 1:  # x^, y^ proportional in each layer to the azimuth vectors (needed at the axis e3)
        sg = [float(fam["X"][4 + LAY[v]][0]) for v in range(12)]
        hat = ([arb(sg[v]) * AZC[v] for v in range(12)], [arb(sg[v]) * AZS[v] for v in range(12)])
        xf, yf = np.array(sg) * AZCF, np.array(sg) * AZSF
        z = ((X0[:12] + 1j * X0[12:24]) * (xf - 1j * yf)).sum()
        z = np.conj(z) / abs(z)
        rot = (X0[:12] + 1j * X0[12:24]) * z
        X0[:12], X0[12:24] = rot.real, rot.imag
        rot = (X0[48] + 1j * X0[49]) * z
        X0[48], X0[49] = rot.real, rot.imag
        X0 = class_newton(2, box[0], box[2], box[4], 0.0, X0, (xf, yf))
    else:
        hat = (X0[:12].copy(), X0[12:24].copy())
    S = ClassSystem(alg, 2, box, hat)
    V = S.validate(X0)
    if V is None:
        return "Lemma L5"
    if not S.gauge(V):
        return "(b)"
    w, r, P = V["w"], V["r"], V["P"]
    rmax = float(w.max()) * r * (1 + 1e-15)
    if not positive_c(alg, P[0:12], P[12:24], P[36:48], S.m, rmax):
        return "(c)"
    # a vertex with m_v != 0 on the patch and x_v != 0 or y_v != 0 on the patch
    found = False
    for v in range(12):
        c0, c1, c2 = S.mc[v]
        if not abs(c0) - abs(c1) - abs(c2) > 0:
            continue
        for i in (v, 12 + v):
            co = P[i].coeffs()
            if abs(co[0]) - arb(usum([up(x) for x in co[1:]])) - arb(float(w[i])) * arb(r) > 0:
                found = True
    if not found:
        return "(x_v, y_v)"
    # alpha_0 = m.z: positive, and inside the recorded band  c + g.t +- ea  (used by glue.py with a margin of 0.245)
    a = arb_poly([0])
    ea = arb(0)
    for v in range(12):
        a = a + S.m[v] * P[24 + v]
        ea += (abs(S.mc[v][0]) + abs(S.mc[v][1]) + abs(S.mc[v][2])) * arb(float(w[24 + v])) * arb(r)
    ac = decode(alg, a)
    zero = (0, 0, 0)
    spread = ea + sum((abs(x) for k, x in ac.items() if k != zero), arb(0))
    if not ac[zero] - spread > 0:
        return "alpha_0 > 0"
    dev = ea + abs(ac[zero] - arb(row[7]))
    for i, k in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
        dev += abs(ac.get(k, arb(0)) - arb(row[8 + i]))
    dev += sum((abs(x) for k, x in ac.items() if sum(k) > 1), arb(0))
    # The polynomials found here are not those of p.cpp, so the two bands differ a little. Shown: alpha_0 lies in the
    # recorded band widened by ALPHA_TOL on each side; the largest widening that was needed is reported.
    if not dev <= arb(row[11]) + Q(ALPHA_TOL):
        return "alpha record"
    ALPHA_EXCESS.append(max(0.0, float((dev - arb(row[11])).upper())))
    # F = Lag(X*) with the error of Lemma L8, minus F_3
    E = arb_poly([0])
    for u, v in EDGES:
        for j in range(3):
            E = E + P[12 * j + u] * P[12 * j + v]
    for v in range(12):
        E = E - S.h * P[24 + v]
    for i in range(36, S.n):
        E = E + P[i] * V["G"][i]
    n, nm = S.n, alg.nm
    ab = np.array([up(x) for x in V["D"].entries()]).reshape(n, nm, n)
    dv = [arb(float(w[i])) * arb(r) for i in range(n)]
    e = arb(0)
    for i in range(n):
        for j in range(n):
            s1 = usum(ab[i, :, j])
            if s1:
                e += arb(s1) * dv[i] * dv[j] / 2
    for v in range(12):  # 2 Lag_3(d), Lag_3 = sum lam_v (x_v^2 + y_v^2 + z_v^2)/2
        e += dv[36 + v] * (dv[v] * dv[v] + dv[12 + v] * dv[12 + v] + dv[24 + v] * dv[24 + v])
    err = e + arb(fam["err"])
    c = decode(alg, E - fam["E"])
    lo0 = Fr(-1)
    if mode == "z":  # Lemma L9: the monomials with t0^k, k < 6, of F - F_3 vanish; divide by t0^6, use 0 <= t0 <= 1
        if not all(abs(x) < 1e-6 for k, x in c.items() if k[0] < 6):
            return "low order"
        c = {(k[0] - 6, k[1], k[2]): x for k, x in c.items() if k[0] >= 6}
        lo0 = Fr(0)
        # "Use of Lemma L9" needs a point of the tile with u phi^2 + w phi < 1: its lower left corner
        if not Q(Fr(box[2]) - Fr(box[3]) / Fr(3, 2)) * PHI * PHI + Q(Fr(box[4]) - Fr(box[5]) / Fr(3, 2)) * PHI < 1:
            return "corner outside D"
    if reverse:
        c = {k: -x for k, x in c.items()}
    if not H:
        for ncell in (8, 16, 32):
            vals, rho = grid_values(c, lo0, ncell)
            slack = lipschitz(c, rho) + err
            if all(x - slack > 0 for x in vals):
                return "ok"
        return "F - F_3 > 0"
    d1, d2 = dpoly(c, 1), dpoly(c, 2)
    hes = (dpoly(d1, 1), dpoly(d1, 2), dpoly(d2, 2))
    fe = Q(FAC) * err  # an error of l1 norm err changes a second derivative on the tile by at most FAC err
    for ncell in (6, 12, 20):
        (va, rho), (vb, _), (vc, _) = (grid_values(p, lo0, ncell) for p in hes)
        la, lb, lc = (lipschitz(p, rho) + fe for p in hes)
        good = True
        for xa, xb, xc in zip(va, vb, vc):
            al_, cl_ = xa - la, xc - lc
            bu = abs(xb) + lb
            if not (al_ > 0 and cl_ > 0 and al_ * cl_ - bu * bu > 0):
                good = False
                break
        if good:
            break
    else:
        return "Hessian"
    ut, wt = Fr(box[3]) / Fr(3, 2), Fr(box[5]) / Fr(3, 2)
    if Q(Fr(box[2]) - ut) < U3 and U3 < Q(Fr(box[2]) + ut) and Fr(box[4]) - wt <= 0:
        # e3 is in the tile: the zero X* at e3 is the 4-theta state, because that state lies in the ball of uniqueness
        t1 = (U3 - arb(box[2])) / arb(box[3])
        t2 = -arb(box[4]) / arb(box[5])
        if not (abs(t1) <= 1 and abs(t2) <= 1):
            return "axis"
        xs, ys, zs, ls = fam["emb"]
        emb = xs + ys + zs + ls
        X = V["X"]
        for i in range(51):
            s = [arb(0)] * (alg.d + 1)
            for k, m in enumerate(alg.mon):
                s[m[0]] += arb(float(X[i, k])) * t1 ** m[1] * t2 ** m[2]
            dist = arb(0)
            if i < 48:
                co = emb[i].coeffs()
                if len(co) > alg.d + 1:
                    return "axis"
                for k, x in enumerate(co):
                    s[k] -= x
                dist += arb(fam["eps"])
            dist += sum((abs(x) for x in s), arb(0))
            if not dist <= arb(V["rp"]) * arb(float(w[i])):
                return "axis"
        return "ok-axis"
    return "ok"


def p_slab(k, modes, log=print):
    t = time.time()
    rows, F = p_read(k)
    mode = modes[k]
    alg = Alg(3, 6, 19)
    fam = family(alg, F[0], F[1])
    cnt = {}
    if not (fam["shape"] and fam["psd"]):
        cnt["family BAD"] = 1
    # alpha of the family against the recorded line F (hc hr u3lo u3hi c g ea), used by glue.py
    a = arb_poly([0])
    for v in range(12):
        a = a + fam["emb"][2][v] * ME3[v]
    co = a.coeffs()
    dev = abs(co[0] - arb(F[4])) + abs(co[1] - arb(F[5])) + sum((abs(x) for x in co[2:]), arb(0)) + sum((abs(x) for x in ME3), arb(0)) * arb(fam["eps"])
    if not dev <= arb(F[6]) + Q(ALPHA_TOL):
        cnt["family alpha record"] = 1
    ALPHA_EXCESS.clear()
    for row in rows:
        try:
            if row[0] != F[0] or row[1] != F[1]:
                raise Fail("the patch has another h range than the family of its slab")
            r = p_patch(row, fam, mode)
        except (Fail, np.linalg.LinAlgError) as e:
            r = f"no start ({e})"
        cnt[r] = cnt.get(r, 0) + 1
        if not r.startswith("ok"):
            log(f"   not proved: P slab {k} patch {row[:7]}: {r}")
    ok = set(cnt) <= {"ok", "ok-axis"} and cnt.get("ok-axis", 0) >= 1
    log(
        f"P slab {k} mode {mode} h in [{F[0] - F[1]},{F[0] + F[1]}]: family ok {fam['shape'] and fam['psd']}, patches {len(rows)}: {cnt}; "
        f"alpha_0 within the recorded band + {max(ALPHA_EXCESS, default=0.0):.2e}   [{time.time() - t:.0f} s]"
    )
    return ok


def p_modes():
    """the first P slab starts at h = 0 and is the one treated with the quotient by t0^6 (mode z); read from the records:
    its patches have centre 0 in h"""
    modes = []
    for k in range(47):
        rows, F = p_read(k)
        modes.append("z" if F[0] == 0 else "n")
    return modes


# ================================================================ self-test: wrong inputs must fail
def self_test(xdir):
    good = True

    def expect(name, result, want):
        nonlocal good
        ok = result == want
        good &= ok
        print(f"  {'as expected' if ok else 'WRONG'}: {name}: {result}")

    # X
    hd, code, l16, l32 = x_read(os.path.join(xdir, "X", "31.bin.gz"))
    lv = x_replay(hd, code, l16, l32)
    c, r, lam = lv["acc"][len(lv["acc"]) // 2]
    expect("X: a recorded accepted box", x_box(c, r, lam), True)
    tc, tr_ = lv["T"][len(lv["T"]) // 2]
    expect("X: shifted box (a tube box with these multipliers)", x_box(tc, tr_, lam), False)
    expect("X: box enlarged 64 times in alpha", x_box(c, (r[0], r[1], r[2], 64 * r[3]), lam), False)
    expect("X: changed constant (U raised by 1)", x_box(c, r, lam, cut=Fr(1)), False)
    expect("X: changed multipliers (+ 1/2)", x_box(c, r, [x + Fr(1, 2) for x in lam]), False)
    expect("X: reversed inequality", x_box(c, r, lam, reverse=True), False)
    F, M = test_state(c[0])
    expect("X: (control, must pass) test state with the energy lowered by 1", x_box(c, r, lam, state=(F - 1, M)), True)
    expect("X: changed test state (energy raised by 1)", x_box(c, r, lam, state=(F + 1, M)), False)
    bad = bytearray(code)
    bad[5] = ord("S") if chr(bad[5]) in "0123" else ord("0")
    try:
        x_replay(hd, bytes(bad), l16, l32)
        expect("X: a changed tree code", "accepted", "rejected")
    except (Fail, IndexError):
        expect("X: a changed tree code", "rejected", "rejected")
    # T
    C, A = t_read(28)
    col, al = C[len(C) // 2], A[len(C) // 2]
    q = al[len(al) // 2]
    X = class_start(col[0], col[2], col[4])
    a0 = float((NF @ np.array([col[2], col[4], 1.0])) @ X[24:36])
    X = np.r_[X[:50], 0.0, 0.0]
    for x in np.linspace(a0, q[0], 12)[1:]:
        X = class_newton(3, col[0], col[2], col[4], x, X)
    box, g = tuple(col[:6]), tuple(col[6:9])
    expect("T: a recorded patch", t_patch(box, g, q, X)[0].startswith("ok"), True)
    big = (box[0], box[1] * 16, box[2], box[3] * 16, box[4], box[5] * 16)
    expect("T: box enlarged 16 times", t_patch(big, g, q, X, depth=2)[0].startswith("ok"), False)
    expect("T: alpha half width 2 instead of the recorded one", t_patch(box, g, (q[0], 2.0), X, depth=2)[0].startswith("ok"), False)
    expect("T: reversed inequality (sign of the n3 entry)", t_patch(box, g, q, X, flip=True)[0], "(d) sign")
    # P
    modes = p_modes()
    rows, Fl = p_read(23)
    alg = Alg(3, 6, 19)
    fam = family(alg, Fl[0], Fl[1])
    plain = [x for x in rows if x[6] == 0][0]
    axis = [x for x in rows if x[6] == 1 and p_patch(x, fam, modes[23]) == "ok-axis"][0]
    expect("P: a recorded tile away from the corner", p_patch(plain, fam, modes[23]), "ok")
    expect("P: reversed inequality (F - F_3 < 0)", p_patch(plain, fam, modes[23], reverse=True), "F - F_3 > 0")
    expect("P: the tile at e3 treated as a tile away from the corner", p_patch(axis, fam, modes[23], as_plain=True), "F - F_3 > 0")
    wrong = dict(fam)
    wrong["E"] = fam["E"] + arb_poly([1e-3])
    expect("P: changed constant (F_3 raised by 0.001)", p_patch(plain, wrong, modes[23]), "F - F_3 > 0")
    shifted = list(plain)
    shifted[2] += 4 * shifted[3]
    expect("P: shifted tile (recorded alpha band no longer fits)", p_patch(shifted, fam, modes[23]), "alpha record")
    far = list(plain)
    far[7] += 0.02
    expect("P: recorded alpha moved by 0.02", p_patch(far, fam, modes[23]), "alpha record")
    other = family(alg, Fl[0] - 0.5, Fl[1])  # F_3 decreases in h, so F_3 at a smaller field is too large
    expect("P: F_3 taken at the field h - 1/2", p_patch(plain, other, modes[23]), "F - F_3 > 0")
    print("SELF-TEST", "OK: every wrong input fails and every right one passes" if good else "FAILED")
    return good


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", nargs="?", choices=["X", "T", "P"])
    ap.add_argument("--slabs", default="")
    ap.add_argument("--xdir", default=None, help="work folder of run.py with the subfolder X")
    ap.add_argument("--every", type=int, default=1, help="only every n-th accepted box (X) or patch (T)")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    t = time.time()
    print(f"python-flint balls of {ctx.prec} bits; helper of account D, model claude-fable-5-2")
    if a.self_test:
        return 0 if self_test(a.xdir) else 1
    ks = [int(x) for x in a.slabs.split(",") if x != ""]
    if a.kind == "X":
        ok = all([x_slab(a.xdir, k, a.every) for k in ks])
    elif a.kind == "T":
        least, n = t_overlaps()
        print(
            f"T, all 57 slabs: the alpha patches of every column cover its interval; least overlap of consecutive "
            f"patches {least.numerator}/2^{least.denominator.bit_length() - 1} (about {float(least):.5e}) > 0 over {n} pairs: {least > 0}"
        )
        ok = least > 0 and all([t_slab(k, a.every) for k in ks])
    else:
        modes = p_modes()
        ok = all([p_slab(k, modes) for k in ks])
    print(f"HELPER {a.kind} slabs {a.slabs} every {a.every}: {'OK' if ok else 'FAILED'}   [{time.time() - t:.0f} s]")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
