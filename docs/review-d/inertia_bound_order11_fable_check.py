"""Review by account D (model claude-fable-5-2) of problems/inertia_bound_order11.

Recomputes, from the definitions and with exact arithmetic only (int, Fraction, sympy symbols),
the lemmas and displayed formulas of PROOF.md and the values of the record. No code of the
problem folder is imported; result.json is read as data only.

    uv run python docs/review-d/inertia_bound_order11_fable_check.py SCRATCH [section ...]

SCRATCH holds the binary `enum` (built from inertia_bound_order11_fable_enum.c) and its output
directory `out` (from `./enum enum out`). Sections: s1 ... s12; default all. Exit 0 only if
no check fails.
"""

from __future__ import annotations

import itertools
import json
import random
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "problems" / "inertia_bound_order11" / "result.json"
FAILS: list[str] = []
RNG = random.Random(20261225)


def report(ok: bool, text: str) -> None:
    print(("PASS " if ok else "FAIL ") + text, flush=True)
    if not ok:
        FAILS.append(text)


# ---------------------------------------------------------------- graphs
def decode(s: str) -> list[int]:
    n = ord(s[0]) - 63
    bits = [(ord(ch) - 63) >> k & 1 for ch in s[1:] for k in (5, 4, 3, 2, 1, 0)]
    assert len(s) == 1 + (n * (n - 1) // 2 + 5) // 6, s
    adj, p = [0] * n, 0
    for j in range(1, n):
        for i in range(j):
            if bits[p]:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
            p += 1
    assert not any(bits[p:]), s
    return adj


def from_edges(n: int, es) -> list[int]:
    adj = [0] * n
    for i, j in es:
        assert i != j and not adj[i] >> j & 1
        adj[i] |= 1 << j
        adj[j] |= 1 << i
    return adj


def edge_list(adj: list[int]) -> list[tuple[int, int]]:
    """i < j, ordered by j then i: the order of the weight lists of result.json."""
    return [(i, j) for j in range(len(adj)) for i in range(j) if adj[i] >> j & 1]


def toggled(adj: list[int], i: int, j: int) -> list[int]:
    new = list(adj)
    new[i] ^= 1 << j
    new[j] ^= 1 << i
    return new


def complement(adj: list[int]) -> list[int]:
    n = len(adj)
    full = (1 << n) - 1
    return [full & ~adj[v] & ~(1 << v) for v in range(n)]


def _alpha(adj, mask, memo):
    if mask == 0:
        return 0
    r = memo.get(mask)
    if r is None:
        v = (mask & -mask).bit_length() - 1
        rest = mask & (mask - 1)
        r = max(_alpha(adj, rest, memo), 1 + _alpha(adj, rest & ~adj[v], memo))
        memo[mask] = r
    return r


def alpha(adj: list[int], mask: int | None = None) -> int:
    return _alpha(adj, (1 << len(adj)) - 1 if mask is None else mask, {})


def independent(adj: list[int], mask: int) -> bool:
    m = mask
    while m:
        v = (m & -m).bit_length() - 1
        if adj[v] & mask:
            return False
        m &= m - 1
    return True


def alpha_bf(adj: list[int]) -> int:
    """The definition: the largest independent subset over all subsets."""
    return max(bin(m).count("1") for m in range(1 << len(adj)) if independent(adj, m))


def critical_edges(adj: list[int]) -> list[tuple[int, int]]:
    a = alpha(adj)
    return [(i, j) for i, j in edge_list(adj) if alpha(toggled(adj, i, j)) > a]


def is_critical(adj: list[int]) -> bool:
    a = alpha(adj)
    return all(alpha(toggled(adj, i, j)) > a for i, j in edge_list(adj))


def components(adj: list[int]) -> list[list[int]]:
    n, seen, out = len(adj), 0, []
    for s in range(n):
        if seen >> s & 1:
            continue
        comp, frontier = 1 << s, 1 << s
        while frontier:
            v = (frontier & -frontier).bit_length() - 1
            frontier &= frontier - 1
            new = adj[v] & ~comp
            comp |= new
            frontier |= new
        seen |= comp
        out.append([v for v in range(n) if comp >> v & 1])
    return out


def induced(adj: list[int], vs: list[int]) -> list[int]:
    return [sum(1 << b for b, u in enumerate(vs) if adj[v] >> u & 1) for v in vs]


def invariant(adj: list[int]):
    deg = [bin(x).count("1") for x in adj]
    return tuple(sorted((deg[v], tuple(sorted(deg[u] for u in range(len(adj)) if adj[v] >> u & 1))) for v in range(len(adj))))


def iso(A: list[int], B: list[int]) -> list[int] | None:
    """A map p with p[v in A] = vertex of B that is an isomorphism, or None. Plain backtracking."""
    n = len(A)
    if n != len(B):
        return None
    dA = [bin(x).count("1") for x in A]
    dB = [bin(x).count("1") for x in B]
    iA = [(dA[v], tuple(sorted(dA[u] for u in range(n) if A[v] >> u & 1))) for v in range(n)]
    iB = [(dB[v], tuple(sorted(dB[u] for u in range(n) if B[v] >> u & 1))) for v in range(n)]
    if sorted(iA) != sorted(iB):
        return None
    order: list[int] = []
    left = set(range(n))
    while left:
        v = max(left, key=lambda x: (sum(1 for u in order if A[x] >> u & 1), dA[x]))
        order.append(v)
        left.remove(v)
    p = [-1] * n
    used = 0

    def rec(k: int) -> bool:
        nonlocal used
        if k == n:
            return True
        v = order[k]
        for w in range(n):
            if used >> w & 1 or iB[w] != iA[v]:
                continue
            if all((A[v] >> u & 1) == (B[w] >> p[u] & 1) for u in order[:k]):
                p[v] = w
                used |= 1 << w
                if rec(k + 1):
                    return True
                used &= ~(1 << w)
                p[v] = -1
        return False

    return p if rec(0) else None


# ---------------------------------------------------------------- exact inertia, two ways
def inertia(M) -> tuple[int, int, int]:
    """(n+, n0, n-) of a real symmetric rational matrix by congruence (Sylvester's law)."""
    n = len(M)
    A = [[Fraction(x) for x in row] for row in M]
    assert all(A[i][j] == A[j][i] for i in range(n) for j in range(n))
    idx = list(range(n))
    pos = neg = zero = 0
    while idx:
        p = next((i for i in idx if A[i][i] != 0), None)
        if p is None:
            pair = next(((i, j) for i in idx for j in idx if i < j and A[i][j] != 0), None)
            if pair is None:
                zero += len(idx)
                break
            i, j = pair
            c = A[i][j]  # row_i += c row_j, col_i += c col_j: a congruence; new A[i][i] = 2 c^2
            for k in idx:
                A[i][k] += c * A[j][k]
            for k in idx:
                A[k][i] += c * A[k][j]
            p = i
        d = A[p][p]
        pos += d > 0
        neg += d < 0
        idx.remove(p)
        for i in idx:
            f = A[i][p] / d
            if f:
                for k in idx:
                    A[i][k] -= f * A[p][k]
    return pos, zero, neg


def charpoly(M) -> list[int]:
    """Coefficients [1, c1, ..., cn] of det(xI - M), Berkowitz (no division)."""
    n, poly = len(M), [1]
    for r in range(1, n + 1):
        a = M[r - 1][r - 1]
        col = [M[i][r - 1] for i in range(r - 1)]
        row = [M[r - 1][i] for i in range(r - 1)]
        t, vec = [1, -a], col
        for _ in range(r - 1):
            t.append(-sum(x * y for x, y in zip(row, vec)))
            vec = [sum(M[i][j] * vec[j] for j in range(r - 1)) for i in range(r - 1)]
        poly = [sum(t[i - j] * poly[j] for j in range(len(poly)) if 0 <= i - j < len(t)) for i in range(r + 1)]
    return poly


def nn_descartes(M) -> int:
    """Eigenvalues >= 0 of a symmetric integer matrix: all roots are real, so the number of
    positive roots is the number of sign changes of the coefficients (Descartes, exact here)."""
    c = charpoly(M)
    zeros = 0
    while c[-1 - zeros] == 0:
        zeros += 1
    s = [x > 0 for x in c if x]
    return zeros + sum(x != y for x, y in zip(s, s[1:]))


def nn(M) -> int:
    pos, zero, _ = inertia(M)
    return pos + zero


def matrix(adj: list[int], w: list[int]) -> list[list[int]]:
    n, es = len(adj), edge_list(adj)
    assert len(es) == len(w) and all(type(x) is int for x in w)
    M = [[0] * n for _ in range(n)]
    for (i, j), x in zip(es, w):
        M[i][j] = M[j][i] = x
    return M


def det_frac(M) -> Fraction:
    n = len(M)
    A = [[Fraction(x) for x in row] for row in M]
    d = Fraction(1)
    for c in range(n):
        p = next((r for r in range(c, n) if A[r][c] != 0), None)
        if p is None:
            return Fraction(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            d = -d
        d *= A[c][c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            if f:
                for k in range(c, n):
                    A[r][k] -= f * A[c][k]
    return d


class GQ:
    """Gaussian rational."""

    __slots__ = ("re", "im")

    def __init__(self, re=0, im=0):
        self.re, self.im = Fraction(re), Fraction(im)

    def __add__(self, o):
        return GQ(self.re + o.re, self.im + o.im)

    def __sub__(self, o):
        return GQ(self.re - o.re, self.im - o.im)

    def __mul__(self, o):
        return GQ(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)

    def conj(self):
        return GQ(self.re, -self.im)

    def scale(self, f):
        return GQ(self.re * f, self.im * f)

    def zero(self):
        return self.re == 0 and self.im == 0


def inertia_hermitian(A) -> tuple[int, int, int]:
    """Inertia of a Hermitian matrix over Q(i) by Hermitian congruence E A E*."""
    n = len(A)
    A = [list(row) for row in A]
    assert all((A[i][j] - A[j][i].conj()).zero() for i in range(n) for j in range(n))
    idx = list(range(n))
    pos = neg = zero = 0
    while idx:
        p = next((i for i in idx if not A[i][i].zero()), None)
        if p is None:
            pair = next(((i, j) for i in idx for j in idx if i < j and not A[i][j].zero()), None)
            if pair is None:
                zero += len(idx)
                break
            i, j = pair
            c = A[i][j]  # row_i += c row_j, col_i += conj(c) col_j; new A[i][i] = 2 |c|^2
            for k in idx:
                A[i][k] = A[i][k] + c * A[j][k]
            for k in idx:
                A[k][i] = A[k][i] + c.conj() * A[k][j]
            p = i
        d = A[p][p]
        assert d.im == 0
        pos += d.re > 0
        neg += d.re < 0
        idx.remove(p)
        for i in idx:
            f = A[i][p].scale(1 / d.re)
            if not f.zero():
                for k in idx:
                    A[i][k] = A[i][k] - f * A[p][k]
    return pos, zero, neg


# ---------------------------------------------------------------- Lemma 3.1, straight from its statement
def induced_odd_cycles(adj: list[int], kmax: int):
    """Induced cycles of length 2k + 1, 1 <= k <= kmax, each once, as a tuple in cyclic order."""
    n = len(adj)
    for v0 in range(n):
        allowed = ((1 << n) - 1) & ~((1 << (v0 + 1)) - 1)
        stack = [((v0, p1), 0) for p1 in range(v0 + 1, n) if adj[v0] >> p1 & 1]
        while stack:
            path, _ = stack.pop()
            last = path[-1]
            inner = sum(1 << u for u in path[1:-1])
            cand = adj[last] & allowed & ~sum(1 << u for u in path)
            while cand:
                w = (cand & -cand).bit_length() - 1
                cand &= cand - 1
                if adj[w] & inner:
                    continue
                if adj[w] >> v0 & 1:
                    L = len(path) + 1
                    if L % 2 == 1 and path[1] < w:
                        yield path + (w,)
                elif len(path) + 1 < 2 * kmax + 1:
                    stack.append((path + (w,), 0))


def hypotheses_hold(adj, Z, pairs, a, nonzero) -> bool:
    """The four conditions of Lemma 3.1 (plus: Z is an induced odd cycle, l_i s_i are edges)."""
    m = len(Z)
    if m % 2 == 0 or m < 3:
        return False
    k, t = (m - 1) // 2, len(pairs)
    vs = list(Z) + [x for pr in pairs for x in pr]
    if len(set(vs)) != len(vs):
        return False
    for x in range(m):
        for y in range(x + 1, m):
            cyc = (y - x) in (1, m - 1)
            if bool(adj[Z[x]] >> Z[y] & 1) != cyc:
                return False
    for i, (l, s) in enumerate(pairs):
        if not adj[l] >> s & 1:
            return False
        S_i = set(Z) | {x for pr in pairs[i:] for x in pr}
        if {u for u in S_i if adj[l] >> u & 1} != {s}:
            return False
    if k + t != a:
        return False
    cyc_edges = [(Z[x], Z[(x + 1) % m]) for x in range(m)]
    return all(nonzero(i, j) for i, j in cyc_edges) and all(nonzero(l, s) for l, s in pairs)


def find_pairs(adj, Z, t, nonzero):
    """Some pairs (l_1, s_1), ..., (l_t, s_t) as in Lemma 3.1 for the cycle Z, or None."""
    n = len(adj)

    def rec(cur: int, need: int):
        if need == 0:
            return []
        for l in range(n):
            if cur >> l & 1:
                continue
            for s in range(n):
                if s == l or cur >> s & 1 or not adj[l] >> s & 1 or not nonzero(l, s):
                    continue
                if adj[l] & (cur | 1 << s) != 1 << s:
                    continue
                more = rec(cur | 1 << l | 1 << s, need - 1)
                if more is not None:
                    return more + [(l, s)]
        return None

    got = rec(sum(1 << v for v in Z), t)
    return None if got is None else got


def cycle_product(M, Z):
    p = 1
    for x in range(len(Z)):
        p *= M[Z[x]][Z[(x + 1) % len(Z)]]
    return p


def lemma31_on_matrix(adj, M, a) -> tuple[int, int]:
    """For a matrix with nn(M) = alpha = a: every cycle in a position of Lemma 3.1 must have the
    sign (-1)^(k+1). Returns (cycles tested, cycles violating)."""
    nz = lambda i, j: M[i][j] != 0
    tested = wrong = 0
    for Z in induced_odd_cycles(adj, a):
        k = (len(Z) - 1) // 2
        if any(M[Z[x]][Z[(x + 1) % len(Z)]] == 0 for x in range(len(Z))):
            continue
        pairs = find_pairs(adj, Z, a - k, nz)
        if pairs is None:
            continue
        assert hypotheses_hold(adj, Z, pairs, a, nz)
        tested += 1
        P = cycle_product(M, Z)
        if (P > 0) != ((k + 1) % 2 == 0):
            wrong += 1
    return tested, wrong


# ---------------------------------------------------------------- the graphs of PROOF.md
def groetzsch(copies_of_z: int = 1) -> list[int]:
    """u_i = i, v_i = 5 + i, z = 10 (and 11, 12, ... for further copies of z: Corollary 4.3)."""
    es = []
    for i in range(5):
        es.append((i, (i + 1) % 5))
        es.append((5 + i, (i - 1) % 5))
        es.append((5 + i, (i + 1) % 5))
        for c in range(copies_of_z):
            es.append((5 + i, 10 + c))
    return from_edges(10 + copies_of_z, es)


B_TEXT = "05 06 08 09  13 14 16 19 1-10  24 27 28  34 36 38 3-10  49  57 59 5-10  68 6-10  7-10"


def graph_B() -> list[int]:
    es = []
    for tok in B_TEXT.split():
        if "-" in tok:
            x, y = tok.split("-")
            es.append((int(x), int(y)))
        else:
            es.append((int(tok[0]), int(tok[1])))
    return from_edges(11, es)


TABLE = [  # PROOF.md lines 164-167: Z, pairs, S, expected sign of the product
    ((0, 5, 7, 2, 8), [(1, 3)], {0, 1, 2, 3, 5, 7, 8}, -1),
    ((0, 8, 2, 4, 9), [(10, 1)], {0, 1, 2, 4, 8, 9, 10}, -1),
    ((2, 4, 9, 5, 7), [(6, 0)], {0, 2, 4, 5, 6, 7, 9}, -1),
    ((0, 5, 9), [(2, 4), (3, 1)], {0, 1, 2, 3, 4, 5, 9}, +1),
]


def load():
    return json.loads(RECORD.read_text(encoding="utf-8"))


def all_graphs(scratch: Path, n: int) -> list[list[int]]:
    return [decode(line.strip()) for line in (scratch / "out" / f"all_{n}.g6").read_text().split()]


# ---------------------------------------------------------------- sections
def s1(scratch: Path) -> None:
    print("== s1: the graphs of sections 4 and 5, alpha, critical edges")
    data = load()
    H = groetzsch()
    G = complement(H)
    report(len(edge_list(H)) == 20 and len(edge_list(G)) == 35, "Groetzsch graph has 20 edges, its complement 35 (lines 101-103)")
    tri = any(H[i] & H[j] for i, j in edge_list(H))
    report(not tri, "Groetzsch graph has no triangle")
    names = [e["g6"] for e in data["not_attained"]]
    report(decode(names[0]) == G, f"record graph {names[0]} is the complement with u_i = i, v_i = 5 + i, z = 10 (line 103)")
    B = graph_B()
    C = toggled(B, 3, 7)
    report(len(edge_list(B)) == 23 and decode("JA]E`IqrAm?") == B, "edge list of line 149 has 23 edges and is JA]E`IqrAm?")
    report(decode("JA]E`iqrAm?") == C and len(edge_list(C)) == 24, "B + 37 is JA]E`iqrAm? (line 151)")
    report(iso(C, decode("JsOgyOdCzb_")) is not None, "C is isomorphic to JsOgyOdCzb_ (line 152)")
    report(names == ["JUYq|^VZ~o?", "JA]E`IqrAm?", "JA]E`iqrAm?"], "not_attained lists exactly these three codes")
    for name, g, a in (("Groetzsch complement", G, 2), ("B", B, 3), ("C", C, 3)):
        report(alpha_bf(g) == a == alpha(g), f"alpha({name}) = {a}, by all 2048 subsets")
    report(len(critical_edges(G)) == 35 and len(critical_edges(B)) == 23, "all edges of the Groetzsch complement and of B are critical")
    non = sorted(set(edge_list(C)) - set(critical_edges(C)))
    report(non == [(3, 4), (3, 7), (3, 8)], f"non-critical edges of C are 34, 37, 38 (line 153): {non}")
    used = [(0, 5), (0, 6), (0, 8), (0, 9), (1, 3), (1, 10), (2, 4), (2, 7), (2, 8), (4, 9), (5, 7), (5, 9)]
    report(all(e in critical_edges(B) and e in critical_edges(C) for e in used), "the 12 edges of line 159 are critical in B and in C")
    none = [e for e in data["critical"] if e["w"] is None]
    report(len(none) == 2 and iso(decode(none[0]["g6"]), B) is not None and iso(decode(none[1]["g6"]), G) is not None,
           "the two critical entries without a matrix are B and the Groetzsch complement up to isomorphism")
    # brute force alpha against the recursion on small graphs
    ok = all(alpha_bf(g) == alpha(g) for n in range(1, 8) for g in all_graphs(scratch, n))
    report(ok, "alpha by recursion = alpha by all subsets on all 1252 graphs of order <= 7")


def s2(scratch: Path) -> None:
    print("== s2: Facts A, B, C on random integer weight matrices; the two inertia routines")
    trials = bad = 0
    for _ in range(4000):
        n = RNG.randint(1, 8)
        adj = from_edges(n, [(i, j) for j in range(n) for i in range(j) if RNG.random() < RNG.choice((0.2, 0.5, 0.8))])
        w = [RNG.randint(-3, 3) for _ in edge_list(adj)]
        M = matrix(adj, w)
        pos, zero, neg = inertia(M)
        if pos + zero != nn_descartes(M) or pos + zero + neg != n:
            bad += 1
        a = alpha(adj)
        if not (a <= pos + zero and a <= zero + neg and a <= zero + min(pos, neg)):   # Fact A, line 24
            bad += 1
        S = [v for v in range(n) if RNG.random() < 0.6]
        if S:
            sub = [[M[i][j] for j in S] for i in S]
            if nn(sub) > pos + zero:   # Fact C
                bad += 1
        # Fact B: some of W, -W has nn = alpha iff alpha = n0 + min(n+, n-)
        if (a == zero + min(pos, neg)) != (a == pos + zero or a == neg + zero):
            bad += 1
        trials += 1
    report(bad == 0, f"Facts A, B, C and congruence = Descartes on {trials} random integer weight matrices (orders 1..8)")


def record_by_order(data):
    by: dict[int, list] = {}
    for e in data["critical"]:
        adj = decode(e["g6"])
        by.setdefault(len(adj), []).append((adj, e))
    return by


def s3(scratch: Path) -> None:
    print("== s3: Lemmas 2.1 to 2.4 and Theorem 6.1 end to end on small graphs")
    data = load()
    by = record_by_order(data)
    index: dict = {}
    for n, items in by.items():
        for adj, e in items:
            index.setdefault((n, invariant(adj)), []).append((adj, e))
    done = bad = 0
    t0 = time.time()
    for n in range(1, 9):
        graphs = all_graphs(scratch, n)
        if n == 8:
            graphs = RNG.sample(graphs, 1500)
        for G in graphs:
            a = alpha(G)
            Gp = list(G)
            order = edge_list(G)
            RNG.shuffle(order)
            changed = True
            while changed:                      # Lemma 2.3: delete non-critical edges one at a time
                changed = False
                for i, j in order:
                    if Gp[i] >> j & 1 and alpha(toggled(Gp, i, j)) == alpha(Gp):
                        Gp = toggled(Gp, i, j)
                        changed = True
            if alpha(Gp) != a or not is_critical(Gp):
                bad += 1
                continue
            W = [[0] * n for _ in range(n)]
            for comp in components(Gp):
                K = induced(Gp, comp)
                if not is_critical(K):          # Lemma 2.3, second sentence
                    bad += 1
                hit = None
                for adj, e in index.get((len(K), invariant(K)), []):
                    p = iso(K, adj)
                    if p is not None:
                        hit = (adj, e, p)
                        break
                if hit is None:                 # Theorem 6.1: the component must be in the record
                    bad += 1
                    continue
                adj, e, p = hit
                Mrec = matrix(adj, e["w"])
                for x in range(len(K)):
                    for y in range(len(K)):
                        W[comp[x]][comp[y]] = Mrec[p[x]][p[y]]
            # W is a weight matrix of G (Lemma 2.1) with nn(W) = alpha(G) (Lemma 2.2)
            if any(W[i][j] and not G[i] >> j & 1 for i in range(n) for j in range(n)) or any(W[i][i] for i in range(n)):
                bad += 1
            pos, zero, neg = inertia(W)
            if pos + zero != a or a != zero + min(pos, neg):
                bad += 1
            done += 1
    report(bad == 0, f"reduction of sections 2 and 6 builds a matrix with nn(W) = alpha = n0 + min(n+, n-) for {done} graphs "
                     f"(all of order <= 7, 1500 random of order 8) [{time.time() - t0:.0f} s]")
    # Lemma 2.4 on the record: critical edges have nonzero weight; zeroing one raises nn above alpha
    checked = bad = 0
    for e in data["critical"] + data["one_edge_more"]:
        if e["w"] is None:
            continue
        adj = decode(e["g6"])
        if len(adj) > 9 and RNG.random() > 0.08:
            continue
        M = matrix(adj, e["w"])
        a = alpha(adj)
        for i, j in critical_edges(adj):
            if M[i][j] == 0:
                bad += 1
            M2 = [row[:] for row in M]
            M2[i][j] = M2[j][i] = 0
            if nn(M2) <= a:
                bad += 1
            checked += 1
    report(bad == 0, f"Lemma 2.4: {checked} critical edges in recorded matrices have nonzero weight, and weight 0 there gives nn > alpha")


def s4(scratch: Path) -> None:
    print("== s4: Lemma 3.1")
    # (a) the determinant formula of line 79, with det W[V(Z)] = 2P, on configurations found in small graphs
    count = bad = 0
    for n in range(3, 8):
        graphs = all_graphs(scratch, n)
        if n == 7:
            graphs = RNG.sample(graphs, 300)
        for adj in graphs:
            w = [RNG.choice((-3, -2, -1, 1, 2, 3)) for _ in edge_list(adj)]
            M = matrix(adj, w)
            for Z in induced_odd_cycles(adj, 3):
                k = (len(Z) - 1) // 2
                for t in range(0, (n - len(Z)) // 2 + 1):
                    pairs = find_pairs(adj, Z, t, lambda i, j: True)
                    if pairs is None:
                        break
                    S = [x for pr in pairs for x in pr] + list(Z)
                    lhs = det_frac([[M[i][j] for j in S] for i in S])
                    rhs = (-1) ** t * 2 * cycle_product(M, Z)
                    for l, s in pairs:
                        rhs *= M[l][s] ** 2
                    # also alpha(G[S]) >= k + t (line 90)
                    if lhs != rhs or alpha(adj, sum(1 << v for v in S)) < k + t:
                        bad += 1
                    count += 1
    report(bad == 0, f"det W[S] = (-1)^t w_1^2...w_t^2 * 2P and alpha(G[S]) >= k + t on {count} configurations (orders 3..7, t = 0..2)")
    # (b) the lemma itself, without the record: all +-1 matrices up to switching (orders <= 6), random weights
    tested = wrong = mats = 0
    t0 = time.time()
    for n in range(3, 8):
        graphs = all_graphs(scratch, n)
        if n == 7:
            graphs = RNG.sample(graphs, 250)
        for adj in graphs:
            es = edge_list(adj)
            a = alpha(adj)
            if not es or next(induced_odd_cycles(adj, a), None) is None:
                continue
            # spanning forest: its edges get +1 (switching by a diagonal +-1 matrix keeps inertia and cycle products)
            root = list(range(n))

            def find(x):
                while root[x] != x:
                    x = root[x]
                return x

            free = []
            for idx, (i, j) in enumerate(es):
                ri, rj = find(i), find(j)
                if ri != rj:
                    root[ri] = rj
                else:
                    free.append(idx)
            patterns: list[list[int]] = []
            if n <= 6:
                for signs in itertools.product((1, -1), repeat=len(free)):
                    w = [1] * len(es)
                    for idx, sg in zip(free, signs):
                        w[idx] = sg
                    patterns.append(w)
            for _ in range(60):
                patterns.append([RNG.choice((-3, -2, -1, 1, 2, 3)) for _ in es])
            for _ in range(60):
                patterns.append([RNG.choice((-2, -1, 0, 1, 2)) for _ in es])
            for w in patterns:
                M = matrix(adj, w)
                if nn_descartes(M) != a:
                    continue
                mats += 1
                x, y = lemma31_on_matrix(adj, M, a)
                tested += x
                wrong += y
    report(wrong == 0 and tested > 0, f"Lemma 3.1 on {mats} matrices with nn(W) = alpha found by this script (orders 3..7): "
                                      f"{tested} cycles in position, {wrong} with the wrong sign [{time.time() - t0:.0f} s]")
    # (c) the lemma on the recorded matrices
    data = load()
    tested = wrong = mats = 0
    t0 = time.time()
    for e in data["critical"] + data["one_edge_more"]:
        if e["w"] is None:
            continue
        adj = decode(e["g6"])
        M = matrix(adj, e["w"])
        x, y = lemma31_on_matrix(adj, M, alpha(adj))
        tested += x
        wrong += y
        mats += 1
    report(wrong == 0 and tested > 0, f"Lemma 3.1 on the {mats} recorded real matrices: {tested} cycles in position, {wrong} with the wrong sign "
                                      f"[{time.time() - t0:.0f} s]")
    # (d) the hypothesis 'real' is needed: the Hermitian matrices of the record violate the conclusion somewhere or not at all
    # (nothing to assert; PROOF.md lines 224-227 only remark on it)


def symbolic_minor(adj, S):
    import sympy

    sym = {e: sympy.Symbol(f"w_{e[0]}_{e[1]}") for e in edge_list(adj)}
    M = sympy.Matrix(len(S), len(S), lambda r, c: sym[(min(S[r], S[c]), max(S[r], S[c]))] if adj[S[r]] >> S[c] & 1 else 0)
    return sympy.expand(M.det(method="berkowitz")), sym


def s5(scratch: Path) -> None:
    print("== s5: section 4 (Theorem 4.1, Corollaries 4.2 and 4.3)")
    import sympy

    for copies in range(1, 7):
        H = groetzsch(copies)
        n = len(H)
        G = complement(H)
        tri = any(H[i] & H[j] for i, j in edge_list(H))
        common = all(H[i] & H[j] for i in range(n) for j in range(i) if not H[i] >> j & 1)
        ind = induced(H, list(range(11))) == groetzsch()
        conn = len(components(G)) == 1
        a = alpha(G)
        crit = is_critical(G)
        ok = (not tri) and common and ind and conn and a == 2 and crit
        # (a) and (b) of the proof, with all weights nonzero
        nz = lambda i, j: True
        ok_a = hypotheses_hold(G, (0, 2, 4, 1, 3), [], a, nz)
        ok_b = all(hypotheses_hold(G, (10, (i - 1) % 5, (i + 1) % 5), [(5 + i, i)], a, nz) for i in range(5))
        use: dict = {}
        for i in range(5):
            Z = (10, (i - 1) % 5, (i + 1) % 5)
            for x in range(3):
                e = tuple(sorted((Z[x], Z[(x + 1) % 3])))
                use[e] = use.get(e, 0) + 1
        penta = [tuple(sorted(((0, 2, 4, 1, 3)[x], (0, 2, 4, 1, 3)[(x + 1) % 5]))) for x in range(5)]
        for e in penta:
            use[e] = use.get(e, 0) + 1
        even = all(v % 2 == 0 for v in use.values())
        report(ok and ok_a and ok_b and even,
               f"order {n}: H* triangle-free, common neighbours, induced Groetzsch, complement connected, alpha = 2, all "
               f"{len(edge_list(G))} edges critical; (a), (b) meet Lemma 3.1; every edge used an even number of times")
    G = complement(groetzsch())
    # the six minors as polynomials
    d, sym = symbolic_minor(G, [0, 1, 2, 3, 4])
    P = sympy.Mul(*[sym[tuple(sorted(e))] for e in ((0, 2), (2, 4), (4, 1), (1, 3), (3, 0))])
    okm = sympy.expand(d - 2 * P) == 0
    for i in range(5):
        S = [5 + i, i, 10, (i - 1) % 5, (i + 1) % 5]
        d, sym = symbolic_minor(G, S)
        T = sym[tuple(sorted((10, (i - 1) % 5)))] * sym[tuple(sorted(((i - 1) % 5, (i + 1) % 5)))] * sym[tuple(sorted(((i + 1) % 5, 10)))]
        okm = okm and sympy.expand(d + 2 * sym[tuple(sorted((5 + i, i)))] ** 2 * T) == 0
    report(okm, "Groetzsch complement: det W[u_0..u_4] = 2P and det W[v_i, u_i, z, u_(i-1), u_(i+1)] = -2 w(v_i u_i)^2 * triangle product (sympy)")
    # non-adjacent pairs of line 132-135
    H = groetzsch()
    cases = set()
    for i in range(5):
        cases |= {frozenset((i, (i + 2) % 5)), frozenset((i, 5 + i)), frozenset((i, 5 + (i + 2) % 5)), frozenset((i, 5 + (i - 2) % 5)), frozenset((i, 10))}
        cases |= {frozenset((5 + i, 5 + j)) for j in range(5) if j != i}
    nonadj = {frozenset((i, j)) for i in range(11) for j in range(i) if not H[i] >> j & 1}
    wit = all(
        H[i] >> ((i + 1) % 5) & 1 and H[(i + 2) % 5] >> ((i + 1) % 5) & 1 and H[5 + i] >> ((i + 1) % 5) & 1
        and H[5 + (i + 2) % 5] >> ((i + 1) % 5) & 1 and H[i] >> ((i - 1) % 5) & 1 and H[5 + (i - 2) % 5] >> ((i - 1) % 5) & 1
        and H[i] >> (5 + (i + 1) % 5) & 1 and H[10] >> (5 + (i + 1) % 5) & 1 for i in range(5))
    report(cases == nonadj and len(nonadj) == 35 and wit, "Corollary 4.2: the listed pairs are all 35 non-adjacent pairs and the named common neighbours are right")


def s6(scratch: Path) -> None:
    print("== s6: section 5 (Theorem 5.1)")
    import sympy

    data = load()
    B = graph_B()
    C = toggled(B, 3, 7)
    for name, g in (("B", B), ("C", C)):
        crit = set(critical_edges(g))
        nz = lambda i, j: (min(i, j), max(i, j)) in crit      # only critical edges are known to be nonzero
        ok = True
        use: dict = {}
        sign = 1
        for Z, pairs, S, sg in TABLE:
            k = (len(Z) - 1) // 2
            ok = ok and hypotheses_hold(g, Z, pairs, 3, nz) and set(Z) | {x for pr in pairs for x in pr} == S and sg == (-1) ** (k + 1)
            for x in range(len(Z)):
                e = tuple(sorted((Z[x], Z[(x + 1) % len(Z)])))
                use[e] = use.get(e, 0) + 1
            sign *= sg
            # the minor as a polynomial: one monomial, as the lemma says
            order = [x for pr in pairs for x in pr] + list(Z)
            d, sym = symbolic_minor(g, order)
            want = (-1) ** len(pairs) * 2
            for x in range(len(Z)):
                want *= sym[tuple(sorted((Z[x], Z[(x + 1) % len(Z)])))]
            for l, s in pairs:
                want *= sym[tuple(sorted((l, s)))] ** 2
            ok = ok and sympy.expand(d - want) == 0
            ok = ok and alpha(g, sum(1 << v for v in S)) == 3
        nine = sorted(use) == [(0, 5), (0, 8), (0, 9), (2, 4), (2, 7), (2, 8), (4, 9), (5, 7), (5, 9)]
        report(ok and nine and all(v == 2 for v in use.values()) and sign == -1,
               f"{name}: the four rows of the table meet Lemma 3.1 using critical edges only; minors are the predicted monomials (sympy); "
               "each of the nine edges is in exactly two cycles; signs multiply to -1")
    sets = [sorted(S) for _, _, S, _ in TABLE]
    report(data["not_attained"][1]["sets"] == sets and data["not_attained"][2]["sets"] == sets, "the recorded vertex sets for B and C are those of the table")
    # no +-1 matrix (up to switching: a spanning tree fixed to +1) has nn = alpha; evidence only
    for name, g in (("B", B), ("C", C)):
        es = edge_list(g)
        root = list(range(11))

        def find(x):
            while root[x] != x:
                x = root[x]
            return x

        free = []
        for idx, (i, j) in enumerate(es):
            ri, rj = find(i), find(j)
            if ri != rj:
                root[ri] = rj
            else:
                free.append(idx)
        least = 99
        for signs in itertools.product((1, -1), repeat=len(free)):
            w = [1] * len(es)
            for idx, sg in zip(free, signs):
                w[idx] = sg
            M = matrix(g, w)
            c = charpoly(M)
            zeros = 0
            while c[-1 - zeros] == 0:
                zeros += 1
            s = [x > 0 for x in c if x]
            pos = sum(x != y for x, y in zip(s, s[1:]))
            least = min(least, zeros + min(pos, 11 - zeros - pos))
        report(least > 3, f"{name}: over all {2 ** len(free)} sign patterns (+-1 weights) the least n0 + min(n+, n-) is {least} > 3 (evidence, not proof)")


def canon_codes(scratch: Path, names: list[str]) -> list[int]:
    out = subprocess.run([str(scratch / "enum"), "canon"], input="\n".join(names) + "\n", capture_output=True, text=True, check=True).stdout
    return [int(line.split()[0]) for line in out.splitlines()]


def s7(scratch: Path) -> None:
    print("== s7: the record: lists against the independent enumeration, and all real matrices")
    data = load()
    by = record_by_order(data)
    want = {1: 1, 2: 1, 3: 1, 4: 1, 5: 2, 6: 2, 7: 5, 8: 10, 9: 31, 10: 113, 11: 573}
    report({n: len(v) for n, v in by.items()} == want, f"record has {want} connected alpha-critical graphs by order")
    by_alpha: dict = {}
    for n in range(1, 12):
        mine = [line.split() for line in (scratch / "out" / f"crit_{n}.txt").read_text().splitlines()]
        rec_names = [e["g6"] for _, e in by[n]]
        a_codes = canon_codes(scratch, [m[0] for m in mine])
        r_codes = canon_codes(scratch, rec_names)
        same = len(set(r_codes)) == len(r_codes) == len(mine) and set(a_codes) == set(r_codes)
        # second comparison, by this script's own isomorphism test
        pool: dict = {}
        for m in mine:
            g = decode(m[0])
            pool.setdefault(invariant(g), []).append(g)
        matched = 0
        for adj, e in by[n]:
            cand = pool.get(invariant(adj), [])
            for idx, g in enumerate(cand):
                if iso(adj, g) is not None:
                    cand.pop(idx)
                    matched += 1
                    break
        same2 = matched == len(mine) == len(by[n])
        report(same and same2, f"order {n}: the {len(by[n])} recorded graphs are exactly the {len(mine)} found by the enumeration "
                               "(canonical codes, and again by backtracking isomorphism)")
        if n == 11:
            for m in mine:
                by_alpha[int(m[1])] = by_alpha.get(int(m[1]), 0) + 1
    report(by_alpha == {1: 1, 2: 56, 3: 432, 4: 83, 5: 1}, f"order 11 by alpha: {dict(sorted(by_alpha.items()))} (RESULT.md: 1, 56, 432, 83, 1)")
    bad = mats = 0
    biggest = 0
    t0 = time.time()
    for n in sorted(by):
        for adj, e in by[n]:
            a = alpha(adj)
            if a != e["alpha"] or len(components(adj)) != 1 or not is_critical(adj):
                bad += 1
            if e["w"] is None:
                continue
            M = matrix(adj, e["w"])
            pos, zero, neg = inertia(M)
            if pos + zero != a or nn_descartes(M) != a or a != zero + min(pos, neg):
                bad += 1
            mats += 1
            biggest = max(biggest, max((abs(x) for x in e["w"]), default=0))
    report(bad == 0 and mats == 738, f"all {mats} recorded matrices of critical graphs: graph connected, alpha-critical, alpha as recorded, "
                                     f"nn(W) = alpha by congruence and by Descartes; largest entry {biggest} [{time.time() - t0:.0f} s]")


def s8(scratch: Path) -> None:
    print("== s8: Theorem 6.2, the graphs above the two critical exceptions")
    data = load()
    G = complement(groetzsch())
    B = graph_B()
    C = toggled(B, 3, 7)
    more = []
    for e in data["one_edge_more"]:
        adj = decode(e["g6"])
        M = matrix(adj, e["w"])
        more.append([adj, invariant(adj), nn(M) == alpha(adj) == nn_descartes(M), False])
    report(all(m[2] for m in more) and len(more) == 29, "the 29 matrices under one_edge_more have nn(W) = alpha (both routines)")

    def above(F, name):
        a = alpha(F)
        n = len(F)
        total = toC = missing = 0
        for i in range(n):
            for j in range(i):
                if F[i] >> j & 1:
                    continue
                X = toggled(F, i, j)
                if alpha(X) != a:
                    continue
                total += 1
                if iso(X, C) is not None:
                    toC += 1
                    continue
                inv = invariant(X)
                for m in more:
                    if m[1] == inv and iso(X, m[0]) is not None:
                        m[3] = True
                        break
                else:
                    missing += 1
        return total, toC, missing

    r1 = above(G, "G")
    used_first = sum(m[3] for m in more)
    r2 = above(B, "B")
    used_second = sum(m[3] for m in more)
    r3 = above(C, "C")
    report(r1[2] == 0 and r1[1] == 0 and r1[0] == 20, f"Groetzsch complement + e: {r1[0]} graphs with alpha 2, all with a recorded matrix ({used_first} classes)")
    report(r2[2] == 0 and r2[1] >= 1, f"B + e: {r2[0]} graphs with alpha 3; {r2[1]} isomorphic to C, the rest with a recorded matrix ({used_second - used_first} further classes)")
    report(r3[2] == 0 and r3[1] == 0, f"C + f: {r3[0]} graphs with alpha 3, all with a recorded matrix; C + f is never C again")
    report(all(m[3] for m in more), f"all 29 entries of one_edge_more are used ({used_second} above the critical two, {sum(m[3] for m in more) - used_second} more above C)")
    # none of the three exceptions is isomorphic to another, and C is not alpha-critical
    report(iso(B, C) is None and not is_critical(C) and is_critical(B) and is_critical(G), "B and G are alpha-critical, C is not")
    # RESULT.md, dead ends: JiGXOmBbHf_ attains although all its alpha-critical spanning subgraphs with alpha 3 are exceptions
    J = decode("JiGXOmBbHf_")
    aJ = alpha(J)
    inrec = any(m[1] == invariant(J) and iso(J, m[0]) is not None for m in more)
    seen, stack, crit_subs = set(), [tuple(J)], []
    while stack:
        g = list(stack.pop())
        dele = [(i, j) for i, j in edge_list(g) if alpha(toggled(g, i, j)) == aJ]
        if not dele:
            crit_subs.append(g)
        for i, j in dele:
            h = tuple(toggled(g, i, j))
            if h not in seen:
                seen.add(h)
                stack.append(h)
    allB = all(iso(g, B) is not None for g in crit_subs)
    report(aJ == 3 and len(edge_list(J)) == 24 and inrec and allB and len(crit_subs) >= 1,
           f"RESULT.md dead end: JiGXOmBbHf_ (24 edges, alpha 3) has a recorded matrix and its {len(crit_subs)} alpha-critical spanning "
           "subgraphs with alpha 3 are all isomorphic to B")


def s9(scratch: Path) -> None:
    print("== s9: Theorem 6.3, the Hermitian matrices")
    data = load()
    names = [e["g6"] for e in data["not_attained"]]
    ok = [e["g6"] for e in data["hermitian"]] == names
    for e in data["hermitian"]:
        adj = decode(e["g6"])
        n, es = len(adj), edge_list(adj)
        ok = ok and len(e["re"]) == len(es) == len(e["im"]) and all(type(x) is int for x in e["re"] + e["im"])
        A = [[GQ() for _ in range(n)] for _ in range(n)]
        R = [[0] * (2 * n) for _ in range(2 * n)]
        for (i, j), x, y in zip(es, e["re"], e["im"]):
            A[i][j], A[j][i] = GQ(x, y), GQ(x, -y)
            # real form [[X, -Y], [Y, X]] with W = X + iY
            R[i][j] = R[j][i] = R[n + i][n + j] = R[n + j][n + i] = x
            R[n + i][j] = R[j][n + i] = y          # Y[i][j] = y
            R[n + j][i] = R[i][n + j] = -y         # Y[j][i] = -y
        pos, zero, neg = inertia_hermitian(A)
        a = alpha(adj)
        p2, z2, n2 = inertia(R)
        ok = ok and pos + zero == a and (p2, z2, n2) == (2 * pos, 2 * zero, 2 * neg) and a == zero + min(pos, neg) and nn_descartes(R) == 2 * a
        nonreal = sum(1 for y in e["im"] if y)
        print(f"     {e['g6']}: inertia (n+, n0, n-) = {(pos, zero, neg)}, alpha = {a}, {nonreal} non-real entries above the diagonal")
    report(ok, "the three Hermitian matrices (Gaussian integers, zero diagonal, zero at non-edges) have nn(W) = alpha, by Hermitian congruence "
               "over Q(i) and by the real form of twice the order")


def in_class(adj, a, m, brute=False, literal=False) -> bool:
    """class(a, m) of PROOF.md section 7, from its definition.

    literal=True reads line 233 as printed: "a + 1 - m <= alpha(P) <= a, and alpha(P) = a if
    m = 0". For m = 0 that asks a + 1 <= alpha(P) <= a, so class(a, 0) is empty and Lemma 7.1 (i)
    is false as printed (first run of this script, 2026-12-25). The intended reading, which is
    what verify.py computes, is alpha(P) = a for m = 0 and a + 1 - m <= alpha(P) <= a for m >= 1."""
    n = len(adj)
    al = alpha_bf(adj) if brute else alpha(adj)
    if literal:
        if not (a + 1 - m <= al <= a) or (m == 0 and al != a):
            return False
    elif not ((a if m == 0 else a + 1 - m) <= al <= a):
        return False
    need = a + 1 - m
    for i, j in edge_list(adj):
        if brute:
            ok = False
            for T in range(1 << n):
                if T >> i & 1 and T >> j & 1 and bin(T).count("1") >= need:
                    spanned = sum(bin(adj[v] & T).count("1") for v in range(n) if T >> v & 1) // 2
                    if spanned == 1:
                        ok = True
                        break
        else:
            rest = ((1 << n) - 1) & ~(adj[i] | adj[j])
            ok = 2 + alpha(adj, rest) >= need
        if not ok:
            return False
    return True


def delete_vertex(adj, v):
    keep = [u for u in range(len(adj)) if u != v]
    return induced(adj, keep)


def s10(scratch: Path) -> None:
    print("== s10: Lemma 7.1 and the generation argument of section 7")
    # the short test of class membership against the brute-force definition
    ok = True
    for n in range(1, 6):
        for adj in all_graphs(scratch, n):
            for a in range(1, n + 2):
                for m in range(0, n + 2):
                    ok = ok and in_class(adj, a, m) == in_class(adj, a, m, brute=True)
    report(ok, "class(a, m): short test = brute-force definition on all graphs of order <= 5, all a, m")
    empty = not any(in_class(adj, a, 0, literal=True) for n in range(1, 7) for adj in all_graphs(scratch, n) for a in range(1, n + 1))
    print(f"NOTE the definition of class(a, 0) as printed in line 233 (a + 1 <= alpha <= a) has no member of order <= 6: {empty}; "
          "the tests below use the intended reading (alpha = a for m = 0)")
    members = bad = iso_vertex_fail = 0
    for n in range(1, 8):
        for adj in all_graphs(scratch, n):
            al = alpha(adj)
            crit = is_critical(adj)
            for a in range(1, n + 1):
                # (i)
                if in_class(adj, a, 0) != (crit and al == a):
                    bad += 1
                for m in range(0, n + 1):
                    if not in_class(adj, a, m):
                        continue
                    members += 1
                    for v in range(n):
                        if n == 1:
                            continue
                        isolated = adj[v] == 0
                        inside = in_class(delete_vertex(adj, v), a, m + 1)
                        if m >= 1 and not inside:          # (ii)
                            bad += 1
                        if m == 0 and not isolated and not inside:   # (iii)
                            bad += 1
                        if m == 0 and isolated and not inside:
                            iso_vertex_fail += 1
    report(bad == 0, f"Lemma 7.1 (i), (ii), (iii) on all graphs of order <= 7: {members} memberships (graph, a, m) tested; "
                     f"(iii) does fail for an isolated vertex in {iso_vertex_fail} cases, so that hypothesis is needed")
    # lines 254-261: the three conditions used by critical_extend.c, against the definition
    pairs = bad = hits = 0
    for m in range(1, 7):
        for P in all_graphs(scratch, m):
            a = alpha(P)
            full = (1 << m) - 1
            Mfam = [T for T in range(1 << m) if bin(T).count("1") == a and independent(P, T)]
            crit_in_P = set(critical_edges(P))
            for N in range(1 << m):
                c1 = all(T & N for T in Mfam)
                c2 = all(any(T & N == 1 << x for T in Mfam) for x in range(m) if N >> x & 1)
                c3 = True
                for x, y in edge_list(P):
                    if (x, y) in crit_in_P:
                        continue
                    ok = False
                    for T in range(1 << m):
                        if T >> x & 1 and T >> y & 1 and bin(T).count("1") == a and not T & N:
                            if sum(bin(P[u] & T).count("1") for u in range(m) if T >> u & 1) == 2:
                                ok = True
                                break
                    c3 = c3 and ok
                G = [P[u] | (N >> u & 1) << m for u in range(m)] + [N]
                target = is_critical(G) and alpha(G) == a
                if (c1 and c2 and c3) != target:
                    bad += 1
                if N and is_critical(G) and alpha(G) != a:      # "alpha(P) = a is necessary when v is not isolated"
                    bad += 1
                hits += target
                pairs += 1
    report(bad == 0, f"lines 254-261: conditions (1), (2), (3) hold iff P + v is alpha-critical with alpha(P + v) = alpha(P), on all {pairs} "
                     f"pairs (P, N) with |P| <= 6 ({hits} of them alpha-critical)")
    # the chain: delete a vertex of largest degree again and again
    bad = chains = 0
    for n in range(2, 12):
        lines = (scratch / "out" / f"crit_{n}.txt").read_text().splitlines()
        for line in lines:
            adj = decode(line.split()[0])
            a = int(line.split()[1])
            reps = 1 if n == 11 else 3
            for _ in range(reps):
                g = adj
                while len(g) > 1:
                    deg = [bin(x).count("1") for x in g]
                    top = max(deg)
                    v = RNG.choice([u for u in range(len(g)) if deg[u] == top])
                    g = delete_vertex(g, v)
                    if not in_class(g, a, n - len(g)):
                        bad += 1
                chains += 1
    report(bad == 0, f"section 7: {chains} chains of largest-degree deletions from the connected alpha-critical graphs of order 2..11 stay in class(a, n - k)")


def s11(scratch: Path) -> None:
    print("== s11: RESULT.md, the three graphs are not induced subgraphs of the Paley graph of order 17")
    squares = {x * x % 17 for x in range(1, 17)}
    P = from_edges(17, [(i, j) for j in range(17) for i in range(j) if (j - i) % 17 in squares])
    report(all(bin(x).count("1") == 8 for x in P) and alpha(P) == 3, "Paley 17 is 8-regular with alpha = 3")

    def embeds(F) -> bool:
        n = len(F)
        img = [-1] * n

        def rec(k, used):
            if k == n:
                return True
            for w in range(17):
                if used >> w & 1:
                    continue
                if k == 0 and w != 0:      # vertex-transitive
                    break
                if all((F[k] >> u & 1) == (P[w] >> img[u] & 1) for u in range(k)):
                    img[k] = w
                    if rec(k + 1, used | 1 << w):
                        return True
            return False

        return rec(0, 0)

    B = graph_B()
    res = [embeds(complement(groetzsch())), embeds(B), embeds(toggled(B, 3, 7))]
    report(res == [False, False, False], f"induced embeddings into Paley 17 (Groetzsch complement, B, C): {res}")
    # sanity of the search: an induced subgraph of Paley 17 on 11 vertices is found
    sub = induced(P, list(range(11)))
    report(embeds(sub), "the embedding search finds an 11-vertex induced subgraph of Paley 17 when there is one")


def s12(scratch: Path) -> None:
    print("== s12: counts quoted in RESULT.md and STATEMENT.md")
    log = (scratch / "enum.log").read_text()
    counts, mtf = {}, {}
    for line in log.splitlines():
        if line.startswith("order "):
            n = int(line.split()[1].rstrip(":"))
            counts[n] = int(line.split("connected alpha-critical: ")[1].split()[0])
            if "connected or not): " in line:
                mtf[n] = int(line.split("connected or not): ")[1].split(";")[0])
    report([counts.get(n) for n in range(1, 12)] == [1, 1, 1, 1, 2, 2, 5, 10, 31, 113, 573], f"connected alpha-critical graphs of order 1..11: {[counts.get(n) for n in range(1, 12)]}")
    report([mtf.get(n) for n in range(3, 11)] == [1, 2, 3, 4, 6, 10, 16, 31], f"alpha-critical with alpha = 2, connected or not, order 3..10: {[mtf.get(n) for n in range(3, 11)]} (RESULT.md line 67)")
    report("DONE" in log and "FAIL" not in log, "the enumeration finished without a failed self-check")
    # Larson's counts as quoted: connected alpha-critical other than complete graphs and odd cycles, orders 6..9: 1, 3, 9, 29
    report([counts[6] - 1, counts[7] - 2, counts[8] - 1, counts[9] - 2] == [1, 3, 9, 29], "minus K_n and odd cycles, orders 6..9: 1, 3, 9, 29 (the arithmetic of RESULT.md line 63-64)")


SECTIONS = {"s1": s1, "s2": s2, "s3": s3, "s4": s4, "s5": s5, "s6": s6, "s7": s7, "s8": s8, "s9": s9, "s10": s10, "s11": s11, "s12": s12}


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    scratch = Path(sys.argv[1])
    for name in sys.argv[2:] or list(SECTIONS):
        SECTIONS[name](scratch)
    print(f"\n{len(FAILS)} failed checks")
    for f in FAILS:
        print("  FAILED:", f)
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
