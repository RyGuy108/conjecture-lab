"""Independent re-check of problems/symmetric_hitting_times (PROOF.md and result.json).

Written for a review.  Imports nothing from the repository; standard library only; exact arithmetic only
(int and fractions.Fraction).  result.json is read as data.

Hitting times always come from the definition: for a connected graph, H(., v) is the only solution of
    H(v, v) = 0,   d(u) H(u, v) = d(u) + sum of H(w, v) over neighbours w of u   (u != v).
Every candidate solution, however it was obtained, is put back into these equations for every u != v, with
whole numbers, before it is used ("verified").

Run:  cd <repo> && uv run python <this file>
"""

from __future__ import annotations

import json
import random
import sys
import time
from collections import Counter
from fractions import Fraction as F
from math import lcm
from pathlib import Path

CHECKS = 0
FAILS = 0
FAILMSG: list[str] = []
SECTION: dict[str, list[int]] = {}
CURRENT = "start"
T0 = time.time()


def section(name: str) -> None:
    global CURRENT
    CURRENT = name
    SECTION.setdefault(name, [0, 0])
    print(f"[{time.time() - T0:7.1f}s] {name}", flush=True)


def ok(cond: bool, msg: str = "") -> bool:
    global CHECKS, FAILS
    CHECKS += 1
    SECTION[CURRENT][0] += 1
    if not cond:
        FAILS += 1
        SECTION[CURRENT][1] += 1
        if len(FAILMSG) < 60:
            FAILMSG.append(f"{CURRENT}: {msg}")
    return cond


def bulk(total: int, bad: int, msg: str = "") -> None:
    global CHECKS, FAILS
    CHECKS += total
    FAILS += bad
    SECTION[CURRENT][0] += total
    SECTION[CURRENT][1] += bad
    if bad and len(FAILMSG) < 60:
        FAILMSG.append(f"{CURRENT}: {bad} of {total} failed: {msg}")


# ----------------------------------------------------------------------------------------------------------
# graphs
# ----------------------------------------------------------------------------------------------------------

def from_edges(n: int, edges) -> list[list[int]]:
    s = [set() for _ in range(n)]
    for u, v in edges:
        assert u != v
        s[u].add(v)
        s[v].add(u)
    return [sorted(x) for x in s]


def edges_of(adj) -> list[tuple[int, int]]:
    return [(u, v) for u in range(len(adj)) for v in adj[u] if u < v]


def connected(adj) -> bool:
    seen = {0}
    stack = [0]
    while stack:
        u = stack.pop()
        for w in adj[u]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    return len(seen) == len(adj)


def diameter(adj) -> int:
    best = 0
    for s in range(len(adj)):
        dist = {s: 0}
        order = [s]
        for u in order:
            for w in adj[u]:
                if w not in dist:
                    dist[w] = dist[u] + 1
                    order.append(w)
        assert len(order) == len(adj)
        best = max(best, max(dist.values()))
    return best


def complete(n):
    return from_edges(n, [(u, v) for u in range(n) for v in range(u)])


def cycle(n):
    return from_edges(n, [(i, (i + 1) % n) for i in range(n)])


def path(n):
    return from_edges(n, [(i, i + 1) for i in range(n - 1)])


def circulant(n, steps):
    return from_edges(n, [(i, (i + s) % n) for i in range(n) for s in steps if (i + s) % n != i])


def multipartite(a, b):
    """a parts of b vertices; vertex = part * b + j."""
    n = a * b
    return from_edges(n, [(u, v) for u in range(n) for v in range(u) if u // b != v // b])


def cube(dim):
    n = 1 << dim
    return from_edges(n, [(u, u ^ (1 << i)) for u in range(n) for i in range(dim) if u < u ^ (1 << i)])


def petersen():
    e = [(i, (i + 1) % 5) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)]
    return from_edges(10, e)


def prism(n):
    e = [(i, (i + 1) % n) for i in range(n)] + [(n + i, n + (i + 1) % n) for i in range(n)] + [(i, n + i) for i in range(n)]
    return from_edges(2 * n, e)


def decode_graph6(text: str) -> list[list[int]]:
    data = [ord(c) - 63 for c in text]
    assert all(0 <= x <= 63 for x in data)
    if data[0] < 63:
        n, data = data[0], data[1:]
    else:
        assert data[1] < 63
        n, data = (data[1] << 12) | (data[2] << 6) | data[3], data[4:]
    bits = []
    for x in data:
        for s in (5, 4, 3, 2, 1, 0):
            bits.append((x >> s) & 1)
    need = n * (n - 1) // 2
    assert need <= len(bits) < need + 6 and not any(bits[need:])
    e = []
    at = 0
    for v in range(n):
        for u in range(v):
            if bits[at]:
                e.append((u, v))
            at += 1
    return from_edges(n, e)


# ----------------------------------------------------------------------------------------------------------
# exact linear algebra
# ----------------------------------------------------------------------------------------------------------

def solve_grounded(adj, cols):
    """Integer vectors b in cols, each with sum 0.  Returns (D, Y): Y[j][u] whole numbers, Y[j][0] = 0, and
    L * Y[j] = D * b_j is what a correct elimination gives.  Callers verify the result; nothing is trusted."""
    n = len(adj)
    r = n - 1
    c = len(cols)
    rows = []
    for i in range(1, n):
        row = [0] * (r + c)
        row[i - 1] = len(adj[i])
        for w in adj[i]:
            if w:
                row[w - 1] = -1
        for j, b in enumerate(cols):
            row[r + j] = b[i]
        rows.append(row)
    prev = 1
    for k in range(r):
        rowk = rows[k]
        piv = rowk[k]
        if piv == 0:
            raise ZeroDivisionError("zero pivot: graph not connected?")
        for i in range(r):
            if i != k:
                rowi = rows[i]
                f = rowi[k]
                rows[i] = [(piv * x - f * y) // prev for x, y in zip(rowi, rowk)]
        prev = piv
    D = rows[0][0] if r else 1
    if any(rows[i][i] != D for i in range(r)):
        raise ArithmeticError("diagonal not constant")
    Y = [[0] + [rows[i][r + j] for i in range(r)] for j in range(c)]
    return D, Y


def hitting(adj, count: bool = True):
    """H[u][v] as Fractions, from the defining equations, verified for every u != v."""
    n = len(adj)
    d = [len(x) for x in adj]
    m2 = sum(d)
    cols = [[d[u] - (m2 if u == v else 0) for u in range(n)] for v in range(n)]
    D, Y = solve_grounded(adj, cols)
    num = [[Y[v][u] - Y[v][v] for v in range(n)] for u in range(n)]  # num[u][v] / D = H(u, v)
    bad = 0
    for v in range(n):
        col = [num[u][v] for u in range(n)]
        if col[v] != 0:
            bad += 1
        for u in range(n):
            if u != v and d[u] * col[u] != d[u] * D + sum(col[w] for w in adj[u]):
                bad += 1
    if count:
        bulk(n * (n - 1) + n, bad, "defining equations of the hitting times")
    elif bad:
        raise ArithmeticError("defining equations fail")
    return [[F(num[u][v], D) for v in range(n)] for u in range(n)]


def hitting_direct(adj):
    """The plainest possible way: for every target v solve the equations for u != v by Fraction elimination."""
    n = len(adj)
    H = [[F(0)] * n for _ in range(n)]
    for v in range(n):
        idx = [u for u in range(n) if u != v]
        pos = {u: i for i, u in enumerate(idx)}
        k = n - 1
        A = [[F(0)] * (k + 1) for _ in range(k)]
        for u in idx:
            i = pos[u]
            A[i][i] = F(len(adj[u]))
            for w in adj[u]:
                if w != v:
                    A[i][pos[w]] -= 1
            A[i][k] = F(len(adj[u]))
        for col in range(k):
            p = next(i for i in range(col, k) if A[i][col] != 0)
            A[col], A[p] = A[p], A[col]
            inv = 1 / A[col][col]
            A[col] = [x * inv for x in A[col]]
            for i in range(k):
                if i != col and A[i][col] != 0:
                    f = A[i][col]
                    A[i] = [x - f * y for x, y in zip(A[i], A[col])]
        for u in idx:
            H[u][v] = A[pos[u]][k]
    return H


def laplacian(adj):
    n = len(adj)
    L = [[0] * n for _ in range(n)]
    for u in range(n):
        L[u][u] = len(adj[u])
        for w in adj[u]:
            L[u][w] = -1
    return L


def pinv_laplacian(adj, penrose: bool = False):
    """Moore-Penrose inverse of L, exact.  Built as the matrix X with L X = I - J/n and columns of sum 0, then
    checked: X symmetric, L X = I - J/n, X 1 = 0 (and, if asked, the four Penrose conditions by matrix products)."""
    n = len(adj)
    cols = [[(n - 1) if u == v else -1 for u in range(n)] for v in range(n)]
    D, Y = solve_grounded(adj, cols)
    X = [[F(0)] * n for _ in range(n)]
    for v in range(n):
        y = Y[v]
        mean = F(sum(y), n)
        for u in range(n):
            X[u][v] = (y[u] - mean) / (n * D)
    bad = 0
    for u in range(n):
        for v in range(n):
            if X[u][v] != X[v][u]:
                bad += 1
            lx = len(adj[u]) * X[u][v] - sum(X[w][v] for w in adj[u])
            if lx != (1 if u == v else 0) - F(1, n):
                bad += 1
        if sum(X[u]) != 0:
            bad += 1
    bulk(2 * n * n + n, bad, "L^+ : symmetric, L L^+ = I - J/n, L^+ 1 = 0")
    if penrose:
        L = laplacian(adj)
        mul = lambda A, B: [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
        LX = mul(L, X)
        XL = mul(X, L)
        ok(mul(LX, L) == L, "Penrose L X L = L")
        ok(mul(XL, X) == X, "Penrose X L X = X")
        ok(all(LX[i][j] == LX[j][i] for i in range(n) for j in range(n)), "Penrose L X symmetric")
        ok(all(XL[i][j] == XL[j][i] for i in range(n) for j in range(n)), "Penrose X L symmetric")
    return X


def mat_inv(A):
    n = len(A)
    M = [[F(x) for x in row] + [F(int(i == j)) for j in range(n)] for i, row in enumerate(A)]
    for col in range(n):
        p = next(i for i in range(col, n) if M[i][col] != 0)
        M[col], M[p] = M[p], M[col]
        inv = 1 / M[col][col]
        M[col] = [x * inv for x in M[col]]
        for i in range(n):
            if i != col and M[i][col] != 0:
                f = M[i][col]
                M[i] = [x - f * y for x, y in zip(M[i], M[col])]
    return [row[n:] for row in M]


def rank(A):
    M = [[F(x) for x in row] for row in A]
    rk = 0
    rows, colsn = len(M), len(M[0])
    for col in range(colsn):
        p = next((i for i in range(rk, rows) if M[i][col] != 0), None)
        if p is None:
            continue
        M[rk], M[p] = M[p], M[rk]
        for i in range(rk + 1, rows):
            if M[i][col] != 0:
                f = M[i][col] / M[rk][col]
                M[i] = [x - f * y for x, y in zip(M[i], M[rk])]
        rk += 1
    return rk


def is_symmetric(H) -> bool:
    n = len(H)
    return all(H[u][v] == H[v][u] for u in range(n) for v in range(u))


# ----------------------------------------------------------------------------------------------------------
# PROOF.md section 1: formula (1), Theorem 1, (2)
# ----------------------------------------------------------------------------------------------------------

STATS = Counter()


def formula_checks(adj, tag: str, penrose: bool = False, direct: bool = False):
    n = len(adj)
    d = [len(x) for x in adj]
    m = sum(d) // 2
    H = hitting(adj)
    if direct:
        ok(H == hitting_direct(adj), f"{tag}: two ways of solving the defining equations differ")
    X = pinv_laplacian(adj, penrose)
    z = [X[u][u] for u in range(n)]

    def r(u, v):
        return z[u] + z[v] - 2 * X[u][v]

    Xd = [sum(X[u][w] * d[w] for w in range(n)) for u in range(n)]
    # formula (1)
    bad = sum(1 for u in range(n) for v in range(n) if H[u][v] != Xd[u] - Xd[v] + 2 * m * (z[v] - X[u][v]))
    bulk(n * n, bad, f"{tag}: formula (1)")
    # H(u,v) - H(v,u) = 2 (g(v) - g(u))
    g = [m * z[u] - Xd[u] for u in range(n)]
    bad = sum(1 for u in range(n) for v in range(n) if H[u][v] - H[v][u] != 2 * (g[v] - g[u]))
    bulk(n * n, bad, f"{tag}: H(u,v) - H(v,u) = 2(g(v) - g(u))")
    Lz = [d[u] * z[u] - sum(z[v] for v in adj[u]) for u in range(n)]
    Lg = [d[u] * g[u] - sum(g[v] for v in adj[u]) for u in range(n)]
    S = [sum(r(u, v) for v in adj[u]) for u in range(n)]
    for u in range(n):
        ok(d[u] * z[u] - sum(X[u][v] for v in adj[u]) == 1 - F(1, n), f"{tag}: (u,u) entry of L L^+")
        ok(S[u] == d[u] * z[u] + sum(z[v] for v in adj[u]) - 2 * sum(X[u][v] for v in adj[u]), f"{tag}: sum of r, first form")
        ok(S[u] == 2 - F(2, n) - (d[u] * z[u] - sum(z[v] for v in adj[u])), f"{tag}: sum of r, second form")
        ok(S[u] == 2 - F(2, n) - Lz[u], f"{tag}: sum of r = 2 - 2/n - (Lz)(u)")
        ok(Lg[u] == m * Lz[u] - d[u] + F(2 * m, n), f"{tag}: (Lg)(u), first form")
        ok(Lg[u] == m * (2 - S[u]) - d[u], f"{tag}: (Lg)(u), second form")
    rev = is_symmetric(H)
    cond = all(S[u] == 2 - F(d[u], m) for u in range(n))
    ok(rev == cond, f"{tag}: Theorem 1 (reversible {rev}, condition {cond})")
    ok(rev == all(x == g[0] for x in g), f"{tag}: reversible iff g constant")
    ok(rev == all(x == 0 for x in Lg), f"{tag}: reversible iff Lg = 0")
    # (2) Foster and the version for a set of edges
    E = edges_of(adj)
    ok(sum(r(u, v) for u, v in E) == n - 1, f"{tag}: Foster")
    for which, sub in (("even index", E[::2]), ("at vertex 0", [e for e in E if 0 in e]), ("first third", E[: max(1, len(E) // 3)])):
        Lsub = laplacian(from_edges(n, sub))
        tr = sum(Lsub[u][w] * X[w][u] for u in range(n) for w in range(n))
        ok(sum(r(u, v) for u, v in sub) == tr, f"{tag}: (2) for the edges {which}")
    # not in the proof, but consequences that are in the literature: commute time, and the source's criterion
    bad = sum(1 for u in range(n) for v in range(u) if H[u][v] + H[v][u] != 2 * m * r(u, v))
    bulk(n * (n - 1) // 2, bad, f"{tag}: commute time identity")
    Rd = [sum(d[w] * r(v, w) for w in range(n)) for v in range(n)]
    ok(rev == all(x == Rd[0] for x in Rd), f"{tag}: source's criterion R_d constant")
    regular = len(set(d)) == 1
    STATS["formula graphs"] += 1
    STATS["formula graphs, reversible"] += rev
    STATS["formula graphs, reversible and not regular"] += rev and not regular
    return rev, H, X, S


def labelled_connected(n):
    pairs = [(u, v) for v in range(n) for u in range(v)]
    for mask in range(1 << len(pairs)):
        adj = from_edges(n, [p for i, p in enumerate(pairs) if mask >> i & 1])
        if all(adj) and connected(adj):
            yield adj


def degree_sorted_connected(n):
    """Every connected graph with n vertices, up to isomorphism at least once: all labelled graphs whose
    degrees do not increase along the labels."""
    pairs = [(u, v) for v in range(n) for u in range(v)]
    e = len(pairs)
    chunk = 7
    nch = (e + chunk - 1) // chunk
    tables = []
    for c in range(nch):
        part = pairs[c * chunk:(c + 1) * chunk]
        tab = []
        for val in range(1 << len(part)):
            packed = 0
            for i, (u, v) in enumerate(part):
                if val >> i & 1:
                    packed += (1 << (4 * u)) + (1 << (4 * v))
            tab.append(packed)
        tables.append(tab)

    def good(packed):
        last = 99
        for u in range(n):
            x = packed >> (4 * u) & 15
            if x == 0 or x > last:
                return False
            last = x
        return True

    def rec(c, packed, mask):
        if c == nch:
            if good(packed):
                adj = from_edges(n, [p for i, p in enumerate(pairs) if mask >> i & 1])
                if connected(adj):
                    yield adj
            return
        for val, add in enumerate(tables[c]):
            yield from rec(c + 1, packed + add, mask | (val << (c * chunk)))

    if n <= 6:
        yield from rec(0, 0, 0)
        return
    # n = 7: three chunks, flat loops with a set of allowed packed degree sequences
    allowed = set()

    def seqs(prefix):
        if len(prefix) == n:
            allowed.add(sum(x << (4 * u) for u, x in enumerate(prefix)))
            return
        top = prefix[-1] if prefix else n - 1
        for x in range(1, top + 1):
            seqs(prefix + [x])

    seqs([])
    assert nch == 3
    t0, t1, t2 = tables
    for a, pa in enumerate(t0):
        for b, pb in enumerate(t1):
            pab = pa + pb
            for c, pc in enumerate(t2):
                if pab + pc in allowed:
                    mask = a | (b << 7) | (c << 14)
                    adj = from_edges(n, [p for i, p in enumerate(pairs) if mask >> i & 1])
                    if connected(adj):
                        yield adj


def random_connected(n, prob, rng):
    while True:
        adj = from_edges(n, [(u, v) for u in range(n) for v in range(u) if rng.random() < prob])
        if all(adj) and connected(adj):
            return adj


# ----------------------------------------------------------------------------------------------------------
# PROOF.md section 2: G(X; p, q)
# ----------------------------------------------------------------------------------------------------------

def build_G(X, p, q):
    """Vertex (x, place) = x * (p + q) + place; places 0..p-1 are the further vertices, p..p+q-1 the copies."""
    N = len(X)
    w = p + q
    inside = [(x * w + j, y * w + j) for x in range(N) for y in X[x] if x < y for j in range(p, w)]
    other = [(x * w + i, x * w + j) for x in range(N) for i in range(p) for j in range(p, w)]
    adj = from_edges(N * w, inside + other)
    further = [x * w + i for x in range(N) for i in range(p)]
    copy = [x * w + j for x in range(N) for j in range(p, w)]
    return adj, inside, other, further, copy


def trace_T(X, p):
    L = laplacian(X)
    for i in range(len(X)):
        L[i][i] += p
    inv = mat_inv(L)
    return sum(inv[i][i] for i in range(len(X)))


def star_holds(X, p, q):
    N = len(X)
    k = len(X[0])
    return (q - 1) * trace_T(X, p) == N - F(2, k + 2 * p)


def theorem2_case(name, X, p, q, with_pinv: bool, transitive: bool = True):
    N = len(X)
    ks = {len(x) for x in X}
    adj, inside, other, further, copy = build_G(X, p, q)
    n = len(adj)
    d = [len(x) for x in adj]
    m = sum(d) // 2
    tag = f"G({name};{p},{q})"
    ok(connected(adj), f"{tag}: connected")
    ok(n == N * (p + q), f"{tag}: n")
    T = trace_T(X, p)
    if len(ks) == 1:
        k = ks.pop()
        ok(all(d[u] == q for u in further) and all(d[u] == k + p for u in copy), f"{tag}: degrees")
        ok(m == p * q * N + q * N * k // 2 and 2 * m == q * N * (k + 2 * p), f"{tag}: m")
        star = (q - 1) * T == N - F(2, k + 2 * p)
    else:
        star = None
    H = hitting(adj)
    rev = is_symmetric(H)
    if transitive:
        ok(rev == star, f"{tag}: Theorem 2, reversible {rev} but (*) {star}")
        STATS["Theorem 2 cases"] += 1
        STATS["Theorem 2 cases with (*)"] += bool(star)
        STATS["Theorem 2 cases with (*) and not regular"] += bool(star) and len(set(d)) > 1
    if with_pinv:
        Xp = pinv_laplacian(adj)
        z = [Xp[u][u] for u in range(n)]
        r = lambda u, v: z[u] + z[v] - 2 * Xp[u][v]
        ok(sum(r(u, v) for u, v in inside) == (q - 1) * (N - p * T) + N - 1, f"{tag}: sum of r over the edges inside the copies")
        ok(sum(r(u, v) for u, v in other) == p * N + (q - 1) * p * T, f"{tag}: sum of r over the other edges")
        Linside = laplacian(from_edges(n, inside))
        tr = sum(Linside[u][w] * Xp[w][u] for u in range(n) for w in adj[u] + [u])
        ok(tr == (q - 1) * (N - p * T) + N - 1, f"{tag}: trace of L' L^+")
        S = [sum(r(u, v) for v in adj[u]) for u in range(n)]
        if transitive:
            for u in further:
                ok(S[u] == 1 + (q - 1) * T / N, f"{tag}: sum of r at a further vertex")
            ok(len({S[u] for u in copy}) == 1, f"{tag}: sum of r constant on the copy vertices")
            ok(rev == all(S[u] == 2 - F(d[u], m) for u in range(n)), f"{tag}: Theorem 1")
            ok(sum(S) == 2 * n - 2 and sum(2 - F(d[u], m) for u in range(n)) == 2 * n - 2, f"{tag}: both sides sum to 2n - 2")
    return rev, star


def invariant_parts(a, b, p, q):
    """Section 2, the three invariant parts of F_i, for X = K_{a x b} and two eigenvectors with whole entries."""
    X = multipartite(a, b)
    N = a * b
    adj, inside, other, further, copy = build_G(X, p, q)
    n = len(adj)
    w = p + q
    LX = laplacian(X)
    L = laplacian(adj)
    Lp = laplacian(from_edges(n, inside))
    apply = lambda M, vec: [sum(M[u][v] * vec[v] for v in adj[u] + [u]) for u in range(n)]
    pinv = pinv_laplacian(adj) if n <= 80 else None
    eig = []
    if b >= 2:
        f = [0] * N
        f[0], f[1] = 1, -1
        eig.append((f, (a - 1) * b))
    f = [1 if x // b == 0 else -1 if x // b == 1 else 0 for x in range(N)]
    eig.append((f, a * b))
    eig.append(([1] * N, 0))
    tag = f"parts K_{a}x{b},p={p},q={q}"
    for f, t in eig:
        ok([sum(LX[x][y] * f[y] for y in range(N)) for x in range(N)] == [t * v for v in f], f"{tag}: eigenvector of L_X")
        tens = lambda c: [f[x] * c[pl] for x in range(N) for pl in range(w)]
        if q >= 2:
            c = [0] * w
            c[p], c[p + 1] = 1, -1
            v = tens(c)
            ok(apply(L, v) == [(t + p) * y for y in v], f"{tag}: part 1, L = t + p")
            ok(apply(Lp, v) == [t * y for y in v], f"{tag}: part 1, L' = t")
        if p >= 2:
            c = [0] * w
            c[0], c[1] = 1, -1
            v = tens(c)
            ok(apply(Lp, v) == [0] * n, f"{tag}: part 2, L' = 0")
            ok(apply(L, v) == [q * y for y in v], f"{tag}: part 2, L = q")
        cP = [1] * p + [0] * q
        cQ = [0] * p + [1] * q
        vP, vQ = tens(cP), tens(cQ)
        # not normalised: L 1_P = q 1_P - p 1_Q, L 1_Q = -q 1_P + (p + t) 1_Q; determinant q t as in the proof
        ok(apply(L, vP) == [q * x - p * y for x, y in zip(vP, vQ)], f"{tag}: part 3, L on the further indicator")
        ok(apply(L, vQ) == [-q * x + (p + t) * y for x, y in zip(vP, vQ)], f"{tag}: part 3, L on the copy indicator")
        ok(apply(Lp, vP) == [0] * n and apply(Lp, vQ) == [t * y for y in vQ], f"{tag}: part 3, L' = diag(0, t)")
        ok(q * (p + t) - p * q == q * t, f"{tag}: determinant")
        if pinv is not None:
            applyX = lambda vec: [sum(pinv[u][v] * vec[v] for v in range(n)) for u in range(n)]
            if q >= 2:
                c = [0] * w
                c[p], c[p + 1] = 1, -1
                v = tens(c)
                ok(applyX(v) == [F(y, t + p) for y in v], f"{tag}: part 1, L^+ = 1/(t + p)")
                ok(apply(Lp, applyX(v)) == [F(t, t + p) * y for y in v], f"{tag}: part 1, L' L^+ = t/(t + p)")
            if p >= 2:
                c = [0] * w
                c[0], c[1] = 1, -1
                v = tens(c)
                ok(applyX(v) == [F(y, q) for y in v], f"{tag}: part 2, L^+ = 1/q")
            if t > 0:
                # inverse of the 2 x 2 block: L^+ 1_P = ((p + t) 1_P + p 1_Q) / (q t), L^+ 1_Q = (1_P + 1_Q) / t
                ok(applyX(vP) == [F((p + t) * x + p * y, q * t) for x, y in zip(vP, vQ)], f"{tag}: part 3, L^+ on the further indicator")
                ok(applyX(vQ) == [F(x + y, t) for x, y in zip(vP, vQ)], f"{tag}: part 3, L^+ on the copy indicator")
                # L' L^+ on the block: 1_P -> (p/q) 1_Q, 1_Q -> 1_Q, so its trace is 0 + 1 = 1
                ok(apply(Lp, applyX(vP)) == [F(p, q) * y for y in vQ] and apply(Lp, applyX(vQ)) == vQ, f"{tag}: part 3, trace of L' L^+ is 1")
            else:
                ok(apply(Lp, applyX(vP)) == [0] * n and apply(Lp, applyX(vQ)) == [0] * n, f"{tag}: part 3 for i = 0 contributes nothing")


# ----------------------------------------------------------------------------------------------------------
# colour refinement: equitable partitions (large members of the family) and isomorphism
# ----------------------------------------------------------------------------------------------------------

def refine(adj, colors):
    k = len(set(colors))
    while True:
        sig = [(colors[u], tuple(sorted([colors[w] for w in adj[u]]))) for u in range(len(adj))]
        ids = {s: i for i, s in enumerate(sorted(set(sig)))}
        colors = [ids[s] for s in sig]
        if len(ids) == k:
            return colors
        k = len(ids)


def column_by_partition(adj, d, v):
    """A candidate for H(., v) from a partition, then verified in the defining equations at every u != v.
    Returns whole numbers num and D with H(u, v) = num[u] / D, or None if the verification fails."""
    n = len(adj)
    start = [1] * n
    start[v] = 0
    colors = refine(adj, start)
    k = max(colors) + 1
    rep = [None] * k
    for u in range(n):
        if rep[colors[u]] is None:
            rep[colors[u]] = u
    cv = colors[v]
    A = [[F(0)] * (k + 1) for _ in range(k)]
    for c in range(k):
        if c == cv:
            A[c][c] = F(1)
            continue
        u = rep[c]
        A[c][c] += d[u]
        for w in adj[u]:
            A[c][colors[w]] -= 1
        A[c][k] = F(d[u])
    for col in range(k):
        piv = next(i for i in range(col, k) if A[i][col] != 0)
        A[col], A[piv] = A[piv], A[col]
        inv = 1 / A[col][col]
        A[col] = [x * inv for x in A[col]]
        for i in range(k):
            if i != col and A[i][col] != 0:
                f = A[i][col]
                A[i] = [x - f * y for x, y in zip(A[i], A[col])]
    x = [A[c][k] for c in range(k)]
    D = lcm(*[t.denominator for t in x])
    xi = [int(t * D) for t in x]
    num = [xi[colors[u]] for u in range(n)]
    if num[v] != 0:
        return None
    for u in range(n):
        if u != v and d[u] * num[u] != d[u] * D + sum(num[w] for w in adj[u]):
            return None
    return num, D


def reversible_by_partition(adj, tag):
    """True or False from columns of H that passed the defining equations, None if a column did not pass."""
    n = len(adj)
    d = [len(x) for x in adj]
    cols = [column_by_partition(adj, d, v) for v in range(n)]
    bad = sum(1 for c in cols if c is None)
    bulk(n * (n - 1), bad * (n - 1), f"{tag}: defining equations (per column)")
    if bad:
        return None
    asym = sum(1 for u in range(n) for v in range(u) if cols[v][0][u] * cols[u][1] != cols[u][0][v] * cols[v][1])
    print(f"           {tag}: n={n}, degrees {sorted(set(d))}, pairs with H(u,v) != H(v,u): {asym} of {n * (n - 1) // 2}")
    return asym == 0


def find_isomorphism(a1, a2, budget: int = 4000):
    """A bijection f with u ~ v in a1 iff f(u) ~ f(v) in a2, or None.  The result is checked edge by edge."""
    n = len(a1)
    if n != len(a2) or sorted(map(len, a1)) != sorted(map(len, a2)):
        return None
    union = [list(x) for x in a1] + [[n + w for w in x] for x in a2]
    calls = [0]

    def rec(colors):
        calls[0] += 1
        if calls[0] > budget:
            raise TimeoutError
        colors = refine(union, colors)
        c1 = Counter(colors[:n])
        if c1 != Counter(colors[n:]):
            return None
        if len(c1) == n:
            where = {colors[n + v]: v for v in range(n)}
            f = [where[colors[u]] for u in range(n)]
            s2 = [set(x) for x in a2]
            if all(len(a1[u]) == len(a2[f[u]]) and all(f[w] in s2[f[u]] for w in a1[u]) for u in range(n)):
                return f
            return None
        c = min((x for x in c1 if c1[x] > 1), key=lambda x: (c1[x], x))
        u = next(i for i in range(n) if colors[i] == c)
        fresh = max(colors) + 1
        for v in range(n):
            if colors[n + v] == c:
                new = list(colors)
                new[u] = fresh
                new[n + v] = fresh
                res = rec(new)
                if res is not None:
                    return res
        return None

    return rec([0] * (2 * n))


# ----------------------------------------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------------------------------------

def poly_mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def poly_add(a, b):
    k = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(k)]


def main() -> int:
    rng = random.Random(20261227)

    # ---------------- section 1 ----------------
    section("1a. formula (1), Theorem 1, (2): all connected labelled graphs with 2 to 5 vertices")
    for n in range(2, 6):
        for adj in labelled_connected(n):
            formula_checks(adj, f"labelled n={n}", penrose=True, direct=True)

    section("1b. the same on graphs with 6 vertices (degrees sorted), named graphs, random graphs")
    for adj in degree_sorted_connected(6):
        formula_checks(adj, "n=6")
    named = {
        "K2": complete(2), "K7": complete(7), "C9": cycle(9), "P8": path(8), "star9": from_edges(9, [(0, i) for i in range(1, 9)]),
        "K3,4": from_edges(7, [(u, v) for u in range(3) for v in range(3, 7)]), "Petersen": petersen(), "Q3": cube(3),
        "K4x2": multipartite(4, 2), "prism5": prism(5), "C12(1,5)": circulant(12, [1, 5]), "K3,3": multipartite(2, 3),
    }
    for name, adj in named.items():
        formula_checks(adj, name, penrose=True, direct=True)
    for i in range(60):
        n = rng.randint(7, 13)
        formula_checks(random_connected(n, rng.choice([0.25, 0.4, 0.6]), rng), f"random {i}", direct=(n <= 9))

    section("1c. every connected graph with at most 7 vertices: reversible and not regular? (hitting times only)")
    found = []
    for n in range(2, 8):
        cnt = rev_cnt = 0
        for adj in degree_sorted_connected(n):
            cnt += 1
            H = hitting(adj, count=False)
            if is_symmetric(H):
                rev_cnt += 1
                if len({len(x) for x in adj}) > 1:
                    found.append(adj)
        print(f"           n={n}: {cnt} labelled graphs with sorted degrees, {rev_cnt} reversible")
        STATS[f"n={n} graphs searched"] = cnt
    ok(not found, f"a reversible graph that is not regular with at most 7 vertices: {found[:1]}")

    # ---------------- section 2 ----------------
    section("2a. the three invariant parts of F_i (X complete multipartite)")
    for a, b, p, q in [(4, 2, 2, 7), (3, 2, 1, 3), (2, 3, 2, 2), (3, 3, 3, 2), (5, 1, 2, 3), (2, 2, 3, 4)]:
        invariant_parts(a, b, p, q)

    section("2b. Theorem 2 on vertex-transitive X, small p and q: (*) against the hitting times; traces")
    vt = {
        "K2": complete(2), "K3": complete(3), "K4": complete(4), "K5": complete(5), "C4": cycle(4), "C5": cycle(5), "C6": cycle(6),
        "C7": cycle(7), "K2,2,2": multipartite(3, 2), "K3,3": multipartite(2, 3), "Q3": cube(3), "prism3": prism(3),
        "C8(1,2)": circulant(8, [1, 2]), "Petersen": petersen(), "K4x2": multipartite(4, 2), "K3x3": multipartite(3, 3),
    }
    for name, X in vt.items():
        N = len(X)
        for p in range(1, 4):
            for q in range(1, 6):
                n = N * (p + q)
                if n <= 44:
                    theorem2_case(name, X, p, q, with_pinv=(n <= 30))

    section("2c. Theorem 2: every solution of (*) in a parameter search, checked by hitting times")
    more = dict(vt)
    more.update({"K6": complete(6), "K7": complete(7), "K8": complete(8), "C8": cycle(8), "C9": cycle(9), "C10": cycle(10),
                 "K2x4": multipartite(2, 4), "K5x2": multipartite(5, 2), "K2x5": multipartite(2, 5), "Q4": cube(4),
                 "K4x3": multipartite(4, 3), "C9(1,3)": circulant(9, [1, 3]), "C10(1,4)": circulant(10, [1, 4]),
                 "prism4": prism(4), "prism5": prism(5), "K3x4": multipartite(3, 4), "K6x2": multipartite(6, 2)})
    sols = []
    for name, X in more.items():
        N, k = len(X), len(X[0])
        for p in range(1, 13):
            T = trace_T(X, p)
            qm1 = (N - F(2, k + 2 * p)) / T
            if qm1.denominator == 1 and qm1 >= 0:
                sols.append((name, p, int(qm1) + 1, N * (p + int(qm1) + 1), k + p))
    print("           solutions of (*) (X, p, q, n, degree of copy vertices):", sols)
    for name, p, q, n, _ in sols:
        if n <= 130:
            rev, star = theorem2_case(name, more[name], p, q, with_pinv=(n <= 40))
            ok(rev is True and star is True, f"solution G({name};{p},{q}) is not reversible")
            for dq in (-1, 1):
                if q + dq >= 1 and len(more[name]) * (p + q + dq) <= 130:
                    rev2, star2 = theorem2_case(name, more[name], p, q + dq, with_pinv=False)
                    ok(rev2 is False and star2 is False, f"G({name};{p},{q + dq}) next to a solution is reversible")

    section("2e. Theorem 2 outside the family of Theorem 3: X = K_{8x3}, p = 3, where (*) holds for q = 20 only")
    X83 = multipartite(8, 3)
    for qq in (19, 20, 21):
        star = star_holds(X83, 3, qq)
        ok(star == (qq == 20), f"K8x3, p=3, q={qq}: (*) is {star}")
        G = build_G(X83, 3, qq)[0]
        ok(connected(G), f"K8x3, p=3, q={qq}: connected")
        rev = reversible_by_partition(G, f"G(K8x3;3,{qq})")
        ok(rev is not None and rev == star, f"K8x3, p=3, q={qq}: reversible {rev}, (*) {star}")

    section("2d. section 2 traces for X that is not vertex-transitive (formulas before the symmetry step only)")
    for name, X in {"P3": path(3), "P4": path(4), "paw": from_edges(4, [(0, 1), (1, 2), (0, 2), (2, 3)]), "K1,3": from_edges(4, [(0, 1), (0, 2), (0, 3)])}.items():
        for p, q in [(1, 2), (2, 3), (3, 2)]:
            theorem2_case(name, X, p, q, with_pinv=True, transitive=False)

    # ---------------- section 3 ----------------
    section("3a. Theorem 3: the polynomial identity, integrality, the closed forms, a = 4 .. 400")
    # coefficient lists, lowest degree first
    lhs = poly_mul(poly_mul([-1, 1], [-4, -2, 1]), [-2, -1, -2, 1])
    rhs = poly_add(poly_mul(poly_mul([0, 0, 0, 1], [1, 1]), poly_mul([-3, 1], [-3, 1])), [-8])
    target = [-8, 0, 0, 9, 3, -5, 1]
    ok(lhs == target, f"left side expands to {lhs}")
    ok(rhs == target, f"right side expands to {rhs}")
    for a in range(4, 401):
        ok(a * (a - 3) % 2 == 0 and (a - 3) * (a * a - 2) % 2 == 0, f"a={a}: b and q whole")
        b = a * (a - 3) // 2
        q = (a - 3) * (a * a - 2) // 2
        p = b
        N, k = a * b, (a - 1) * b
        T = F(1, b) + F(a * (b - 1), a * b) + F(a - 1, b * (a + 1))  # from the three eigenvalues 0, (a-1)b, ab plus p = b
        ok(T == F(1, 0 + p) + a * (b - 1) * F(1, (a - 1) * b + p) + (a - 1) * F(1, a * b + p), f"a={a}: T from the eigenvalues")
        ok(T == 1 + F(a - 1, b * (a + 1)), f"a={a}: T, first closed form")
        ok(k + 2 * p == (a + 1) * b, f"a={a}: k + 2p")
        ok(b >= 2, f"a={a}: b >= 2")
        ok(T == F(a**3 - 2 * a * a - a - 2, a * (a + 1) * (a - 3)), f"a={a}: T, second closed form")
        ok(N - F(2, k + 2 * p) == F(a**3 * (a + 1) * (a - 3) ** 2 - 8, 2 * a * (a + 1) * (a - 3)), f"a={a}: N - 2/(k+2p)")
        ok(2 * (q - 1) == (a - 1) * (a * a - 2 * a - 4), f"a={a}: q - 1")
        ok((q - 1) * T == N - F(2, k + 2 * p), f"a={a}: (*)")
        ok((a - 1) * (a * a - 2 * a - 4) * (a**3 - 2 * a * a - a - 2) == a**3 * (a + 1) * (a - 3) ** 2 - 8, f"a={a}: identity")
        ok(k + p == a * b == a * a * (a - 3) // 2 == q + (a - 3) and q >= 1, f"a={a}: degrees q and q + a - 3")

    section("3b. Theorem 3: the eigenvalues of the complete multipartite graph, and T by exact inversion")
    for a, b in [(2, 2), (3, 2), (2, 3), (4, 2), (3, 4), (5, 5), (6, 9)]:
        X = multipartite(a, b)
        N = a * b
        ok(all(len(x) == (a - 1) * b for x in X) and connected(X), f"K_{a}x{b}: regular of degree (a-1)b, connected")
        L = laplacian(X)
        shift = lambda t: [[L[i][j] - (t if i == j else 0) for j in range(N)] for i in range(N)]
        ok(rank(L) == N - 1, f"K_{a}x{b}: eigenvalue 0 once")
        ok(N - rank(shift((a - 1) * b)) == a * (b - 1), f"K_{a}x{b}: multiplicity of (a-1)b")
        ok(N - rank(shift(a * b)) == a - 1, f"K_{a}x{b}: multiplicity of ab")
        ok(1 + a * (b - 1) + a - 1 == N, f"K_{a}x{b}: multiplicities add up")
        ok(trace_T(X, b) == 1 + F(a - 1, b * (a + 1)), f"K_{a}x{b}: T for p = b")
        for p in (1, 2, 5):
            ok(trace_T(X, p) == F(1, p) + a * (b - 1) * F(1, (a - 1) * b + p) + (a - 1) * F(1, a * b + p), f"K_{a}x{b}: T for p = {p}")

    section("3c. Theorem 3, a = 4: the graph with 72 vertices, hitting times from the definition")
    X4 = multipartite(4, 2)
    rev, star = theorem2_case("K4x2", X4, 2, 7, with_pinv=True)
    G72 = build_G(X4, 2, 7)[0]
    ok(rev is True and star is True, "a=4: reversible")
    ok(sorted(set(map(len, G72))) == [7, 8] and len(G72) == 72 and connected(G72), "a=4: 72 vertices, degrees 7 and 8, connected")
    ok(diameter(G72) == 4, "a=4: diameter 4")
    for qq in (6, 8):
        rev, star = theorem2_case("K4x2", X4, 2, qq, with_pinv=False)
        ok(rev is False and star is False, f"a=4 with q={qq} must not be reversible")
    for pp in (1, 3):
        rev, star = theorem2_case("K4x2", X4, pp, 7, with_pinv=False)
        ok(rev is False and star is False, f"a=4 with p={pp} must not be reversible")

    section("3d. Theorem 3, a = 5: 700 vertices, every column of H verified, every pair compared")
    a = 5
    b = a * (a - 3) // 2
    q = (a - 3) * (a * a - 2) // 2
    G, _, _, further, copy = build_G(multipartite(a, b), b, q)
    n = len(G)
    d = [len(x) for x in G]
    ok(n == 700 and connected(G), "a=5: 700 vertices, connected")
    ok(sorted(set(d)) == [q, q + a - 3] == [23, 25], f"a=5: degrees {sorted(set(d))}")
    ok(all(d[u] == q for u in further) and all(d[u] == q + a - 3 for u in copy), "a=5: which vertices have which degree")
    cols = []
    bad = 0
    for v in range(n):
        res = column_by_partition(G, d, v)
        if res is None:
            bad += 1
        cols.append(res)
    bulk(n * (n - 1), bad * (n - 1), "a=5: defining equations (per column)")
    if not bad:
        asym = sum(1 for u in range(n) for v in range(u) if cols[v][0][u] * cols[u][1] != cols[u][0][v] * cols[v][1])
        bulk(n * (n - 1) // 2, asym, "a=5: H(u,v) = H(v,u)")
        print(f"           a=5: {len({F(cols[v][0][u], cols[v][1]) for v in range(0, n, 37) for u in range(n)})} different values of H in a sample of columns")

    section("3e. Theorem 3, a = 6: 3240 vertices, a sample of 10 columns that meets every kind of pair")
    a = 6
    b = a * (a - 3) // 2
    q = (a - 3) * (a * a - 2) // 2
    p = b
    w = p + q
    G, _, _, further, copy = build_G(multipartite(a, b), p, q)
    n = len(G)
    d = [len(x) for x in G]
    ok(n == 3240 and connected(G) and sorted(set(d)) == [q, q + a - 3] == [51, 54], f"a=6: n={n}, degrees {sorted(set(d))}")
    x0, x1, x2 = 0, 1, b  # x1 in the part of x0, x2 in another part
    sample = [x0 * w + 0, x0 * w + 1, x1 * w + 0, x2 * w + 0,  # further vertices
              x0 * w + p, x1 * w + p, x2 * w + p, x0 * w + p + 1, x1 * w + p + 1, x2 * w + p + 1]  # copy vertices
    got = {}
    for v in sample:
        res = column_by_partition(G, d, v)
        ok(res is not None, f"a=6: column {v} fails the defining equations")
        got[v] = res
    if all(got.values()):
        for i, u in enumerate(sample):
            for v in sample[:i]:
                ok(got[v][0][u] * got[u][1] == got[u][0][v] * got[v][1], f"a=6: H({u},{v}) != H({v},{u})")

    # ---------------- result.json ----------------
    section("4. result.json: every graph rebuilt, hitting times solved here, compared with the record")
    here = Path(__file__).resolve().parents[2] / "problems" / "symmetric_hitting_times" / "result.json"
    record = json.loads(here.read_text())
    ok(type(record) is list and len(record) == 4, "four graphs in the record")
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
    rebuilt = {}
    for entry in record:
        adj = decode_graph6(entry["graph"])
        n = len(adj)
        d = [len(x) for x in adj]
        m = sum(d) // 2
        tag = f"record n={n}"
        rebuilt[n] = adj
        ok(connected(adj), f"{tag}: connected")
        ok(sorted(set(d)) == entry["degrees"], f"{tag}: degrees {sorted(set(d))}")
        ok(diameter(adj) == entry["diameter"], f"{tag}: diameter")
        H = hitting(adj)
        ok(is_symmetric(H), f"{tag}: H symmetric")
        ok(all(H[u][v] > 0 for u in range(n) for v in range(n) if u != v), f"{tag}: H positive")
        at = 0
        bad = 0
        for v in range(n):
            for u in range(v):
                if H[u][v] != F(entry["times"][letters.index(entry["table"][at])], entry["denominator"]):
                    bad += 1
                at += 1
        bulk(n * (n - 1) // 2, bad, f"{tag}: recorded times")
        # Theorem 1 on the record
        X = pinv_laplacian(adj)
        z = [X[u][u] for u in range(n)]
        S = [sum(z[u] + z[v] - 2 * X[u][v] for v in adj[u]) for u in range(n)]
        ok(all(S[u] == 2 - F(d[u], m) for u in range(n)), f"{tag}: condition of Theorem 1")
        # closed walks
        walks = [[int(u == v) for v in range(n)] for u in range(n)]
        differ = None
        for length in range(1, 9):
            walks = [[sum(row[w] for w in adj[v]) for v in range(n)] for row in walks]
            if len({walks[v][v] for v in range(n)}) > 1:
                differ = length
                break
        ok(differ is not None, f"{tag}: closed walks differ")
        kind = "regular" if len(set(d)) == 1 else "NOT regular"
        print(f"           n={n}: {kind}, degrees {sorted(set(d))} ({dict(sorted(Counter(d).items()))}), m={m}, diameter {diameter(adj)}, "
              f"H symmetric: {is_symmetric(H)}, {len({H[u][v] for u in range(n) for v in range(u)})} values of H, closed walks first differ at length {differ}")
    ok(len(set(map(len, rebuilt[20]))) == 1, "n=20 is regular")
    for n in (24, 72, 112):
        ok(len(set(map(len, rebuilt[n]))) == 2, f"n={n} is not regular")

    section("5. the graphs of PROOF.md section 5 against the record (isomorphism, checked edge by edge)")
    e = []
    for x in range(12):
        for s in (2, 3):
            e.append((x, (x + s) % 12))
        for s in (2, 4, 6):
            if (x + s) % 12 != x:
                e.append((12 + x, 12 + (x + s) % 12))
        for s in (0, 4, 8):
            e.append((x, 12 + (x + s) % 12))
    G24 = from_edges(24, e)
    ok(sorted(Counter(map(len, G24)).items()) == [(7, 12), (8, 12)], f"described 24: degrees {Counter(map(len, G24))}")
    verts = [(s, bb, ee, t) for s in range(2) for bb in range(2) for ee in range(14) for t in range(2)]
    e = []
    for i, (s, bb, ee, t) in enumerate(verts):
        for j in range(i):
            s2, b2, e2, t2 = verts[j]
            if s != s2:
                joined = ee == e2
            elif s == 0:
                joined = (bb != b2) + (ee != e2) + (t != t2) == 2
            else:
                joined = (ee != e2) + (t != t2) == 1
            if joined:
                e.append((i, j))
    G112 = from_edges(112, e)
    ok(sorted(Counter(map(len, G112)).items()) == [(31, 56), (32, 56)], f"described 112: degrees {Counter(map(len, G112))}")
    for n, described in ((24, G24), (72, G72), (112, G112)):
        try:
            f = find_isomorphism(described, rebuilt[n])
            ok(f is not None, f"the described graph with {n} vertices is not isomorphic to the recorded one")
            print(f"           n={n}: described graph isomorphic to the record: {f is not None}")
        except TimeoutError:
            ok(False, f"isomorphism for n={n} not decided within the budget")
        # and directly: the described graph is reversible
        Hd = hitting(described)
        ok(is_symmetric(Hd), f"described graph with {n} vertices: H symmetric")
        ok(diameter(described) == {24: 3, 72: 4, 112: 2}[n], f"described graph with {n} vertices: diameter")

    # ---------------- summary ----------------
    print()
    for name, (c, f) in SECTION.items():
        if c:
            print(f"  {c:>9} checks, {f:>3} failures   {name}")
    print()
    for key, val in sorted(STATS.items()):
        print(f"  {key}: {val}")
    for msg in FAILMSG:
        print("FAIL:", msg)
    print(f"\nTOTAL: {CHECKS} checks, {FAILS} failures, {time.time() - T0:.1f} s")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
