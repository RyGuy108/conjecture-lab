"""Referee's own check of the total k-domination formula for rook's graphs K_n [] K_m.

Nothing is imported from the problem folder. Exact integer / Fraction arithmetic only.
Run: uv run python docs/review-d/rook_total_domination_fable_check.py [path to result.json, to re-check its sets]
"""

from __future__ import annotations

import json
import random
import sys
import time
from fractions import Fraction

import numpy as np

T0 = time.time()
FAIL: list[str] = []


def note(msg: str) -> None:
    print(f"[{time.time() - T0:7.1f}s] {msg}", flush=True)


def bad(msg: str) -> None:
    FAIL.append(msg)
    print("  !!! FAIL:", msg, flush=True)


# ------------------------------------------------------------------ the formula
def enough(T: int, a: int, b: int, n: int, m: int) -> bool:
    return T >= a * n and T >= b * m and T + a * ((T - a * n) // 2) + b * ((T - b * m) // 2) >= a * n + b * m


def fa_slow(n: int, m: int, k: int, a: int) -> int:
    T = 0
    while not enough(T, a, k - a, n, m):
        T += 1
    return T


def Ta(n: int, m: int, k: int, a: int) -> Fraction:
    b = k - a
    return Fraction(a * (a + 2) * n + b * (b + 2) * m, k + 2)


def ceil_frac(q: Fraction) -> int:
    return -((-q.numerator) // q.denominator)


def fa(n: int, m: int, k: int, a: int) -> int:
    """least T with (2),(3),(4); the start value is only a shortcut, leastness is certified by T-1 failing
    (the three conditions are monotone in T)."""
    b = k - a
    T = max(a * n, b * m, ceil_frac(Ta(n, m, k, a)))
    while not enough(T, a, b, n, m):
        T += 1
    assert T == 0 or not enough(T - 1, a, b, n, m), (n, m, k, a, T)
    return T


def f_all(n: int, m: int, k: int) -> tuple[int, list[int]]:
    vals = [fa(n, m, k, a) for a in range(k + 1)]
    best = min(vals)
    return best, [a for a in range(k + 1) if vals[a] == best]


# ------------------------------------------------------------------ the definition
def is_tkd(cells: set[tuple[int, int]], n: int, m: int, k: int) -> bool:
    """every cell of the board has at least k neighbours (same row or same column, not itself) in the set"""
    for i in range(n):
        for j in range(m):
            cnt = 0
            for t in range(m):
                if t != j and (i, t) in cells:
                    cnt += 1
            for t in range(n):
                if t != i and (t, j) in cells:
                    cnt += 1
            if cnt < k:
                return False
    return True


def brute_all_k(n: int, m: int) -> list[int | None]:
    """gamma_kt for k = 0..n+m-2 by looking at every subset of the board (bit masks, numpy int8)."""
    N = n * m
    L = min(N, 18)
    kmax = n + m - 2
    lo = np.arange(1 << L, dtype=np.int64)
    xlo: dict[tuple[int, int], np.ndarray] = {}
    for i in range(n):
        for j in range(m):
            bit = i * m + j
            if bit < L:
                xlo[i, j] = ((lo >> bit) & 1).astype(np.int8)
    zero = np.zeros(1 << L, dtype=np.int8)
    rlo = [sum((xlo[i, j] for j in range(m) if (i, j) in xlo), zero) for i in range(n)]
    clo = [sum((xlo[i, j] for i in range(n) if (i, j) in xlo), zero) for j in range(m)]
    sizelo = sum(rlo, zero)
    best: list[int | None] = [None] * (kmax + 1)
    best[0] = 0
    for hi in range(1 << (N - L)):
        xh = {(i, j): (hi >> (i * m + j - L)) & 1 for i in range(n) for j in range(m) if i * m + j >= L}
        r = [rlo[i] + sum(xh.get((i, j), 0) for j in range(m)) for i in range(n)]
        c = [clo[j] + sum(xh.get((i, j), 0) for i in range(n)) for j in range(m)]
        mind = None
        for i in range(n):
            for j in range(m):
                x = xlo[i, j] if (i, j) in xlo else xh[i, j]
                d = r[i] + c[j] - 2 * x
                mind = d if mind is None else np.minimum(mind, d)
        size = sizelo + bin(hi).count("1")
        mx = int(mind.max())
        for k in range(1, min(mx, kmax) + 1):
            s = int(size[mind >= k].min())
            if best[k] is None or s < best[k]:
                best[k] = s
    return best


# --------------------------------------------- exact value by margins + bipartite flow (second method)
def sorted_vectors(length: int, total: int, lo: int, hi: int):
    """nondecreasing integer vectors of the given length, entries in [lo, hi], with the given sum"""

    def rec(pos: int, remaining: int, minv: int):
        slots = length - pos
        if slots == 0:
            if remaining == 0:
                yield ()
            return
        if remaining > hi * slots or remaining < minv * slots:
            return
        for x in range(minv, min(hi, remaining // slots) + 1):
            for rest in rec(pos + 1, remaining - x, x):
                yield (x,) + rest

    yield from rec(0, total, lo)


def bip_fill(r, c, allowed):
    """0/1 matrix with row sums r, column sums c, ones only on allowed cells; None if there is none (augmenting paths)."""
    n, m = len(r), len(c)
    x = [[0] * m for _ in range(n)]
    rr, cc = list(r), list(c)
    for i in sorted(range(n), key=lambda i: sum(allowed[i])):
        cols = sorted((j for j in range(m) if allowed[i][j] and cc[j] > 0), key=lambda j: -cc[j])
        for j in cols[: rr[i]]:
            x[i][j] = 1
            cc[j] -= 1
            rr[i] -= 1
    for i0 in range(n):
        while rr[i0] > 0:
            prev_row: dict[int, int | None] = {i0: None}
            prev_col: dict[int, int] = {}
            stack = [i0]
            end = None
            while stack and end is None:
                i = stack.pop()
                for j in range(m):
                    if allowed[i][j] and not x[i][j] and j not in prev_col:
                        prev_col[j] = i
                        if cc[j] > 0:
                            end = j
                            break
                        for i2 in range(n):
                            if x[i2][j] and i2 not in prev_row:
                                prev_row[i2] = j
                                stack.append(i2)
            if end is None:
                return None
            j = end
            while True:
                i = prev_col[j]
                x[i][j] = 1
                pj = prev_row[i]
                if pj is None:
                    break
                x[i][pj] = 0
                j = pj
            rr[i0] -= 1
            cc[end] -= 1
    return x


def exists_set(n: int, m: int, k: int, T: int):
    """A total k-dominating set with exactly T cells, or None. Uses: S is total k-dominating iff
    r_i + c_j >= k for all cells and r_i + c_j >= k + 2 on cells of S (degree in S is r_i + c_j - 2 x_ij)."""
    for r in sorted_vectors(n, T, 0, m):
        cmin = max(0, k - r[0])
        for c in sorted_vectors(m, T, cmin, n):
            allowed = [[r[i] + c[j] >= k + 2 for j in range(m)] for i in range(n)]
            if any(r[i] > sum(allowed[i]) for i in range(n)):
                continue
            if any(c[j] > sum(allowed[i][j] for i in range(n)) for j in range(m)):
                continue
            x = bip_fill(r, c, allowed)
            if x is not None:
                cells = {(i, j) for i in range(n) for j in range(m) if x[i][j]}
                assert len(cells) == T and is_tkd(cells, n, m, k), "witness fails the definition"
                return cells
    return None


def gamma_margins(n: int, m: int, k: int, deadline: float):
    if k > n + m - 2:
        return None
    for T in range(0, n * m + 1):
        if time.time() > deadline:
            return "timeout"
        if exists_set(n, m, k, T) is not None:
            return T
    return None


# ------------------------------------------------------------------ max flow with lower bounds (Lemma 1)
def maxflow(nn: int, edges: list[list[int]], s: int, t: int) -> tuple[int, list[int]]:
    """Edmonds-Karp. edges: [u, v, cap]. Returns value and flow per edge."""
    adj: list[list[int]] = [[] for _ in range(nn)]
    to, cap = [], []
    for u, v, cp in edges:
        adj[u].append(len(to)); to.append(v); cap.append(cp)
        adj[v].append(len(to)); to.append(u); cap.append(0)
    total = 0
    while True:
        prev = [-1] * nn
        prev[s] = -2
        q = [s]
        for u in q:
            for e in adj[u]:
                if cap[e] > 0 and prev[to[e]] == -1:
                    prev[to[e]] = e
                    q.append(to[e])
        if prev[t] == -1:
            break
        v, push = t, 10**9
        while v != s:
            e = prev[v]; push = min(push, cap[e]); v = to[e ^ 1]
        v = t
        while v != s:
            e = prev[v]; cap[e] -= push; cap[e ^ 1] += push; v = to[e ^ 1]
        total += push
    return total, [cap[2 * i + 1] for i in range(len(edges))]


def lemma1_build(n: int, m: int, k: int, a: int, T: int):
    """The matrix asked for in the proof of Lemma 1 (first R rows and first C columns high), or None."""
    b = k - a
    R, C = (T - a * n) // 2, (T - b * m) // 2
    s, t = n + m, n + m + 1
    S2, T2 = n + m + 2, n + m + 3
    lb: list[tuple[int, int, int, int]] = []  # u, v, lower, upper
    for i in range(n):
        lb.append((s, i, a + 2, m) if i < R else (s, i, a, a))
    for j in range(m):
        lb.append((n + j, t, b + 2, n) if j < C else (n + j, t, b, b))
    cell_index = {}
    for i in range(n):
        for j in range(m):
            if i < R or j < C:
                cell_index[i, j] = len(lb)
                lb.append((i, n + j, 0, 1))
    lb.append((t, s, T, T))
    excess = [0] * (n + m + 4)
    edges = []
    for u, v, lo, up in lb:
        if up < lo:
            return None
        edges.append([u, v, up - lo]); excess[v] += lo; excess[u] -= lo
    need = 0
    for v in range(n + m + 2):
        if excess[v] > 0:
            edges.append([S2, v, excess[v]]); need += excess[v]
        elif excess[v] < 0:
            edges.append([v, T2, -excess[v]])
    val, flow = maxflow(n + m + 4, edges, S2, T2)
    if val != need:
        return None
    x = [[0] * m for _ in range(n)]
    for (i, j), e in cell_index.items():
        x[i][j] = flow[e]
    return x


# ------------------------------------------------------------------ Theorem A, step by step, on one set
def theoremA_steps(x: list[list[int]], n: int, m: int, k: int, tag: str) -> None:
    r = [sum(row) for row in x]
    c = [sum(x[i][j] for i in range(n)) for j in range(m)]
    assert all(r[i] + c[j] - 2 * x[i][j] >= k for i in range(n) for j in range(m))
    T = sum(r)
    a = min(k, min(r)); b = k - a
    if not T >= a * n: bad(f"(2) {tag}")
    if not T >= b * m: bad(f"(3) {tag}")
    if not enough(T, a, b, n, m): bad(f"(4) {tag} n={n} m={m} k={k} a={a} T={T}")
    if a == k:
        return
    if min(c) < b: bad(f"column sums >= b {tag}")
    R1 = sum(v == a + 1 for v in r); R2 = sum(v >= a + 2 for v in r)
    C1 = sum(v == b + 1 for v in c); C2 = sum(v >= b + 2 for v in c)
    lowr = [v <= a + 1 for v in r]; lowc = [v <= b + 1 for v in c]
    if sum(lowr) != n - R2 or sum(lowc) != m - C2: bad(f"low counts {tag}")
    y = 0; union = 0
    for i in range(n):
        for j in range(m):
            if x[i][j]:
                if lowr[i] and lowc[j]:
                    y += 1
                    if not (r[i] == a + 1 and c[j] == b + 1): bad(f"low-low cell not in R1 x C1 {tag}")
                if lowr[i] or lowc[j]:
                    union += 1
    if not (y <= R1 * C1 and y <= (a + 1) * R1 and y <= (b + 1) * C1): bad(f"(5) {tag}")
    rhs6 = (a * (n - R2) + R1) + (b * (m - C2) + C1) - y
    if union != rhs6: bad(f"(6) count identity {tag}")
    if not T >= rhs6: bad(f"(6) {tag}")
    P, Q = T - a * n, T - b * m
    if not (P >= R1 + 2 * R2 and Q >= C1 + 2 * C2): bad(f"P,Q bounds {tag}")
    if not (R2 <= (P - R1) // 2 and C2 <= (Q - C1) // 2): bad(f"R2,C2 bounds {tag}")
    lhs7 = a * (P // 2 - (P - R1) // 2) + R1 + b * (Q // 2 - (Q - C1) // 2) + C1 - y
    if lhs7 < 0: bad(f"(7) {tag}")
    if R1 == 0 or C1 == 0:
        if y != 0: bad(f"y=0 when R1 or C1 is 0 {tag}")
    else:
        g = Fraction(a * (R1 - 1), 2) + R1 + Fraction(b * (C1 - 1), 2) + C1 - y
        if lhs7 < g: bad(f"(7) >= (8) {tag}")
        if g < 1: bad(f"(8) g >= 1 {tag}: a={a} b={b} R1={R1} C1={C1} y={y}")


def main() -> int:
    record_path = sys.argv[1] if len(sys.argv) > 1 else None

    # ---- 0. formula sanity
    cnt = 0
    for n in range(1, 13):
        for m in range(1, 13):
            for k in range(1, 9):
                for a in range(k + 1):
                    cnt += 1
                    if fa(n, m, k, a) != fa_slow(n, m, k, a): bad(f"fa vs slow {n} {m} {k} {a}")
    note(f"0. f_a: shortcut scan equals scan from T=0 on {cnt} (n,m,k,a) with n,m<=12, k<=8")

    # ---- 1. exhaustive gamma from the definition (every subset)
    exact: dict[tuple[int, int, int], int | None] = {}
    boards = [(n, m) for n in range(1, 6) for m in range(n, 14) if n * m <= 26]
    for n, m in boards:
        vals = brute_all_k(n, m)
        for k in range(1, n + m - 1):
            exact[n, m, k] = vals[k]
    note(f"1. exhaustive search over all subsets: {len(boards)} boards with nm <= 26 (largest 5x5, 2x13, 4x6), all k <= n+m-2")
    below = above = equal = 0
    strict = []
    for (n, m, k), g in sorted(exact.items()):
        if g is None:
            continue
        fv = f_all(n, m, k)[0]
        if g < fv:
            below += 1; bad(f"Theorem A: gamma={g} < f={fv} at {n}x{m} k={k}")
        elif g == fv: equal += 1
        else:
            above += 1; strict.append((n, m, k, fv, g))
    note(f"   Theorem A (gamma >= f): {equal + above} cases with a set, gamma < f in {below}; gamma = f in {equal}, gamma > f in {above}")
    print("   gamma > f at (n,m,k,f,gamma):", strict[:40], "..." if len(strict) > 40 else "")
    g333 = exact.get((3, 3, 3)); print(f"   3x3, k=3: f={f_all(3, 3, 3)[0]}, gamma={g333} (PROOF section 5 says f=7 and no 7 cells)")

    # ---- 2. second exact method (margins + flow), cross-checked with 1, then larger boards
    mism = 0; cross = 0
    for (n, m, k), g in sorted(exact.items()):
        if n >= 2 and n * m <= 20 and k <= 6:
            g2 = gamma_margins(n, m, k, time.time() + 30)
            cross += 1
            if g2 != g:
                mism += 1; bad(f"methods differ {n}x{m} k={k}: subsets {g}, margins {g2}")
    note(f"2. margins+flow method equals exhaustive search on {cross} cases (nm <= 20, k <= 6), mismatches {mism}")
    big: dict[tuple[int, int, int], int] = {}
    todo = [(n, m, k) for k in range(1, 7) for n in range(2, 10) for m in range(n, 13) if (n, m, k) not in exact or n * m > 20]
    todo.sort(key=lambda t: (t[0] * t[1], t[2]))
    budget_end = time.time() + 150
    skipped = 0
    for n, m, k in todo:
        if time.time() > budget_end:
            skipped += 1; continue
        g = gamma_margins(n, m, k, min(budget_end, time.time() + 12))
        if g == "timeout" or g is None:
            skipped += 1; continue
        big[n, m, k] = g
        if (n, m, k) in exact and exact[n, m, k] != g: bad(f"methods differ {n}x{m} k={k}")
    lt = [(n, m, k, f_all(n, m, k)[0], g) for (n, m, k), g in sorted(big.items()) if g < f_all(n, m, k)[0]]
    gt = [(n, m, k, f_all(n, m, k)[0], g) for (n, m, k), g in sorted(big.items()) if g > f_all(n, m, k)[0]]
    for t in lt: bad(f"Theorem A fails at {t}")
    note(f"   exact gamma by margins+flow on {len(big)} further (n,m,k) with n<=9, m<=12, k<=6 ({skipped} skipped for time): gamma < f in {len(lt)}, gamma > f in {len(gt)}")
    claimed_bad = [(n, m, k, fv, g) for (n, m, k, fv, g) in gt + strict if k >= 2 and m >= n >= 2 * k + 2]
    thmC_bad = []
    allg = dict(exact); allg.update(big)
    nC = n4 = 0
    for (n, m, k), g in allg.items():
        if g is None: continue
        if n >= 2 and m >= k and 3 * m >= (2 * k + 1) * n:
            nC += 1
            if g != k * n or f_all(n, m, k)[0] != k * n: thmC_bad.append((n, m, k, g))
        if k >= 2 and m >= n >= 2 * k + 2:
            n4 += 1
    for t in claimed_bad: bad(f"section 4 claim fails at {t}")
    for t in thmC_bad: bad(f"Theorem C fails at {t}")
    note(f"   Theorem C range: {nC} computed cases, failures {len(thmC_bad)}; section-4 range (m>=n>=2k+2, k>=2): {n4} computed cases, failures {len(claimed_bad)}")
    print("   section-4 range cases computed:", sorted((n, m, k, g) for (n, m, k), g in allg.items() if k >= 2 and m >= n >= 2 * k + 2))
    print("   gamma > f (second method), (n,m,k,f,gamma):", gt[:60])
    for key in [(5, 10, 3), (8, 8, 3), (9, 9, 3), (5, 5, 3), (4, 4, 2), (4, 4, 3), (6, 6, 2), (6, 6, 4)]:
        print(f"   {key}: gamma={allg.get(key)} f={f_all(*key)[0]}")

    # ---- 3. Theorem A step by step: all total k-dominating sets of small boards, and random ones
    nsets = 0
    for n, m in [(2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (3, 3), (3, 4), (3, 5), (4, 4)]:
        for mask in range(1 << (n * m)):
            x = [[(mask >> (i * m + j)) & 1 for j in range(m)] for i in range(n)]
            r = [sum(row) for row in x]; c = [sum(x[i][j] for i in range(n)) for j in range(m)]
            mind = min(r[i] + c[j] - 2 * x[i][j] for i in range(n) for j in range(m))
            for k in range(1, mind + 1):
                theoremA_steps(x, n, m, k, f"{n}x{m} mask={mask} k={k}"); nsets += 1
    note(f"3. (2)-(8) and the counting steps of Theorem A on all {nsets} (set, k) pairs of 10 boards with nm <= 16")
    rng = random.Random(20261227); nr = 0
    while nr < 6000:
        n, m = rng.randint(2, 12), rng.randint(2, 14); k = rng.randint(1, 9)
        p = rng.choice([3, 4, 5, 6, 7])
        x = [[1 if rng.randint(1, 10) <= p else 0 for _ in range(m)] for _ in range(n)]
        r = [sum(row) for row in x]; c = [sum(x[i][j] for i in range(n)) for j in range(m)]
        if min(r[i] + c[j] - 2 * x[i][j] for i in range(n) for j in range(m)) < k:
            continue
        theoremA_steps(x, n, m, k, "random"); nr += 1
        order = [(i, j) for i in range(n) for j in range(m) if x[i][j]]; rng.shuffle(order)
        for i, j in order:  # prune to an inclusion-minimal set, checking along the way
            x[i][j] = 0; r[i] -= 1; c[j] -= 1
            if min(r[u] + c[v] - 2 * x[u][v] for u in range(n) for v in range(m)) < k:
                x[i][j] = 1; r[i] += 1; c[j] += 1
        theoremA_steps(x, n, m, k, "random pruned"); nr += 1
    note(f"   same on {nr} random and inclusion-minimal total k-dominating sets (n<=12, m<=14, k<=9)")
    # pure arithmetic of (8) and of the floor step
    worst = None
    for a in range(0, 13):
        for b in range(0, 13):
            for R1 in range(1, 30):
                for C1 in range(1, 30):
                    y = min(R1 * C1, (a + 1) * R1, (b + 1) * C1)
                    g = Fraction(a * (R1 - 1), 2) + R1 + Fraction(b * (C1 - 1), 2) + C1 - y
                    if worst is None or g < worst: worst = g
                    if g < 1: bad(f"(8) arithmetic a={a} b={b} R1={R1} C1={C1}")
    for P in range(0, 60):
        for R1 in range(0, P + 1):
            if Fraction(P // 2 - (P - R1) // 2) < Fraction(R1 - 1, 2): bad("floor step")
    note(f"   (8): g >= 1 for all a,b <= 12, R1,C1 <= 29 at the largest allowed y (least g found: {worst}); floor step for P < 60")

    # ---- 4. Lemma 1 (flow with lower bounds, then the definition), Lemma 2
    built = hyp_fail = 0
    for k in range(2, 8):
        for n in range(2, 15):
            for m in range(2, 15):
                for a in range(1, k):
                    b = k - a
                    base = fa(n, m, k, a)
                    for T in range(base, min(base + 4, n * m) + 1):
                        R, C = (T - a * n) // 2, (T - b * m) // 2
                        y = T - a * (n - R) - b * (m - C)
                        if not (b <= R <= n and a <= C <= m and y <= R * C):
                            hyp_fail += 1; continue
                        if y < 0: bad(f"Lemma 1: y < 0 at {n} {m} {k} {a} {T}")
                        x = lemma1_build(n, m, k, a, T)
                        if x is None:
                            bad(f"Lemma 1: no matrix at n={n} m={m} k={k} a={a} T={T}"); continue
                        cells = {(i, j) for i in range(n) for j in range(m) if x[i][j]}
                        rs = [sum(row) for row in x]; cs = [sum(x[i][j] for i in range(n)) for j in range(m)]
                        ok = (len(cells) == T and all(rs[i] == a for i in range(R, n)) and all(cs[j] == b for j in range(C, m))
                              and all(rs[i] >= a + 2 for i in range(R)) and all(cs[j] >= b + 2 for j in range(C))
                              and not any(x[i][j] for i in range(R, n) for j in range(C, m)) and is_tkd(cells, n, m, k))
                        if not ok: bad(f"Lemma 1: built matrix wrong at n={n} m={m} k={k} a={a} T={T}")
                        built += 1
    note(f"4. Lemma 1: {built} cases (n,m<=14, 2<=k<=7, all a, T=f_a..f_a+4) with the hypotheses: integral flow found and set satisfies the definition; hypotheses failed in {hyp_fail} cases (not tested)")
    l2 = 0
    for k in range(1, 8):
        for n in range(1, 9):
            for m in range(1, 11):
                if fa(n, m, k, k) != k * n: bad(f"f_k != kn at {n} {m} {k}")
                if m >= k and n >= 2:
                    cells = {(i, j) for i in range(n) for j in range(k)}
                    l2 += 1
                    if not is_tkd(cells, n, m, k): bad(f"Lemma 2 at {n} {m} {k}")
    note(f"   Lemma 2: f_k = kn and k full columns dominate, {l2} cases")

    # ---- 5. Lemma 3, (10)-(12), Theorem C (formula side)
    c3 = 0
    for k in range(1, 13):
        for n in range(1, 41):
            for m in range(1, 41):
                N = n + m
                A = Fraction((k + 2) * m, N) - 1; B = Fraction((k + 2) * n, N) - 1
                assert A + B == k
                Tstar = Ta(n, m, k, 0) - A * A * Fraction(N, k + 2)
                for a in range(k + 1):
                    b = k - a; e = a - A; t = Ta(n, m, k, a); v = fa(n, m, k, a); c3 += 1
                    if v < t: bad(f"Lemma 3 lower {n} {m} {k} {a}")
                    if t >= a * n and t >= b * m and not v < t + 2: bad(f"Lemma 3 upper {n} {m} {k} {a}")
                    if t - a * n != b * (1 - e) * Fraction(N, k + 2): bad("(12) first")
                    if t - b * m != a * (1 + e) * Fraction(N, k + 2): bad("(12) second")
                    if t != Tstar + e * e * Fraction(N, k + 2): bad("(12) third")
                if n >= 2 and m >= k and 3 * m >= (2 * k + 1) * n and f_all(n, m, k)[0] != k * n: bad(f"Theorem C formula {n} {m} {k}")
    note(f"5. Lemma 3 and (12) with fractions on {c3} (n,m,k,a), n,m<=40, k<=12; f = kn whenever 3m >= (2k+1)n, m>=k, n>=2")

    # ---- 6. Theorem B: every inequality of its proof, for every minimiser a
    def thmB_check(k: int, n: int, m: int) -> None:
        N = n + m
        A = Fraction((k + 2) * m, N) - 1
        fv, where = f_all(n, m, k)
        astar = min(range(k + 1), key=lambda a: abs(a - A)); es = astar - A
        if not (Ta(n, m, k, astar) <= fv < Ta(n, m, k, astar) + 2): bad(f"B: T_a* <= f < T_a*+2 at {k} {n} {m}")
        if A < Fraction(k, 2): bad("B: A >= k/2")
        for a in where:
            b = k - a; e = a - A
            if not e * e < es * es + Fraction(2 * (k + 2), N): bad(f"(13) at {k} {n} {m}")
            if a == k:
                if fv != k * n: bad("B: a=k but f != kn")
                continue
            if A > k: bad(f"B: A>k but minimiser a={a}<k at {k} {n} {m}")
            T = fv
            R, C = (T - a * n) // 2, (T - b * m) // 2
            y = T - a * (n - R) - b * (m - C)
            cond = (a >= 1 and abs(e) < Fraction(2, 3) and R >= 2 * b and C >= 2 * a and R <= n and C <= m
                    and 0 <= y < k + 2 <= R * C and T - a * n >= 4 * b and T - b * m >= 4 * a
                    and 6 * R < 5 * n + 6 and 6 * C < 5 * m + 6)
            if not cond: bad(f"B: a condition of the proof fails at k={k} n={n} m={m} a={a}")

    cB = 0
    for k in range(2, 13):
        n0 = 6 * k + 12
        for n in list(range(n0, n0 + 16)) + [n0 + 37, 2 * n0 + 1]:
            mmax = ((2 * k + 1) * n) // 3 + 3
            ms = set(range(n, min(n + 80, mmax + 1))) | set(range(n, mmax + 1, 7)) | set(range(max(n, mmax - 12), mmax + 1))
            for m in sorted(ms):
                thmB_check(k, n, m); cB += 1
    rngB = random.Random(7)
    for _ in range(4000):
        k = rngB.randint(2, 60); n = rngB.randint(6 * k + 12, 6 * k + 12 + rngB.choice([0, 1, 2, 5, 50, 2000]))
        m = rngB.randint(n, max(n, ((2 * k + 1) * n) // 3 + 5))
        thmB_check(k, n, m); cB += 1
    note(f"6. Theorem B: all inequalities of the proof for every minimiser a on {cB} boards (k<=12 systematic near n=6k+12, k<=60 random)")
    bb = 0
    for k, n, ms in [(2, 24, [24, 25, 31, 39]), (3, 30, [30, 31, 47, 69]), (4, 36, [36, 50]), (5, 42, [42, 43])]:
        for m in ms:
            fv, where = f_all(n, m, k)
            a = where[0]
            if a == k:
                cells = {(i, j) for i in range(n) for j in range(k)}
            else:
                x = lemma1_build(n, m, k, a, fv)
                if x is None: bad(f"B: no flow at {k} {n} {m}"); continue
                cells = {(i, j) for i in range(n) for j in range(m) if x[i][j]}
            if len(cells) != fv or not is_tkd(cells, n, m, k): bad(f"B: built set wrong at {k} {n} {m}")
            bb += 1
    note(f"   built sets of size f at the threshold n = 6k+12 (k=2..5) and checked them against the definition: {bb} boards")

    # ---- 7. Section 4: recount the finite check
    boards4 = 0; fails4 = 0
    for k in range(2, 21):
        for n in range(2 * k + 2, 6 * k + 12):
            m = n
            while 3 * m < (2 * k + 1) * n:
                best = k * n; where = [k]
                for a in range(k):
                    b = k - a
                    if not enough(best, a, b, n, m):
                        continue  # then f_a > best, the conditions being monotone in T
                    v = fa(n, m, k, a)
                    if v < best: best, where = v, [a]
                    elif v == best: where.append(a)
                ok = False
                for a in where:
                    b = k - a
                    if a == k:
                        ok = ok or (best == k * n and m >= k and n >= 2)
                    elif a >= 1:
                        R, C = (best - a * n) // 2, (best - b * m) // 2
                        y = best - a * (n - R) - b * (m - C)
                        ok = ok or (b <= R <= n and a <= C <= m and 0 <= y <= R * C)
                if not ok: fails4 += 1
                boards4 += 1; m += 1
    if fails4: bad(f"section 4: {fails4} boards without a construction")
    note(f"7. Section 4 recount: {boards4} boards (record says 565290), boards where no minimiser meets Lemma 1/2: {fails4}")

    # ---- 8. against the source (arXiv:2001.07850v4)
    c8 = 0
    for n in range(6, 301):
        want = 3 * n // 2 if n % 4 == 0 else (3 * n + 1) // 2 if n % 2 else (3 * n + 2) // 2
        if f_all(n, n, 2)[0] != want: bad(f"source Thm 3.9 vs f at n={n}")
        want = (3 * n + 2) // 2 if n % 2 == 0 else (3 * n + 3) // 2
        if f_all(n, n + 1, 2)[0] != want: bad(f"source Thm 3.11 vs f at n={n}")
        c8 += 2
    for k in range(2, 21, 2):
        for p in range(2, 9):
            n = p * (k + 2)
            if f_all(n, n, k)[0] != p * k * (k // 2 + 2): bad(f"source Prop 2.12 vs f at k={k} p={p}")
            c8 += 1
    ub = 0
    for k in range(2, 11):
        for n in range(k, 40):
            for m in range(n, 60):
                fv = f_all(n, m, k)[0]; ub += 1
                if fv > k * n: bad(f"f > kn (source Lemma 2.1) {n} {m} {k}")
                if n >= k + 2 and fv > -(-k // 2) * (n + m - 2 * (-(-k // 2))): bad(f"f > source Cor 2.8 {n} {m} {k}")
                if k % 2 == 0 and n >= k + 2 and fv > (k // 2) * (m + n - k * (n // (k + 2))): bad(f"f > source Thm 2.13 {n} {m} {k}")
                if k == 3 and n >= 4 and fv > 2 * m + n - 2 * ((m - 1) // 3): bad(f"f > source Prop 4.2 {n} {m}")
    t44 = {4: 10, 5: 12, 6: 14, 7: 16, 8: 18, 9: 21, 10: 22, 11: 25, 12: 28, 13: 29}
    diffs = []
    for n in range(4, 200):
        rr = (n - 4) // 10; base = n - 10 * rr
        bound = 22 * rr + t44[base]
        fv = f_all(n, n, 3)[0]
        if fv > bound: bad(f"f > source Thm 4.4 at n={n}")
        if fv != bound: diffs.append((n, fv, bound))
    note(f"8. source: k=2 formulas (Thm 3.9, 3.11) equal f for 6<=n<=300; Prop 2.12 equals f; f <= every upper bound of the source on {ub} boards")
    print(f"   k=3 squares: f(n,n,3) differs from the source's (20) at {len(diffs)} of 196 n in 4..199; first (n, f, source bound): {diffs[:12]}")
    print("   k=3, n=4..13: f =", [f_all(n, n, 3)[0] for n in range(4, 14)], " source (19) =", [t44[n] for n in range(4, 14)])
    for k in range(1, 5):
        n = k + 2
        print(f"   source Prop 2.9, k={k}: {2 * (-(-k // 2)) * (k + 2 - (-(-k // 2)))}; exact gamma {allg.get((n, n, k))}; f {f_all(n, n, k)[0]}")
    for k in (3, 5, 7, 9):
        num, den = k * k + 4 * k + 1, 2 * (k + 2)
        n = 6000 * (k + 2)
        fv = f_all(n, n, k)[0]
        print(f"   Corollary D, k={k}: f(n,n,k) - n*({num}/{den}) = {Fraction(fv) - Fraction(n * num, den)} at n={n}")

    # ---- 9. the recorded sets, from the definition
    if record_path:
        rec = json.loads(open(record_path).read())
        for s in rec["sets"]:
            cells = {(c[0], c[1]) for c in s["cells"]}
            ok = (len(cells) == len(s["cells"]) == s["size"] and all(0 <= i < s["n"] and 0 <= j < s["m"] for i, j in cells)
                  and is_tkd(cells, s["n"], s["m"], s["k"]))
            fv = f_all(s["n"], s["m"], s["k"])[0]
            print(f"   recorded set {s['n']}x{s['m']} k={s['k']} size={s['size']}: total k-dominating={ok}, f={fv}")
            if not ok or fv != s["size"]: bad("recorded set")
        note("9. recorded sets re-checked from the definition")

    print()
    print("FAILURES:", len(FAIL))
    for msg in FAIL[:50]:
        print("  ", msg)
    note("done")
    return 1 if FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
