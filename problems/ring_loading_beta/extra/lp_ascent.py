"""LP/MILP trust-region ascent for the ring loading value alpha(u, v) (float heuristic only).

alpha = min over sign masks s of f_s(x), f_s convex piecewise linear in x = (u, v). At the current x the
near-minimising masks are collected (C DFS, near_min.c); each gets a constraint t <= sigma*(2P_k - S)
for a witness (k, sigma), with a binary choice (MILP, HiGHS) among witnesses tied at x; masks that
became minimal at rejected trial points are kept as single-witness cuts. Trust region in l_inf.
Needs numpy and highspy (not repo dependencies; run with a Python that has them).
Every candidate must be re-checked exactly (verify.py); this module proves nothing.
"""
import ctypes, numpy as np, highspy, json, sys, time
from fractions import Fraction
import subprocess, tempfile
from pathlib import Path
HERE = Path(__file__).parent
GOOD = HERE.parent / "controls/verify/good"
def _build(c_name):
    d = tempfile.mkdtemp(prefix="ringlp_")
    so = f"{d}/lib.so"
    subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", so, str(HERE / c_name)], check=True)
    return so
lib = ctypes.CDLL(_build('near_min.c'))
lib.alpha_near.restype = ctypes.c_double
lib.alpha_near.argtypes = [ctypes.c_int, ctypes.POINTER(ctypes.c_double), ctypes.POINTER(ctypes.c_double),
                           ctypes.c_double, ctypes.POINTER(ctypes.c_uint64), ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
MAXO = 200000
_buf = (ctypes.c_uint64 * MAXO)()

def alpha_near(u, v, delta=0.0, want=True):
    m = len(u); u = np.ascontiguousarray(u, float); v = np.ascontiguousarray(v, float)
    c = ctypes.c_int(0)
    a = lib.alpha_near(m, u.ctypes.data_as(ctypes.POINTER(ctypes.c_double)), v.ctypes.data_as(ctypes.POINTER(ctypes.c_double)),
                       delta, _buf, MAXO if want else 0, ctypes.byref(c))
    masks = [int(_buf[i]) for i in range(min(c.value, MAXO))] if want else []
    return a, masks, c.value

def alpha(u, v):
    return alpha_near(u, v, 0.0, False)[0]

def zcoef(mask, m):
    """z_i = v_i (bit 0) or -u_i (bit 1). return (a_u, a_v) so z = a_u*u + a_v*v elementwise."""
    b = np.array([(mask >> i) & 1 for i in range(m)])
    return -b.astype(float), (1 - b).astype(float)

def witness_rows(mask, m, u, v, eps):
    """all (k, sigma) with sigma*(2P_k - S) >= f_s - eps; returns list of coefficient rows over x=(u,v)."""
    au, av = zcoef(mask, m)
    z = au * u + av * v
    P = np.cumsum(z); S = P[-1]
    vals = 2 * P - S
    f = np.max(np.abs(vals))
    rows = []
    for k in range(m):
        for sg in (1, -1):
            if sg * vals[k] >= f - eps:
                c = np.where(np.arange(m) <= k, 1.0, -1.0) * sg
                rows.append(np.concatenate([c * au, c * av]))
    return f, rows

def solve(u, v, Z, C, r, eps_w=1e-7, time_limit=30):
    """max t over x in trust region. Z: masks with witness branching; C: masks with single witness."""
    m = len(u); n = 2 * m
    x0 = np.concatenate([u, v])
    h = highspy.Highs(); h.setOptionValue('output_flag', False)
    h.setOptionValue('time_limit', float(time_limit))
    inf = highspy.kHighsInf
    lo = np.maximum(0, x0 - r); hi = np.minimum(1, x0 + r)
    for j in range(n): h.addVar(lo[j], hi[j])
    h.addVar(-inf, inf)  # t at index n
    h.changeColCost(n, -1.0)
    for i in range(m):  # u_i + v_i <= 1
        h.addRow(-inf, 1.0, 2, np.array([i, m + i], dtype=np.int32), np.array([1.0, 1.0]))
    nb = 0
    BIGM = 2.0 * m * r + 1.0
    for mask in Z:
        f, rows = witness_rows(mask, m, u, v, eps_w)
        if len(rows) == 1:
            row = rows[0]; idx = np.nonzero(row)[0]
            h.addRow(0.0, inf, len(idx) + 1, np.append(idx, n).astype(np.int32), np.append(row[idx], -1.0))
        else:
            bidx = []
            for row in rows:
                b = h.getNumCol(); h.addVar(0, 1); h.changeColIntegrality(b, highspy.HighsVarType.kInteger); bidx.append(b); nb += 1
                idx = np.nonzero(row)[0]
                # row.x - t + M*(1-b) >= 0  ->  row.x - t - M b >= -M
                h.addRow(-BIGM, inf, len(idx) + 2, np.append(idx, [n, b]).astype(np.int32), np.append(row[idx], [-1.0, -BIGM]))
            h.addRow(1, 1, len(bidx), np.array(bidx, dtype=np.int32), np.ones(len(bidx)))
    for mask in C:
        f, rows = witness_rows(mask, m, u, v, 1e18 * 0)  # argmax only
        row = rows[0]; idx = np.nonzero(row)[0]
        h.addRow(0.0, inf, len(idx) + 1, np.append(idx, n).astype(np.int32), np.append(row[idx], -1.0))
    h.run()
    sol = np.array(h.getSolution().col_value)
    if len(sol) < n + 1: return None, None, nb
    x = sol[:n]
    return x[:m], x[m:], nb, sol[n]

def ascend(u, v, r=0.05, rmin=1e-7, delta=1e-7, maxit=400, verbose=False, tlim=5, budget=25.0):
    import time as _t; _t0 = _t.time()
    u = np.array(u, float); v = np.array(v, float); m = len(u)
    a, masks, cnt = alpha_near(u, v, delta)
    C = set()
    it = 0
    while it < maxit and r > rmin and _t.time() - _t0 < budget:
        it += 1
        Z = masks[:800]
        res = solve(u, v, Z, [c for c in C if c not in set(Z)], r, time_limit=tlim)
        if res[0] is None: r /= 2; continue
        u2, v2, nb, tpred = res
        u2 = np.clip(u2, 0, 1); v2 = np.clip(v2, 0, 1)
        s = u2 + v2; over = s > 1; u2[over] /= s[over]; v2[over] /= s[over]
        a2, masks2, cnt2 = alpha_near(u2, v2, delta)
        if verbose: print(f'it {it} r={r:.2e} a={a:.9f} cnt={cnt} pred={tpred:.9f} a2={a2:.9f} nb={nb} |C|={len(C)}', flush=True)
        if tpred <= a + 1e-10:
            r /= 4; continue  # no ascent predicted in region (local max for the model)
        if a2 > a + 1e-11:
            u, v, a, masks, cnt = u2, v2, a2, masks2, cnt2
            r = min(r * 1.5, 0.2)
        else:
            for mk in masks2[:50]: C.add(mk)
            if len(C) > 3000: C = set(list(C)[-3000:])
            r /= 2
    return u, v, a, cnt
