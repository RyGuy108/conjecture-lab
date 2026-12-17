"""Exhaustive search, written separately from cover_dfs.c (numba, iterative, no shuffling): is
there a P_k^n-cover of length L whose first k symbols are 0..k-1? Prunes only by
"#uncovered subsets <= #windows still to be completed". A shortest cover can be taken to start
with an injective window relabelled 0..k-1, so "no cover" for L means m(n,k) > L.

Run (numba is in the tools venv, not the repo env):
    /home/claude/tools-venv/bin/python -I problems/k_subset_superstrings/exhaust_dfs.py N K L [L ...]
Computational evidence only: no certificate is produced."""
import sys, time
import numpy as np
from numba import njit

@njit(cache=False)
def search(n, k, L):
    full = 0
    nsub = 0
    for x in range(1 << n):
        c = 0
        y = x
        while y:
            c += y & 1
            y >>= 1
        if c == k:
            nsub += 1
    cov = np.zeros(1 << n, np.int32)   # times each mask is covered
    s = np.zeros(L, np.int64)
    nxt = np.zeros(L, np.int64)        # next symbol to try at each position
    added = np.zeros(L, np.int64)      # mask newly covered at position p (or -1)
    for i in range(k):
        s[i] = i
    cov[(1 << k) - 1] = 1
    covered = 1
    p = k
    nxt[p] = 0
    nodes = 0
    while p >= k:
        if nxt[p] >= n:
            # backtrack
            p -= 1
            if p < k:
                break
            if added[p] >= 0:
                cov[added[p]] -= 1
                covered -= 1
            nxt[p] += 1
            continue
        a = nxt[p]
        s[p] = a
        nodes += 1
        mk = 0
        inj = True
        for j in range(k):
            b = 1 << s[p - j]
            if mk & b:
                inj = False
            mk |= b
        if inj and cov[mk] == 0:
            cov[mk] = 1
            covered += 1
            added[p] = mk
        else:
            added[p] = -1
        if covered == nsub:
            return True, nodes
        remaining = L - 1 - p   # windows ending at positions p+1..L-1
        if p + 1 < L and nsub - covered <= remaining:
            p += 1
            nxt[p] = 0
        else:
            if added[p] >= 0:
                cov[added[p]] -= 1
                covered -= 1
            nxt[p] += 1
    return False, nodes

n, k = int(sys.argv[1]), int(sys.argv[2])
search(4, 3, 6)
for L in map(int, sys.argv[3:]):
    t = time.time()
    ok, nodes = search(n, k, L)
    print(f"n={n} k={k} L={L}: {'cover found' if ok else 'no cover'} nodes={nodes} time={time.time()-t:.1f}s", flush=True)
