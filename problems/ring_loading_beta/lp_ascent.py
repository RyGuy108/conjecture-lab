"""Exact-model local ascent from the 9/8 instance by branch and bound (search heuristic, floats).

Run from the repo root:  python3 problems/ring_loading_beta/lp_ascent.py [--quick]
(full run about 7 min on one core; its output is kept in lp_ascent_output.txt)

For x = (u, v), alpha(x) = min_z max_{k,s} s (2 P_k - S), and every piece s (2 P_k - S) is linear
in x with coefficients in {0, +-1}. So max of alpha over a box B is a disjunctive LP:
  max t  s.t.  for every z some piece (k, s) has t <= g_{z,k,s} . x,  x in B, u_i + v_i <= 1.
Branch and bound: a node fixes one piece for each of some z's and solves that LP (own dense
simplex, Bland's rule); the z with the smallest max at the LP optimum (found by ring_eval.c over
all 2^m z) is branched on, one child per piece that can still beat the incumbent in B. The
incumbent starts at alpha(x0) = 9/8, so the run answers: is max_B alpha > 9/8 + TOL?

Neighbourhoods B: Maks23's m = 14 instance x0 with e extra pairs inserted at given positions;
old pairs move within l_inf radius r of x0, new pairs range over all u, v >= 0, u + v <= 1.
Any instance found above 9/8 would be rounded to rationals and must pass verify.py; nothing
found here is a proof (floats, tolerance TOL).
"""

from __future__ import annotations

import ctypes
import heapq
import itertools
import json
import random
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MAKS23_M14 = [(6, 2), (3, 13), (12, 2), (8, 8), (2, 12), (11, 5), (4, 4),
              (5, 11), (12, 2), (8, 8), (2, 12), (13, 3), (2, 6), (12, 4)]
TOL = 1e-7
EPS = 1e-10


def load_lib():
    so = Path(tempfile.mkdtemp()) / "ring_eval.so"
    subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", str(so), str(HERE / "ring_eval.c"), "-lm"],
                   check=True)
    lib = ctypes.CDLL(str(so))
    lib.fz_all.argtypes = [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]
    return lib


class Evaluator:
    def __init__(self, lib, m):
        self.lib, self.m = lib, m
        self.out = np.empty(1 << m)

    def __call__(self, x):
        x = np.ascontiguousarray(x, dtype=float)
        self.lib.fz_all(self.m, x.ctypes.data, self.out.ctypes.data)
        return self.out


def piece(m, mask, k, s):
    """Gradient of s (2 P_k - S) for choice mask, k in 1..m."""
    g = np.zeros(2 * m)
    for i in range(m):
        c = s if i < k else -s
        if mask >> i & 1:
            g[i] = -c
        else:
            g[m + i] = c
    return g


def lp_max(G, lo, hi):
    """max t s.t. t <= G_j . x, lo <= x <= hi, u_i + v_i <= 1. Dense tableau simplex, Bland's rule."""
    n = len(lo)
    m = n // 2
    tmin = float(np.min(G @ lo))
    rows = []
    rhs = []
    for g in G:                                  # t' - g.y <= g.lo - tmin, y = x - lo, t = t' + tmin
        rows.append(np.concatenate(([1.0], -g)))
        rhs.append(float(g @ lo) - tmin)
    for i in range(n):
        r = np.zeros(n + 1)
        r[1 + i] = 1
        rows.append(r)
        rhs.append(hi[i] - lo[i])
    for i in range(m):
        r = np.zeros(n + 1)
        r[1 + i] = r[1 + m + i] = 1
        rows.append(r)
        rhs.append(1 - lo[i] - lo[m + i])
    A = np.array(rows)
    b = np.maximum(np.array(rhs), 0.0)
    R, V = A.shape
    T = np.zeros((R + 1, V + R + 1))
    T[:R, :V] = A
    T[:R, V:V + R] = np.eye(R)
    T[:R, -1] = b
    T[R, 0] = -1.0
    basis = list(range(V, V + R))
    for _ in range(20000):
        neg = np.nonzero(T[R, :-1] < -EPS)[0]
        if len(neg) == 0:
            break
        j = neg[0]
        col = T[:R, j]
        ok = np.nonzero(col > EPS)[0]
        ratios = T[ok, -1] / col[ok]
        rmin = ratios.min()
        cand = ok[ratios <= rmin + 1e-12]
        i = min(cand, key=lambda r: basis[r])
        T[i] /= T[i, j]
        for r in range(R + 1):
            if r != i and T[r, j] != 0:
                T[r] -= T[r, j] * T[i]
        basis[i] = j
    else:
        raise RuntimeError("simplex iteration limit")
    sol = np.zeros(V)
    for r, bv in enumerate(basis):
        if bv < V:
            sol[bv] = T[r, -1]
    return sol[0] + tmin, lo + sol[1:]


def all_pieces(m):
    return [(k, s) for k in range(1, m + 1) for s in (1, -1)]


def dive(ev, m, lo, hi, fixed, x, steps=60, delta=0.02, rho=0.05):
    """Trust-region LP ascent from x (heuristic, gives incumbents): for every z with
    f_z <= alpha + delta fix its currently largest piece, maximise t within the box and
    within l_inf radius rho of x; accept if alpha rises, else halve rho.
    Returns (best alpha seen, its x)."""
    pieces = all_pieces(m)
    f = ev(x)
    best, best_x = float(f.min()), x.copy()
    for _ in range(steps):
        if rho < 1e-6:
            break
        act = np.nonzero(f <= best + delta)[0][:400]
        G = []
        for z in act:
            gs = [piece(m, int(z), k, s) for k, s in pieces]
            G.append(max(gs, key=lambda g: float(g @ best_x)))
        lo2 = np.maximum(lo, best_x - rho)
        hi2 = np.minimum(hi, best_x + rho)
        t, x = lp_max(np.array(G), lo2, hi2)
        f2 = ev(x)
        a = float(f2.min())
        if a > best + TOL:
            best, best_x, f = a, x.copy(), f2
        else:
            rho /= 2
    return best, best_x


def bnb(ev, m, x0, lo, hi, time_limit, node_limit=10 ** 6, dive_every=200):
    """Max of alpha over the box. Returns (best value, best x, nodes, finished, max open bound)."""
    f0 = ev(x0)
    best = float(f0.min())
    best_x = x0.copy()
    target = best + TOL
    pieces = all_pieces(m)
    counter = itertools.count()
    heap = [(-np.inf, next(counter), ())]       # node = tuple of (mask, k, s)
    t_start = time.time()
    nodes = 0
    while heap:
        negb, _, fixed = heapq.heappop(heap)
        if -negb <= target:
            continue
        if nodes >= node_limit or time.time() - t_start > time_limit:
            heapq.heappush(heap, (negb, next(counter), fixed))
            return best, best_x, nodes, False, -heap[0][0]
        nodes += 1
        if fixed:
            G = np.array([piece(m, *p) for p in fixed])
            t, x = lp_max(G, lo, hi)
        else:
            t, x = np.inf, x0.copy()
        if t <= target:
            continue
        f = ev(x)
        zmin = int(np.argmin(f))
        a = float(f[zmin])
        if a > best + TOL:
            best, best_x, target = a, x.copy(), a + TOL
        if nodes % dive_every == 1:
            db, dx = dive(ev, m, lo, hi, fixed, x)
            if db > best + TOL:
                best, best_x, target = db, dx, db + TOL
        if a >= t - TOL:
            continue
        for k, s in pieces:
            g = piece(m, zmin, k, s)
            ub = float(np.sum(np.maximum(g * lo, g * hi)))
            if ub > target:
                heapq.heappush(heap, (-min(t, ub), next(counter), fixed + ((zmin, k, s),)))
    return best, best_x, nodes, True, best


def neighbourhood(base, positions, r, rn=1.0):
    """Insert zero pairs before the given 0-based positions of base; old pairs within radius r,
    new pairs in [0, rn]^2 (and u + v <= 1)."""
    pairs, new = [], []
    pos = sorted(positions)
    j = 0
    for i, p in enumerate(base + [None]):
        while j < len(pos) and pos[j] == i:
            new.append(len(pairs))
            pairs.append((0.0, 0.0))
            j += 1
        if p is not None:
            pairs.append(p)
    m = len(pairs)
    x0 = np.array([p[0] for p in pairs] + [p[1] for p in pairs])
    lo = np.maximum(x0 - r, 0.0)
    hi = np.minimum(x0 + r, 1.0)
    for i in new:
        lo[i] = lo[m + i] = 0.0
        hi[i] = hi[m + i] = rn
    return m, x0, lo, hi


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    quick = "--quick" in args
    lib = load_lib()
    base = [(a / 16, b / 16) for a, b in MAKS23_M14]
    log = []

    def run(positions, r, rn, tl):
        m, x0, lo, hi = neighbourhood(base, positions, r, rn)
        ev = Evaluator(lib, m)
        t0 = time.time()
        best, bx, nodes, done, ub = bnb(ev, m, x0, lo, hi, tl)
        dt = time.time() - t0
        print(f"B&B m={m} extra_at={list(positions)} r={r} rn={rn}: best={best:.9f} nodes={nodes} "
              f"{'EXHAUSTED' if done else f'TIMEOUT open_ub={ub:.6f}'} {dt:.1f}s", flush=True)
        log.append({"kind": "bnb", "m": m, "extra_at": list(positions), "r": r, "rn": rn,
                    "best": best, "nodes": nodes, "exhausted": done, "open_ub": ub,
                    "seconds": round(dt, 1),
                    "best_x": [round(float(v), 12) for v in bx] if best > 1.125 + TOL else None})

    rng = random.Random(2026)
    if quick:
        run((), 0.02, 0, 60)
        run((7,), 0.02, 0.05, 60)
        return 0
    # Stage 0: m = 14 itself (Maks23 reports numerical local optimality within radius 0.02).
    for r in (0.02, 0.05):
        run((), r, 0, 120)
    # Stage 1: one extra pair at each of the 15 positions.
    for p in range(15):
        run((p,), 0.03, 0.25, 30)
    # Stage 2: e = 2..6 extra pairs at random position multisets (m = 16..20), smaller boxes.
    for e, cnt, r, rn, tl in [(2, 6, 0.02, 0.05, 30), (3, 4, 0.02, 0.05, 40),
                              (4, 2, 0.01, 0.02, 60), (5, 2, 0.01, 0.02, 60), (6, 2, 0.01, 0.02, 60)]:
        for _ in range(cnt):
            run(tuple(sorted(rng.randrange(15) for _ in range(e))), r, rn, tl)
    # Stage 3 (heuristic, not exhaustive): trust-region LP ascent over the whole domain from
    # random perturbations: extra pairs random in the simplex, old pairs moved by up to 0.03.
    for e in range(1, 7):
        top = 0.0
        t0 = time.time()
        for _ in range(8):
            pos = tuple(sorted(rng.randrange(15) for _ in range(e)))
            m, x0, _, _ = neighbourhood(base, pos, 0.0, 0.0)
            new = [i for i in range(m) if x0[i] == 0 and x0[m + i] == 0]
            x = np.clip(x0 + np.array([rng.uniform(-0.03, 0.03) for _ in range(2 * m)]), 0, 1)
            for i in new:
                a_, b_ = sorted((rng.random(), rng.random()))
                x[i], x[m + i] = a_, b_ - a_
            for i in range(m):
                if x[i] + x[m + i] > 1:
                    x[i] = 1 - x[m + i]
            ev = Evaluator(lib, m)
            best, bx = dive(ev, m, np.zeros(2 * m), np.ones(2 * m), [], x, steps=80, delta=0.05, rho=0.1)
            top = max(top, best)
            if best > 1.125 + TOL:
                log.append({"kind": "dive", "m": m, "best": best, "x": [round(float(v), 12) for v in bx]})
        print(f"ascent m={14 + e}: 8 random restarts, best alpha={top:.9f} {time.time() - t0:.1f}s", flush=True)
        log.append({"kind": "dive_summary", "m": 14 + e, "restarts": 8, "best": top})
    hits = [e for e in log if e.get("best_x") or e.get("x")]
    print(f"instances above 9/8 + {TOL}: {len(hits)}")
    for e in hits:                       # would need rounding to rationals and verify.py
        print(json.dumps(e))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
