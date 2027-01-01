"""Task J2c, program 6: the two values of the epsilon radius named in section 6 of
problems/election_solution_points/PROOF.md for the nine voters of Theorem 3: "f and eps at 0 (about 4.758) and at
(0, 0, 4) (about 4.487)".  Only eps is computed here; f is NOT computed (see the report).

Definition (majority rule, 9 voters in R^3): eps(x) = sup over y of the fifth largest of the numbers |v-x| - |v-y|.

EXACT (Fractions): a rational y with five voters gaining at least b, so eps(0) >= 4.757, eps(0,0,4) >= 4.486, and
  eps(0) >= 93/20 (what Part A needs at x = 0).
FLOATING POINT (numpy, evidence only):
  (a) candidate method: for each set S of five voters, max over y of min_{v in S} (|v-x| - |v-y|) is a concave
      problem whose maximiser lies in the affine hull of at most four voters of S with equal gains; all such points
      are formed and the fifth largest gain itself is evaluated at each of them.
  (b) branch and bound over cubes of y, which uses only the definition and that each gain is 1-Lipschitz in y:
      an upper bound for eps(x) to 2e-3.  In particular eps(0,0,4) < 4.65 = a.
"""
import itertools
import math
import sys
import time
from fractions import Fraction as Fr

import numpy as np

T0 = time.time()
FAIL = []
COUNT = {}


def need(cond, what):
    COUNT[what] = COUNT.get(what, 0) + 1
    if not cond:
        FAIL.append(what)


NINE_Q = [(-96, 0, 40), (-96, 0, -40), (48, 84, 40), (48, 84, -40), (48, -84, 40), (48, -84, -40), (8, 0, 0), (-4, 7, 0), (-4, -7, 0)]
NINE = np.array(NINE_Q, dtype=float)


def fifth(W, R, Y):
    gains = R[None, :] - np.linalg.norm(Y[:, None, :] - W[None, :, :], axis=2)
    return -np.sort(-gains, axis=1)[:, len(W) // 2]


def eps_candidates(W, x):
    R = np.linalg.norm(W - x, axis=1)
    n = len(W)
    cands = [w for w in W] + [x]
    for k in (2, 3, 4):
        for A in itertools.combinations(range(n), k):
            v1 = W[A[0]]
            E = np.array([W[j] - v1 for j in A[1:]])
            Gm = 2 * E @ E.T
            if abs(np.linalg.det(Gm)) < 1e-9:
                continue
            b0 = np.array([R[A[0]] ** 2 - R[j] ** 2 - v1 @ v1 + W[j] @ W[j] for j in A[1:]]) - 2 * E @ v1
            b1 = np.array([-2 * (R[A[0]] - R[j]) for j in A[1:]])
            a0 = np.linalg.solve(Gm, b0)
            a1 = np.linalg.solve(Gm, b1)
            p = v1 + E.T @ a0
            q = E.T @ a1
            u = p - v1
            qa = q @ q - 1
            qb = 2 * (q @ u + R[A[0]])
            qc = u @ u - R[A[0]] ** 2
            if abs(qa) < 1e-13:
                roots = [-qc / qb] if abs(qb) > 1e-13 else []
            else:
                disc = qb * qb - 4 * qa * qc
                roots = [(-qb + math.sqrt(disc)) / (2 * qa), (-qb - math.sqrt(disc)) / (2 * qa)] if disc >= 0 else []
            for e in roots:
                cands.append(p + e * q)
    Y = np.array(cands)
    vals = fifth(W, R, Y)
    i = int(np.argmax(vals))
    return float(vals[i]), Y[i], len(Y)


def eps_bb(W, x, tol=2e-3):
    R = np.linalg.norm(W - x, axis=1)
    lo = (W - R[:, None]).min(axis=0)
    hi = (W + R[:, None]).max(axis=0)
    half = float((hi - lo).max()) / 2
    cells = ((lo + hi) / 2)[None, :]
    offs = np.array(list(itertools.product((-1, 1), repeat=3)), dtype=float)
    best = 0.0
    most = 0
    while True:
        hd = half * math.sqrt(3)
        vals = np.concatenate([fifth(W, R, cells[i:i + 200000]) for i in range(0, len(cells), 200000)])
        best = max(best, float(vals.max()))
        most = max(most, len(cells))
        if hd < tol:
            return best, best + hd, most
        cells = cells[vals + hd >= best]
        half /= 2
        cells = (cells[:, None, :] + half * offs[None, :, :]).reshape(-1, 3)


def gain_at_least(v, x, y, b):
    A = sum((Fr(a) - c) ** 2 for a, c in zip(v, x))
    B = sum((Fr(a) - c) ** 2 for a, c in zip(v, y))
    c = A - B - b * b
    return c >= 0 and c * c >= 4 * b * b * B


for x, text, lower in (((0, 0, 0), 4.758, Fr(4757, 1000)), ((0, 0, 4), 4.487, Fr(4486, 1000))):
    xf = np.array(x, dtype=float)
    val, y, ncand = eps_candidates(NINE, xf)
    lo, up, most = eps_bb(NINE, xf)
    print(f"x = {x}: candidate method eps = {val:.5f} at y = ({y[0]:.4f}, {y[1]:.4f}, {y[2]:.4f}) ({ncand} candidates);"
          f" branch and bound: {lo:.5f} <= eps <= {up:.5f} (at most {most} cubes on a level); the text says about {text}")
    need(abs(val - text) < 6e-4, "eps agrees with the number in the text to three decimals")
    need(lo - 1e-9 <= val <= up + 1e-9, "candidate value within the branch and bound bracket")
    yq = tuple(Fr(round(float(c) * 10 ** 6), 10 ** 6) for c in y)
    xq = tuple(Fr(c) for c in x)
    cnt = sum(1 for v in NINE_Q if gain_at_least(v, xq, yq, lower))
    need(cnt >= 5, "exact: five voters gain at least the lower bound (eps(0) >= 4.757, eps(0,0,4) >= 4.486)")
    if x == (0, 0, 0):
        need(sum(1 for v in NINE_Q if gain_at_least(v, xq, yq, Fr(93, 20))) >= 5, "exact: eps(0) >= 93/20")
    else:
        need(up < 4.65, "float: eps(0,0,4) < 4.65 = a")

for k in sorted(COUNT):
    print(f"{COUNT[k]:7d} checks: {k}")
print("time %.1f s" % (time.time() - T0))
if FAIL:
    print("failed:", sorted(set(FAIL)))
    print("FAIL")
    sys.exit(1)
print("OK")
