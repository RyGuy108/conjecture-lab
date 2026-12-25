#!/usr/bin/env python3
"""house_saturation_fable_check.py -- reviewer's own checker for problems/house_saturation.

Account D, model claude-fable-5-2, 2026-12-24.  Written from STATEMENT.md and PROOF.md before
reading the author's verify.py, check_lemmas.py, components.py, search.py or off-CI programs
(the modes `spot` and `descend` and the last entry of SEEDS were added after reading them; they
share no code with them).  Integers only.  Imports nothing from problems/.

Input: files of lines "S n e a-b a-b ..." (house-saturated graphs, one per isomorphism class)
printed by house_saturation_fable_gen.c.

Modes:
  labelled N            brute force over ALL labelled graphs on N <= 7 vertices (connected or not):
                        counts house-saturated graphs by number of edges, and tests 2.1 (P)/(Q).
  recheck FILE [n...]   re-verify every graph of FILE from the definition (5-subset table).
  values FILE           least number of edges per n, the formula of Theorem A, the extremal lists,
                        Theorem B for odd n.
  lemmas FILE [n...]    test every testable statement of PROOF.md on every graph of FILE and
                        every admissible choice of u.
  constructions NMAX    the graphs of Section 7 for n <= NMAX from the definition.
  orbits FILE N         sum over the classes of FILE on N vertices of N!/|Aut| by number of edges
                        (to compare with `labelled` and with the C brute force).
  random SEED COUNT NMIN NMAX   lemma tests on random house-saturated graphs.
  descend SEED STEPS NMIN NMAX  local search for house-saturated graphs with fewer edges than the
                        formula (evidence only).
  spot                  explicit graphs excluded in 3.7, 3.8, 4.8, 5.7, 6.1 - 6.3 by a named non-edge:
                        each is house-free and the named pair really creates no house.
"""
import itertools
import random
import sys
from collections import defaultdict

# ----------------------------------------------------------------------------- basics


def bits(m):
    while m:
        b = m & -m
        yield b.bit_length() - 1
        m ^= b


def popcount(m):
    return bin(m).count("1")


def from_edges(n, edges):
    adj = [0] * n
    for a, b in edges:
        assert a != b and 0 <= a < n and 0 <= b < n
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    return adj


def edge_count(adj):
    return sum(popcount(x) for x in adj) // 2


# --- house test 1: straight from the definition, by a table over all 5-vertex graphs
HOUSE_EDGES = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 2)]  # 5-cycle 0..4 and the chord 02
PAIR_POS = {}
_p = 0
for _i in range(5):
    for _j in range(_i + 1, 5):
        PAIR_POS[(_i, _j)] = _p
        _p += 1


def _house_table():
    masks = set()
    for p in itertools.permutations(range(5)):
        m = 0
        for a, b in HOUSE_EDGES:
            x, y = sorted((p[a], p[b]))
            m |= 1 << PAIR_POS[(x, y)]
        masks.add(m)
    assert len(masks) == 60  # 5!/|Aut(house)| = 120/2
    return [any(g & m == m for m in masks) for g in range(1024)]


HOUSE_TABLE = _house_table()


def has_house_def(adj, n, must=()):
    """Is there a 5-set (containing the vertices in `must`) whose induced graph contains a house?"""
    others = [v for v in range(n) if v not in must]
    for rest in itertools.combinations(others, 5 - len(must)):
        vs = tuple(must) + rest
        m = 0
        for i in range(5):
            ai = adj[vs[i]]
            for j in range(i + 1, 5):
                if ai >> vs[j] & 1:
                    m |= 1 << PAIR_POS[(i, j)]
        if HOUSE_TABLE[m]:
            return True
    return False


def is_saturated_def(adj, n):
    if has_house_def(adj, n):
        return False
    for u in range(n):
        for v in range(u + 1, n):
            if adj[u] >> v & 1:
                continue
            adj[u] |= 1 << v
            adj[v] |= 1 << u
            h = has_house_def(adj, n, (u, v))
            adj[u] &= ~(1 << v)
            adj[v] &= ~(1 << u)
            if not h:
                return False
    return True


# --- house test 2 (fast, a different algorithm): triangle x a b and 4-cycle a b c d on the edge ab
def has_house_fast(adj, n):
    for a in range(n):
        na = adj[a]
        for b in bits(na):
            for x in bits(na & adj[b]):
                for c in bits(adj[b] & ~((1 << a) | (1 << x))):
                    if adj[c] & na & ~((1 << b) | (1 << x) | (1 << c)):
                        return True
    return False


def is_saturated_fast(adj, n):
    if has_house_fast(adj, n):
        return False
    for u in range(n):
        for v in range(u + 1, n):
            if adj[u] >> v & 1:
                continue
            adj[u] |= 1 << v
            adj[v] |= 1 << u
            h = has_house_fast(adj, n)
            adj[u] &= ~(1 << v)
            adj[v] &= ~(1 << u)
            if not h:
                return False
    return True


def load(path, only_n=None):
    out = []
    with open(path) as fh:
        for line in fh:
            if not line.startswith("S "):
                continue
            parts = line.split()
            n, e = int(parts[1]), int(parts[2])
            if only_n and n not in only_n:
                continue
            edges = [tuple(int(t) for t in p.split("-")) for p in parts[3:]]
            assert len(edges) == e
            out.append((n, e, from_edges(n, edges)))
    return out


def dist_from(adj, n, u):
    d = [-1] * n
    d[u] = 0
    seen = 1 << u
    front = seen
    k = 0
    while front:
        k += 1
        nxt = 0
        for x in bits(front):
            nxt |= adj[x]
        nxt &= ~seen
        for x in bits(nxt):
            d[x] = k
        seen |= nxt
        front = nxt
    return d


def components(adj, mask):
    comps = []
    rest = mask
    while rest:
        s = rest & -rest
        seen = s
        front = s
        while front:
            x = front.bit_length() - 1
            front &= ~(1 << x)
            nw = adj[x] & mask & ~seen
            seen |= nw
            front |= nw
        comps.append(seen)
        rest &= ~seen
    return comps


def in_triangle(adj, x, y):
    return (adj[x] >> y & 1) and (adj[x] & adj[y]) != 0


# --- isomorphism (small graphs): own canonical form by brute refinement + search
def canon(adj, n):
    col = [popcount(adj[v]) for v in range(n)]
    best = [None]

    def refine(col):
        while True:
            sig = [(col[v], tuple(sorted(col[w] for w in bits(adj[v])))) for v in range(n)]
            ranks = {s: i for i, s in enumerate(sorted(set(sig)))}
            new = [ranks[s] for s in sig]
            if len(set(new)) == len(set(col)):
                return new
            col = new

    def rec(col):
        col = refine(col)
        cells = defaultdict(list)
        for v in range(n):
            cells[col[v]].append(v)
        target = None
        for c in sorted(cells):
            if len(cells[c]) > 1 and (target is None or len(cells[c]) < len(cells[target])):
                target = c
        if target is None:
            order = sorted(range(n), key=lambda v: col[v])
            posn = {v: i for i, v in enumerate(order)}
            key = tuple(sorted(tuple(sorted((posn[a], posn[b]))) for a in range(n) for b in bits(adj[a]) if a < b))
            if best[0] is None or key < best[0]:
                best[0] = key
            return
        tried = []
        for v in cells[target]:
            if any((adj[u] & ~((1 << u) | (1 << v))) == (adj[v] & ~((1 << u) | (1 << v))) for u in tried):
                continue
            tried.append(v)
            c2 = [2 * c + 1 for c in col]
            c2[v] = 2 * col[v]
            rec(c2)

    rec(col)
    return (n, best[0])


# ----------------------------------------------------------------------------- the named graphs


def tri_at(edges, v, nxt):
    edges += [(v, nxt), (v, nxt + 1), (nxt, nxt + 1)]
    return nxt + 2


def type_T(i, j, k):
    edges = [(0, 1), (0, 2), (1, 2)]
    nxt = 3
    for v, c in ((0, i), (1, j), (2, k)):
        for _ in range(c):
            nxt = tri_at(edges, v, nxt)
    return nxt, edges


def type_K(i):
    edges = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (1, 4), (2, 5), (3, 6)]
    nxt = 7
    for _ in range(i):
        nxt = tri_at(edges, 0, nxt)
    return nxt, edges


def type_B(i):
    # w=0, y=1, h=2, c=3, c'=4, x1=5, x2=6
    edges = [(0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (1, 4), (0, 5), (5, 6), (6, 1)]
    nxt = 7
    for _ in range(i):
        nxt = tri_at(edges, 2, nxt)
    return nxt, edges


def graph_F():
    # u=0, a=1, b=2, v1..v4 = 3..6
    return 7, [(0, 1), (0, 2), (1, 3), (1, 6), (2, 4), (2, 5), (3, 4), (4, 5), (5, 6)]


def graph_C5():
    return 5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)]


def graph_K4_leaves():
    return 8, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (0, 4), (1, 5), (2, 6), (3, 7)]


def graph_even(n):
    # D: h=0, g=1, r1..r3 = 2..4, l=5, and (n-6)/2 triangles at h
    assert n % 2 == 0 and n >= 6
    edges = [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (1, 4), (2, 5)]
    nxt = 6
    for _ in range((n - 6) // 2):
        nxt = tri_at(edges, 0, nxt)
    assert nxt == n
    return n, edges


def partitions3(s):
    return [(i, j, k) for i in range(s, -1, -1) for j in range(i, -1, -1) for k in range(j, -1, -1) if i + j + k == s]


def named_graphs(n):
    """dict name -> canonical form of every graph of Theorem B / Theorem A on n vertices."""
    out = {}
    if n % 2 == 1 and n >= 5:
        for (i, j, k) in partitions3((n - 3) // 2):
            nn, ed = type_T(i, j, k)
            out["T(%d,%d,%d)" % (i, j, k)] = canon(from_edges(nn, ed), nn)
    if n % 2 == 1 and n >= 7:
        nn, ed = type_K((n - 7) // 2)
        out["K(%d)" % ((n - 7) // 2)] = canon(from_edges(nn, ed), nn)
        nn, ed = type_B((n - 7) // 2)
        out["B(%d)" % ((n - 7) // 2)] = canon(from_edges(nn, ed), nn)
    if n == 7:
        nn, ed = graph_F()
        out["F"] = canon(from_edges(nn, ed), nn)
    if n == 5:
        nn, ed = graph_C5()
        out["C5"] = canon(from_edges(nn, ed), nn)
    if n == 8:
        nn, ed = graph_K4_leaves()
        out["K4+4leaves"] = canon(from_edges(nn, ed), nn)
    return out


def formula(n):
    if n == 5:
        return 5
    if n == 8:
        return 10
    return (3 * (n - 1) + 1) // 2


# ----------------------------------------------------------------------------- 2.1 (P) and (Q)


def cond_P(adj, n, u, v):
    for x in bits(adj[u] & ~(1 << v)):
        for y in bits(adj[x] & ~((1 << u) | (1 << v))):
            for z in bits(adj[y] & adj[v] & ~((1 << u) | (1 << x))):
                # path u x y z v ; chords uy, uz, xz, xv, yv
                if (adj[u] >> y & 1) or (adj[u] >> z & 1) or (adj[x] >> z & 1) or (adj[x] >> v & 1) or (adj[y] >> v & 1):
                    return True
    return False


def cond_Q(adj, n, u, v):
    for t in bits(adj[u] & adj[v]):
        for p in bits(adj[u] & ~((1 << t) | (1 << v))):
            if adj[p] & adj[v] & ~((1 << t) | (1 << u)):
                return True
    return False


# ----------------------------------------------------------------------------- lemma tests


class Fail(Exception):
    pass


STATS = defaultdict(int)


def need(cond, what):
    if not cond:
        raise Fail(what)


def setup(adj, n, u):
    d = dist_from(adj, n, u)
    need(all(0 <= x <= 3 for x in d), "2.2: connected and distance <= 3 from u")
    L = [0, 0, 0, 0]
    for x in range(n):
        L[d[x]] |= 1 << x
    up = [0] * n
    lev = [0] * n
    for x in range(n):
        if x == u:
            continue
        up[x] = popcount(adj[x] & L[d[x] - 1])
        lev[x] = popcount(adj[x] & L[d[x]])
    S2 = [2 * up[x] + lev[x] - 3 for x in range(n)]  # 2 S(x)
    S2[u] = 0
    sum2 = sum(S2[x] for x in range(n) if x != u)
    need(sum2 == 2 * edge_count(adj) - 3 * (n - 1), "2.4: Sum = e - 3(n-1)/2")
    W = 0
    for x in bits(L[2]):
        if up[x] == 1 and lev[x] == 0:
            W |= 1 << x
            need(S2[x] == -1, "2.4: S = -1/2 on W")
        else:
            need(S2[x] >= 0, "2.4: S >= 0 on V_2 - W")
    return d, L, up, lev, S2, sum2, W


def check_2_2(adj, n):
    need(len(components(adj, (1 << n) - 1)) == 1, "2.2 connected")
    for u in range(n):
        d = dist_from(adj, n, u)
        for v in range(u + 1, n):
            need(d[v] <= 3, "2.2 distance <= 3")
            if adj[u] >> v & 1:
                continue
            need(cond_P(adj, n, u, v) or cond_Q(adj, n, u, v), "2.1 (P) or (Q) at every non-edge")
            if d[v] == 3:
                ok = False
                for s in bits(adj[u]):
                    for t in bits(adj[s] & adj[v]):
                        if in_triangle(adj, u, s) or in_triangle(adj, s, t) or in_triangle(adj, t, v):
                            ok = True
                need(ok, "2.2 distance 3: a path with an edge in a triangle")


def check_case1(adj, n, u, iso_name):
    """minimum degree 1, u a leaf."""
    d, L, up, lev, S2, sum2, W = setup(adj, n, u)
    a = adj[u].bit_length() - 1
    V2, V3 = L[2], L[3]
    need(S2[a] == -1, "3: S(a) = -1/2")
    need(all(up[x] == 1 for x in bits(V2)), "3: up = 1 on V_2")
    # 3.1
    leaves = [x for x in range(n) if popcount(adj[x]) == 1]
    for p, q in itertools.combinations(leaves, 2):
        ap, aq = adj[p].bit_length() - 1, adj[q].bit_length() - 1
        need(ap != aq and (adj[ap] >> aq & 1), "3.1 leaves have different, adjacent neighbours")
    need(len(leaves) <= 4, "3.1 at most four leaves")
    # 3.2 (i)
    for w in bits(V2):
        ok = False
        for y in bits(V2 & ~(1 << w)):
            if adj[y] & adj[w] & (V2 | V3) & ~(1 << y) & ~(1 << w):
                ok = True
        need(ok, "3.2(i) 4-cycle a y z w")
    # 3.2 (ii)
    for x in bits(V3):
        alpha = any(adj[z] & V2 for z in bits(adj[x] & V2))
        beta = any(adj[z] & adj[x] & V3 for z in bits(adj[x] & V2))
        need(alpha or beta, "3.2(ii) alpha or beta")
    # 3.3, 3.4
    comps2 = components(adj, V2)
    m3 = 0
    k3 = []
    for c in comps2:
        size = popcount(c)
        ne = sum(popcount(adj[x] & c) for x in bits(c)) // 2
        need((size, ne) in ((1, 0), (2, 1), (3, 3)), "3.3 components of G[V_2] are K1, K2, K3")
        need(size != 1, "3.4 no component K1 (W empty)")
        if size == 2:
            z, z2 = list(bits(c))
            need(adj[z] & adj[z2] & V3, "3.3 a component K2 has a common child")
        if size == 3:
            m3 += 1
            k3.append(c)
    need(W == 0, "3.4 W empty")
    need(sum(S2[x] for x in bits(V2)) == 3 * m3, "3.4 total S on V_2 = 3/2 per K3")
    # 3.5
    comps3 = components(adj, V3)
    s2 = []
    for K in comps3:
        size = popcount(K)
        eK = sum(popcount(adj[x] & K) for x in bits(K)) // 2
        cyc = eK - size + 1
        val = sum(S2[x] for x in bits(K))
        need(val == sum(2 * up[x] - 1 for x in bits(K)) - 2 + 2 * cyc, "3.5 formula")
        if size == 1 and up[K.bit_length() - 1] == 1:
            need(val == -1 and popcount(adj[K.bit_length() - 1]) == 1, "3.5 single vertex k=1 is a leaf, s = -1/2")
        else:
            need(val >= 0, "3.5 s(K) >= 0")
        if any(up[x] >= 2 for x in bits(K)):
            need(val >= 1, "3.5 s(K) >= 1/2 if some k >= 2")
        s2.append(val)
    # 3.6
    l3 = [x for x in bits(V3) if popcount(adj[x]) == 1]
    hang = [adj[x].bit_length() - 1 for x in l3]
    if l3:
        need(len(set(hang)) == len(hang), "3.6 at most one leaf on each vertex")
        need(any(all(c >> z & 1 for z in hang) for c in k3), "3.6 leaves hang on one component K3 of G[V_2]")
    need(len(l3) <= 3, "3.7 l <= 3")
    need(V2 != 0, "3.7 V_2 not empty")
    # 3.7, 3.8
    if iso_name == "K4+4leaves":
        need(sum2 == -1, "3.7 K4 with four leaves has Sum = -1/2")
    else:
        need(sum2 >= 0, "3.7 Sum >= 0 unless K4 with four leaves")
    if sum2 == 0:
        need(iso_name is not None and iso_name.startswith("K("), "3.8 Sum = 0 gives type K")
        need(m3 == 1 and len(l3) == 2, "3.8 Sum = 0: m_3 = 1 and l = 2")
    STATS["case1 (G,u) pairs"] += 1


def sides(adj, a, b, V2):
    A = V2 & adj[a] & ~adj[b]
    B = V2 & adj[b] & ~adj[a]
    M = V2 & adj[a] & adj[b]
    return A, B, M


def check_case2(adj, n, u, iso_name):
    """minimum degree 2, u of degree 2 in a triangle u a b."""
    d, L, up, lev, S2, sum2, W = setup(adj, n, u)
    a, b = list(bits(adj[u]))
    need(adj[a] >> b & 1, "case 2: a, b adjacent")
    V2, V3 = L[2], L[3]
    A, B, M = sides(adj, a, b, V2)
    need(S2[a] == 0 and S2[b] == 0, "4: S(a) = S(b) = 0")
    # 4.1
    for y in bits(B | M):
        need(adj[y] & (A | M) == 0, "4.1 no edge between B+M and A+M")
    for mm in bits(M):
        need(adj[mm] & V2 == 0 and S2[mm] == 1, "4.1 M: no neighbour in V_2, S = 1/2")
    need(W & M == 0, "4.1 W has no vertex in M")
    big = [x for x in bits(V3) if up[x] >= 2]
    small = [x for x in bits(V3) if up[x] == 1]
    for x in small:
        need(lev[x] >= 1, "4: small has t >= 1")
    # 4.2
    beta = {}
    for w in bits(W):
        beta[w] = sum(1 for c in big if adj[c] >> w & 1)
        need(beta[w] >= 1, "4.2 every w in W has a big child")
    side = {}
    for x in bits(A):
        side[x] = 0
    for x in bits(B):
        side[x] = 1
    # 4.3
    if M == 0:
        for w in bits(W):
            ok = any(any(side[y] == side[w] for y in bits(adj[c] & V2 & ~(1 << w))) for c in bits(adj[w] & V3))
            need(ok, "4.3 M empty: w has a child with another upper neighbour on its side")
    # 4.4
    kW = {c: popcount(adj[c] & W) for c in big}
    ko = {c: up[c] - kW[c] for c in big}
    ec = {c: 2 * ko[c] + kW[c] + lev[c] - 3 for c in big}
    P = []
    for c in big:
        need(S2[c] == kW[c] + ec[c], "4.4 2S(c) = k_W + e(c)")
        need(ec[c] >= -1, "4.4 e(c) >= -1")
        isP = (ko[c] == 0 and kW[c] == 2 and lev[c] == 0)
        need((ec[c] == -1) == isP, "4.4 e(c) = -1 exactly for type P")
        if isP:
            need(popcount(adj[c]) == 2, "4.4 type P has degree 2")
            P.append(c)
    m = len(P)
    R = popcount(M) + sum(lev[x] - 1 for x in bits(V2 & ~W & ~M)) + sum(lev[x] - 1 for x in small)
    need(all(lev[x] >= 1 for x in bits(V2 & ~W & ~M)), "4.4 lev >= 1 on V_2 - W - M")
    Ep = sum(ec[c] for c in big if c not in P)
    need(R >= 0 and Ep >= 0, "4.4 R, E' >= 0")
    need(sum2 == R + Ep + sum(beta[w] - 1 for w in bits(W)) - m, "4.4 first formula for 2 Sum")
    for c1, c2 in itertools.combinations(P, 2):
        need(adj[c1] & adj[c2], "4.4 two type P vertices have a common neighbour")
    WP = 0
    for c in P:
        WP |= adj[c]
    need(WP & ~W == 0, "4.4 W_P inside W")
    need(popcount(WP) <= m + 1, "4.4 |W_P| <= m + 1")
    if popcount(WP) == m + 1 and m >= 1:
        need(len(set(adj[c] for c in P)) == m, "4.4 equality only for a star without repeated edges")
        if m >= 2:
            common = W
            for c in P:
                common &= adj[c]
            need(popcount(common) == 1, "4.4 equality only for a star")
    I = sum(1 for w in bits(WP) for c in big if (adj[c] >> w & 1) and c not in P)
    I += sum(beta[w] - 1 for w in bits(W & ~WP))
    need(I >= 0, "4.4 I >= 0")
    need(sum2 == R + Ep + I + m - popcount(WP), "4.4 (1)")
    need(sum2 >= -1, "4.4 (1) >= -1")
    # 4.5
    for c1 in P:
        for c2 in P:
            if c1 == c2 or adj[c1] == adj[c2]:
                continue
            y = adj[c1] & adj[c2]
            w1 = (adj[c1] & ~y).bit_length() - 1
            STATS["4.5 hypothesis (ordered pairs)"] += 1
            need(any((adj[c] >> w1 & 1) and c not in P for c in big), "4.5 w1 has a big child not of type P")
    # 4.6
    if M == 0:
        for c in P:
            w, y = list(bits(adj[c]))
            STATS["4.6 hypothesis"] += 1
            need(any((adj[c2] & adj[c]) and c2 != c for c2 in big), "4.6 w or y has a big child other than c")
    # 4.7
    need(sum2 >= 0, "4.7 Sum >= 0")
    # 4.8
    if sum2 == 0:
        need(popcount(WP) == m and R == 0 and Ep == 0 and I == 0, "4.8 (ii) impossible, so (i)")
        need(M == 0, "4.8(i) M empty")
        need(m in (0, 2), "4.8(i) m is 0 or 2")
        need(W == WP, "4.8(i.1) W = W_P")
        if m == 2:
            need(adj[P[0]] == adj[P[1]], "4.8(i) the two type P vertices have the same neighbourhood")
            need(iso_name is not None and iso_name.startswith("B(") and iso_name != "B(0)", "4.8(i.3) type B(i), i >= 1")
        else:
            need(iso_name is not None and iso_name.startswith("T("), "4.8(i.2) type T")
    STATS["case2 (G,u) pairs"] += 1


def comp_shape(adj, K, up, lev, W, V2):
    """Name of the component K of G[V_3] in the lists of 5.3 (b), (c), or None."""
    vs = list(bits(K))
    kW = {x: popcount(adj[x] & W) for x in vs}
    ko = {x: up[x] - kW[x] for x in vs}
    typ = {x: (ko[x], kW[x]) for x in vs}
    eK = sum(popcount(adj[x] & K) for x in vs) // 2
    if len(vs) == 1:
        x = vs[0]
        return {(1, 1): "S1", (2, 0): "K1", (1, 2): "K2"}.get(typ[x])
    if len(vs) == 2 and eK == 1:
        x, y = vs
        ts = sorted((typ[x], typ[y]))
        if ts == [(1, 0), (1, 0)]:
            return "S2"
        if ts == [(1, 0), (1, 1)]:
            return "K3"
        if ts == [(0, 2), (0, 2)] and popcount(adj[x] & adj[y] & W) == 1:
            return "K4"
        return None
    if len(vs) == 3 and eK == 2:
        mid = [x for x in vs if popcount(adj[x] & K) == 2][0]
        ends = [x for x in vs if x != mid]
        if all(typ[x] == (1, 0) for x in vs):
            return "K7"
        for x, y2 in (ends, ends[::-1]):
            if typ[x] == (1, 0) and typ[mid] == (0, 1) and typ[y2] == (0, 2) and (adj[mid] & W & adj[y2]):
                return "K5"
        return None
    if len(vs) == 4 and eK == 3:
        degs = sorted(popcount(adj[x] & K) for x in vs)
        if degs != [1, 1, 2, 2]:
            return None
        ends = [x for x in vs if popcount(adj[x] & K) == 1]
        mids = [x for x in vs if popcount(adj[x] & K) == 2]
        if all(typ[x] == (1, 0) for x in ends) and all(typ[x] == (0, 1) for x in mids) and (adj[mids[0]] & W) == (adj[mids[1]] & W):
            return "K6"
        return None
    return None


def check_case3(adj, n, u, iso_name):
    """minimum degree 2, no vertex of degree 2 in a triangle, u of degree 2."""
    d, L, up, lev, S2, sum2, W = setup(adj, n, u)
    a, b = list(bits(adj[u]))
    need(not (adj[a] >> b & 1), "case 3: a, b not adjacent")
    V1, V2, V3 = L[1], L[2], L[3]
    A, B, M = sides(adj, a, b, V2)
    need(S2[a] == -1 and S2[b] == -1, "5: S(a) = S(b) = -1/2")

    def alpha(x):
        for z in bits(adj[x] & V2):
            for y in bits(adj[z] & V2):
                if adj[y] & adj[z] & V1:
                    return True
        return False

    def beta(x):
        return any(adj[z] & adj[x] for z in bits(adj[x] & V2))

    # 5.1
    for x in bits(V3):
        al, be = alpha(x), beta(x)
        need(al or be, "5.1 alpha or beta")
        if be:
            need(popcount(adj[x]) >= 3, "5.1 beta gives d(x) >= 3")
    # 5.2
    for mm in bits(M):
        need(adj[mm] & V2 == 0, "5.2 a vertex of M has no neighbour in V_2")
    need(popcount(M) != 1, "5.2 |M| != 1")
    # 5.3
    comps3 = components(adj, V3)
    for w in bits(W):
        need(adj[w] & V3, "5.3 every w in W has a child")
    kW = {x: popcount(adj[x] & W) for x in bits(V3)}
    ko = {x: up[x] - kW[x] for x in bits(V3)}
    net2 = []
    shapes = []
    for K in comps3:
        vs = list(bits(K))
        eK = sum(popcount(adj[x] & K) for x in vs) // 2
        cyc = eK - len(vs) + 1
        touching = [w for w in bits(W) if adj[w] & K]
        coin = sum(popcount(adj[w] & K) - 1 for w in touching)
        val = sum(S2[x] for x in vs) - len(touching)
        f2 = {x: 2 * ko[x] + kW[x] - 1 for x in vs}
        need(val == sum(f2.values()) - 2 + 2 * cyc + coin, "5.3 (2)")
        for x in vs:
            need(f2[x] >= (0 if ko[x] == 0 else 1), "5.3 f >= 0, f >= 1/2 if k_o >= 1")
            if ko[x] == 0:
                # (a)
                ok = any((adj[z] & adj[x] & K) for z in bits(adj[x] & W))
                need(ok, "5.3(a) k_o = 0: beta with z in W and r in K")
                need(popcount(adj[x]) >= 3 and coin >= 1, "5.3(a) d(x) >= 3 and coin >= 1")
        sh = comp_shape(adj, K, up, lev, W, V2)
        need(val >= 0, "5.3(b) net >= 0")
        need((val == 0) == (sh in ("S1", "S2")), "5.3(b) net = 0 exactly for S1, S2 (got %s, net2=%d)" % (sh, val))
        need((val == 1) == (sh in ("K1", "K2", "K3", "K4", "K5", "K6", "K7")), "5.3(c) net = 1/2 exactly for K1..K7 (got %s, net2=%d)" % (sh, val))
        if sh:
            STATS["5.3 shape " + sh] += 1
        elif val == 2:
            STATS["5.3 net = 1 components"] += 1
        net2.append(val)
        shapes.append(sh)
    E2 = sum(S2[x] for x in bits(V2 & ~W)) + sum(net2)  # 2E
    touch = {w: sum(1 for K in comps3 if adj[w] & K) for w in bits(W)}
    need(sum2 == -2 + E2 + sum(touch[w] - 1 for w in bits(W)), "5.3 (3)")
    # 5.4
    if M == 0:
        need(any(adj[x] & B for x in bits(A)), "5.4 M empty: an edge between A and B")
    side = {}
    par = {}
    for x in bits(A):
        side[x], par[x] = 0, a
    for x in bits(B):
        side[x], par[x] = 1, b
    if M == 0:
        # 5.5 (a)
        for x in bits(V3):
            ups = list(bits(adj[x] & V2))
            for z in ups:
                for z2 in ups:
                    if z == z2 or side[z] != side[z2]:
                        continue
                    STATS["5.5(a) hypothesis"] += 1
                    p = par[z]
                    bad = (adj[z] & adj[x] & ~(1 << z2)) | (adj[z] & adj[p] & ~(1 << z2))
                    need(bad == 0, "5.5(a) only z' is adjacent to z and x, or to z and the parent")
                    need(adj[z] & V2 & (A if side[z] == 0 else B) & ~(1 << z2) == 0, "5.5(a) z has no neighbour on its side but z'")
        # 5.5 (b)
        for w in bits(W):
            ok = any(any(side[y] == side[w] for y in bits(adj[c] & V2 & ~(1 << w))) for c in bits(adj[w] & V3))
            need(ok, "5.5(b) w has a child with another upper neighbour on its side")
        # 5.5 (c)
        comps2 = components(adj, V2)
        sameside_pairs = []
        for c in comps2:
            if popcount(c) == 2:
                v, y = list(bits(c))
                if side[v] == side[y]:
                    sameside_pairs.append((v, y))
                    STATS["5.5(c) hypothesis"] += 1
                    cc = adj[v] & adj[y] & V3
                    need(cc, "5.5(c) common child")
                    need(any(popcount(adj[t]) >= 3 for t in bits(cc)), "5.5(c) d(t) >= 3")
        # 5.6
        for K, sh in zip(comps3, shapes):
            vs = list(bits(K))
            if sh == "S1":
                x = vs[0]
                z1, z2 = list(bits(adj[x] & V2))
                need(side[z1] != side[z2], "5.6(a) S1: upper neighbours on different sides")
                need(popcount(adj[x]) == 2 and alpha(x) and not beta(x), "5.6 S1: degree 2, alpha, not beta")
            if sh == "S2":
                x, x2 = vs
                z = (adj[x] & V2).bit_length() - 1
                z2 = (adj[x2] & V2).bit_length() - 1
                need(z != z2, "5.6(b) S2: z != z'")
                for q in (z, z2):
                    need(adj[q] & V2 & (A if side[q] == 0 else B), "5.6(b) S2: z has a neighbour in V_2 on its side")
                need(not ((adj[z] >> z2 & 1) and side[z] == side[z2]), "5.6(b) S2: z, z' not adjacent on one side")
                need(popcount(adj[x]) == 2 and popcount(adj[x2]) == 2, "5.6 S2: degree 2")
        for w in bits(W):
            need(any((adj[w] & K) and v2 >= 1 for K, v2 in zip(comps3, net2)), "5.6(c) w has a child in a component with net >= 1/2")
        if all(v2 <= 1 for v2 in net2):
            need(not sameside_pairs, "5.6(d) nets <= 1/2: no component {v,y} of G[V_2] on one side")
    # 5.7
    if iso_name == "C5":
        need(sum2 == -2, "5.7 C5 has Sum = -1")
    else:
        need(E2 >= 2, "5.7 E >= 1 unless C5")
        need(sum2 >= 0, "5.7 Sum >= 0 unless C5")
    if sum2 == 0:
        need(iso_name in ("B(0)", "F"), "6 Sum = 0 in Case 3 only for B(0) and F")
        need(E2 == 2 and all(touch[w] == 1 for w in touch), "6 E = 1 and touch = 1")
    STATS["case3 (G,u) pairs"] += 1


def isomorphic(g, h, n):
    """Exact isomorphism test by backtracking (degrees and neighbour degrees as a filter)."""
    if len(h) != n or edge_count(g) != edge_count(h):
        return False

    def inv(a, v):
        return (popcount(a[v]), tuple(sorted(popcount(a[w]) for w in bits(a[v]))))

    ig = [inv(g, v) for v in range(n)]
    ih = [inv(h, v) for v in range(n)]
    if sorted(ig) != sorted(ih):
        return False
    # order: a breadth-first order of g, so that each vertex is tied to earlier ones
    order = []
    seen = 0
    for start in sorted(range(n), key=lambda v: -popcount(g[v])):
        if seen >> start & 1:
            continue
        queue = [start]
        seen |= 1 << start
        while queue:
            v = queue.pop(0)
            order.append(v)
            for w in bits(g[v] & ~seen):
                seen |= 1 << w
                queue.append(w)
    image = {}
    used = [0]

    def go(i):
        if i == n:
            return True
        v = order[i]
        for x in range(n):
            if used[0] >> x & 1 or ih[x] != ig[v]:
                continue
            if all(bool(g[v] >> w & 1) == bool(h[x] >> y & 1) for w, y in image.items()):
                image[v] = x
                used[0] |= 1 << x
                if go(i + 1):
                    return True
                del image[v]
                used[0] &= ~(1 << x)
        return False

    return go(0)


def named_adj(n):
    """dict name -> adjacency of every graph of Theorem B / Theorem A on n vertices."""
    out = {}
    if n % 2 == 1 and n >= 5:
        for (i, j, k) in partitions3((n - 3) // 2):
            out["T(%d,%d,%d)" % (i, j, k)] = from_edges(*type_T(i, j, k))
    if n % 2 == 1 and n >= 7:
        out["K(%d)" % ((n - 7) // 2)] = from_edges(*type_K((n - 7) // 2))
        out["B(%d)" % ((n - 7) // 2)] = from_edges(*type_B((n - 7) // 2))
    if n == 7:
        out["F"] = from_edges(*graph_F())
    if n == 5:
        out["C5"] = from_edges(*graph_C5())
    if n == 8:
        out["K4+4leaves"] = from_edges(*graph_K4_leaves())
    return out


def check_graph(adj, n, names):
    """All tests for one house-saturated graph on n >= 5 vertices.  Returns list of failures."""
    fails = []
    e = edge_count(adj)
    key = None
    name = None
    degs = [popcount(x) for x in adj]
    dmin = min(degs)
    if 2 * e <= 3 * (n - 1):          # every named graph has at most 3(n-1)/2 edges
        for nm, other in names.items():
            if isomorphic(adj, other, n):
                name = nm
    try:
        check_2_2(adj, n)
        # Theorem A
        if name not in ("C5", "K4+4leaves"):
            need(2 * e >= 3 * (n - 1), "Theorem A: e >= 3(n-1)/2")
        if 2 * e == 3 * (n - 1):
            need(name is not None, "Theorem B / Sum = 0: the graph has type T, K, B or is F")
        if dmin >= 3:
            STATS["graphs with minimum degree >= 3"] += 1
    except Fail as f:
        fails.append(("global", str(f)))
    if dmin == 1:
        STATS["graphs in Case 1"] += 1
        for u in range(n):
            if degs[u] == 1:
                try:
                    check_case1(adj, n, u, name)
                except Fail as f:
                    fails.append((u, str(f)))
    elif dmin == 2:
        tri = [u for u in range(n) if degs[u] == 2 and (adj[list(bits(adj[u]))[0]] >> list(bits(adj[u]))[1] & 1)]
        if tri:
            STATS["graphs in Case 2"] += 1
            for u in tri:
                try:
                    check_case2(adj, n, u, name)
                except Fail as f:
                    fails.append((u, str(f)))
        else:
            STATS["graphs in Case 3"] += 1
            for u in range(n):
                if degs[u] == 2:
                    try:
                        check_case3(adj, n, u, name)
                    except Fail as f:
                        fails.append((u, str(f)))
    return fails


def edges_of(adj, n):
    return [(a, b) for a in range(n) for b in bits(adj[a]) if a < b]


# ----------------------------------------------------------------------------- modes


def mode_labelled(N):
    pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]
    counts = defaultdict(int)
    disconnected = 0
    pq_tested = 0
    total_free = 0
    for mask in range(1 << len(pairs)):
        adj = [0] * N
        for idx, (i, j) in enumerate(pairs):
            if mask >> idx & 1:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
        if has_house_fast(adj, N):
            continue
        total_free += 1
        sat = True
        for (i, j) in pairs:
            if adj[i] >> j & 1:
                continue
            adj[i] |= 1 << j
            adj[j] |= 1 << i
            h = has_house_fast(adj, N)
            adj[i] &= ~(1 << j)
            adj[j] &= ~(1 << i)
            if N <= 6:
                h2 = cond_P(adj, N, i, j) or cond_Q(adj, N, i, j)
                pq_tested += 1
                if h != h2:
                    print("2.1 FAILS", N, edges_of(adj, N), i, j)
                    return 1
            if not h:
                sat = False
                if N > 6:
                    break
        if sat:
            assert is_saturated_def(adj, N), "the two house tests disagree"
            counts[bin(mask).count("1")] += 1
            if len(components(adj, (1 << N) - 1)) != 1:
                disconnected += 1
    print("labelled N=%d: house-free labelled graphs %d; house-saturated labelled graphs by edges: %s; disconnected ones: %d; (P)/(Q) tests agreeing: %d"
          % (N, total_free, dict(sorted(counts.items())), disconnected, pq_tested))
    return 0


def mode_recheck(path, only):
    graphs = load(path, only)
    bad = 0
    seen = set()
    for n, e, adj in graphs:
        if not is_saturated_def(adj, n):
            bad += 1
            print("NOT saturated by the definition:", n, edges_of(adj, n))
        if is_saturated_fast(adj, n) is not True:
            bad += 1
        k = canon(adj, n) if n <= 11 else None
        if k is not None:
            if k in seen:
                bad += 1
                print("duplicate class", n, edges_of(adj, n))
            seen.add(k)
    print("recheck %s n=%s: %d graphs, %d failures" % (path, sorted(only) if only else "all", len(graphs), bad))
    return 1 if bad else 0


def mode_values(path):
    graphs = load(path)
    by_n = defaultdict(list)
    for n, e, adj in graphs:
        by_n[n].append((e, adj))
    rc = 0
    for n in sorted(by_n):
        if n < 5:
            continue
        emin = min(e for e, _ in by_n[n])
        ext = [adj for e, adj in by_n[n] if e == emin]
        line = "n=%d: %d saturated graphs, least edges %d, formula %d %s; %d graphs with the least number" % (
            n, len(by_n[n]), emin, formula(n), "OK" if emin == formula(n) else "MISMATCH", len(ext))
        if emin != formula(n):
            rc = 1
        names = named_graphs(n)
        below = [adj for e, adj in by_n[n] if 2 * e < 3 * (n - 1)]
        exc = sorted(nm for nm, k in names.items() for adj in below if canon(adj, n) == k)
        line += "; graphs with e < 3(n-1)/2: %d %s" % (len(below), exc)
        if len(below) != len(exc) or any(x not in ("C5", "K4+4leaves") for x in exc):
            rc = 1
            line += " THEOREM A FAILS"
        if n % 2 == 1 and n >= 7:
            tb = [adj for e, adj in by_n[n] if 2 * e == 3 * (n - 1)]
            keys = set(canon(adj, n) for adj in tb)
            want = {k: nm for nm, k in names.items()}
            p = len(partitions3((n - 3) // 2))
            expect = p + 2 + (1 if n == 7 else 0)
            ok = keys == set(want) and len(tb) == len(keys) == expect and len(want) == expect
            line += "; Theorem B: %d graphs with 3(n-1)/2 edges, expected p+2%s = %d: %s %s" % (
                len(tb), "+1" if n == 7 else "", expect, "OK" if ok else "MISMATCH", sorted(want[k] for k in keys if k in want))
            if not ok:
                rc = 1
        print(line)
    return rc


def run_lemmas(graphs, label):
    nfail = 0
    cache = {}
    for n, e, adj in graphs:
        if n < 5:
            continue
        if n not in cache:
            cache[n] = named_adj(n)
        fails = check_graph(adj, n, cache[n])
        if fails:
            nfail += 1
            if nfail <= 20:
                print("FAIL n=%d e=%d edges=%s: %s" % (n, e, edges_of(adj, n), fails[:5]))
        STATS["graphs tested"] += 1
    print("lemmas %s: %d graphs with a failure" % (label, nfail))
    for k in sorted(STATS):
        print("   %-45s %d" % (k, STATS[k]))
    return 1 if nfail else 0


def mode_constructions(nmax):
    rc = 0
    count = 0

    def test(name, n, edges, want_edges):
        nonlocal rc, count
        adj = from_edges(n, edges)
        ok = len(edges) == want_edges and edge_count(adj) == want_edges and is_saturated_fast(adj, n)
        if n <= 13:
            ok = ok and is_saturated_def(adj, n)
        count += 1
        if not ok:
            rc = 1
            print("CONSTRUCTION FAILS:", name, n)

    test("C5", *graph_C5(), 5)
    test("K4+4leaves", *graph_K4_leaves(), 10)
    test("F", *graph_F(), 9)
    for n in range(5, nmax + 1):
        if n % 2 == 0:
            nn, ed = graph_even(n)
            test("even", nn, ed, (3 * n - 2) // 2)
            assert (3 * n - 2) // 2 == (3 * (n - 1) + 1) // 2
        else:
            for (i, j, k) in partitions3((n - 3) // 2):
                nn, ed = type_T(i, j, k)
                assert nn == n
                test("T", nn, ed, 3 * (n - 1) // 2)
            if n >= 7:
                nn, ed = type_K((n - 7) // 2)
                assert nn == n
                test("K", nn, ed, 3 * (n - 1) // 2)
                nn, ed = type_B((n - 7) // 2)
                assert nn == n
                test("B", nn, ed, 3 * (n - 1) // 2)
            # 7.6: pairwise non-isomorphic, by the invariant (sorted degrees, number of triangles)
            fam = [type_T(i, j, k) for (i, j, k) in partitions3((n - 3) // 2)]
            if n >= 7:
                fam += [type_K((n - 7) // 2), type_B((n - 7) // 2)]
            if n == 7:
                fam.append(graph_F())
            inv = set()
            for nn, ed in fam:
                adj = from_edges(nn, ed)
                tri = sum(popcount(adj[a] & adj[b]) for a, b in ed) // 3
                inv.add((tuple(sorted(popcount(x) for x in adj)), tri))
            p = len(partitions3((n - 3) // 2))
            expect = p + (2 if n >= 7 else 0) + (1 if n == 7 else 0)
            if len(inv) != expect or len(fam) != expect:
                rc = 1
                print("7.6 count fails at n =", n)
            if n <= 13:
                names = named_graphs(n)
                if len(set(names.values())) != len(names):
                    rc = 1
                    print("7.6 canonical forms coincide at n =", n)
    print("constructions up to n=%d: %d graphs tested from the definition, %s" % (nmax, count, "all house-saturated with the stated number of edges" if rc == 0 else "FAILURES"))
    return rc


def automorphisms(adj, n):
    cnt = 0
    deg = [popcount(x) for x in adj]
    edges = edges_of(adj, n)
    for p in itertools.permutations(range(n)):
        if any(deg[p[v]] != deg[v] for v in range(n)):
            continue
        if all(adj[p[a]] >> p[b] & 1 for a, b in edges):
            cnt += 1
    return cnt


def mode_orbits(path, N):
    graphs = load(path, {N})
    fact = 1
    for i in range(2, N + 1):
        fact *= i
    counts = defaultdict(int)
    for n, e, adj in graphs:
        counts[e] += fact // automorphisms(adj, n)
    print("orbits N=%d: %d classes; labelled house-saturated graphs by edges: %s" % (N, len(graphs), dict(sorted(counts.items()))))
    return 0


# seeds that plant the configurations of 4.5 and of the components K3..K6 of 5.3(c); (edges, protected)
SEEDS = [
    # Case 2, two type P vertices with different neighbourhoods: u=0, a=1, b=2, w1=3, y=4, w2=5, c1=6, c2=7
    ([(0, 1), (0, 2), (1, 2), (1, 3), (1, 4), (1, 5), (3, 6), (4, 6), (4, 7), (5, 7)], (0, 3, 4, 5, 6, 7)),
    # the same with w2 on the side of b
    ([(0, 1), (0, 2), (1, 2), (1, 3), (1, 4), (2, 5), (3, 6), (4, 6), (4, 7), (5, 7)], (0, 3, 4, 5, 6, 7)),
    # Case 2, one type P vertex: w=3, y=4, c=5
    ([(0, 1), (0, 2), (1, 2), (1, 3), (1, 4), (3, 5), (4, 5)], (0, 3, 4, 5)),
    # Case 3, K4: u=0, a=1, b=2, w0=3, w1=4, w2=5, x=6, x'=7
    ([(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (3, 6), (4, 6), (3, 7), (5, 7), (6, 7)], (0, 3, 4, 5, 6, 7)),
    # Case 3, K5: z=3, w0=4, w1=5, x=6, y=7, y'=8
    ([(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (3, 6), (4, 7), (4, 8), (5, 8), (6, 7), (7, 8)], (0, 4, 5, 6, 7, 8)),
    # Case 3, K6: z=3, z'=4, w0=5, x=6, y=7, y'=8, x'=9
    ([(0, 1), (0, 2), (1, 3), (2, 4), (1, 5), (3, 6), (5, 7), (5, 8), (4, 9), (6, 7), (7, 8), (8, 9)], (0, 5, 6, 7, 8, 9)),
    # Case 3, K3: z=3, z'=4, w=5, x=6, x'=7
    ([(0, 1), (0, 2), (1, 3), (2, 4), (2, 5), (3, 6), (4, 7), (5, 7), (6, 7)], (0, 5, 6, 7)),
    # Case 3, a 4-cycle u a m b and a 5-cycle
    ([(0, 1), (0, 2), (1, 3), (2, 3), (1, 4), (4, 5), (5, 2)], (0, 3)),
    # Case 1, K4 with leaves
    ([(0, 1), (1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4), (2, 5)], (0, 5)),
    # the one house-saturated graph on at most 14 vertices in which the hypothesis of 4.5 holds
    # (found by the complete enumeration for n = 14; it is the graph of offci/lemma_4_5_graph.txt)
    ([(0, 1), (0, 2), (1, 2), (1, 3), (1, 4), (2, 5), (3, 6), (4, 6), (3, 7), (5, 7), (1, 8), (2, 8), (3, 9), (4, 10), (5, 10),
      (9, 10), (4, 11), (5, 11), (9, 11), (10, 11), (1, 12), (2, 12), (3, 13), (4, 13)], tuple(range(14))),
]


def random_saturated(rng, n, style):
    """A random house-saturated graph: start from a seed, add random admissible edges until none is left.
    Pairs at the protected vertices are tried only after all other pairs are settled."""
    adj = [0] * n

    def add(a, b):
        adj[a] |= 1 << b
        adj[b] |= 1 << a

    keep = set()
    if style == 0:      # random tree
        for v in range(1, n):
            add(v, rng.randrange(v))
    elif style == 1:    # random sparse graph
        for v in range(1, n):
            add(v, rng.randrange(v))
        for _ in range(n // 2):
            a, b = rng.sample(range(n), 2)
            if not (adj[a] >> b & 1) and not (cond_Q(adj, n, a, b) or cond_P(adj, n, a, b)):
                add(a, b)
    elif style == 2:    # triangles and edges glued at random
        v = 1
        while v < n:
            r = rng.randrange(3)
            base = rng.randrange(v)
            if r == 0 or v + 1 >= n:
                add(v, base)
                v += 1
            else:
                add(v, base)
                add(v + 1, base)
                add(v, v + 1)
                v += 2
    else:               # a planted configuration, then pendant vertices and triangles away from it
        edges, prot = SEEDS[rng.randrange(len(SEEDS))] if style != 6 else SEEDS[-1]
        size = 1 + max(max(e) for e in edges)
        if size > n:
            return None
        for a, b in edges:
            add(a, b)
        keep = set(prot)
        free = [x for x in range(size) if x not in keep] or list(range(size))
        v = size
        while v < n:
            base = rng.choice(free + list(range(size, v)))
            if rng.randrange(2) == 0 or v + 1 >= n:
                add(v, base)
                v += 1
            else:
                add(v, base)
                add(v + 1, base)
                add(v, v + 1)
                v += 2
    if not keep:
        keep = set(rng.sample(range(n), rng.randrange(0, 4)))
    if has_house_fast(adj, n):
        return None
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
    rng.shuffle(pairs)
    first = [p for p in pairs if p[0] not in keep and p[1] not in keep]
    last = [p for p in pairs if p[0] in keep or p[1] in keep]
    for stage in (first, first + last):
        changed = True
        while changed:
            changed = False
            for a, b in stage:
                if adj[a] >> b & 1:
                    continue
                # 2.1: G + ab has a house iff (P) or (Q); the finished graph is re-verified by the caller
                if not (cond_Q(adj, n, a, b) or cond_P(adj, n, a, b)):
                    add(a, b)
                    changed = True
    return adj


def mode_random(seed, count, nmin, nmax):
    rng = random.Random(seed)
    graphs = []
    seen = set()
    tries = 0
    while len(graphs) < count and tries < 50 * count:
        tries += 1
        n = rng.randrange(nmin, nmax + 1)
        adj = random_saturated(rng, n, rng.randrange(7))
        if adj is None:
            continue   # the seed already had a house
        if not is_saturated_fast(adj, n):
            print("greedy completion is not house-saturated: 2.1 would be wrong", edges_of(adj, n))
            return 1
        key = (n, tuple(adj))
        if key in seen:
            continue
        seen.add(key)
        graphs.append((n, edge_count(adj), adj))
    return run_lemmas(graphs, "random seed=%d n=%d..%d (%d graphs)" % (seed, nmin, nmax, len(graphs)))


def mode_descend(seed, steps, nmin, nmax):
    """Local search for house-saturated graphs with few edges (an attack on the lower bound of
    Theorem A; finding nothing below the formula is evidence only).  A step deletes one to three
    edges and one or two whole vertices' edges at random and saturates again in random order."""
    rng = random.Random(seed)
    rc = 0
    for n in range(nmin, nmax + 1):
        best = None
        tried = 0
        for restart in range(4):
            adj = None
            while adj is None:
                adj = random_saturated(rng, n, rng.randrange(3))
            e = edge_count(adj)
            for _ in range(steps):
                new = list(adj)
                edges = edges_of(new, n)
                rng.shuffle(edges)
                for a, b in edges[:rng.randrange(1, 4)]:
                    new[a] &= ~(1 << b)
                    new[b] &= ~(1 << a)
                if rng.randrange(3) == 0:
                    v = rng.randrange(n)
                    for x in bits(new[v]):
                        new[x] &= ~(1 << v)
                    new[v] = 0
                pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
                rng.shuffle(pairs)
                changed = True
                while changed:
                    changed = False
                    for a, b in pairs:
                        if not (new[a] >> b & 1) and not (cond_Q(new, n, a, b) or cond_P(new, n, a, b)):
                            new[a] |= 1 << b
                            new[b] |= 1 << a
                            changed = True
                tried += 1
                ne = edge_count(new)
                if ne <= e or rng.randrange(20) == 0:
                    adj, e = new, ne
                    if best is None or e < best[0]:
                        if not is_saturated_fast(adj, n):
                            raise SystemExit("descend: a graph built with (P)/(Q) is not house-saturated")
                        best = (e, list(adj))
        e, adj = best
        if not is_saturated_def(adj, n):
            raise SystemExit("descend: the best graph fails the definition")
        low = e < formula(n)
        if low:
            rc = 1
        print("n=%d: least number of edges found %d, formula %d, %d graphs tried%s"
              % (n, e, formula(n), tried, "  BELOW THE FORMULA: " + str(edges_of(adj, n)) if low else ""))
        sys.stdout.flush()
    return rc


def mode_spot():
    """Explicit graphs that a case of PROOF.md rules out with a named non-edge: the graph must be
    house-free and adding that pair must create no house (so the case analysis names a real failure)."""
    cases = [
        ("5.7 X=0, two cross pairs: p1 q2",
         dict(u=0, a=1, b=2, p1=3, q1=4, p2=5, q2=6),
         "ua ub ap1 ap2 bq1 bq2 p1q1 p2q2", ("p1", "q2")),
        ("5.7 X=1, path v1 v0 v2 with v0 in A, v1, v2 in B: v1 v2",
         dict(u=0, a=1, b=2, v0=3, v1=4, v2=5),
         "ua ub av0 bv1 bv2 v0v1 v0v2", ("v1", "v2")),
        ("5.7 X=1, the same with a cross pair: v1 v2",
         dict(u=0, a=1, b=2, v0=3, v1=4, v2=5, p=6, q=7),
         "ua ub av0 bv1 bv2 v0v1 v0v2 ap bq pq", ("v1", "v2")),
        ("6.2 no cross pair, star with centre v0 in A, leaves in B, and a cross pair: v0 q",
         dict(u=0, a=1, b=2, v0=3, v1=4, v2=5, v3=6, p=7, q=8),
         "ua ub av0 bv1 bv2 bv3 v0v1 v0v2 v0v3 ap bq pq", ("v0", "q")),
        ("6.2 no cross pair, path ABAB and a cross pair: v1 q",
         dict(u=0, a=1, b=2, v1=3, v2=4, v3=5, v4=6, p=7, q=8),
         "ua ub av1 bv2 av3 bv4 v1v2 v2v3 v3v4 ap bq pq", ("v1", "q")),
        ("6.2 no cross pair, path ABBA and a cross pair: v1 p",
         dict(u=0, a=1, b=2, v1=3, v2=4, v3=5, v4=6, p=7, q=8),
         "ua ub av1 bv2 bv3 av4 v1v2 v2v3 v3v4 ap bq pq", ("v1", "p")),
        ("6.2 star, one leaf in B, v2, v3 in A, S2 on v2, v3: b x",
         dict(u=0, a=1, b=2, v0=3, v1=4, v2=5, v3=6, x=7, y=8),
         "ua ub av0 bv1 av2 av3 v0v1 v0v2 v0v3 v2x v3y xy", ("b", "x")),
        ("6.2 two paths, v1 v0 v2 = A A B and a second path B B A, no children: v1 v2",
         dict(u=0, a=1, b=2, v0=3, v1=4, v2=5, s0=6, s1=7, s2=8),
         "ua ub av0 av1 bv2 v0v1 v0v2 bs0 bs1 as2 s0s1 s0s2", ("v1", "v2")),
        ("6.2 path AAAB, S2 on v1, v3: b x",
         dict(u=0, a=1, b=2, v1=3, v2=4, v3=5, v4=6, x=7, y=8),
         "ua ub av1 av2 av3 bv4 v1v2 v2v3 v3v4 v1x v3y xy", ("b", "x")),
        ("6.2 path AABB, one S2 on v1, v4: v1 v3",
         dict(u=0, a=1, b=2, v1=3, v2=4, v3=5, v4=6, x=7, y=8),
         "ua ub av1 av2 bv3 bv4 v1v2 v2v3 v3v4 v1x v4y xy", ("v1", "v3")),
        ("6.2 path ABAB: v1 v4",
         dict(u=0, a=1, b=2, v1=3, v2=4, v3=5, v4=6),
         "ua ub av1 bv2 av3 bv4 v1v2 v2v3 v3v4", ("v1", "v4")),
        ("6.3 v1 in A, v2 in B, K1 on v1 and q': x b",
         dict(u=0, a=1, b=2, v0=3, v1=4, v2=5, p=6, q=7, x=8),
         "ua ub av0 av1 bv2 v0v1 v0v2 ap bq pq v1x qx", ("x", "b")),
        ("6.3 v1 in A, v2 in B, K2 on v1, w1, w2: v1 v2",
         dict(u=0, a=1, b=2, v0=3, v1=4, v2=5, w1=6, w2=7, x=8),
         "ua ub av0 av1 bv2 v0v1 v0v2 bw1 bw2 v1x w1x w2x", ("v1", "v2")),
        ("6.3 v1, v2 in A, K1 on v1 and q, S2 on v1, v2: y q",
         dict(u=0, a=1, b=2, v0=3, v1=4, v2=5, p=6, q=7, x=8, y=9, z=10),
         "ua ub av0 av1 av2 v0v1 v0v2 ap bq pq v1x qx v1y v2z yz", ("y", "q")),
        ("6.1 M = {m, m'}, cross pair, two triangles a v y, a s t and an S2 on v, s: x q",
         dict(u=0, a=1, b=2, m=3, n=4, p=5, q=6, v=7, y=8, s=9, t=10, x=11, z=12),
         "ua ub am bm an bn ap bq pq av ay vy as at st vx sz xz", ("x", "q")),
        ("4.8(i.3) a second triangle at w: x3 x1",
         dict(u=0, a=1, b=2, w=3, y=4, c=5, d=6, x1=7, x2=8, x3=9, x4=10),
         "ua ub ab aw ay wc yc wd yd wx1 x1x2 x2y wx3 wx4 x3x4", ("x3", "x1")),
        ("4.8(i.3) a second path w x3 x4 y: x1 x4",
         dict(u=0, a=1, b=2, w=3, y=4, c=5, d=6, x1=7, x2=8, x3=9, x4=10),
         "ua ub ab aw ay wc yc wd yd wx1 x1x2 x2y wx3 x3x4 x4y", ("x1", "x4")),
        ("4.8(i.3) a triangle at b: z x1",
         dict(u=0, a=1, b=2, w=3, y=4, c=5, d=6, x1=7, x2=8, z=9, t=10),
         "ua ub ab aw ay wc yc wd yd wx1 x1x2 x2y bz bt zt", ("z", "x1")),
        ("4.8(i.2) an edge x x' on two vertices z, z' of different pairs at a: x y",
         dict(u=0, a=1, b=2, z=3, y=4, s=5, t=6, x=7, r=8),
         "ua ub ab az ay zy as at st zx sr xr", ("x", "y")),
        ("3.7 K4 with four leaves and a triangle at z1: l1 x",
         dict(u=0, a=1, z1=2, z2=3, z3=4, l1=5, l2=6, l3=7, x=8, y=9),
         "ua az1 az2 az3 z1z2 z1z3 z2z3 z1l1 z2l2 z3l3 z1x z1y xy", ("l1", "x")),
        ("3.8 K2 component {z, z'} with one common child c: a c",
         dict(u=0, a=1, z=2, t=3, c=4),
         "ua az at zt zc tc", ("a", "c")),
    ]
    rc = 0
    for title, names, edge_text, pair in cases:
        keys = sorted(names, key=len, reverse=True)
        edges = []
        for word in edge_text.split():
            for k in keys:
                if word.startswith(k) and word[len(k):] in names:
                    edges.append((names[k], names[word[len(k):]]))
                    break
            else:
                raise SystemExit("cannot read edge " + word)
        n = len(names)
        adj = from_edges(n, edges)
        x, y = names[pair[0]], names[pair[1]]
        free = not has_house_def(adj, n)
        nonedge = not (adj[x] >> y & 1)
        adj[x] |= 1 << y
        adj[y] |= 1 << x
        made = has_house_def(adj, n)
        adj[x] &= ~(1 << y)
        adj[y] &= ~(1 << x)
        pq = cond_P(adj, n, x, y) or cond_Q(adj, n, x, y)
        ok = free and nonedge and not made and not pq
        if not ok:
            rc = 1
        print("%s  %s (house-free %s, non-edge %s, adding it makes a house %s)" % ("ok  " if ok else "FAIL", title, free, nonedge, made))
    print("spot checks: %d configurations, %s" % (len(cases), "each is house-free and its named pair can be added without a house" if rc == 0 else "FAILURES"))
    return rc


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    mode = argv[1]
    if mode == "labelled":
        return mode_labelled(int(argv[2]))
    if mode == "recheck":
        return mode_recheck(argv[2], set(int(x) for x in argv[3:]))
    if mode == "values":
        return mode_values(argv[2])
    if mode == "lemmas":
        only = set(int(x) for x in argv[3:])
        return run_lemmas(load(argv[2], only), "%s n=%s" % (argv[2], sorted(only) if only else "all"))
    if mode == "constructions":
        return mode_constructions(int(argv[2]))
    if mode == "orbits":
        return mode_orbits(argv[2], int(argv[3]))
    if mode == "descend":
        return mode_descend(int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5]))
    if mode == "spot":
        return mode_spot()
    if mode == "random":
        return mode_random(int(argv[2]), int(argv[3]), int(argv[4]), int(argv[5]))
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
