#!/usr/bin/env python3
"""Separate exact check of the certificate branch.json.gz of problems/icosahedron_spin_jump (PROOF.md, part 2).

Written for the review by account D by a helper agent on the model claude-fable-5-2 (the authors ran on Claude Opus).
Account D (the same model) read the arithmetic in Q(sqrt 5), positive_definite, expand, target20 and identity, and ran
the program and its self-test; the other routines were read by the helper only. It imports nothing from the repository
and reads the two record files as data. Standard library only: Python integers and Fractions. A number a + b sqrt 5 is the pair (a, b).

    python3 icosahedron_spin_jump_helper_branch.py [branch.json.gz [result.json]]   the check; exit 0 only if every item holds
    python3 icosahedron_spin_jump_helper_branch.py --self-test [...]                wrong inputs that must be rejected

What PROOF.md, part 2, needs from the record, and what is checked here (item numbers are used in the output):

 1. The edge list is the graph of the icosahedron; it has 120 automorphisms (found by a search of my own).
 2. Lemma 8 (a), (b): antipodes; the ten other vertices; all cyclic orders "neighbours = one or two steps apart":
    20 for each axis, 120 in all, one orbit of the automorphisms. Lemma 8 (c): the circulant matrix with steps 1, 2 on
    10 points is annihilated by x (x - 4)(x + 1)(x^2 - 5) and the traces of its powers force the multiplicities
    1, 1, 4, 2, 2 for 0, 4, -1, sqrt 5, -sqrt 5 (integers only).
 3. Positivity: every matrix Z of the record is symmetric (stored as a lower triangle) and positive definite, by an
    exact LDL^T decomposition over Q(sqrt 5) with the positive root: every pivot a + b sqrt 5 is positive, decided by
    comparing a^2 with 5 b^2.
 4. Identity: (1/120) sum over the automorphisms g of p(gs) = f(s) on the twelve spheres, as an identity of
    polynomials: p is expanded in the basis z^k u^q, z^k conj(u)^q (u = x + i y, u conj(u) = 1 - z^2) of the functions
    on a sphere, and for EVERY basis monomial m that occurs in p, in f or in an image of either, the coefficient of m
    in sum_g p(g .), computed as the sum of the coefficients of p over the 120 images of m, is compared with
    120 f[m].  No random points and no class argument: each coefficient is formed and compared.
    (Afterwards, as a test of this program's own expansion and not as part of the proof, both sides are also
    evaluated straight from the definitions at two points of the twelve spheres over a prime field.)
 5. Lemma 7: each of the five recorded combinations of images of forms (charge 0, factor M - 5) is a polynomial in
    the z_v alone; the first is a multiple of z_v - z_v' for an antipodal pair, and the images of the other four,
    read on the six axes, contain a nonzero multiple of each of the 45 relations (R1), the 15 relations (R2) and (R3).
 6. The numbers: identity (7) as polynomials in h and M over Q(sqrt 5); mu(h_sat) = 12; the bounds
    5.10782 < mu(2.93806), mu(2.93808) < 5.10786, mu(2.93806) - 4.7228 > 0.3850, 2.93808 < 5 + sqrt 5, b > 5; and
    that the record and result.json hold these same numbers.

Not checked here: the written deductions of PROOF.md (Proposition 6 from items 3 and 4, Lemma 7, Proposition 9,
Theorem 10, Corollary 11), which were read by hand; result.json itself (part 1), which account D checked before.
"""

import gzip
import json
import os
import sys
import time
from fractions import Fraction as Fr
from itertools import combinations
from math import comb

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "problems", "icosahedron_spin_jump", "")


class Bad(Exception):
    pass


def need(cond, text):
    if not cond:
        raise Bad(text)


# ---------------------------------------------------------------- numbers a + b sqrt 5
def qmul(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qadd(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qsub(x, y):
    return (x[0] - y[0], x[1] - y[1])


def qinv(x):
    n = x[0] * x[0] - 5 * x[1] * x[1]  # not 0 unless x = 0, as sqrt 5 is irrational
    need(n != 0, "division by zero in Q(sqrt 5)")
    return (Fr(x[0]) / n, Fr(-x[1]) / n)


def qsign(x):
    """sign of a + b sqrt 5 for the positive root"""
    a, b = x
    if b == 0:
        return (a > 0) - (a < 0)
    if a == 0:
        return (b > 0) - (b < 0)
    if a > 0 and b > 0:
        return 1
    if a < 0 and b < 0:
        return -1
    big = a * a - 5 * b * b  # a and b sqrt 5 have opposite signs; the larger modulus decides
    if a > 0:
        return 1 if big > 0 else -1
    return -1 if big > 0 else 1


assert qsign((2, -1)) == -1 and qsign((-2, 1)) == 1 and qsign((3, -1)) == 1 and qsign((-9, 4)) == -1
assert qsign((-11, 5)) == 1 and qsign((0, 0)) == 0 and qsign((0, -3)) == -1 and qsign((7, 0)) == 1


# ---------------------------------------------------------------- monomials and polynomials
# A monomial is a tuple of (site, k, q), sites increasing, (k, q) != (0, 0): the product of z^k u^q (q >= 0) or
# z^k conj(u)^(-q) (q < 0). A polynomial is a dict monomial -> pair.
def mono_mul(m1, m2):
    """the product of two monomials as a list of (monomial, integer)"""
    a = {s: (k, q) for s, k, q in m1}
    terms = [((), 1)]
    for s, k, q in m2:
        if s in a:
            k1, q1 = a.pop(s)
            if q1 * q < 0:  # u^t conj(u)^t = (1 - z^2)^t
                t = min(abs(q1), abs(q))
                alts = [((k1 + k + 2 * j, q1 + q), comb(t, j) * (-1) ** j) for j in range(t + 1)]
            else:
                alts = [((k1 + k, q1 + q), 1)]
        else:
            alts = [((k, q), 1)]
        terms = [(fs + (((s,) + kq),) if kq != (0, 0) else fs, c * cc) for fs, c in terms for kq, cc in alts]
    rest = tuple((s,) + kq for s, kq in a.items())
    return [(tuple(sorted(fs + rest)), c) for fs, c in terms]


def conj(m):
    return tuple((s, k, -q) for s, k, q in m)


def moved(g, m):
    return tuple(sorted((g[s], k, q) for s, k, q in m))


def padd(p, m, x):
    y = p.get(m)
    p[m] = x if y is None else (y[0] + x[0], y[1] + x[1])


def pmul(p1, p2):
    out = {}
    for m1, x in p1.items():
        for m2, y in p2.items():
            xy = qmul(x, y)
            for m, c in mono_mul(m1, m2):
                padd(out, m, (xy[0] * c, xy[1] * c))
    return out


def psum(*ps):
    out = {}
    for p in ps:
        for m, x in p.items():
            padd(out, m, x)
    return out


def pscale(p, x):
    return {m: qmul(x, y) for m, y in p.items()}


def pclean(p):
    return {m: x for m, x in p.items() if x[0] != 0 or x[1] != 0}


Z = lambda v: {((v, 1, 0),): (1, 0)}
ONE = {(): (1, 0)}


# ---------------------------------------------------------------- item 1: the graph
def standard_icosahedron():
    """adjacency of the points (0, +-1, +-phi) and cyclic shifts, in Z[phi]: neighbours have inner product phi"""
    pts = []
    for shift in range(3):
        for e in (1, -1):
            for d in (1, -1):
                p = [(0, 0), (e, 0), (0, d)]  # a + b phi
                pts.append(p[shift:] + p[:shift])

    def dot(p, q):
        a = b = 0
        for (a1, b1), (a2, b2) in zip(p, q):  # phi^2 = phi + 1
            a += a1 * a2 + b1 * b2
            b += a1 * b2 + a2 * b1 + b1 * b2
        return (a, b)

    return [[dot(p, q) == (0, 1) for q in pts] for p in pts]


def isomorphisms(adj1, adj2, first_only):
    """all maps g with adj1[u][v] == adj2[g[u]][g[v]]"""
    n = len(adj1)
    out = []

    def go(g):
        k = len(g)
        if k == n:
            out.append(tuple(g))
            return
        for v in range(n):
            if v not in g and all(adj1[k][j] == adj2[v][g[j]] for j in range(k)):
                g.append(v)
                go(g)
                g.pop()
                if first_only and out:
                    return

    go([])
    return out


def graph(record):
    edges = record["edges"]
    need(isinstance(edges, list) and len(edges) == 30, "edges: not 30")
    adj = [[False] * 12 for _ in range(12)]
    for e in edges:
        need(isinstance(e, list) and len(e) == 2 and all(type(v) is int and 0 <= v < 12 for v in e), "edge")
        a, b = e
        need(a != b and not adj[a][b], "edge repeated or a loop")
        adj[a][b] = adj[b][a] = True
    need(all(sum(r) == 5 for r in adj), "not 5-regular")
    need(isomorphisms(adj, standard_icosahedron(), True), "the graph is not the icosahedron graph")
    group = isomorphisms(adj, adj, False)
    need(len(group) == 120 and len(set(group)) == 120, "not 120 automorphisms")
    for g in group:  # each is a bijection that keeps the edge set
        need(sorted(g) == list(range(12)), "not a permutation")
        need(all(adj[g[a]][g[b]] for a, b in edges), "not an automorphism")
    return [tuple(e) for e in edges], adj, group


# ---------------------------------------------------------------- item 2: Lemma 8
def lemma8(adj, group):
    dist = [[0 if i == j else (1 if adj[i][j] else 9) for j in range(12)] for i in range(12)]
    for k in range(12):
        for i in range(12):
            for j in range(12):
                dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
    anti = []
    for v in range(12):
        far = [w for w in range(12) if dist[v][w] == 3]
        need(len(far) == 1 and max(dist[v]) == 3, "no unique antipode")
        anti.append(far[0])
    need(all(anti[anti[v]] == v for v in range(12)), "antipodes")
    orders = set()
    for p in range(12):
        q = anti[p]
        if p > q:
            continue
        ring = [v for v in range(12) if v not in (p, q)]
        need(not adj[p][q], "antipodes are neighbours")
        need(sum(adj[p][v] for v in ring) == 5 and sum(adj[q][v] for v in ring) == 5, "poles: not 5 neighbours")
        need(sum(adj[a][b] for a, b in combinations(ring, 2)) == 20, "ring: not 20 edges")
        here = []

        def go(seq):
            if len(seq) == 10:
                ok = all(
                    adj[seq[i]][seq[j]] == (min((i - j) % 10, (j - i) % 10) in (1, 2))
                    for i in range(10)
                    for j in range(10)
                    if i != j
                )
                if ok:
                    here.append(tuple(seq))
                return
            for v in ring:
                if v in seq:
                    continue
                k = len(seq)
                if all(adj[v][seq[j]] == ((k - j) in (1, 2)) for j in range(max(0, k - 4), k)):
                    go(seq + [v])

        go([])
        need(len(here) == 20, f"axis {p}: {len(here)} cyclic orders, not 20")
        one = here[0]
        same = {tuple(one[(s + d * i) % 10] for i in range(10)) for s in range(10) for d in (1, -1)}
        need(same == set(here), "the orders of an axis are not the rotations and reversals of one")
        orders |= set(here)
    need(len(orders) == 120, "not 120 cyclic orders")
    one = next(iter(orders))
    need({tuple(g[v] for v in one) for g in group} == orders, "the cyclic orders are not one orbit")
    # (c): the circulant matrix with steps 1, 2, 8, 9
    B = [[int((i - j) % 10 in (1, 2, 8, 9)) for j in range(10)] for i in range(10)]
    I = [[int(i == j) for j in range(10)] for i in range(10)]
    mm = lambda X, Y: [[sum(X[i][k] * Y[k][j] for k in range(10)) for j in range(10)] for i in range(10)]
    lin = lambda X, c: [[X[i][j] + c * I[i][j] for j in range(10)] for i in range(10)]
    B2 = mm(B, B)
    ann = mm(mm(mm(B, lin(B, -4)), lin(B, 1)), lin(B2, -5))
    need(not any(map(any, ann)), "circulant: x (x-4)(x+1)(x^2-5) does not annihilate it")
    tr = lambda X: sum(X[i][i] for i in range(10))
    t1, t2, t3 = tr(B), tr(B2), tr(mm(B2, B))
    # multiplicities n4, n1 (of -1), n5 (of sqrt 5), m5 (of -sqrt 5), n0:  trace: 4 n4 - n1 + sqrt5 (n5 - m5) = 0
    # so n5 = m5 and n1 = 4 n4; tr B^3 = 64 n4 - n1 = 60 n4; tr B^2 = 16 n4 + n1 + 10 n5.
    need(t1 == 0 and t3 == 60 and t2 == 40, "circulant: traces")
    n4 = t3 // 60
    n5 = (t2 - 20 * n4) // 10
    need((n4, n5, 10 - 5 * n4 - 2 * n5) == (1, 2, 1), "circulant: multiplicities")
    return anti


# ---------------------------------------------------------------- the record
def read_sectors(record):
    unit = record["denominator"]
    need(type(unit) is int and unit > 0, "denominator")
    need(isinstance(record["sectors"], list) and record["sectors"], "sectors")
    sectors = []
    for sec in record["sectors"]:
        need(set(sec) == {"factor", "charge", "monomials", "blocks"}, "sector keys")
        factor, charge = sec["factor"], sec["charge"]
        need(factor in ("1", "M-5") and type(charge) is int, "sector factor or charge")
        monos = []
        for m in sec["monomials"]:
            need(isinstance(m, list), "monomial")
            for part in m:
                need(isinstance(part, list) and len(part) == 3 and all(type(x) is int for x in part), "monomial part")
                s, k, q = part
                need(0 <= s < 12 and k >= 0 and (k or q), "monomial factor")
            need(all(a[0] < b[0] for a, b in zip(m, m[1:])), "monomial sites not increasing")
            need(sum(q for _, _, q in m) == charge, "monomial of the wrong charge")
            monos.append(tuple(tuple(part) for part in m))
        need(len(set(monos)) == len(monos), "a monomial twice in a sector")
        blocks = []
        need(isinstance(sec["blocks"], list) and sec["blocks"], "blocks")
        for blk in sec["blocks"]:
            need(set(blk) == {"forms", "matrix"}, "block keys")
            forms = []
            need(isinstance(blk["forms"], list) and blk["forms"], "forms")
            for form in blk["forms"]:
                w = {}
                need(isinstance(form, list) and form, "form")
                for term in form:
                    need(isinstance(term, list) and len(term) == 3 and all(type(x) is int for x in term), "form term")
                    k, a, b = term
                    need(0 <= k < len(monos) and k not in w, "form index")
                    w[k] = (a, b)
                forms.append(w)
            n = len(forms)
            rows = blk["matrix"]
            need(isinstance(rows, list) and len(rows) == n, "matrix rows")
            lower = []
            for i, row in enumerate(rows):
                need(isinstance(row, list) and len(row) == i + 1, "matrix is not a lower triangle")
                for x in row:
                    need(isinstance(x, list) and len(x) == 2 and all(type(y) is int for y in x), "matrix entry")
                lower.append([tuple(x) for x in row])
            blocks.append((forms, lower))
        sectors.append((factor, charge, monos, blocks))
    return unit, sectors


# ---------------------------------------------------------------- item 3: positive definite
def positive_definite(lower):
    """exact LDL^T over Q(sqrt 5) of the symmetric matrix with this lower triangle; True iff all pivots > 0"""
    n = len(lower)
    M = [[(Fr(a), Fr(b)) for a, b in row] for row in lower]
    for k in range(n):
        d = M[k][k]
        if qsign(d) <= 0:
            return False
        di = qinv(d)
        col = [M[i][k] for i in range(k + 1, n)]
        for i in range(k + 1, n):
            l = qmul(col[i - k - 1], di)
            for j in range(k + 1, i + 1):
                M[i][j] = qsub(M[i][j], qmul(l, col[j - k - 1]))
    return True


assert positive_definite([[(2, 0)], [(1, 0), (2, 0)]]) and not positive_definite([[(1, 0)], [(2, 0), (1, 0)]])
assert not positive_definite([[(2, -1)]]) and positive_definite([[(-2, 1)]])
assert not positive_definite([[(1, 0)], [(0, 1), (5, 0)]]) and positive_definite([[(1, 0)], [(0, 1), (6, 0)]])


# ---------------------------------------------------------------- item 4: the identity
def expand(sectors, log):
    """unit * p as a polynomial with integer pairs"""
    total = {}
    for factor, charge, monos, blocks in sectors:
        X = {}  # (k, l) -> coefficient of conj(m_k) m_l
        for forms, lower in blocks:
            n = len(forms)
            full = [[lower[max(i, j)][min(i, j)] for j in range(n)] for i in range(n)]
            for i in range(n):
                row = {}  # sum_j Z[i][j] w_j
                for j in range(n):
                    z = full[i][j]
                    if z == (0, 0):
                        continue
                    for l, c in forms[j].items():
                        zc = qmul(z, c)
                        y = row.get(l)
                        row[l] = zc if y is None else (y[0] + zc[0], y[1] + zc[1])
                items = list(row.items())
                for k, c in forms[i].items():
                    for l, y in items:
                        cy = qmul(c, y)
                        key = (k, l)
                        old = X.get(key)
                        X[key] = cy if old is None else (old[0] + cy[0], old[1] + cy[1])
        poly = {}
        cm = [conj(m) for m in monos]
        for (k, l), x in X.items():
            if x == (0, 0):
                continue
            for m, c in mono_mul(cm[k], monos[l]):
                padd(poly, m, (x[0] * c, x[1] * c))
        if factor == "M-5":
            longer = {}
            for m, x in poly.items():
                padd(longer, m, (-5 * x[0], -5 * x[1]))
                for v in range(12):
                    for m2, c in mono_mul(m, ((v, 1, 0),)):
                        padd(longer, m2, (x[0] * c, x[1] * c))
            poly = longer
        log(f"   sector factor {factor} charge {charge}: {len(monos)} monomials, {len(blocks)} blocks, {len(poly)} terms")
        for m, x in poly.items():
            padd(total, m, x)
    return pclean(total)


def target20(edges):
    """20 f = 20 H_0 - 20 e(M), e(M) = -5 r + (M - 2) + (4 + r)(M - 2)^2 / 20, from the definitions"""
    H0 = {}
    for i, j in edges:  # s_i.s_j = z_i z_j + (u_i conj(u_j) + conj(u_i) u_j)/2 ; times 2 to stay in integers
        padd(H0, tuple(sorted(((i, 1, 0), (j, 1, 0)))), (2, 0))
        padd(H0, tuple(sorted(((i, 0, 1), (j, 0, -1)))), (1, 0))
        padd(H0, tuple(sorted(((i, 0, -1), (j, 0, 1)))), (1, 0))
    M2 = psum(*[Z(v) for v in range(12)], pscale(ONE, (-2, 0)))  # M - 2
    e20 = psum(pscale(ONE, (0, -100)), pscale(M2, (20, 0)), pscale(pmul(M2, M2), (4, 1)))
    return pclean(psum(pscale(H0, (10, 0)), pscale(e20, (-1, 0))))


def identity(unit, sectors, edges, group, log):
    P = expand(sectors, log)
    F = target20(edges)
    todo = set(P) | set(F)
    n_orbits = n_mono = nonzero = 0
    while todo:
        m = next(iter(todo))
        images = [moved(g, m) for g in group]
        a = b = 0
        for im in images:
            x = P.get(im)
            if x is not None:
                a += x[0]
                b += x[1]
        orbit = set(images)
        # sum_g p(g .) = 120 f  <=>  20 * sum_g (unit p)(g .) = 120 * unit * (20 f)
        for im in orbit:
            c, d = F.get(im, (0, 0))
            need(20 * a == 120 * unit * c and 20 * b == 120 * unit * d, f"identity fails at the monomial {im}")
            nonzero += (c, d) != (0, 0)
        n_orbits += 1
        n_mono += len(orbit)
        todo -= orbit
    need(nonzero == len(F), "internal: monomials of f")
    return P, F, n_orbits, n_mono


# a test of the expansion above, straight from the definitions, at points of the spheres over a prime field
def prime_field():
    def is_prime(n):
        d, s = n - 1, 0
        while d % 2 == 0:
            d //= 2
            s += 1
        for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
            x = pow(a, d, n)
            if x in (1, n - 1):
                continue
            for _ in range(s - 1):
                x = x * x % n
                if x == n - 1:
                    break
            else:
                return False
        return True

    p = 2**61 + 1
    while not (p % 20 == 1 and is_prime(p)):
        p += 2

    def root(a):  # Tonelli-Shanks
        need(pow(a, (p - 1) // 2, p) == 1, "internal: not a square")
        q, s = p - 1, 0
        while q % 2 == 0:
            q //= 2
            s += 1
        z = 2
        while pow(z, (p - 1) // 2, p) != p - 1:
            z += 1
        m, c, t, r = s, pow(z, q, p), pow(a, q, p), pow(a, (q + 1) // 2, p)
        while t != 1:
            i, t2 = 0, t
            while t2 != 1:
                t2 = t2 * t2 % p
                i += 1
            b = pow(c, 1 << (m - i - 1), p)
            m, c, t, r = i, b * b % p, t * b * b % p, r * b % p
        return r

    i, r = root(p - 1), root(5)
    assert i * i % p == p - 1 and r * r % p == 5
    return p, i, r


def point_test(unit, sectors, edges, group, P, seed):
    import random

    rnd = random.Random(seed)
    p, im, r5 = prime_field()
    inv = lambda a: pow(a, p - 2, p)
    while True:
        st = []
        for _ in range(12):
            a, b = rnd.randrange(p), rnd.randrange(p)
            d = (1 + a * a + b * b) % p
            if d == 0:
                break
            di = inv(d)
            st.append((2 * a * di % p, 2 * b * di % p, (1 - a * a - b * b) * di % p))
        else:
            break
    for x, y, z in st:
        assert (x * x + y * y + z * z) % p == 1
    val = lambda pair: (pair[0] + pair[1] * r5) % p

    def mono_at(s, m, cj):
        v = 1
        for site, k, q in m:
            x, y, z = s[site]
            if cj:
                q = -q
            u = (x + im * y) % p if q >= 0 else (x - im * y) % p
            v = v * pow(z, k, p) * pow(u, abs(q), p) % p
        return v

    def p_at(s):  # unit * p(s) from the definition: sum Z[i][j] conj(w_i(s)) w_j(s), times M - 5 where it says so
        tot = 0
        M = sum(z for _, _, z in s) % p
        for factor, _, monos, blocks in sectors:
            mv = [mono_at(s, m, False) for m in monos]
            mc = [mono_at(s, m, True) for m in monos]
            sec = 0
            for forms, lower in blocks:
                w = [sum(val(c) * mv[k] for k, c in f.items()) % p for f in forms]
                wc = [sum(val(c) * mc[k] for k, c in f.items()) % p for f in forms]
                n = len(forms)
                for i in range(n):
                    for j in range(n):
                        sec += val(lower[max(i, j)][min(i, j)]) * wc[i] * w[j]
            tot += sec * ((M - 5) if factor == "M-5" else 1)
        return tot % p

    M = sum(z for _, _, z in st) % p
    H0 = sum(sum(a * b for a, b in zip(st[i], st[j])) for i, j in edges) % p
    f = (H0 - (-5 * r5 + (M - 2) + (4 + r5) * (M - 2) * (M - 2) * inv(20))) % p
    avg = sum(p_at([st[g[v]] for v in range(12)]) for g in group) % p  # (gs)_i = s_g(i)
    need(avg == 120 * unit * f % p, "point test: the average of p over the 120 states gs is not f")
    mine = sum(val(x) * mono_at(st, m, False) for m, x in P.items()) % p
    need(mine == p_at(st), "point test: the expansion of p differs from its definition")


# ---------------------------------------------------------------- item 5: the relations of Lemma 7
def normal(poly):
    """the polynomial divided by its coefficient at the least monomial, as a hashable; None for 0"""
    poly = pclean(poly)
    if not poly:
        return None
    lead = qinv(poly[min(poly)])
    return frozenset((m, qmul(x, lead)) for m, x in poly.items())


def relations(record, sectors, anti, group):
    cands = [s for s in sectors if s[0] == "M-5" and s[1] == 0]
    need(len(cands) == 1, "not exactly one sector with factor M - 5 and charge 0")
    _, _, monos, blocks = cands[0]
    allowed = set(group)
    axis = [min(v, anti[v]) for v in range(12)]
    axes = sorted(set(axis))
    need(len(axes) == 6, "axes")

    def on_axes(poly):
        out = {}
        for m, x in poly.items():
            sites = [axis[s] for s, k, _ in m for _ in range(k)]
            padd(out, tuple(sorted((s, sites.count(s), 0) for s in set(sites))), x)
        return out

    y = {a: psum(ONE, pscale(Z(a), (-1, 0))) for a in axes}
    Y = psum(*y.values())
    pairs = list(combinations(axes, 2))
    r1 = [
        pmul(psum(Z(a), pscale(Z(b), (-1, 0))), psum(Z(c), pscale(Z(d), (-1, 0))))
        for (a, b), (c, d) in combinations(pairs, 2)
        if len({a, b, c, d}) == 4
    ]
    r2 = [
        psum(
            pscale(psum(pmul(y[a], y[a]), pscale(pmul(y[b], y[b]), (-1, 0))), (5, 0)),
            pscale(pmul(psum(y[a], pscale(y[b], (-1, 0))), Y), (-1, 0)),
        )
        for a, b in pairs
    ]
    r3 = [psum(pscale(psum(*[pmul(y[a], y[a]) for a in axes]), (5, 0)), pscale(pmul(Y, Y), (-1, 0)))]
    need((len(r1), len(r2), len(r3)) == (45, 15, 1), "internal: number of wanted relations")
    wanted_pairs = {normal(psum(Z(v), pscale(Z(anti[v]), (-1, 0)))) for v in range(12)}
    need(len(wanted_pairs) == 6, "internal: pairs")
    wanted = [normal(p) for p in r1 + r2 + r3]
    need(None not in wanted and len(set(wanted)) == 61, "internal: the wanted relations are not 61 different ones")

    recs = record["relations"]
    need(isinstance(recs, list) and len(recs) >= 2, "relations")
    shown = set()
    for number, rel in enumerate(recs):
        need(set(rel) == {"denominator", "terms"} and isinstance(rel["terms"], list) and rel["terms"], "relation")
        total = {}
        for term in rel["terms"]:
            need(isinstance(term, list) and len(term) == 5, "relation term")
            blk, form, g, a, b = term
            need(type(blk) is int and 0 <= blk < len(blocks), "relation block")
            forms = blocks[blk][0]
            need(type(form) is int and 0 <= form < len(forms), "relation form")
            need(isinstance(g, list) and tuple(g) in allowed, "a relation uses a map that is not an automorphism")
            need(type(a) is int and type(b) is int, "relation coefficient")
            for k, c in forms[form].items():
                padd(total, moved(g, monos[k]), qmul((a, b), c))
        total = pclean(total)
        need(total, "an empty relation")
        need(all(q == 0 for m in total for _, _, q in m), "a relation contains x or y")
        if number == 0:
            need(normal(total) in wanted_pairs, "the first relation is not a multiple of z_v - z_v'")
            imgs = {normal({moved(g, m): x for m, x in total.items()}) for g in group}
            need(imgs == wanted_pairs, "the images of the first relation are not the six antipodal pairs")
        else:
            for g in group:
                shown.add(normal(on_axes({moved(g, m): x for m, x in total.items()})))
    shown.discard(None)  # an image that vanishes once z_v = z_v' shows nothing and is not used
    need(all(w in shown for w in wanted), "a wanted relation (R1), (R2) or (R3) is not shown")
    return len(recs)


# ---------------------------------------------------------------- item 6: the numbers
def numbers(record, first):
    R = lambda s: Fr(s)
    q = lambda a, b=0: (Fr(a), Fr(b))
    i4r = qinv((4, 1))  # 1/(4 + r)
    mu = lambda h: qadd(q(2), qmul(q(10 * (h - 1)), i4r))
    # (7) e(M) - h M = E_u(h) + (4 + r)(M - mu(h))^2/20 as polynomials in h, M: coefficients of h^i M^j
    P2 = lambda d: {k: v for k, v in d.items() if v != (0, 0)}

    def mul2(p1, p2):
        out = {}
        for (i, j), x in p1.items():
            for (k, l), y in p2.items():
                out[(i + k, j + l)] = qadd(out.get((i + k, j + l), q(0)), qmul(x, y))
        return out

    def add2(*ps):
        out = {}
        for p in ps:
            for k, x in p.items():
                out[k] = qadd(out.get(k, q(0)), x)
        return out

    sc2 = lambda p, x: {k: qmul(x, v) for k, v in p.items()}
    h, M, one = {(1, 0): q(1)}, {(0, 1): q(1)}, {(0, 0): q(1)}
    Mm2 = add2(M, sc2(one, q(-2)))
    hm1 = add2(h, sc2(one, q(-1)))
    e = add2(sc2(one, q(0, -5)), Mm2, sc2(mul2(Mm2, Mm2), qmul((4, 1), q(Fr(1, 20)))))
    Eu = add2(sc2(one, q(0, -5)), sc2(h, q(-2)), sc2(mul2(hm1, hm1), qmul(q(-5), i4r)))
    muh = add2(sc2(one, q(2)), sc2(hm1, qmul(q(10), i4r)))
    dM = add2(M, sc2(muh, q(-1)))
    lhs = add2(e, sc2(mul2(h, M), q(-1)))
    rhs = add2(Eu, sc2(mul2(dM, dM), qmul((4, 1), q(Fr(1, 20)))))
    need(P2(add2(lhs, sc2(rhs, q(-1)))) == {}, "identity (7) fails")
    lo, hi, a, b = R("2.93806"), R("2.93808"), R("4.7228"), R("5.0992")
    need(qsign(qsub(mu(lo), q(R("5.10782")))) > 0, "mu(2.93806) > 5.10782 fails")
    need(qsign(qsub(q(R("5.10786")), mu(hi))) > 0, "mu(2.93808) < 5.10786 fails")
    need(qsign(qsub(qsub(mu(lo), q(a)), q(R("0.3850")))) > 0, "mu(2.93806) - 4.7228 > 0.3850 fails")
    need(mu_at_sat(mu) == q(12), "mu(h_sat) = 12 fails")
    need(qsign(qsub((5, 1), q(hi))) > 0 and b > 5 and lo < hi, "2.93808 < h_sat or b > 5 fails")
    # t = (h - 1)/(4 + r) at h = 2.93806 is above 0.31 (Theorem 10 (a))
    need(qsign(qsub(qmul(q(lo - 1), i4r), q(R("0.31")))) > 0, "t > 0.31 fails")
    # the two records hold these numbers
    need(record["upper_end"] == {"above": "510782/100000", "below": "510786/100000"}, "record: upper_end")
    need(record["jump"] == "3850/10000", "record: jump")
    need(Fr(first["window"]["low"]) == a and Fr(first["window"]["high"]) == b, "result.json: window")
    need(
        Fr(first["critical_field"]["above"]) == lo and Fr(first["critical_field"]["below"]) == hi,
        "result.json: bounds for h*",
    )


def mu_at_sat(mu):
    # mu(5 + r) = 2 + 10 (4 + r)/(4 + r): the argument is not rational, so do it by hand in Q(sqrt 5)
    i4r = qinv((4, 1))
    return qadd((Fr(2), Fr(0)), qmul(qmul((Fr(10), Fr(0)), (Fr(4), Fr(1))), i4r))


# ---------------------------------------------------------------- everything
def no_float(text):
    raise Bad(f"the record holds the inexact number {text}")


def load(path):
    data = open(path, "rb").read()
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return json.loads(data, parse_float=no_float, parse_constant=no_float)


def check(record, first, log=print, points=True):
    t = time.time()
    need(isinstance(record, dict), "record")
    need(set(record) == {"edges", "denominator", "sectors", "relations", "upper_end", "jump"}, "record keys")
    edges, adj, group = graph(record)
    log(f"1. graph: icosahedron, 120 automorphisms   [{time.time() - t:.0f} s]")
    anti = lemma8(adj, group)
    log(f"2. Lemma 8: antipodes, 6 x 20 cyclic orders in one orbit, spectrum of the circulant   [{time.time() - t:.0f} s]")
    unit, sectors = read_sectors(record)
    count = size = 0
    for factor, charge, _, blocks in sectors:
        for number, (_, lower) in enumerate(blocks):
            need(positive_definite(lower), f"factor {factor}, charge {charge}: matrix {number} is not positive definite")
            count += 1
            size += len(lower)
    log(f"3. positivity: {count} matrices of total size {size}, exact LDL^T over Q(sqrt 5)   [{time.time() - t:.0f} s]")
    n = relations(record, sectors, anti, group)
    log(f"5. Lemma 7: {n} recorded combinations give the 6 pairs and the 45 + 15 + 1 relations   [{time.time() - t:.0f} s]")
    numbers(record, first)
    log(f"6. numbers: identity (7), mu(h_sat) = 12, the four bounds, the two records agree   [{time.time() - t:.0f} s]")
    P, F, n_orbits, n_mono = identity(unit, sectors, edges, group, log)
    log(
        f"4. identity: p has {len(P)} terms, f has {len(F)}; {n_mono} monomials in {n_orbits} orbits compared, "
        f"each coefficient of the sum over the group   [{time.time() - t:.0f} s]"
    )
    if points:
        for seed in (1, 2):
            point_test(unit, sectors, edges, group, P, seed)
        log(f"   (test of the expansion at 2 points over a prime field: agrees)   [{time.time() - t:.0f} s]")
    return count, size


def self_test(record, first):
    """wrong inputs that must be rejected; each names the item that must catch it"""
    import copy

    def variant(name, change, must):
        rec = copy.deepcopy(record)
        change(rec)
        try:
            check(rec, first, log=lambda s: None, points=False)
        except Bad as e:
            ok = must in str(e)
            print(f"  {'rejected' if ok else 'REJECTED FOR ANOTHER REASON'}: {name}: {e}"[:230])
            return ok
        print(f"  ACCEPTED (wrong): {name}")
        return False

    def entry(rec, s, b, i, j, da, db):
        blocks = rec["sectors"][s]["blocks"]
        b = [k for k, blk in enumerate(blocks) if len(blk["matrix"]) > i][b]
        x = blocks[b]["matrix"][i][j]
        x[0] += da
        x[1] += db

    def big_negative(rec):  # a diagonal entry made negative: the matrix is no longer positive definite
        rec["sectors"][3]["blocks"][0]["matrix"][0][0] = [-1, 0]

    def cancelling(rec):  # two blocks with the same forms get +D and -D: identity unchanged, one block indefinite
        sec = rec["sectors"][0]
        blk = copy.deepcopy(sec["blocks"][0])
        n = len(blk["matrix"])
        big = 10 * rec["denominator"]
        for i in range(n):
            for j in range(i + 1):
                blk["matrix"][i][j] = [-big if i == j else 0, 0]
        sec["blocks"].append(blk)
        sec["blocks"][0]["matrix"][0][0][0] += big
        for i in range(1, n):
            sec["blocks"][0]["matrix"][i][i][0] += big

    def swap_edge(rec):
        rec["edges"][0] = [0, 6]

    def rel_coeff(rec):  # the first combination is then no longer a multiple of z_v - z_v'
        rec["relations"][0]["terms"][0][3] += 1

    def rel_drop(k):  # without one of the four other combinations some relation (R1), (R2), (R3) is not shown
        return lambda rec: rec["relations"].pop(k)

    def rel_map(rec):
        g = rec["relations"][0]["terms"][0][2]
        g[0], g[1] = g[1], g[0]

    def conj_root(rec):  # an entry 2 - sqrt 5 < 0 on a new 1 x 1 block (and the identity then fails too)
        rec["sectors"][0]["blocks"].append({"forms": [[[0, 1, 0]]], "matrix": [[[2, -1]]]})

    tests = [
        ("one matrix entry + 1 unit (rational part)", lambda r: entry(r, 0, 3, 1, 0, 1, 0), "identity fails"),
        ("one matrix entry + 1 unit (sqrt 5 part)", lambda r: entry(r, 5, 2, 0, 0, 0, 1), "identity fails"),
        ("one form coefficient changed", lambda r: r["sectors"][1]["blocks"][0]["forms"][0][0].__setitem__(1, 7), "identity fails"),
        ("denominator + 1", lambda r: r.__setitem__("denominator", r["denominator"] + 1), "identity fails"),
        ("a diagonal entry made negative", big_negative, "not positive definite"),
        ("blocks that cancel in the identity, one of them negative", cancelling, "not positive definite"),
        ("a block with the entry 2 - sqrt 5", conj_root, "not positive definite"),
        ("an edge replaced", swap_edge, "not 5-regular"),
        ("a coefficient of the first combination changed", rel_coeff, "first relation"),
        ("combination 2 left out", rel_drop(1), "is not shown"),
        ("combination 3 left out", rel_drop(2), "is not shown"),
        ("combination 4 left out", rel_drop(3), "is not shown"),
        ("combination 5 left out", rel_drop(4), "is not shown"),
        ("a relation with a map that is not an automorphism", rel_map, "not an automorphism"),
        ("a bound one unit too sharp", lambda r: r["upper_end"].__setitem__("above", "510783/100000"), "record: upper_end"),
    ]
    good = sum(variant(*t) for t in tests)
    print(f"SELF-TEST: {good} of {len(tests)} wrong records rejected for the stated reason")
    return good == len(tests)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    path = args[0] if args else REPO + "branch.json.gz"
    first_path = args[1] if len(args) > 1 else REPO + "result.json"
    try:
        record, first = load(path), load(first_path)
        if "--self-test" in sys.argv:
            return 0 if self_test(record, first) else 1
        count, size = check(record, first)
    except Bad as e:
        print("REJECTED:", e)
        return 1
    print(f"ACCEPTED: {count} matrices positive definite, the identity and the relations hold exactly ({path})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
