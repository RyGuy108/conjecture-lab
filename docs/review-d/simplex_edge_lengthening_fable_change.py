"""Task J2c, program 1: Theorem 2 of problems/simplex_edge_lengthening/PROOF.md, from the definitions.

Everything here is exact.  A simplex is given by rational (integer) edge lengths d_ij; it exists and is
nondegenerate exactly if the Gram matrix G(d^2)_{jk} = (d_0j^2 + d_0k^2 - d_jk^2)/2 is positive definite, and then
det G(d^2) = (n! V)^2.  Checked for n = 2..5:

 (E)  X_t exists: G((d+t)^2) is positive definite.
 (T2b) second statement: det G((d+t)^2) / det G(d^2) >= (1 + t/dbar)^(2n)   (rational numbers, exact),
       with equality exactly for the regular simplices among the samples.
 (T2a) first statement: det G_t^(1/2n) >= det G^(1/2n) + t ((n+1)/2^n)^(1/2n), decided with integer 2n-th roots
       to 40 digits (a rigorous lower bound of the left side against rigorous upper bounds on the right).
 (chain) the three steps of the proof: Minkowski for the three matrices, Theorem 1(c) with s = 1/2 in the form
       det G(d)^2 >= det G(d^2) (n+1)/2^n, and Korchmaros' inequality det G(d^2)^(n+1) <= ((n+1)/2^n)^(n+1) prod d^4.
 (eq)  regular simplices give equality in both statements; simplices one unit away from regular with edge 10^6
       give strict inequality.
"""
import itertools
import random
import sys
import time
from fractions import Fraction as Fr

random.seed(20261231)
T0 = time.time()
FAIL = []
COUNT = {}


def need(cond, what):
    COUNT[what] = COUNT.get(what, 0) + 1
    if not cond:
        FAIL.append(what)


def gram(D):
    m = len(D)
    return [[(D[0][j] + D[0][k] - D[j][k]) / 2 for k in range(1, m)] for j in range(1, m)]


def det_and_pd(A):
    """Determinant by elimination without pivoting; pd is True iff all leading principal minors are > 0."""
    n = len(A)
    A = [row[:] for row in A]
    det = Fr(1)
    pd = True
    for i in range(n):
        p = A[i][i]
        if p <= 0:
            pd = False
        if p == 0:
            # fall back to a pivot search only to get the determinant; the matrix is not positive definite
            for r in range(i + 1, n):
                if A[r][i] != 0:
                    A[i], A[r] = A[r], A[i]
                    det = -det
                    p = A[i][i]
                    break
            else:
                return Fr(0), False
        det *= p
        for r in range(i + 1, n):
            f = A[r][i] / p
            if f:
                for c in range(i, n):
                    A[r][c] -= f * A[i][c]
    return det, pd


def sq_array(d, t=0, power=2):
    m = len(d)
    return [[Fr(0) if i == j else (d[i][j] + t) ** power for j in range(m)] for i in range(m)]


def iroot(x, k):
    """floor(x^(1/k)) for an integer x >= 0."""
    if x < 2:
        return x
    r = 1 << ((x.bit_length() + k - 1) // k)
    while True:
        s = ((k - 1) * r + x // r ** (k - 1)) // k
        if s >= r:
            return r
        r = s


SC = 10 ** 40


def root_bounds(q, k):
    """integers lo, hi with lo <= q^(1/k) * SC <= hi, hi - lo <= 1 (q a positive Fraction)."""
    lo = iroot(q.numerator * SC ** k // q.denominator, k)
    return lo, lo + 1


def check(d, ts, regular):
    m = len(d)
    n = m - 1
    star = Fr(n + 1, 2 ** n)  # det of the Gram matrix of the regular simplex with edge 1
    edges = [d[i][j] for i in range(m) for j in range(i + 1, m)]
    # the flag passed in is only a hint; a random sample can be regular by chance
    assert (not regular) or len(set(edges)) == 1
    regular = len(set(edges)) == 1
    dbar = Fr(sum(edges), len(edges))
    g2, pd2 = det_and_pd(gram(sq_array(d)))
    assert pd2 and g2 > 0
    g1, pd1 = det_and_pd(gram(sq_array(d, 0, 1)))
    need(pd1, "X^(1/2) exists (G(d) positive definite)")
    need(g1 * g1 >= g2 * star, "Theorem 1(c), s=1/2: det G(d)^2 >= det G(d^2) (n+1)/2^n")
    need((g1 * g1 == g2 * star) == regular, "Theorem 1(c), s=1/2: equality exactly for regular samples")
    prod = Fr(1)
    for e in edges:
        prod *= e
    need(g2 ** (n + 1) <= star ** (n + 1) * prod ** 4, "Korchmaros (Corollary 2)")
    worst = None
    for t in ts:
        gt, pdt = det_and_pd(gram(sq_array(d, t)))
        need(pdt, "X_t exists (G((d+t)^2) positive definite)")
        if not pdt:
            continue
        ratio = gt / g2
        bound = (1 + t / dbar) ** (2 * n)
        need(ratio >= bound, "Theorem 2, second statement (exact)")
        need((ratio == bound) == regular, "Theorem 2, second statement: equality exactly for regular samples")
        # first statement with roots of order 2n
        lo_t, hi_t = root_bounds(gt, 2 * n)
        lo_0, hi_0 = root_bounds(g2, 2 * n)
        lo_s, hi_s = root_bounds(star, 2 * n)
        if regular:
            # u_t = (d+t) u_*, u = d u_*: exact identities instead of roots
            e = edges[0]
            need(gt == (e + t) ** (2 * n) * star and g2 == e ** (2 * n) * star,
                 "regular: equality in the first statement (exact)")
        else:
            need(lo_t * 1 > hi_0 + t * hi_s, "Theorem 2, first statement, strict (40 digits, rigorous)")
            # Minkowski step, roots of order n
            a_lo, _ = root_bounds(gt, n)
            _, b_hi = root_bounds(g2, n)
            _, c_hi = root_bounds(g1, n)
            _, s_hi = root_bounds(star, n)
            need(a_lo >= b_hi + 2 * t * c_hi + t * t * s_hi - 4 * (1 + t + t * t),
                 "Minkowski step for G(d^2) + 2t G(d) + t^2 G(1) (40 digits)")
            gap = Fr(lo_t - hi_0, SC) - t * Fr(hi_s, SC)
            rel = gap / (t * Fr(hi_s, SC))
            worst = rel if worst is None or rel < worst else worst
    return worst


def sym(m, f):
    d = [[Fr(0)] * m for _ in range(m)]
    for i in range(m):
        for j in range(i + 1, m):
            d[i][j] = d[j][i] = Fr(f(i, j))
    return d


TS = [Fr(1, 1000), Fr(1, 3), Fr(1), Fr(7), Fr(1000)]
nsimp = 0
closest = {}
for n in range(2, 6):
    m = n + 1
    # regular simplices
    for e in (1, 3, Fr(7, 5), 10 ** 6):
        check(sym(m, lambda i, j: e), TS, True)
        nsimp += 1
    # one unit away from regular, edge 10^6: near equality
    pairs = list(itertools.combinations(range(m), 2))
    for trial in range(40):
        delta = {p: random.choice((-1, 0, 1)) for p in pairs}
        if len(set(delta.values())) == 1:
            delta[pairs[0]] += 1
        d = sym(m, lambda i, j: 10 ** 6 + delta[(i, j)])
        if det_and_pd(gram(sq_array(d)))[1]:
            w = check(d, TS, False)
            closest[n] = w if n not in closest or w < closest[n] else closest[n]
            nsimp += 1
    # random integer edges in windows of different width (rejection sampling), wide windows give flat simplices
    for lo, hi, tries in ((90, 100, 150), (60, 100, 300), (30, 100, 2500), (5, 100, 8000 if n <= 3 else 6000)):
        got = 0
        for trial in range(tries):
            d = sym(m, lambda i, j: random.randint(lo, hi))
            if not det_and_pd(gram(sq_array(d)))[1]:
                continue
            t_extra = Fr(random.randint(1, 500), random.randint(1, 50))
            check(d, TS + [t_extra], False)
            nsimp += 1
            got += 1
            if got >= 120:
                break
# all integer triangles with edges <= 24 (exhaustive for n = 2), including the thinnest ones
for a in range(1, 25):
    for b in range(a, 25):
        for c in range(b, 25):
            if c < a + b:
                d = sym(3, lambda i, j: (a, b, c)[i + j - 1])
                check(d, [Fr(1, 10), Fr(1), Fr(50)], a == b == c)
                nsimp += 1
# thin tetrahedra: an integer triangle base and an apex close to its plane are hard to get with integer edges,
# so take "needles": three edges 1 at one vertex almost collinear is impossible; use two long opposite edges
for L in (20, 200, 2000):
    d = sym(4, lambda i, j: 1 if (i, j) in ((0, 1), (2, 3)) else L)
    if det_and_pd(gram(sq_array(d)))[1]:
        check(d, TS, False)
        nsimp += 1

for k in sorted(COUNT):
    print(f"{COUNT[k]:7d} checks: {k}")
print("simplices:", nsimp)
for n in sorted(closest):
    print(f"n={n}: smallest relative excess (V_t^(1/n) - V^(1/n) - t V_*^(1/n)) / (t V_*^(1/n)) near regular, edge 10^6:",
          float(closest[n]))
print("time %.1f s" % (time.time() - T0))
if FAIL:
    print("failed:", sorted(set(FAIL)))
    print("FAIL")
    sys.exit(1)
print("OK")
