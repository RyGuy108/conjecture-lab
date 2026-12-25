"""Test the numbered statements of PROOF.md (inertia_bound_order11) on small cases. Not a proof.

    python3 problems/inertia_bound_order11/check_lemmas.py               # every statement below
    python3 problems/inertia_bound_order11/check_lemmas.py --self-test   # plant wrong statements, each must be caught
    python3 problems/inertia_bound_order11/check_lemmas.py --as-printed  # class(a, 0) as PROOF.md once printed it

Both sides of each statement are computed from the definitions of STATEMENT.md and PROOF.md section 1:
alpha by the largest subset that spans no edge, critical edges by deleting the edge, n+, n0, n- of an
integer symmetric (or Gaussian-integer Hermitian) matrix by the signs of its characteristic polynomial
(all roots are real, so Descartes' rule is exact), determinants by expansion over permutations. Nothing
is read from result.json and no code of this folder is imported. Integers only.

Tested, with the number used in PROOF.md:
  Fact A, line 24, Fact C    random integer weight matrices of random graphs of order 1..7, and
                             random Gaussian-integer Hermitian ones of order 1..5
  Fact B                     the same real matrices, W against -W; and over all matrices with entries
                             -1, 0, 1 of all labelled graphs of order <= 4
  Lemma 2.1                  all pairs G' in G of labelled graphs of order <= 4, all such matrices of G'
  Lemma 2.2                  disjoint unions of two graphs of order <= 3, all such matrices
  Lemma 2.3, line 54         all graphs of order <= 6 and a sample of order 7
  Lemma 2.4                  all such matrices of order <= 4; random matrices with zeros on order 5
  Lemma 3.1                  lines 77, 79, 85, 86, 90: random graphs built to meet the hypotheses,
                             2k + 1 + 2t <= 7; lines 91-93 and the statement: graphs of order 3..6 and
                             the 7-cycle, every position found by search, matrices with nn(W) = alpha
                             found here (signs up to switching, random integers with zeros)
  Section 4                  lines 101-103; Theorem 4.1: its hypotheses, every edge critical, steps (a)
                             and (b), the count of line 127, the two minors, for the graphs of
                             Corollary 4.3 with n = 11..14 and for the Groetzsch graph with other vertices
                             doubled; Corollary 4.2 pair by pair; Corollary 4.3 for n = 11..14 and its
                             last sentence on all graphs of order <= 6; random integer matrices of the
                             Groetzsch complement never reach nn(W) = 2 (a sample, not the theorem)
  Section 5                  lines 147-154; the list of line 159; each row and each bullet of lines
                             164-181; lines 183-185; the four minors of B and of C; random integer
                             matrices of B and C never reach nn(W) = 3 (a sample)
  Section 6                  Theorem 6.1 for orders <= 5 only (a matrix with entries -1, 0, 1 is found
                             here); the inequalities of line 211; line 226 (det = 2 Re P)
  Section 7                  Lemma 7.1 (i), (ii), (iii) on all graphs of order <= 6, all a and m; the
                             generation of lines 247-252 for n <= 6 against a test of every graph; the
                             three conditions of lines 254-261 on all (P, N) with |P| <= 5

NOT reached by this script (to be listed in PROOF.md as not checked by program):
  the proofs themselves (a test on cases is not a proof); Theorem 4.1 for H* other than the ones above
  and Corollary 4.3 for n >= 15; that NO real matrix attains the bound for the three graphs (only
  the steps of the proofs and a random sample are tested); Theorem 6.1 for orders 6..10, Theorem 6.2
  and Theorem 6.3, which rest on result.json and are the business of verify.py; the count 573;
  section 7 for orders above 6; the statements about critical_cover.c; section 8.

The definition of class(a, m): alpha(P) = a if m = 0, and a + 1 - m <= alpha(P) <= a if m >= 1. Until 2026-12-25
PROOF.md printed it as "a + 1 - m <= alpha(P) <= a, and alpha(P) = a if m = 0", which for m = 0 has no member;
--as-printed runs section 7 with that reading and shows that Lemma 7.1 (i) then fails.

Written by a helper of account D (the reviewer, claude-fable-5-2) on 2026-12-25; account D read it, corrected one
test and ran it.
"""

from __future__ import annotations

import random
import sys
from collections import Counter
from itertools import product
from math import gcd
from operator import mul

tests: Counter = Counter()
failures: Counter = Counter()
PLANT: set[str] = set()   # wrong statements switched on by --self-test
QUIET = False


def test(ok: bool, name: str, *what: object) -> None:
    tests[name] += 1
    if not ok:
        failures[name] += 1
        if failures[name] < 3 and not QUIET:
            print("FAIL", name, *what)


# ---------------------------------------------------------------- graphs: a tuple of neighbour bitmasks
def bits(mask: int):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask ^= low


def graph(n: int, pairs) -> tuple[int, ...]:
    g = [0] * n
    for x, y in pairs:
        g[x] |= 1 << y
        g[y] |= 1 << x
    return tuple(g)


def edges(g) -> list[tuple[int, int]]:
    return [(x, y) for x in range(len(g)) for y in bits(g[x] >> (x + 1) << (x + 1))]


def flip(g, x: int, y: int) -> tuple[int, ...]:
    h = list(g)
    h[x] ^= 1 << y
    h[y] ^= 1 << x
    return tuple(h)


def sub(g, vs) -> tuple[int, ...]:
    return tuple(sum(1 << b for b, u in enumerate(vs) if g[v] >> u & 1) for v in vs)


def co(g) -> tuple[int, ...]:
    full = (1 << len(g)) - 1
    return tuple(full & ~g[v] & ~(1 << v) for v in range(len(g)))


def plus_vertex(g, N: int) -> tuple[int, ...]:
    n = len(g)
    return tuple(g[u] | (N >> u & 1) << n for u in range(n)) + (N,)


def parts(g) -> list[list[int]]:
    left, out = (1 << len(g)) - 1, []
    while left:
        comp = left & -left
        while True:
            more = comp
            for v in bits(comp):
                more |= g[v]
            if more == comp:
                break
            comp = more
        out.append(list(bits(comp)))
        left &= ~comp
    return out


_profiles: dict = {}


def profile(g) -> tuple[int, dict]:
    """(alpha, span): alpha is the size of a largest vertex set spanning no edge; span[xy] is the size of a
    largest vertex set spanning the edge xy and no other. A set is independent in G - xy exactly when it
    spans no edge of G or only xy, so alpha(G - xy) = max(alpha, span[xy])."""
    got = _profiles.get(g)
    if got is None:
        count = [0] * (1 << len(g))
        a, span = 0, {}
        for T in range(1, 1 << len(g)):
            low = T & -T
            c = count[T ^ low] + (g[low.bit_length() - 1] & T).bit_count()
            count[T] = c
            if c == 0:
                a = max(a, T.bit_count())
            elif c == 1:
                x = next(u for u in bits(T) if g[u] & T)
                e = (x, (g[x] & T).bit_length() - 1)
                span[e] = max(span.get(e, 0), T.bit_count())
        got = _profiles[g] = (a, span)
    return got


def alpha(g) -> int:
    return profile(g)[0]


def critical_edge(g, x: int, y: int) -> bool:
    """The definition: alpha(G - e) > alpha(G), with alpha computed again after the deletion."""
    return alpha(flip(g, x, y)) > alpha(g)


def alpha_critical(g) -> bool:
    return all(critical_edge(g, x, y) for x, y in edges(g))


def canon(g) -> tuple:
    """Least adjacency tuple over the relabellings that sort the vertices by (degree, neighbours' degrees)."""
    n = len(g)
    deg = [x.bit_count() for x in g]
    key = [(deg[v], tuple(sorted(deg[u] for u in bits(g[v])))) for v in range(n)]
    groups: dict = {}
    for v in sorted(range(n), key=lambda v: key[v]):
        groups.setdefault(key[v], []).append(v)
    best = None

    def rec(todo: list, order: list) -> None:
        nonlocal best
        if not todo:
            pos = [0] * n
            for new, old in enumerate(order):
                pos[old] = new
            code = tuple(sum(1 << pos[u] for u in bits(g[old])) for old in order)
            if best is None or code < best:
                best = code
            return
        group, rest = todo[0], todo[1:]
        if not group:
            rec(rest, order)
            return
        for i, v in enumerate(group):
            rec([group[:i] + group[i + 1:]] + rest, order + [v])

    rec(list(groups.values()), [])
    return best


def isomorphic(g, h) -> bool:
    n = len(g)
    if n != len(h) or sorted(x.bit_count() for x in g) != sorted(x.bit_count() for x in h):
        return False
    image = [-1] * n

    def rec(v: int, used: int) -> bool:
        if v == n:
            return True
        for w in range(n):
            if used >> w & 1 or g[v].bit_count() != h[w].bit_count():
                continue
            if all((g[v] >> u & 1) == (h[w] >> image[u] & 1) for u in range(v)):
                image[v] = w
                if rec(v + 1, used | 1 << w):
                    return True
        return False

    return rec(0, 0)


_classes: dict = {}


def classes(n: int) -> list:
    """All graphs of order n <= 6 up to isomorphism: every graph of order n is one of order n - 1 plus a vertex."""
    if n not in _classes:
        if n == 1:
            _classes[1] = [(0,)]
        else:
            seen = {}
            for p in classes(n - 1):
                for N in range(1 << (n - 1)):
                    h = plus_vertex(p, N)
                    seen.setdefault(canon(h), h)
            _classes[n] = [seen[c] for c in sorted(seen)]
    return _classes[n]


def some_of_order_7(rng: random.Random, how_many: int) -> list:
    return [plus_vertex(classes(6)[rng.randrange(156)], rng.randrange(64)) for _ in range(how_many)]


def from_graph6(text: str) -> tuple[int, ...]:
    n = ord(text[0]) - 63
    stream = [(ord(ch) - 63) >> k & 1 for ch in text[1:] for k in (5, 4, 3, 2, 1, 0)]
    pairs = [(x, y) for y in range(n) for x in range(y)]
    return graph(n, [p for p, b in zip(pairs, stream) if b])


# ---------------------------------------------------------------- matrices
def matmul(A, B):
    cols = list(zip(*B))
    return [[sum(map(mul, row, col)) for col in cols] for row in A]


def descartes(coefficients: list[int], n: int) -> tuple[int, int, int]:
    """(n+, n0, n-) from det(xI - M) = sum of coefficients[k] x^(n-k), all of whose roots are real."""
    zero = 0
    while zero < n and coefficients[n - zero] == 0:
        zero += 1
    signs = [c > 0 for c in coefficients if c]
    pos = sum(s != t for s, t in zip(signs, signs[1:]))
    return pos, zero, n - pos - zero


def from_power_sums(p: list[int], n: int) -> list[int]:
    """Newton's identities: k e_k = sum_{i=1..k} (-1)^(i-1) e_(k-i) p_i; the coefficient of x^(n-k) is (-1)^k e_k."""
    e = [1]
    for k in range(1, n + 1):
        s = sum((1 if i & 1 else -1) * e[k - i] * p[i] for i in range(1, k + 1))
        assert s % k == 0
        e.append(s // k)
    return [(-1 if k & 1 else 1) * e[k] for k in range(n + 1)]


def inertia(M) -> tuple[int, int, int]:
    """(n+, n0, n-) of an integer symmetric matrix."""
    n = len(M)
    assert all(M[i][j] == M[j][i] for i in range(n) for j in range(i))
    p, P = [0], M
    for k in range(1, n + 1):
        if k > 1:
            P = matmul(P, M)
        p.append(sum(P[i][i] for i in range(n)))
    return descartes(from_power_sums(p, n), n)


def inertia_hermitian(X, Y) -> tuple[int, int, int]:
    """(n+, n0, n-) of the Hermitian matrix X + iY (X symmetric, Y antisymmetric, integers)."""
    n = len(X)
    assert all(X[i][j] == X[j][i] and Y[i][j] == -Y[j][i] for i in range(n) for j in range(n))
    p, R, I = [0], X, Y
    for k in range(1, n + 1):
        if k > 1:
            RX, IY, RY, IX = matmul(R, X), matmul(I, Y), matmul(R, Y), matmul(I, X)
            R = [[a - b for a, b in zip(r1, r2)] for r1, r2 in zip(RX, IY)]
            I = [[a + b for a, b in zip(r1, r2)] for r1, r2 in zip(RY, IX)]
        assert sum(I[i][i] for i in range(n)) == 0
        p.append(sum(R[i][i] for i in range(n)))
    return descartes(from_power_sums(p, n), n)


def inertia_by_congruence(X, Y) -> tuple[int, int, int]:
    """The same by Hermitian congruence (Sylvester), kept in integers: a second route, used to test the first."""
    n = len(X)
    A = [[(X[i][j], Y[i][j]) for j in range(n)] for i in range(n)]
    live, pos, neg = list(range(n)), 0, 0
    while live:
        p = next((i for i in live if A[i][i] != (0, 0)), None)
        if p is None:
            pair = next(((i, j) for i in live for j in live if i < j and A[i][j] != (0, 0)), None)
            if pair is None:
                break
            i, j = pair
            a, b = A[i][j]   # row_i += c row_j, then column_i += conj(c) column_j, c = A[i][j]: A[i][i] becomes 2|c|^2
            for k in live:
                r, s = A[j][k]
                A[i][k] = (A[i][k][0] + a * r - b * s, A[i][k][1] + a * s + b * r)
            for k in live:
                r, s = A[k][j]
                A[k][i] = (A[k][i][0] + a * r + b * s, A[k][i][1] + a * s - b * r)
            p = i
        d = A[p][p][0]
        assert A[p][p][1] == 0 and d != 0
        pos += d > 0
        neg += d < 0
        live.remove(p)
        common = 0
        for i in live:           # d^2 times the Schur complement: a positive multiple, same inertia
            a, b = A[i][p]
            for k in live:
                r, s = A[p][k]
                x, y = A[i][k]
                A[i][k] = (d * (d * x - (a * r - b * s)), d * (d * y - (a * s + b * r)))
                common = gcd(common, A[i][k][0], A[i][k][1])
        if common > 1:
            for i in live:
                for k in live:
                    A[i][k] = (A[i][k][0] // common, A[i][k][1] // common)
    return pos, len(live), neg


def det(M) -> int:
    """Expansion along the rows, which is the sum over all permutations."""
    n = len(M)

    def rec(r: int, cols: tuple) -> int:
        if r == n:
            return 1
        total = 0
        for place, c in enumerate(cols):
            x = M[r][c]
            if x:
                rest = rec(r + 1, cols[:place] + cols[place + 1:])
                total += -x * rest if place & 1 else x * rest
        return total

    return rec(0, tuple(range(n)))


def det_gauss(M) -> tuple[int, int]:
    """The same for entries (re, im)."""
    n = len(M)

    def rec(r: int, cols: tuple) -> tuple[int, int]:
        if r == n:
            return 1, 0
        tr = ti = 0
        for place, c in enumerate(cols):
            a, b = M[r][c]
            if a or b:
                x, y = rec(r + 1, cols[:place] + cols[place + 1:])
                s = -1 if place & 1 else 1
                tr += s * (a * x - b * y)
                ti += s * (a * y + b * x)
        return tr, ti

    return rec(0, tuple(range(n)))


def weight_matrix(g, w: dict) -> list[list[int]]:
    n = len(g)
    M = [[0] * n for _ in range(n)]
    for (x, y), value in w.items():
        assert g[x] >> y & 1
        M[x][y] = M[y][x] = value
    return M


def is_weight_matrix(g, M) -> bool:
    n = len(g)
    return (len(M) == n and all(M[i][i] == 0 for i in range(n))
            and all(M[i][j] == M[j][i] and (M[i][j] == 0 or g[i] >> j & 1) for i in range(n) for j in range(n)))


def minor(M, S) -> list[list[int]]:
    return [[M[i][j] for j in S] for i in S]


def sign(x: int) -> int:
    return (x > 0) - (x < 0)


def random_graph(rng: random.Random, n: int) -> tuple[int, ...]:
    dense = rng.randrange(1, 4)
    return graph(n, [(x, y) for y in range(n) for x in range(y) if rng.randrange(4) < dense])


def random_weights(rng: random.Random, g, low: int, high: int, nonzero: bool = False) -> dict:
    w = {}
    for e in edges(g):
        w[e] = rng.randrange(low, high + 1)
        while nonzero and w[e] == 0:
            w[e] = rng.randrange(low, high + 1)
    return w


# ---------------------------------------------------------------- section 1
def section_1(rng: random.Random) -> None:
    off = 1 if "Fact A off by one" in PLANT else 0
    for _ in range(1200):
        n = rng.randrange(1, 8)
        g = random_graph(rng, n)
        M = weight_matrix(g, random_weights(rng, g, -3, 3))
        pos, zero, neg = inertia(M)
        a = alpha(g)
        test(a <= pos + zero - off, "Fact A (line 18): alpha <= nn(W), real W", g, M)
        test(a <= zero + neg and a <= zero + min(pos, neg), "line 23-24: alpha <= n0 + n- and alpha <= n0 + min(n+, n-), real W", g, M)
        S = [v for v in range(n) if rng.randrange(3)]
        if S:
            p2, z2, _ = inertia(minor(M, S))
            ok = p2 + z2 >= pos + zero if "Fact C reversed" in PLANT else p2 + z2 <= pos + zero
            test(ok, "Fact C (line 34): nn(W[S]) <= nn(W), real W", g, M, S)
        q = inertia([[-x for x in row] for row in M])
        test((a == zero + min(pos, neg)) == (a == pos + zero or a == q[0] + q[1]),
             "Fact B (line 29): alpha = n0 + min(n+, n-) iff nn(W) = alpha or nn(-W) = alpha", g, M)
    for _ in range(250):
        n = rng.randrange(1, 6)
        g = random_graph(rng, n)
        X = weight_matrix(g, random_weights(rng, g, -2, 2))
        Y = [[0] * n for _ in range(n)]
        for x, y in edges(g):
            Y[x][y] = rng.randrange(-2, 3)
            Y[y][x] = -Y[x][y]
        pos, zero, neg = inertia_hermitian(X, Y)
        a = alpha(g)
        test(a <= pos + zero - off, "Fact A (line 18): alpha <= nn(W), Hermitian W", g, X, Y)
        test(a <= zero + min(pos, neg), "line 23-24: alpha <= n0 + min(n+, n-), Hermitian W", g, X, Y)
        S = [v for v in range(n) if rng.randrange(3)]
        if S:
            p2, z2, _ = inertia_hermitian(minor(X, S), minor(Y, S))
            test(p2 + z2 <= pos + zero, "Fact C (line 34): nn(W[S]) <= nn(W), Hermitian W", g, X, Y, S)


# labelled graphs of order n <= 4 and all their weight matrices with entries -1, 0, 1
def labelled(n: int):
    pairs = [(x, y) for y in range(n) for x in range(y)]
    table = {}
    for w in product((0, 1, -1), repeat=len(pairs)):
        M = [[0] * n for _ in range(n)]
        for (x, y), value in zip(pairs, w):
            M[x][y] = M[y][x] = value
        table[w] = inertia(M)
    graphs = {mask: graph(n, [p for b, p in enumerate(pairs) if mask >> b & 1]) for mask in range(1 << len(pairs))}
    return pairs, table, graphs


def family(pairs, mask: int):
    """All weight lists with entries -1, 0, 1 on the edges in mask, 0 elsewhere."""
    return product(*[((0, 1, -1) if mask >> b & 1 else (0,)) for b in range(len(pairs))])


# ---------------------------------------------------------------- section 2 (and Fact B, Theorem 6.1 on the same matrices)
def section_2(rng: random.Random) -> None:
    for n in range(1, 5):
        pairs, table, graphs = labelled(n)
        al = {mask: alpha(g) for mask, g in graphs.items()}
        for mask, g in graphs.items():
            a = al[mask]
            by_min = any(a == z + min(p, q) for p, z, q in (table[w] for w in family(pairs, mask)))
            by_nn = any(a == p + z for p, z, q in (table[w] for w in family(pairs, mask)))
            test(by_min == by_nn, "Fact B (line 29): G attains the bound iff some W has nn(W) = alpha, entries -1, 0, 1", g)
            test(by_min, "Theorem 6.1, orders <= 5 only: some W with entries -1, 0, 1 attains the bound", g)
            critical = [b for b in range(len(pairs)) if mask >> b & 1 and al[mask ^ 1 << b] > a]
            wanted = [b for b in range(len(pairs)) if mask >> b & 1] if "Lemma 2.4 for every edge" in PLANT else critical
            for w in family(pairs, mask):
                p, z, q = table[w]
                if p + z == a:
                    test(all(w[b] for b in wanted), "Lemma 2.4 (line 56): nn(W) = alpha, e critical => weight of e not 0", g, w)
            # Lemma 2.1: G' = the graph of submask `low` of mask
            low = mask
            while True:
                for w in family(pairs, low):
                    p, z, q = table[w]
                    if p + z != al[low]:
                        continue
                    M = [[0] * n for _ in range(n)]
                    for (x, y), value in zip(pairs, w):
                        M[x][y] = M[y][x] = value
                    same = al[low] == a or "Lemma 2.1 without equal alpha" in PLANT
                    test(is_weight_matrix(g, M) and (not same or a == z + min(p, q)),
                         "Lemma 2.1 (line 44): G' spanning in G, alpha equal, W' attains for G' => W' is a weight matrix of G and attains", g, w)
                if low == 0:
                    break
                low = (low - 1) & mask
    for g in classes(5):
        a = alpha(g)
        es = edges(g)
        found = False
        for tries, w in enumerate(product((1, -1, 0), repeat=len(es))):
            p, z, q = inertia(weight_matrix(g, dict(zip(es, w))))
            if a == z + min(p, q):
                found = True
                break
            if tries == 4000:
                break
        test(found, "Theorem 6.1, orders <= 5 only: some W with entries -1, 0, 1 attains the bound", g)
        crit = [e for e in es if critical_edge(g, *e)]
        wanted = es if "Lemma 2.4 for every edge" in PLANT else crit
        for _ in range(120):
            w = random_weights(rng, g, -2, 2)
            p, z, q = inertia(weight_matrix(g, w))
            if p + z == a:
                test(all(w[e] for e in wanted), "Lemma 2.4 (line 56): nn(W) = alpha, e critical => weight of e not 0", g, w)
    # Lemma 2.2
    small = [g for n in (1, 2, 3) for g in classes(n)]
    attaining = {}
    for g in small:
        es = edges(g)
        attaining[g] = []
        for w in product((0, 1, -1), repeat=len(es)):
            M = weight_matrix(g, dict(zip(es, w)))
            p, z, q = inertia(M)
            if p + z == alpha(g):
                attaining[g].append(M)
    for g1 in small:
        for g2 in small:
            n1, n2 = len(g1), len(g2)
            union = g1 + tuple(x << n1 for x in g2)
            test(alpha(union) == alpha(g1) + alpha(g2), "Lemma 2.2 (line 49): alpha adds up over components", union)
            test(len(parts(union)) == len(parts(g1)) + len(parts(g2)), "Lemma 2.2: the union has the components of both", union)
            for M1 in attaining[g1]:
                for M2 in attaining[g2]:
                    W = [row + [0] * n2 for row in M1] + [[0] * n1 + row for row in M2]
                    p, z, q = inertia(W)
                    test(is_weight_matrix(union, W) and p + z == alpha(union),
                         "Lemma 2.2 (line 47): the direct sum of matrices with nn = alpha has nn = alpha", union, W)
    for _ in range(300):
        g1, g2 = random_graph(rng, rng.randrange(1, 4)), random_graph(rng, rng.randrange(1, 4))
        M1, M2 = weight_matrix(g1, random_weights(rng, g1, -3, 3)), weight_matrix(g2, random_weights(rng, g2, -3, 3))
        W = [row + [0] * len(g2) for row in M1] + [[0] * len(g1) + row for row in M2]
        test(sum(inertia(W)[:2]) == sum(inertia(M1)[:2]) + sum(inertia(M2)[:2]), "Lemma 2.2 (line 49): nn adds up over a direct sum", W)
    # Lemma 2.3
    pool = [g for n in range(1, 7) for g in classes(n)] + some_of_order_7(rng, 40)
    for g in pool:
        h = g
        while True:
            a, span = profile(h)
            loose = [e for e in edges(h) if not critical_edge(h, *e)]
            if not loose:
                break
            h = flip(h, *loose[rng.randrange(len(loose))])
        test(alpha(h) == alpha(g) and alpha_critical(h) and all(h[v] & ~g[v] == 0 for v in range(len(g))),
             "Lemma 2.3 (line 51): deleting non-critical edges ends in a spanning alpha-critical subgraph with the same alpha", g)
        for comp in parts(h):
            test(alpha_critical(sub(h, comp)), "Lemma 2.3 (line 52): the components of G' are alpha-critical", g, comp)
        for comp in parts(g):
            K = sub(g, comp)
            for x, y in edges(K):
                gx, gy = comp[x], comp[y]
                test(alpha(flip(g, gx, gy)) - alpha(g) == alpha(flip(K, x, y)) - alpha(K),
                     "line 54: alpha(G' - e) - alpha(G') = alpha(K - e) - alpha(K)", g, (gx, gy))


# ---------------------------------------------------------------- section 3
def position_ok(g, Z, pairs, a: int | None, nonzero) -> bool:
    """The hypotheses of Lemma 3.1 as stated in lines 61-69 (a = None leaves out k + t = alpha)."""
    m = len(Z)
    if m < 3 or m % 2 == 0:
        return False
    listed = list(Z) + [v for pair in pairs for v in pair]
    if len(set(listed)) != len(listed):
        return False
    for i in range(m):                                   # Z is an induced cycle
        for j in range(i + 1, m):
            consecutive = j - i == 1 or j - i == m - 1
            if bool(g[Z[i]] >> Z[j] & 1) != consecutive:
                return False
    for i, (l, s) in enumerate(pairs):
        S_i = set(Z)
        for l2, s2 in pairs[i:]:
            S_i |= {l2, s2}
        if not g[l] >> s & 1 or [u for u in sorted(S_i) if g[l] >> u & 1] != [s]:
            return False
    if a is not None and (m - 1) // 2 + len(pairs) != a:
        return False
    return all(nonzero(Z[i], Z[(i + 1) % m]) for i in range(m)) and all(nonzero(l, s) for l, s in pairs)


def built_position(rng: random.Random, k: int, t: int, extra: int):
    """A random graph that meets the first two hypotheses by construction, with random labels."""
    m = 2 * k + 1
    n = m + 2 * t + extra
    es = {(i, (i + 1) % m) for i in range(m)}
    L = [m + 2 * i for i in range(t)]
    S = [m + 2 * i + 1 for i in range(t)]
    es |= {(L[i], S[i]) for i in range(t)}
    optional = [(S[i], z) for i in range(t) for z in range(m)]
    optional += [(S[i], S[j]) for i in range(t) for j in range(i)]
    optional += [(S[i], L[j]) for i in range(t) for j in range(i + 1, t)]     # a later l may see an earlier s
    optional += [(v, u) for v in range(m + 2 * t, n) for u in range(v)]
    es |= {e for e in optional if rng.randrange(2)}
    label = list(range(n))
    rng.shuffle(label)
    g = graph(n, [(label[x], label[y]) for x, y in es])
    return g, tuple(label[z] for z in range(m)), [(label[L[i]], label[S[i]]) for i in range(t)]


def cycle_product(M, Z) -> int:
    P = 1
    for i in range(len(Z)):
        P *= M[Z[i]][Z[(i + 1) % len(Z)]]
    return P


def odd_induced_cycles(g, kmax: int) -> list[tuple]:
    """Every induced cycle of length 3, 5, ..., 2 kmax + 1: the vertex sets whose induced graph is one cycle."""
    n, out = len(g), []
    for T in range(1 << n):
        size = T.bit_count()
        if size < 3 or size % 2 == 0 or size > 2 * kmax + 1 or any((g[v] & T).bit_count() != 2 for v in bits(T)):
            continue
        start = (T & -T).bit_length() - 1
        walk, previous = [start], -1
        while True:
            options = [u for u in bits(g[walk[-1]] & T) if u != previous]
            nxt = options[0]
            if nxt == start:
                break
            previous = walk[-1]
            walk.append(nxt)
        if len(walk) == size:
            out.append(tuple(walk))
    return out


def chains(g, Z, t: int, limit: int = 6) -> list[list]:
    """Lists of pairs (l_1, s_1), ..., (l_t, s_t) as in the second hypothesis, found from i = t downwards."""
    n, found = len(g), []

    def rec(inside: int, need: int, tail: list) -> None:
        if len(found) >= limit:
            return
        if need == 0:
            found.append(tail)
            return
        for l in range(n):
            if inside >> l & 1:
                continue
            for s in bits(g[l] & ~inside):
                if g[l] & (inside | 1 << s) == 1 << s:
                    rec(inside | 1 << l | 1 << s, need - 1, [(l, s)] + tail)

    rec(sum(1 << z for z in Z), t, [])
    return found


def section_3(rng: random.Random) -> None:
    two = 1 if "Lemma 3.1 lost factor 2" in PLANT else 2
    # the cycle alone, line 85
    for m in (3, 5, 7, 9):
        for _ in range(12):
            g = graph(m, [(i, (i + 1) % m) for i in range(m)])
            M = weight_matrix(g, random_weights(rng, g, -4, 4))
            test(det(M) == two * cycle_product(M, tuple(range(m))), "Lemma 3.1 (line 85): det W[V(Z)] = 2P for an odd cycle", m, M)
    for k, t in ((1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (3, 0)):
        for _ in range(40):
            g, Z, pairs = built_position(rng, k, t, rng.randrange(0, 3))
            M = weight_matrix(g, random_weights(rng, g, -3, 3, nonzero=True))
            test(position_ok(g, Z, pairs, None, lambda x, y: True), "Lemma 3.1: the built graphs meet the hypotheses of lines 65-67", g, Z, pairs)
            sets = [[v for pair in pairs[i:] for v in pair] + list(Z) for i in range(t + 1)]     # S_1, ..., S_(t+1)
            for i, (l, s) in enumerate(pairs):
                test(det(minor(M, sets[i])) == -M[l][s] ** 2 * det(minor(M, sets[i + 1])), "Lemma 3.1 (line 77): det W[S] = -w_1^2 det W[S_2]", g, sets[i])
            P = cycle_product(M, Z)
            right = (-1) ** t * two * P
            for l, s in pairs:
                right *= M[l][s] ** 2
            d = det(minor(M, sets[0]))
            test(d == right, "Lemma 3.1 (lines 79, 85): det W[S] = (-1)^t w_1^2...w_t^2 * 2P", g, Z, pairs)
            test(d != 0 and sign(d) == (-1) ** t * sign(P), "Lemma 3.1 (line 86): det W[S] is not 0 and has the sign (-1)^t sign(P)", g, Z, pairs)
            S_mask = sum(1 << v for v in sets[0])
            shift = 1 if "Lemma 3.1 alpha off by one" in PLANT else 0
            test(alpha(sub(g, list(bits(S_mask)))) >= k + t + shift, "Lemma 3.1 (line 90): alpha(G[S]) >= k + t", g, Z, pairs)
    # the statement, on matrices with nn(W) = alpha(G) = k + t
    exponent = 0 if "Lemma 3.1 sign (-1)^k" in PLANT else 1
    pool = [g for n in range(3, 7) for g in classes(n)] + [graph(7, [(i, (i + 1) % 7) for i in range(7)])]
    for g in pool:
        n, a = len(g), alpha(g)
        places = [(Z, pairs) for Z in odd_induced_cycles(g, a) for pairs in chains(g, Z, a - (len(Z) - 1) // 2)]
        if not places:
            continue
        es = edges(g)
        root = list(range(n))             # a spanning forest gets weight +1: switching W -> DWD, D = diag(+-1),
        free = []                         # keeps the inertia and every cycle product

        def find(x: int) -> int:
            while root[x] != x:
                x = root[x]
            return x

        for e in es:
            rx, ry = find(e[0]), find(e[1])
            if rx == ry:
                free.append(e)
            else:
                root[rx] = ry
        trials = []
        if len(free) <= 6:
            for signs in product((1, -1), repeat=len(free)):
                w = dict.fromkeys(es, 1)
                w.update(zip(free, signs))
                trials.append(w)
        else:
            for _ in range(64):
                w = dict.fromkeys(es, 1)
                w.update((e, 1 - 2 * rng.randrange(2)) for e in free)
                trials.append(w)
        trials += [random_weights(rng, g, -3, 3, nonzero=True) for _ in range(12)]
        trials += [random_weights(rng, g, -2, 2) for _ in range(24)]
        for w in trials:
            M = weight_matrix(g, w)
            pos, zero, neg = inertia(M)
            if pos + zero != a:
                continue
            for Z, pairs in places:
                if not position_ok(g, Z, pairs, a, lambda x, y: M[x][y] != 0):
                    continue
                k, t = (len(Z) - 1) // 2, len(pairs)
                S = [v for pair in pairs for v in pair] + list(Z)
                p2, z2, n2 = inertia(minor(M, S))
                test((p2, z2, n2) == (k + t, 0, k + t + 1), "Lemma 3.1 (lines 91-92): W[S] has k + t positive and k + t + 1 negative eigenvalues", g, M, Z, pairs)
                test(sign(det(minor(M, S))) == (-1) ** (k + t + 1), "Lemma 3.1 (line 93): det W[S] has the sign (-1)^(k+t+1)", g, M, Z, pairs)
                test(sign(cycle_product(M, Z)) == (-1) ** (k + exponent), "Lemma 3.1 (line 71): the product along Z has the sign (-1)^(k+1)", g, M, Z, pairs)


# ---------------------------------------------------------------- section 4
def groetzsch(copies: dict | None = None):
    """The Groetzsch graph of lines 101-102 with u_i = i, v_i = 5 + i, z = 10 (line 103); copies[v] further
    vertices with the neighbours of v and not adjacent to v. Returns the graph and the original of each vertex."""
    base = []
    for i in range(5):
        base += [(i, (i + 1) % 5), (5 + i, (i - 1) % 5), (5 + i, (i + 1) % 5), (5 + i, 10)]
    origin = list(range(11))
    for v, c in sorted((copies or {}).items()):
        origin += [v] * c
    joined = {frozenset(e) for e in base}
    n = len(origin)
    return graph(n, [(x, y) for y in range(n) for x in range(y) if frozenset((origin[x], origin[y])) in joined]), origin


def section_4(rng: random.Random) -> None:
    H, _ = groetzsch()
    G = co(H)
    test(len(H) == 11 and len(edges(H)) == 20 and not any(H[x] & H[y] for x, y in edges(H)), "line 102: the Groetzsch graph has 11 vertices, 20 edges, no triangle")
    test(len(edges(G)) == 35, "line 103: its complement has 35 edges")
    # Corollary 4.2: the pairs listed, each with the common neighbour named
    listed = {}
    for i in range(5):
        u = lambda j: j % 5
        v = lambda j: 5 + j % 5
        listed[frozenset((u(i), u(i + 2)))] = u(i + 1)
        listed[frozenset((u(i), v(i)))] = u(i + 1)
        listed[frozenset((u(i), v(i + 2)))] = u(i + 1)
        listed[frozenset((u(i), v(i - 2)))] = u(i - 1)
        listed[frozenset((u(i), 10))] = v(i + 1)
        for j in range(5):
            if j != i:
                listed[frozenset((v(i), v(j)))] = 10
        test(H[v(i + 1)] >> u(i) & 1 and H[v(i - 1)] >> u(i) & 1, "Corollary 4.2 (line 134): v_(i+1) and v_(i-1) are adjacent to u_i", i)
    apart = {frozenset((x, y)) for y in range(11) for x in range(y) if not H[x] >> y & 1}
    test(set(listed) == apart, "Corollary 4.2 (line 134): the listed pairs are all the non-adjacent pairs")
    for pair, c in sorted(listed.items(), key=lambda item: sorted(item[0])):
        x, y = sorted(pair)
        test(H[x] >> c & 1 and H[y] >> c & 1, "Corollary 4.2 (lines 132-133): the named vertex is a common neighbour", x, y, c)
    # Theorem 4.1 on the graphs of Corollary 4.3 and on other doublings
    cases = [({10: c}, True) for c in range(0, 4)]
    cases += [({v: 1}, False) for v in (0, 3, 5, 8)] + [({0: 1, 7: 1}, False), ({2: 1, 10: 1}, False), ({6: 2}, False)]
    for copies, corollary in cases:
        Hs, origin = groetzsch(copies)
        n = len(Hs)
        Gs = co(Hs)
        free_of_triangles = not any(Hs[x] & Hs[y] for x, y in edges(Hs))
        common = all(Hs[x] & Hs[y] for y in range(n) for x in range(y) if not Hs[x] >> y & 1)
        test(free_of_triangles and common and sub(Hs, list(range(11))) == H,
             "Theorem 4.1 / Corollary 4.3 (lines 139-141): H* is triangle-free, non-adjacent vertices have a common neighbour, the Groetzsch graph is induced", copies)
        if corollary:
            test(n == 11 + copies[10] and len(parts(Gs)) == 1, "Corollary 4.3 (lines 139, 141): H* has order n and its complement is connected", n)
            twins = [x for x in range(n) if origin[x] == 10]
            test(all((Hs[x] & Hs[y]) >> 5 & 1 for x in twins for y in twins if x != y), "Corollary 4.3 (line 141): two copies of z have v_0 as a common neighbour", n)
        a, span = profile(Gs)
        test(a == 2, "Theorem 4.1 (line 109): alpha(G*) = 2", copies)
        for x, y in edges(Gs):
            c = (Hs[x] & Hs[y] & -(Hs[x] & Hs[y])).bit_length() - 1
            only = [e for e in edges(sub(Gs, [x, y, c]))] == [(0, 1)]
            test(only and span[(x, y)] > a, "Theorem 4.1 (lines 109-111): every edge xy of G* is critical, by {x, y, c}", copies, x, y)
        everything = lambda x, y: True
        test(position_ok(Gs, (0, 2, 4, 1, 3), [], a, everything), "Theorem 4.1 (a) (line 114): u_0 u_2 u_4 u_1 u_3 is in the position of Lemma 3.1 with k = 2, t = 0", copies)
        used: Counter = Counter()
        for i in range(5):
            Z = (10, (i - 1) % 5, (i + 1) % 5)
            test(position_ok(Gs, Z, [(5 + i, i)], a, everything), "Theorem 4.1 (b) (lines 121-125): z u_(i-1) u_(i+1) with l = v_i, s = u_i is in the position of Lemma 3.1", copies, i)
            used.update(frozenset((Z[j], Z[(j + 1) % 3])) for j in range(3))
        five = [frozenset(((0, 2, 4, 1, 3)[j], (0, 2, 4, 1, 3)[(j + 1) % 5])) for j in range(5)]
        test(all(used[frozenset((10, j))] == 2 for j in range(5)) and all(used[e] == 1 for e in five) and len(used) == 10,
             "Theorem 4.1 (lines 127-128): each w(z u_j) occurs twice, the five edges of P once each", copies)
        for _ in range(3):
            M = weight_matrix(Gs, random_weights(rng, Gs, -5, 5, nonzero=True))
            P = cycle_product(M, (0, 2, 4, 1, 3))
            test(det(minor(M, [0, 1, 2, 3, 4])) == 2 * P, "Theorem 4.1 (a): det W[u_0..u_4] = 2P with P as in line 117", copies)
            triangles, squares = 1, 1
            for i in range(5):
                Z = (10, (i - 1) % 5, (i + 1) % 5)
                T = cycle_product(M, Z)
                triangles *= T
                squares *= M[10][i] ** 2
                test(det(minor(M, [5 + i, i, *Z])) == -2 * M[5 + i][i] ** 2 * T, "Theorem 4.1 (b): det W[v_i, u_i, z, u_(i-1), u_(i+1)] = -2 w(v_i u_i)^2 * triangle product", copies, i)
            test(triangles == P * squares and squares > 0, "Theorem 4.1 (lines 127-128): the product of the five triangle products is P times a positive square", copies)
    for _ in range(120):
        M = weight_matrix(G, random_weights(rng, G, -6, 6))
        pos, zero, neg = inertia(M)
        test(pos + zero > 2 and zero + neg > 2, "Corollary 4.2, a sample only: a random integer W of the Groetzsch complement has nn(W) > 2 and nn(-W) > 2")
    for n in range(2, 7):
        for g in classes(n):
            if any(g[x] & g[y] for x, y in edges(g)) or len(parts(co(g))) == 1:
                continue
            side = [-1] * n            # triangle-free with disconnected complement: must be bipartite (two-coloured here)
            ok = True
            for start in range(n):
                if side[start] < 0:
                    side[start] = 0
                    queue = [start]
                    while queue:
                        v = queue.pop()
                        for u in bits(g[v]):
                            if side[u] < 0:
                                side[u] = 1 - side[v]
                                queue.append(u)
                            elif side[u] == side[v]:
                                ok = False
            test(ok, "Corollary 4.3 (lines 142-143): triangle-free with disconnected complement => bipartite", g)


# ---------------------------------------------------------------- section 5
B_EDGES = "05 06 08 09  13 14 16 19 1-10  24 27 28  34 36 38 3-10  49  57 59 5-10  68 6-10  7-10"      # line 149
USED_EDGES = "05 06 08 09 13 1-10 24 27 28 49 57 59"                                                # line 159
ROWS = [  # lines 164-167 and the bullets of lines 171-178
    dict(Z=(0, 5, 7, 2, 8), pairs=[(1, 3)], S="0 1 2 3 5 7 8", sign=-1, cycle="05 57 27 28 08", others="02 07 25 58 78", around={1: "3 4 6 9 10"}),
    dict(Z=(0, 8, 2, 4, 9), pairs=[(10, 1)], S="0 1 2 4 8 9 10", sign=-1, cycle="08 28 24 49 09", others="02 04 29 48 89", around={10: "1 3 5 6 7"}),
    dict(Z=(2, 4, 9, 5, 7), pairs=[(6, 0)], S="0 2 4 5 6 7 9", sign=-1, cycle="24 49 59 57 27", others="25 29 45 47 79", around={6: "0 1 3 8 10"}),
    dict(Z=(0, 5, 9), pairs=[(2, 4), (3, 1)], S="0 1 2 3 4 5 9", sign=+1, cycle="05 59 09", others="", around={2: "4 7 8"}),
]


def pairs_of(text: str) -> list[tuple[int, int]]:
    out = []
    for token in text.split():
        x, y = token.split("-") if "-" in token else (token[0], token[1:])
        out.append((min(int(x), int(y)), max(int(x), int(y))))
    return out


def section_5(rng: random.Random) -> None:
    B = graph(11, pairs_of(B_EDGES))
    C = flip(B, 3, 7)
    test(len(edges(B)) == 23 and from_graph6("JA]E`IqrAm?") == B, "line 147-149: JA]E`IqrAm? is the graph with the 23 listed edges")
    test(len(edges(C)) == 24 and from_graph6("JA]E`iqrAm?") == C, "line 151: B plus the edge 37 has the code JA]E`iqrAm?")
    test(isomorphic(C, from_graph6("JsOgyOdCzb_")), "line 151-152: C is isomorphic to JsOgyOdCzb_")
    test(alpha(B) == 3 and alpha(C) == 3, "line 153: alpha(B) = alpha(C) = 3")
    test(alpha_critical(B), "line 153: all edges of B are critical")
    test([e for e in edges(C) if not critical_edge(C, *e)] == [(3, 4), (3, 7), (3, 8)], "line 153: in C all edges are critical except 34, 37, 38")
    rows = ROWS
    if "Theorem 5.1 l and s exchanged" in PLANT:
        rows = ROWS[:3] + [dict(ROWS[3], pairs=[(2, 4), (1, 3)])]
    for name, g in (("B", B), ("C", C)):
        sure = {e for e in edges(g) if critical_edge(g, *e)}
        test(set(pairs_of(USED_EDGES)) <= sure, "Theorem 5.1 (line 159): the twelve named edges are critical", name)
        nonzero = lambda x, y: (min(x, y), max(x, y)) in set(pairs_of(USED_EDGES))
        used: Counter = Counter()
        total_sign = 1
        for row in rows:
            Z, pairs = row["Z"], row["pairs"]
            k, t = (len(Z) - 1) // 2, len(pairs)
            S = [int(x) for x in row["S"].split()]
            test(position_ok(g, Z, pairs, alpha(g), nonzero) and k + t == 3,
                 "Theorem 5.1 (lines 164-167): the row is in the position of Lemma 3.1, k + t = 3, using only the twelve edges", name, Z)
            test(sorted(set(Z) | {v for pair in pairs for v in pair}) == S, "Theorem 5.1 (lines 164-167): the column S", name, Z)
            test(row["sign"] == (-1) ** (k + 1), "Theorem 5.1 (lines 164-167): the sign column is (-1)^(k+1)", name, Z)
            cyc = sorted((min(Z[i], Z[(i + 1) % len(Z)]), max(Z[i], Z[(i + 1) % len(Z)])) for i in range(len(Z)))
            test(cyc == sorted(pairs_of(row["cycle"])) and all(g[x] >> y & 1 for x, y in cyc), "Theorem 5.1 (lines 171-177): the edges of Z", name, Z)
            rest = sorted((x, y) for x in Z for y in Z if x < y and (x, y) not in cyc)
            test(rest == sorted(pairs_of(row["others"])) and not any(g[x] >> y & 1 for x, y in rest), "Theorem 5.1 (lines 171-177): the other pairs are not edges", name, Z)
            for l, text in row["around"].items():
                expect = [int(x) for x in text.split()]
                s = dict(pairs)[l]
                test(list(bits(B[l])) == expect and [u for u in bits(g[l]) if u in S] == [s], "Theorem 5.1 (lines 171-177): the neighbours of l, only s in S", name, l)
            used.update(cyc)
            total_sign *= row["sign"]
            order = [v for pair in pairs for v in pair] + list(Z)
            for _ in range(2):
                M = weight_matrix(g, random_weights(rng, g, -4, 4, nonzero=True))
                right = (-1) ** t * 2 * cycle_product(M, Z)
                for l, s in pairs:
                    right *= M[l][s] ** 2
                test(det(minor(M, order)) == right, "Theorem 5.1: det W[S] = (-1)^t w(l s)^2... * 2 * product along Z, for each row", name, Z)
            test(alpha(sub(g, S)) == 3, "Theorem 5.1: alpha(G[S]) = 3 for each row", name, Z)
        test([u for u in (0, 1, 3, 5, 9) if g[3] >> u & 1] == [1] and g[1] >> 9 & 1, "Theorem 5.1 (line 178): among 0, 1, 3, 5, 9 the only neighbour of 3 is 1; 1 is adjacent to 9", name)
        nine = pairs_of("05 08 09 24 27 28 49 57 59")
        test(sorted(used) == nine and all(used[e] == 2 for e in nine), "Theorem 5.1 (lines 183-184): each of the nine edges occurs in exactly two of the four cycles", name)
        test(total_sign == -1, "Theorem 5.1 (line 185): the signs multiply to -1", name)
        for _ in range(60):
            p, z, q = inertia(weight_matrix(g, random_weights(rng, g, -6, 6)))
            test(p + z > 3 and z + q > 3, "Theorem 5.1, a sample only: a random integer W of B or C has nn(W) > 3 and nn(-W) > 3", name)
    both = [S for S in (set(int(x) for x in row["S"].split()) for row in ROWS) if {3, 7} <= S]
    test(both == [{0, 1, 2, 3, 5, 7, 8}] and B[3] >> 8 & 1 and C[3] >> 8 & 1, "Theorem 5.1 (lines 180-181): 37 has both ends in S only in the first row; 38 is an edge of both graphs")


# ---------------------------------------------------------------- section 6
def section_6(rng: random.Random) -> None:
    for g in [h for n in range(2, 6) for h in classes(n)]:
        es = edges(g)
        if not es:
            continue
        for _ in range(4):
            keep = [e for e in es if rng.randrange(2)]
            gone = [e for e in es if e not in keep]
            if not gone:
                continue
            small = graph(len(g), keep)
            e = gone[rng.randrange(len(gone))]
            test(alpha(g) <= alpha(flip(small, *e)) <= alpha(small), "Theorem 6.2 (line 211): alpha(G) <= alpha(G' + e) <= alpha(G')", g, keep, e)
    for m in (3, 5, 7):
        for _ in range(15):
            M = [[(0, 0)] * m for _ in range(m)]
            re = im = None
            pr, pi = 1, 0
            for i in range(m):
                j = (i + 1) % m
                a, b = rng.randrange(-3, 4), rng.randrange(-3, 4)
                M[i][j], M[j][i] = (a, b), (a, -b)
                pr, pi = pr * a - pi * b, pr * b + pi * a      # P = product of W(i, i+1) around the cycle
            test(det_gauss(M) == (2 * pr, 0), "line 226: for Hermitian W, det W[V(Z)] = 2 Re(P)", m, M)


# ---------------------------------------------------------------- section 7
def in_class(g, a: int, m: int) -> bool:
    """class(a, m) of lines 231-234. The size of a largest set spanning only xy is span[xy]."""
    al, span = profile(g)
    if "class(a, 0) as printed" in PLANT:
        if not (a + 1 - m <= al <= a and (m != 0 or al == a)):
            return False
    elif not (al == a if m == 0 else a + 1 - m <= al <= a):
        return False
    return all(span[e] >= a + 1 - m for e in edges(g))


def section_7(rng: random.Random) -> None:
    pool = [g for n in range(1, 7) for g in classes(n)]
    for g in pool:
        n = len(g)
        al, critical = alpha(g), alpha_critical(g)
        for a in range(1, n + 1):
            test(in_class(g, a, 0) == (critical and al == a), "Lemma 7.1 (i): class(a, 0) = the alpha-critical graphs with alpha = a", g, a)
            for m in range(0, n + 1):
                if n == 1 or not in_class(g, a, m):
                    continue
                for v in range(n):
                    less = sub(g, [u for u in range(n) if u != v])
                    if m >= 1:
                        test(in_class(less, a, m + 1), "Lemma 7.1 (ii): P in class(a, m), m >= 1 => P - v in class(a, m + 1)", g, a, m, v)
                    elif g[v] or "Lemma 7.1 (iii) for isolated v" in PLANT:
                        test(in_class(less, a, 1), "Lemma 7.1 (iii): P in class(a, 0), v not isolated => P - v in class(a, 1)", g, a, v)
    # lines 247-252: the generation, against a test of every graph of order n
    for n in range(2, 7):
        made = set()
        for a in range(1, n + 1):
            level = [(0,)] if in_class((0,), a, n - 1) else []
            for k in range(2, n + 1):
                following = {}
                for p in level:
                    top = max(x.bit_count() for x in p)
                    for N in range(1 << (k - 1)):
                        size = N.bit_count()
                        if size < top or any(p[u].bit_count() >= size for u in bits(N)):
                            continue                       # the added vertex is to have largest degree
                        child = plus_vertex(p, N)
                        if in_class(child, a, n - k):
                            following.setdefault(canon(child), child)
                level = list(following.values())
            made |= {canon(g) for g in level if len(parts(g)) == 1}
        direct = {canon(g) for g in classes(n) if len(parts(g)) == 1 and alpha_critical(g)}
        test(made == direct, "lines 247-252: the generation finds exactly the connected alpha-critical graphs of order n", n, len(made), len(direct))
    # lines 254-261
    for P in [g for n in range(1, 6) for g in classes(n)]:
        n = len(P)
        a = alpha(P)
        count = [0] * (1 << n)
        for T in range(1, 1 << n):
            low = T & -T
            count[T] = count[T ^ low] + (P[low.bit_length() - 1] & T).bit_count()
        Msets = [T for T in range(1 << n) if count[T] == 0 and T.bit_count() == a]
        for N in range(1 << n):
            one = all(T & N for T in Msets)
            two = all(any(T & N == 1 << x for T in Msets) for x in bits(N))
            three = True
            for x, y in edges(P):
                if critical_edge(P, x, y):
                    continue
                three = three and any(count[T] == 1 and T >> x & 1 and T >> y & 1 and T.bit_count() == a and not T & N for T in range(1 << n))
            G = plus_vertex(P, N)
            test((one and two and three) == (alpha_critical(G) and alpha(G) == a),
                 "lines 254-259: conditions (1), (2), (3) iff P + v is alpha-critical with alpha = alpha(P)", P, N)
            if N and alpha_critical(G):
                test(alpha(G) == a, "line 260: alpha(P) = alpha(P + v) is necessary when v is not isolated", P, N)


# ---------------------------------------------------------------- the instruments themselves
def instruments(rng: random.Random) -> None:
    test([len(classes(n)) for n in range(1, 7)] == [1, 2, 4, 11, 34, 156], "instrument: 1, 2, 4, 11, 34, 156 graphs of order 1..6 up to isomorphism")
    for _ in range(250):
        n = rng.randrange(1, 8)
        g = random_graph(rng, n)
        X = weight_matrix(g, random_weights(rng, g, -3, 3))
        Y = [[0] * n for _ in range(n)]
        test(inertia(X) == inertia_by_congruence(X, Y), "instrument: inertia by characteristic polynomial = inertia by congruence, real")
        if n <= 5:
            for x, y in edges(g):
                Y[x][y] = rng.randrange(-2, 3)
                Y[y][x] = -Y[x][y]
            test(inertia_hermitian(X, Y) == inertia_by_congruence(X, Y), "instrument: the same for Hermitian matrices")
    for g in [h for n in range(1, 6) for h in classes(n)]:
        a, span = profile(g)
        brute = max(T.bit_count() for T in range(1 << len(g)) if not any(g[v] & T for v in bits(T)))
        test(a == brute and all((span[e] > a) == critical_edge(g, *e) for e in edges(g)),
             "instrument: alpha by one pass = alpha by all subsets; span[xy] > alpha iff alpha(G - xy) > alpha(G)")


GROUPS = [instruments, section_1, section_2, section_3, section_4, section_5, section_6, section_7]

PLANTS = [  # (switch, group to run, statement that must then fail)
    ("Fact A off by one", section_1, "Fact A (line 18): alpha <= nn(W), real W"),
    ("Fact C reversed", section_1, "Fact C (line 34): nn(W[S]) <= nn(W), real W"),
    ("Lemma 2.1 without equal alpha", section_2, "Lemma 2.1 (line 44): G' spanning in G, alpha equal, W' attains for G' => W' is a weight matrix of G and attains"),
    ("Lemma 2.4 for every edge", section_2, "Lemma 2.4 (line 56): nn(W) = alpha, e critical => weight of e not 0"),
    ("Lemma 3.1 lost factor 2", section_3, "Lemma 3.1 (lines 79, 85): det W[S] = (-1)^t w_1^2...w_t^2 * 2P"),
    ("Lemma 3.1 alpha off by one", section_3, "Lemma 3.1 (line 90): alpha(G[S]) >= k + t"),
    ("Lemma 3.1 sign (-1)^k", section_3, "Lemma 3.1 (line 71): the product along Z has the sign (-1)^(k+1)"),
    ("Theorem 5.1 l and s exchanged", section_5, "Theorem 5.1 (lines 164-167): the row is in the position of Lemma 3.1, k + t = 3, using only the twelve edges"),
    ("class(a, 0) as printed", section_7, "Lemma 7.1 (i): class(a, 0) = the alpha-critical graphs with alpha = a"),
    ("Lemma 7.1 (iii) for isolated v", section_7, "Lemma 7.1 (iii): P in class(a, 0), v not isolated => P - v in class(a, 1)"),
]


def main(argv: list[str] | None = None) -> int:
    global QUIET
    args = sys.argv[1:] if argv is None else list(argv)
    tests.clear()
    failures.clear()
    PLANT.clear()
    _profiles.clear()
    QUIET = False
    if args == ["--self-test"]:
        QUIET = True
        missed = 0
        for switch, group, name in PLANTS:
            tests.clear()
            failures.clear()
            PLANT.clear()
            PLANT.add(switch)
            group(random.Random(20261225))
            caught = failures[name]
            missed += not caught
            print(f"{'caught' if caught else 'MISSED'}  planted: {switch:32s} {caught} of {tests[name]} cases fail   [{name}]")
        PLANT.clear()
        print(f"{len(PLANTS)} planted wrong statements, {missed} missed")
        return 1 if missed else 0
    if args == ["--as-printed"]:
        PLANT.add("class(a, 0) as printed")
        section_7(random.Random(20261225))
    elif args:
        print(__doc__)
        return 2
    else:
        rng = random.Random(20261225)
        for group in GROUPS:
            group(rng)
    for name, count in tests.items():
        print(f"{count:7d} cases, {failures[name]:4d} failures   {name}")
    print(f"{len(tests)} statements, {sum(tests.values())} cases, {sum(failures.values())} failures")
    PLANT.clear()
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
