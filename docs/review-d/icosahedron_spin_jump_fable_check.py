"""Reviewer's check of problems/icosahedron_spin_jump, written from the definitions in STATEMENT.md,
PROOF.md and PROOF_LOWFIELD.md. It loads no code from problems/; it reads the record result.json.

    uv run python docs/review-d/icosahedron_spin_jump_fable_check.py facts     # exact, a few seconds
    uv run python docs/review-d/icosahedron_spin_jump_fable_check.py sos       # the two certificates of result.json
    uv run python docs/review-d/icosahedron_spin_jump_fable_check.py numeric   # floating point, evidence only

facts    (F1) to (F5) of PROOF_LOWFIELD.md in exact arithmetic in Q(sqrt 5).
sos      The record result.json, read again with other code: the 120 automorphisms by a search of my own, the two
         test states, the deduction of the window and of the bounds for h* (written out below), both polynomial
         identities at random points of the product of twelve spheres over the field with p^2 elements, p = 2^61 - 1
         (not class by class, as verify.py does it), and that the eight matrices are positive definite: numpy
         proposes a shift and a factor, and the remainder is bounded in integer arithmetic.
numeric  The least energy at 14 fields by a descent from random states, against the two formulas of the proofs:
         the 4-theta family below h* and the decagon family above; h*, the two ends of the jump; the window.

Exit 0 only if every statement holds.
"""

from __future__ import annotations

import json
import random
import sys
from fractions import Fraction
from pathlib import Path

RECORD = Path(__file__).resolve().parents[2] / "problems" / "icosahedron_spin_jump" / "result.json"
FAILURES = []
COUNT = [0]


def check(cond, what, note=""):
    COUNT[0] += 1
    print(("ok   " if cond else "FAIL ") + what + (f"  [{note}]" if note else ""))
    if not cond:
        FAILURES.append(what)


# ------------------------------------------------------------------------------------------------
# Q(sqrt 5): a number a + b r is the pair (a, b) of Fractions
# ------------------------------------------------------------------------------------------------
class Q5:
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a, self.b = Fraction(a), Fraction(b)

    def __add__(self, o):
        o = q5(o)
        return Q5(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __neg__(self):
        return Q5(-self.a, -self.b)

    def __sub__(self, o):
        return self + (-q5(o))

    def __rsub__(self, o):
        return q5(o) - self

    def __mul__(self, o):
        o = q5(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def inv(self):
        n = self.a * self.a - 5 * self.b * self.b
        return Q5(self.a / n, -self.b / n)

    def __eq__(self, o):
        o = q5(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def sign(self):
        """The sign of a + b sqrt 5, exactly."""
        a, b = self.a, self.b
        if a >= 0 and b >= 0:
            return 1 if (a > 0 or b > 0) else 0
        if a <= 0 and b <= 0:
            return -1
        return (1 if a > 0 else -1) * (1 if a * a > 5 * b * b else -1)  # a^2 = 5 b^2 is impossible here

    def __lt__(self, o):
        return (q5(o) - self).sign() > 0

    def __float__(self):
        return float(self.a) + float(self.b) * 5**0.5

    def __repr__(self):
        return f"({self.a} + {self.b} r)"


def q5(x):
    return x if isinstance(x, Q5) else Q5(x)


R5 = Q5(0, 1)
PHI = Q5(Fraction(1, 2), Fraction(1, 2))


def dot(u, v):
    out = Q5()
    for x, y in zip(u, v):
        out = out + q5(x) * y
    return out


def icosahedron():
    """The twelve vectors: cyclic shifts of (0, +-1, +-phi). They are not scaled; |.|^2 = phi^2 + 1 = phi + 2."""
    out = []
    for shift in range(3):
        for s1 in (1, -1):
            for s2 in (1, -1):
                v = [Q5(0), Q5(s1), PHI * s2]
                out.append(tuple(v[(k - shift) % 3] for k in range(3)))
    return out


def rank(rows):
    """Rank of a matrix over Q(sqrt 5)."""
    rows = [list(map(q5, r)) for r in rows]
    rk = 0
    for col in range(len(rows[0])):
        piv = next((i for i in range(rk, len(rows)) if not rows[i][col] == 0), None)
        if piv is None:
            continue
        rows[rk], rows[piv] = rows[piv], rows[rk]
        inv = rows[rk][col].inv()
        rows[rk] = [x * inv for x in rows[rk]]
        for i in range(len(rows)):
            if i != rk and not rows[i][col] == 0:
                f = rows[i][col]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[rk])]
        rk += 1
    return rk


def facts():
    V = icosahedron()
    n2 = PHI + 2  # |V_v|^2; N_v = V_v / sqrt(n2)
    check(all(dot(v, v) == n2 for v in V), "the twelve vectors have the same length, phi^2 + 1 = phi + 2")
    # (F1): N_u.N_v is 1, -1, 1/r or -1/r; in terms of V: V_u.V_v = n2 * that; n2 / r = (phi + 2)/r = phi
    prods = {dot(u, v) for u in V for v in V}
    check(prods == {n2, -n2, PHI, -PHI}, "(F1) the products N_u.N_v are 1, -1, 1/r, -1/r only (n2/r = phi)")
    check((PHI * R5) == n2, "(F1) (phi + 2)/r = phi")
    A = [[1 if dot(u, v) == -PHI else 0 for v in V] for u in V]
    check(all(sum(row) == 5 for row in A) and all(A[i][j] == A[j][i] for i in range(12) for j in range(12)), "(F1) the graph is 5-regular")
    # the icosahedron graph is the only 5-regular graph on 12 vertices in which every edge lies in 2 triangles and
    # the non-neighbours of a vertex other than itself are a 5-cycle plus one vertex; test these and the antipode
    tri = all(sum(A[i][k] and A[j][k] for k in range(12)) == 2 for i in range(12) for j in range(12) if A[i][j])
    anti = all(sum(1 for j in range(12) if j != i and not A[i][j] and not any(A[i][k] and A[j][k] for k in range(12))) == 1 for i in range(12))
    links = all(sorted(sum(A[a][b] for b in range(12) if A[i][b]) for a in range(12) if A[i][a]) == [2] * 5 for i in range(12))
    check(tri and anti and links, "(F1) every edge is in two triangles, every link is a 5-cycle, every vertex has one antipode")
    # the same graph as the edge list of the record, by an explicit isomorphism found by search
    rec = json.loads(RECORD.read_text())
    B = [[0] * 12 for _ in range(12)]
    for a, b in rec["edges"]:
        B[a][b] = B[b][a] = 1
    check(len(isomorphisms(A, B, first_only=True)) == 1, "(F1) the graph of the rule is isomorphic to the edge list of result.json")
    # (F2)
    AV = [[sum((q5(A[u][v]) * V[v][k] for v in range(12)), Q5()) for k in range(3)] for u in range(12)]
    check(all(AV[u][k] == -(R5 * V[u][k]) for u in range(12) for k in range(3)), "(F2) A N = -r N")
    gram = [[sum((V[v][i] * V[v][j] for v in range(12)), Q5()) for j in range(3)] for i in range(3)]
    check(all(gram[i][j] == (n2 * 4 if i == j else 0) for i in range(3) for j in range(3)), "(F2) N^T N = 4 I")
    check(all(sum((V[v][k] for v in range(12)), Q5()) == 0 for k in range(3)), "(F2) 1^T N = 0")

    def matmul(X, Y):
        return [[sum(X[i][k] * Y[k][j] for k in range(12)) for j in range(12)] for i in range(12)]

    I = [[int(i == j) for j in range(12)] for i in range(12)]
    A2 = matmul(A, A)
    left = matmul([[A[i][j] - 5 * I[i][j] for j in range(12)] for i in range(12)], [[A[i][j] + I[i][j] for j in range(12)] for i in range(12)])
    prod = matmul(left, [[A2[i][j] - 5 * I[i][j] for j in range(12)] for i in range(12)])
    check(all(x == 0 for row in prod for x in row), "(F2) (A - 5)(A + 1)(A^2 - 5) = 0, so the eigenvalues are among 5, -1, r, -r")
    # multiplicities a (of 5), b (of -1), c (of r), d (of -r): a = 1 (connected), tr A = 0 and tr A^2 = 60 give
    # 5 - b + r (c - d) = 0 and 25 + b + 5 (c + d) = 60, with a + b + c + d = 12: b = 5, c = d = 3
    check(sum(A[i][i] for i in range(12)) == 0 and sum(A2[i][i] for i in range(12)) == 60, "(F2) tr A = 0 and tr A^2 = 60, so the multiplicities are 1, 5, 3, 3")
    check(rank(V) == 3, "(F2) N has rank 3")
    # (F3)
    sym = [[v[i] * v[j] for i in range(3) for j in range(i, 3)] for v in V]
    check(rank(sym) == 6, "(F3) the matrices N_v N_v^T span Sym(3)")
    # (F4): reflections in the planes with normals (1,0,0), (0,1,0), (phi^2, phi, -1)
    normals = [(Q5(1), Q5(0), Q5(0)), (Q5(0), Q5(1), Q5(0)), (PHI * PHI, PHI, Q5(-1))]

    def reflect(n, v):
        f = dot(n, v) * 2 * dot(n, n).inv()
        return tuple(v[k] - f * n[k] for k in range(3))

    ok = all(reflect(n, v) in set(V) for n in normals for v in V)
    check(ok, "(F4) the three reflections permute the twelve vectors")
    # outward normals of the chamber u >= 0, w >= 0, u phi^2 + w phi <= t: (-1,0,0), (0,-1,0), (phi^2, phi, -1)
    out = [(Q5(-1), Q5(0), Q5(0)), (Q5(0), Q5(-1), Q5(0)), normals[2]]
    n3sq = dot(out[2], out[2])  # = phi^4 + phi^2 + 1 = 4 phi^2
    check(n3sq == PHI * PHI * 4, "(F4) |(phi^2, phi, -1)| = 2 phi")
    c01 = dot(out[0], out[1])
    c02 = dot(out[0], out[2]) * (PHI * 2).inv()
    c12 = dot(out[1], out[2]) * (PHI * 2).inv()
    check(c01 == 0 and c02 == -(PHI * Fraction(1, 2)) and c12 == Q5(Fraction(-1, 2)), "(F4) the unit normals have the products 0, -phi/2, -1/2 (angles pi/2, pi/5, pi/3)")
    # the group generated by the three reflections, as permutations of the twelve vectors
    index = {v: i for i, v in enumerate(V)}
    gens = [tuple(index[reflect(n, v)] for v in V) for n in normals]
    group = {tuple(range(12))}
    frontier = list(group)
    while frontier:
        new = []
        for g in frontier:
            for s in gens:
                h = tuple(s[g[i]] for i in range(12))
                if h not in group:
                    group.add(h)
                    new.append(h)
        frontier = new
    check(len(group) == 120, "(F4) the three reflections generate a group of order 120", f"{len(group)}")
    check(all(all(A[g[i]][g[j]] == A[i][j] for i in range(12) for j in range(12)) for g in group), "(F4) its elements are automorphisms of the graph")
    check(tuple(index[tuple(-x for x in v)] for v in V) in group, "(F4) it contains -1")
    # (F5): layers of e3 = (phi^-2, 0, 1)
    e3 = (PHI.inv() * PHI.inv(), Q5(0), Q5(1))
    heights = [dot(v, e3) for v in V]
    values = sorted(set(heights), key=float)
    check(len(values) == 4 and all(heights.count(c) == 3 for c in values), "(F5) N_v.e3 takes four values, each on three vertices")
    check(values[3] == -values[0] and values[2] == -values[1] and values[2].sign() > 0, "(F5) c_4 = -c_1 and c_3 = -c_2 > 0")
    layer = [values.index(c) for c in heights]
    J = [[None] * 4 for _ in range(4)]
    okJ = True
    for v in range(12):
        for j in range(4):
            k = sum(1 for u in range(12) if A[v][u] and layer[u] == j)
            if J[layer[v]][j] is None:
                J[layer[v]][j] = k
            okJ = okJ and J[layer[v]][j] == k
    check(okJ and J == [[0, 1, 2, 2], [1, 2, 0, 2], [2, 0, 2, 1], [2, 2, 1, 0]], "(F5) the matrix J", str(J))
    # azimuths: with the scaled projections p_v = V_v - (V_v.e3 / e3.e3) e3, the sum over the neighbours u in layer j
    # of p_u / |p_u| is K_ij p_v / |p_v|. |p_v|^2 depends on the layer only; compare squares of the lengths.
    ee = dot(e3, e3)
    proj = [tuple(v[k] - dot(v, e3) * ee.inv() * e3[k] for k in range(3)) for v in V]
    len2 = [dot(p, p) for p in proj]
    check(all(len2[v] == len2[u] for v in range(12) for u in range(12) if layer[u] == layer[v]), "(F5) the length of the projection depends on the layer only")
    K = [[0, -1, -1, 1], [-1, -1, 0, -1], [-1, 0, -1, -1], [1, -1, -1, 0]]
    okK = True
    for v in range(12):
        i = layer[v]
        for j in range(4):
            s = [sum((proj[u][k] for u in range(12) if A[v][u] and layer[u] == j), Q5()) for k in range(3)]
            # s / |p_j| = K_ij p_v / |p_i|  <=>  s = K_ij p_v * q with q = |p_j| / |p_i| > 0, q^2 = len2_j / len2_i
            if K[i][j] == 0:
                okK = okK and all(x == 0 for x in s)
                continue
            lj = next(len2[u] for u in range(12) if layer[u] == j)
            # s is a multiple t of p_v; find t from a nonzero coordinate, then t has the sign of K_ij and t^2 = q^2
            k0 = next(k for k in range(3) if not proj[v][k] == 0)
            t = s[k0] * proj[v][k0].inv()
            okK = okK and all(s[k] == t * proj[v][k] for k in range(3)) and t.sign() == K[i][j] and (t * t * len2[v]) == lj
    check(okK, "(F5) the matrix K")
    check(all(all(sum((proj[u][k] for u in range(12) if layer[u] == i), Q5()) == 0 for k in range(3)) for i in range(4)), "(F5) the three azimuth vectors of a layer add up to 0")
    check(all(any(proj[v][1] == 0 for v in range(12) if layer[v] == i) for i in range(4)), "section 6: every layer has a vertex in the mirror plane w = 0")
    # the triangle D: corners are a 2-fold, a 3-fold and a 5-fold axis; 49/128 > phi^-2 and 5/8 > 1/phi
    check(PHI.inv() * PHI.inv() < Q5(Fraction(49, 128)) and PHI.inv() < Q5(Fraction(5, 8)), "49/128 > phi^-2 and 5/8 > 1/phi")
    five = (Q5(0), PHI.inv(), Q5(1))
    check(any(all(dot(five, v) * dot(five, v) * n2 == dot(five, five) * n2 * n2 for _ in [0]) for v in V), "(0, 1/phi, 1) is parallel to one of the twelve vectors (a 5-fold axis)")


def isomorphisms(A, B, first_only=False):
    """All maps f of the vertices with B[f(i)][f(j)] = A[i][j], by a search in the order of a spanning walk."""
    n = len(A)
    order = [0]
    while len(order) < n:
        order.append(next(j for j in range(n) if j not in order and any(A[i][j] for i in order)))
    out = []

    def extend(f):
        if first_only and out:
            return
        if len(f) == n:
            out.append(tuple(f[i] for i in range(n)))
            return
        v = order[len(f)]
        for img in range(n):
            if img in f.values():
                continue
            if all(B[f[u]][img] == A[u][v] for u in f):
                f[v] = img
                extend(f)
                del f[v]

    extend({})
    return out


# ------------------------------------------------------------------------------------------------
# the certificates of result.json
# ------------------------------------------------------------------------------------------------
P = 2**61 - 1  # a prime that is 3 modulo 4, so x^2 + 1 has no root and pairs (a, b) = a + b i form a field


def cmul(x, y):
    return ((x[0] * y[0] - x[1] * y[1]) % P, (x[0] * y[1] + x[1] * y[0]) % P)


def cpow(x, k):
    out = (1, 0)
    for _ in range(k):
        out = cmul(out, x)
    return out


def modq(fr):
    fr = Fraction(fr)
    return fr.numerator % P * pow(fr.denominator, -1, P) % P


def sos():
    rec = json.loads(RECORD.read_text(), parse_float=lambda t: (_ for _ in ()).throw(ValueError("float in the record")))
    edges = [tuple(e) for e in rec["edges"]]
    A = [[0] * 12 for _ in range(12)]
    for a, b in edges:
        A[a][b] = A[b][a] = 1
    check(len(set(edges)) == 30 and all(sum(r) == 5 for r in A), "30 edges, 5 at each vertex")
    group = isomorphisms(A, A)
    check(len(group) == 120, "the graph of the record has 120 automorphisms", str(len(group)))
    h0 = Fraction(rec["field"])

    def state(rows):
        s = [tuple(Fraction(x) for x in row) for row in rows]
        unit = all(x * x + y * y + z * z == 1 for x, y, z in s)
        M = sum(z for _, _, z in s)
        H = sum(sum(p * q for p, q in zip(s[a], s[b])) for a, b in edges) - h0 * M
        return unit, M, H

    u1, m_low, e_low = state(rec["low_state"])
    u2, m_high, e_high = state(rec["high_state"])
    check(u1 and u2 and len(rec["low_state"]) == 12 and len(rec["high_state"]) == 12, "both test states consist of twelve rational unit vectors")
    a, b = Fraction(rec["window"]["low"]), Fraction(rec["window"]["high"])
    c, m, g = (Fraction(rec["window_certificate"][k]) for k in ("c", "m", "g"))
    floor = Fraction(rec["energy_floor"])
    # The deduction, from (W) H_h0 >= g - c (M - m)^2 and (E) H_h0 >= floor for all states, with H_h = H_h0 - (h - h0) M.
    # Window: a ground state s at h with a <= M(s) <= b has H_h0(s) >= bound := g - c max((a - m)^2, (b - m)^2), and
    # H_h(s) <= H_h(t) for both test states t. For h >= h0 take the high state: bound - e_high <= (h - h0)(M - m_high) <= 0.
    # For h <= h0 take the low state: bound - e_low <= (h - h0)(M - m_low) <= 0. Both contradict bound > max(e_low, e_high).
    bound = g - c * max((a - m) ** 2, (b - m) ** 2)
    check(c >= 0 and m_low < a < b < m_high and bound > max(e_low, e_high), "the window follows from (W)", f"bound - max = {float(bound - max(e_low, e_high)):.3e}")
    # h*: a ground state s at h with M >= b has floor - (h - h0) M <= H_h(s) <= e_low - (h - h0) m_low, so
    # h - h0 >= -(e_low - floor)/(M - m_low) >= -(e_low - floor)/(b - m_low). Below that field every ground state has
    # M < a. In the same way a ground state with M <= a needs h - h0 <= (e_high - floor)/(m_high - a).
    lo = h0 - (e_low - floor) / (b - m_low)
    hi = h0 + (e_high - floor) / (m_high - a)
    check(floor <= min(e_low, e_high) and Fraction(rec["critical_field"]["above"]) < lo and hi < Fraction(rec["critical_field"]["below"]), "the bounds for h* follow from (E)", f"{float(lo):.7f} < h* < {float(hi):.7f}")
    check(Fraction(rec["jump"]) <= b - a, "the recorded jump is at most the width of the window")

    # the matrices: entry [p, q, x1, x2] stands for the entries (p, q), (q, p) and their images under the group
    blocks = []
    for block in rec["blocks"]:
        index = {}
        cells = [{}, {}]
        clash = False
        for p, q, x1, x2 in block:
            for gmap in group:
                ia = index.setdefault(tuple(sorted((gmap[s], k, ch) for s, k, ch in p)), len(index))
                ib = index.setdefault(tuple(sorted((gmap[s], k, ch) for s, k, ch in q)), len(index))
                for cell, x in zip(cells, (x1, x2)):
                    for key in ((ia, ib), (ib, ia)):
                        if key in cell and cell[key] != x:
                            clash = True
                        cell[key] = x
        blocks.append((index, cells))
        check(not clash, f"block of size {len(index)}: no pair of monomials gets two values")
    units = [int(rec["window_certificate"]["denominator"]), int(rec["energy_certificate"]["denominator"])]

    # the identities at random points: unit * (H_h0 + c (M - m)^2 - g) = sum over blocks of sum M[a][b] conj(mono_a) mono_b
    rng = random.Random(20261225)
    targets = [(c, m, g), (Fraction(0), Fraction(0), floor)]
    points = 12
    bad = [0, 0]
    for _ in range(points):
        while True:
            pa = [(rng.randrange(P), rng.randrange(P)) for _ in range(12)]
            if all((1 + s * s + t * t) % P for s, t in pa):
                break
        xyz = []
        for s, t in pa:
            d = pow(1 + s * s + t * t, -1, P)
            xyz.append((2 * s * d % P, 2 * t * d % P, (1 - s * s - t * t) * d % P))
        assert all((x * x + y * y + z * z) % P == 1 for x, y, z in xyz)
        Mv = sum(z for _, _, z in xyz) % P
        H0 = sum(sum(p * q for p, q in zip(xyz[i], xyz[j])) for i, j in edges) % P
        for n, (cc, mm, gg) in enumerate(targets):
            left = (H0 - modq(h0) * Mv + modq(cc) * (Mv - modq(mm)) ** 2 - modq(gg)) % P * (units[n] % P) % P
            right = (0, 0)
            for index, cells in blocks:
                val = [None] * len(index)
                for mono, i in index.items():
                    w = (1, 0)
                    for s, k, ch in mono:
                        x, y, z = xyz[s]
                        w = cmul(w, (pow(z, k, P), 0))
                        w = cmul(w, cpow((x, y) if ch >= 0 else (x, (-y) % P), abs(ch)))
                    val[i] = w
                re = im = 0
                for (i, j), x in cells[n].items():
                    # conj(val_i) val_j
                    re += x * (val[i][0] * val[j][0] + val[i][1] * val[j][1])
                    im += x * (val[i][0] * val[j][1] - val[i][1] * val[j][0])
                right = ((right[0] + re) % P, (right[1] + im) % P)
            if right != (left, 0):
                bad[n] += 1
    check(bad[0] == 0, f"window certificate: the identity holds at {points} random points of the twelve spheres modulo 2^61 - 1")
    check(bad[1] == 0, f"energy certificate: the identity holds at {points} random points of the twelve spheres modulo 2^61 - 1")
    # a changed constant must be noticed at such a point: g + 1/10^9
    #   (the same code path, one point)
    s_t = [(rng.randrange(P), rng.randrange(P)) for _ in range(12)]
    xyz = []
    for s, t in s_t:
        d = pow(1 + s * s + t * t, -1, P)
        xyz.append((2 * s * d % P, 2 * t * d % P, (1 - s * s - t * t) * d % P))
    Mv = sum(z for _, _, z in xyz) % P
    H0 = sum(sum(p * q for p, q in zip(xyz[i], xyz[j])) for i, j in edges) % P
    left_true = (H0 - modq(h0) * Mv + modq(c) * (Mv - modq(m)) ** 2 - modq(g)) % P
    left_wrong = (H0 - modq(h0) * Mv + modq(c) * (Mv - modq(m)) ** 2 - modq(g + Fraction(1, 10**9))) % P
    check(left_true != left_wrong, "control: g + 10^-9 gives another left side at a random point")

    # Positive definiteness, exactly. With X = matrix / unit, numpy proposes delta (half of the least eigenvalue it
    # reports) and a factor L of X - delta I. Both are only proposals. With L rounded to integers Li / 2^80 and
    # delta to di / 2^160, the remainder E = X - delta I - L L^T is computed in integers, and
    #     X = L L^T + delta I + E  >=  (delta - |E|) I,    |E| <= the largest absolute row sum of E (E is symmetric).
    # So X is positive definite if that row sum is less than delta. Nothing here depends on the accuracy of numpy.
    import numpy as np

    SH = 80
    for index, cells in blocks:
        size = len(index)
        for n, name in enumerate(("window", "energy")):
            unit = units[n]
            Q = [[0] * size for _ in range(size)]
            for (i, j), x in cells[n].items():
                Q[i][j] = x
            sym = all(Q[i][j] == Q[j][i] for i in range(size) for j in range(i))
            X = np.array([[float(Fraction(x, unit)) for x in row] for row in Q])
            ev = np.linalg.eigvalsh(X)
            ok, note = sym and ev[0] > 0, f"least eigenvalue about {ev[0]:.3e}"
            if ok:
                try:
                    L = np.linalg.cholesky(X - ev[0] / 2 * np.eye(size))
                except np.linalg.LinAlgError:
                    ok = False
            if ok:
                Li = [[int(round(Fraction(float(L[i, k])) * 2**SH)) for k in range(i + 1)] for i in range(size)]
                di = int(Fraction(float(ev[0] / 2)) * 2 ** (2 * SH))
                worst = 0
                rowsum = [0] * size
                for i in range(size):
                    a = Li[i]
                    for j in range(i + 1):
                        b = Li[j]
                        e = Q[i][j] * 2 ** (2 * SH) - unit * sum(x * y for x, y in zip(a, b))  # zip stops at j + 1
                        if i == j:
                            e -= unit * di
                            rowsum[i] += abs(e)
                        else:
                            rowsum[i] += abs(e)
                            rowsum[j] += abs(e)
                worst = max(rowsum)
                ok = worst < unit * di
                note += f"; delta = {di / 2 ** (2 * SH):.3e}, remainder {worst / unit / 2 ** (2 * SH):.3e}"
            check(ok, f"{name} certificate, matrix of size {size}: positive definite, by an exact remainder", note)


# ------------------------------------------------------------------------------------------------
# floating point: the least energy against the two families
# ------------------------------------------------------------------------------------------------
def numeric():
    import numpy as np

    r = 5**0.5
    phi = (1 + r) / 2
    V = np.array([[float(x) for x in v] for v in icosahedron()]) / np.sqrt(phi * phi + 1)
    G = V @ V.T
    A = (np.abs(G + 1 / r) < 1e-9).astype(float)
    nbr = [np.nonzero(A[i])[0] for i in range(12)]
    hsat = 5 + r

    def energy(S, h):
        return 0.5 * np.einsum("...ik,ij,...jk->...", S, A, S) - h * S[..., 2].sum(axis=-1)

    def descend(h, starts, sweeps, seed):
        """Each spin in turn is set against its local field; the energy never rises."""
        rng = np.random.default_rng(seed)
        S = rng.normal(size=(starts, 12, 3))
        S /= np.linalg.norm(S, axis=2, keepdims=True)
        zhat = np.array([0.0, 0.0, 1.0])
        for _ in range(sweeps):
            for i in range(12):
                f = S[:, nbr[i], :].sum(axis=1) - h * zhat
                S[:, i, :] = -f / np.linalg.norm(f, axis=1, keepdims=True)
        E = energy(S, h)
        k = int(np.argmin(E))
        return float(E[k]), float(S[k, :, 2].sum()), E, S

    # the 4-theta family, from the definition of the state (layers and azimuths of e3)
    e3 = np.array([phi**-2, 0.0, 1.0])
    e3u = e3 / np.linalg.norm(e3)
    heights = V @ e3u
    values = np.unique(np.round(heights, 9))
    layer = np.array([int(np.argmin(np.abs(values - x))) for x in heights])
    ax1 = np.array([1.0, 0.0, -(phi**-2)])
    ax1 /= np.linalg.norm(ax1)  # in the mirror plane w = 0 and orthogonal to e3
    ax2 = np.cross(e3u, ax1)
    pr = V - np.outer(heights, e3u)
    az = np.stack([pr @ ax1, pr @ ax2], axis=1)
    az /= np.linalg.norm(az, axis=1, keepdims=True)

    def four_theta(t):
        S = np.zeros((12, 3))
        S[:, 2] = np.cos(t[layer])
        S[:, :2] = np.sin(t[layer])[:, None] * az
        return S

    def g(t, h):
        return float(energy(four_theta(t), h))

    def grad(t, h, d=1e-6):
        return np.array([(g(t + d * e, h) - g(t - d * e, h)) / (2 * d) for e in np.eye(4)])

    def hess(t, h, d=1e-4):
        return np.array([(grad(t + d * e, h) - grad(t - d * e, h)) / (2 * d) for e in np.eye(4)])

    def newton(t, h):
        for _ in range(30):
            step = np.linalg.solve(hess(t, h), -grad(t, h))
            t = t + step
            if np.abs(step).max() < 1e-12:
                break
        return t

    # the branch of critical points of g_h that starts at h = 0 with cos t_i = c_i/|e3|, followed in 600 steps to 2.95
    grid = np.linspace(0, 2.95, 601)
    on_grid = [newton(np.arccos(np.clip(values, -1, 1)), 0.0)]
    for h in grid[1:]:
        on_grid.append(newton(on_grid[-1], h))

    def branch(h_end):
        k = min(int(h_end / (grid[1] - grid[0])), 600)
        return newton(on_grid[k], h_end)

    def F3(h):
        t = branch(h)
        S = four_theta(t)
        return float(energy(S, h)), float(S[:, 2].sum()), t

    def Eu(h):
        return -5 * r - 2 * h - 5 * (h - 1) ** 2 / (4 + r)

    def mu(h):
        return 2 + 10 * (h - 1) / (4 + r)

    # the energy formula of the 4-theta state with J and K
    J = np.array([[0, 1, 2, 2], [1, 2, 0, 2], [2, 0, 2, 1], [2, 2, 1, 0]], dtype=float)
    K = np.array([[0, -1, -1, 1], [-1, -1, 0, -1], [-1, 0, -1, -1], [1, -1, -1, 0]], dtype=float)
    rng = np.random.default_rng(7)
    worst = 0.0
    for _ in range(50):
        t, h = rng.uniform(0, np.pi, 4), rng.uniform(0, 8)
        formula = 1.5 * (np.cos(t) @ J @ np.cos(t) + np.sin(t) @ K @ np.sin(t)) - 3 * h * np.cos(t).sum()
        worst = max(worst, abs(formula - g(t, h)))
    check(worst < 1e-10, "the energy g_h of a 4-theta state is the formula with J and K, at 50 random points", f"{worst:.1e}")

    # h* as the zero of F_3 - E_u
    lo, hi = 2.93, 2.95
    for _ in range(40):
        mid = (lo + hi) / 2
        if F3(mid)[0] - Eu(mid) < 0:
            lo = mid
        else:
            hi = mid
    hstar = (lo + hi) / 2
    f3, m3, t3 = F3(hstar)
    check(2.93806899745 - 2e-9 < hstar < 2.93806899747 + 2e-9, "Corollary L10: h* = 2.938068997(46)", f"{hstar:.11f}")
    check(abs(m3 - 4.714614905) < 2e-8 and abs(mu(hstar) - 5.107838155) < 2e-8, "Corollary L10: the jump is from 4.71461490 to 5.10783815", f"{m3:.9f}, {mu(hstar):.9f}, size {mu(hstar) - m3:.9f}")
    check(2.93806 < hstar < 2.93808 and 0.40602 < hstar / hsat < 0.40604, "Theorem (c): 2.93806 < h* < 2.93808 and 0.40602 < h*/h_sat < 0.40604")
    check(m3 < 4.7228 and mu(hstar) > 5.0992, "the window [4.7228, 5.0992] lies inside the jump")
    c3, c4 = np.cos(t3[2]), np.cos(t3[3])
    check(0 < c3 < c4 and np.sin(t3[2]) > 0 and np.sin(t3[3]) > 0, "0 < cos t_3 < cos t_4 and sin t_3, sin t_4 > 0 at h*")

    # the decagon state of Theorem 10 at one field, from its description: energy E_u and magnetization mu
    h = 4.0
    antipode = int(np.argmin(G[0]))
    ring = [v for v in range(12) if v not in (0, antipode)]
    # order the ring by the angle around the axis through vertex 0
    axis = V[0]
    b1 = np.cross(axis, [0.3, 0.5, 0.8])
    b1 /= np.linalg.norm(b1)
    b2 = np.cross(axis, b1)
    by_angle = sorted(ring, key=lambda v: np.arctan2(V[v] @ b2, V[v] @ b1))
    # the ring is the circulant graph with steps 1 and 2 (PROOF.md, part 2) in one of the orders k -> m k of the ten angles
    ang = None
    for mult in (1, 3, 7, 9):
        cand = [by_angle[(mult * k) % 10] for k in range(10)]
        if all(A[cand[k], cand[(k + 1) % 10]] == 1 and A[cand[k], cand[(k + 2) % 10]] == 1 for k in range(10)):
            ang = cand
    check(ang is not None and all(A[0, v] + A[antipode, v] == 1 for v in ring) and A[ring][:, ring].sum() == 40, "without two antipodal vertices the graph is the circulant graph on 10 vertices with steps 1 and 2")
    zz = (h - 1) / (4 + r)
    S = np.zeros((12, 3))
    S[0] = S[antipode] = [0, 0, 1]
    for k, v in enumerate(ang):
        a = np.deg2rad(108.0 * k)
        S[v] = [np.sqrt(1 - zz * zz) * np.cos(a), np.sqrt(1 - zz * zz) * np.sin(a), zz]
    check(abs(float(energy(S, h)) - Eu(h)) < 1e-10 and abs(S[:, 2].sum() - mu(h)) < 1e-12, "the decagon state at h = 4 has the energy E_u(h) and the magnetization mu(h)", f"{float(energy(S, h)) - Eu(h):.1e}")

    # the least energy found by descent, against min(F_3, E_u) below h_sat and 30 - 12 h above
    fields = [0.0, 0.3, 0.8, 1.5, 2.2, 2.7, 2.9, 2.93, 2.95, 3.2, 4.0, 5.5, 7.0, 7.5]
    for k, h in enumerate(fields):
        e, mag, allE, S = descend(h, 400, 6000, 1000 + k)
        if h >= hsat:
            want, name, zs = 30 - 12 * h, "aligned", np.ones(12)
        elif h > hstar:
            want, name, zs = Eu(h), "decagon", np.array([1.0, 1.0] + [(h - 1) / (4 + r)] * 10)
        else:
            want, _, t = F3(h)
            name, zs = "4-theta", np.repeat(np.cos(t), 3)
        other = Eu(h) if name == "4-theta" else (F3(h)[0] if name == "decagon" and h < 2.938115 else None)
        okay = abs(e - want) < 2e-7 and allE.min() > want - 1e-9
        if other is not None:
            okay = okay and want <= other + 1e-12
        in_window = 4.7228 <= mag <= 5.0992
        check(okay and not in_window, f"h = {h}: the least energy of 400 descents is that of the {name} family", f"found {e:.9f}, formula {want:.9f}, M = {mag:.6f}")
        # Theorem L (ii), Theorem 10: every ground state is an image of the state of the family under an automorphism
        # and O(2); neither changes the multiset of the z components. Compare it for every descent that came within
        # 10^-8 of the least energy. Only for h >= 2.2: at smaller fields the energies of the other axes differ from
        # the least one by a quantity of the size h^6 (PROOF_LOWFIELD.md, "Small fields"), and these descents do not
        # resolve that. So part (ii) of Theorem L at small fields is not tested here.
        if h >= 2.2:
            best = S[allE < want + 1e-8]
            dev = np.abs(np.sort(best[:, :, 2], axis=1) - np.sort(zs)).max() if len(best) else 9.0
            check(dev < 2e-3, f"h = {h}: all {len(best)} descents that reach it have the z components of the {name} state", f"largest difference {dev:.1e}")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "facts"
    {"facts": facts, "sos": sos, "numeric": numeric}[mode]()
    print(f"{COUNT[0]} statements, {len(FAILURES)} failures")
    sys.exit(1 if FAILURES else 0)
