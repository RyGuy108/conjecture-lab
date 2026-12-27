"""Search for inertia_hermitian_alpha2: exact Hermitian weight matrices for every graph with alpha = 2 up to 14 vertices.

Run from the repo root (about 8 minutes):
    uv run python problems/inertia_hermitian_alpha2/search.py

A graph G with alpha(G) = 2 keeps alpha = 2 while edges are deleted until every edge is needed; a weight
matrix of the smaller graph is one of G (weight 0 on the deleted edges). The graphs in which every edge is
needed are the complements of the maximal triangle-free graphs, so only these get a matrix.

For such a G with complement T the program looks for an n x 2 matrix Z and a positive definite Y with
Y_ii = (Z Z*)_ii and Y_ij = (Z Z*)_ij on the edges of T. Then W = Z Z* - Y is a Hermitian weight matrix of
G with at most 2 eigenvalues >= 0 (PROOF.md, Lemma 1). The search is in floating point (evidence only); the
result is rounded to Gaussian integers and tested exactly before it is recorded. verify.py repeats the exact
test with its own code and its own lists of graphs.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

RECORD = Path(__file__).with_name("result.json")
MAX_ORDER = 14


# Graphs: a tuple of neighbour bitmasks ----------------------------------------------------


def refine(adj, colors):
    n = len(adj)
    while True:
        sig = [(colors[v], tuple(sorted(colors[u] for u in range(n) if adj[v] >> u & 1))) for v in range(n)]
        order = {s: i for i, s in enumerate(sorted(set(sig)))}
        new = [order[s] for s in sig]
        if new == colors:
            return colors
        colors = new


def canonical(adj):
    """The least edge list over the vertex orders reached by individualisation and refinement."""
    n = len(adj)
    best = [None]

    def code(order):
        pos = {v: i for i, v in enumerate(order)}
        return tuple(sorted((min(pos[v], pos[u]), max(pos[v], pos[u])) for v in range(n) for u in range(v) if adj[v] >> u & 1))

    def go(colors):
        colors = refine(adj, colors)
        cells = {}
        for v, c in enumerate(colors):
            cells.setdefault(c, []).append(v)
        target = next((cells[c] for c in sorted(cells) if len(cells[c]) > 1), None)
        if target is None:
            c = code(sorted(range(n), key=lambda v: colors[v]))
            if best[0] is None or c < best[0]:
                best[0] = c
            return
        seen = set()
        for v in target:
            key = adj[v] & ~(1 << v)  # vertices with equal neighbourhoods are exchanged by an automorphism
            if key in seen:
                continue
            seen.add(key)
            new = [2 * c + 1 for c in colors]
            new[v] -= 1
            go(new)

    go([bin(a).count("1") for a in adj])
    return best[0]


def is_mtf(adj):
    """Triangle-free, and every two non-adjacent vertices have a common neighbour."""
    for v in range(len(adj)):
        for u in range(v):
            common = adj[v] & adj[u]
            if adj[v] >> u & 1:
                if common:
                    return False
            elif not common:
                return False
    return True


def extend(graphs):
    """All maximal triangle-free graphs on n + 1 vertices from all on n vertices (n >= 2); PROOF.md, section 3.

    Every subset S is tried as the neighbourhood of the new vertex: the edges inside S are deleted.
    """
    out = {}
    for adj in graphs:
        n = len(adj)
        full = (1 << n) - 1
        for S in range(1, full + 1):
            ok = True
            rest = full & ~S
            r = rest
            while r:  # every vertex outside S has a neighbour in S
                y = (r & -r).bit_length() - 1
                r &= r - 1
                if not adj[y] & S:
                    ok = False
                    break
            s = S
            while s and ok:  # x in S, y outside S, not adjacent: a common neighbour outside S
                x = (s & -s).bit_length() - 1
                s &= s - 1
                nx = adj[x] & rest
                r = rest & ~adj[x]
                while r:
                    y = (r & -r).bit_length() - 1
                    r &= r - 1
                    if not nx & adj[y]:
                        ok = False
                        break
            if not ok:
                continue
            new = [(a & ~S) | (1 << n) if S >> i & 1 else a for i, a in enumerate(adj)] + [S]
            out.setdefault(canonical(new), tuple(new))
    return [out[key] for key in sorted(out)]


def mtf_lists(top):
    lists = {2: [(2, 1)]}
    for n in range(3, top + 1):
        lists[n] = extend(lists[n - 1])
    return lists


def complement(adj):
    full = (1 << len(adj)) - 1
    return tuple(full & ~a & ~(1 << v) for v, a in enumerate(adj))


def to_graph6(adj):
    n = len(adj)
    bits = [adj[i] >> j & 1 for j in range(1, n) for i in range(j)]
    bits += [0] * (-len(bits) % 6)
    return chr(n + 63) + "".join(chr(63 + int("".join(map(str, bits[k:k + 6])), 2)) for k in range(0, len(bits), 6))


def from_graph6(text):
    n = ord(text[0]) - 63
    bits = [ord(c) - 63 >> k & 1 for c in text[1:] for k in (5, 4, 3, 2, 1, 0)]
    adj = [0] * n
    k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
            k += 1
    return tuple(adj)


def clebsch():
    return tuple(sum(1 << (x ^ d) for d in (1, 2, 4, 8, 15)) for x in range(16))


# The numerical search (floats) ------------------------------------------------------------


def ascent(S, free, Z, Yf, iters, lr, fix_Z=False, beta0=5.0, beta1=65.0):
    """Adam ascent on a smooth lower bound of the least eigenvalue of Y. Returns the best (value, Z, free part of Y)."""
    n = len(Z)
    mZ = np.zeros_like(Z)
    vZ = np.zeros(Z.shape)
    mY = np.zeros_like(Yf)
    vY = np.zeros((n, n))
    best = (-9.0, Z.copy(), Yf.copy())
    diag = np.eye(n, dtype=bool)
    for t in range(1, iters + 1):
        beta = beta0 + (beta1 - beta0) * t / iters
        X = Z @ Z.conj().T
        Y = np.where(S | diag, X, Yf)
        lam, V = np.linalg.eigh(Y)
        if lam[0] > best[0]:
            best = (lam[0], Z.copy(), Yf.copy())
        w = np.exp(-beta * (lam - lam[0]))
        w /= w.sum()
        M = (V * w) @ V.conj().T
        steps = [(Yf, 2 * np.where(free, M, 0), mY, vY)]
        if not fix_Z:
            steps.append((Z, 2 * np.where(S, M, 0) @ Z, mZ, vZ))
        for p, g, m, v in steps:
            m *= 0.9
            m += 0.1 * g
            v *= 0.999
            v += 0.001 * np.abs(g) ** 2
            p += lr * (m / (1 - 0.9**t)) / (np.sqrt(v / (1 - 0.999**t)) + 1e-9)
        if not fix_Z:
            Z /= np.linalg.norm(Z, axis=1, keepdims=True)
        Yf[:] = (Yf + Yf.conj().T) / 2
    return best


def float_value(mtf, seed=0, iters=2500):
    """The best least eigenvalue of Y found for the triangle-free graph mtf; > 0 means a weight matrix exists (numerically)."""
    n = len(mtf)
    A = np.array([[mtf[i] >> j & 1 for j in range(n)] for i in range(n)])
    S = A == 1
    free = (~S) & ~np.eye(n, dtype=bool)
    rng = np.random.default_rng(seed)
    Z = rng.normal(size=(n, 2)) + 1j * rng.normal(size=(n, 2))
    Z /= np.linalg.norm(Z, axis=1, keepdims=True)
    return ascent(S, free, Z, np.zeros((n, n), dtype=complex), iters, 0.05) + (S, free)


# Exact arithmetic ---------------------------------------------------------------------------


def positive_definite(R):
    """Integer symmetric matrix, all leading principal minors > 0 (fraction-free elimination)."""
    A = [row[:] for row in R]
    prev = 1
    for k in range(len(A)):
        if A[k][k] <= 0:
            return False
        for i in range(k + 1, len(A)):
            for j in range(k + 1, len(A)):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return True


def gram(z):
    """(Z Z*) for rows z_i = [a1, b1, a2, b2] meaning (a1 + b1 i, a2 + b2 i): real and imaginary parts."""
    n = len(z)
    re = [[z[i][0] * z[j][0] + z[i][1] * z[j][1] + z[i][2] * z[j][2] + z[i][3] * z[j][3] for j in range(n)] for i in range(n)]
    im = [[z[i][1] * z[j][0] - z[i][0] * z[j][1] + z[i][3] * z[j][2] - z[i][2] * z[j][3] for j in range(n)] for i in range(n)]
    return re, im


def exact_ok(graph, z, w):
    """Is W (entries [i, j, re, im], i < j) a weight matrix of graph with Z Z* - W positive definite?"""
    n = len(graph)
    re, im = gram(z)
    for i, j, a, b in w:
        if not (0 <= i < j < n and graph[i] >> j & 1):
            return False
        re[i][j] -= a
        re[j][i] -= a
        im[i][j] -= b
        im[j][i] += b
    return positive_definite([re[i] + [-x for x in im[i]] for i in range(n)] + [im[i] + re[i] for i in range(n)])


def certificate(mtf, seeds=range(8), q0=8):
    """An exact (Z, W) for the complement of the triangle-free graph mtf, or None."""
    n = len(mtf)
    graph = complement(mtf)
    for seed in seeds:
        lam, Z, Yf, S, free = float_value(mtf, seed)
        if lam < 0.01:
            continue
        q = q0
        while q <= 1024:
            Zi = np.round(q * Z)
            if not (np.abs(Zi).sum(axis=1) == 0).any():
                _, _, Yf2 = ascent(S, free, Zi / q, Yf.copy(), 600, 0.01, fix_Z=True, beta0=30.0, beta1=120.0)
                z = [[int(Zi[i, 0].real), int(Zi[i, 0].imag), int(Zi[i, 1].real), int(Zi[i, 1].imag)] for i in range(n)]
                re, im = gram(z)
                w = []
                for i in range(n):
                    for j in range(i + 1, n):
                        if free[i, j]:
                            v = Yf2[i, j] * q * q
                            a, b = re[i][j] - int(round(v.real)), im[i][j] - int(round(v.imag))
                            if (a, b) != (0, 0):
                                w.append([i, j, a, b])
                if exact_ok(graph, z, w):
                    return z, w
            q *= 2
    return None


def main() -> int:
    lists = mtf_lists(MAX_ORDER)
    graphs = []
    for n in range(2, MAX_ORDER + 1):
        for mtf in lists[n]:
            found = certificate(mtf)
            if found is None:
                print(f"no exact matrix found for the complement of {to_graph6(mtf)} ({n} vertices)")
                return 1
            graphs.append({"graph": to_graph6(complement(mtf)), "z": found[0], "w": found[1]})
        print(f"n = {n}: {len(lists[n])} graphs, each with an exact matrix", flush=True)
    head = {"max_order": MAX_ORDER, "counts": [[n, len(lists[n])] for n in range(2, MAX_ORDER + 1)]}
    tail = {"clebsch": to_graph6(clebsch()), "least_order": [MAX_ORDER + 1, 16]}
    dump = lambda value: json.dumps(value, separators=(",", ":"))
    lines = [f'"{k}":{dump(v)},' for k, v in head.items()] + ['"graphs":['] + [dump(g) + "," for g in graphs[:-1]] + [dump(graphs[-1]), "],"]
    lines += [f'"{k}":{dump(v)}' + ("," if k != "least_order" else "") for k, v in tail.items()]
    RECORD.write_text("{\n" + "\n".join(lines) + "\n}\n")
    print(f"wrote {RECORD.name}: {len(graphs)} graphs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
