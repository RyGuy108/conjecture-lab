"""Independent check of problems/polynomial_preserving_maps/PROOF.md, written for the review.

Run from the repo root:
    uv run python docs/review-d/polynomial_preserving_maps_fable_check.py

Standard library only, whole numbers only, nothing imported from the repository. Finite fields are built here, from a
modulus found by search. Everything is computed from the definitions of PROOF.md (P, L, s, H, phi_k, D, rad P, L_P),
not from the formulas it proves. It prints one line per check and ends with "checks: N, failures: 0"; the exit code
is 0 only if every statement holds and every wrong variant is noticed.

Only one file of the repository is read, if it is there: problems/polynomial_preserving_maps/result.json, to compare
the recorded examples with the constructions of the proof.
"""

import itertools
import json
import os
import random
import sys
import time
from operator import itemgetter

RECORD = "problems/polynomial_preserving_maps/result.json"
SEED = 20261228
CHECKS = 0
FAILS = 0
WRONG = 0


def check(ok, text):
    global CHECKS, FAILS
    CHECKS += 1
    if not ok:
        FAILS += 1
    print(("ok: " if ok else "FAIL: ") + text, flush=True)


def wrong(bad, total, text):
    """A wrong variant. It is noticed if at least one of the cases tried fails."""
    global CHECKS, FAILS, WRONG
    CHECKS += 1
    if bad > 0:
        WRONG += 1
        print(f"noticed, wrong variant: {text}: fails in {bad} of {total} cases", flush=True)
    else:
        FAILS += 1
        print(f"FAIL: wrong variant not noticed: {text} ({total} cases)", flush=True)


# ---------------------------------------------------------------------------------------------------------------
# Finite fields. An element is a whole number below q = p^e; its digits in the base p are the coefficients of a
# polynomial in t of degree below e.


class GF:
    def __init__(self, p, e, modulus=None):
        q = p**e
        self.p, self.e, self.q = p, e, q
        dig = [[x // p**i % p for i in range(e)] for x in range(q)]

        def num(d):
            return sum((c % p) * p**i for i, c in enumerate(d))

        self.add = [[num([a + b for a, b in zip(dig[x], dig[y])]) for y in range(q)] for x in range(q)]
        self.neg = [num([-a for a in dig[x]]) for x in range(q)]

        def product(x, y, mod):
            long = [0] * (2 * e - 1)
            for i, a in enumerate(dig[x]):
                for j, b in enumerate(dig[y]):
                    long[i + j] += a * b
            for i in range(2 * e - 2, e - 1, -1):
                top, long[i] = long[i], 0
                for j in range(e):
                    long[i - e + j] -= top * mod[j]
            return num(long[:e])

        tries = [list(modulus)] if modulus else [list(m) + [1] for m in itertools.product(range(p), repeat=e)]
        for mod in tries:
            mul = [[product(x, y, mod) for y in range(q)] for x in range(q)]
            if all(1 in row for row in mul[1:]):
                break
        else:
            raise ValueError("no field")
        self.modulus, self.mul = mod, mul
        self.inv = [None] + [row.index(1) for row in mul[1:]]
        self.pw = [[1] * q]  # pw[n][x] = x^n
        for _ in range(2 * q + 2):
            self.pw.append([mul[a][x] for x, a in enumerate(self.pw[-1])])
        frob = self.pw[p]
        self.root = [None] * q  # p-th roots
        for x in range(q):
            self.root[frob[x]] = x

    def axioms(self):
        q, add, mul, neg = self.q, self.add, self.mul, self.neg
        r = range(q)
        ok = all(add[x][y] == add[y][x] and mul[x][y] == mul[y][x] for x in r for y in r)
        ok = ok and all(add[0][x] == x and mul[1][x] == x and mul[0][x] == 0 and add[x][neg[x]] == 0 for x in r)
        ok = ok and all(add[add[x][y]][z] == add[x][add[y][z]] for x in r for y in r for z in r)
        ok = ok and all(mul[mul[x][y]][z] == mul[x][mul[y][z]] for x in r for y in r for z in r)
        ok = ok and all(mul[x][add[y][z]] == add[mul[x][y]][mul[x][z]] for x in r for y in r for z in r)
        ok = ok and all(mul[x][self.inv[x]] == 1 for x in range(1, q))
        # characteristic p: 1 added p times is 0, and no fewer times
        s, steps = 1, 1
        while s:
            s, steps = add[s][1], steps + 1
        return ok and steps == self.p

    def frobenius(self):
        """x -> x^p is additive and a bijection, so p-th roots exist, are unique, and taking them is additive."""
        q, add, f = self.q, self.add, self.pw[self.p]
        return sorted(f) == list(range(q)) and all(f[add[x][y]] == add[f[x]][f[y]] for x in range(q) for y in range(q))


FIELDS = {}


def gf(p, e):
    if (p, e) not in FIELDS:
        FIELDS[p, e] = GF(p, e)
    return FIELDS[p, e]


def lin(F, X, c, Y):
    """X + cY."""
    add, mc = F.add, F.mul[c]
    return [add[a][mc[b]] for a, b in zip(X, Y)]


def rank(F, rows, stop=None):
    add, mul, neg, inv = F.add, F.mul, F.neg, F.inv
    basis = {}
    for row in rows:
        row = list(row)
        while True:
            i = next((j for j, a in enumerate(row) if a), None)
            if i is None:
                break
            if i in basis:
                f = neg[row[i]]
                row = [add[a][mul[f][b]] for a, b in zip(row, basis[i])]
            else:
                f = inv[row[i]]
                basis[i] = [mul[f][a] for a in row]
                break
        if stop is not None and len(basis) >= stop:
            break
    return len(basis)


# ---------------------------------------------------------------------------------------------------------------
# Polynomials in several variables over a field: {powers: coefficient}.


def padd(F, f, g):
    out = dict(f)
    for key, c in g.items():
        s = F.add[out.get(key, 0)][c]
        if s:
            out[key] = s
        else:
            out.pop(key, None)
    return out


def pneg(F, f):
    return {key: F.neg[c] for key, c in f.items()}


def pmul(F, f, g):
    out = {}
    add, mul = F.add, F.mul
    for a, x in f.items():
        for b, y in g.items():
            key = tuple(i + j for i, j in zip(a, b))
            out[key] = add[out.get(key, 0)][mul[x][y]]
    return {key: c for key, c in out.items() if c}


def ppow(F, f, n, nv):
    out = {(0,) * nv: 1}
    for _ in range(n):
        out = pmul(F, out, f)
    return out


def pderiv(F, f, i):
    """The formal partial derivative in the variable i. The whole number k means 1 + ... + 1 (k times)."""
    out = {}
    for key, c in f.items():
        k = key[i] % F.p
        if k:
            new = key[:i] + (key[i] - 1,) + key[i + 1 :]
            out[new] = F.add[out.get(new, 0)][F.mul[c][k]]
    return {key: c for key, c in out.items() if c}


def compiled(f):
    return [(c, [(i, k) for i, k in enumerate(key) if k]) for key, c in f.items()]


def peval(F, terms, X):
    add, mul, pw = F.add, F.mul, F.pw
    total = 0
    for c, factors in terms:
        for i, k in factors:
            c = mul[c][pw[k][X[i]]]
        total = add[total][c]
    return total


class Sym:
    """L, s and H of PROOF.md section 2 with polynomials in place of numbers."""

    def __init__(self, F, nv):
        self.F, self.nv, self.p = F, nv, F.p

    def var(self, i):
        return {tuple(1 if j == i else 0 for j in range(self.nv)): 1}

    def A(self, *fs):
        out = {}
        for f in fs:
            out = padd(self.F, out, f)
        return out

    def M(self, *fs):
        out = {(0,) * self.nv: 1}
        for f in fs:
            out = pmul(self.F, out, f)
        return out

    def N(self, f):
        return pneg(self.F, f)

    def P(self, f, n):
        return ppow(self.F, f, n, self.nv)

    def L(self, z, ab):
        p, out = self.p, {}
        for j in range(1, p):
            out = self.A(out, self.M(self.P(z[0], p - 1 - j), self.P(z[1], j - 1), z[2], ab[j - 1]))
        for j in range(p):
            out = self.A(out, self.N(self.M(self.P(z[0], p - 1 - j), self.P(z[1], j), ab[p - 1 + j])))
        return out

    def s(self, v):
        p = self.p
        a = [self.M(self.P(v[0], j), self.P(v[1], p - j)) for j in range(1, p)]
        b = [self.M(self.P(v[0], j), self.P(v[1], p - 1 - j), v[2]) for j in range(p)]
        return a + b

    def H(self, z, v):
        return self.L(z, self.s(v))


# ---------------------------------------------------------------------------------------------------------------
# Theorem 1: the definitions of sections 2 and 3. A point is a list (x_1, x_2, x_3, a_1..a_(p-1), b_0..b_(p-1)).


class T1:
    def __init__(self, F, b_minus=True):
        self.F = F
        p = self.p = F.p
        n = self.n = 2 * p + 2
        self.A = {j: 2 + j for j in range(1, p)}
        self.B = {j: 2 + p + j for j in range(p)}
        poly = {}

        def put(coefficient, powers):
            key = [0] * n
            for i, k in powers:
                key[i] += k
            assert tuple(key) not in poly
            poly[tuple(key)] = coefficient

        put(1, [(0, p - 1), (1, p - 1), (2, 1)])
        for j in range(1, p):
            put(1, [(2, 1), (0, p - 1 - j), (1, j - 1), (self.A[j], p)])
        for j in range(p):
            put(F.neg[1] if b_minus else 1, [(0, p - 1 - j), (1, j), (self.B[j], p)])
        self.poly = poly
        self.terms = compiled(poly)

    def P(self, X):
        return peval(self.F, self.terms, X)

    def L(self, z, ab):
        F, p = self.F, self.p
        add, mul, neg, pw = F.add, F.mul, F.neg, F.pw
        z1, z2, z3 = z
        total = 0
        for j in range(1, p):
            total = add[total][mul[mul[mul[pw[p - 1 - j][z1]][pw[j - 1][z2]]][z3]][ab[j - 1]]]
        for j in range(p):
            total = add[total][neg[mul[mul[pw[p - 1 - j][z1]][pw[j][z2]]][ab[p - 1 + j]]]]
        return total

    def s(self, v, swapped=False):
        F, p = self.F, self.p
        mul, pw = F.mul, F.pw
        v1, v2, v3 = v
        if swapped:  # wrong on purpose: the formulas of a_j and b_j exchanged
            a = [mul[mul[pw[j][v1]][pw[p - 1 - j][v2]]][v3] for j in range(1, p)]
            b = [mul[pw[j][v1]][pw[p - j][v2]] for j in range(p)]
        else:
            a = [mul[pw[j][v1]][pw[p - j][v2]] for j in range(1, p)]
            b = [mul[mul[pw[j][v1]][pw[p - 1 - j][v2]]][v3] for j in range(p)]
        return a + b

    def H(self, z, v):
        return self.L(z, self.s(v))

    def phi_k(self, k, X, variant=""):
        F = self.F
        add, mul = F.add, F.mul
        x = list(X[:3])
        v = x if variant == "no roots" else [F.root[t] for t in x]
        sv = self.s(v, swapped=variant == "s swapped")
        r = add[1][k] if variant == "1 + k" else add[1][F.neg[k]]
        mk, mr = mul[k], mul[r]
        return x + [add[mk[t]][mr[u]] for t, u in zip(X[3:], sv)]

    def D(self, k, X, variant=""):
        F, p = self.F, self.p
        back = F.inv[k]
        out = list(X)
        out[2] = F.mul[F.pw[1 if variant == "D with 1/k on x_3" else p][back]][X[2]]
        for j in range(p):
            out[self.B[j]] = F.mul[back][X[self.B[j]]]
        if variant == "D also on a":
            for j in range(1, p):
                out[self.A[j]] = F.mul[back][X[self.A[j]]]
        return out

    def phi(self, k, X, variant=""):
        Y = self.phi_k(k, X, variant)
        return Y if variant == "without D" else self.D(k, Y, variant)


def t1_random(T, rng, per_k, name):
    F, p, n = T.F, T.p, T.n
    add, mul, neg, inv, pw, root, q = F.add, F.mul, F.neg, F.inv, F.pw, F.root, F.q
    names = ["z", "H(z;z)", "(1)", "(2)", "display", "phi_k", "D", "phi", "homogeneous"]
    bad = dict.fromkeys(names, 0)
    total = 0
    for k in range(2, q):  # the elements 0 and 1 are the numbers 0 and 1
        kp = pw[p][k]
        one_k = add[1][neg[k]]
        for _ in range(per_k):
            X = [rng.randrange(q) for _ in range(n)]
            Y = [rng.randrange(q) for _ in range(n)]
            c = rng.randrange(q)
            total += 1
            W = lin(F, X, c, Y)
            PX, PW = T.P(X), T.P(W)
            v, w, m = [root[t] for t in X[:3]], [root[t] for t in Y[:3]], root[c]
            z = [root[t] for t in W[:3]]
            bad["z"] += z != lin(F, v, m, w)
            Hzz = T.H(z, z)
            bad["H(z;z)"] += Hzz != neg[mul[mul[pw[p - 1][z[0]]][pw[p - 1][z[1]]]][z[2]]]
            bad["(1)"] += PW != pw[p][add[T.L(z, W[3:])][neg[Hzz]]]
            mid = add[T.H(z, v)][mul[pw[p][m]][T.H(z, w)]]
            bad["(2)"] += mid != Hzz
            fX, fY = T.phi_k(k, X), T.phi_k(k, Y)
            PU = T.P(lin(F, fX, c, fY))
            bad["display"] += root[PU] != add[add[mul[k][T.L(z, W[3:])]][mul[one_k][mid]]][neg[Hzz]]
            bad["phi_k"] += PU != mul[kp][PW]
            bad["D"] += T.P(T.D(k, X)) != mul[inv[kp]][PX]
            bad["phi"] += T.P(lin(F, T.D(k, fX), c, T.D(k, fY))) != PW
            bad["homogeneous"] += T.P([mul[c][t] for t in X]) != mul[pw[2 * p - 1][c]][PX]
    what = {
        "z": "z_i = (x_i + c y_i)^(1/p) for z = v + m w (section 3)",
        "H(z;z)": "H(z; z) = -M (section 2)",
        "(1)": "formula (1) at X + cY",
        "(2)": "identity (2)",
        "display": "P(phi_k(X) + c phi_k(Y))^(1/p) = k L(z; ..) + (1-k)[H(z;v) + m^p H(z;w)] - H(z;z) (display of section 3)",
        "phi_k": "P(phi_k(X) + c phi_k(Y)) = k^p P(X + cY)",
        "D": "P(D X) = k^(-p) P(X)",
        "phi": "P(phi(X) + c phi(Y)) = P(X + cY) for phi = D phi_k",
        "homogeneous": "P(cX) = c^(2p-1) P(X)",
    }
    for key in names:
        check(bad[key] == 0, f"Theorem 1, {name}: {what[key]}: {total} random triples (X, Y, c), every k other than 0, 1 ({q - 2} values, {per_k} each), seed {SEED}")


def t1_wrong(T, rng, variant, trials, name, U=None):
    """Count the triples at which the changed map does not preserve the polynomial of U (default: of T)."""
    F, n, q = T.F, T.n, T.F.q
    U = U or T
    bad = 0
    for _ in range(trials):
        k = rng.randrange(2, q)
        X = [rng.randrange(q) for _ in range(n)]
        Y = [rng.randrange(q) for _ in range(n)]
        c = rng.randrange(q)
        bad += U.P(lin(F, T.phi(k, X, variant), c, T.phi(k, Y, variant))) != U.P(lin(F, X, c, Y))
    wrong(bad, trials, f"Theorem 1, {name}: {variant if U is T else 'the sign of the b-sum in P turned'}, random triples")


def t1_structure(T, rng, name, samples):
    """Degree, variables, not additive, dim L_P, and section 4 step by step."""
    F, p, n = T.F, T.p, T.n
    add, mul, neg, pw, root, q = F.add, F.mul, F.neg, F.pw, F.root, F.q
    check(all(sum(key) == 2 * p - 1 for key in T.poly) and len(T.poly) == 2 * p, f"Theorem 1, {name}: P has {2 * p} different monomials, all of degree 2p - 1 = {2 * p - 1}")
    check(all(any(key[i] for key in T.poly) for i in range(n)) and n == 2 * p + 2, f"Theorem 1, {name}: P has 2p + 2 = {n} variables and every one occurs")
    check(2 * p - 1 < q, f"Theorem 1, {name}: deg P = {2 * p - 1} < |F| = {q}")

    # not additive: the pair named by the proof's reason, x_1 = 1 and x_2 = 1
    X, Y = [0] * n, [0] * n
    X[0], Y[1] = 1, 1
    S = lin(F, X, 1, Y)
    pairs = [(k, T.phi(k, S), lin(F, T.phi(k, X), 1, T.phi(k, Y))) for k in range(2, q)]
    check(all(a != b for _, a, b in pairs), f"Theorem 1, {name}: phi is not additive for every k other than 0, 1: X = e_(x_1), Y = e_(x_2); for k = 2: phi(X + Y) = {pairs[0][1]}, phi(X) + phi(Y) = {pairs[0][2]}")

    # dim L_P from the formal partial derivatives
    partial = [pderiv(F, T.poly, i) for i in range(n)]
    check(all(not f for f in partial[3:]) and all(partial[:3]), f"Theorem 1, {name}: the formal partial derivatives in all a_j and b_j are the zero polynomial, those in x_1, x_2, x_3 are not; so dim L_P <= 3")
    grads = [compiled(f) for f in partial]
    points = [[rng.randrange(q) for _ in range(n)] for _ in range(samples)]
    r = rank(F, ([peval(F, g, X) for g in grads] for X in points), stop=4)
    check(r == 3, f"Theorem 1, {name}: the gradients at {samples} random points have rank {r}; with the line above dim L_P = 3 < {n}")

    # section 4. P = e(x) + sum d_j(x) a_j^p - sum c_j(x) b_j^p
    ab = range(3, n)
    shape = all(sum(key[i] != 0 for i in ab) <= 1 and all(key[i] in (0, p) for i in ab) for key in T.poly)
    c_of, d_of = {}, {}
    for key, coefficient in T.poly.items():
        for j, i in T.B.items():
            if key[i]:
                c_of.setdefault(j, {})[key[:3]] = neg[coefficient]
        for j, i in T.A.items():
            if key[i]:
                d_of.setdefault(j, {})[key[:3]] = coefficient
    check(shape, f"Theorem 1, {name}: section 4: every monomial of P has no a_j, b_j or exactly one of them, to the power p")
    named = c_of[0] == {(p - 1, 0, 0): 1} and c_of[p - 1] == {(0, p - 1, 0): 1} and d_of[1] == {(p - 2, 0, 1): 1}
    check(named, f"Theorem 1, {name}: section 4: c_0 = x_1^(p-1), c_(p-1) = x_2^(p-1), d_1 = x_3 x_1^(p-2)")
    cc = {j: compiled(f) for j, f in c_of.items()}
    dd = {j: compiled(f) for j, f in d_of.items()}
    bad = 0
    for _ in range(samples):
        X = [rng.randrange(q) for _ in range(n)]
        u = [rng.randrange(q) for _ in range(n)]
        Xu = lin(F, X, 1, u)
        j = rng.randrange(p)
        X1 = list(Xu)
        X1[T.B[j]] = add[X1[T.B[j]]][1]
        bad += add[T.P(X1)][neg[T.P(Xu)]] != neg[peval(F, cc[j], Xu[:3])]
        j = rng.randrange(1, p)
        X1 = list(Xu)
        X1[T.A[j]] = add[X1[T.A[j]]][1]
        bad += add[T.P(X1)][neg[T.P(Xu)]] != peval(F, dd[j], Xu[:3])
    check(bad == 0, f"Theorem 1, {name}: section 4: P(X + e_(b_j) + u) - P(X + u) = -c_j(x + x') and the same with a_j and d_j: {samples} random X, u, j")
    # every x' other than 0 moves c_0, c_(p-1) or d_1 at the point the proof names; and by the definition of rad P:
    # with these two points X0, X1, no u = (x', a', b') has P(X0 + u) = P(X0) and P(X1 + u) = P(X1)
    moved, direct, tried = 0, 0, 0
    for xp in itertools.product(range(q), repeat=3):
        if not any(xp):
            continue
        X0 = [0] * n
        if xp[0]:
            i, ok = T.B[0], peval(F, cc[0], xp) != peval(F, cc[0], (0, 0, 0))
        elif xp[1]:
            i, ok = T.B[p - 1], peval(F, cc[p - 1], xp) != peval(F, cc[p - 1], (0, 0, 0))
        else:
            X0[0] = 1
            i, ok = T.A[1], peval(F, dd[1], lin(F, (1, 0, 0), 1, xp)) != peval(F, dd[1], (1, 0, 0))
        moved += ok
        X1 = list(X0)
        X1[i] = 1
        for _ in range(2):
            u = list(xp) + [rng.randrange(q) for _ in range(n - 3)]
            tried += 1
            direct += T.P(lin(F, X0, 1, u)) != T.P(X0) or T.P(lin(F, X1, 1, u)) != T.P(X1)
    check(moved == q**3 - 1, f"Theorem 1, {name}: section 4: each of the {q**3 - 1} vectors x' other than 0 changes c_0 (at x = 0), c_(p-1) (at x = 0) or d_1 (at x = (1, 0, 0)); so x' = 0 in rad P")
    check(direct == tried, f"Theorem 1, {name}: section 4, by the definition: for every x' other than 0 and 2 random (a', b') each, u = (x', a', b') has P(X + u) != P(X) at one of the two points the proof uses ({tried} vectors u)")
    bad = 0
    for _ in range(samples):
        x = [rng.randrange(q) for _ in range(3)]
        u = [rng.randrange(q) for _ in range(n - 3)]
        z = [root[t] for t in x]
        bad += add[T.P(x + u)][neg[T.P(x + [0] * (n - 3))]] != pw[p][T.L(z, u)]
    check(bad == 0, f"Theorem 1, {name}: section 4: P(x, a', b') - P(x, 0, 0) = L(z; a', b')^p: {samples} random points")
    unit = [[int(i == j) for i in range(n - 3)] for j in range(n - 3)]
    r = rank(F, ([T.L(z, e) for e in unit] for z in itertools.product(range(q), repeat=3)), stop=n - 3)
    check(r == n - 3 == 2 * p - 1, f"Theorem 1, {name}: section 4: the linear map (a', b') -> (L(z; a', b') for all z in F^3) has rank {r} = 2p - 1, so L(z; a', b') = 0 for all z only for a' = b' = 0")
    found, most = 0, 0
    for _ in range(samples):
        u = [rng.randrange(q) for _ in range(n)]
        if not any(u):
            u[0] = 1
        for attempt in range(1, 2001):
            a = [rng.randrange(q) for _ in range(n)]
            if T.P(lin(F, a, 1, u)) != T.P(a):
                found += 1
                most = max(most, attempt)
                break
    check(found == samples, f"Theorem 1, {name}: {samples} random u other than 0 are not in rad P: a point a with P(a + u) != P(a) found by random search (at most {most} tries)")


def t1_tables(T):
    """Tables for a field of characteristic 2: a vector is the number x_1 + x_2 q + ..., and adding is the exclusive or."""
    F, n, q = T.F, T.n, T.F.q
    size = q**n
    points = [t[::-1] for t in itertools.product(range(q), repeat=n)]
    value = bytes(T.P(X) for X in points)
    weights = [q**i for i in range(n)]

    def number(X):
        return sum(a * b for a, b in zip(X, weights))

    return size, points, value, number


def t1_all_points_4(T, rng):
    """The field with 4 elements, p = 2: 4^6 = 4096 points, everything for all points."""
    F, n, p, q = T.F, T.n, T.p, T.F.q
    add, mul, pw, root = F.add, F.mul, F.pw, F.root
    size, points, value, number = t1_tables(T)
    name = f"field with {q} elements"
    times = [[number([mul[c][a] for a in X]) for X in points] for c in range(q)]
    shifted = [bytes(itemgetter(*[x ^ s for x in range(size)])(value)) for s in range(size)]  # shifted[s][x] = P(x + s)
    # formula (1) at all points, (2) for all v, w, m
    bad = sum(value[i] != pw[p][add[T.L([root[t] for t in X[:3]], X[3:])][F.neg[T.H([root[t] for t in X[:3]], [root[t] for t in X[:3]])]]] for i, X in enumerate(points))
    check(bad == 0, f"Theorem 1, {name}: formula (1) at all {size} points")
    bad = 0
    for t in itertools.product(range(q), repeat=7):
        v, w, m = list(t[:3]), list(t[3:6]), t[6]
        z = lin(F, v, m, w)
        bad += add[T.H(z, v)][mul[pw[p][m]][T.H(z, w)]] != T.H(z, z)
    check(bad == 0, f"Theorem 1, {name}: identity (2) for all {q**7} values of (v, w, m)")
    # the determinant
    bad = 0
    for i, (x1, x2, x3, a1, b0, b1) in enumerate(points):
        m = [[x1, a1, b1], [a1, x2, b0], [b1, b0, x3]]
        det = 0
        for s in itertools.permutations(range(3)):
            term = mul[mul[m[0][s[0]]][m[1][s[1]]]][m[2][s[2]]]
            sign = sum(s[i] > s[j] for i in range(3) for j in range(i + 1, 3)) % 2
            det = add[det][F.neg[term] if sign else term]
        bad += det != value[i]
    check(bad == 0, f"Theorem 1, {name}: P is the determinant of [[x_1, a_1, b_1], [a_1, x_2, b_0], [b_1, b_0, x_3]] at all {size} points")
    for k in range(2, q):
        kp = pw[p][k]
        by_kp = bytes(mul[kp][x] if x < q else 0 for x in range(256))
        f_k = [number(T.phi_k(k, X)) for X in points]
        f = [number(T.phi(k, X)) for X in points]
        get_k, get = itemgetter(*f_k), itemgetter(*f)
        bad_k = bad = bad_plain = 0
        for y in range(size):
            for c in range(q):
                left = shifted[times[c][y]]
                new_k = bytes(get_k(shifted[times[c][f_k[y]]]))
                bad_k += new_k != left.translate(by_kp)
                bad_plain += new_k != left
                bad += bytes(get(shifted[times[c][f[y]]])) != left
        cases = size * size * q
        check(bad_k == 0, f"Theorem 1, {name}, k = {k}: P(phi_k(X) + c phi_k(Y)) = k^p P(X + cY) for all {cases} triples (X, Y, c)")
        check(bad == 0, f"Theorem 1, {name}, k = {k}: P(phi(X) + c phi(Y)) = P(X + cY) for phi = D phi_k and all {cases} triples (X, Y, c)")
        wrong(bad_plain, size * q, f"Theorem 1, {name}, k = {k}: the map without D, all pairs (Y, c), each for all X")
        differ = sum(f[x ^ y] != f[x] ^ f[y] for x in range(size) for y in range(0, size, 37))
        check(differ > 0, f"Theorem 1, {name}, k = {k}: phi is not additive: phi(X + Y) != phi(X) + phi(Y) for {differ} of {size * len(range(0, size, 37))} pairs tried")
    radical = [u for u in range(size) if all(shifted[times[c][u]] == shifted[0] for c in range(1, q))]
    check(radical == [0], f"Theorem 1, {name}: rad P = 0 by the definition, all {size} vectors u, all a, all c")
    partial = [compiled(pderiv(F, T.poly, i)) for i in range(n)]
    r = rank(F, {tuple(peval(F, g, X) for g in partial) for X in points})
    check(r == 3, f"Theorem 1, {name}: dim L_P = {r} from the formal gradient at all {size} points")


def t1_all_x_8(T, rng, pairs_per_k):
    """The field with 8 elements, p = 2: 8^6 = 262144 points. All X with random (Y, c); all pairs in the x-space; rad P."""
    F, n, q = T.F, T.n, T.F.q
    mul = F.mul
    size, points, value, number = t1_tables(T)
    name = f"field with {q} elements"
    everything = range(size)
    bad = cases = bad_x = cases_x = 0
    small = q**3  # the points (x, 0, 0)
    for k in range(2, q):
        f = [number(T.phi(k, X)) for X in points]
        for _ in range(pairs_per_k):
            y, c = rng.randrange(size), rng.randrange(q)
            s = number([mul[c][a] for a in points[y]])
            t = number([mul[c][a] for a in points[f[y]]])
            cases += size
            bad += bytes(map(value.__getitem__, map(s.__xor__, everything))) != bytes(map(value.__getitem__, map(t.__xor__, f)))
        fx = f[:small]
        for y in range(small):
            for c in range(q):
                s = number([mul[c][a] for a in points[y]])
                t = number([mul[c][a] for a in points[f[y]]])
                cases_x += small
                bad_x += bytes(map(value.__getitem__, map(s.__xor__, range(small)))) != bytes(map(value.__getitem__, map(t.__xor__, fx)))
    check(bad == 0, f"Theorem 1, {name}: P(phi(X) + c phi(Y)) = P(X + cY) for all {size} points X and {pairs_per_k} random (Y, c) for every k other than 0, 1 ({cases} triples)")
    check(bad_x == 0, f"Theorem 1, {name}: the same for all X, Y of the form (x, 0, 0), all c and every k other than 0, 1 ({cases_x} triples)")
    # rad P by the definition: for every u other than 0 a point a with P(a + u) != P(a)
    first = [0] + [q**i for i in range(n)] + [1 + q, 1 + q**2, q + q**2, 1 + q + q**2] + [rng.randrange(size) for _ in range(24)]
    slow = missing = 0
    for u in range(1, size):
        for a in first:
            if value[a ^ u] != value[a]:
                break
        else:
            slow += 1
            missing += bytes(map(value.__getitem__, map(u.__xor__, everything))) == value
    check(missing == 0, f"Theorem 1, {name}: rad P = 0 by the definition: each of the {size - 1} vectors u other than 0 has a point a with P(a + u) != P(a) ({slow} of them needed the search through all a)")
    partial = [compiled(pderiv(F, T.poly, i)) for i in range(n)]
    r = rank(F, {tuple(peval(F, g, X) for g in partial) for X in points[:: 7]})
    check(r == 3, f"Theorem 1, {name}: dim L_P = {r}: formal gradient at every 7th point; the partial derivatives in a_1, b_0, b_1 are the zero polynomial")


def theorem1(rng):
    print("--- Theorem 1 (sections 2, 3, 4)")
    for p in (2, 3, 5, 7):
        F = gf(p, 1)
        S = Sym(F, 10)
        z, v, w, m = [S.var(i) for i in range(3)], [S.var(i) for i in range(3, 6)], [S.var(i) for i in range(6, 9)], S.var(9)
        M = S.M(S.P(z[0], p - 1), S.P(z[1], p - 1), z[2])
        check(S.H(z, z) == S.N(M), f"p = {p}: H(z; z) = -M as polynomials")
        el = S.A(S.M(z[1], v[0]), S.N(S.M(z[0], v[1])))
        g = S.A(S.M(z[2], v[1]), S.N(S.M(z[1], v[2])))
        sv = S.s(v)
        b_sum, a_sum = {}, {}
        for j in range(p):
            b_sum = S.A(b_sum, S.M(S.P(z[0], p - 1 - j), S.P(z[1], j), sv[p - 1 + j]))
        for j in range(1, p):
            a_sum = S.A(a_sum, S.M(S.P(z[0], p - 1 - j), S.P(z[1], j - 1), sv[j - 1]))
        check(b_sum == S.M(v[2], S.P(el, p - 1)), f"p = {p}: sum of z_1^(p-1-j) z_2^j b_j = v_3 l(v)^(p-1) as polynomials in z, v")
        check(S.M(z[1], a_sum) == S.M(v[1], S.A(S.P(el, p - 1), S.N(S.P(S.M(z[0], v[1]), p - 1)))), f"p = {p}: z_2 times the a-sum = v_2 (l(v)^(p-1) - (z_1 v_2)^(p-1)) as polynomials in z, v")
        right = S.A(S.M(S.P(el, p - 1), g), S.N(S.M(z[2], S.P(z[0], p - 1), S.P(v[1], p))))
        check(S.M(z[1], S.H(z, v)) == right, f"p = {p}: z_2 H(z; v) = l(v)^(p-1) g(v) - z_3 z_1^(p-1) v_2^p as polynomials in z, v")
        zz = [S.A(v[i], S.M(m, w[i])) for i in range(3)]
        Hv, Hw, Hz = S.H(zz, v), S.H(zz, w), S.H(zz, zz)
        check(S.A(Hv, S.M(S.P(m, p), Hw)) == Hz, f"p = {p}: identity (2) as an identity of polynomials in v, w, m")
        wrong(int(S.A(Hv, S.M(m, Hw)) != Hz), 1, f"p = {p}: (2) with m in place of m^p, as polynomials")
        # formula (1) with x_i = z_i^p, as polynomials in z, a, b
        T = T1(F)
        S = Sym(F, T.n)
        z, ab = [S.var(i) for i in range(3)], [S.var(i) for i in range(3, T.n)]
        left = {tuple(k * p for k in key[:3]) + key[3:]: c for key, c in T.poly.items()}
        check(left == S.P(S.A(S.L(z, ab), S.N(S.H(z, z))), p), f"p = {p}: formula (1), P(z_1^p, z_2^p, z_3^p, a, b) = (L(z; a, b) - H(z; z))^p as polynomials")
        if p > 2:
            wrong(int(left != S.P(S.A(S.L(z, ab), S.H(z, z)), p)), 1, f"p = {p}: (1) with + H(z; z) in place of - H(z; z), as polynomials")
        if p == 2:
            x1, x2, x3, a1, b0, b1 = [S.var(i) for i in range(6)]
            m3 = [[x1, a1, b1], [a1, x2, b0], [b1, b0, x3]]
            det = {}
            for s in itertools.permutations(range(3)):
                term = S.M(m3[0][s[0]], m3[1][s[1]], m3[2][s[2]])
                det = S.A(det, S.N(term) if sum(s[i] > s[j] for i in range(3) for j in range(i + 1, 3)) % 2 else term)
            check(det == T.poly, "p = 2: P = x_1 x_2 x_3 + x_3 a_1^2 + x_1 b_0^2 + x_2 b_1^2 is the determinant of [[x_1, a_1, b_1], [a_1, x_2, b_0], [b_1, b_0, x_3]] as a polynomial over the field with 2 elements")
            check(T.poly == {(1, 1, 1, 0, 0, 0): 1, (0, 0, 1, 2, 0, 0): 1, (1, 0, 0, 0, 2, 0): 1, (0, 1, 0, 0, 0, 2): 1}, "p = 2: the definition of section 2 gives x_1 x_2 x_3 + x_3 a_1^2 + x_1 b_0^2 + x_2 b_1^2")

    for p, e, per_k, samples in ((2, 2, 10000, 3000), (2, 3, 4000, 3000), (2, 4, 1500, 2000), (3, 2, 3000, 3000), (3, 3, 1000, 2000), (5, 2, 1000, 2000), (7, 2, 450, 1000)):
        F = gf(p, e)
        name = f"field with {F.q} elements"
        check(F.axioms(), f"{name}: the tables are those of a field of characteristic {p} (modulus {F.modulus}, all axioms for all elements)")
        check(F.frobenius(), f"{name}: x -> x^p is additive and a bijection, so p-th roots exist, are unique and additive")
        T = T1(F)
        t1_random(T, rng, per_k, name)
        t1_structure(T, rng, name, samples)
        if F.q == 4:
            t1_all_points_4(T, rng)
        if F.q == 8:
            t1_all_x_8(T, rng, 30)
        # wrong variants
        trials = 3000
        if F.q != 4:
            t1_wrong(T, rng, "without D", trials, name)
        t1_wrong(T, rng, "D with 1/k on x_3", trials, name)
        t1_wrong(T, rng, "s swapped", trials, name)
        t1_wrong(T, rng, "no roots", trials, name)
        t1_wrong(T, rng, "D also on a", trials, name)
        if p > 2:
            t1_wrong(T, rng, "1 + k", trials, name)
            t1_wrong(T, rng, "", trials, name, U=T1(F, b_minus=False))
        # k = 0 and k = 1
        n, q = T.n, F.q
        bad = 0
        for _ in range(trials):
            X, Y, c = [rng.randrange(q) for _ in range(n)], [rng.randrange(q) for _ in range(n)], rng.randrange(q)
            bad += T.P(lin(F, T.phi_k(0, X), c, T.phi_k(0, Y))) != T.P(lin(F, X, c, Y))
        wrong(bad, trials, f"Theorem 1, {name}: k = 0 (phi_0; D does not exist)")
        same = sum(T.phi(1, X) == X for X in ([rng.randrange(q) for _ in range(n)] for _ in range(trials)))
        wrong(same, trials, f"Theorem 1, {name}: k = 1: the map is the identity, so additive")

    # fields that are too small: no field of characteristic p has exactly 2p - 1 elements; "more than 2p - 1" excludes only F_p
    primes = [p for p in range(2, 200) if all(p % d for d in range(2, p))]
    none = all((2 * p - 1) % p == p - 1 and p < 2 * p - 1 < p * p for p in primes if p > 2) and 2 < 3 < 4
    check(none, "for every prime p < 200: p <= 2p - 1 < p^2 and 2p - 1 is not a power of p; so 'more than 2p - 1 elements' means F is not the field with p elements, and no field has exactly 2p - 1 elements")
    wrong(int(len(range(2, 2)) == 0), 1, "Theorem 1 over the field with 2 elements: there is no k other than 0 and 1, so no map")
    F = gf(3, 1)
    T = T1(F)
    wrong(int(2 * 3 - 1 >= F.q), 1, "Theorem 1 over the field with 3 elements (|F| <= 2p - 1): deg P = 5 >= |F| = 3, the degree condition fails as well")
    bad = sum(T.P(lin(F, T.phi(2, X), c, T.phi(2, Y))) != T.P(lin(F, X, c, Y)) for X, Y, c in (([rng.randrange(3) for _ in range(8)], [rng.randrange(3) for _ in range(8)], rng.randrange(3)) for _ in range(3000)))
    print(f"note: over the field with 3 elements the map with k = 2 still preserves P at {3000 - bad} of 3000 random triples; this is no statement of the proof")


# ---------------------------------------------------------------------------------------------------------------
# Theorem 2.


def theorem2_two():
    print("--- Theorem 2, |F| = 2")
    F = gf(2, 1)
    check(F.axioms(), "field with 2 elements: field axioms")
    poly = {(1, 1, 1): 1}
    terms = compiled(poly)
    points = [t[::-1] for t in itertools.product(range(2), repeat=3)]  # the number of (x_1, x_2, x_3) is x_1 + 2 x_2 + 4 x_3
    value = [peval(F, terms, X) for X in points]
    number = {X: i for i, X in enumerate(points)}

    def plus(i, c, j):
        return number[tuple(lin(F, points[i], c, points[j]))]

    def preserves(f):
        return all(value[plus(x, c, y)] == value[plus(f[x], c, f[y])] for x in range(8) for y in range(8) for c in range(2))

    f = list(range(8))
    f[number[1, 0, 0]], f[number[0, 1, 1]] = number[0, 1, 1], number[1, 0, 0]
    check(preserves(f), "|F| = 2: P = x_1 x_2 x_3 and the map that exchanges (1,0,0) and (0,1,1): P(x + cy) = P(phi(x) + c phi(y)) for all 128 triples (x, y, c)")
    x, y = number[1, 0, 0], number[0, 1, 0]
    check(points[f[plus(x, 1, y)]] == (1, 1, 0) and points[plus(f[x], 1, f[y])] == (0, 0, 1), "|F| = 2: not additive: phi((1,0,0) + (0,1,0)) = (1,1,0), phi(1,0,0) + phi(0,1,0) = (0,0,1)")
    check([i for i in range(8) if value[i]] == [number[1, 1, 1]], "|F| = 2: P is 1 at (1,1,1) only")
    radical = [u for u in range(8) if all(value[plus(a, c, u)] == value[a] for a in range(8) for c in range(2))]
    check(radical == [0], "|F| = 2: rad P = 0 by the definition, all u, a, c")
    partial = [compiled(pderiv(F, poly, i)) for i in range(3)]
    r = rank(F, [[peval(F, g, X) for g in partial] for X in points])
    check(r == 3, f"|F| = 2: the formal gradients at the 8 points span a space of dimension {r} = 3")
    check(sum(next(iter(poly))) == 3 >= 2, "|F| = 2: P is homogeneous of degree 3 >= |F|")
    good, bad = [], 0
    for i in range(8):
        for j in range(i + 1, 8):
            f = list(range(8))
            f[i], f[j] = j, i
            if preserves(f):
                good.append((points[i], points[j]))
            else:
                bad += 1
    others = [(a, b) for a, b in good if tuple(lin(F, a, 1, b)) != (1, 1, 1)]
    wrong(bad if not others else 0, 28, "|F| = 2: the map that exchanges two vectors x, x' with x + x' != (1,1,1) (24 such pairs, all fail), or 0 and (1,1,1)")
    check(sorted(good) == sorted([((1, 0, 0), (0, 1, 1)), ((0, 1, 0), (1, 0, 1)), ((1, 1, 0), (0, 0, 1))]), f"|F| = 2: of the 28 exchanges of two vectors exactly 3 preserve P: {sorted(good)}")


def theorem2(F, rng):
    q = F.q
    add, mul, neg, pw = F.add, F.mul, F.neg, F.pw
    name = f"|F| = {q}"
    print(f"--- Theorem 2, {name}")
    check(F.axioms(), f"{name}: field axioms for all elements (modulus {F.modulus})")
    size = q * q
    points = [(i % q, i // q) for i in range(size)]
    plus = [[add[a][c] + q * add[b][d] for c, d in points] for a, b in points]
    times = [[mul[c][a] + q * mul[c][b] for a, b in points] for c in range(q)]
    indicator = [0] + [1] * (size - 1)

    def n_values(form):
        a, b, c = form
        return [add[add[mul[a][mul[x][x]]][mul[b][mul[x][y]]]][mul[c][mul[y][y]]] for x, y in points]

    forms = [f for f in itertools.product(range(q), repeat=3) if any(f)]
    without_zero = [f for f in forms if all(n_values(f)[1:])]
    with_zero = [f for f in forms if not all(n_values(f)[1:])]
    check(2 * len(without_zero) == q * (q - 1) ** 2, f"{name}: {len(without_zero)} quadratic forms in 2 variables have no zero other than 0, found by search; this is q(q-1)^2/2")
    if q % 2 == 0:
        check(all(f[1] for f in without_zero), f"{name}: every one of them has the coefficient of xy other than 0 (q is even)")

    # P = N^(q-1) for every N without zeros
    bad_shape = bad_value = bad_rank = bad_formula = bad_linear = 0
    minus_one = neg[1]
    for a, b, c in without_zero:
        n_poly = {key: x for key, x in {(2, 0): a, (1, 1): b, (0, 2): c}.items() if x}
        poly = ppow(F, n_poly, q - 1, 2)
        bad_shape += not (poly and all(sum(key) == 2 * (q - 1) for key in poly))
        terms = compiled(poly)
        bad_value += [peval(F, terms, X) for X in points] != indicator
        partial = [compiled(pderiv(F, poly, i)) for i in range(2)]
        gradient = [tuple(peval(F, g, X) for g in partial) for X in points]
        bad_rank += rank(F, set(gradient)) != 2
        n_terms = compiled(n_poly)
        n_formal = [pderiv(F, n_poly, i) for i in range(2)]
        n_partial = [compiled(f) for f in n_formal]
        n_gradient = [tuple(peval(F, g, X) for g in n_partial) for X in points]
        # the gradient of P at x != 0 is (q-1) N(x)^(q-2) times the gradient of N; q - 1 is -1 in F
        bad_formula += any(gradient[i] != tuple(mul[mul[minus_one][pw[q - 2][peval(F, n_terms, X)]]][t] for t in n_gradient[i]) for i, X in enumerate(points) if i)
        bad_linear += not (all(any(t) for t in n_gradient[1:]) and all(sum(key) == 1 for f in n_formal for key in f))
    count = len(without_zero)
    check(bad_shape == 0, f"{name}: P = N^(q-1), expanded as a polynomial, is homogeneous of degree {2 * (q - 1)} >= q, for all {count} forms N")
    check(bad_value == 0, f"{name}: P(0) = 0 and P(x) = 1 for all x other than 0, for all {count} forms N")
    check(bad_rank == 0, f"{name}: dim L_P = 2 from the formal gradient of the expanded P at all {size} points, for all {count} forms N")
    check(bad_formula == 0, f"{name}: gradient of P at x != 0 = (q-1) N(x)^(q-2) gradient of N, for all {count} forms N")
    check(bad_linear == 0, f"{name}: the formal partial derivatives of N are linear forms and the gradient of N has no zero other than 0, so x -> gradient of N at x is an invertible linear map, for all {count} forms N")

    # the map, for the function P (the same for every N)
    shifted = [tuple(indicator[j] for j in plus[s]) for s in range(size)]  # shifted[s][x] = P(x + s)
    lines = [(1, t) for t in range(q)] + [(0, 1)]

    def map_of(k, e):
        on = {times[c][e[0] + q * e[1]] for c in range(q)}
        return [times[k][i] if i in on else i for i in range(size)]

    def failures(f, table=shifted):
        get = itemgetter(*f)
        return sum(get(table[times[c][f[y]]]) != table[times[c][y]] for y in range(size) for c in range(q))

    bad = bad_additive = bad_bijection = bad_scalar = maps = 0
    for k in range(2, q):
        for e in lines:
            f = map_of(k, e)
            maps += 1
            bad += failures(f)
            bad_additive += all(f[plus[x][y]] == plus[f[x]][f[y]] for x in range(size) for y in range(size))
            bad_bijection += sorted(f) != list(range(size))
            bad_scalar += any(f[times[c][x]] != times[c][f[x]] for c in range(q) for x in range(size))
    check(bad == 0, f"{name}: P(x + cy) = P(phi(x) + c phi(y)) for all x, y, c, every k other than 0, 1 and every line F e: {maps} maps, {maps * size * size * q} triples")
    check(bad_additive == 0, f"{name}: none of the {maps} maps is additive (all pairs x, y tried)")
    check(bad_bijection == 0 and bad_scalar == 0, f"{name}: each of the {maps} maps is a bijection with phi(cx) = c phi(x)")
    radical = [u for u in range(size) if all(shifted[times[c][u]] == shifted[0] for c in range(1, q))]
    check(radical == [0], f"{name}: rad P = 0 by the definition, all u, a, c")

    # wrong variants
    fails = sum(failures(map_of(0, e)) > 0 for e in lines)
    wrong(fails if fails == len(lines) else 0, len(lines), f"{name}: the map with k = 0, every line")
    f = map_of(1, lines[0])
    wrong(int(all(f[plus[x][y]] == plus[f[x]][f[y]] for x in range(size) for y in range(size))), 1, f"{name}: the map with k = 1 is the identity, so additive")
    f = list(range(size))
    f[1] = times[2][1]  # only the vector e = (1, 0) is multiplied by k = 2, not the line
    wrong(failures(f), size * q, f"{name}: only e is multiplied by k, not the whole line F e; pairs (y, c), each for all x")
    noticed = some_map_preserves = 0
    for form in with_zero:
        values = [pw[q - 1][t] for t in n_values(form)]
        table = [tuple(values[j] for j in plus[s]) for s in range(size)]
        failing = sum(any(itemgetter(*f)(table[times[c][f[y]]]) != table[times[c][y]] for y in range(size) for c in range(q)) for f in (map_of(k, e) for k in range(2, q) for e in lines))
        radical = [u for u in range(size) if all(table[times[c][u]] == table[0] for c in range(1, q))]
        noticed += failing > 0 or radical != [0]
        some_map_preserves += failing < (q - 2) * len(lines)
    wrong(noticed if noticed == len(with_zero) else 0, len(with_zero), f"{name}: a quadratic form N other than 0 with a zero other than 0, P = N^(q-1): some map (k, line) does not preserve P or rad P is not 0 ({some_map_preserves} forms have a map that preserves P; all of those have rad P != 0 or another map that fails)")
    return without_zero, map_of, lines, points


# ---------------------------------------------------------------------------------------------------------------
# The recorded examples, if the file is there.


def record():
    print("--- the record")
    if not os.path.exists(RECORD):
        print(f"skipped, no check counted: {RECORD} is not here (run from the repo root)")
        return
    with open(RECORD) as handle:
        data = json.load(handle)
    for at, entry in enumerate(data):
        p, modulus, n, table = entry["p"], entry["modulus"], entry["variables"], entry["map"]
        poly = {tuple(powers): c for c, powers in entry["terms"]}
        F = GF(p, len(modulus) - 1, modulus)
        q = F.q
        points = [t[::-1] for t in itertools.product(range(q), repeat=n)]
        number = {X: i for i, X in enumerate(points)}
        if q == 2:
            f = list(range(8))
            f[number[1, 0, 0]], f[number[0, 1, 1]] = number[0, 1, 1], number[1, 0, 0]
            check(poly == {(1, 1, 1): 1} and table == f, f"record, entry {at}: x_1 x_2 x_3 over the field with 2 elements and the exchange of (1,0,0) and (0,1,1), as in section 1")
        elif n == 2 * p + 2:
            T = T1(F)
            ks = [k for k in range(2, q) if table == [number[tuple(T.phi(k, X))] for X in points]]
            check(poly == T.poly and len(ks) == 1, f"record, entry {at}: the polynomial of section 2 for p = {p} over the field with {q} elements, and the map D phi_k of section 3 for k = {ks}")
        else:
            forms = [f for f in itertools.product(range(q), repeat=3) if any(f)]
            fits = [f for f in forms if ppow(F, {key: x for key, x in {(2, 0): f[0], (1, 1): f[1], (0, 2): f[2]}.items() if x}, q - 1, 2) == poly]
            zero_free = [f for f in fits if all(F.add[F.add[F.mul[f[0]][F.mul[x][x]]][F.mul[f[1]][F.mul[x][y]]]][F.mul[f[2]][F.mul[y][y]]] for x, y in points if x or y)]
            found = []
            for k in range(2, q):
                for e in [(1, t) for t in range(q)] + [(0, 1)]:
                    on = {(F.mul[c][e[0]], F.mul[c][e[1]]) for c in range(q)}
                    if table == [number[(F.mul[k][X[0]], F.mul[k][X[1]]) if X in on else X] for X in points]:
                        found.append((k, e))
            check(len(zero_free) >= 1 and fits == zero_free and len(found) == 1, f"record, entry {at}: P = N^(q-1) over the field with {q} elements for N with (x^2, xy, y^2) coefficients {zero_free[:1]} (no zero other than 0; {len(fits)} forms give this P), and the map of section 1 with (k, e) = {found}")


def main():
    started = time.monotonic_ns()
    rng = random.Random(SEED)
    theorem2_two()
    for p, e in ((3, 1), (2, 2), (5, 1), (7, 1), (2, 3), (3, 2)):
        theorem2(gf(p, e), rng)
    theorem1(rng)
    record()
    seconds = (time.monotonic_ns() - started) // 10**9
    print(f"wrong variants noticed: {WRONG}; run time about {seconds} s")
    print(f"checks: {CHECKS}, failures: {FAILS}")
    return 0 if FAILS == 0 and WRONG >= 10 else 1


if __name__ == "__main__":
    sys.exit(main())
