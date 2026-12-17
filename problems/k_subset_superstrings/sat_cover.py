"""SAT search for a P_k^n-cover of length L (python-sat, CaDiCaL).

Run: /home/claude/tools-venv/bin/python problems/k_subset_superstrings/sat_cover.py N K L [--suffix-injective] [--timeout S]

Encoding: x[p][a] (position p holds symbol a), exactly one symbol per position, the first window
fixed to 0..k-1 (a shortest cover has an injective first window; relabel). For every k-subset A
some window p has z[A][p], and z[A][p] -> (each a in A occurs in window p); since a window has
k positions and |A| = k, that window's set is A. Optional: last window injective (also true of a
shortest cover). "UNSAT" here is computational evidence only (no certificate is checked).
"""

from __future__ import annotations

import sys
import time
from itertools import combinations

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


def solve(n: int, k: int, L: int, suffix_inj: bool = False, timeout: float | None = None,
          solver_name: str = "cadical195"):
    nv = 0

    def new() -> int:
        nonlocal nv
        nv += 1
        return nv

    x = [[new() for _ in range(n)] for _ in range(L)]
    cl: list[list[int]] = []
    for p in range(L):
        cl.append(x[p][:])
        for a, b in combinations(range(n), 2):
            cl.append([-x[p][a], -x[p][b]])
    for i in range(k):
        cl.append([x[i][i]])
    W = L - k + 1
    # y[p][a]: symbol a occurs in window p
    y = [[new() for _ in range(n)] for _ in range(W)]
    for p in range(W):
        for a in range(n):
            cl.append([-y[p][a]] + [x[p + j][a] for j in range(k)])
    for A in combinations(range(n), k):
        zs = []
        for p in range(W):
            z = new()
            zs.append(z)
            for a in A:
                cl.append([-z, y[p][a]])
        cl.append(zs)
    if suffix_inj:
        for i, j in combinations(range(L - k, L), 2):
            for a in range(n):
                cl.append([-x[i][a], -x[j][a]])
    s = Solver(name=solver_name, bootstrap_with=cl)
    t0 = time.time()
    ok = s.solve()
    dt = time.time() - t0
    model = None
    if ok:
        m = set(v for v in s.get_model() if v > 0)
        model = [next(a for a in range(n) if x[p][a] in m) for p in range(L)]
    return ok, model, dt, nv, len(cl)


if __name__ == "__main__":
    n, k, L = map(int, sys.argv[1:4])
    ok, model, dt, nv, nc = solve(n, k, L, "--suffix-injective" in sys.argv)
    print(f"n={n} k={k} L={L} vars={nv} clauses={nc} result={'SAT' if ok else 'UNSAT'} time={dt:.1f}s")
    if model:
        print("".join("0123456789abc"[a] for a in model))
