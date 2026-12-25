"""Second check of the records X of x.cpp, by another method: numpy doubles (rounding to nearest) with an a-priori error
bound for the Cholesky test (Higham, Accuracy and Stability of Numerical Algorithms, Thm 10.5; Rump 2006); see
PROOF_LOWFIELD.md, "Second check of the boxes".

    check_x.py FOLDER [all | all:p/n | slab ...]        FOLDER has the subfolder X written by run.py

The bisection tree is replayed exactly by recs.py. y in m*^perp is written y = P eta with the non-orthogonal basis that
eliminates vertex 0, which is not the basis of x.cpp.
"""

import sys
import time

import numpy as np
from recs import S, xslab
from slabs import HX

r5 = 5**0.5
ph = (1 + r5) / 2
Nn = []
for c in range(3):
    for s in (-1, 1):
        for t in (-1, 1):
            v = [0, s, t * ph]
            Nn.append([v[(i - c) % 3] for i in range(3)])
N = np.array(Nn) / np.sqrt(ph * ph + 1)
A = (abs(N @ N.T + 1 / r5) < 1e-9) * 1.0
assert (A.sum(0) == 5).all()  # exactness of A: exact.py
ms = N[:, 2]
Pm = np.zeros((12, 11))
Pm[1:, :] = np.eye(11)
Pm[0] = -np.round(ms[1:] / ms[0]) * (abs(abs(ms[1:] / ms[0]) - 1) < 1e-9)
g2 = [v for v in range(1, 12) if 0.5 < abs(ms[v] / ms[0]) < 0.7]
assert len(g2) == 4
for v in g2:
    Pm[0, v - 1] = -np.sign(ms[v] / ms[0]) * (ph - 1)  # exact values: 0,+-1,+-1/phi
assert abs(ms @ Pm).max() < 1e-15 and set(np.round(abs(Pm[0]), 6)) == {0.0, 1.0, 0.618034}
Jt = np.array([[0, 1, 2, 2], [1, 2, 0, 2], [2, 0, 2, 1], [2, 2, 1, 0]], float)
Kt = np.array([[0, -1, -1, 1], [-1, -1, 0, -1], [-1, 0, -1, -1], [1, -1, -1, 0]], float)


def test(h):
    """Energy and M of an exact state of 4-theta type near the critical one (cos, sin from q = tan(t/2)); error < 1e-12."""
    t = np.arccos([-0.7946545, -0.1875925, 0.1875925, 0.7946545])
    for x in np.linspace(0, h, int(h / 0.1) + 2):
        for _ in range(8):
            c, s = np.cos(t), np.sin(t)
            g = -s * (Jt @ c) + c * (Kt @ s) + x * s
            H = np.outer(s, s) * Jt + np.outer(c, c) * Kt + np.diag(-c * (Jt @ c) - s * (Kt @ s) + x * c)
            t = t - np.linalg.solve(H, g)
    q = np.tan(t / 2)
    c = (1 - q * q) / (1 + q * q)
    s = 2 * q / (1 + q * q)
    return 1.5 * (c @ Jt @ c + s @ Kt @ s) - 3 * h * c.sum(), 3 * c.sum()


SG = np.array([[1 - 2 * (k >> d & 1) for d in range(4)] for k in range(16)], float)
u = 2.0**-53


def boxes(B, lam, F, M, cut):
    """A boolean array: is every corner matrix certified positive definite?"""
    n = len(B)
    C = A[None] + lam[:, :, None] * np.eye(12)[None]
    c = B[:, None, :4] + SG[None] * B[:, None, 4:]  # n,16,4 (exact)
    dm = c[:, :, 1:2] * N[:, 0] + c[:, :, 2:3] * N[:, 1]
    dmc = B[:, 1:2] * N[:, 0] + B[:, 2:3] * N[:, 1]
    kap = np.einsum("i,nij,j->n", ms, C, ms)
    kp = np.maximum(kap, 0) + 1e-9  # kp >= max(kappa,0) for the exact kappa
    V = np.empty((n, 16, 12, 12))
    V[..., :11] = Pm - ms[:, None] * ((dm @ Pm)[:, :, None, :]) / 4
    V[..., 11] = c[:, :, 3:4] * ms / 4
    X = np.matmul(V.transpose(0, 1, 3, 2), np.matmul(C[:, None], V))
    k = np.empty((n, 16, 12))
    k[..., :11] = -((dm - dmc[:, None]) @ Pm)
    k[..., 11] = c[:, :, 3] - B[:, None, 3]
    X -= (kp[:, None, None, None] / 16) * k[..., :, None] * k[..., None, :]
    l = c[:, :, 0:1] * V[..., :11].sum(2)
    X[..., :11, 11] -= l
    X[..., 11, :11] -= l
    U = F[:, None] - (c[:, :, 0] - B[:, None, 0]) * M[:, None] + cut
    X[..., 11, 11] -= lam.sum(1)[:, None] + 2 * U
    La = 5 + abs(lam).max(1)
    K = (
        60 * La + 300
    )  # K >= sum of absolute values of all terms of an entry (PROOF_LOWFIELD.md); an entry needs < 100 roundings
    s = (
        12 * 200 * u * K + 1e-11 + 40 * u * np.trace(abs(X), axis1=2, axis2=3).max(1)
    )  # entry errors (norm <= 12 max), errors of F and M (<1e-12, factor 2), Cholesky backward error gamma_13 trace, all doubled
    X[..., range(12), range(12)] -= s[:, None, None]
    ok = np.ones(n, bool)
    try:
        np.linalg.cholesky(X)
    except np.linalg.LinAlgError:
        for i in range(n):
            try:
                np.linalg.cholesky(X[i])
            except np.linalg.LinAlgError:
                ok[i] = False
    return ok, s.max()


def slab(k, mod=None, base=None):
    t = time.time()
    (h0, h1, cut, dT), o, lam = xslab(k, base)
    O = o["O"]
    assert (h0, h1) == tuple(map(float, S["X"][k][:2])) and cut == (0.0036 if S["X"][k][2] == "cut" else 0)
    s = o["S"]
    assert ((s[:, 1] - s[:, 5]) * (ph * ph) + (s[:, 2] - s[:, 6]) * ph > 1 + 1e-12).all()  # outside the triangle
    a = o["A"]
    am = np.zeros(len(a))
    for x in (-1, 1):
        for y in (-1, 1):
            am = np.maximum(
                am,
                abs((a[:, 1:2] + x * a[:, 5:6]) * N[:, 0] + (a[:, 2:3] + y * a[:, 6:7]) * N[:, 1] + N[:, 2]).sum(1),
            )
    assert (a[:, 3] - a[:, 7] > am + 1e-12).all()
    if mod:
        O, lam = mod(O, lam)
    hs, ix = np.unique(O[:, 0], return_inverse=True)
    E = np.array([test(h) for h in hs])
    bad = 0
    sm = 0
    if cut:
        assert cut >= ((2.93808 - h1) * (4.7228 - E[:, 1])).max() + 1e-9 and h1 == float(HX)
    F, M = E[ix, 0], E[ix, 1]
    for i in range(0, len(O), 1000):
        r, m = boxes(O[i : i + 1000], lam[i : i + 1000], F[i : i + 1000], M[i : i + 1000], cut)
        bad += (~r).sum()
        sm = max(sm, m)
    head = f"X slab {k} [{h0},{h1}]: {len(O)} boxes, not certified {bad}, largest shift {sm:.1e}"
    print(f"{head}, S {len(s)} A {len(a)} T {len(o['T'])}, {time.time() - t:.1f} s", flush=True)
    return bad


if __name__ == "__main__":
    folder, a = sys.argv[1], sys.argv[2:] or ["all"]
    ks = list(range(len(S["X"])))
    if a[0].startswith("all"):
        p, n = map(int, a[0][4:].split("/")) if ":" in a[0] else (0, 1)
        ks = ks[p::n]
    else:
        ks = list(map(int, a))
    b = sum(slab(k, base=folder) for k in ks)
    print("CHECK X", *a, "OK" if b == 0 else f"FAILED on {b} boxes")
    raise SystemExit(int(b != 0))
