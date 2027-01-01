"""Reviewer's own check of problems/sign_symmetric_spectra/PROOF.md (account D).

Run from the repo root:
    uv run python docs/review-d/sign_symmetric_spectra_fable_own.py

Nothing is imported from the problem folder. All arithmetic is exact (fractions), except one
line that prints the angle phi in floating point for the reader.

A matrix is sign symmetric if A[a|b] A[b|a] >= 0 for all sets a, b of the same size.

1. The Lemma on random sign symmetric matrices of the orders 3 and 4 with whole entries,
   from the definition (all minors), with E_k(A^2) computed from A^2.
2. Section 2: that the Lemma for n = 3 is the same as (a) and (b), as identities on a grid;
   and that (a), (b) and r > 0 exclude pi/6 <= arg < 2 pi/3, on a grid of rational points.
3. The matrix M of Theorem 1: a sign symmetric P-matrix with the eigenvalue a + b/2 + i b sqrt(3)/2.
4. Theorem 4: the minors of A(d, s), the printed list of products of opposite minors, the
   characteristic polynomial, on a grid of rational (d, s) that is large enough to prove the
   polynomial identities; the two identities for d, u, r modulo the cubic; the direct sum.
5. The example in whole numbers: a sign symmetric P-matrix with an eigenvalue with Im/Re > 0.635.
6. Wrong variants, which must be noticed.
"""

from __future__ import annotations

import math
import random
import sys
from fractions import Fraction as Fr
from itertools import combinations

failures = 0
checks = 0


def report(name: str, good: bool) -> None:
    global failures, checks
    checks += 1
    if not good:
        failures += 1
    print(("ok   " if good else "FAIL ") + name)


def det(m):
    n = len(m)
    if n == 0:
        return Fr(1)
    if n == 1:
        return m[0][0]
    return sum((-1) ** j * m[0][j] * det([row[:j] + row[j + 1 :] for row in m[1:]]) for j in range(n) if m[0][j] != 0)


def minor(a, rows, cols):
    return det([[a[i][j] for j in cols] for i in rows])


def sets(n, k):
    return list(combinations(range(n), k))


def sign_symmetric(a) -> bool:
    n = len(a)
    return all(minor(a, x, y) * minor(a, y, x) >= 0 for k in range(1, n + 1) for x in sets(n, k) for y in sets(n, k))


def E(a, k):
    return sum(minor(a, x, x) for x in sets(len(a), k))


def is_p_matrix(a) -> bool:
    n = len(a)
    return all(minor(a, x, x) > 0 for k in range(1, n + 1) for x in sets(n, k))


def mul(a, b):
    return [[sum(a[i][m] * b[m][j] for m in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


# 1: the Lemma.
rng = random.Random(20261228)
found = {3: 0, 4: 0}
good = True
tries = 0
while found[3] < 3000 or found[4] < 300:
    n = 3 if found[3] < 3000 else 4
    tries += 1
    a = [[Fr(rng.choice((-3, -2, -1, 0, 0, 1, 2, 3))) for _ in range(n)] for _ in range(n)]
    if not sign_symmetric(a):
        continue
    found[n] += 1
    a2 = mul(a, a)
    for k in range(1, n + 1):
        cauchy_binet = sum(minor(a, x, y) * minor(a, y, x) for x in sets(n, k) for y in sets(n, k))
        good = good and E(a2, k) == cauchy_binet and math.comb(n, k) * E(a2, k) >= E(a, k) ** 2
report(f"Lemma and the formula of Cauchy and Binet on {found[3]} sign symmetric matrices of order 3 and {found[4]} of order 4 ({tries} tried)", good)
a = [[Fr(1), Fr(2)], [Fr(-1), Fr(1)]]
report("wrong variant noticed: the Lemma fails for [[1, 2], [-1, 1]], which is not sign symmetric", not sign_symmetric(a) and 2 * E(mul(a, a), 1) < E(a, 1) ** 2)

# 2: (a) and (b).
grid = [Fr(p, 4) for p in range(-12, 13)]
good = True
region = True
count = 0
for r in grid:
    for x in grid:
        for y in grid:
            if y <= 0:
                continue
            m = x * x + y * y
            first = 3 * (r * r + 2 * x * x - 2 * y * y) - (r + 2 * x) ** 2
            second = 3 * (m * m + 2 * r * r * (x * x - y * y)) - (m + 2 * r * x) ** 2
            good = good and first == 2 * ((r - x) ** 2 - 3 * y * y) and second == 2 * ((m - r * x) ** 2 - 3 * r * r * y * y)
            holds = (r - x) ** 2 >= 3 * y * y and (m - r * x) ** 2 >= 3 * r * r * y * y
            at_least_30 = x <= 0 or x * x <= 3 * y * y  # arg >= pi/6
            below_120 = x >= 0 or 3 * x * x < y * y  # arg < 2 pi/3
            at_most_60 = x >= 0 and y * y <= 3 * x * x  # arg <= pi/3
            above_150 = x < 0 and x * x > 3 * y * y  # arg > 5 pi/6
            if holds:
                count += 1
                if r > 0 and at_least_30 and below_120:
                    region = False
                if r < 0 and not (at_most_60 or above_150):
                    region = False
                if r == 0 and not (x * x >= 3 * y * y):
                    region = False
report("the Lemma for n = 3 is twice (a) and twice (b), on a grid of 25 * 25 * 12 points", good)
report(f"Theorem 2: (a) and (b) exclude the three regions, at the {count} grid points where they hold", region and count > 100)
near = [(Fr(8), Fr(10), Fr(1)), (Fr(1), Fr(-10), Fr(1))]
ok = True
for r, x, y in near:
    m = x * x + y * y
    ok = ok and (r - x) ** 2 >= 3 * y * y and (m - r * x) ** 2 >= 3 * r * r * y * y
report("(a) and (b) hold at one point with arg < pi/6 and one with arg > 2 pi/3 (r > 0), so the test is not empty", ok)

# 3: the matrix M of Theorem 1.
good = True
for b in (Fr(1, 7), Fr(1), Fr(5, 3)):
    for a in (b + Fr(1, 100), b + 1, 9 * b):
        M = [[a, -b, 0], [0, a, -b], [-b, 0, a]]
        good = good and sign_symmetric(M) and is_p_matrix(M)
        good = good and [minor(M, x, x) for x in sets(3, 2)] == [a * a] * 3 and det(M) == a**3 - b**3
        good = good and minor(M, (0, 1), (0, 2)) * minor(M, (0, 2), (0, 1)) == a * b**3
        good = good and minor(M, (0, 1), (1, 2)) * minor(M, (1, 2), (0, 1)) == a * b**3
        good = good and minor(M, (0, 2), (1, 2)) * minor(M, (1, 2), (0, 2)) == a * b**3
        # characteristic polynomial (X - (a - b)) (X^2 - (2a + b) X + a^2 + ab + b^2); its nonreal roots are a + b/2 +- i b sqrt(3)/2
        good = good and E(M, 1) == (a - b) + (2 * a + b) and E(M, 2) == (a - b) * (2 * a + b) + a * a + a * b + b * b
        good = good and E(M, 3) == (a - b) * (a * a + a * b + b * b)
        good = good and (a + b / 2) ** 2 + 3 * b * b / 4 == a * a + a * b + b * b and 2 * (a + b / 2) == 2 * a + b
report("Theorem 1: M is a sign symmetric P-matrix with the printed minors and eigenvalues, for 9 pairs a > b > 0", good)
M = [[Fr(1), Fr(-2), 0], [0, Fr(1), Fr(-2)], [Fr(-2), 0, Fr(1)]]
report("wrong variant noticed: with a < b the matrix M is not a P-matrix", not is_p_matrix(M))
M = [[Fr(3), Fr(-1), 0], [0, Fr(3), Fr(1)], [Fr(-1), 0, Fr(3)]]
report("wrong variant noticed: with one sign turned M is not sign symmetric", not sign_symmetric(M))


# 4: Theorem 4.
def A(d, s):
    return [[Fr(1), Fr(0), Fr(-1), Fr(0)], [-s * d, d, Fr(0), s], [Fr(0), -d, d, Fr(0)], [-s * d, Fr(0), d, Fr(1)]]


def name(x):
    return "".join(str(i + 1) for i in x)


good = True
points = [(Fr(p, 3), Fr(q, 7)) for p in range(1, 8) for q in range(0, 8)]  # 7 values of d, 8 of s, with s = 0 and s = 1
for d, s in points:
    a = A(d, s)
    good = good and [a[i][i] for i in range(4)] == [1, d, d, 1]
    good = good and all(minor(a, x, x) == a[x[0]][x[0]] * a[x[1]][x[1]] for x in sets(4, 2))
    good = good and minor(a, (0, 1, 2), (0, 1, 2)) == d * d * (1 - s) == minor(a, (1, 2, 3), (1, 2, 3))
    good = good and minor(a, (0, 1, 3), (0, 1, 3)) == d == minor(a, (0, 2, 3), (0, 2, 3)) and det(a) == d * d * (1 - s) ** 2
    good = good and all(a[i][j] * a[j][i] == 0 for i in range(4) for j in range(4) if i != j)
    printed = {
        ("12", "13"): d * d * s, ("24", "34"): d * d * s,
        ("12", "23"): d**3 * s, ("13", "23"): d**3 * s, ("23", "24"): d**3 * s, ("23", "34"): d**3 * s,
        ("12", "34"): d * d * s * s,
        ("123", "124"): d**3 * s * (1 - s), ("123", "134"): d**3 * s * (1 - s), ("124", "234"): d**3 * s * (1 - s), ("134", "234"): d**3 * s * (1 - s),
        ("124", "134"): d * d * s * (2 - s),
    }
    for k in (2, 3):
        for x, y in combinations(sets(4, k), 2):
            product = minor(a, x, y) * minor(a, y, x)
            good = good and product == printed.get((name(x), name(y)), 0)
    good = good and (E(a, 1), E(a, 2), E(a, 3), E(a, 4)) == (2 * (1 + d), d * d + 4 * d + 1, 2 * d * (1 + d * (1 - s)), d * d * (1 - s) ** 2)
    good = good and sign_symmetric(a) and (is_p_matrix(a) == (s < 1))
report(f"Theorem 4: principal minors, the list of products of opposite minors and the characteristic polynomial of A(d, s) at {len(points)} rational points", good)
a = A(Fr(5, 4), Fr(3, 2))
report("wrong variant noticed: A(d, s) with s = 3/2 is not sign symmetric", not sign_symmetric(a))


# Polynomials in t modulo c(t) = 529 t^3 - 22 t^2 - 50 t - 11, as lists [c0, c1, c2].
def reduce(p):
    p = list(p) + [Fr(0)] * 5
    for k in range(len(p) - 1, 2, -1):
        lead = p[k] / 529
        p[k] = Fr(0)
        p[k - 1] += 22 * lead
        p[k - 2] += 50 * lead
        p[k - 3] += 11 * lead
    return p[:3]


def pmul(p, q):
    out = [Fr(0)] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            out[i + j] += x * y
    return reduce(out)


def padd(*ps):
    return [sum(p[i] for p in ps) for i in range(3)]


def scale(c, p):
    return [c * x for x in p]


one = [Fr(1), Fr(0), Fr(0)]
tt = [Fr(0), Fr(1), Fr(0)]
d = [Fr(14137, 28792), Fr(33221, 28792), Fr(53429, 28792)]
u = [Fr(50525, 57584), Fr(41617, 57584), Fr(309465, 57584)]
r = padd(scale(2, one), scale(2, d), scale(-2, u))
u2 = pmul(pmul(u, u), padd(one, tt))  # u^2 (1 + t)
first = padd(u2, scale(2, pmul(u, r)), scale(-1, pmul(d, d)), scale(-4, d), scale(-1, one))
second = padd(pmul(u2, r), scale(-2, d))
report("u^2 (1 + t) + 2ur = d^2 + 4d + 1 and u^2 (1 + t) r = 2d modulo the cubic", all(x == 0 for x in first) and all(x == 0 for x in second))
wrong_d = [Fr(14137, 28792), Fr(33221, 28792), Fr(53428, 28792)]
wrong_r = padd(scale(2, one), scale(2, wrong_d), scale(-2, u))
report("wrong variant noticed: with 53428 in place of 53429 in d the second identity fails", any(x != 0 for x in padd(pmul(u2, wrong_r), scale(-2, wrong_d))))


def cubic(x):
    return 529 * x**3 - 22 * x**2 - 50 * x - 11


lo, hi = Fr(40352, 100000), Fr(40353, 100000)
report("the cubic has a root t between 0.40352 and 0.40353, and it is increasing for t >= 1/4 and negative on [0, 1/4]", cubic(lo) < 0 < cubic(hi) and all(cubic(Fr(k, 400)) < 0 for k in range(0, 101)) and 3 * 529 * Fr(1, 16) - 44 * Fr(1, 4) - 50 > 0)
value = lambda p, x: p[0] + p[1] * x + p[2] * x * x
report("d = 1.2587..., u = 2.0441..., r > 0", Fr(12587, 10000) < value(d, lo) < value(d, hi) < Fr(12588, 10000) and Fr(20441, 10000) < value(u, lo) < value(u, hi) < Fr(20442, 10000) and value(r, lo) > 0 and value(r, hi) > 0)
low, high = lo, hi
for _ in range(60):
    mid = (low + high) / 2
    low, high = (mid, high) if cubic(mid) < 0 else (low, mid)
print(f"     for the reader, in floating point: t = {float(low):.8f}, tan phi = {math.sqrt(low):.6f}, phi / pi = {math.atan(math.sqrt(low)) / math.pi:.9f}")

# the direct sum with an identity matrix
a = A(Fr(5, 4), Fr(499, 500))
big = [row + [Fr(0), Fr(0)] for row in a] + [[Fr(0)] * 4 + [Fr(1), Fr(0)], [Fr(0)] * 4 + [Fr(0), Fr(1)]]
report("the direct sum of A(5/4, 499/500) with the identity matrix of order 2 is a sign symmetric P-matrix", sign_symmetric(big) and is_p_matrix(big))

# 5: the example in whole numbers.
W = [[2000, 0, -2000, 0], [-2495, 2500, 0, 1996], [0, -2500, 2500, 0], [-2495, 0, 2500, 2000]]
Wf = [[Fr(x) for x in row] for row in W]
good = Wf == [[2000 * x for x in row] for row in A(Fr(5, 4), Fr(499, 500))] and sign_symmetric(Wf) and is_p_matrix(Wf)
coefficients = [Fr(1), -E(Wf, 1), E(Wf, 2), -E(Wf, 3), E(Wf, 4)]  # X^4 - E1 X^3 + E2 X^2 - E3 X + E4


def poly(z, c):
    re, im = Fr(0), Fr(0)
    for x in c:
        re, im = re * z[0] - im * z[1] + x, re * z[1] + im * z[0]
    return re, im


derivative = [4 * coefficients[0], 3 * coefficients[1], 2 * coefficients[2], coefficients[3]]
z = (Fr(4000), Fr(2600))
for _ in range(40):  # Newton's method with rounding to 1/1000
    p, q = poly(z, coefficients), poly(z, derivative)
    norm = q[0] ** 2 + q[1] ** 2
    step = ((p[0] * q[0] + p[1] * q[1]) / norm, (p[1] * q[0] - p[0] * q[1]) / norm)
    z = (Fr(round((z[0] - step[0]) * 1000), 1000), Fr(round((z[1] - step[1]) * 1000), 1000))
p, q = poly(z, coefficients), poly(z, derivative)
# a root lies within 4 |p / p'| of z; compare squares to stay exact
radius_squared = 16 * (p[0] ** 2 + p[1] ** 2) / (q[0] ** 2 + q[1] ** 2)
# the disc lies in Im > 0.635 Re, Re > 0 if the distance from z to the line 1000 Im = 635 Re is larger than the radius
distance_squared = (1000 * z[1] - 635 * z[0]) ** 2 / (1000**2 + 635**2)
good = good and z[0] > 0 and 1000 * z[1] > 635 * z[0] and distance_squared > radius_squared and radius_squared < z[0] ** 2
report(f"the example 2000 A(5/4, 499/500): a sign symmetric P-matrix with an eigenvalue near {float(z[0]):.3f} + {float(z[1]):.3f} i, Im/Re > 0.635 (Im/Re is about {float(z[1] / z[0]):.5f})", good)
report("and its argument is above pi/6: Im/Re > 0.635 > 1/sqrt(3)", 3 * Fr(635, 1000) ** 2 > 1)

print(f"checks: {checks}, failures: {failures}")
sys.exit(1 if failures else 0)
