"""Re-check existence proofs for equal-mass planar three-body free-fall periodic orbits.

Run from the repo root:
    uv run python problems/three_body_orbit_proofs/verify.py            # part of the recorded result
    uv run python problems/three_body_orbit_proofs/verify.py PATH       # every orbit of PATH, e.g. a control
    uv run python problems/three_body_orbit_proofs/verify.py PATH NAME  # one orbit of PATH only

Exit 0 only if every orbit in the input is certified.

The recorded result (result.json) is checked in parts so that each run stays well inside the
per-run time limit of `conjecture-lab check`: verify_selfdual_4.py, verify_selfdual_5.py,
verify_selfdual_6.py and verify_selfdual_7.py are symbolic links to this file, and a run
with no arguments checks, in one process, the orbits that PARTS assigns to the name it was
run under. Each such run first checks that PARTS splits the recorded orbits exactly (every
orbit in one part, every part script present), so together the five runs re-check every
orbit. `verify.py result.json` re-checks all of them in one run (one process per orbit).

What is proved for each orbit (Agekyan-Anosova coordinates, G = 1, unit masses, bodies 2 and
3 at rest at (-1/2, 0) and (1/2, 0), body 1 at rest at (x, y)): there are (x*, y*, T*) with
|x* - x0| <= rho, |y* - y0| <= rho and |T*/2 - T0/2| <= rho_T (test "brake", the default)
or |T*/4 - T0/4| <= rho_T (tests "syzygy", "isosceles", and "isosceles_12") such that the motion starting at
rest from (x*, y*) is collision-free for all time, is not constant, and is periodic with
period T* (not necessarily the least period). (x0, y0, T0) are the decimal strings in the
input, read as exact rationals; rho = 2^-radius_exp and rho_T = 2^-radius_T_exp.

The argument (RESULT.md has the full write-up):
  1. Brake lemma. Linear and angular momentum vanish for all time. If the motion is
     collision-free on [0, tau], three of the four velocity components (v1x, v1y, v2x, v2y)
     vanish at tau, and the coefficient of the fourth in the angular momentum is nonzero
     there, then all velocities vanish at tau. By time reversal q(tau + s) = q(tau - s), so
     the state at 2 tau equals the state at 0, and the motion is periodic with period 2 tau.
  1'. Reflection lemma (tests "syzygy", "isosceles", and "isosceles_12", tau near T0/4).
     Let S be the reflection in a line through the centre of mass, and let P be the identity
     (syzygy), the swap of bodies 2 and 3 (isosceles), or the swap of bodies 1 and 2
     (isosceles_12; the masses are equal). If the motion is collision-free on [0, tau] and
     its state at tau is fixed by the reversing symmetry (q, v) -> (P S q, -P S v), then by
     uniqueness q(t) = P S q(2 tau - t), so the motion extends collision-free to [0, 2 tau]
     and v(2 tau) = -P S v(0) = 0; by step 1's time reversal at 2 tau it is periodic with
     period 4 tau. The fixed-state conditions are three equations (see _sym_values):
     syzygy, q1 x q2 = 0, v1 . (q1 - q2) = 0, v2 . (q1 - q2) = 0 (bodies on a line through
     the origin, velocities perpendicular to it; q1 != q2 since collisions are excluded);
     isosceles, q1 . (q1 + 2 q2) = 0, v1 . q1 = 0, q1 x (v1 + 2 v2) = 0 with q1 != 0 checked
     (body 1 on the line, bodies 2 and 3 mirror images in it, v1 perpendicular to it,
     v3 = -S v2); isosceles_12, (q1 + q2) . (q1 - q2) = 0, (v1 + v2) . (q1 + q2) = 0,
     (q1 + q2) x (v1 - v2) = 0 with q3 = -(q1 + q2) != 0 checked (body 3 on the line,
     bodies 1 and 2 mirror images in it, v3 perpendicular to it, v2 = -S v1).
  2. Validated flow. A Taylor method in fixed-point interval arithmetic on Python integers
     (every rounding directed outward). Each step finds an a priori box W with
     X + [0, h] f(W) inside int(W), which proves the flow exists on [0, h] and stays in W;
     Lagrange remainders are evaluated on W. The states reached from all initial parameters
     u = (x, y) are kept as x(u) = c + C (u - u0) + B r(u) with r(u) in a box R (Lohner's
     QR method). The derivative of the step map over the hull is enclosed by a low-order
     Taylor expansion of the variational equation, with its remainder bounded through a
     Gronwall bound; by the mean value theorem each step holds pointwise in u.
  3. Brouwer test. With w = (x, y, tau), the three chosen velocity components (or the three
     reflection conditions, bounded by the mean value theorem on the box hull) satisfy
     F(w) = F0 + Cf (w - w0) + e(w), e(w) in a box E. For a rational matrix Q with
     det Q != 0, if -Q (F0 + E) + (I - Q Cf) [-rho_w, rho_w] lies in the open box
     (-rho_w, rho_w), then G(w) = w - Q F(w) maps the closed parameter box into itself, so
     it has a fixed point (Brouwer), which is a zero of F.
Only int and fractions.Fraction are used.
"""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from math import isqrt
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
# Which recorded orbits a run with no arguments checks, by the script name it runs under.
PARTS = {
    "verify.py": ("selfdual_1", "table1_ic2", "table1_ic4"),
    "verify_selfdual_4.py": ("selfdual_4",),
    "verify_selfdual_5.py": ("selfdual_5",),
    "verify_selfdual_6.py": ("selfdual_6",),
    "verify_selfdual_7.py": ("selfdual_7",),
    "verify_sol_15_19.py": ("sol_15", "sol_17", "sol_19"),
    "verify_selfdual_15_29.py": ("selfdual_15", "selfdual_23", "selfdual_24", "selfdual_29"),
    "verify_selfdual_33_47.py": ("selfdual_33", "selfdual_43", "selfdual_47"),
}

# ---------------------------------------------------------------------------------------
# Fixed-point interval arithmetic. A number is an int n meaning n * 2^-P; an interval is a
# pair (lo, hi) of such ints with lo <= hi. Every operation rounds lo down and hi up.
# ---------------------------------------------------------------------------------------

P = 0  # set by configure()
ONE = 0


def configure(bits: int) -> None:
    global P, ONE
    if not 64 <= bits <= 4096:
        raise ValueError("bits out of range")
    P = bits
    ONE = 1 << bits


def cdiv(a: int, b: int) -> int:
    """Ceiling of a / b for b > 0."""
    return -((-a) // b)


def iv_frac(q: Fraction) -> tuple[int, int]:
    n = q.numerator << P
    return (n // q.denominator, cdiv(n, q.denominator))


def iv_int(k: int) -> tuple[int, int]:
    return (k << P, k << P)


def pt(n: int) -> tuple[int, int]:
    return (n, n)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[1], a[1] - b[0])


def neg(a):
    return (-a[1], -a[0])


def mul(a, b):
    a0, a1 = a
    b0, b1 = b
    if a0 >= 0:
        if b0 >= 0:
            lo, hi = a0 * b0, a1 * b1
        elif b1 <= 0:
            lo, hi = a1 * b0, a0 * b1
        else:
            lo, hi = a1 * b0, a1 * b1
    elif a1 <= 0:
        if b0 >= 0:
            lo, hi = a0 * b1, a1 * b0
        elif b1 <= 0:
            lo, hi = a1 * b1, a0 * b0
        else:
            lo, hi = a0 * b1, a0 * b0
    else:
        if b0 >= 0:
            lo, hi = a0 * b1, a1 * b1
        elif b1 <= 0:
            lo, hi = a1 * b0, a0 * b0
        else:
            p1, p2 = a0 * b1, a1 * b0
            lo = p1 if p1 < p2 else p2
            q1, q2 = a0 * b0, a1 * b1
            hi = q1 if q1 > q2 else q2
    return (lo >> P, -((-hi) >> P))


def _conv(xs, ys, k: int):
    """Enclose sum_{i=0..k} xs[i] * ys[k - i] with a single outward rounding."""
    p = P
    slo = 0
    shi = 0
    for i in range(k + 1):
        a0, a1 = xs[i]
        b0, b1 = ys[k - i]
        if a0 >= 0:
            if b0 >= 0:
                slo += a0 * b0
                shi += a1 * b1
            elif b1 <= 0:
                slo += a1 * b0
                shi += a0 * b1
            else:
                slo += a1 * b0
                shi += a1 * b1
        elif a1 <= 0:
            if b0 >= 0:
                slo += a0 * b1
                shi += a1 * b0
            elif b1 <= 0:
                slo += a1 * b1
                shi += a0 * b0
            else:
                slo += a0 * b1
                shi += a0 * b0
        else:
            if b0 >= 0:
                slo += a0 * b1
                shi += a1 * b1
            elif b1 <= 0:
                slo += a1 * b0
                shi += a0 * b0
            else:
                p1 = a0 * b1
                p2 = a1 * b0
                slo += p1 if p1 < p2 else p2
                q1 = a0 * b0
                q2 = a1 * b1
                shi += q1 if q1 > q2 else q2
    return (slo >> p, -((-shi) >> p))


def _self_conv(xs, k: int):
    """Enclose sum_{i=0..k} xs[i] * xs[k - i] using symmetry and a single outward rounding."""
    p = P
    slo = 0
    shi = 0
    for i in range((k + 1) >> 1):
        a0, a1 = xs[i]
        b0, b1 = xs[k - i]
        if a0 >= 0:
            if b0 >= 0:
                slo += a0 * b0
                shi += a1 * b1
            elif b1 <= 0:
                slo += a1 * b0
                shi += a0 * b1
            else:
                slo += a1 * b0
                shi += a1 * b1
        elif a1 <= 0:
            if b0 >= 0:
                slo += a0 * b1
                shi += a1 * b0
            elif b1 <= 0:
                slo += a1 * b1
                shi += a0 * b0
            else:
                slo += a0 * b1
                shi += a0 * b0
        else:
            if b0 >= 0:
                slo += a0 * b1
                shi += a1 * b1
            elif b1 <= 0:
                slo += a1 * b0
                shi += a0 * b0
            else:
                p1 = a0 * b1
                p2 = a1 * b0
                slo += p1 if p1 < p2 else p2
                q1 = a0 * b0
                q2 = a1 * b1
                shi += q1 if q1 > q2 else q2
    slo <<= 1
    shi <<= 1
    if not (k & 1):
        a0, a1 = xs[k >> 1]
        if a0 >= 0:
            slo += a0 * a0
            shi += a1 * a1
        elif a1 <= 0:
            slo += a1 * a1
            shi += a0 * a0
        else:
            m = -a0 if -a0 > a1 else a1
            shi += m * m
    return (slo >> p, -((-shi) >> p))


def _wconv(s, u, k: int, ci: int, ck: int):
    """Enclose sum_{i=1..k} -(ci * i + ck * k) * s[i] * u[k - i] with one outward rounding."""
    p = P
    slo = 0
    shi = 0
    base = ck * k
    for i in range(1, k + 1):
        a0, a1 = s[i]
        b0, b1 = u[k - i]
        if a0 >= 0:
            if b0 >= 0:
                lo, hi = a0 * b0, a1 * b1
            elif b1 <= 0:
                lo, hi = a1 * b0, a0 * b1
            else:
                lo, hi = a1 * b0, a1 * b1
        elif a1 <= 0:
            if b0 >= 0:
                lo, hi = a0 * b1, a1 * b0
            elif b1 <= 0:
                lo, hi = a1 * b1, a0 * b0
            else:
                lo, hi = a0 * b1, a0 * b0
        else:
            if b0 >= 0:
                lo, hi = a0 * b1, a1 * b1
            elif b1 <= 0:
                lo, hi = a1 * b0, a0 * b0
            else:
                p1, p2 = a0 * b1, a1 * b0
                lo = p1 if p1 < p2 else p2
                q1, q2 = a0 * b0, a1 * b1
                hi = q1 if q1 > q2 else q2
        w = ci * i + base
        slo -= w * hi
        shi -= w * lo
    return (slo >> p, -((-shi) >> p))


def sqr(a):
    a0, a1 = a
    if a0 >= 0:
        lo, hi = a0 * a0, a1 * a1
    elif a1 <= 0:
        lo, hi = a1 * a1, a0 * a0
    else:
        lo, hi = 0, max(a0 * a0, a1 * a1)
    return (lo >> P, -((-hi) >> P))


def mul_int(a, k: int):
    if k >= 0:
        return (a[0] * k, a[1] * k)
    return (a[1] * k, a[0] * k)


def dot(xs, ys):
    """sum_i mul(xs[i], ys[i]): each product rounded outward exactly as mul does, then added.

    The same integers as folding add(acc, mul(x, y)) from ZERO, without a call per term. The
    sign cases are split further than in mul, but each case gives the exact minimum and
    maximum of the four endpoint products, as mul does.
    """
    p = P
    lo = 0
    hi = 0
    for (a0, a1), (b0, b1) in zip(xs, ys):
        if a0 >= 0:
            if b0 >= 0:
                pl, ph = a0 * b0, a1 * b1
            elif b1 <= 0:
                pl, ph = a1 * b0, a0 * b1
            else:
                pl, ph = a1 * b0, a1 * b1
        elif a1 <= 0:
            if b1 <= 0:
                pl, ph = a1 * b1, a0 * b0
            elif b0 >= 0:
                pl, ph = a0 * b1, a1 * b0
            else:
                pl, ph = a0 * b1, a0 * b0
        elif b0 >= 0:
            pl, ph = a0 * b1, a1 * b1
        elif b1 <= 0:
            pl, ph = a1 * b0, a0 * b0
        else:
            pl, ph = min(a0 * b1, a1 * b0), max(a0 * b0, a1 * b1)
        lo += pl >> p
        hi -= (-ph) >> p
    return (lo, hi)


def dot_w(xs, ys, ws):
    """sum_i mul_int(mul(xs[i], ys[i]), ws[i]), each term rounded exactly as those do."""
    p = P
    lo = 0
    hi = 0
    for (a0, a1), (b0, b1), w in zip(xs, ys, ws):
        if a0 >= 0:
            if b0 >= 0:
                pl, ph = a0 * b0, a1 * b1
            elif b1 <= 0:
                pl, ph = a1 * b0, a0 * b1
            else:
                pl, ph = a1 * b0, a1 * b1
        elif a1 <= 0:
            if b1 <= 0:
                pl, ph = a1 * b1, a0 * b0
            elif b0 >= 0:
                pl, ph = a0 * b1, a1 * b0
            else:
                pl, ph = a0 * b1, a0 * b0
        elif b0 >= 0:
            pl, ph = a0 * b1, a1 * b1
        elif b1 <= 0:
            pl, ph = a1 * b0, a0 * b0
        else:
            pl, ph = min(a0 * b1, a1 * b0), max(a0 * b0, a1 * b1)
        rl = pl >> p
        rh = -((-ph) >> p)
        if w >= 0:
            lo += rl * w
            hi += rh * w
        else:
            lo += rh * w
            hi += rl * w
    return (lo, hi)


def div_int(a, d: int):
    """a / d for an int d > 0."""
    return (a[0] // d, cdiv(a[1], d))


def recip(b):
    """1 / b for b > 0."""
    if b[0] <= 0:
        raise ArithmeticError("division by an interval that is not positive")
    n = 1 << (2 * P)
    return (n // b[1], cdiv(n, b[0]))


def sqrt_iv(a):
    if a[0] < 0:
        raise ArithmeticError("square root of a negative interval")
    lo = isqrt(a[0] << P)
    t = a[1] << P
    hi = isqrt(t)
    if hi * hi < t:
        hi += 1
    return (lo, hi)


def mag(a) -> int:
    return max(abs(a[0]), abs(a[1]))


def inside_open(a, b) -> bool:
    """a lies in the interior of b."""
    return b[0] < a[0] and a[1] < b[1]


def mid(a) -> int:
    return (a[0] + a[1]) >> 1


ZERO = (0, 0)


def matvec(M, v):
    return [dot(row, v) for row in M]


def matmul(A, B):
    m = len(B)
    cols = [[B[k][j] for k in range(m)] for j in range(len(B[0]))]
    return [[dot(row[:m], col) for col in cols] for row in A]


# ---------------------------------------------------------------------------------------
# The equal-mass planar problem in centre-of-mass coordinates.
# State y = (q1x, q1y, q2x, q2y, p1x, p1y, p2x, p2y); q3 = -q1 - q2, p3 = -p1 - p2.
# Pair differences d = a q1 + c q2: d12 = q2 - q1, d13 = q3 - q1 = -2 q1 - q2,
# d23 = q3 - q2 = -q1 - 2 q2.  p1' = g(d12) + g(d13), p2' = -g(d12) + g(d23),
# g(d) = d |d|^-3.  Jacobian A = [[0, I], [H, 0]] with B(d) = |d|^-3 I - 3 |d|^-5 d d^T,
# H = [[-B12 - 2 B13, B12 - B13], [B12 - B23, -B12 - 2 B23]].
# ---------------------------------------------------------------------------------------

PAIR_AC = ((-1, 1), (-2, -1), (-1, -2))


def lin(a: int, x, c: int, z):
    return add(mul_int(x, a), mul_int(z, c))


def taylor(y0, order: int, var_order: int = -1):
    """Taylor coefficients of the solution through the interval vector y0.

    Returns (coef, H): coef[i][k] is the k-th coefficient of component i (k = 0..order);
    if var_order >= 0, H[k] (k = 0..var_order) are the coefficients of the 4x4 block H of
    the Jacobian along the solution.
    Power series of s^alpha: k s_0 u_k = sum_{i=1..k} ((alpha + 1) i - k) s_i u_{k-i}.
    """
    q = [[y0[i]] for i in range(4)]
    p = [[y0[4 + i]] for i in range(4)]
    pdx = [[], [], []]
    pdy = [[], [], []]
    ps = [[], [], []]
    pu = [[], [], []]
    pgx = [[], [], []]
    pgy = [[], [], []]
    inv_s0 = [ZERO, ZERO, ZERO]
    need = max(order, var_order + 1)
    ext = max(order, var_order)
    for k in range(need):
        for j, (a, c) in enumerate(PAIR_AC):
            dxs, dys = pdx[j], pdy[j]
            dxs.append(lin(a, q[0][k], c, q[2][k]))
            dys.append(lin(a, q[1][k], c, q[3][k]))
            sj, uj = ps[j], pu[j]
            if k == 0:
                s = add(sqr(dxs[0]), sqr(dys[0]))
                if s[0] <= 0:
                    raise ArithmeticError("possible collision")
                sj.append(s)
                inv_s0[j] = recip(s)
                uj.append(recip(mul(s, sqrt_iv(s))))
            else:
                sj.append(add(_self_conv(dxs, k), _self_conv(dys, k)))
                uj.append(div_int(mul(_wconv(sj, uj, k, 1, 2), inv_s0[j]), 2 * k))
            pgx[j].append(_conv(dxs, uj, k))
            pgy[j].append(_conv(dys, uj, k))
        if k < ext:
            f = (
                add(pgx[0][k], pgx[1][k]),
                add(pgy[0][k], pgy[1][k]),
                sub(pgx[2][k], pgx[0][k]),
                sub(pgy[2][k], pgy[0][k]),
            )
            for i in range(4):
                q[i].append(div_int(p[i][k], k + 1))
                p[i].append(div_int(f[i], k + 1))
    coef = [c[: order + 1] for c in q + p]
    if var_order < 0:
        return coef, None
    Bser = []
    for j in range(3):
        s = ps[j]
        u5 = [mul(pu[j][0], inv_s0[j])]
        for k in range(1, var_order + 1):
            u5.append(div_int(mul(_wconv(s, u5, k, 3, 2), inv_s0[j]), 2 * k))
        dx, dy = pdx[j], pdy[j]
        xx = [_self_conv(dx, k) for k in range(var_order + 1)]
        xy = [_conv(dx, dy, k) for k in range(var_order + 1)]
        yy = [_self_conv(dy, k) for k in range(var_order + 1)]
        Bj = []
        for k in range(var_order + 1):
            t1 = _conv(u5, xx, k)
            t2 = _conv(u5, xy, k)
            t3 = _conv(u5, yy, k)
            u3 = pu[j][k]
            Bj.append((sub(u3, mul_int(t1, 3)), neg(mul_int(t2, 3)), sub(u3, mul_int(t3, 3))))
        Bser.append(Bj)
    H = []
    for k in range(var_order + 1):
        b12, b13, b23 = Bser[0][k], Bser[1][k], Bser[2][k]

        def blk(c12, c13, c23):
            out = []
            for e in range(3):
                acc = ZERO
                for cc, bb in ((c12, b12), (c13, b13), (c23, b23)):
                    if cc:
                        acc = add(acc, mul_int(bb[e], cc))
                out.append(acc)
            return ((out[0], out[1]), (out[1], out[2]))

        blocks = ((blk(-1, -2, 0), blk(1, -1, 0)), (blk(1, 0, -1), blk(-1, 0, -2)))
        Hk = [[blocks[r // 2][c // 2][r % 2][c % 2] for c in range(4)] for r in range(4)]
        H.append(Hk)
    return coef, H


def force(y):
    """f(y) on an interval vector."""
    coef, _ = taylor(y, 1)
    return [coef[i][1] for i in range(8)]


def fundamental(H, K: int):
    """Taylor coefficients P_0..P_K of M with M' = A(y(t)) M, M(0) = I,
    A = [[0, I], [H, 0]]: P_{k+1} = (A P)_k / (k + 1)."""
    p = P
    one_iv = (ONE, ONE)
    Q = [[[one_iv if i == c else ZERO for c in range(8)] for i in range(4)]]
    V = [[[one_iv if 4 + i == c else ZERO for c in range(8)] for i in range(4)]]
    for k in range(K):
        kp1 = k + 1
        d = kp1 << p
        Vk = V[k]
        if k == 0:
            Q.append([row[:] for row in Vk])
        else:
            Q.append([[div_int(Vk[i][c], kp1) for c in range(8)] for i in range(4)])
        Vk1 = []
        Hk = H[k]
        Hkm1 = H[k - 1] if k >= 1 else None
        for i in range(4):
            slo = [0] * 8
            shi = [0] * 8
            # j = k uses Q[0] = [I_4, 0]
            Hki = Hk[i]
            for c in range(4):
                a0, a1 = Hki[c]
                slo[c] = a0 << p
                shi[c] = a1 << p
            # j = k - 1 uses Q[1] = [0, I_4]
            if Hkm1 is not None:
                Hkm1i = Hkm1[i]
                for c in range(4):
                    a0, a1 = Hkm1i[c]
                    slo[4 + c] = a0 << p
                    shi[4 + c] = a1 << p
            for j in range(k - 1):
                Hji = H[j][i]
                Qm = Q[k - j]
                for l in range(4):
                    a0, a1 = Hji[l]
                    if not (a0 or a1):
                        continue
                    Qrow = Qm[l]
                    if a0 >= 0:
                        for c in range(8):
                            b0, b1 = Qrow[c]
                            if not (b0 or b1):
                                continue
                            if b0 >= 0:
                                slo[c] += a0 * b0
                                shi[c] += a1 * b1
                            elif b1 <= 0:
                                slo[c] += a1 * b0
                                shi[c] += a0 * b1
                            else:
                                slo[c] += a1 * b0
                                shi[c] += a1 * b1
                    elif a1 <= 0:
                        for c in range(8):
                            b0, b1 = Qrow[c]
                            if not (b0 or b1):
                                continue
                            if b0 >= 0:
                                slo[c] += a0 * b1
                                shi[c] += a1 * b0
                            elif b1 <= 0:
                                slo[c] += a1 * b1
                                shi[c] += a0 * b0
                            else:
                                slo[c] += a0 * b1
                                shi[c] += a0 * b0
                    else:
                        for c in range(8):
                            b0, b1 = Qrow[c]
                            if not (b0 or b1):
                                continue
                            if b0 >= 0:
                                slo[c] += a0 * b1
                                shi[c] += a1 * b1
                            elif b1 <= 0:
                                slo[c] += a1 * b0
                                shi[c] += a0 * b0
                            else:
                                p1 = a0 * b1
                                p2 = a1 * b0
                                slo[c] += p1 if p1 < p2 else p2
                                q1 = a0 * b0
                                q2 = a1 * b1
                                shi[c] += q1 if q1 > q2 else q2
            Vk1.append([(slo[c] // d, -((-shi[c]) // d)) for c in range(8)])
        V.append(Vk1)
    return [Q[k] + V[k] for k in range(K + 1)]


def mul_frac(a, q: Fraction):
    """a * q for an exact rational q >= 0."""
    n, d = q.numerator, q.denominator
    return ((a[0] * n) // d, cdiv(a[1] * n, d))


def poly_eval(coefs, h):
    acc = coefs[-1]
    for c in reversed(coefs[:-1]):
        acc = add(mul(acc, h), c)
    return acc


def min_sq_dist(y) -> int:
    best = None
    for a, c in PAIR_AC:
        dx = lin(a, y[0], c, y[2])
        dy = lin(a, y[1], c, y[3])
        s = add(sqr(dx), sqr(dy))
        best = s[0] if best is None else min(best, s[0])
    return best


def enclose(X, t):
    """A box W with X + t f(W) inside int(W), t an interval of times containing 0, or None."""
    try:
        fx = force(X)
    except ArithmeticError:
        return None
    W = [add(X[i], mul(t, fx[i])) for i in range(8)]
    W = [(w[0] - (w[1] - w[0]) - 1, w[1] + (w[1] - w[0]) + 1) for w in W]
    for _ in range(8):
        try:
            fw = force(W)
        except ArithmeticError:
            return None
        Wn = [add(X[i], mul(t, fw[i])) for i in range(8)]
        if all(inside_open(Wn[i], W[i]) for i in range(8)):
            # Wn is again an enclosure; refine twice.
            for _ in range(2):
                try:
                    fw = force(Wn)
                except ArithmeticError:
                    return Wn
                Wn = [add(X[i], mul(t, fw[i])) for i in range(8)]
            return Wn
        W = [
            (min(W[i][0], Wn[i][0]) - (Wn[i][1] - Wn[i][0]) - 1, max(W[i][1], Wn[i][1]) + (Wn[i][1] - Wn[i][0]) + 1)
            for i in range(8)
        ]
    return None


# ---------------------------------------------------------------------------------------
# Orthonormal basis and a rigorous inverse of a nearly orthogonal dyadic matrix.
# ---------------------------------------------------------------------------------------


def orthonormal(cols: list[list[int]]) -> list[list[int]]:
    """Gram-Schmidt (two passes) on fixed-point column vectors; an approximation only."""
    out: list[list[int]] = []
    for v in cols:
        w = list(v)
        for _ in range(2):
            for e in out:
                d = sum(a * b for a, b in zip(w, e)) >> P
                w = [a - ((d * b) >> P) for a, b in zip(w, e)]
        nn = sum(a * a for a in w)
        if nn == 0:
            raise ArithmeticError("degenerate basis")
        norm = isqrt(nn)
        out.append([(a << P) // norm for a in w])
    return out


def inverse_bound(Bm: list[list[int]]):
    """Interval matrix containing B^-1 for a dyadic B (rows) with ||I - B^T B|| < 1/2:
    B^-1 = (I - E)^-1 B^T, E = I - B^T B, and (I - E)^-1 = I + D with every entry of D
    bounded by eta = ||E|| / (1 - ||E||) (infinity norms)."""
    n = len(Bm)
    norm2 = 0
    for i in range(n):
        row = 0
        for j in range(n):
            s = sum(Bm[k][i] * Bm[k][j] for k in range(n))
            row += abs((1 << (2 * P) if i == j else 0) - s)
        norm2 = max(norm2, row)
    enorm = cdiv(norm2, 1 << P)
    if 2 * enorm >= ONE:
        raise ArithmeticError("basis not close to orthogonal")
    eta = cdiv(enorm << P, ONE - enorm)
    out = []
    for i in range(n):
        row = []
        for j in range(n):
            colsum = sum(abs(Bm[j][k]) for k in range(n))
            extra = cdiv(eta * colsum, ONE)
            row.append((Bm[j][i] - extra, Bm[j][i] + extra))
        out.append(row)
    return out


# ---------------------------------------------------------------------------------------
# One orbit.
# ---------------------------------------------------------------------------------------


class Fail(Exception):
    pass


def _hull_state(xh, C, Bm, R, U0):
    X = []
    for i in range(8):
        v = pt(xh[i])
        for j in range(2):
            v = add(v, mul(pt(C[i][j]), U0))
        for j in range(8):
            v = add(v, mul(pt(Bm[i][j]), R[j]))
        X.append(v)
    return X


def certify(orb: dict) -> dict:
    configure(int(orb["bits"]))
    N = int(orb["order"])
    K = int(orb["var_order"])
    tol = int(orb["step_tol_bits"])
    if not (4 <= N <= 200 and 1 <= K <= 40 and 8 <= tol <= 4 * P):
        raise Fail("parameters out of range")
    x0 = Fraction(orb["x"])
    y0 = Fraction(orb["y"])
    T0 = Fraction(orb["T"])
    rho = Fraction(1, 2 ** int(orb["radius_exp"]))
    rho_t = Fraction(1, 2 ** int(orb["radius_T_exp"]))
    test = orb.get("test", "brake")
    if test == "brake":
        comps = [int(c) for c in orb["components"]]
        if len(set(comps)) != 3 or not all(0 <= c < 4 for c in comps):
            raise Fail("components must be three distinct indices among 0..3 (v1x, v1y, v2x, v2y)")
        tau0 = T0 * Fraction(1, 2)
    elif test in ("syzygy", "isosceles", "isosceles_12"):
        if "components" in orb:
            raise Fail("components belong to the brake test only")
        tau0 = T0 * Fraction(1, 4)
    else:
        raise Fail("test must be brake, syzygy, isosceles or isosceles_12")
    if int(orb["radius_exp"]) < 2 or int(orb["radius_T_exp"]) < 2:
        raise Fail("radii must be at most 1/4")
    if not (tau0 > rho_t > 0 and rho > 0):
        raise Fail("bad period or radius")

    # Initial state, affine in u = (x, y), centre-of-mass frame (G = (x, y)/3):
    # q1 = (2x/3, 2y/3), q2 = (-1/2 - x/3, -y/3), all velocities zero.
    Cex = [[Fraction(2, 3), Fraction(0)], [Fraction(0), Fraction(2, 3)], [Fraction(-1, 3), Fraction(0)],
           [Fraction(0), Fraction(-1, 3)]] + [[Fraction(0), Fraction(0)] for _ in range(4)]
    q0 = [Cex[i][0] * x0 + Cex[i][1] * y0 for i in range(8)]
    q0[2] += Fraction(-1, 2)
    xc = [iv_frac(v) for v in q0]
    xh = [mid(v) for v in xc]
    C = [[mid(iv_frac(c)) for c in row] for row in Cex]
    rho_iv = iv_frac(rho)
    U0 = (-rho_iv[1], rho_iv[1])
    Bm = [[ONE if i == j else 0 for j in range(8)] for i in range(8)]
    R = []
    for i in range(8):
        e = sub(xc[i], pt(xh[i]))
        for j in range(2):
            e = add(e, mul(sub(iv_frac(Cex[i][j]), pt(C[i][j])), U0))
        R.append(e)

    # Not constant: the initial acceleration is nonzero on the whole box.
    a0 = force(_hull_state(xh, C, Bm, R, U0))
    if all(a0[i][0] <= 0 <= a0[i][1] for i in range(4, 8)):
        raise Fail("cannot exclude zero initial acceleration")

    t_done = Fraction(0)
    steps = 0
    min_s = None
    while t_done < tau0:
        X = _hull_state(xh, C, Bm, R, U0)
        pser, _ = taylor([pt(v) for v in xh], N)
        lastmag = max(mag(pser[i][N]) for i in range(8))
        prevmag = max(mag(pser[i][N - 1]) for i in range(8))
        e = 0
        while lastmag.bit_length() - P - e * N > -tol or prevmag.bit_length() - P - e * (N - 1) > -tol:
            e += 1
            if e > 80:
                raise Fail("step size underflow")
        h_frac = Fraction(1, 2**e)
        if e > 0:
            limN = P - tol + (e + 2) * N
            limN1 = P - tol + (e + 2) * (N - 1)
            for m_num in (7, 6, 5):
                if (lastmag == 0 or (lastmag * (m_num**N) - 1).bit_length() <= limN) and (
                    prevmag == 0 or (prevmag * (m_num ** (N - 1)) - 1).bit_length() <= limN1
                ):
                    h_frac = Fraction(m_num, 1 << (e + 2))
                    break
        while True:
            last = h_frac >= tau0 - t_done
            if last:
                h_frac = tau0 - t_done
            h = iv_frac(h_frac)
            W = enclose(X, (0, h[1]))
            if W is not None:
                # Weighted norm: D = diag(lam I, I) on (q, p) with lam = 2^-m close to
                # |H|^-1/2; ||D^-1 A D|| <= aD = max(2^m, 2^-m |H|).
                _, H0 = taylor(W, 0, 0)
                hn = ONE
                for i in range(4):
                    hn = max(hn, sum(mag(H0[0][i][j]) for j in range(4)))
                m = max(0, ((hn >> P).bit_length() + 1) // 2)
                aD = max(ONE << m, cdiv(hn, 1 << m))
                ah = cdiv(aD * h[1], ONE)
                if 4 * ah < ONE:
                    break
            h_frac = h_frac * Fraction(1, 2)
            if h_frac < Fraction(1, 2**90):
                raise Fail("no a priori enclosure")
        ms = min_sq_dist(W)
        if ms <= 0:
            raise Fail("collision not excluded")
        min_s = ms if min_s is None else min(min_s, ms)
        # Point map: Taylor polynomial at the centre plus the Lagrange remainder on W.
        wser, H_w = taylor(W, N + 1, K + 1)
        hN1 = h_frac ** (N + 1)
        Phi = [add(poly_eval(pser[i][: N + 1], h), mul_frac(wser[i][N + 1], hN1)) for i in range(8)]
        # Derivative of the step map on the hull X.
        _, H_x = taylor(X, 0, K)
        Px = fundamental(H_x, K)
        Pw = fundamental(H_w, K + 1)[K + 1]
        # ||D^-1 (M(t) - I) D|| <= exp(aD h) - 1 <= aD h / (1 - aD h) <= eb, so
        # |(M - I)_ij| <= eb D_i / D_j: eb on the diagonal blocks, eb 2^-m in the (q, p)
        # block and eb 2^m in the (p, q) block.
        eb = cdiv(ah << P, ONE - ah)

        def mb_entry(i, j):
            b = eb
            if i < 4 <= j:
                b = cdiv(eb, 1 << m)
            elif j < 4 <= i:
                b = eb << m
            return (ONE - b, ONE + b) if i == j else (-b, b)

        Mb = [[mb_entry(i, j) for j in range(8)] for i in range(8)]
        remJ = matmul(Pw, Mb)
        hK1 = h_frac ** (K + 1)
        J = [
            [add(poly_eval([Px[k][i][j] for k in range(K + 1)], h), mul_frac(remJ[i][j], hK1)) for j in range(8)]
            for i in range(8)
        ]
        Jm = [[mid(J[i][j]) for j in range(8)] for i in range(8)]
        dJ = [[sub(J[i][j], pt(Jm[i][j])) for j in range(8)] for i in range(8)]
        xh_new = [mid(v) for v in Phi]
        delta = [sub(Phi[i], pt(xh_new[i])) for i in range(8)]
        # C' = floor(Jm C); (Jm C - C')(u - u0) has entries below 2 rho ulp < 1 ulp.
        C_new = [[sum(Jm[i][k] * C[k][j] for k in range(8)) >> P for j in range(2)] for i in range(8)]
        JB = [[sum(Jm[i][k] * Bm[k][j] for k in range(8)) for j in range(8)] for i in range(8)]
        JBr = [[(v >> P, -((-v) >> P)) for v in row] for row in JB]
        cols = [[JB[i][j] >> P for i in range(8)] for j in range(8)]
        order_cols = sorted(range(8), key=lambda j: -(sum(abs(v) for v in cols[j]) * max(mag(R[j]), 1)))
        Qc = orthonormal([cols[j] for j in order_cols])
        B_new = [[Qc[j][i] for j in range(8)] for i in range(8)]
        Binv = inverse_bound(B_new)
        CU = [add(mul(pt(C[i][0]), U0), mul(pt(C[i][1]), U0)) for i in range(8)]
        BR = matvec([[pt(v) for v in row] for row in Bm], R)
        rest = matvec(dJ, [add(CU[i], BR[i]) for i in range(8)])
        rest = [add(add(rest[i], delta[i]), (-1, 1)) for i in range(8)]
        R = [add(a, b) for a, b in zip(matvec(matmul(Binv, JBr), R), matvec(Binv, rest))]
        xh, C, Bm = xh_new, C_new, B_new
        t_done += h_frac
        steps += 1
        if last:
            break
    if t_done != tau0:
        raise Fail("did not reach tau0")

    # Times tau in [tau0 - rho_t, tau0 + rho_t]: velocity(tau) = velocity(tau0) + (tau - tau0) a,
    # a in the hull of the accelerations on W.
    X = _hull_state(xh, C, Bm, R, U0)
    rt = iv_frac(rho_t)
    tt = (-rt[1], rt[1])
    W = enclose(X, tt)
    if W is None:
        raise Fail("no enclosure near tau0")
    ms = min_sq_dist(W)
    if ms <= 0:
        raise Fail("collision not excluded near tau0")
    min_s = min(min_s, ms)
    if test == "brake":
        Cf, Fbox = _brake_system(comps, W, xh, C, Bm, R, tt)
    else:
        Cf, Fbox = _symmetry_system(test, W, xh, C, Bm, R, tt)
    inv = _inv3(Cf)
    if inv is None:
        raise Fail("singular derivative")
    Q = [[Fraction(round(v * ONE), ONE) for v in row] for row in inv]
    if _det3(Q) == 0:
        raise Fail("Q singular")
    rw = [rho, rho, rho_t]
    worst = Fraction(0)
    for i in range(3):
        lo = Fraction(0)
        hi = Fraction(0)
        for k in range(3):
            c = -Q[i][k]
            a, b = Fbox[k]
            lo += min(c * a, c * b)
            hi += max(c * a, c * b)
        for j in range(3):
            m = abs((1 if i == j else 0) - sum(Q[i][k] * Cf[k][j] for k in range(3))) * rw[j]
            lo -= m
            hi += m
        ratio = max(-lo, hi) * Fraction(rw[i].denominator, rw[i].numerator)
        if not (-rw[i] < lo and hi < rw[i]):
            raise Fail(f"Brouwer inclusion fails in coordinate {i} (ratio {_dec(ratio, False)})")
        worst = max(worst, ratio)
    return {"steps": steps, "min_sq_dist": Fraction(min_s, ONE), "inclusion_ratio": worst}


def _brake_system(comps, W, xh, C, Bm, R, tt):
    """F = the three chosen velocity components at time tau, as F0 + Cf (w - w0) + E."""
    accel = force(W)
    # Angular momentum L = (q1 - q3) x v1 + (q2 - q3) x v2 (q3 = -q1 - q2); the coefficient
    # of the free component: v1x: -(q1y - q3y), v1y: q1x - q3x, v2x: -(q2y - q3y), v2y: q2x - q3x.
    free = ({0, 1, 2, 3} - set(comps)).pop()
    q3x = neg(add(W[0], W[2]))
    q3y = neg(add(W[1], W[3]))
    coeff = {0: sub(W[1], q3y), 1: sub(W[0], q3x), 2: sub(W[3], q3y), 3: sub(W[2], q3x)}[free]
    if coeff[0] <= 0 <= coeff[1]:
        raise Fail("nondegeneracy not shown")
    sel = [4 + c for c in comps]
    a_mid = [mid(accel[i]) for i in sel]
    Cf = [[Fraction(C[i][0], ONE), Fraction(C[i][1], ONE), Fraction(am, ONE)] for i, am in zip(sel, a_mid)]
    Fbox = []
    for r, i in enumerate(sel):
        v = pt(xh[i])
        for j in range(8):
            v = add(v, mul(pt(Bm[i][j]), R[j]))
        v = add(v, mul(tt, sub(accel[i], pt(a_mid[r]))))
        Fbox.append((Fraction(v[0], ONE), Fraction(v[1], ONE)))
    return Cf, Fbox


def _sym_values(test, Z):
    """G(Z) and its gradient (rows of length 8) on an interval state Z.

    syzygy: G = (q1 x q2, v1 . d, v2 . d), d = q1 - q2. G = 0 means the bodies are collinear
    and every velocity is perpendicular to their line.
    isosceles: G = (q1 . (q1 + 2 q2), v1 . q1, q1 x (v1 + 2 v2)). With q1 != 0, G = 0 means
    q3 is the mirror image of q2 in the line through q1, v1 is perpendicular to that line,
    and v2, v3 are mirror images up to sign (-R v2 = v3).
    isosceles_12: G = (|q1|^2 - |q2|^2, (v1 + v2) . (q1 + q2), (q1 + q2) x (v1 - v2)).
    With q3 = -(q1 + q2) != 0, G = 0 means q2 is the mirror image of q1 in the line through
    q3, v3 is perpendicular to that line, and v1, v2 are mirror images up to sign (-S v1 = v2).
    """
    q1x, q1y, q2x, q2y, v1x, v1y, v2x, v2y = Z
    z = ZERO
    if test == "syzygy":
        dx, dy = sub(q1x, q2x), sub(q1y, q2y)
        g = [sub(mul(q1x, q2y), mul(q1y, q2x)), add(mul(v1x, dx), mul(v1y, dy)), add(mul(v2x, dx), mul(v2y, dy))]
        dg = [
            [q2y, neg(q2x), neg(q1y), q1x, z, z, z, z],
            [v1x, v1y, neg(v1x), neg(v1y), dx, dy, z, z],
            [v2x, v2y, neg(v2x), neg(v2y), z, z, dx, dy],
        ]
    elif test == "isosceles":
        wx = add(v1x, mul_int(v2x, 2))
        wy = add(v1y, mul_int(v2y, 2))
        g = [
            add(mul(q1x, add(q1x, mul_int(q2x, 2))), mul(q1y, add(q1y, mul_int(q2y, 2)))),
            add(mul(v1x, q1x), mul(v1y, q1y)),
            sub(mul(q1x, wy), mul(q1y, wx)),
        ]
        dg = [
            [mul_int(add(q1x, q2x), 2), mul_int(add(q1y, q2y), 2), mul_int(q1x, 2), mul_int(q1y, 2), z, z, z, z],
            [v1x, v1y, z, z, q1x, q1y, z, z],
            [wy, neg(wx), z, z, neg(q1y), q1x, mul_int(neg(q1y), 2), mul_int(q1x, 2)],
        ]
    else:
        sx, sy = add(q1x, q2x), add(q1y, q2y)
        wx, wy = add(v1x, v2x), add(v1y, v2y)
        ux, uy = sub(v1x, v2x), sub(v1y, v2y)
        g = [
            sub(add(sqr(q1x), sqr(q1y)), add(sqr(q2x), sqr(q2y))),
            add(mul(wx, sx), mul(wy, sy)),
            sub(mul(sx, uy), mul(sy, ux)),
        ]
        dg = [
            [mul_int(q1x, 2), mul_int(q1y, 2), mul_int(neg(q2x), 2), mul_int(neg(q2y), 2), z, z, z, z],
            [wx, wy, wx, wy, sx, sy, sx, sy],
            [uy, neg(ux), uy, neg(ux), neg(sy), sx, sy, neg(sx)],
        ]
    return g, dg


def _symmetry_system(test, W, xh, C, Bm, R, tt):
    """F(w) = G(state at time tau) as F0 + Cf (w - w0) + E, by the mean value theorem on W.

    The state at tau is X(tau, u) = xh + C (u - u0) + B r + (tau - tau0) phi with r in R and
    phi in f(W) (componentwise mean value theorem in time; the solution stays in W for
    |tau - tau0| <= rho_t). Every such state lies in W; Wx, the box hull of W and xh, is
    convex, so G(X) - G(xh) = DG(xi) (X - xh) with xi in Wx, row by row. Split
    DG(Wx) = DGm + (DG(Wx) - DGm), DGm dyadic: then
    F(w) in G(xh) + DGm C (u - u0) + DGm phim (tau - tau0) + DGm B R + DGm (phi - phim) tt
    + (DG(Wx) - DGm) (Wx - xh).
    """
    if test == "isosceles":
        s1 = add(sqr(W[0]), sqr(W[1]))
        if s1[0] <= 0:
            raise Fail("nondegeneracy not shown (q1 may vanish)")
    elif test == "isosceles_12":
        s3 = add(sqr(add(W[0], W[2])), sqr(add(W[1], W[3])))
        if s3[0] <= 0:
            raise Fail("nondegeneracy not shown (q3 may vanish)")
    phi = force(W)
    phim = [mid(v) for v in phi]
    g0, _ = _sym_values(test, [pt(v) for v in xh])
    Wx = [(min(W[k][0], xh[k]), max(W[k][1], xh[k])) for k in range(8)]
    _, dgw = _sym_values(test, Wx)
    BR = [ZERO] * 8
    for k in range(8):
        acc = ZERO
        for j in range(8):
            acc = add(acc, mul(pt(Bm[k][j]), R[j]))
        BR[k] = acc
    Cf = []
    Fbox = []
    for r in range(3):
        dgm = [mid(dgw[r][k]) for k in range(8)]
        Cf.append([
            Fraction(sum(dgm[k] * C[k][0] for k in range(8)), ONE * ONE),
            Fraction(sum(dgm[k] * C[k][1] for k in range(8)), ONE * ONE),
            Fraction(sum(dgm[k] * phim[k] for k in range(8)), ONE * ONE),
        ])
        v = g0[r]
        for k in range(8):
            v = add(v, mul(pt(dgm[k]), BR[k]))
            v = add(v, mul(pt(dgm[k]), mul(tt, sub(phi[k], pt(phim[k])))))
            v = add(v, mul(sub(dgw[r][k], pt(dgm[k])), sub(Wx[k], pt(xh[k]))))
        Fbox.append((Fraction(v[0], ONE), Fraction(v[1], ONE)))
    return Cf, Fbox


def _det3(m):
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


def _inv3(m):
    d = _det3(m)
    if d == 0:
        return None
    dinv = Fraction(d.denominator, d.numerator)
    out = [[Fraction(0)] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            a = [[m[r][s] for s in range(3) if s != j] for r in range(3) if r != i]
            out[j][i] = (1 if (i + j) % 2 == 0 else -1) * (a[0][0] * a[1][1] - a[0][1] * a[1][0]) * dinv
    return out


def _pow10(e: int) -> Fraction:
    if e >= 0:
        return Fraction(10**e)
    ne = 0 - e
    return Fraction(1, 10**ne)


def _dec(q: Fraction, up: bool) -> str:
    """q > 0 to four significant digits, rounded down (or up), without floating point."""
    if q <= 0:
        return "0"
    e = 0
    while q * _pow10(e) < 1000:
        e += 1
    while q * _pow10(e) >= 10000:
        e -= 1
    v = q * _pow10(e)
    n = v.numerator // v.denominator
    if up and n * v.denominator != v.numerator:
        n += 1
    return f"{n}e{-e}"


def _no_float(s: str):
    raise ValueError(f"float literal {s} in input")


def _run_one(orb) -> tuple[str, bool, str]:
    name = orb.get("name", "?") if isinstance(orb, dict) else "?"
    try:
        res = certify(orb)
        claimed = orb.get("min_sq_dist_at_least")
        if claimed is not None and Fraction(claimed) > res["min_sq_dist"]:
            raise Fail(f"claimed distance bound {claimed} not re-derived")
    except (Fail, ArithmeticError, KeyError, ValueError, TypeError, ZeroDivisionError, AttributeError) as exc:
        return name, False, f"{name}: FAIL ({exc})"
    return name, True, (
        f"{name}: certified in {res['steps']} steps; squared pair distances >= "
        f"{_dec(res['min_sq_dist'], False)}; inclusion ratio <= {_dec(res['inclusion_ratio'], True)}"
    )


def _part(orbits: list, script: str) -> list:
    """The recorded orbits that a run with no arguments under the name `script` checks."""
    if script not in PARTS:
        raise ValueError(f"{script} is not a part script")
    names = [o.get("name") if isinstance(o, dict) else None for o in orbits]
    assigned = [n for part in PARTS.values() for n in part]
    if len(set(names)) != len(names) or sorted(assigned) != sorted(names):
        raise ValueError("PARTS does not split the recorded orbits exactly")
    here = Path(__file__).parent
    missing = [s for s in PARTS if not here.joinpath(s).is_file()]
    if missing:
        raise ValueError(f"part scripts missing: {', '.join(missing)}")
    return [o for o in orbits if o["name"] in PARTS[script]]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    only = args[1] if len(args) > 1 else None
    try:
        data = json.loads(path.read_text(), parse_float=_no_float)
    except (OSError, ValueError) as exc:
        print(f"verify.py: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    orbits = data.get("orbits") if isinstance(data, dict) else None
    if not isinstance(orbits, list) or not orbits:
        print("verify.py: no orbits", file=sys.stderr)
        return 1
    if args:
        todo = [o for o in orbits if not only or (isinstance(o, dict) and o.get("name") == only)]
    else:
        try:
            todo = _part(orbits, Path(__file__).name)
        except ValueError as exc:
            print(f"verify.py: {exc}", file=sys.stderr)
            return 1
    if not todo:
        print("verify.py: no such orbit", file=sys.stderr)
        return 1
    workers = min(len(todo), os.cpu_count() or 1) if args else 1
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_run_one, todo))
    else:
        results = [_run_one(o) for o in todo]
    for _, _, line in results:
        print(line)
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
