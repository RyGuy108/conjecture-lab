"""Reviewer's own checks for problems/geometric_median_uniqueness (PROOF.md at commit 8015eaca).

Imports nothing from problems/. Part A is exact (int / Fraction). Part B solves the rule of PROOF.md (2) in 60-digit
arithmetic (mpmath) and tests the axioms on random and degenerate profiles. Wrong variants are put in on purpose and must
be noticed. Prints the number of checks; exit code 1 on any failure.

    python geometric_median_uniqueness_fable_own.py            # all checks
    python geometric_median_uniqueness_fable_own.py --records DIR   # also write own records for verify.py into DIR

The number eps used for the rule is eps_n = 1/(16 n Khat_n), Khat_n = 4 n^2 (n-1) + 5 n. The reviewer derived by hand that
|B_i(p)| <= Khat_n s_jk on the unit balls (so Khat_n is an admissible K in (3)); section A1 tests this bound exactly.
"""

from __future__ import annotations

import itertools
import json
import math
import random
import sys
import time
from fractions import Fraction as Fr
from pathlib import Path

from mpmath import mp, mpf

mp.dps = 60
CHECKS = 0
FAILS: list[str] = []
NOTES: list[str] = []


def check(cond: bool, what: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILS.append(what)
        print("FAIL:", what)


def noticed(test_passed: bool, what: str) -> None:
    """A deliberately wrong variant: the test has to report a failure (test_passed False)."""
    global CHECKS
    CHECKS += 1
    if test_passed:
        FAILS.append("wrong variant NOT noticed: " + what)
        print("FAIL: wrong variant NOT noticed:", what)


# ----------------------------------------------------------------------------------------------------------------------
# generic arithmetic: dual numbers for exact / high-precision first derivatives
# ----------------------------------------------------------------------------------------------------------------------
class Dual:
    __slots__ = ("v", "d")

    def __init__(self, v, d=0):
        self.v = v
        self.d = d

    def __add__(self, o):
        if isinstance(o, Dual):
            return Dual(self.v + o.v, self.d + o.d)
        return Dual(self.v + o, self.d)

    __radd__ = __add__

    def __neg__(self):
        return Dual(-self.v, -self.d)

    def __sub__(self, o):
        if isinstance(o, Dual):
            return Dual(self.v - o.v, self.d - o.d)
        return Dual(self.v - o, self.d)

    def __rsub__(self, o):
        return Dual(o - self.v, -self.d)

    def __mul__(self, o):
        if isinstance(o, Dual):
            return Dual(self.v * o.v, self.v * o.d + self.d * o.v)
        return Dual(self.v * o, self.d * o)

    __rmul__ = __mul__

    def __truediv__(self, o):
        if isinstance(o, Dual):
            return Dual(self.v / o.v, (self.d * o.v - self.v * o.d) / (o.v * o.v))
        return Dual(self.v / o, self.d / o)


def sqrt_any(x):
    if isinstance(x, Dual):
        s = sqrt_any(x.v)
        return Dual(s, x.d / (2 * s))
    if isinstance(x, float):
        return math.sqrt(x)
    return mp.sqrt(x)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def norm(a):
    return sqrt_any(dot(a, a))


# ----------------------------------------------------------------------------------------------------------------------
# the objects of PROOF.md section 1, straight from the definitions
# ----------------------------------------------------------------------------------------------------------------------
def field_G(p, chi_power=2):
    """G(p) = chi * sum_i a_i p_i, chi = prod_{j<k} s_jk^chi_power (2 in the proof), a_i = sum_j (p_i.p_j)^2."""
    n = len(p)
    g = [[dot(p[i], p[j]) for j in range(n)] for i in range(n)]
    chi = 1
    if chi_power:
        for j in range(n):
            for k in range(j + 1, n):
                s = g[j][j] * g[k][k] - g[j][k] * g[j][k]
                chi = chi * (s * s if chi_power == 2 else s)
    a = [sum(g[i][j] * g[i][j] for j in range(n)) for i in range(n)]
    return [chi * sum(a[i] * p[i][c] for i in range(n)) for c in range(len(p[0]))]


def field_F(p, eps, chi_power=2):
    G = field_G(p, chi_power)
    return [sum(q[c] for q in p) + eps * G[c] for c in range(len(p[0]))]


def jac_G(p, i, chi_power=2):
    """B_i = dG/dp_i as a d x d matrix (rows = components of G), by dual numbers; exact for Fractions."""
    d = len(p[0])
    cols = []
    for c in range(d):
        q = [[Dual(x, 0) for x in row] for row in p]
        q[i][c] = Dual(p[i][c], 1)
        cols.append([t.d for t in field_G(q, chi_power)])
    return [[cols[c][r] for c in range(d)] for r in range(d)]


def khat(n: int) -> int:
    return 4 * n * n * (n - 1) + 5 * n


def eps_valid(n: int) -> Fr:
    return Fr(1, 16 * n * khat(n))


# small matrix helpers (lists of rows), generic numbers
def mat_mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def mat_add(A, B, f=1):
    return [[A[i][j] + f * B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mat_T(A):
    return [list(r) for r in zip(*A, strict=True)]


def ident(d, one=1):
    return [[one if i == j else 0 * one for j in range(d)] for i in range(d)]


def det(A):
    d = len(A)
    if d == 1:
        return A[0][0]
    if d == 2:
        return A[0][0] * A[1][1] - A[0][1] * A[1][0]
    return sum((-1) ** c * A[0][c] * det([r[:c] + r[c + 1 :] for r in A[1:]]) for c in range(d))


def inverse(A):
    d = len(A)
    D = det(A)
    cof = [
        [(-1) ** (i + j) * det([r[:j] + r[j + 1 :] for k, r in enumerate(A) if k != i]) if d > 1 else 1 for j in range(d)]
        for i in range(d)
    ]
    return [[cof[j][i] / D for j in range(d)] for i in range(d)]


def solve_lin(A, b):
    Ai = inverse(A)
    return [sum(Ai[i][j] * b[j] for j in range(len(b))) for i in range(len(b))]


def is_psd_exact(S) -> bool:
    """All principal minors >= 0 (symmetric matrix of Fractions)."""
    d = len(S)
    for k in range(1, d + 1):
        for idx in itertools.combinations(range(d), k):
            if det([[S[i][j] for j in idx] for i in idx]) < 0:
                return False
    return True


def sym(A):
    return [[(A[i][j] + A[j][i]) / 2 for j in range(len(A))] for i in range(len(A))]


# ----------------------------------------------------------------------------------------------------------------------
# Part A: exact
# ----------------------------------------------------------------------------------------------------------------------
def rational_ball_point(rng, d, grid=16):
    while True:
        v = [Fr(rng.randint(-grid, grid), grid) for _ in range(d)]
        if dot(v, v) <= 1:
            return v


def rational_sphere_point(rng, d):
    """A rational point of the unit sphere (inverse stereographic projection)."""
    t = [Fr(rng.randint(-6, 6), rng.randint(1, 4)) for _ in range(d - 1)]
    q = dot(t, t)
    return [2 * x / (1 + q) for x in t] + [(q - 1) / (1 + q)]


def sample_p(rng, n, d, kind):
    p = [rational_ball_point(rng, d) if rng.random() < 0.6 else rational_sphere_point(rng, d) for _ in range(n)]
    j, k = rng.sample(range(n), 2)
    if kind == "zero":
        p[rng.randrange(n)] = [Fr(0)] * d
    if kind in ("parallel", "near"):
        while dot(p[j], p[j]) == 0:
            p[j] = rational_sphere_point(rng, d)
        c = rng.choice([Fr(1), Fr(-1), Fr(1, 2), Fr(-1, 3)])
        p[k] = [c * x for x in p[j]]
        if kind == "near":
            tiny = Fr(1, 10 ** rng.randint(3, 12))
            q = [x + tiny * rng.randint(-3, 3) for x in p[k]]
            q[rng.randrange(d)] += tiny
            if dot(q, q) > 1:  # pull back into the ball
                q = [x * Fr(99, 100) for x in q]
            if dot(q, q) <= 1:
                p[k] = q
    return p, (j, k)


def part_A1_bound_3(rng):
    """(3): |B_i| <= K s_jk with K = Khat_n, for all i and all pairs, exact (Frobenius norm, which is >= the operator norm)."""
    worst = 0.0
    count = 0
    for n, d, reps in ((3, 2, 40), (4, 2, 30), (5, 2, 30), (5, 3, 14), (6, 2, 10), (4, 3, 14)):
        K = khat(n)
        for r in range(reps):
            kind = ("plain", "zero", "parallel", "near", "near")[r % 5]
            p, _ = sample_p(rng, n, d, kind)
            assert all(dot(q, q) <= 1 for q in p)
            g = [[dot(p[i], p[j]) for j in range(n)] for i in range(n)]
            s_all = [g[j][j] * g[k][k] - g[j][k] ** 2 for j in range(n) for k in range(j + 1, n)]
            smin = min(s_all)
            check(smin >= 0 and max(s_all) <= 1, "0 <= s_jk <= 1 on the unit balls")
            for i in range(n):
                B = jac_G(p, i)
                frob2 = sum(x * x for row in B for x in row)
                check(frob2 <= K * K * smin * smin, f"(3) with K = Khat, n={n} d={d} kind={kind}")
                if smin == 0:
                    check(frob2 == 0, "B_i = 0 when two of the p are linearly dependent")
                else:
                    worst = max(worst, math.sqrt(float(frob2)) / float(smin))
                count += 1
    NOTES.append(f"A1: largest |B_i|_Frobenius / min s_jk seen on {count} exact matrices: {worst:.3f} (bound used: Khat_n >= 87)")
    # the same ratio for unit vectors in floating point, n = 5, d = 2 (information only; it has to stay below Khat_5 = 425)
    top = 0.0
    for _ in range(1500):
        ang = [rng.uniform(0, 2 * math.pi) for _ in range(5)]
        p = [[math.cos(a), math.sin(a)] for a in ang]
        smin = min(math.sin(a - b) ** 2 for a, b in itertools.combinations(ang, 2))
        if smin < 1e-9:
            continue
        for i in range(5):
            B = jac_G(p, i)
            top = max(top, math.sqrt(sum(x * x for row in B for x in row)) / smin)
    check(top < khat(5), "(3) for 1500 random sets of five unit vectors in the plane, floating point")
    # an orthonormal frame, n = d = 5: all s_jk = 1 and |B_1 p_1|^2 = 1465, so every admissible K for (5, 5) is at least 38.27
    frame = [[int(i == j) for j in range(5)] for i in range(5)]
    B = jac_G(frame, 0)
    check(sum(B[r][0] ** 2 for r in range(5)) == 1465 and 1465 <= khat(5) ** 2, "orthonormal frame, n = d = 5: |B_1 p_1|^2 = 1465")
    NOTES.append(f"A1: largest ratio for five unit vectors in the plane (float): {top:.3f}; Khat_5 = {khat(5)}")
    # wrong variant: chi with first powers s_jk instead of squares. Then B_i is of the order sqrt(s_jk), and no K works in (3).
    # (Frobenius norm^2 > d K^2 s^2 means operator norm > K s.)
    ok_everywhere = True
    for _ in range(12):
        p, (j, k) = sample_p(rng, 4, 2, "near")
        s_near = dot(p[j], p[j]) * dot(p[k], p[k]) - dot(p[j], p[k]) ** 2
        for i in range(4):
            B = jac_G(p, i, chi_power=1)
            if sum(x * x for row in B for x in row) > 2 * khat(4) ** 2 * s_near**2:
                ok_everywhere = False
    noticed(ok_everywhere, "chi = product of s_jk (first powers): (3) with K = Khat")


def lemma1_quantities(p, t, eps, chi_power=2):
    n, d = len(p), len(p[0])
    order = sorted(range(n), key=lambda i: -t[i])
    i1, i2 = order[0], order[1]
    one = Fr(1)
    I = ident(d, one)
    A = [[[(one if r == c else 0) - p[i][r] * p[i][c] for c in range(d)] for r in range(d)] for i in range(n)]
    B = [jac_G(p, i, chi_power) for i in range(n)]
    T = [[sum(t[i] * A[i][r][c] for i in range(n)) for c in range(d)] for r in range(d)]
    M = [[Fr(0)] * d for _ in range(d)]
    for i in range(n):
        M = mat_add(M, mat_mul(mat_add(I, B[i], eps), A[i]), t[i])
    IB1 = mat_add(I, B[i1], eps)
    N = inverse(IB1)
    s = dot(p[i1], p[i1]) * dot(p[i2], p[i2]) - dot(p[i1], p[i2]) ** 2
    return dict(T=T, M=M, N=N, NM=mat_mul(N, M), s=s, t2=t[i2], detIB1=det(IB1), I=I)


def part_A2_lemma1(rng):
    """Lemma 1 with K = Khat_n and eps = 1/(16 n K): (4), (5), |N| <= 2, det N > 0 and the conclusion, exactly."""
    s_zero = s_tiny = 0
    for n, d, reps in ((3, 2, 24), (5, 2, 30), (5, 3, 10), (6, 2, 8), (4, 3, 10)):
        eps = eps_valid(n)
        for r in range(reps):
            kind = ("plain", "zero", "parallel", "near", "near")[r % 5]
            p, (j, k) = sample_p(rng, n, d, kind)
            t = [Fr(rng.randint(1, 99), 10) * Fr(10) ** rng.randint(-6, 6) for _ in range(n)]
            if r % 7 == 0:
                t = [t[0]] * n  # ties in t
            elif r % 2 == 0:  # the (nearly) parallel pair gets the two largest t: then s = s_12 is 0 or tiny
                t[j] = max(t) * rng.randint(2, 10**6)
                t[k] = max(t) * rng.randint(1, 10**6)
            q = lemma1_quantities(p, t, eps)
            I, T, NM, N, s, t2 = q["I"], q["T"], q["NM"], q["N"], q["s"], q["t2"]
            s_zero += s == 0
            s_tiny += 0 < s < Fr(1, 10**6)
            if s == 0:
                check(NM == T, "s = 0: N M = T exactly")
            check(q["detIB1"] > 0, "det(I + eps B_1) > 0, so det N > 0")
            check(is_psd_exact(mat_add([[4 * x for x in row] for row in I], mat_mul(mat_T(N), N), -1)), "|N| <= 2")
            E = mat_add(NM, T, -1)
            bound = (s * t2 / 4) ** 2
            check(is_psd_exact(mat_add([[bound * x for x in row] for row in I], mat_mul(mat_T(E), E), -1)), f"(4) |NM - T| <= s t_2/4, kind={kind}")
            check(is_psd_exact(mat_add(T, [[s * t2 / 2 * x for x in row] for row in I], -1)), f"(5) T >= (s/2) t_2, kind={kind}")
            check(is_psd_exact(mat_add(sym(NM), [[x / 2 for x in row] for row in T], -1)), f"Lemma 1: sym(NM) >= T/2, kind={kind}")
            dM = det(q["M"])
            check(dM >= 0, "det M >= 0")
            if all(dot(x, x) < 1 for x in p):
                check(dM > 0, "det M > 0 when all |p_i| < 1")
    check(s_zero >= 8 and s_tiny >= 8, f"Lemma 1 was tested with s = 0 ({s_zero} times) and with 0 < s < 1e-6 ({s_tiny} times)")
    NOTES.append(f"A2: samples with s = s_12 exactly 0: {s_zero}; with 0 < s < 1e-6: {s_tiny}")
    # wrong variant: "plain weights" w_i = 1 + eps a_i (no factor chi), the dead end of RESULT.md. Two agents close to x in
    # nearly opposite directions, all others far away: det M < 0 for one of the two mirror images.
    tiny = Fr(1, 10**9)
    found_negative = False
    true_rule_positive = True
    for sign in (1, -1):
        tt = sign * tiny
        p = [[Fr(1), Fr(0)], [-(1 - tt * tt) / (1 + tt * tt), 2 * tt / (1 + tt * tt)], [Fr(3, 5), Fr(4, 5)], [Fr(-5, 13), Fr(12, 13)], [Fr(8, 17), Fr(-15, 17)]]
        t = [Fr(1), Fr(1), Fr(1, 10**30), Fr(1, 10**30), Fr(1, 10**30)]
        if det(lemma1_quantities(p, t, eps_valid(5), chi_power=0)["M"]) < 0:
            found_negative = True
        if det(lemma1_quantities(p, t, eps_valid(5), chi_power=2)["M"]) <= 0:
            true_rule_positive = False
    noticed(not found_negative, "plain weights without chi: det M > 0 at two nearly opposite close agents")
    check(true_rule_positive, "with the factor chi, det M > 0 at the same two configurations")


def gauss_mul(x, y):
    return (x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def gauss_pow(x, k):
    r = (Fr(1), Fr(0))
    for _ in range(k):
        r = gauss_mul(r, x)
    return r


def circle_point(t: Fr):
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


def part_A4_lemma4_lemma5(rng):
    # Lemma 4, general form: sum_i a_i u_i = (n/2) S_1 + (1/4)(S_3 conj S_2 + conj(S_1) S_2), exact on rational unit vectors
    def sides(us, coefficient=Fr(1, 4)):
        n = len(us)
        a = [sum(dot(u, v) ** 2 for v in us) for u in us]
        lhs = (sum(a[i] * us[i][0] for i in range(n)), sum(a[i] * us[i][1] for i in range(n)))
        S = {k: (sum(gauss_pow(u, k)[0] for u in us), sum(gauss_pow(u, k)[1] for u in us)) for k in (1, 2, 3)}
        conj = lambda z: (z[0], -z[1])  # noqa: E731
        x = gauss_mul(S[3], conj(S[2]))
        y = gauss_mul(conj(S[1]), S[2])
        rhs = (Fr(n, 2) * S[1][0] + coefficient * (x[0] + y[0]), Fr(n, 2) * S[1][1] + coefficient * (x[1] + y[1]))
        return lhs, rhs, S

    all_ok_wrong = True
    for n in (3, 4, 5, 6, 7, 9):
        for _ in range(6):
            us = [circle_point(Fr(rng.randint(-30, 30), rng.randint(1, 11))) for _ in range(n)]
            check(all(dot(u, u) == 1 for u in us), "rational unit vectors")
            lhs, rhs, _ = sides(us)
            check(lhs == rhs, f"Lemma 4 (general form), n={n}")
            lhs, rhs, _ = sides(us, Fr(1, 2))
            if lhs != rhs:
                all_ok_wrong = False
    noticed(all_ok_wrong, "Lemma 4 with the factor 1/2 instead of 1/4")
    # Lemma 5: formulas for S_1, S_2, S_3 in c_j = cos theta_j, for pairs exp(+-i theta_j) and the vector 1 if b = 1
    for m, b in ((2, 1), (3, 0), (3, 1), (4, 0), (5, 1)):
        for _ in range(5):
            pts = [circle_point(Fr(rng.randint(-20, 20), rng.randint(1, 9))) for _ in range(m)]
            us = [(c, s) for c, s in pts] + [(c, -s) for c, s in pts] + ([(Fr(1), Fr(0))] if b else [])
            _, _, S = sides(us)
            cs = [c for c, _ in pts]
            check(S[1] == (b + 2 * sum(cs), 0), "S_1 = b + 2 sum c_j")
            check(S[2] == (b - 2 * m + 4 * sum(c * c for c in cs), 0), "S_2 = b - 2m + 4 sum c_j^2")
            check(S[3] == (b + 8 * sum(c**3 for c in cs) - 6 * sum(cs), 0), "S_3 = b + 8 sum c_j^3 - 6 sum c_j (equals 4b + 8 sum c_j^3 if S_1 = 0)")
    # Lemma 5, existence for n = 5..14: explicit rational c on E in the open cube, conditions checked exactly
    for n in range(5, 15):
        m, b = divmod(n, 2)
        cs = lemma5_point(m, b)
        check(sum(cs) == Fr(-b, 2) and all(-1 < c < 1 for c in cs), f"n={n}: point of E in the open cube")
        check(all(c != 0 for c in cs) and all(cs[i] != cs[j] and cs[i] != -cs[j] for i in range(m) for j in range(i)), f"n={n}: no two vectors parallel")
        S2 = b - 2 * m + 4 * sum(c * c for c in cs)
        S3 = 4 * b + 8 * sum(c**3 for c in cs)
        check(S2 != 0 and S3 != 0, f"n={n}: S_2 != 0 and S_3 != 0")
        # from the definitions, in 60 digits: unit vectors, their sum, no two parallel, and sum a_i u_i = S_3 conj(S_2)/4 != 0
        us = []
        for c in cs:
            cc = mpf(c.numerator) / c.denominator
            ss = mp.sqrt(1 - cc * cc)
            us += [[cc, ss], [cc, -ss]]
        if b:
            us.append([mpf(1), mpf(0)])
        check(len(us) == n and abs(sum(u[0] for u in us)) < mpf(10) ** -50 and abs(sum(u[1] for u in us)) < mpf(10) ** -50, f"n={n}: S_1 = 0 from the vectors")
        smin = min(dot(u, u) * dot(v, v) - dot(u, v) ** 2 for u, v in itertools.combinations(us, 2))
        check(smin > mpf(10) ** -6, f"n={n}: chi > 0")
        a = [sum(dot(u, v) ** 2 for v in us) for u in us]
        w = [sum(a[i] * us[i][c] for i in range(n)) for c in range(2)]
        target = mpf(S3.numerator) / S3.denominator * mpf(S2.numerator) / S2.denominator / 4
        check(abs(w[0] - target) < mpf(10) ** -45 and abs(w[1]) < mpf(10) ** -45 and abs(target) > mpf(10) ** -6, f"n={n}: sum a_i u_i = S_3 conj(S_2)/4, not 0")
    # the example of the proof for n = 5
    check(lemma5_values([Fr(1, 4), Fr(-3, 4)], 1) == (0, Fr(-1, 2), Fr(3, 4)), "cos 1/4 and -3/4: S_1 = 0, S_2 = -1/2, S_3 = 3/4")
    # n = 4 (m = 2, b = 0) is excluded for a reason: on E, c_1 = -c_2, two vectors are parallel
    noticed(all(c1 != -c2 for c1, c2 in [(Fr(k, 7), Fr(-k, 7)) for k in range(1, 7)]), "n = 4: a point of E without parallel vectors")


def lemma5_point(m: int, b: int) -> list[Fr]:
    """Distinct small rationals c_1..c_m with sum -b/2, none 0, no c_i = +-c_j."""
    base = [Fr(k, m * m + 3) for k in range(1, m)]  # distinct, positive, with sum < 1/2
    last = Fr(-b, 2) - sum(base)
    cs = base + [last]
    return cs


def lemma5_values(cs, b):
    m = len(cs)
    return (b + 2 * sum(cs), b - 2 * m + 4 * sum(c * c for c in cs), b + 8 * sum(c**3 for c in cs) - 6 * sum(cs))


# Eisenstein integers a + b w (w^2 = -1 - w) as pairs; the plane x + y + z = 0 of Z^3 is (a, b - a, -b)
def eis_mul(x, y):
    a, b = x
    c, d = y
    return (a * c - b * d, a * d + b * c - b * d)


def eis_conj(x):
    return (x[0] - x[1], -x[1])


def eis_dot(x, y):  # real inner product Re(x conj(y)) of the two complex numbers
    a, b = x
    c, d = y
    return Fr(2 * (a * c + b * d) - (a * d + b * c), 2)


def eis_points(N):
    r = int(2 * math.isqrt(N)) + 2
    return [(a, b) for a in range(-r, r + 1) for b in range(-r, r + 1) if a * a - a * b + b * b == N]


def eis_to_space(x):
    return [x[0], x[1] - x[0], -x[1]]


def own_plane_examples(rng):
    """Own search: n equal-length vectors of the hexagonal lattice with sum 0, no two parallel, and sum_i A_i z_i != 0."""
    found = {}
    for N in (91, 133, 247, 1729, 2821):
        pts = eis_points(N)
        pair = {}
        for x, y in itertools.combinations(pts, 2):
            pair.setdefault((x[0] + y[0], x[1] + y[1]), []).append((x, y))
        for n in range(5, 13):
            if n in found:
                continue
            for _ in range(4000):
                part = rng.sample(pts, n - 2)
                need = (-sum(x[0] for x in part), -sum(x[1] for x in part))
                for x, y in pair.get(need, []):
                    zs = part + [x, y]
                    if len(set(zs)) < n:
                        continue
                    if any(eis_dot(u, v) ** 2 == N * N for u, v in itertools.combinations(zs, 2)):
                        continue
                    A = [sum(eis_dot(u, v) ** 2 for v in zs) for u in zs]
                    push = (sum(A[i] * zs[i][0] for i in range(n)), sum(A[i] * zs[i][1] for i in range(n)))
                    if push != (0, 0):
                        found[n] = (N, zs, push)
                        break
                if n in found:
                    break
    return found


def part_A5_examples(rng, records_dir):
    # the two examples printed in PROOF.md section 5
    ex1 = [(-7, -1, 0), (-7, 0, -1), (3, -4, 5), (4, 5, -3), (7, 0, -1)]
    check(all(dot(z, z) == 50 for z in ex1) and all(sum(z[c] for z in ex1) == 0 for c in range(3)), "first example: squared length 50, sum 0")
    check(all(dot(u, v) ** 2 != 2500 for u, v in itertools.combinations(ex1, 2)), "first example: no two parallel")
    A = [sum(dot(u, v) ** 2 for v in ex1) for u in ex1]
    check(A == [8680, 8506, 4250, 5704, 8422], "first example: the five sums")
    check([sum(A[i] * ex1[i][c] for i in range(5)) for c in range(3)] == [-25782, 2840, -12790], "first example: weighted sum")
    ex2 = [(-48, 23, 25), (-47, 15, 32), (8, 37, -45), (40, -43, 3), (47, -32, -15)]
    check(all(dot(z, z) == 3458 and sum(z) == 0 for z in ex2) and all(sum(z[c] for z in ex2) == 0 for c in range(3)), "second example: plane, length, sum")
    A = [sum(dot(u, v) ** 2 for v in ex2) for u in ex2]
    check([sum(A[i] * ex2[i][c] for i in range(5)) for c in range(3)] == [-302192448, -835445082, 1137637530], "second example: weighted sum")
    # own examples for n = 5..12, with the scaled form of Lemma 4: sum_i A_i z_i = S_3' conj(S_2')/4 if sum z_i = 0
    found = own_plane_examples(rng)
    check(sorted(found) == list(range(5, 13)), "own search found an example for every n = 5..12")
    records = []
    for n, (N, zs, push) in sorted(found.items()):
        S2 = (0, 0)
        S3 = (0, 0)
        for z in zs:
            z2 = eis_mul(z, z)
            z3 = eis_mul(z2, z)
            S2 = (S2[0] + z2[0], S2[1] + z2[1])
            S3 = (S3[0] + z3[0], S3[1] + z3[1])
        rhs = eis_mul(S3, eis_conj(S2))
        check((4 * push[0], 4 * push[1]) == rhs and rhs != (0, 0), f"own example n={n}, norm {N}: Lemma 4 in the hexagonal lattice, not 0")
        pts3 = [eis_to_space(z) for z in zs]
        check(all(dot(z, z) == 2 * N for z in pts3) and all(sum(z[c] for z in pts3) == 0 for c in range(3)), f"own example n={n}: in space")
        A = [sum(dot(u, v) ** 2 for v in pts3) for u in pts3]
        push3 = [sum(A[i] * pts3[i][c] for i in range(n)) for c in range(3)]
        check(any(push3), f"own example n={n}: weighted sum in space not 0")
        records.append({"voters": pts3, "push": [int(x) for x in push3]})
    NOTES.append("A5: own examples found at norms " + ", ".join(f"n={n}: {found[n][0]}" for n in sorted(found)))
    if records_dir is not None:
        write_records(records_dir, records)
    return records


def sphere_vectors(N):
    r = math.isqrt(N)
    return [(x, y, z) for x in range(-r, r + 1) for y in range(-r, r + 1) for z in range(-r, r + 1) if x * x + y * y + z * z == N]


def part_A6_three_and_four(rng):
    """'Why n >= 5' and Step A of Theorem 2: for 3 and for 4 unit vectors with sum 0 all a_i are equal; the symmetry of four."""
    for N in (50, 66, 98):
        vs = sphere_vectors(N)
        vset = set(vs)
        quads = []
        for a, b, c in itertools.combinations(rng.sample(vs, min(len(vs), 60)), 3):
            d4 = tuple(-(a[i] + b[i] + c[i]) for i in range(3))
            if d4 in vset and len({a, b, c, d4}) == 4:
                q = [a, b, c, d4]
                if all(dot(u, v) ** 2 != N * N for u, v in itertools.combinations(q, 2)):
                    quads.append(q)
            if len(quads) >= 25:
                break
        check(len(quads) >= 5, f"norm {N}: found quadruples with sum 0 and no two parallel")
        for u in quads:
            g = [[dot(x, y) for y in u] for x in u]
            check(g[0][1] == g[2][3] and g[0][2] == g[1][3] and g[0][3] == g[1][2], "Step A: u1.u2 = u3.u4, u1.u3 = u2.u4, u1.u4 = u2.u3")
            klein = [(0, 1, 2, 3), (1, 0, 3, 2), (2, 3, 0, 1), (3, 2, 1, 0)]
            check(all(g[s[i]][s[j]] == g[i][j] for s in klein for i in range(4) for j in range(4)), "Step A: the three permutations keep all products")
            a = [sum(x * x for x in row) for row in g]
            check(len(set(a)) == 1, "four vectors with sum 0: all a_i equal, so F(u) = 0")
            c = [Fr(rng.randint(-9, 9), rng.randint(1, 5)) for _ in range(4)]
            mean = [sum(c[i] * sum(u[s[i]][k] for s in klein) for i in range(4)) / 4 for k in range(3)]
            check(mean == [0, 0, 0], "Step A: the mean of y and its three images is 0")
    # wrong variant: the same for five vectors (first example of the proof) is false
    ex1 = [(-7, -1, 0), (-7, 0, -1), (3, -4, 5), (4, 5, -3), (7, 0, -1)]
    a = [sum(dot(u, v) ** 2 for v in ex1) for u in ex1]
    noticed(len(set(a)) == 1, "five vectors with sum 0: all a_i equal")
    # three vectors: z, zw, zw^2 in the hexagonal lattice are the only shape (120 degrees); a_i equal
    for z in ((3, 1), (5, 2), (7, -4)):
        w = (0, 1)
        zs = [z, eis_mul(z, w), eis_mul(eis_mul(z, w), w)]
        check((sum(x[0] for x in zs), sum(x[1] for x in zs)) == (0, 0), "z + zw + zw^2 = 0")
        a = [sum(eis_dot(u, v) ** 2 for v in zs) for u in zs]
        check(len(set(a)) == 1, "three vectors with sum 0: all a_i equal")


def collinear_exact(points) -> bool:
    """All points on one line: every 2 x 2 minor of (q - p0, r - p0) vanishes."""
    p0 = points[0]
    diffs = [[x - y for x, y in zip(q, p0, strict=True)] for q in points[1:]]
    base = next((v for v in diffs if any(v)), None)
    if base is None:
        return True
    d = len(base)
    return all(base[i] * v[j] - base[j] * v[i] == 0 for v in diffs for i in range(d) for j in range(i + 1, d))


def part_A7_theorem2_collinear_criterion(rng):
    """Step B, m = 4: Z_r is collinear iff both other v_k are in span(v_i, v_j) and 1/r_k = alpha_k/r_i + beta_k/r_j."""
    yes = no = 0
    wrong_formula_agrees = True
    for trial in range(120):
        vi = [Fr(rng.randint(-9, 9), rng.randint(1, 4)) for _ in range(2)]
        vj = [Fr(rng.randint(-9, 9), rng.randint(1, 4)) for _ in range(2)]
        if vi[0] * vj[1] - vi[1] * vj[0] == 0:
            continue
        ri, rj = (Fr(rng.randint(1, 20), 20) for _ in range(2))
        ab = [(Fr(rng.randint(-6, 12), rng.randint(1, 5)), Fr(rng.randint(-6, 12), rng.randint(1, 5))) for _ in range(2)]
        vk = [[al * vi[c] + be * vj[c] for c in range(2)] for al, be in ab]
        rk = []
        for al, be in ab:
            inv = al / ri + be / rj
            if trial % 3 == 0 and inv >= 1:
                rk.append(1 / inv)  # on the line
            else:
                rk.append(Fr(rng.randint(1, 20), 20))
        pts = [[ri * x for x in vi], [rj * x for x in vj]] + [[rk[k] * x for x in vk[k]] for k in range(2)]
        predicted = all(Fr(1) / rk[k] == ab[k][0] / ri + ab[k][1] / rj for k in range(2))
        actual = collinear_exact(pts)
        check(predicted == actual, "Step B: criterion for collinear Z_r")
        wrong = all(rk[k] == ab[k][0] * ri + ab[k][1] * rj for k in range(2))
        if wrong != actual:
            wrong_formula_agrees = False
        yes += actual
        no += not actual
    check(yes >= 5 and no >= 20, "the criterion was tested on collinear and on non-collinear Z_r")
    noticed(wrong_formula_agrees, "criterion with r in place of 1/r")
    # a v_k outside span(v_i, v_j) (dimension 3): never collinear
    for _ in range(20):
        pts = [[Fr(rng.randint(1, 9)), Fr(0), Fr(0)], [Fr(0), Fr(rng.randint(1, 9)), Fr(0)], [Fr(rng.randint(-5, 5)), Fr(rng.randint(-5, 5)), Fr(rng.randint(1, 5))], [Fr(1), Fr(1), Fr(0)]]
        check(not collinear_exact(pts), "a direction outside the span: Z_r not collinear")


def part_A8_theorem3_and_4(rng):
    # Theorem 3(a): the counting in the second profile, and the median rule against the statement, in exact arithmetic
    for n in range(1, 40, 2):
        for k in range((n + 1) // 2, n + 1):
            check(2 * k - n >= 1 and (n - k) + (2 * k - n) + (n - k) == n, "Theorem 3(a): the profile has n agents and 2k - n >= 1")
            s = 1
            prof = sorted([0] * (n - k) + [s] * (2 * k - n) + [2 * s] * (n - k))
            check(prof == sorted(2 * s - z for z in prof), "Theorem 3(a): the profile is symmetric about s")
            moved = sorted([0] * (n - k) + [s] * k)
            check(moved[n // 2] == s, "the median of (n-k at 0, k at s) is s, as (7) would deny")
    mean_violates = False
    for n in (1, 3, 5, 7, 9):
        for _ in range(30):
            Z = [Fr(rng.randint(-20, 20), rng.randint(1, 3)) for _ in range(n)]
            med = sorted(Z)[n // 2]
            check(sum(z > med for z in Z) <= n // 2 and sum(z < med for z in Z) <= n // 2, "median: at most (n-1)/2 agents strictly on each side")
            x = Fr(rng.randint(-20, 20), rng.randint(1, 3))
            if x != med:
                check(max(sum(z > x for z in Z), sum(z < x for z in Z)) >= (n + 1) // 2, "x not the median: at least (n+1)/2 agents strictly on one side")
            # Maskin monotonicity of the median
            Zp = [z + Fr(rng.randint(0, 4), 4) * (med - z) for z in Z]
            check(sorted(Zp)[n // 2] == med, "the median is Maskin monotonic")
            mean = sum(Z) / n
            Zq = [z + Fr(rng.randint(0, 4), 4) * (mean - z) for z in Z]
            if sum(Zq) / n != mean:
                mean_violates = True
    noticed(not mean_violates, "the mean on a line is Maskin monotonic")
    # Theorem 3(b): the two-point profile is reached from c = 0 and from c = e
    for n in (2, 4, 6, 8):
        h = n // 2
        target = [0] * h + [1] * h
        for c in (0, 1):
            start = [c - 1] * h + [c + 1] * h
            on_segment = all(min(s0, c) <= z <= max(s0, c) for s0, z in zip(start, target, strict=True))
            check(on_segment, "Theorem 3(b): each agent of the profile is between its start and c")
    # Theorem 4: phi(Z) = {z_1..z_n} is monotonic; regular polygons have the centre as geometric median, not a corner
    for _ in range(40):
        n = rng.randint(3, 7)
        Z = [(rng.randint(-5, 5), rng.randint(-5, 5)) for _ in range(n)]
        i = rng.randrange(n)
        x = Z[i]
        Zp = [tuple(Fr(z[c]) + Fr(rng.randint(0, 3), 3) * (x[c] - z[c]) for c in range(2)) for z in Z]
        check(tuple(Fr(c) for c in x) in Zp and Zp[i] == tuple(Fr(c) for c in x), "Theorem 4: x = z_i stays an ideal point after moving towards x")
    for n in range(3, 13):
        corners = [[mp.cos(2 * mp.pi * k / n), mp.sin(2 * mp.pi * k / n)] for k in range(n)]
        check(abs(sum(c[0] for c in corners)) < mpf(10) ** -50 and abs(sum(c[1] for c in corners)) < mpf(10) ** -50, f"regular {n}-gon: unit vectors from the centre add up to 0")


# ----------------------------------------------------------------------------------------------------------------------
# Part B: the rule itself, in 60 digits
# ----------------------------------------------------------------------------------------------------------------------
TOL = mpf(10) ** -48
SAME = mpf(10) ** -38


class Undetermined(Exception):
    pass


def P_smooth(y, lam):
    r = sqrt_any(dot(y, y) + lam * lam)
    return [c / r for c in y]


def make_force(Z, lam, eps, variant="rule"):
    """x -> f(x) = F(P_lam(z_1 - x), ...). Variants are the wrong rules used as controls."""

    def f(x):
        ys = [[-(xc - zc) for zc, xc in zip(z, x, strict=True)] for z in Z]
        p = [P_smooth(y, lam) for y in ys]
        if variant == "rule":
            return field_F(p, eps)
        if variant == "distance weights":  # weights that depend on the distances: not a function of the directions
            w = [1 + dot(y, y) / (1 + dot(y, y)) for y in ys]
            return [sum(w[i] * p[i][c] for i in range(len(Z))) for c in range(len(x))]
        if variant == "fixed push":  # not neutral: a constant vector is added
            F = field_F(p, eps)
            return [F[0] + 0.3] + F[1:]
        raise ValueError(variant)

    return f


def newton(fun, x0, tol, maxit=80):
    x = list(x0)
    d = len(x)
    try:
        fx = fun(x)
    except ZeroDivisionError:
        return x, None, False
    nf = norm(fx)
    for _ in range(maxit):
        if nf <= tol:
            return x, nf, True
        cols = []
        for c in range(d):
            xd = [Dual(v, 0) for v in x]
            xd[c] = Dual(x[c], 1)
            cols.append([t.d for t in fun(xd)])
        J = [[cols[c][r] for c in range(d)] for r in range(d)]
        try:
            step = solve_lin(J, fx)
        except ZeroDivisionError:
            return x, nf, False
        damp = 1.0 if isinstance(x[0], float) else mpf(1)
        while True:
            xn = [xi - damp * si for xi, si in zip(x, step, strict=True)]
            try:
                fn = fun(xn)
                nn = norm(fn)
                if nn < nf:
                    break
            except ZeroDivisionError:
                pass
            damp = damp / 2
            if damp < 1e-14:
                return x, nf, False
        x, fx, nf = xn, fn, nn
    return x, nf, nf <= tol


def locations(Z):
    groups: dict[tuple, list[int]] = {}
    for i, z in enumerate(Z):
        groups.setdefault(tuple(z), []).append(i)
    return groups


def certify_at(Z, loc, members, eps, variant="rule"):
    """Is the point loc, where the agents 'members' stand, in phi(Z)? Returns True, False or None (not decided)."""
    others = [i for i in range(len(Z)) if i not in members]
    us = []
    for i in others:
        y = [zc - lc for zc, lc in zip(Z[i], loc, strict=True)]
        r = norm(y)
        us.append([c / r for c in y])
    d = len(loc)
    sigma = [sum(u[c] for u in us) for c in range(d)] if us else [mpf(0)] * d
    if variant != "rule":
        return None
    if len(members) >= 2:
        # equal vectors -sigma/|J| for the agents at loc: two equal vectors give chi = 0, so F is the plain sum, which is 0
        if norm(sigma) <= len(members):
            return True
        return None  # equal vectors do not work; other choices are not examined here
    k = members[0]

    def fun(pk):
        p = []
        it = iter(us)
        for i in range(len(Z)):
            p.append(list(pk) if i == k else next(it))
        return field_F(p, eps)

    pk, _, ok = newton(fun, [-s for s in sigma], TOL, maxit=40)
    if not ok:
        return None
    return bool(norm(pk) <= 1 + mpf(10) ** -30)


def solve_rule(Z, eps, variant="rule"):
    """One element of phi(Z), by the smoothed problem of PROOF.md section 3 with lambda -> 0, then an exact-form polish."""
    d = len(Z[0])
    groups = locations(Z)
    if len(groups) == 1:
        return list(Z[0])
    scale = max(norm([a - b for a, b in zip(Z[i], Z[j], strict=True)]) for i in range(len(Z)) for j in range(i))
    Zf = [[float(c) for c in z] for z in Z]
    x = [sum(z[c] for z in Zf) / len(Zf) for c in range(d)]
    lam = float(scale)
    epsf = float(eps)
    while lam > 1e-7 * float(scale):
        lam *= 0.35
        x, _, _ = newton(make_force(Zf, lam, epsf, variant), x, 1e-13, maxit=40)
    xm = [mpf(c) for c in x]

    def try_ideal_points(xm, radius):
        for loc, members in groups.items():
            if norm([a - b for a, b in zip(xm, loc, strict=True)]) < radius * scale:
                if certify_at(Z, list(loc), members, eps, variant):
                    return list(loc)
        return None

    hit = try_ideal_points(xm, mpf(10) ** -3)
    if hit is not None:
        return hit
    y, _, ok = newton(make_force(Z, mpf(0), eps, variant), xm, TOL, maxit=60)
    if ok and all(norm([a - b for a, b in zip(y, loc, strict=True)]) > mpf(10) ** -30 * scale for loc in groups):
        return y
    lam_m = mpf(10) ** -7 * scale
    while lam_m > mpf(10) ** -32 * scale:
        lam_m = lam_m * mpf("0.2")
        xm, _, _ = newton(make_force(Z, lam_m, eps, variant), xm, TOL, maxit=60)
    hit = try_ideal_points(xm, mpf(10) ** -12)
    if hit is not None:
        return hit
    y, _, ok = newton(make_force(Z, mpf(0), eps, variant), xm, TOL, maxit=80)
    if ok:
        return y
    raise Undetermined("no outcome certified")


def all_outcomes(Z, eps, rng, starts=5):
    """Every outcome that can be certified: each ideal point, and Newton on the unsmoothed equation from random starts."""
    d = len(Z[0])
    found = []
    hits = 0
    for loc, members in locations(Z).items():
        if certify_at(Z, list(loc), members, eps):
            found.append(list(loc))
    lo = [min(z[c] for z in Z) for c in range(d)]
    hi = [max(z[c] for z in Z) for c in range(d)]
    f0 = make_force(Z, mpf(0), eps)
    for _ in range(starts):
        x0 = [lo[c] + (hi[c] - lo[c]) * mpf(rng.random()) for c in range(d)]
        y, _, ok = newton(f0, x0, TOL, maxit=50)
        if ok:
            found.append(y)
            hits += 1
    distinct = []
    for y in found:
        if all(norm([a - b for a, b in zip(y, w, strict=True)]) > SAME for w in distinct):
            distinct.append(y)
    return distinct, hits


def dist(a, b):
    return norm([x - y for x, y in zip(a, b, strict=True)])


def rand_profile(rng, n, d, kind="generic"):
    def pt():  # dyadic coordinates: sums, midpoints and integer multiples below are exact in 60 digits
        return [mpf(rng.randint(-512, 512)) / 128 for _ in range(d)]

    Z = [pt() for _ in range(n)]
    if kind == "two coincide":
        Z[1] = list(Z[0])
    elif kind == "three on a line":
        Z[2] = [(a + b) / 2 for a, b in zip(Z[0], Z[1], strict=True)]
    elif kind == "majority":
        m = n // 2 + 1
        for i in range(1, m):
            Z[i] = list(Z[0])
    elif kind == "one in the middle":  # the outcome is expected at an ideal point
        c = pt()
        Z = [[c[k] + (1 if i % 2 else -1) * mpf(rng.randint(100, 400)) / 100 * (1 if k == i % d else mpf(rng.randint(-20, 20)) / 100) for k in range(d)] for i in range(n - 1)] + [c]
    elif kind == "close pair":  # two agents very close to each other, in nearly opposite directions from a point between them
        c = pt()
        tiny = mpf(10) ** -rng.randint(4, 9)
        Z[0] = [c[0] + tiny] + c[1:]
        Z[1] = [c[0] - tiny, c[1] + tiny * tiny] + c[2:]
    elif kind == "planar in space" and d == 3:
        Z = [[z[0], z[1], z[0] - 2 * z[1]] for z in Z]
    elif kind == "collinear":
        a, b = pt(), pt()
        while not any(b):
            b = pt()
        mult = [rng.randint(-30, 30) for _ in range(n)]
        while len(set(mult)) < 2:
            mult = [rng.randint(-30, 30) for _ in range(n)]
        Z = [[a[c] + t * b[c] for c in range(d)] for t in mult]
    return Z


def random_isometry(rng, d):
    """x -> Q x + b with Q orthogonal (a product of plane rotations, times a reflection half of the time)."""
    Q = ident(d, mpf(1))
    for i in range(d):
        for j in range(i + 1, d):
            th = mpf(rng.uniform(-3.1, 3.1))
            R = ident(d, mpf(1))
            R[i][i] = R[j][j] = mp.cos(th)
            R[i][j] = -mp.sin(th)
            R[j][i] = mp.sin(th)
            Q = mat_mul(R, Q)
    if rng.random() < 0.5:
        Q[0] = [-x for x in Q[0]]
    b = [mpf(rng.randint(-300, 300)) / 100 for _ in range(d)]
    return lambda z: [sum(Q[r][c] * z[c] for c in range(d)) + b[r] for r in range(d)]


def maskin_images(rng, Z, x, count=3):
    """Profiles with each z'_i on the segment from z_i to x: inner points, some agents not moved, some moved onto x."""
    out = []
    for version in range(count):
        taus = []
        for i in range(len(Z)):
            u = rng.random()
            if version == 0:
                taus.append(mpf(rng.randint(1, 99)) / 100)
            elif version == 1:
                taus.append(mpf(1) if u < 0.25 else (mpf(0) if u < 0.5 else mpf(rng.randint(1, 99)) / 100))
            else:
                taus.append(mpf(1) if u < 0.5 else mpf(rng.randint(0, 100)) / 100)
        out.append([[zc + t * (xc - zc) if t != 1 else xc for zc, xc in zip(z, x, strict=True)] for z, t in zip(Z, taus, strict=True)])
    return out


def axiom_failures(rule, Z, rng, what=("anonymity", "neutrality", "similarity", "maskin"), skip_undetermined=False):
    """The list of the tests named in 'what' that the rule fails at the profile Z (empty if it passes all)."""
    d = len(Z[0])

    def value(profile):
        """The outcome; None if the solver cannot certify one and the caller allows that (only for the wrong control rules)."""
        try:
            return rule(profile)
        except Undetermined:
            if skip_undetermined:
                return None
            raise

    x = value(Z)
    if x is None:
        return []
    scale = max([dist(a, b) for a, b in itertools.combinations(Z, 2)] + [mpf(1)])
    differs = lambda a, b: a is not None and dist(a, b) > mpf(10) ** -30 * scale  # noqa: E731
    bad = []
    if "anonymity" in what:
        perm = list(range(len(Z)))
        rng.shuffle(perm)
        if differs(value([Z[i] for i in perm]), x):
            bad.append("anonymity")
    if "neutrality" in what:
        f = random_isometry(rng, d)
        if differs(value([f(z) for z in Z]), f(x)):
            bad.append("neutrality")
    if "similarity" in what:
        r = mpf(rng.randint(1, 900)) / 100
        y = value([[r * c for c in z] for z in Z])
        if y is not None and differs([c / r for c in y], x):
            bad.append("similarity")
    if "maskin" in what:
        for Zp in maskin_images(rng, Z, x):
            if differs(value(Zp), x):
                bad.append("maskin")
                break
    return bad


def part_B(rng):
    t0 = time.time()
    rule = {n: (lambda Z, e=eps_valid(n): solve_rule(Z, mpf(e.numerator) / e.denominator)) for n in range(3, 9)}
    gm = lambda Z: solve_rule(Z, mpf(0))  # noqa: E731

    # B1. derivative of the smoothed map is -M (Lemma 2), det M > 0, behaviour at infinity; the formula of Lemma 3
    for n, d in ((5, 2), (5, 3), (6, 2), (7, 3)):
        eps = mpf(1) / (16 * n * khat(n))
        for rep in range(6):
            Z = rand_profile(rng, n, d, ("generic", "close pair", "two coincide")[rep % 3])
            lam = mpf(10) ** -rng.randint(0, 6)
            x = [mpf(rng.randint(-400, 400)) / 100 for _ in range(d)] if rep % 2 else [Z[0][c] + lam * mpf(rng.randint(-5, 5)) / 3 for c in range(d)]
            f = make_force(Z, lam, eps)
            cols = []
            for c in range(d):
                xd = [Dual(v, 0) for v in x]
                xd[c] = Dual(x[c], 1)
                cols.append([t.d for t in f(xd)])
            Df = [[cols[c][r] for c in range(d)] for r in range(d)]
            p = [P_smooth([zc - xc for zc, xc in zip(z, x, strict=True)], lam) for z in Z]
            t = [1 / mp.sqrt(dot([zc - xc for zc, xc in zip(z, x, strict=True)], [zc - xc for zc, xc in zip(z, x, strict=True)]) + lam * lam) for z in Z]
            M = [[mpf(0)] * d for _ in range(d)]
            I = ident(d, mpf(1))
            for i in range(n):
                A = [[I[r][c] - p[i][r] * p[i][c] for c in range(d)] for r in range(d)]
                M = mat_add(M, mat_mul(mat_add(I, jac_G(p, i), eps), A), t[i])
            size = max(abs(v) for row in M for v in row)
            check(max(abs(Df[r][c] + M[r][c]) for r in range(d) for c in range(d)) < mpf(10) ** -45 * size, f"Lemma 2: -Df = M, n={n} d={d}")
            check(det(M) > 0, f"Lemma 2: det M > 0, n={n} d={d}")
        far = [mpf(10) ** 7 * c for c in ([mpf(3) / 5, mpf(4) / 5] + [mpf(0)] * (d - 2))]
        fx = make_force(Z, mpf(1), eps)(far)
        check(-dot(fx, far) / norm(far) > n - mpf("0.001"), "Lemma 2: -f(x).x/|x| is close to n or larger far away")
        for _ in range(5):
            lam = mpf(10) ** -rng.randint(1, 8)
            pvec = [mpf(rng.randint(-10, 10)) / 10 for _ in range(d)]
            nv = norm(pvec)
            if nv > 1:
                pvec = [c / nv for c in pvec]
            q = [(1 - lam) * c for c in pvec]
            y = [lam * c / mp.sqrt(1 - dot(q, q)) for c in q]
            check(dist(P_smooth(y, lam), q) < mpf(10) ** -50 and norm(y) <= mp.sqrt(lam), "Lemma 3: P_lambda(z^lambda - x) = q and |z^lambda - x| <= sqrt(lambda)")

    # B2. Lemma 2, one solution: Newton from several starts, for c != 0 too
    for n, d in ((5, 2), (6, 3)):
        eps = mpf(1) / (16 * n * khat(n))
        for rep in range(4):
            Z = rand_profile(rng, n, d, ("generic", "close pair")[rep % 2])
            lam = mpf(10) ** -(rep % 3)
            c = [mpf(rng.randint(-55, 55)) / 100 for _ in range(d)]
            f = make_force(Z, lam, eps)
            sols = []
            for _ in range(4):
                x0 = [mpf(rng.randint(-900, 900)) / 100 for _ in range(d)]
                y, _, ok = newton(lambda x: [a - b for a, b in zip(f(x), c, strict=True)], x0, TOL, maxit=200)  # noqa: B023
                if ok:
                    sols.append(y)
            check(len(sols) >= 2 and all(dist(y, sols[0]) < SAME for y in sols), f"Lemma 2: the same solution from every start that converged ({len(sols)} of 4)")

    # B3. the axioms and one outcome, at random and at degenerate profiles, for the eps that the proof allows
    kinds = ("generic", "two coincide", "three on a line", "majority", "one in the middle", "close pair", "planar in space", "generic")
    seen_at_ideal = seen_inside = 0
    first_order = []
    newton_starts = newton_hits = 0
    for n, d, reps in ((5, 2, 8), (5, 3, 4), (6, 2, 6), (7, 2, 3), (6, 3, 2)):
        for rep in range(reps):
            kind = kinds[rep % len(kinds)]
            Z = rand_profile(rng, n, d, kind)
            x = rule[n](Z)
            at_ideal = any(dist(x, z) == 0 for z in Z)
            seen_at_ideal += at_ideal
            seen_inside += not at_ideal
            bad = axiom_failures(rule[n], Z, rng)
            check(not bad, f"axioms at a profile of kind '{kind}', n={n} d={d}: {bad}")
            outs, hits = all_outcomes(Z, mpf(1) / (16 * n * khat(n)), rng, starts=3)
            newton_starts += 3
            newton_hits += hits
            check(len(outs) == 1 and dist(outs[0], x) < SAME, f"one outcome, kind '{kind}', n={n} d={d} (found {len(outs)})")
            if kind == "majority":
                check(dist(x, Z[0]) == 0, "more than half of the agents at one point: this point is chosen")
            if kind == "planar in space" and d == 3:
                check(abs(x[2] - (x[0] - 2 * x[1])) < SAME, "a profile in a plane: the outcome is in the plane")
            # against the geometric median: first-order prediction  x - GM = T_0^{-1} eps G(u)  when GM is not an ideal point
            g = gm(Z)
            if all(dist(g, z) > 0 for z in Z) and not at_ideal:
                us, T0 = [], [[mpf(0)] * d for _ in range(d)]
                for z in Z:
                    y = [a - b for a, b in zip(z, g, strict=True)]
                    r = norm(y)
                    u = [c / r for c in y]
                    us.append(u)
                    T0 = mat_add(T0, [[((1 if a == b else 0) - u[a] * u[b]) / r for b in range(d)] for a in range(d)])
                eps = mpf(1) / (16 * n * khat(n))
                G = field_G(us)
                pred = solve_lin(T0, [eps * c for c in G])
                if norm(pred) > mpf(10) ** -40:
                    first_order.append(dist(x, g))
                    check(dist(x, g) > 0 and dist([a - b for a, b in zip(x, g, strict=True)], pred) < mpf(10) ** -3 * norm(pred), f"differs from the geometric median as predicted to first order, kind '{kind}', n={n} d={d}")
                else:
                    check(dist(x, g) < SAME, "chi = 0 at the geometric median: same outcome")
            elif at_ideal and kind == "majority":
                check(dist(x, g) == 0, "majority point is also the geometric median")
    check(seen_at_ideal >= 4 and seen_inside >= 6, f"outcomes at ideal points ({seen_at_ideal}) and elsewhere ({seen_inside}) both occurred")
    check(len(first_order) >= 6, "the comparison with the geometric median was made at several profiles")
    NOTES.append(f"B3: outcomes at an ideal point: {seen_at_ideal}, elsewhere: {seen_inside}; Newton from random starts converged {newton_hits} times of {newton_starts}")
    NOTES.append(f"B3: distance from the geometric median at {len(first_order)} profiles: from {mp.nstr(min(first_order), 3)} to {mp.nstr(max(first_order), 3)}")
    # B3b. det(-Df) > 0 at many points, also next to a close pair of agents and for tiny lambda
    scanned = 0
    for n, d in ((5, 2), (6, 3)):
        eps = mpf(1) / (16 * n * khat(n))
        for rep_ in range(30):
            Z = rand_profile(rng, n, d, ("close pair", "generic", "two coincide")[rep_ % 3])
            lam = mpf(10) ** -rng.randint(0, 12)
            x = [Z[rep_ % 2][c] + lam * mpf(rng.randint(-40, 40)) / 7 for c in range(d)]
            f = make_force(Z, lam, eps)
            cols = []
            for c in range(d):
                xd = [Dual(v, 0) for v in x]
                xd[c] = Dual(x[c], 1)
                cols.append([-t.d for t in f(xd)])
            scanned += 1
            check(det([[cols[c][r] for c in range(d)] for r in range(d)]) > 0, f"det M > 0 near an agent, n={n} d={d}")

    # B4. collinear profiles and all agents at one point
    for n in (5, 6, 7):
        for d in (2, 3):
            Z = rand_profile(rng, n, d, "collinear")
            x = rule[n](Z)
            a, b = Z[0], next(z for z in Z if dist(z, Z[0]) > 0)
            dirv = [q - p for p, q in zip(a, b, strict=True)]
            coord = sorted(dot([q - p for p, q in zip(a, z, strict=True)], dirv) for z in Z)
            cx = dot([q - p for p, q in zip(a, x, strict=True)], dirv)
            tol = mpf(10) ** -5 * dot(dirv, dirv)
            if n % 2:
                check(abs(cx - coord[n // 2]) < mpf(10) ** -30 * dot(dirv, dirv), f"collinear, n={n}: the middle point")
            else:
                check(coord[n // 2 - 1] - tol <= cx <= coord[n // 2] + tol, f"collinear, n={n}: a point between the two middle ones")
            same = [list(Z[0]) for _ in range(n)]
            check(dist(rule[n](same), Z[0]) == 0, "all agents at one point")
    # even n, collinear: every point of the middle segment is in phi(Z), points outside are not (membership by (2), chi = 0 on the line)
    Z = [[mpf(k), mpf(0)] for k in (-3, -1, 0, 2, 5, 9)]
    for xc, inside in ((mpf(0), True), (mpf(1), True), (mpf(2), True), (mpf("-0.5"), False), (mpf("2.5"), False)):
        members = [i for i, z in enumerate(Z) if z[0] == xc]
        free = len(members)
        s = sum((1 if z[0] > xc else -1) for z in Z if z[0] != xc)
        check((abs(s) <= free) == inside, "n = 6 on a line: phi(Z) is the segment between the two middle points")

    # B5. n = 3 and n = 4: the same construction must give the geometric median (Brady and Chambers; Theorem 2)
    for n in (3, 4):
        for d in (2, 3):
            for rep in range(6):
                Z = rand_profile(rng, n, d, ("generic", "one in the middle", "generic")[rep % 3])
                check(dist(rule[n](Z), gm(Z)) < SAME, f"n={n}, d={d}: the rule of (2) equals the geometric median")

    # B6. the profile of section 5 (cosines 1, 1/4, 1/4, -3/4, -3/4) and the table of RESULT.md
    cs = [mpf(1), mpf(1) / 4, mpf(1) / 4, mpf(-3) / 4, mpf(-3) / 4]
    sg = [0, 1, -1, 1, -1]
    Z = [[c, s * mp.sqrt(1 - c * c)] for c, s in zip(cs, sg, strict=True)]
    check(dist(gm(Z), [mpf(0), mpf(0)]) < SAME, "section 5: the geometric median of the five unit vectors is 0")
    x = rule[5](Z)
    check(x[0] < 0 and abs(x[1]) < SAME and dist(x, [mpf(0), mpf(0)]) > mpf(10) ** -30, "section 5: the rule does not choose 0 there (eps = eps_5)")
    NOTES.append(f"B6: outcome for eps_5 = 1/{16 * 5 * khat(5)}: ({mp.nstr(x[0], 6)}, {mp.nstr(x[1], 3)})")
    for eps_text, expect in (("0.005", "-1.003e-9"), ("1000", "-1.979e-4"), ("100000", "-8.384e-3")):
        try:
            y = solve_rule(Z, mpf(eps_text))
            check(abs(y[0] - mpf(expect)) < mpf("0.002") * abs(mpf(expect)) and abs(y[1]) < mpf(10) ** -20, f"RESULT.md table, eps = {eps_text}: outcome {mp.nstr(y[0], 5)} (observation only for large eps)")
        except Undetermined:
            check(False, f"RESULT.md table, eps = {eps_text}: no outcome found")

    # B7. controls: wrong rules have to be caught by the same tests
    Zs = [rand_profile(rng, 5, 2) for _ in range(4)]
    mean = lambda Z: [sum(z[c] for z in Z) / len(Z) for c in range(len(Z[0]))]  # noqa: E731
    noticed(all(not axiom_failures(mean, Z, rng, ("maskin",)) for Z in Zs), "the mean is Maskin monotonic")
    check(all(not axiom_failures(mean, Z, rng, ("anonymity", "neutrality", "similarity")) for Z in Zs), "the mean is anonymous and neutral (the tester accepts a true statement)")
    dw = lambda Z: solve_rule(Z, mpf(0), "distance weights")  # noqa: E731
    noticed(all(not axiom_failures(dw, Z, rng, ("maskin",), True) for Z in Zs), "weights that depend on distances: Maskin monotonic")
    fp = lambda Z: solve_rule(Z, mpf(0), "fixed push")  # noqa: E731
    noticed(all(not axiom_failures(fp, Z, rng, ("neutrality",), True) for Z in Zs), "a fixed vector added to the forces: neutral")
    check(all(not axiom_failures(gm, Z, rng) for Z in Zs), "the geometric median passes all four tests")
    noticed(dist(gm(Z), [mpf(0), mpf(0)]) > mpf(10) ** -30, "the geometric median differs from the geometric median in section 5")
    NOTES.append(f"Part B took {time.time() - t0:.1f} s")


def write_records(directory: Path, good: list[dict]) -> None:
    """Own records for verify.py: good ones (expected: accepted) and wrong ones (expected: refused)."""
    directory.mkdir(parents=True, exist_ok=True)
    five = good[0]
    six = good[1]
    files: dict[str, object] = {}
    files["good_own_5_to_12.json"] = good
    files["good_own_five_turned.json"] = [{"voters": [[z[1], z[2], z[0]] for z in five["voters"]], "push": [five["push"][1], five["push"][2], five["push"][0]]}]
    w = json.loads(json.dumps(five))
    w["push"][0] += 1
    files["bad_push_first_plus_one.json"] = [w]
    w = json.loads(json.dumps(five))
    w["push"] = [-c for c in w["push"]]
    files["bad_push_negated.json"] = [w]
    w = json.loads(json.dumps(five))
    w["push"] = [2 * c for c in w["push"]]
    files["bad_push_doubled.json"] = [w]
    w = json.loads(json.dumps(five))
    w["voters"][0] = [-c for c in w["voters"][0]]
    files["bad_one_voter_negated.json"] = [w]
    w = json.loads(json.dumps(five))
    w["voters"][0], w["voters"][1] = [w["voters"][0][1], w["voters"][0][0], w["voters"][0][2]], w["voters"][1]
    files["bad_one_voter_coordinates_swapped.json"] = [w]
    w = json.loads(json.dumps(five))
    w["voters"] = [[float(c) for c in z] for z in w["voters"]]
    files["bad_floats_equal_to_the_integers.json"] = [w]
    w = json.loads(json.dumps(five))
    w["push"] = [float(c) for c in w["push"]]
    files["bad_push_as_floats.json"] = [w]
    w = json.loads(json.dumps(five))
    w["voters"][2][0] = True
    files["bad_a_boolean.json"] = [w]
    # six permutations of (2, 3, -5): equal length, sum 0, no two parallel, but threefold symmetry makes the forces balance
    perms = [list(p) for p in itertools.permutations((2, 3, -5))]
    files["bad_six_permutations_balance_push_zero.json"] = [{"voters": perms, "push": [0, 0, 0]}]
    files["bad_six_permutations_balance_push_made_up.json"] = [{"voters": perms, "push": [1, -1, 0]}]
    # equal lengths and sum 0, but two voters parallel: an opposite pair next to a triangle, and two equal triangles
    pts = eis_points(91)
    z0 = pts[0]
    tri = [z0, eis_mul(z0, (0, 1)), eis_mul(eis_mul(z0, (0, 1)), (0, 1))]
    turned = {eis_mul(z0, u) for u in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1))}
    v = next(p for p in pts if p not in turned)
    files["bad_opposite_pair_sum_zero.json"] = [{"voters": [eis_to_space(p) for p in tri + [v, (-v[0], -v[1])]], "push": [1, 2, -3]}]
    files["bad_two_triangles_on_top_of_each_other.json"] = [{"voters": [eis_to_space(p) for p in tri + tri], "push": [0, 0, 0]}]
    # equal length and sum 0 fail separately
    w = json.loads(json.dumps(five))
    w["voters"][0][0] += 1
    w["voters"][1][0] -= 1
    files["bad_sum_zero_but_lengths_differ.json"] = [w]
    files["bad_four_voters.json"] = [{"voters": [[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], "push": [0, 0, 0]}]
    files["bad_five_voters_on_a_line_repeated.json"] = [{"voters": [[1, 0], [1, 0], [-1, 0], [-1, 0], [0, 0]], "push": [0, 0]}]
    files["bad_dimension_one.json"] = [{"voters": [[1], [1], [-1], [-1], [1]], "push": [1]}]
    files["bad_good_then_bad.json"] = [five, {"voters": perms, "push": [0, 0, 0]}]
    files["bad_entry_is_a_list.json"] = [five["voters"]]
    files["bad_record_is_an_object.json"] = five
    files["bad_coordinate_too_large.json"] = [{"voters": [[10**5 * c for c in z] for z in five["voters"]], "push": [10**25 * c for c in five["push"]]}]
    files["bad_ragged_rows.json"] = [{"voters": five["voters"][:4] + [five["voters"][4][:2]], "push": five["push"]}]
    files["bad_extra_key_comment.json"] = [dict(five, note="x")]
    files["bad_push_one_coordinate_short.json"] = [{"voters": six["voters"], "push": six["push"][:2]}]
    for name, content in files.items():
        (directory / name).write_text(json.dumps(content) + "\n")
    text = json.dumps([five])
    (directory / "bad_cut_off.json").write_text(text[: len(text) // 2])
    (directory / "bad_key_given_twice.json").write_text('[{"voters": [[9, 9, 9]], ' + json.dumps(five)[1:] + "]\n")
    (directory / "bad_nan.json").write_text(json.dumps([five]).replace(str(five["push"][0]), "NaN", 1) + "\n")
    (directory / "bad_exponent_notation.json").write_text(json.dumps([five]).replace(str(five["voters"][0][0]), str(five["voters"][0][0]) + "e0", 1) + "\n")
    (directory / "bad_empty_file.json").write_text("")


def main(argv: list[str]) -> int:
    t0 = time.time()
    rng = random.Random(20270101)
    records_dir = Path(argv[argv.index("--records") + 1]) if "--records" in argv else None
    parts = [
        ("A1 bound (3)", lambda: part_A1_bound_3(rng)),
        ("A2 Lemma 1", lambda: part_A2_lemma1(rng)),
        ("A4 Lemmas 4 and 5", lambda: part_A4_lemma4_lemma5(rng)),
        ("A5 examples", lambda: part_A5_examples(rng, records_dir)),
        ("A6 three and four vectors", lambda: part_A6_three_and_four(rng)),
        ("A7 Theorem 2, collinear Z_r", lambda: part_A7_theorem2_collinear_criterion(rng)),
        ("A8 Theorems 3 and 4", lambda: part_A8_theorem3_and_4(rng)),
        ("B the rule in 60 digits", lambda: part_B(rng)),
    ]
    for name, run in parts:
        before, t1 = CHECKS, time.time()
        run()
        print(f"{name}: {CHECKS - before} checks, {time.time() - t1:.1f} s")
    for note in NOTES:
        print("note:", note)
    print(f"{CHECKS} checks, {len(FAILS)} failed, {time.time() - t0:.1f} s")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
