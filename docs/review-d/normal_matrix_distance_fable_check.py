"""Independent check of the steps of problems/normal_matrix_distance/PROOF.md, written for a review.

Run from the repo root:
    uv run python docs/review-d/normal_matrix_distance_fable_check.py

The proof says: there is one constant c > 0 with dist(A)^2 <= (1 - c) dep(A)^2 for every complex n x n matrix A,
where dist is the Frobenius distance to the normal matrices and dep is Henrici's departure from normality; and
the largest such c is at most 3/8 (a matrix of order 5), with dist^2 = dep^2/2 for order 2.

What this program does. It computes both sides of the identities and inequalities that the proof uses, from the
definitions, on examples, with exact arithmetic only (int and fractions.Fraction; complex numbers are pairs of
rationals). Every asserted line is exact. It also puts wrong variants into the statements (a changed constant, a
dropped condition, a changed formula); a wrong variant that is NOT noticed counts as a failure. A short part at
the end uses floating point; it is labelled "evidence only", asserts nothing and is not counted.

What it cannot do. Theorem 1 is a statement for all n with a constant that was not worked out, so no finite
computation checks it. The construction of section 4.2 (singular vectors inside cells) and the exponentials of
section 5 are not carried out here; their algebra is checked with rational unitary matrices and rational
stand-ins for the functions gamma and k. The certificate for 3/8 is read from
problems/normal_matrix_distance/result.json and checked again with code written for this file.

Nothing is imported from the repository. Standard library only.
"""

from __future__ import annotations

import cmath
import json
import math
import random
import sys
from fractions import Fraction as Fr
from math import gcd, isqrt

CHECKS = 0
FAILS = 0


def check(name: str, ok: bool) -> None:
    global CHECKS, FAILS
    CHECKS += 1
    if not ok:
        FAILS += 1
    print(("ok   " if ok else "FAIL ") + name)


def variant(name: str, noticed: bool) -> None:
    global CHECKS, FAILS
    CHECKS += 1
    if not noticed:
        FAILS += 1
    print(("ok   wrong variant noticed: " if noticed else "FAIL wrong variant NOT noticed: ") + name)


# ----------------------------------------------------------------------------------------------------------
# Exact complex numbers (pairs of Fractions) and exact complex matrices (integer numerators, one denominator)
# ----------------------------------------------------------------------------------------------------------


def cpair(z):
    if isinstance(z, tuple):
        return (Fr(z[0]), Fr(z[1]))
    return (Fr(z), Fr(0))


def cadd(z, w):
    return (z[0] + w[0], z[1] + w[1])


def csub(z, w):
    return (z[0] - w[0], z[1] - w[1])


def cmul(z, w):
    return (z[0] * w[0] - z[1] * w[1], z[0] * w[1] + z[1] * w[0])


def cconj(z):
    return (z[0], -z[1])


def cabs2(z):
    return z[0] * z[0] + z[1] * z[1]


def csum(items):
    total = (Fr(0), Fr(0))
    for z in items:
        total = cadd(total, z)
    return total


def cdiv(z, w):
    n = cabs2(w)
    return ((z[0] * w[0] + z[1] * w[1]) / n, (z[1] * w[0] - z[0] * w[1]) / n)


def lcm(a: int, b: int) -> int:
    return a // gcd(a, b) * b


class GM:
    """A complex matrix with rational entries: (re + i im)/den, in lowest terms, so equal matrices have equal fields."""

    __slots__ = ("r", "c", "re", "im", "den")

    def __init__(self, re, im, den=1):
        g = den
        for row in re:
            for v in row:
                g = gcd(g, v)
        for row in im:
            for v in row:
                g = gcd(g, v)
        if g > 1:
            re = [[v // g for v in row] for row in re]
            im = [[v // g for v in row] for row in im]
            den //= g
        self.r, self.c, self.re, self.im, self.den = len(re), len(re[0]), re, im, den

    def __eq__(self, o):
        return self.den == o.den and self.re == o.re and self.im == o.im

    def __add__(self, o):
        d = lcm(self.den, o.den)
        a, b = d // self.den, d // o.den
        return GM(
            [[x * a + y * b for x, y in zip(p, q)] for p, q in zip(self.re, o.re)],
            [[x * a + y * b for x, y in zip(p, q)] for p, q in zip(self.im, o.im)],
            d,
        )

    def __neg__(self):
        return GM([[-x for x in p] for p in self.re], [[-x for x in p] for p in self.im], self.den)

    def __sub__(self, o):
        return self + (-o)

    def __matmul__(self, o):
        k, c = self.c, o.c
        ocr = [[o.re[t][j] for t in range(k)] for j in range(c)]
        oci = [[o.im[t][j] for t in range(k)] for j in range(c)]
        re, im = [], []
        for i in range(self.r):
            ar, ai = self.re[i], self.im[i]
            rr, ri = [], []
            for j in range(c):
                br, bi = ocr[j], oci[j]
                x = y = 0
                for t in range(k):
                    p, q, u, v = ar[t], ai[t], br[t], bi[t]
                    x += p * u - q * v
                    y += p * v + q * u
                rr.append(x)
                ri.append(y)
            re.append(rr)
            im.append(ri)
        return GM(re, im, self.den * o.den)

    def scale(self, z):
        a, b = cpair(z)
        d = lcm(a.denominator, b.denominator)
        p, q = int(a * d), int(b * d)
        return GM(
            [[x * p - y * q for x, y in zip(rr, ri)] for rr, ri in zip(self.re, self.im)],
            [[x * q + y * p for x, y in zip(rr, ri)] for rr, ri in zip(self.re, self.im)],
            self.den * d,
        )

    def H(self):
        return GM(
            [[self.re[i][j] for i in range(self.r)] for j in range(self.c)],
            [[-self.im[i][j] for i in range(self.r)] for j in range(self.c)],
            self.den,
        )

    def at(self, i, j):
        return (Fr(self.re[i][j], self.den), Fr(self.im[i][j], self.den))

    def fro2(self) -> Fr:
        return Fr(sum(v * v for row in self.re for v in row) + sum(v * v for row in self.im for v in row), self.den * self.den)

    def tr(self):
        return (Fr(sum(self.re[i][i] for i in range(self.r)), self.den), Fr(sum(self.im[i][i] for i in range(self.r)), self.den))

    def part(self, keep):
        return GM(
            [[self.re[i][j] if keep(i, j) else 0 for j in range(self.c)] for i in range(self.r)],
            [[self.im[i][j] if keep(i, j) else 0 for j in range(self.c)] for i in range(self.r)],
            self.den,
        )

    def is_zero(self):
        return all(v == 0 for row in self.re for v in row) and all(v == 0 for row in self.im for v in row)


def mat(r, c, fn) -> GM:
    """fn(i, j) is an int, a Fraction or a pair (re, im)."""
    den, pairs = 1, []
    for i in range(r):
        row = []
        for j in range(c):
            a, b = cpair(fn(i, j))
            den = lcm(den, lcm(a.denominator, b.denominator))
            row.append((a, b))
        pairs.append(row)
    return GM([[int(a * den) for a, _ in row] for row in pairs], [[int(b * den) for _, b in row] for row in pairs], den)


def ident(n):
    return mat(n, n, lambda i, j: 1 if i == j else 0)


def from_rows(rows):
    return mat(len(rows), len(rows[0]), lambda i, j: rows[i][j])


def diag_of(values):
    return mat(len(values), len(values), lambda i, j: values[i] if i == j else 0)


def had(x: GM, fn) -> GM:
    """Entrywise product with the numbers fn(i, j)."""
    return mat(x.r, x.c, lambda i, j: cmul(x.at(i, j), cpair(fn(i, j))))


def upper(x):  # Delta: the strictly upper triangular part
    return x.part(lambda i, j: j > i)


def lower(x):
    return x.part(lambda i, j: j < i)


def dg(x):
    return x.part(lambda i, j: i == j)


def comm(a, b):
    return a @ b - b @ a


def inner(x: GM, y: GM) -> Fr:
    """<X,Y> = Re tr(Y*X)."""
    s = 0
    for i in range(x.r):
        for j in range(x.c):
            s += x.re[i][j] * y.re[i][j] + x.im[i][j] * y.im[i][j]
    return Fr(s, x.den * y.den)


def s4(x):  # ||X||_4^4 = tr((X*X)^2)
    p = x.H() @ x
    return (p @ p).tr()[0]


def s8(x):  # ||X||_8^8 = tr((X*X)^4)
    p = x.H() @ x
    q = p @ p
    return (q @ q).tr()[0]


def householder(v) -> GM:
    """1 - 2 v v*/(v*v) for a vector of pairs of integers: a unitary matrix with rational entries."""
    n = len(v)
    nv = sum(a * a + b * b for a, b in v)
    re = [[(nv if i == j else 0) - 2 * (v[i][0] * v[j][0] + v[i][1] * v[j][1]) for j in range(n)] for i in range(n)]
    im = [[-2 * (v[i][1] * v[j][0] - v[i][0] * v[j][1]) for j in range(n)] for i in range(n)]
    return GM(re, im, nv)


UNITS = [(1, 0), (0, 1), (-1, 0), (0, -1), (Fr(3, 5), Fr(4, 5)), (Fr(-5, 13), Fr(12, 13))]


def rand_unitary(rng, n, k=2) -> GM:
    u = diag_of([rng.choice(UNITS) for _ in range(n)])
    if n == 1:
        return u
    for _ in range(k):
        while True:
            v = [(rng.randint(-2, 2), rng.randint(-2, 2)) for _ in range(n)]
            if sum(1 for a, b in v if a or b) >= 2:
                break
        u = u @ householder(v)
    return u


def embed(small: GM, coords, n) -> GM:
    """The n x n matrix that is `small` on the coordinates `coords` and the identity elsewhere."""
    pos = {c: k for k, c in enumerate(coords)}
    return mat(n, n, lambda i, j: small.at(pos[i], pos[j]) if i in pos and j in pos else (1 if i == j else 0))


def rand_g(rng, r, c, size=3) -> GM:
    return mat(r, c, lambda i, j: (rng.randint(-size, size), rng.randint(-size, size)))


def rank(x: GM) -> int:
    """Rank over the complex numbers, from the real 2r x 2c matrix [[Re, -Im], [Im, Re]], by exact elimination."""
    rows = [[Fr(v) for v in x.re[i]] + [Fr(-v) for v in x.im[i]] for i in range(x.r)]
    rows += [[Fr(v) for v in x.im[i]] + [Fr(v) for v in x.re[i]] for i in range(x.r)]
    rk, col, ncols = 0, 0, 2 * x.c
    while rk < len(rows) and col < ncols:
        piv = next((i for i in range(rk, len(rows)) if rows[i][col] != 0), None)
        if piv is None:
            col += 1
            continue
        rows[rk], rows[piv] = rows[piv], rows[rk]
        for i in range(rk + 1, len(rows)):
            if rows[i][col] != 0:
                f = rows[i][col] / rows[rk][col]
                rows[i] = [a - f * b for a, b in zip(rows[i], rows[rk])]
        rk += 1
        col += 1
    return rk // 2


def charpoly(a: GM):
    """Coefficients of det(x - A), from x^n down to the constant, by the Faddeev-LeVerrier recursion (exact)."""
    n = a.r
    one = ident(n)
    m, coeffs = one, [(Fr(1), Fr(0))]
    for k in range(1, n + 1):
        am = a @ m
        t = am.tr()
        c = (-t[0] / k, -t[1] / k)
        coeffs.append(c)
        m = am + one.scale(c)
    return coeffs


def poly_from_roots(roots):
    p = [(Fr(1), Fr(0))]
    for root in roots:
        root = cpair(root)
        q = p + [(Fr(0), Fr(0))]
        for k in range(len(p)):
            q[k + 1] = csub(q[k + 1], cmul(p[k], root))
        p = q
    return p


def le_sqrt2(a: Fr, p: int, q: int, b: Fr) -> bool:
    """a <= (p + q sqrt 2) b, exactly, for b >= 0 and q > 0."""
    t = a - p * b
    return t <= 0 or t * t <= 2 * q * q * b * b


def fsqrt(q: Fr):
    """The rational square root of a Fraction, or None."""
    if q < 0:
        return None
    a, b = isqrt(q.numerator), isqrt(q.denominator)
    return Fr(a, b) if a * a == q.numerator and b * b == q.denominator else None


# ----------------------------------------------------------------------------------------------------------
# Section 1.1: formula (1.1), Schur form, edge cases
# ----------------------------------------------------------------------------------------------------------


def section_1_1(rng):
    ok_unit = ok_11 = ok_best = True
    wrong_seen = False
    for _ in range(12):
        n = rng.randint(2, 4)
        a, u = rand_g(rng, n, n), rand_unitary(rng, n)
        ok_unit &= u.H() @ u == ident(n)
        b = u.H() @ a @ u
        m = dg(b)
        normal = u @ m @ u.H()
        d0 = (a - normal).fro2()
        ok_11 &= normal @ normal.H() == normal.H() @ normal and d0 == a.fro2() - m.fro2()
        e = mat(n, n, lambda i, j: (rng.randint(1, 3), rng.randint(-2, 2)) if i == j else 0)
        ok_best &= (a - u @ (m + e) @ u.H()).fro2() == d0 + e.fro2()
        if (a - u @ dg(a) @ u.H()).fro2() != d0:
            wrong_seen = True
    check("1.1 the matrices built from reflections are unitary (12 examples, orders 2 to 4)", ok_unit)
    check("1.1 (1.1): ||A - U diag(U*AU) U*||^2 = ||A||^2 - ||diag(U*AU)||^2, and U M U* is normal", ok_11)
    check("1.1 (1.1): another diagonal M + E in place of diag(U*AU) adds exactly ||E||^2 to the squared distance", ok_best)
    variant("(1.1) with the diagonal of A in place of the diagonal of U*AU", wrong_seen)

    ok_schur = ok_normal = True
    for n in (1, 2, 3, 3, 4, 4):
        d = [(rng.randint(-3, 3), rng.randint(-3, 3)) for _ in range(n)]
        if n >= 3:
            d[1] = d[0]  # a repeated eigenvalue
        dm = diag_of(d)
        for kind in ("general", "normal", "nilpotent"):
            t = upper(rand_g(rng, n, n)) if kind != "normal" else mat(n, n, lambda i, j: 0)
            dd = dm if kind != "nilpotent" else mat(n, n, lambda i, j: 0)
            v = rand_unitary(rng, n)
            a = v @ (dd + t) @ v.H()
            eig = d if kind != "nilpotent" else [(0, 0)] * n
            ok_schur &= charpoly(a) == poly_from_roots(eig)  # the eigenvalues of A, with multiplicity, are the d_i
            dep2 = a.fro2() - sum(cabs2(cpair(z)) for z in eig)
            ok_schur &= dep2 == t.fro2() and inner(dd, t) == 0 and a.fro2() == dd.fro2() + t.fro2()
            is_normal = a @ a.H() == a.H() @ a
            ok_normal &= is_normal == (dep2 == 0) == t.is_zero()
    check("1.1 Schur form A = V(D+T)V*: det(x - A) = prod (x - d_i), dep(A)^2 = ||T||^2, <D,T> = 0 (orders 1 to 4, repeated eigenvalues, nilpotent A)", ok_schur)
    check("1.1 on the same examples A is normal exactly when dep(A) = 0 (then dist = 0 = dep, also for n = 1)", ok_normal)


# ----------------------------------------------------------------------------------------------------------
# Section 1.2: multipliers
# ----------------------------------------------------------------------------------------------------------

IPOW = [(1, 0), (0, 1), (-1, 0), (0, -1)]


def tau(x: Fr) -> Fr:
    return max(1 - abs(x), Fr(0))


def section_1_2(rng):
    # A measure nu with finitely many atoms xi_k = (pi/2)(a_k + i b_k) and eigenvalues d_j that are Gaussian integers:
    # exp(i Re(conj(xi) z)) = i^(a x + b y) for z = x + iy, so everything is rational.
    ok_avg = ok_norm = True
    for _ in range(6):
        n = rng.randint(2, 4)
        d = [(rng.randint(-3, 3), rng.randint(-3, 3)) for _ in range(n)]
        freqs = [(rng.randint(0, 3), rng.randint(0, 3)) for _ in range(3)]
        mags = [Fr(rng.randint(1, 5), rng.randint(1, 4)) for _ in freqs]
        coef = [cmul((m, Fr(0)), cpair(IPOW[rng.randint(0, 3)])) for m in mags]

        def phi(x, y):
            total = (Fr(0), Fr(0))
            for (fa, fb), c in zip(freqs, coef):
                total = cadd(total, cmul(c, cpair(IPOW[(fa * x + fb * y) % 4])))
            return total

        x = rand_g(rng, n, n)
        left = had(x, lambda i, j: phi(d[i][0] - d[j][0], d[i][1] - d[j][1]))
        right = mat(n, n, lambda i, j: 0)
        for (fa, fb), c in zip(freqs, coef):
            v = diag_of([IPOW[(fa * dx + fb * dy) % 4] for dx, dy in d])
            right = right + (v @ x @ v.H()).scale(c)
        ok_avg &= left == right
        tv = sum(mags)
        ok_norm &= left.fro2() <= tv**2 * x.fro2() and s4(left) <= tv**4 * s4(x) and s8(left) <= tv**8 * s8(x)
    check("1.2 phi o X = sum over the atoms of nu of V X V* for a measure with three atoms (6 examples)", ok_avg)
    check("1.2 (1.2): ||phi o X||_p <= ||phi||_A ||X||_p for p = 2, 4, 8 on these examples", ok_norm)

    # Wrong variant: sup |phi| in place of ||phi||_A.  d = 0, 1, 2, 3 and phi = (1, 1, 1, -1) on the differences mod 4.
    f = [1, 1, 1, -1]
    coeffs = []
    for k in range(4):
        total = (Fr(0), Fr(0))
        for m in range(4):
            total = cadd(total, cmul((Fr(f[m]), Fr(0)), cpair(IPOW[(-k * m) % 4])))
        coeffs.append((total[0] / 4, total[1] / 4))
    rebuilt = all(
        csum(cmul(coeffs[k], cpair(IPOW[(k * m) % 4])) for k in range(4)) == (Fr(f[m]), Fr(0)) for m in range(4)
    )
    tv_is_2 = all(cabs2(c) == Fr(1, 4) for c in coeffs)  # four atoms of mass 1/2 each
    x = mat(4, 4, lambda i, j: f[(i - j) % 4])
    fx = had(x, lambda i, j: f[(i - j) % 4])
    check("1.2 the example for the next line: phi has four atoms of mass 1/2, and ||phi o X||_4^4 = 256 <= 2^4 * 64", rebuilt and tv_is_2 and s4(fx) == 256 and s4(x) == 64)
    variant("(1.2) with sup |phi| = 1 in place of ||phi||_A = 2 (order 4, p = 4)", s4(fx) > 1 * s4(x))

    # 1.2 (c): the pointwise facts behind (1.3), without the factor e(x) > 0, and the last numbers.
    ok_split = ok_deriv = True
    bad_deriv = False
    for _ in range(400):
        lam = Fr(1, rng.randint(1, 100))
        x, y = Fr(rng.randint(-600, 600), rng.randint(1, 7)), Fr(rng.randint(-600, 600), rng.randint(1, 7))
        tx, ty = tau(lam * x), tau(lam * y)
        ok_split &= 1 - tx * ty == (1 - tx) + tx * (1 - ty) and 1 - tx == min(lam * abs(x), Fr(1))
        if lam * abs(x) < 1:
            size = lam * abs(1 - x * x)  # |f'|/e where f = lam |x| e
        elif lam * abs(x) > 1:
            size = abs(x)  # |f'|/e where f = e
        else:
            continue
        ok_deriv &= size <= lam * (1 + x * x) and min(lam * abs(x), Fr(1)) <= lam * abs(x)
        if size > lam:
            bad_deriv = True
    check("1.2 (c): 1 - tau(lx) tau(ly) = (1 - tau(lx)) + tau(lx)(1 - tau(ly)) and 1 - tau(lx) = min(l|x|, 1) (400 points)", ok_split)
    check("1.2 (c): |f| <= l |x| e and |f'| <= l (1 + x^2) e on both pieces (the same points)", ok_deriv)
    variant("1.2 (c) with |f'| <= l e, the term x^2 dropped", bad_deriv)
    # 2 ||f||_A <= l (2 (13/4) sqrt(pi))^(1/2) < 3.4 l < K_1 l: (13/2)^2 pi < 3.4^4, with pi < 22/7.
    check("1.2 (1.3): 1/2 + 11/4 = 13/4, (13/2)^2 * 22/7 < (17/5)^4 and 17/5 < 7/2 = K_1", Fr(1, 2) + Fr(11, 4) == Fr(13, 4) and Fr(13, 2) ** 2 * Fr(22, 7) < Fr(17, 5) ** 4 and Fr(17, 5) < Fr(7, 2))
    variant("1.2 (1.3) with (2 (13/4) sqrt(pi))^(1/2) < 3 in place of < 3.4 (false, as pi > 3)", Fr(13, 2) ** 2 * 3 > Fr(3) ** 4)


# ----------------------------------------------------------------------------------------------------------
# Section 1.3: triangular truncation
# ----------------------------------------------------------------------------------------------------------


def h_map(x):  # H(X) = i (Delta(X) - Delta'(X))
    return (upper(x) - lower(x)).scale((0, 1))


def hilbert_like(n):  # X_ij = i/(i - j), Hermitian with zero diagonal
    return mat(n, n, lambda i, j: (0, Fr(1, i - j)) if i != j else 0)


def section_1_3(rng):
    herm = [hilbert_like(n) for n in (2, 3, 4, 5, 6, 7, 12, 24)]
    for _ in range(10):
        n = rng.randint(2, 5)
        b = rand_g(rng, n, n)
        herm.append((b + b.H()).part(lambda i, j: i != j))
    ok_15 = ok_h = True
    sign_variant = h4_variant = False
    for x in herm:
        w, y = upper(x), h_map(x)
        ok_15 &= x == w + w.H() and y == (w - w.H()).scale((0, 1)) and y == y.H()
        z = x @ y + y @ x
        ok_15 &= z == z.H() and dg(z).is_zero() and z == (w @ w - w.H() @ w.H()).scale((0, 2))
        ok_15 &= y @ y == x @ x + h_map(z)
        if y @ y != x @ x - h_map(z):
            sign_variant = True
        ok_h &= y.fro2() == x.fro2() and le_sqrt2(s4(y), 17, 12, s4(x)) and s8(y) <= Fr(51, 10) ** 8 * s8(x)
        if s4(y) > s4(x):
            h4_variant = True
    check("1.3 (1.5): Y^2 = X^2 + H(XY + YX) with Y = H(X), and XY + YX = 2i(W^2 - W*^2) is Hermitian with zero diagonal (18 matrices, orders up to 24)", ok_15)
    check("1.3 h_2 = 1, ||H(X)||_4 <= (1 + sqrt 2) ||X||_4 and ||H(X)||_8 <= 5.1 ||X||_8 on the same matrices", ok_h)
    variant("(1.5) with the sign changed, Y^2 = X^2 - H(XY + YX)", sign_variant)
    variant("h_4 = 1, that is ||H(X)||_4 <= ||X||_4 (fails for X_ij = i/(i - j) of order 4)", h4_variant)
    # h_2p <= h_p + (1 + h_p^2)^(1/2): h_4 <= 1 + sqrt 2 and h_8 <= (1 + sqrt 2) + (4 + 2 sqrt 2)^(1/2) < 5.1.
    # (5.1 - 1 - sqrt 2)^2 > 4 + 2 sqrt 2  <=>  4.1^2 + 2 - 4 > (2 + 8.2) sqrt 2  <=>  14.81^2 > 2 * 10.2^2.
    check("1.3 the numbers: (1 + sqrt 2)^4 = 17 + 12 sqrt 2 and h_8 < 5.1 from the recursion", (17 * 17 - 2 * 12 * 12 == 1) and Fr(1481, 100) ** 2 > 2 * Fr(102, 10) ** 2)

    ok_delta = ok_dual = True
    contractive_variant = False
    general = []
    for _ in range(10):
        n = rng.randint(2, 5)
        general.append(rand_g(rng, n, n))
    general += [hilbert_like(n).scale((0, 1)) for n in (4, 6, 16)]
    general += [mat(n, n, lambda i, j: Fr(1, i - j) if i != j else Fr(1, i + 1)) + upper(hilbert_like(n)) for n in (9, 20)]
    general.append(from_rows([[0, -1, 2, 2], [-1, 1, 2, 2], [0, 0, 1, -2], [0, 0, -1, 0]]))
    for x in general:
        x0 = x - dg(x)
        dx = upper(x)
        ok_delta &= (x0 - h_map(x0).scale((0, 1))).scale(Fr(1, 2)) == dx
        ok_delta &= dg(x).fro2() <= x.fro2() and s4(dg(x)) <= s4(x) and s8(dg(x)) <= s8(x)
        ok_delta &= dx.fro2() <= 9 * x.fro2() and le_sqrt2(s4(dx), 577, 408, s4(x)) and s8(dx) <= Fr(56, 5) ** 8 * s8(x)
        y = rand_g(rng, x.r, x.c)
        ok_dual &= inner(dx, y) == inner(x, upper(y))
        if s4(dx) > s4(x):
            contractive_variant = True
    check("1.3 Delta(X) = (X_0 - iH(X_0))/2, ||diag X||_p <= ||X||_p and ||Delta(X)||_p <= (1 + 2h_p) ||X||_p for p = 2, 4, 8 (16 matrices, orders up to 20)", ok_delta)
    check("1.3 <Delta(X),Y> = <X,Delta(Y)> (the duality that gives p = 4/3)", ok_dual)
    variant("(1.4) with C_4 = 1, that is ||Delta(X)||_4 <= ||X||_4 (fails for an integer matrix of order 4)", contractive_variant)


# ----------------------------------------------------------------------------------------------------------
# Section 1.4: commutators with D and D*
# ----------------------------------------------------------------------------------------------------------

# Points whose differences all have a rational absolute value: five on the real axis and 3 + 4i.
RATIONAL_POINTS = [(Fr(0), Fr(0)), (Fr(3), Fr(0)), (Fr(6), Fr(0)), (Fr(-9, 2), Fr(0)), (Fr(21, 2), Fr(0)), (Fr(3), Fr(4))]


def section_1_4(rng):
    def s_of(z):  # conj(z)/|z|, or 0 for z = 0
        if z == (0, 0):
            return (Fr(0), Fr(0))
        m = fsqrt(cabs2(z))
        return (z[0] / m, -z[1] / m)

    ok_entries = ok_16 = ok_step = True
    for trial in range(14):
        n = rng.randint(2, 5) if trial < 12 else 12
        d = [rng.choice(RATIONAL_POINTS) for _ in range(n)]
        dm = diag_of(d)
        x = rand_g(rng, n, n)
        y, ys = comm(dm, x), comm(dm.H(), x)
        ok_entries &= y == had(x, lambda i, j: csub(d[i], d[j])) and ys == had(x, lambda i, j: cconj(csub(d[i], d[j])))
        ok_entries &= ys == had(y, lambda i, j: cmul(s_of(csub(d[i], d[j])), s_of(csub(d[i], d[j]))))
        # pi^2 C_p^2 >= 9 * 9 = 81, as pi > 3 and C_p = 1 + 2h_p >= 3.
        ok_16 &= ys.fro2() == y.fro2() and s4(ys) <= 81**4 * s4(y) and s8(ys) <= 81**8 * s8(y)
        one = had(y, lambda i, j: cconj(s_of(csub(d[i], d[j]))))  # the factors (d_i - d_j)/|d_i - d_j|
        ok_step &= one.fro2() == y.fro2() and s4(one) <= 9**4 * s4(y) and s8(one) <= 9**8 * s8(y)
    check("1.4 [D,X]_ij = (d_i - d_j) X_ij, [D*,X]_ij = conj(d_i - d_j) X_ij = s(d_i - d_j)^2 [D,X]_ij (14 examples, orders up to 12, repeated eigenvalues)", ok_entries)
    check("1.4 (1.6) for p = 2, 4, 8 on these examples (with 81 <= pi^2 C_p^2), and the bound pi C_p >= 9 for one factor", ok_16 and ok_step)
    d = [(Fr(3), Fr(4)), (Fr(6), Fr(0)), (Fr(3), Fr(0)), (Fr(0), Fr(0))]
    x = from_rows([[(2, -1), (-1, 1), (-2, 0), (-1, 1)], [(-1, 1), (-2, 0), (2, 2), (0, 2)], [(2, 2), (-1, -2), (-1, -1), (-2, 2)], [(-1, 1), (-1, 2), (-1, -2), (1, 0)]])
    dm = diag_of(d)
    variant("(1.6) with the constant 1 for p = 4 (fails for d = 3+4i, 6, 3, 0)", s4(comm(dm.H(), x)) > s4(comm(dm, x)))

    # The matrix sgn(a_i - a_j) Z_ij is the strictly lower part of Z minus the strictly upper part, after the renumbering.
    ok_sign = True
    used = 0
    for _ in range(40):
        n = rng.randint(2, 6)
        d = [(rng.randint(-3, 3), rng.randint(-3, 3)) for _ in range(n)]
        if n >= 3:
            d[2] = d[0]
        co, si = rng.choice([(Fr(3, 5), Fr(4, 5)), (Fr(5, 13), Fr(-12, 13)), (Fr(-8, 17), Fr(15, 17)), (Fr(20, 29), Fr(21, 29))])
        a = [co * dx + si * dy for dx, dy in d]  # Re(exp(-i theta) d_j) with exp(i theta) = co + i si
        if any(a[i] == a[j] and d[i] != d[j] for i in range(n) for j in range(n)):
            continue  # one of the finitely many excluded theta
        used += 1
        z = rand_g(rng, n, n).part(lambda i, j: d[i] != d[j])
        signed = had(z, lambda i, j: (a[i] > a[j]) - (a[i] < a[j]))
        order = sorted(range(n), key=lambda i: a[i])  # a does not fall along the renumbering
        renum = lambda m: mat(n, n, lambda k, l: m.at(order[k], order[l]))  # noqa: E731
        ok_sign &= renum(signed) == lower(renum(z)) - upper(renum(z))
    check(f"1.4 sgn(a_i - a_j) Z_ij is the lower part minus the upper part after renumbering ({used} examples with repeated d_i)", ok_sign and used >= 20)
    # With real d_i the factor (d_i - d_j)/|d_i - d_j| is the sign, so "norm at most 1 for one factor" is the variant h_4 = 1 above.
    hx = hilbert_like(4)
    signed = had(hx, lambda i, j: (i > j) - (i < j))
    variant("1.4: one factor (d_i - d_j)/|d_i - d_j| with norm at most 1 for p = 4 (fails for d = 1, 2, 3, 4)", s4(signed) > s4(hx))


# ----------------------------------------------------------------------------------------------------------
# Section 2: good scales, Lemma 1, Lemma 2
# ----------------------------------------------------------------------------------------------------------

BIG_L = 450
GAMMA = 225


def scale_table(s, big_l=BIG_L, gamma=GAMMA):
    """For every scale h = L^m near the list s of positive singular values: the quantities of section 2, from the definitions."""
    m_hi = 0
    while Fr(big_l) ** m_hi <= max(s):
        m_hi += 1
    while Fr(big_l) ** (m_hi - 1) > max(s):
        m_hi -= 1  # now L^(m_hi - 1) <= max(s) < L^m_hi
    m_lo = m_hi
    while Fr(big_l) ** m_lo > min(s):
        m_lo -= 1  # L^m_lo <= min(s)
    table = {}
    for m in range(m_lo - 3, m_hi + 3):
        h = Fr(big_l) ** m
        t = sum(v for v in s if v >= h)
        t_up = sum(v for v in s if v >= big_l * h)
        members = [v for v in s if h <= v < big_l * h]
        table[m] = {
            "h": h, "t": t, "t_up": t_up, "members": members, "n": len(members), "t_h": sum(members),
            "mu": h * sum(members), "sq": sum(v * v for v in members), "good": t > 0 and t >= gamma * t_up,
        }
    return table


def singular_value_lists(rng):
    lists = [[Fr(450)] + [Fr(449)] * 230, [Fr(1)] + [Fr(449, 450)] * 230, [Fr(450), Fr(450)] + [Fr(400)] * 600, [Fr(1)], [Fr(449)], [Fr(450), Fr(1)], [Fr(1, 450)] * 300 + [Fr(1)], [Fr(202500), Fr(450), Fr(1), Fr(1, 450)]]
    lists.append([Fr(1, 3)] * 5 + [Fr(1, 500)] * 400 + [Fr(1, 300000)] * 50)
    for _ in range(60):
        k = rng.randint(1, 30)
        lists.append([Fr(rng.randint(1, 100000), rng.choice([1, 7, 450, 9000, 202500, 91125000])) for _ in range(k)])
    return lists


def section_2(rng):
    ok_finite = ok_21 = ok_22 = ok_all = ok_chain = ok_lemma1 = True
    bad_const = bad_21 = False
    two_good = 0
    all_lists = singular_value_lists(rng)
    for s in all_lists:
        table = scale_table(s)
        total_sq = sum(v * v for v in s)
        good = [m for m in table if table[m]["good"]]
        two_good += len(good) >= 2
        ok_finite &= bool(good) and all(not table[m]["good"] for m in table if table[m]["h"] > max(s) or BIG_L * table[m]["h"] <= min(s))
        ok_finite &= sum(table[m]["n"] for m in table) == len(s)  # every s_j lies in exactly one J_h
        top = max(m for m in table if table[m]["t"] > 0)
        ok_finite &= table[top]["good"]
        mu = sum(table[m]["mu"] for m in good)
        for m, row in table.items():
            h = row["h"]
            ok_all &= row["t_h"] == row["t"] - row["t_up"] and h * h * row["n"] <= row["mu"] <= row["sq"] <= BIG_L * row["mu"]
            if row["good"]:
                ok_21 &= row["t_h"] > 0 and row["t"] <= 2 * row["t_h"] and row["t_up"] * (GAMMA - 1) <= row["t_h"]
            elif row["t"] > 0:
                if row["t"] > 2 * row["t_h"]:
                    bad_21 = True
                k = 1
                while not table[m + k]["good"]:
                    k += 1
                star = table[m + k]
                ok_chain &= row["t"] <= GAMMA**k * star["t"] and row["sq"] <= 2 * BIG_L * Fr(1, 2**k) * star["mu"]
        ok_22 &= mu <= total_sq
        ok_lemma1 &= 3 * BIG_L * mu >= total_sq
        if 100 * mu < total_sq:
            bad_const = True
    check(f"2 finitely many good scales, the largest scale with t > 0 is good, the J_h are a partition ({len(all_lists)} lists, {two_good} with two or more good scales)", ok_finite and two_good >= 2)
    check("2 (2.1): t(h) <= 2 t_h and t(Lh) <= t_h/(Gamma - 1) at every good scale", ok_21)
    check("2 (2.2): h^2 n_h <= mu_h <= sum of s_j^2 over J_h <= L mu_h at every scale, and the sum of mu_h over the good scales is at most sum s_j^2", ok_all and ok_22)
    check("2 Lemma 1, proof: a scale that is not good carries at most 2L 2^(-k) mu_(h*) of sum s_j^2", ok_chain)
    check("2 Lemma 1: mu >= (sum s_j^2)/(3L) = (sum s_j^2)/1350", ok_lemma1)
    variant("Lemma 1 with the constant 1/100 in place of 1/1350", bad_const)
    variant("(2.1) without the condition that h is good", bad_21)

    # Lemma 2 for T = diag(s), V and V' signed permutations, X = a times a partial isometry of rank r (all norms known exactly).
    ok_l2 = True
    bad_l2 = False
    cases = 0
    for s in ([Fr(449), Fr(448), Fr(3), Fr(2)], [Fr(450), Fr(449), Fr(20)], [Fr(450), Fr(1)], [Fr(7), Fr(5), Fr(5), Fr(1), Fr(1, 2)], [Fr(1, 450), Fr(1, 451), Fr(1, 900)]):
        n = len(s)
        table = scale_table(s)
        t = diag_of(s)
        for _ in range(6):
            p1, p2, p3 = (rng.sample(range(n), n) for _ in range(3))
            v = mat(n, n, lambda i, j: rng.choice(UNITS) if p1[j] == i else 0)
            v2 = mat(n, n, lambda i, j: rng.choice(UNITS) if p2[j] == i else 0)
            r = rng.randint(1, n)
            a = Fr(rng.randint(1, 9), rng.randint(1, 9))
            xs = [mat(n, n, lambda i, j: cmul((a, Fr(0)), cpair(rng.choice(UNITS))) if p3[j] == i and j < r else 0)]
            top = sorted(range(n), key=lambda i: -s[i])[:r]
            xs.append((v @ diag_of([1 if i in top else 0 for i in range(n)]) @ v2).scale(a))  # aligned with the r largest s_j
            for x in xs:
                lhs = abs(inner(v @ t @ v2, x))
                for row in table.values():
                    bound = 2 * a * row["mu"] / row["h"] + row["h"] * a * r
                    if row["good"]:
                        cases += 1
                        ok_l2 &= lhs <= bound
                    elif row["t"] > 0 and lhs > bound:
                        bad_l2 = True
    check(f"2 Lemma 2: |<VTV',X>| <= 2a mu_h/h + hb for good h ({cases} cases with exactly known norms)", ok_l2 and cases >= 50)
    variant("Lemma 2 without the condition that h is good", bad_l2)


# ----------------------------------------------------------------------------------------------------------
# Section 3 and 4.1: the constants, the three functions, the cells
# ----------------------------------------------------------------------------------------------------------

K1 = Fr(7, 2)
KAPPA1 = Fr(1, 4000)
LAMBDA = 1 / (24 * K1)
KAPPA = LAMBDA * KAPPA1


def g_fn(z):
    return tau(z[0]) * tau(z[1])


def section_3(rng):
    ok = LAMBDA == Fr(1, 84) and 3 * K1 * LAMBDA == Fr(1, 8) and 1 - Fr(3, 4) - Fr(1, 8) == Fr(1, 8)
    for _ in range(200):
        h = Fr(BIG_L) ** rng.randint(-3, 1)
        z = (Fr(rng.randint(-50, 50), rng.randint(1, 9)) * KAPPA1 * h, Fr(rng.randint(-50, 50), rng.randint(1, 9)) * KAPPA1 * h)
        w = (z[0] / (KAPPA * h), z[1] / (KAPPA * h))
        g_h = g_fn((z[0] / (KAPPA1 * h), z[1] / (KAPPA1 * h)))
        ok &= g_h == g_fn((LAMBDA * w[0], LAMBDA * w[1])) and 0 <= g_h <= 1
        gam = Fr(rng.randint(0, 100), 100)  # any value in [0, 1] in the place of gamma_h(z)
        ok &= g_h + (1 - g_h) * gam + (1 - g_h) * (1 - gam) == 1
    ok &= g_fn((Fr(0), Fr(0))) == 1  # d_i = d_j: g_h = 1, (1 - g_h) gamma_h = 0 = f_h; a nilpotent A is in case (N)
    check("3 lambda = 1/84, 3 K_1 lambda = 1/8, g_h(z) = g(lambda w), 1 = g_h + (1 - g_h) gamma_h + f_h, and 1 - 3/4 - 1/8 = 1/8", ok)
    variant("3 with K_1 = 7/2 but lambda = 1/24: the middle term is then not at most mu_h/8", 3 * K1 * Fr(1, 24) > Fr(1, 8))

    # 4.1: for a uniformly random shift of the grid two points lie in the same cell with probability tau(x) tau(y).
    q = 6  # coordinates are multiples of 1/q of the side; the shifts (k + 1/2)/q, k < q, give the exact mean
    ok_prob = ok_mean = True
    bad_g = False
    for _ in range(4):
        n = 5
        d = [(Fr(rng.randint(0, 3 * q), q), Fr(rng.randint(0, 3 * q), q)) for _ in range(n)]
        t = rand_g(rng, n, n)
        total = mat(n, n, lambda i, j: 0)
        same = [[0] * n for _ in range(n)]
        for kx in range(q):
            for ky in range(q):
                sx, sy = Fr(2 * kx + 1, 2 * q), Fr(2 * ky + 1, 2 * q)
                cell = [(math.floor(x + sx), math.floor(y + sy)) for x, y in d]
                total = total + t.part(lambda i, j: cell[i] == cell[j])
                for i in range(n):
                    for j in range(n):
                        same[i][j] += cell[i] == cell[j]
        for i in range(n):
            for j in range(n):
                diff = csub(d[i], d[j])
                ok_prob &= Fr(same[i][j], q * q) == g_fn(diff)
                if Fr(same[i][j], q * q) != max(1 - abs(diff[0]) - abs(diff[1]), Fr(0)):
                    bad_g = True
        ok_mean &= total == had(t, lambda i, j: g_fn(csub(d[i], d[j]))).scale(q * q)
    check("4.1 two points lie in the same cell with probability tau(x) tau(y) (4 sets of 5 points, all 36 shifts)", ok_prob)
    check("4.1 the mean of Pi(T) over the shifts is g_h o T", ok_mean)
    variant("4.1 with max(1 - |x| - |y|, 0) in place of tau(x) tau(y)", bad_g)


# ----------------------------------------------------------------------------------------------------------
# Section 4: the numbers, and the algebra of 4.2 to 4.5 with rational unitary matrices
# ----------------------------------------------------------------------------------------------------------


def gain_n(kappa1):
    return Fr(3, 4) * Fr(9, 256) - 5 * 37 * kappa1 * kappa1 - 36 * kappa1


def section_4(rng):
    numbers = (
        Fr(28, GAMMA - 1) == Fr(1, 8)  # 28 h t(Lh) <= mu_h/8
        and 1 - Fr(1, 8) * 2 == Fr(3, 4)  # v_h - mu_h/8 >= (3/4) v_h since mu_h <= 2 v_h
        and Fr(3, 4) ** 2 / 2 == Fr(9, 32) and Fr(9, 32) / 2 == Fr(9, 64) and Fr(9, 64) * Fr(1, 4) == Fr(9, 256)
        and Fr(3, 4) - Fr(1, 2) == Fr(1, 4)
        and 4 * 4 <= 2 * 3 * 3 and 16 * 16 <= 2 * 12 * 12  # 4/sqrt 2 <= 3 and 16/sqrt 2 <= 12
        and 2 * 3 + 12 == 18 and 3 * 12 == 36 and 36 + Fr(72, BIG_L - 1) <= 37
        and Fr(1, 1 - Fr(1, BIG_L)) - 1 == Fr(1, BIG_L - 1)  # sum of L^(-k), k >= 1
        and 2 * (1 + 6) == 14 and 4 + 2 == 6
        and gain_n(KAPPA1) == Fr(27, 1024) - Fr(185, 16000000) - Fr(9, 1000) and gain_n(KAPPA1) >= Fr(1, 60)
    )
    check("4 the numbers of 4.1 to 4.5: 28/(Gamma - 1) = 1/8, 9/32, 9/64, 9/256, 3, 12, 18, 37, and 27/1024 - 185/16000000 - 9/1000 >= 1/60", numbers)
    variant("4.5 with kappa_1 = 1/1000 in place of 1/4000: no gain left", gain_n(Fr(1, 1000)) < Fr(1, 60))
    variant("4.2 with Gamma = 100: 28/(Gamma - 1) is larger than 1/8", Fr(28, 99) > Fr(1, 8))

    # 4.2 and 4.3: unitary U_j and disjoint I_j with (i), (ii), (iii); then (U*TU)_ii = <T_j u,u> for i in I_j, u = U_j e_i.
    ok_props = ok_diag = ok_close = True
    reversed_seen = False
    built = 0
    while built < 5:
        n, steps = 9, 3
        chosen: set[int] = set()
        us, sets, cells_of, ks = [], [], [], []
        for _ in range(steps):
            cell = [rng.randint(0, 2) for _ in range(n)]
            u_j, i_j = ident(n), []
            for a in range(3):
                avail = [i for i in range(n) if cell[i] == a and i not in chosen]
                if len(avail) < 2:
                    continue
                f = rng.sample(avail, rng.randint(2, min(4, len(avail))))
                i_j += f[: (len(f) + 1) // 2]
                u_j = u_j @ embed(rand_unitary(rng, len(f)), f, n)
            ks.append(set(chosen))
            us.append(u_j)
            sets.append(i_j)
            cells_of.append(cell)
            chosen |= set(i_j)
        if any(not s for s in sets):
            continue
        built += 1
        t = upper(rand_g(rng, n, n))
        one = ident(n)
        full = us[0] @ us[1] @ us[2]
        rotated = full.H() @ t @ full
        backwards = us[2] @ us[1] @ us[0]
        rotated_backwards = backwards.H() @ t @ backwards
        v = one
        for j in range(steps):
            k_set, cell = ks[j], cells_of[j]
            ok_props &= rank(us[j] - one) <= 2 * len(sets[j]) and not (set(sets[j]) & k_set)
            for a in range(3):
                proj = diag_of([1 if cell[i] == a else 0 for i in range(n)])
                ok_props &= us[j] @ proj == proj @ us[j]
            ok_props &= all(us[j].at(r, i) == (1 if r == i else 0, 0) for i in k_set for r in range(n))
            p = diag_of([0 if i in k_set else 1 for i in range(n)])
            t_j = p @ v.H() @ t @ v @ p
            x = v @ p
            ok_close &= rank(x - one) <= rank(v - one) + len(k_set) and rank(v - one) <= sum(rank(us[i] - one) for i in range(j))
            ok_close &= t_j - t == (x - one).H() @ t @ x + t @ (x - one)
            for i in sets[j]:
                u = us[j].part(lambda r, c: c == i) @ mat(n, 1, lambda r, c: 1 if r == i else 0)  # the column U_j e_i
                ok_diag &= p @ u == u and (u.H() @ t_j @ u).at(0, 0) == rotated.at(i, i)
                if (u.H() @ t_j @ u).at(0, 0) != rotated_backwards.at(i, i):
                    reversed_seen = True
            v = v @ us[j]
    check("4.2 (i), (ii), (iii) hold for the rational examples (5 examples of order 9 with 3 steps)", ok_props)
    check("4.2 T_j - T = (X - 1)*TX + T(X - 1) with X = VP, and rank(X - 1) <= rank(V - 1) + |K|", ok_close)
    check("4.3 (U*TU)_ii = <T_j u,u> for i in I_j and u = U_j e_i, which lies in the range of P", ok_diag)
    variant("4.3 with the product in the other order, U = U_m ... U_1", reversed_seen)
    u1 = embed(householder([(1, 0), (2, 1)]), [0, 1], 3)
    u2 = embed(householder([(1, 1), (1, -2)]), [0, 2], 3)  # moves e_0, which is in I_1: (iii) fails
    t = upper(from_rows([[0, (2, 1), (1, -3)], [0, 0, (3, 2)], [0, 0, 0]]))
    u = u1.part(lambda r, c: c == 0) @ mat(3, 1, lambda r, c: 1 if r == 0 else 0)
    variant("4.3 without condition (iii)", (u.H() @ t @ u).at(0, 0) != ((u1 @ u2).H() @ t @ (u1 @ u2)).at(0, 0))

    # 4.4: C_j, C'_j through the centres of the cells, and the two sums.
    ok_44 = True
    wrong_sum = False
    for _ in range(4):
        n, steps = 6, 3
        d = diag_of([(rng.randint(-4, 4), rng.randint(-4, 4)) for _ in range(n)])
        us, cs, cps = [], [], []
        for _ in range(steps):
            cell = [rng.randint(0, 1) for _ in range(n)]
            centre = [(rng.randint(-4, 4), rng.randint(-4, 4)) for _ in range(2)]
            d_prime = diag_of([centre[cell[i]] for i in range(n)])
            u_j = ident(n)
            for a in range(2):
                coords = [i for i in range(n) if cell[i] == a]
                if len(coords) >= 2:
                    u_j = u_j @ embed(rand_unitary(rng, len(coords)), coords, n)
            c_j, cp_j = u_j.H() @ d @ u_j - d, u_j @ d @ u_j.H() - d
            ok_44 &= u_j @ d_prime == d_prime @ u_j
            ok_44 &= cp_j == comm(u_j - ident(n), d - d_prime) @ u_j.H() and c_j == -(u_j.H() @ comm(u_j - ident(n), d - d_prime))
            us.append(u_j)
            cs.append(c_j)
            cps.append(cp_j)
        full = us[0] @ us[1] @ us[2]
        heads = [ident(n), us[0], us[0] @ us[1]]  # V_j = U_1 ... U_(j-1)
        tails = [us[1] @ us[2], us[2], ident(n)]  # W_j = U_(j+1) ... U_m
        zero = mat(n, n, lambda i, j: 0)
        ok_44 &= full @ d @ full.H() - d == sum((heads[j] @ cps[j] @ heads[j].H() for j in range(steps)), start=zero)
        ok_44 &= full.H() @ d @ full - d == sum((tails[j].H() @ cs[j] @ tails[j] for j in range(steps)), start=zero)
        if full.H() @ d @ full - d != sum((heads[j].H() @ cs[j] @ heads[j] for j in range(steps)), start=zero):
            wrong_sum = True
    check("4.4 C'_j = [U_j - 1, D - D'] U_j*, C_j = -U_j* [U_j - 1, D - D'], UDU* - D = sum V_j C'_j V_j*, U*DU - D = sum W_j* C_j W_j (4 examples)", ok_44)
    variant("4.4 with V_j = U_1 ... U_(j-1) in place of W_j in the sum for U*DU - D", wrong_sum)

    # 4.5: the diagonal of U*AU, for any unitary U.
    ok_45 = True
    ignored_c = False
    for _ in range(10):
        n = rng.randint(2, 5)
        d = diag_of([(rng.randint(-4, 4), rng.randint(-4, 4)) for _ in range(n)])
        t = upper(rand_g(rng, n, n))
        u = rand_unitary(rng, n)
        a = d + t
        c = u.H() @ d @ u - d
        g = dg(u.H() @ t @ u)
        new_diag = dg(u.H() @ a @ u)
        ok_45 &= new_diag == d + dg(c) + g and 2 * inner(d, dg(c)) == -c.fro2() and inner(d, c) == inner(d, dg(c))
        back = inner(u @ d @ u.H() - d, t)
        ok_45 &= inner(d, g) == back and 2 * inner(dg(c), g) >= -g.fro2() / 4 - 4 * c.fro2()
        ok_45 &= new_diag.fro2() - d.fro2() >= Fr(3, 4) * g.fro2() - 5 * c.fro2() + 2 * back
        if inner(d, dg(c)) != 0:
            ignored_c = True
    check("4.5 diag(U*AU) = D + diag(C) + G, 2<D,diag C> = -||C||^2, <D,G> = <UDU* - D,T>, and the lower bound for ||diag(U*AU)||^2 - ||D||^2 (10 examples)", ok_45)
    variant("4.5 with <D, diag(C)> = 0, the change of D ignored", ignored_c)

    # 4.2: there is w with ||Re(wX)||^2 >= ||X||^2/2; an eigenbasis of Re(wX) has sum |<Xu,u>|^2 >= ||Re(wX)||^2.
    ok_re = True
    for _ in range(12):
        n = rng.randint(2, 4)
        x = rand_g(rng, n, n)
        best = Fr(0)
        for w in UNITS:
            wx = x.scale(w)
            re_part = (wx + wx.H()).scale(Fr(1, 2))
            w2 = cmul(cpair(w), cpair(w))
            ok_re &= re_part.fro2() == x.fro2() / 2 + cmul(w2, (x @ x).tr())[0] / 2
            best = max(best, re_part.fro2())
        ok_re &= best >= x.fro2() / 2  # w = 1 or w = i always does it
        basis = rand_unitary(rng, n)
        lam = diag_of([rng.randint(-4, 4) for _ in range(n)])
        b = rand_g(rng, n, n)
        x2 = basis @ lam @ basis.H() + (b + b.H()).scale((0, 1))  # Re(X2) has the columns of `basis` as eigenvectors
        ok_re &= dg(basis.H() @ x2 @ basis).fro2() >= ((x2 + x2.H()).scale(Fr(1, 2))).fro2()
    nil = from_rows([[0, 1], [0, 0]])
    all_half = all(((nil.scale(w) + nil.scale(w).H()).scale(Fr(1, 2))).fro2() == nil.fro2() / 2 for w in UNITS)
    check("4.2 ||Re(wX)||^2 = ||X||^2/2 + Re(w^2 tr X^2)/2, some w has ||Re(wX)||^2 >= ||X||^2/2, and the eigenbasis bound (12 examples)", ok_re)
    variant("4.2 with ||Re(wX)||^2 >= (3/4)||X||^2 for some w (X = E_12 has 1/2 for every w tried, and tr X^2 = 0)", all_half and (nil @ nil).is_zero())


# ----------------------------------------------------------------------------------------------------------
# Section 5: the algebra, the exponents of Lemma 3, the sums over the scales
# ----------------------------------------------------------------------------------------------------------


def root_up(q: Fr, k: int) -> Fr:
    """A rational number that is at least q^(1/k), k = 2 or 4, and at most 10^-9 + 10^-9-relative above it."""
    scaled = (q.numerator * 10 ** (9 * k)) // q.denominator
    r = isqrt(scaled) if k == 2 else isqrt(isqrt(scaled))
    return Fr(r + 1, 10**9)


def section_5(rng):
    # 5.1, 5.2 with a real function f in the place of f_h and k(z) = f(z)/z in the place of k_h (1 - g_h).
    ok_alg = True
    complex_seen = False
    for _ in range(8):
        n = rng.randint(3, 5)
        d = [(rng.randint(-3, 3), rng.randint(-3, 3)) for _ in range(n)]
        d[1] = d[0]
        dm = diag_of(d)
        values: dict = {}

        def f(z):
            if z == (0, 0):
                return Fr(0)
            if z not in values:
                values[z] = Fr(rng.randint(-9, 9), rng.randint(1, 5))
            return values[z]

        y, t, x = rand_g(rng, n, n), upper(rand_g(rng, n, n)), rand_g(rng, n, n)
        diff = lambda i, j: csub(cpair(d[i]), cpair(d[j]))  # noqa: E731
        r = upper(had(y, lambda i, j: cdiv((f(diff(i, j)), Fr(0)), diff(i, j)) if diff(i, j) != (0, 0) else 0))
        f_y = had(y, lambda i, j: f(diff(i, j)))
        ok_alg &= comm(dm, r) == upper(f_y)
        ok_alg &= inner(t, comm(dm, r.H())) == 0 and comm(dm, r.H()) == -(comm(dm.H(), r).H())
        ok_alg &= inner(t, upper(x)) == inner(t, x)
        ok_alg &= inner(had(x, lambda i, j: f(diff(i, j))), y) == inner(x, f_y)
        z = r - r.H()
        ok_alg &= z.H() == -z and inner(t, comm(dm, z)) == inner(had(t, lambda i, j: f(diff(i, j))), y)
        phase = lambda i, j: (f(diff(i, j)), f(diff(j, i)))  # noqa: E731  a function with values that are not real
        if inner(had(x, phase), y) != inner(x, had(y, phase)):
            complex_seen = True
    check("5.1, 5.2 [D,R] = Delta(f o Y), <T,[D,R*]> = 0, [D,R*] = -[D*,R]*, <phi o X,Y> = <X,phi o Y> for real phi, <T,[D,Z]> = <f o T,Y> (8 examples)", ok_alg)
    variant("1.2 <phi o X,Y> = <X,phi o Y> without the condition that phi is real", complex_seen)

    # 5.3: (5.4) and the step of Lemma 3, with rational unitary matrices in the place of the exponentials.
    ok_54 = True
    wrong_order = False
    for _ in range(4):
        n, count = rng.randint(3, 4), 4
        d = diag_of([(rng.randint(-4, 4), rng.randint(-4, 4)) for _ in range(n)])
        t = upper(rand_g(rng, n, n))
        us = [rand_unitary(rng, n, 1) for _ in range(count)]  # the scale grows with the index
        cs = [u.H() @ d @ u - d for u in us]
        full = ident(n)
        for u in us:
            full = full @ u
        after = []
        for h in range(count):
            w = ident(n)
            for u in us[h + 1 :]:
                w = w @ u
            after.append(w)
        before = []
        for h in range(count):
            w = ident(n)
            for u in us[:h]:
                w = w @ u
            before.append(w)
        zero = mat(n, n, lambda i, j: 0)
        change = full.H() @ d @ full - d
        ok_54 &= change == sum((after[h].H() @ cs[h] @ after[h] for h in range(count)), start=zero)
        if change != sum((before[h].H() @ cs[h] @ before[h] for h in range(count)), start=zero):
            wrong_order = True
        b, u = after[0].H() @ cs[0] @ after[0], us[1]
        ok_54 &= u.H() @ b @ u - b == u.H() @ comm(b, u - ident(n))
        normal = full.H() @ d @ full
        a = d + t
        ok_54 &= normal @ normal.H() == normal.H() @ normal and a - normal == t - change
        ok_54 &= (a - normal).fro2() == t.fro2() - 2 * inner(t, change) + change.fro2()
    check("5.3, 5.4 (5.4), U*BU - B = U*[B, U - 1], U*DU is normal, ||A - U*DU||^2 = ||T||^2 - 2<T,U*DU - D> + ||U*DU - D||^2 (4 examples)", ok_54)
    variant("(5.4) with W_h the product of the U_h' with h' < h", wrong_order)

    # Lemma 3, step 2: the exponents.  A monomial is a dict from a letter to its exponent.
    def t_norm(p):  # ||T_l||_p <= 2 * 2^l (m_l 4^(-l))^(1/p)
        return {"2^l": 1 - 2 / Fr(p), "m_l": 1 / Fr(p)}

    def c_norm(p, h="h"):  # ||C_h||_p <= C beta h n_h^(1/p), n_h = M_h/h^2
        return {h: 1 - 2 / Fr(p), "M_" + h: 1 / Fr(p)}

    def u_norm(p, h="h'"):  # ||U_h' - 1||_p <= C beta n_h'^(1/p)
        return {h: -2 / Fr(p), "M_" + h: 1 / Fr(p)}

    def times(*monomials):
        out: dict = {}
        for m in monomials:
            for k, v in m.items():
                out[k] = out.get(k, 0) + v
        return {k: v for k, v in out.items() if v != 0}

    p43 = Fr(4, 3)
    shown_55 = {"2^l": Fr(3, 4), "h": Fr(3, 4), "h'": Fr(-3, 2), "m_l": Fr(1, 8), "M_h": Fr(1, 8), "M_h'": Fr(3, 4)}
    shown_56 = {"2^l": Fr(-1, 2), "h": Fr(3, 4), "h'": Fr(-1, 4), "m_l": Fr(3, 4), "M_h": Fr(1, 8), "M_h'": Fr(1, 8)}
    shown_step4 = {"h": Fr(1, 2), "h'": Fr(-1, 2), "M_h": Fr(1, 4), "M_h'": Fr(3, 4)}
    low_case = times(t_norm(8), c_norm(8), u_norm(p43))
    high_case = times(t_norm(p43), c_norm(8), u_norm(8))
    step4 = times(c_norm(4), c_norm(p43, "h'"))
    ok_exp = low_case == shown_55 and high_case == shown_56 and step4 == shown_step4
    ok_exp &= Fr(1, 8) + Fr(1, 8) + 1 / p43 == 1 and Fr(1, 4) + 1 / p43 == 1
    ok_exp &= all(sum(m[k] for k in ("m_l", "M_h", "M_h'")) == 1 for m in (low_case, high_case))
    ok_exp &= low_case["2^l"] + low_case["h"] + low_case["h'"] == 0 and high_case["2^l"] + high_case["h"] + high_case["h'"] == 0  # degree 0, as for <T,C>
    check("5.3 Lemma 3, step 2: the exponents (8, 8, 4/3) and (4/3, 8, 8) give exactly (5.5) and (5.6); step 4 gives (h/h')^(1/2) M_h^(1/4) M_h'^(3/4)", ok_exp)
    variant("(5.5) with (h/h')^1 in place of (h/h')^(3/4)", low_case != {**shown_55, "h": Fr(1), "h'": Fr(-7, 4)})

    # Lemma 3, step 3: the sums of the weights, with every scale L^0, ..., L^(M-1) taken as good and every l with 2^l < L^M.
    ok_sums = True
    growth = []
    report = []
    for big_m in (3, 6, 9):
        top = BIG_L**big_m
        ls = [l for l in range(-60, 100) if Fr(2) ** l < top]
        w1: dict = {}
        w2: dict = {}
        for l in ls:
            two = Fr(2) ** l
            for b in range(big_m):
                hb = Fr(BIG_L) ** b
                for a in range(b + 1):
                    ha = Fr(BIG_L) ** a
                    if two <= hb:
                        w1[(l, a, b)] = root_up((two / hb) ** 3 * (ha / hb) ** 3, 4)  # (2^l/h')^(3/4) (h/h')^(3/4)
                    else:
                        w2[(l, a, b)] = root_up((ha / two) ** 2 * (ha / hb), 4)  # (h/2^l)^(1/2) (h/h')^(1/4)
        worst = Fr(0)
        for weights in (w1, w2):
            for index in range(3):
                sums: dict = {}
                for key, value in weights.items():
                    sums[key[index]] = sums.get(key[index], 0) + value
                worst = max(worst, max(sums.values()))
        ok_sums &= worst <= 4
        report.append(float(worst))
        # the variant: the exponents (8, 8, 4/3) also where 2^l > h'
        total = Fr(0)
        for l in ls:
            two = Fr(2) ** l
            if two > 1:
                total += root_up(two**3, 4) if l % 8 == 0 else 0  # a few of the terms with h = h' = 1 are enough
        growth.append(total)
    check(f"5.3 Lemma 3, step 3: for 3, 6 and 9 scales each of the six sums over two of l, h, h' is at most 4 (largest: {report[0]:.3f}, {report[1]:.3f}, {report[2]:.3f})", ok_sums)
    variant("Lemma 3, step 2 with the exponents (8, 8, 4/3) also for 2^l > h': the sum grows with the number of scales", growth[0] > 4 and growth[1] > 1000 * growth[0] and growth[2] > 1000 * growth[1])
    ok_step4 = True
    for big_m in (3, 9, 27):
        for fixed in range(big_m):
            below = sum(root_up(Fr(1, BIG_L) ** (fixed - a), 2) for a in range(fixed + 1))
            above = sum(root_up(Fr(1, BIG_L) ** (b - fixed), 2) for b in range(fixed, big_m))
            ok_step4 &= below <= Fr(21, 20) + Fr(1, 1000) and above <= Fr(21, 20) + Fr(1, 1000)
    check("5.3 Lemma 3, step 4: the sum of (h/h')^(1/2) over one of the two scales is at most 21/20 (3, 9 and 27 scales)", ok_step4)

    # 5.4
    ok_gain = True
    no_gain = False
    for _ in range(50):
        mu = Fr(rng.randint(1, 1000), 1000)
        c0 = Fr(rng.randint(1000, 10**7), 1000)
        beta = mu / (24 * c0)
        ok_gain &= beta <= 1 and 1 - 2 * (beta * mu / 8 - c0 * beta**2) + c0 * beta**2 == 1 - mu**2 / (192 * c0)
        beta2 = mu / (12 * c0)
        if 1 - beta2 * mu / 4 + 3 * c0 * beta2**2 >= 1:
            no_gain = True
    check("5.4 with beta = mu/(24 C_0): 1 - 2(beta mu/8 - C_0 beta^2) + C_0 beta^2 = 1 - mu^2/(192 C_0), and beta <= 1", ok_gain)
    variant("5.4 with beta = mu/(12 C_0): the bound is then 1, no gain", no_gain)
    c0 = Fr(10**6)
    check("6 mu >= 1/1350 gives c = min(1/(60 * 1350), 1/(192 * 1350^2 C_0)), and 60 * 1350 = 81000, 3 * 450 = 1350", 60 * 1350 == 81000 and 3 * BIG_L == 1350 and min(Fr(1, 1350) / 60, Fr(1, 1350) ** 2 / (192 * c0)) == min(Fr(1, 81000), 1 / (192 * 1350**2 * c0)))


# ----------------------------------------------------------------------------------------------------------
# Section 7: order 2, the cyclic matrix of order 5, the certificate
# ----------------------------------------------------------------------------------------------------------


def section_7(rng):
    # Order 2.  For upper triangular A = [[l1, t], [0, l2]] the matrix N = [[l1, t/2], [u, l2]] is normal when
    # u = ((l1 - l2)/conj(l1 - l2)) conj(t)/2, and u = -conj(t)/2 if l1 = l2.  (Formula (1.3) of Barrlund 1998 prints
    # a minus sign also in the case l1 != l2; with it N is not normal, see the variant below.)
    ok_upper = ok_lower = ok_traceless = True
    gap_seen = printed_sign_fails = False
    for trial in range(40):
        l1 = (Fr(rng.randint(-4, 4)), Fr(rng.randint(-4, 4)))
        l2 = l1 if trial % 4 == 0 else (Fr(rng.randint(-4, 4)), Fr(rng.randint(-4, 4)))
        t = (Fr(rng.randint(-5, 5)), Fr(rng.randint(-5, 5))) if trial % 7 else (Fr(0), Fr(0))
        half_t = (t[0] / 2, t[1] / 2)
        z = csub(l1, l2)
        u = cmul((Fr(-1), Fr(0)), cconj(half_t)) if z == (0, 0) else cmul(cdiv(z, cconj(z)), cconj(half_t))
        a = from_rows([[l1, t], [0, l2]])
        normal = from_rows([[l1, half_t], [u, l2]])
        printed = from_rows([[l1, half_t], [(-u[0], -u[1]), l2]])
        if z != (0, 0) and printed @ printed.H() != printed.H() @ printed:
            printed_sign_fails = True
        dep2 = a.fro2() - cabs2(l1) - cabs2(l2)
        ok_upper &= dep2 == cabs2(t) and normal @ normal.H() == normal.H() @ normal and (a - normal).fro2() == dep2 / 2
        if dep2 > 0 and (a - normal).fro2() < Fr(2, 3) * dep2:
            gap_seen = True
        for _ in range(4):
            w = rand_unitary(rng, 2)
            b = w.H() @ a @ w
            ok_lower &= (b - dg(b)).fro2() >= dep2 / 2  # the best normal matrix with the eigenvectors W
        # a matrix with trace 0: the sum of |lambda|^2 is 2 |det|
        g = rand_g(rng, 2, 2)
        half_trace = (g.tr()[0] / 2, g.tr()[1] / 2)
        g = g - ident(2).scale(half_trace)
        det = csub(cmul(g.at(0, 0), g.at(1, 1)), cmul(g.at(0, 1), g.at(1, 0)))
        ok_traceless &= charpoly(g) == [(Fr(1), Fr(0)), (Fr(0), Fr(0)), det]
        for _ in range(3):
            w = rand_unitary(rng, 2)
            reach = dg(w.H() @ g @ w).fro2()
            gap = 2 * reach - g.fro2()  # dist^2 >= dep^2/2 says: gap <= sum |lambda|^2 = 2 |det|
            ok_traceless &= gap <= 0 or gap * gap <= 4 * cabs2(det)
    check("7.1 order 2: a normal N with ||A - N||^2 = dep(A)^2/2 for 40 upper triangular A (equal eigenvalues and normal A among them)", ok_upper)
    check("7.1 order 2: ||A - N||^2 >= dep(A)^2/2 for the best normal N with given eigenvectors (160 bases; 120 more for matrices with trace 0)", ok_lower and ok_traceless)
    variant("7.1 with dist(A)^2 >= (2/3) dep(A)^2 for order 2", gap_seen)
    variant("7.1 with u = -((l1 - l2)/conj(l1 - l2)) conj(t)/2 for l1 != l2, the sign printed in (1.3) of Barrlund 1998: N is not normal", printed_sign_fails)
    a = from_rows([[4, 6], [0, -4]])
    basis = from_rows([[3, 1], [1, -3]])  # orthogonal columns of squared length 10
    reach = sum(cabs2((basis.part(lambda r, c: c == k).H() @ a @ basis.part(lambda r, c: c == k)).at(k, k)) for k in range(2)) / 100
    check("7.1 order 2, A = [[4, 6], [0, -4]]: the basis (3, 1), (1, -3) gives ||A||^2 - 50 = 18 = dep^2/2", reach == 50 and a.fro2() - reach == 18)

    # The cyclic matrix: A^n is scalar, dep^2 = S - n P^(1/n) > 0 unless all weights are equal.
    ok_cyc = True
    for _ in range(8):
        n = rng.randint(3, 6)
        w = [rng.randint(1, 5) for _ in range(n)]
        a = mat(n, n, lambda i, j: w[i] if j == (i + 1) % n else 0)
        power = ident(n)
        for _ in range(n):
            power = power @ a
        prod_w = math.prod(w)
        ok_cyc &= power == ident(n).scale(prod_w)
        ok_cyc &= charpoly(a) == [(Fr(1), Fr(0))] + [(Fr(0), Fr(0))] * (n - 1) + [(Fr(-prod_w), Fr(0))]
        total, big_p = sum(v * v for v in w), prod_w * prod_w
        ok_cyc &= a.fro2() == total and (total**n > n**n * big_p) == (len(set(w)) > 1) and (total**n == n**n * big_p) == (len(set(w)) == 1)
        ok_cyc &= (a @ a.H() == a.H() @ a) == (len(set(w)) == 1)
    check("7.2 cyclic matrices: A^n = w_0 ... w_(n-1), det(x - A) = x^n - w_0 ... w_(n-1), and S > n P^(1/n) exactly when the w_i are not all equal (8 examples)", ok_cyc)

    try:
        with open("problems/normal_matrix_distance/result.json", encoding="utf-8") as handle:
            record = json.load(handle)
        w, s, y, gram = record["weights"], record["scale"], record["y"], record["gram"]
        p, q = record["bound"]
        loaded = all(type(v) is int for v in w + y + [s, p, q]) and all(type(v) is int for row in gram for v in row)
    except (OSError, ValueError, KeyError, TypeError):
        loaded = False
    check("7.2 problems/normal_matrix_distance/result.json is there and holds whole numbers only", loaded)
    if not loaded:
        return
    n = len(w)
    total, big_p, y_sum = sum(v * v for v in w), math.prod(v * v for v in w), Fr(sum(y), s)
    check("7.2 the record: w = (1, 1, 1, 1, 4), bound 3/8, S = 20, P = 16, Y = 12.9012", w == [1, 1, 1, 1, 4] and Fr(p, q) == Fr(3, 8) and total == 20 and big_p == 16 and y_sum == Fr(129012, 10000))

    pairs = [(i, j) for i in range(n) for j in range(i, n)]  # the products x_i x_j, i <= j

    def expo(*indices):
        e = [0] * n
        for i in indices:
            e[i] += 1
        return tuple(e)

    def rest_of(weights, ys):
        """Coefficients of (sum y_i x_i^2)(sum x_j^2) - s (sum w_i x_i x_(i+1))^2 - m^T G m, by exponent vectors."""
        rest: dict = {}
        for i in range(n):
            for j in range(n):
                rest[expo(i, i, j, j)] = rest.get(expo(i, i, j, j), 0) + ys[i]
                key = expo(i, (i + 1) % n, j, (j + 1) % n)
                rest[key] = rest.get(key, 0) - s * weights[i] * weights[j]
        for a, (i, j) in enumerate(pairs):
            for b, (k, l) in enumerate(pairs):
                key = expo(i, j, k, l)
                rest[key] = rest.get(key, 0) - gram[a][b]
        return rest

    def definite(matrix):
        """Positive definite: the pivots of exact elimination without row exchanges are all positive."""
        rows = [[Fr(v) for v in row] for row in matrix]
        for k in range(len(rows)):
            if rows[k][k] <= 0:
                return False
            for i in range(k + 1, len(rows)):
                f = rows[i][k] / rows[k][k]
                if f:
                    rows[i] = [a - f * b for a, b in zip(rows[i], rows[k])]
        return True

    symmetric = len(gram) == len(pairs) and all(len(row) == len(pairs) for row in gram) and all(gram[a][b] == gram[b][a] for a in range(len(pairs)) for b in range(a))
    rest = rest_of(w, y)
    check("7.2 the Gram matrix is symmetric and positive definite, and the rest of the identity has no negative coefficient", symmetric and definite(gram) and min(rest.values()) >= 0)

    def holds_71(weights, ys, x, slack=Fr(1)):
        cyc = sum(weights[i] * x[i] * x[(i + 1) % n] for i in range(n))
        return s * cyc * cyc <= slack * sum(ys[i] * x[i] * x[i] for i in range(n)) * sum(v * v for v in x)

    points = [[Fr(rng.randint(0, 20), rng.randint(1, 5)) for _ in range(n)] for _ in range(3000)]
    points += [[Fr(v) for v in (12, 11, 11, 11, 12)], [Fr(1), Fr(0), Fr(0), Fr(0), Fr(1)]]
    check("7.2 (7.1) itself at 3002 points with x_i >= 0", all(holds_71(w, y, x) for x in points))

    a = mat(n, n, lambda i, j: w[i] if j == (i + 1) % n else 0)
    ok_vec = True
    for _ in range(300):
        v = [(rng.randint(-6, 6), rng.randint(-6, 6)) for _ in range(n)]
        col = mat(n, 1, lambda i, j: v[i])
        num = cabs2((col.H() @ a @ col).at(0, 0))  # |v*Av|^2 = |<Au,u>|^2 |v|^4
        norm2 = sum(x * x + z * z for x, z in v)
        ok_vec &= s * num <= sum(y[i] * (v[i][0] ** 2 + v[i][1] ** 2) for i in range(n)) * norm2
    ok_basis = True
    for _ in range(12):
        u = rand_unitary(rng, n, 3)
        b = u.H() @ a @ u
        ok_basis &= dg(b).fro2() <= y_sum and (b - dg(b)).fro2() >= total - y_sum
    check("7.2 |<Au,u>|^2 <= sum y_i |u_i|^2 for 300 complex vectors, and ||A - N||^2 >= S - Y for the best normal N of 12 unitary matrices", ok_vec and ok_basis)

    def final(bound, big):  # S - Y >= (1 - bound)(S - n big^(1/n))
        right = y_sum - bound * total
        return right <= 0 or ((1 - bound) * n) ** n * big >= right**n

    check("7.2 S - Y >= (5/8)(S - 5 * 16^(1/5)), so dist(A)^2 >= (5/8) dep(A)^2 and c <= 3/8", final(Fr(3, 8), big_p) and y_sum - Fr(3, 8) * total > 0)
    variant("7.2 with the bound 37/100 in place of 3/8", not final(Fr(37, 100), big_p))
    variant("7.2 with |lambda|^2 = (w_0 ... w_4)^(1/5) in place of (w_0^2 ... w_4^2)^(1/5)", not final(Fr(3, 8), math.prod(w)))
    w_bad = [1, 1, 1, 1, 5]
    variant("7.2 with the weights (1, 1, 1, 1, 5) and the same record", min(rest_of(w_bad, y).values()) < 0 and not holds_71(w_bad, y, [Fr(1), Fr(0), Fr(0), Fr(0), Fr(1)]))
    variant("7.2 with every y_i lowered by 1 percent: (7.1) fails at x = (12, 11, 11, 11, 12)", not holds_71(w, y, [Fr(v) for v in (12, 11, 11, 11, 12)], Fr(99, 100)))
    # An upper bound for the same matrix: (8/5) times the cyclic shift is normal, at squared distance 36/5.
    shift = mat(n, n, lambda i, j: 1 if j == (i + 1) % n else 0)
    near = shift.scale(Fr(8, 5))
    upper_bound = (a - near).fro2()
    check("7.2 the same matrix: (8/5) * shift is normal at squared distance 36/5, and S - Y = 7.0988 <= 36/5", near @ near.H() == near.H() @ near and upper_bound == Fr(36, 5) and total - y_sum <= upper_bound)
    # dist^2 <= 36/5 < (16/25) dep^2  <=>  16^(1/5) < 7/4  <=>  16 * 4^5 < 7^5
    variant("7.2 with dist(A)^2 >= (16/25) dep(A)^2 for this matrix (c <= 9/25): the normal matrix above is nearer", 16 * 4**5 < 7**5 and Fr(36, 5) == Fr(16, 25) * (20 - Fr(35, 4)))

    # A matrix whose strictly upper part is spread out: all entries above the diagonal 1, eigenvalues 0.
    ok_spread = True
    for n in range(2, 13):
        t = mat(n, n, lambda i, j: 1 if j > i else 0)
        vectors = [[1] * n] + [[1] * k + [-k] + [0] * (n - k - 1) for k in range(1, n)]  # orthogonal
        reach = Fr(0)
        for v in vectors:
            col = mat(n, 1, lambda i, j: v[i])
            reach += cabs2((col.H() @ t @ col).at(0, 0)) / Fr(sum(x * x for x in v)) ** 2
        ok_spread &= all(sum(a * b for a, b in zip(v, u)) == 0 for v in vectors for u in vectors if v is not u)
        ok_spread &= t.fro2() - reach == t.fro2() / 2  # dist^2 <= dep^2/2, as dep^2 = ||T||^2
    check("consistency with Theorem 1: for the nilpotent matrix with all entries 1 above the diagonal, orders 2 to 12, an explicit basis gives dist^2 <= dep^2/2", ok_spread)


# ----------------------------------------------------------------------------------------------------------
# Evidence only: floating point. Nothing below is asserted or counted.
# ----------------------------------------------------------------------------------------------------------


def simpson(fn, lo, hi, n):
    h = (hi - lo) / n
    return (fn(lo) + fn(hi) + sum((4 if k % 2 else 2) * fn(lo + k * h) for k in range(1, n))) * h / 3


def evidence():
    say = lambda text: print("evidence only (float, not a check): " + text)  # noqa: E731
    # 1.2 (b): K_0 and the density of k
    k0 = simpson(lambda r: math.exp(-r * r / 2), 0.0, 12.0, 2000)
    say(f"1.2 (b) the integral of exp(-r^2/2) over r > 0 is {k0:.9f}; (pi/2)^(1/2) = {math.sqrt(math.pi / 2):.9f}")
    worst = 0.0
    for z in (1 + 0.5j, 3 - 2j, -0.3 + 0.2j):
        total = 0j
        nr, nth = 600, 240
        for a in range(nr):
            r = (a + 0.5) * 12.0 / nr
            weight = math.exp(-r * r / 2) / (2 * math.pi) * (12.0 / nr) * (2 * math.pi / nth)
            for b in range(nth):
                th = (b + 0.5) * 2 * math.pi / nth
                e = cmath.exp(-1j * th)
                total += cmath.exp(1j * r * (e * z).real) * (-1j) * e * weight
        worst = max(worst, abs(total - (1 - math.exp(-abs(z) ** 2 / 2)) / z))
    say(f"1.2 (b) k(z) against the integral of its density at three points: largest difference {worst:.2e}")
    # 1.2 (c): the Fejer density, the Gaussian integrals, and the norm in (1.3)
    fej = 2 * simpson(lambda x: (1 - math.cos(x)) / (math.pi * x * x) * math.cos(0.3 * x), 1e-9, 4000.0, 400000)
    say(f"1.2 (c) the integral of cos(0.3 xi)(1 - cos xi)/(pi xi^2) is {fej:.4f}; tau(0.3) = 0.7")
    g4 = simpson(lambda x: (1 + x * x) ** 2 * math.exp(-x * x), -10.0, 10.0, 4000) / math.sqrt(math.pi)
    g2 = simpson(lambda x: x * x * math.exp(-x * x), -10.0, 10.0, 4000) / math.sqrt(math.pi)
    say(f"1.2 (c) the integrals of x^2 exp(-x^2) and (1 + x^2)^2 exp(-x^2), over pi^(1/2): {g2:.6f} and {g4:.6f}; the text has 1/2 and 11/4")
    for lam in (1 / 84, 1.0):
        nx, xmax, nxi, ximax = 600, 10.0, 1600, 160.0
        xs = [k * xmax / nx for k in range(nx + 1)]
        fs = [min(lam * x, 1.0) * math.exp(-x * x / 2) * (1 if k in (0, nx) else 4 if k % 2 else 2) * xmax / nx / 3 for k, x in enumerate(xs)]
        values = []
        for a in range(nxi + 1):
            xi = a * ximax / nxi
            values.append(abs(sum(f * math.cos(xi * x) for f, x in zip(fs, xs))) / math.pi)
        norm = 2 * sum(v * (1 if a in (0, nxi) else 4 if a % 2 else 2) for a, v in enumerate(values)) * ximax / nxi / 3
        norm += 2 * values[-1] * ximax  # the rest, if the transform falls like xi^(-2)
        say(f"1.2 (1.3) lambda = {lam:.4f}: 2 ||f||_A / lambda is about {2 * norm / lam:.3f}; the proof bounds it by 3.4 and uses K_1 = 3.5")
    # 1.3: the ratio ||H(X)||_4/||X||_4 for X_ij = i/(i - j) as the order grows (computed exactly, shown rounded)
    ratios = ", ".join(f"n = {n}: {(s4(h_map(hilbert_like(n))) / s4(hilbert_like(n))) ** 0.25:.4f}" for n in (4, 8, 16, 32, 48))
    say(f"1.3 ||H(X)||_4/||X||_4 for X_ij = i/(i - j): {ratios}; the bound is 1 + 2^(1/2) = 2.4142 for every order")
    # 1.4: the integral over theta
    worst = 0.0
    for z in (2 + 1j, -1 + 3j, 0.5 - 0.1j):
        n = 20000
        total = sum(cmath.exp(1j * (k + 0.5) * 2 * math.pi / n) * math.copysign(1.0, (cmath.exp(-1j * (k + 0.5) * 2 * math.pi / n) * z).real) for k in range(n)) * 2 * math.pi / n
        worst = max(worst, abs(total - 4 * z / abs(z)))
    say(f"1.4 the integral of exp(i theta) sgn(Re(exp(-i theta) z)) against 4z/|z| at three points: largest difference {worst:.2e}")
    # 5.1, Lemma 3 step 1: the exponential
    rng = random.Random(5)
    n = 4

    def mul(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n)] for i in range(n)]

    def add(a, b, f=1.0):
        return [[a[i][j] + f * b[i][j] for j in range(n)] for i in range(n)]

    def expm(a):
        out = [[1.0 + 0j if i == j else 0j for j in range(n)] for i in range(n)]
        term = [row[:] for row in out]
        for k in range(1, 40):
            term = [[v / k for v in row] for row in mul(term, a)]
            out = add(out, term)
        return out

    def fro(a):
        return math.sqrt(sum(abs(v) ** 2 for row in a for v in row))

    def adj(a):
        return [[a[j][i].conjugate() for j in range(n)] for i in range(n)]

    d = [[complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) if i == j else 0j for j in range(n)] for i in range(n)]
    r = [[complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) if j > i else 0j for j in range(n)] for i in range(n)]
    lines = []
    for beta in (0.2, 0.1, 0.05):
        z = [[beta * (r[i][j] - r[j][i].conjugate()) for j in range(n)] for i in range(n)]
        u = expm(z)
        c = add(mul(mul(adj(u), d), u), d, -1.0)
        dz = add(mul(d, z), mul(z, d), -1.0)
        integral = [[0j] * n for _ in range(n)]
        steps = 40
        for k in range(steps + 1):
            sk = k / steps
            wk = (1 if k in (0, steps) else 4 if k % 2 else 2) / steps / 3
            integral = add(integral, mul(mul(expm([[-sk * v for v in row] for row in z]), dz), expm([[sk * v for v in row] for row in z])), wk)
        ident_n = [[1.0 + 0j if i == j else 0j for j in range(n)] for i in range(n)]
        double_bracket = add(mul(dz, z), mul(z, dz), -1.0)
        third = add(add(c, dz, -1.0), double_bracket, -0.5)
        lines.append(
            f"beta = {beta}: |C - integral| = {fro(add(c, integral, -1.0)):.1e}, ||U - 1||/||Z|| = {fro(add(u, ident_n, -1.0)) / fro(z):.4f}, "
            f"||C||/||[D,Z]|| = {fro(c) / fro(dz):.4f}, ||C - [D,Z] - [[D,Z],Z]/2||/beta^3 = {fro(third) / beta**3:.3f}"
        )
    for line in lines:
        say("5.1 and Lemma 3, step 1, in Frobenius norm, " + line)


def main() -> int:
    rng = random.Random(20261228)
    section_1_1(rng)
    section_1_2(rng)
    section_1_3(rng)
    section_1_4(rng)
    section_2(rng)
    section_3(rng)
    section_4(rng)
    section_5(rng)
    section_7(rng)
    evidence()
    print(f"checks: {CHECKS}, failures: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
