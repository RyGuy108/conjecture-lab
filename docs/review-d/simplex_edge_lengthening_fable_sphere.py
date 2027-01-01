"""Task J2c, program 3: Proposition 4 of problems/simplex_edge_lengthening/PROOF.md (spherical case), from the
definitions.  FLOATING POINT (numpy, double precision) except part (A), which uses mpmath with 40 digits; so this
is evidence, not proof.

Statement: points x_i of S^N on a small sphere of angular radius r < pi/2, 0 < t <= arcsin(cos^2 r).  Then the matrix
M with M_ii = 1, M_ij = cos(d_ij + t) is positive definite, so M is the Gram matrix of independent unit vectors y_i,
and (new sentence) d(y_i, y_j) = arccos(M_ij) equals d_ij + t because d_ij + t <= pi.

(A) mpmath: arcsin(cos^2 r) < pi - 2r on a grid of 20000 values of r in (0, pi/2), and the two cases of the new
    reason: for r <= pi/4 the right side is >= pi/2; for r >= pi/4, cos^2 r <= sin 2r and tan r >= 1/2.
(B) random configurations, N = 1..6, m = 2..14 (also m > N + 1 and antipodal pairs on the small sphere, d = 2r):
    d_ij <= 2r; d_ij + t <= pi; lambda_min(M) >= 1 - cos t (what the proof shows); arccos(M_ij) = d_ij + t;
    and the two Schur steps C - cos^2 r J >= 0, (J - sin d) - (1 - sqrt(1 - cos^4 r)) J >= 0.
(C) where the condition is needed: for two points with d = 3 and t = 1/2, M is positive definite but the distance of
    y_0, y_1 is 2 pi - 3.5, not 3.5.  (Not a case of the Proposition: there t > arcsin(cos^2 r).)
"""
import math
import sys
import time

import mpmath
import numpy as np

T0 = time.time()
rng = np.random.default_rng(7)
FAIL = []
COUNT = {}


def need(cond, what):
    COUNT[what] = COUNT.get(what, 0) + 1
    if not cond:
        FAIL.append(what)


# (A)
mpmath.mp.dps = 40
gap_min = None
K = 20000
for i in range(1, K):
    r = mpmath.pi / 2 * i / K
    b = mpmath.asin(mpmath.cos(r) ** 2)
    gap = mpmath.pi - 2 * r - b
    need(gap > 0, "(A) arcsin(cos^2 r) < pi - 2r (mpmath, 40 digits)")
    if r <= mpmath.pi / 4:
        need(mpmath.pi - 2 * r >= mpmath.pi / 2 >= b, "(A) r <= pi/4: pi - 2r >= pi/2 >= arcsin(cos^2 r)")
    if r >= mpmath.pi / 4:
        need(mpmath.pi - 2 * r <= mpmath.pi / 2 and mpmath.cos(r) ** 2 <= mpmath.sin(2 * r) and mpmath.tan(r) >= 0.5,
             "(A) r >= pi/4: pi - 2r <= pi/2, cos^2 r <= sin 2r, tan r >= 1/2")
    rel = gap / (mpmath.pi - 2 * r)
    if gap_min is None or rel < gap_min[0]:
        gap_min = (rel, r)
print("(A) smallest (pi - 2r - arcsin(cos^2 r)) / (pi - 2r) on the grid: %.6f at r = %.6f" % (gap_min[0], gap_min[1]))


# (B)
def config(N, m, r, antipodal):
    u = rng.normal(size=(m, N))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    if antipodal and m >= 2:
        for k in range(0, m - 1, 2):
            if rng.random() < 0.7:
                u[k + 1] = -u[k]
    x = np.zeros((m, N + 1))
    x[:, 0] = math.cos(r)
    x[:, 1:] = math.sin(r) * u
    return x


worst_eig = None
max_sum = 0.0
nconf = 0
for N in range(1, 7):
    for m in (2, 3, 4, N + 1, N + 2, 9, 14):
        for r in (1e-3, 0.1, 0.5, math.pi / 4 - 1e-6, math.pi / 4, math.pi / 4 + 1e-6, 1.0, 1.3, 1.5, math.pi / 2 - 1e-3):
            for antipodal in (False, True):
                x = config(N, m, r, antipodal)
                C = np.clip(x @ x.T, -1.0, 1.0)
                np.fill_diagonal(C, 1.0)
                d = np.arccos(C)
                np.fill_diagonal(d, 0.0)
                need(d.max() <= 2 * r + 1e-7, "(B) d_ij <= 2r")
                J = np.ones((m, m))
                need(np.linalg.eigvalsh(C - math.cos(r) ** 2 * J).min() >= -1e-9, "(B) C - cos^2 r J >= 0")
                sd = np.sin(d)
                need(np.linalg.eigvalsh((J - sd) - (1 - math.sqrt(1 - math.cos(r) ** 4)) * J).min() >= -1e-7,
                     "(B) (J - sin d) - (1 - sqrt(1-cos^4 r)) J >= 0")
                bound = math.asin(math.cos(r) ** 2)
                for frac in (1.0, 0.999, 0.5, 1e-2):
                    t = bound * frac
                    M = np.cos(d + t)
                    np.fill_diagonal(M, 1.0)
                    lam = np.linalg.eigvalsh(M).min()
                    need(lam >= (1 - math.cos(t)) - 1e-8, "(B) lambda_min(M) >= 1 - cos t > 0")
                    off = d + t
                    np.fill_diagonal(off, 0.0)
                    max_sum = max(max_sum, off.max() / math.pi)
                    need(off.max() < math.pi, "(B) d_ij + t < pi")
                    back = np.arccos(np.clip(M, -1, 1))
                    np.fill_diagonal(back, 0.0)
                    need(np.abs(back - off).max() <= 1e-6, "(B) arccos(M_ij) = d_ij + t")
                    # the y_i themselves: Cholesky factor of M, rows are unit vectors with the right distances
                    # (only where 1 - cos t is above the rounding error of double precision; for r near pi/2 and
                    # the smallest t it is about 1e-17, and then positive definiteness cannot be seen in floating point)
                    if 1 - math.cos(t) > 1e-9:
                        L = np.linalg.cholesky(M)
                        need(abs(np.linalg.norm(L, axis=1) - 1).max() <= 1e-9 and np.linalg.matrix_rank(L) == m,
                             "(B) y_i from the Cholesky factor: unit and independent")
                    else:
                        COUNT["(B) skipped Cholesky: 1 - cos t below 1e-9"] = COUNT.get("(B) skipped Cholesky: 1 - cos t below 1e-9", 0) + 1
                    ex = lam - (1 - math.cos(t))
                    worst_eig = ex if worst_eig is None or ex < worst_eig else worst_eig
                    nconf += 1
print("(B) configurations:", nconf, "; largest (d_ij + t)/pi seen: %.6f" % max_sum,
      "; smallest lambda_min(M) - (1 - cos t): %.3e" % worst_eig)

# (C)
d01, t = 3.0, 0.5
M = np.array([[1.0, math.cos(d01 + t)], [math.cos(d01 + t), 1.0]])
need(np.linalg.eigvalsh(M).min() > 0, "(C) M positive definite for d = 3, t = 1/2")
need(abs(math.acos(M[0, 1]) - (2 * math.pi - 3.5)) < 1e-12 and abs(math.acos(M[0, 1]) - 3.5) > 0.5,
     "(C) but the distance of y_0, y_1 is 2 pi - 3.5, so d + t <= pi is needed for the last step")

for k in sorted(COUNT):
    print(f"{COUNT[k]:7d} checks: {k}")
print("time %.1f s" % (time.time() - T0))
if FAIL:
    print("failed:", sorted(set(FAIL)))
    print("FAIL")
    sys.exit(1)
print("OK")
