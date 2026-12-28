"""Referee check of problems/inverse_thue_morse_primes/PROOF.md.  Own code; imports nothing from the folder.

Everything is exact integer arithmetic mod p.  Three layers:
  D  "definition":  t(m) = digit sum mod p, F = sum t(m) X^m, C from C(F(X)) = X (triangular solve with the powers of F),
                    then F(C(X)) = X re-checked by Horner.  N_DEF terms.
  L  "long":        S from the recurrence given by equation (2) (s_m = [m=1] - sum s_i s_j + sum_{i+pj=m} s_i s_j); it is
                    compared with layer D on the first N_DEF terms and is the unique solution of (2), which I re-derived by hand.
  M  "model":       polynomials in z of degree < p with the operators L_r computed from (5) by my own polynomial code.
"""

from __future__ import annotations

import random
import sys
import time
from math import comb

import numpy as np

T0 = time.time()
FAILS: list[str] = []
NOTES: list[str] = []


def ok(cond: bool, what: str) -> None:
    if not cond:
        FAILS.append(what)
        print("   FAIL:", what)


def mul(a, b, p, L):
    return np.convolve(a, b)[:L] % p


def ser_inv(a, p, L):
    """inverse of a power series with a[0] = 1"""
    a = np.concatenate([a[:L], np.zeros(max(0, L - len(a)), dtype=np.int64)])
    inv = np.zeros(L, dtype=np.int64)
    inv[0] = 1
    for m in range(1, L):
        inv[m] = (-int(np.dot(a[1 : m + 1], inv[m - 1 :: -1][:m]))) % p
    return inv


def digit_sum(m, p):
    t = 0
    while m:
        t += m % p
        m //= p
    return t


def digits(m, p, k):
    out = []
    for _ in range(k):
        out.append(m % p)
        m //= p
    return out


# ---------------------------------------------------------------- layer D
def inverse_by_definition(p, N):
    t = np.array([digit_sum(m, p) % p for m in range(N)], dtype=np.int64)
    P = np.zeros((N, N), dtype=np.int16)  # P[j] = F^j mod X^N
    cur = np.zeros(N, dtype=np.int64)
    cur[0] = 1
    for j in range(1, N):
        cur = mul(cur, t, p, N)
        P[j] = cur
    c = np.zeros(N, dtype=np.int64)
    for m in range(1, N):
        acc = int(np.dot(c[1:m], P[1:m, m].astype(np.int64)))
        c[m] = ((1 if m == 1 else 0) - acc) % p
    tot = np.zeros(N, dtype=np.int64)  # F(C(X)) by Horner
    for j in range(N - 1, -1, -1):
        tot = mul(tot, c, p, N)
        tot[0] = (tot[0] + t[j]) % p
    want = np.zeros(N, dtype=np.int64)
    want[1] = 1
    ok(bool((tot == want).all()), f"p={p}: F(C(X)) = X")
    return c


# ---------------------------------------------------------------- layer L
def long_S(p, M):
    s = np.zeros(M, dtype=np.int64)
    s[1] = 1
    for m in range(2, M):
        a = int(np.dot(s[1:m], s[m - 1 : 0 : -1]))
        J = (m - 1) // p
        b = int(np.dot(s[1 : J + 1], s[m - p : 0 : -p][:J])) if J > 0 else 0
        s[m] = (b - a) % p
    return s


# ---------------------------------------------------------------- layer M
def pmul(a, b, p):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] = (out[i + j] + x * y) % p
    return out


def operators_from_5(p):
    """Op[r][i] = L_r(z^i) as a list of p coefficients: coefficient of z^(pj+p-1) in X^(p-1-r) z^i, X = z + z^2 - z^(p+1)."""
    X = [0, 1, 1] + [0] * (p - 2) + [p - 1]
    pw = [[1]]
    for _ in range(p - 1):
        pw.append(pmul(pw[-1], X, p))
    Op = []
    for r in range(p):
        rows = []
        for i in range(p):
            g = [0] * i + pw[p - 1 - r]
            row = [g[p * j + p - 1] for j in range((len(g) - p + 1 + p - 1) // p) if p * j + p - 1 < len(g)]
            ok(not any(row[p:]), f"p={p}: L_{r}(z^{i}) stays in W")
            row = (row + [0] * p)[:p]
            rows.append(row)
        Op.append(rows)
    return Op


def ypow(e, p):
    """(1 - z)^e as p coefficients (e <= p-1)"""
    return [(comb(e, j) * (-1) ** j) % p for j in range(e + 1)] + [0] * (p - 1 - e)


def formula_6(p, r, i):
    if i <= r and 2 * r - i <= p - 1:
        c = comb(p - 1 - r, r - i) % p
        return [c * x % p for x in ypow(p - 1 - 2 * r + i, p)]
    if i >= 2 * r + 1:
        c = comb(p - 1 - r, p + r - i) % p
        e = i - 1 - 2 * r
        return ([0] + [c * x % p for x in ypow(e, p)])[:p]
    return [0] * p


def apply(Op, p, r, g):
    out = [0] * p
    for i, x in enumerate(g):
        if x:
            row = Op[r][i]
            for j in range(p):
                out[j] = (out[j] + x * row[j]) % p
    return out


def word(Op, p, w, g):
    for r in w:
        g = apply(Op, p, r, g)
    return g


def poly(p, *c):
    return [x % p for x in c] + [0] * (p - len(c))


def scal(g, a, p):
    return [a * x % p for x in g]


def inv(a, p):
    return pow(a % p, -1, p)


class Series:
    """prefixes of S, 1/R and powers of S, to turn a model state into the first terms of its sequence"""

    def __init__(self, s, p, L):
        self.p, self.L = p, L
        S = s[:L].copy()
        T = np.zeros(L, dtype=np.int64)
        T[::p] = s[: len(T[::p])]
        R = (2 * S + (np.arange(L) == 0) - T) % p
        self.R = R
        self.invR = ser_inv(R, p, L)
        self.SP = [np.zeros(L, dtype=np.int64)]
        self.SP[0][0] = 1
        for _ in range(p + 1):
            self.SP.append(mul(self.SP[-1], S, p, L))

    def bracket(self, g):
        tot = np.zeros(self.L, dtype=np.int64)
        for i, x in enumerate(g):
            if x:
                tot = (tot + x * self.SP[i]) % self.p
        return mul(tot, self.invR, self.p, self.L)

    def coefficients(self, a):
        """the g with a = g(S)/R, from a prefix a: expansion of a*R in powers of S"""
        b = mul(a, self.R, self.p, len(a)).copy()
        out = []
        for i in range(len(a)):
            x = int(b[i])
            out.append(x)
            if x:
                b = (b - x * self.SP[i][: len(a)]) % self.p if i < len(self.SP) else b
            if i >= len(self.SP) - 1:
                break
        return out


def model_next(Op, p, state, r, h):
    if isinstance(state, list):
        return apply(Op, p, r, state)
    kind, k = state
    if kind == "start":
        if r == 0:
            return ("U", 1)
        if r == p - 1:
            return ("V", 1)
        return scal(apply(Op, p, r, poly(p, 1)), -inv(r + 1, p), p)  # -L_(r+1)(S) = -[L_r(1)]/(r+1)
    if kind == "U":
        if r == 0:
            return ("U", k % p + 1)
        return scal(apply(Op, p, r, h[k]), -1, p)
    if r == p - 1:
        return ("V", k % p + 1)
    return scal(apply(Op, p, r + 1, poly(p, 0, -k, 1)), -1, p)


def model_series(ser, p, state, h, c_prefix):
    L = ser.L
    if isinstance(state, list):
        return ser.bracket(state)
    kind, k = state
    if kind == "start":
        return c_prefix[:L]
    if kind == "U":
        a = (-ser.bracket(h[k])) % p
        a[0] = (a[0] + 1) % p
        return a
    a = (-ser.bracket(poly(p, 0, -k, 1))) % p
    ok(a[0] == 0, "V_k: [z(z-k)] has no constant term")
    return np.concatenate([a[1:], [-1]])  # last entry unknown


def check_prime(p, N_DEF, K, Lpre):
    n = (p - 1) // 2
    print(f"p = {p}  (t = {time.time() - T0:.1f}s)")
    # ---- layer D and section 1
    c = inverse_by_definition(p, N_DEF)
    s = np.zeros(N_DEF, dtype=np.int64)
    s[1] = 1
    s[2:] = (-c[1 : N_DEF - 1]) % p  # (1)
    N = N_DEF
    T = np.zeros(N, dtype=np.int64)
    T[::p] = s[: len(T[::p])]
    Sp = s.copy()
    for _ in range(p - 1):
        Sp = mul(Sp, s, p, N)
    ok(bool((Sp == T).all()), f"p={p}: S^p = S(X^p)")
    X = np.zeros(N, dtype=np.int64)
    X[1] = 1
    ok(bool(((mul(Sp, s, p, N) - mul(s, s, p, N) - s + X) % p == 0).all()), f"p={p}: (2)")
    R = (2 * s + (np.arange(N) == 0) - T) % p
    one_minus_T = ((np.arange(N) == 0) - T) % p
    ok(bool(((mul(R, R, p, N) - mul(one_minus_T, one_minus_T, p, N) - 4 * X) % p == 0).all()), f"p={p}: R^2 = (1-T)^2 + 4X")
    # (3): R * R(X^p) = ((1-T)^2+4X)^(n+1)
    RXp = np.zeros(N, dtype=np.int64)
    RXp[::p] = R[: len(RXp[::p])]
    base = (mul(one_minus_T, one_minus_T, p, N) + 4 * X) % p
    pw = np.zeros(N, dtype=np.int64)
    pw[0] = 1
    for _ in range(n + 1):
        pw = mul(pw, base, p, N)
    ok(bool((mul(R, RXp, p, N) == pw).all()), f"p={p}: (3)")
    ok(all(R[m] == 0 for m in range(N) if m % p > n + 1), f"p={p}: exponents of R")
    ok(all(s[m] == 0 for m in range(N) if m % p >= n + 2), f"p={p}: s_m = 0 for m = n+2..p-1 mod p")
    # ---- layer L
    M = max(p**K * (Lpre + 2), p**3 + p**2 + 2, N_DEF)
    sl = long_S(p, M)
    ok(bool((sl[:N_DEF] == s).all()), f"p={p}: recurrence from (2) agrees with the definition on {N_DEF} terms")
    cl = np.zeros(M - 1, dtype=np.int64)
    cl[1:] = (-sl[2:M]) % p
    # theorem (a), (b)
    if p >= 5:
        res = np.arange(M - 1) % p
        ok(not cl[(res >= (p + 1) // 2) & (res <= p - 2)].any(), f"p={p}: theorem (a)")
        ok(cl[res == n].any() and cl[res == p - 1].any() and cl[res == 0].any(), f"p={p}: residues n, p-1, 0 do carry non-zero terms")
    run = best = 0
    for x in cl.tolist():
        run = run + 1 if x else 0
        best = max(best, run)
    if p >= 5:
        ok(best <= (p + 3) // 2, f"p={p}: runs of non-zero terms")
    NOTES.append(f"p={p}: longest run of non-zero terms among the first {M - 1} terms: {best}; bound (p+3)/2 = {(p + 3) // 2}")
    # digit lemma of part (b): s_m = 0 if some digit r_j >= 1, j >= 1, is followed by p-1
    bad = 0
    nonzero_no_pair = 0
    for m in range(p, M):
        d = digits(m, p, 12)
        pair = any(d[j] >= 1 and d[j + 1] == p - 1 for j in range(1, 11))
        if pair and sl[m]:
            bad += 1
    ok(bad == 0, f"p={p}: digit lemma of part (b) ({bad} exceptions)")
    for k in (1, 2):
        lo = (p - 1) * p ** (k + 1) + p**k
        if lo + p**k <= M:
            ok(not sl[lo : lo + p**k].any(), f"p={p}: p^{k} zeros in a row")
            ok(not cl[lo - 1 : lo - 1 + p**k].any(), f"p={p}: p^{k} zeros in a row (c)")
    # ---- layer M against the series: (5), (6)
    Op = operators_from_5(p)
    for r in range(p):
        for i in range(p):
            ok(Op[r][i] == formula_6(p, r, i), f"p={p}: (6) for r={r}, i={i}")
            if r >= 1:
                ok(not any(Op[r][i][p - r :]), f"p={p}: degree of L_{r}(z^{i}) <= p-1-r")
    serD = Series(s, p, N)
    brD = [serD.bracket(poly(p, *([0] * i + [1]))) for i in range(p)]
    short = (N - p) // p
    serS = Series(s, p, short)
    for r in range(p):
        for i in range(p):
            lhs = brD[i][r::p][:short]
            ok(bool((lhs == serS.bracket(Op[r][i])).all()), f"p={p}: L_{r}[z^{i}] = [g'] as series ((5))")
    # (7), (8), (9)
    for i in range(p):
        ok(Op[p - 1][i] == poly(p, 1 if i == p - 1 else 0), f"p={p}: (7)")
    ok(Op[0][0] == [1] * p and Op[0][0] == ypow(p - 1, p), f"p={p}: (8), L_0(1)")
    for i in range(1, p):
        shifted = [0] + [(comb(i - 1, j) * (-1) ** (i - 1 - j)) % p for j in range(i)]
        ok(Op[0][i] == poly(p, *shifted), f"p={p}: (8), L_0(z^{i})")
    for u in range(n + 1):
        for i in range(p):
            e = i - 2 * u
            want = scal(ypow(e, p), comb(n - u, e) % p, p) if 0 <= e <= n - u else [0] * p
            ok(Op[n + u][i] == want, f"p={p}: (9) u={u}, i={i}")
    # (10), (11), L_0^k(S)
    ok(bool((s[0::p][:short] == serS.bracket(poly(p, 0, -1, 1))).all()), f"p={p}: (10)")
    for i in range(1, p):
        ok(bool(((i * s[i::p][:short]) % p == serS.bracket(Op[i - 1][0])).all()), f"p={p}: (11) i={i}")
    serL = Series(sl, p, Lpre + 2)
    k = 1
    while p**k * (Lpre + 2) <= M:
        ok(bool((sl[0 :: p**k][: Lpre + 2] == serL.bracket(poly(p, 0, -k, 1))).all()), f"p={p}: L_0^{k}(S) = [z(z-{k})]")
        k += 1
    # ---- section 3: h_k, the two cycles, the start
    h = [poly(p, 1)]
    for _ in range(p):
        h.append(apply(Op, p, 0, h[-1]))
    ok(h[p] == h[0], f"p={p}: h_p = 1")
    ok(len({tuple(x) for x in h[:p]}) == p, f"p={p}: h_0..h_(p-1) different")
    # every word of length <= K: sequence (c_{p^k m + j})_m from layer L against the model state
    serK = Series(sl, p, Lpre)
    classes = {}
    states_by_word = {(): ("start", 0)}
    mismatches = 0
    kinds = {"start": 0, "U": 0, "V": 0, "W": 0}
    for k in range(0, K + 1):
        for j in range(p**k):
            w = tuple(digits(j, p, k))
            if k:
                states_by_word[w] = model_next(Op, p, states_by_word[w[:-1]], w[-1], h)
            st = states_by_word[w]
            actual = cl[j :: p**k][:Lpre]
            ok(len(actual) == Lpre, "prefix length")
            pred = model_series(serK, p, st, h, cl)
            cmp_len = Lpre - 1 if (not isinstance(st, list) and st[0] == "V") else Lpre
            if not (actual[:cmp_len] == pred[:cmp_len]).all():
                mismatches += 1
            key = tuple(st) if isinstance(st, list) else st
            pre = tuple(actual[: Lpre - 1].tolist())
            classes.setdefault(key, set()).add(pre)
            kinds["W" if isinstance(st, list) else st[0]] += 1
        if k < K:
            pass
    ok(mismatches == 0, f"p={p}: {mismatches} words of length <= {K} where the sequence differs from the model state")
    ok(all(len(v) == 1 for v in classes.values()), f"p={p}: one model state, two different sequences")
    prefixes = [next(iter(v)) for v in classes.values()]
    ok(len(set(prefixes)) == len(prefixes), f"p={p}: two model states with the same first {Lpre - 1} terms")
    nwords = sum(p**k for k in range(K + 1))
    NOTES.append(f"p={p}: {nwords} words of length <= {K} checked against the sequence itself ({Lpre} terms each); {len(classes)} different states met, as many different prefixes")
    # ---- section 3: reset word on these states, and on random g
    rng = random.Random(p)
    for st in list(states_by_word.values()):
        a = model_next(Op, p, model_next(Op, p, st, 1, h), p - 1, h)
        ok(a == [0] * p, f"p={p}: word (1, p-1) from {st}")
    for kk in range(1, p + 1):
        for st in (("U", kk), ("V", kk)):
            a = model_next(Op, p, model_next(Op, p, st, 1, h), p - 1, h)
            ok(a == [0] * p, f"p={p}: word (1, p-1) from {st}")
    # ---- section 4 (i)
    def to_constant(g):
        D = max(i for i in range(p) if g[i])
        u = D // 2
        g = apply(Op, p, n + u, g)
        if D % 2:
            ok(g[1] != 0 and not any(g[2:]), f"p={p}: (i) degree exactly 1")
            if g[0] == 0:
                g = apply(Op, p, n, g)
                ok(g[0] != 0 and g[1] != 0 and not any(g[2:]), f"p={p}: (i) a = 0 case")
            g = apply(Op, p, p - 1, apply(Op, p, 0, g))
        return g[0] != 0 and not any(g[1:])

    if p >= 5:
        if p == 5:
            allg = [[(code // 5**i) % 5 for i in range(5)] for code in range(1, 5**5)]
        else:
            allg = []
            for _ in range(3000):
                size = rng.randint(1, p)
                allg.append(poly(p, *[rng.randrange(p) for _ in range(size - 1)], rng.randrange(1, p)))
        ok(all(to_constant(g) for g in allg), f"p={p}: (i)")
        # ---- (ii)
        e = [1]
        for u in range(1, n + 1):
            g = word(Op, p, [n - u, n + u], poly(p, 1))
            ok(not any(g[1:]) and g[0] == comb(n + u, 2 * u) % p and g[0] != 0, f"p={p}: (ii) e_{u} = C(n+u, 2u)")
            ok(g[0] == (-e[-1] * (2 * u - 1) * inv(8 * u, p)) % p, f"p={p}: (ii) ratio e_u/e_(u-1)")
            ok(apply(Op, p, n - u, poly(p, 1)) == scal(ypow(2 * u, p), comb(n + u, n - u), p), f"p={p}: (ii) L_(n-u)(1)")
            e.append(g[0])
        G = {1}
        frontier = [1]
        while frontier:
            x = frontier.pop()
            for v in e[1:]:
                yv = x * v % p
                if yv not in G:
                    G.add(yv)
                    frontier.append(yv)
        ok(len(G) == p - 1, f"p={p}: (ii) group is everything (size {len(G)})")
    # ---- (iii)
    if p >= 7:
        section_iii(p, Op)
    return Op, h, sl, cl


def y_to_z(cy, p):
    out = [0] * p
    for j, a in enumerate(cy):
        for i, x in enumerate(ypow(j, p)):
            out[i] = (out[i] + a * x) % p
    return out


def fr(a, b, p):
    return a * inv(b, p) % p


def mat_mul(A, B, p):
    return tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) % p for j in range(3)) for i in range(3))


def mat_inv(A, p):
    # 3x3 inverse by adjugate
    (a, b, c), (d, e, f), (g, h, i) = A
    det = (a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)) % p
    di = inv(det, p)
    adj = ((e * i - f * h, c * h - b * i, b * f - c * e), (f * g - d * i, a * i - c * g, c * d - a * f), (d * h - e * g, b * g - a * h, a * e - b * d))
    return tuple(tuple(x * di % p for x in row) for row in adj)


def section_iii(p, Op, verbose=True):
    """returns True if the semigroup generated by A and N moves L_(n-1)(1) to a multiple of every z(z-k)"""
    n = (p - 1) // 2
    A_op = lambda g: apply(Op, p, n, g)
    N_op = lambda g: scal(apply(Op, p, n + 1, apply(Op, p, n - 1, g)), -8, p)
    # in powers of y; y -> z is an involution, so y_to_z also turns z-coefficients into y-coefficients
    def in_y(op, cy):
        out = y_to_z(op(y_to_z(cy + [0] * (p - len(cy)), p)), p)
        return out

    tabA = [[1], [1, fr(1, 2, p)], [1, 1, fr(3, 8, p)]]
    tabN = [[1], [fr(5, 2, p), fr(3, 4, p)], [fr(47, 8, p), fr(27, 8, p), fr(75, 128, p)]]
    Acol, Ncol = [], []
    good_tables = True
    for j in range(3):
        cy = [0] * j + [1]
        a, b = in_y(A_op, cy), in_y(N_op, cy)
        good_tables &= a == poly(p, *tabA[j]) and b == poly(p, *tabN[j])
        Acol.append(a[:3])
        Ncol.append(b[:3])
    if verbose:
        ok(good_tables, f"p={p}: (iii) tables of A and N")
    # formulas for the three letters
    for i in range(3):
        if verbose:
            ok(apply(Op, p, n, poly(p, *([0] * i + [1]))) == scal(ypow(i, p), comb(n, i), p), f"p={p}: (iii) L_n(z^{i})")
            ok(apply(Op, p, n - 1, poly(p, *([0] * i + [1]))) == scal(ypow(i + 2, p), comb(n + 1, i + 2), p), f"p={p}: (iii) L_(n-1)(z^{i})")
    for j in range(5):
        want = [0] * p
        for l in range(2, j + 1):
            for t, x in enumerate(ypow(l - 2, p)):
                want[t] = (want[t] + (-1) ** l * comb(j, l) * comb(n - 1, l - 2) * x) % p
        if verbose:
            ok(apply(Op, p, n + 1, ypow(j, p)) == want, f"p={p}: (iii) L_(n+1)(y^{j})")
    # matrices in the basis 1, y, y^2 (columns = images)
    Am = tuple(tuple(Acol[j][i] for j in range(3)) for i in range(3))
    Nm = tuple(tuple(Ncol[j][i] for j in range(3)) for i in range(3))
    result = {"p": p}
    if p not in (3, 5):
        # eigenvectors as columns of P
        P = ((1, (-2) % p, fr(56, 5, p)), (0, 1, (-8) % p), (0, 0, 1))
        Pi = mat_inv(P, p)
        Ae = mat_mul(Pi, mat_mul(Am, P, p), p)
        Ne = mat_mul(Pi, mat_mul(Nm, P, p), p)
        diagA = (1, fr(1, 2, p), fr(3, 8, p))
        isdiag = all(Ae[i][j] == (diagA[i] if i == j else 0) for i in range(3) for j in range(3))
        upper = all(Ne[i][j] == 0 for i in range(3) for j in range(i))
        sup = (Ne[0][1], Ne[1][2])
        result.update(isdiag=isdiag, upper=upper, sup=sup, sup_expected=(2, fr(33, 16, p)), N02=Ne[0][2], N02_exp=fr(-429, 80, p), diagN=(Ne[0][0], Ne[1][1], Ne[2][2]))
        if verbose:
            ok(isdiag, f"p={p}: (iii) eigenvectors and eigenvalues of A")
            ok(upper and sup == (2, fr(33, 16, p)), f"p={p}: (iii) N in the eigenbasis, entries 2 and 33/16")
            ok(len(set(diagA)) == 3, f"p={p}: eigenvalues different")
        if all(Ne[i][i] for i in range(3)) and all(diagA):
            Kc = mat_mul(mat_mul(Ae, Ne, p), mat_mul(mat_inv(Ae, p), mat_inv(Ne, p), p), p)
            K2 = mat_mul(mat_mul(Ae, Kc, p), mat_inv(Ae, p), p)
            unip = all(Kc[i][i] == 1 for i in range(3)) and all(Kc[i][j] == 0 for i in range(3) for j in range(i))
            k1, k2 = Kc[0][1], Kc[1][2]
            exp1 = (fr(2, 1, p) - 1) * Ne[0][1] * inv(Ne[1][1], p) % p
            exp2 = (fr(4, 3, p) - 1) * Ne[1][2] * inv(Ne[2][2], p) % p
            result.update(unip=unip, k=(k1, k2), k_formula=(exp1, exp2), k_conj=(K2[0][1], K2[1][2]))
            if verbose and p != 11:
                ok(unip and (k1, k2) == (exp1, exp2) and k1 and k2, f"p={p}: (iii) K")
                ok((K2[0][1], K2[1][2]) == (2 * k1 % p, fr(4, 3, p) * k2 % p), f"p={p}: (iii) A K A^-1")
                ok((k1 * K2[1][2] - k2 * K2[0][1]) % p != 0, f"p={p}: (iii) independent")
            if verbose and p <= 31:
                seen = {Kc}
                front = [Kc]
                while front:
                    g = front.pop()
                    for gen in (Kc, K2):
                        x = mat_mul(g, gen, p)
                        if x not in seen:
                            seen.add(x)
                            front.append(x)
                result["group_order"] = len(seen)
                if p != 11:
                    ok(len(seen) == p**3, f"p={p}: (iii) K and A K A^-1 generate a group of order p^3 (found {len(seen)})")
    # orbit of L_(n-1)(1) under the semigroup generated by A and N, up to factors
    start = apply(Op, p, n - 1, poly(p, 1))
    if verbose:
        ok(start == scal(ypow(2, p), fr(-1, 8, p), p), f"p={p}: (iii) L_(n-1)(1) = -y^2/8")

    def norm(g):
        if any(g[3:]) or g[2] == 0:
            return None
        return tuple(scal(g[:3], inv(g[2], p), p))

    s0 = norm(start)
    seen = {s0}
    front = [s0]
    escaped = False
    while front:
        g = list(front.pop()) + [0] * (p - 3)
        for op in (A_op, N_op):
            x = norm(op(g))
            if x is None:
                escaped = True
                continue
            if x not in seen:
                seen.add(x)
                front.append(x)
    targets = {k: tuple(poly(p, 0, -k, 1)[:3]) for k in range(p)}
    missing = [k for k, t in targets.items() if t not in seen]
    result.update(orbit=len(seen), missing=missing, escaped=escaped)
    if verbose and p != 11:
        ok(len(seen) == p * p and not missing, f"p={p}: (iii) orbit is all {p * p} quadratics (found {len(seen)}; missing k = {missing})")
    return result


def explore(p, Op, h):
    """all states of the model for p = 3, 5, 7 with numpy tables over all p^p polynomials"""
    size = p**p
    codes = np.arange(size, dtype=np.int64)
    dig = np.stack([(codes // p**i) % p for i in range(p)], axis=1)
    weights = np.array([p**i for i in range(p)], dtype=np.int64)
    tables = []
    for r in range(p):
        Mr = np.array(Op[r], dtype=np.int64)  # Mr[i][j]
        tables.append(((dig @ Mr) % p) @ weights)
    enc = lambda g: sum(x * p**i for i, x in enumerate(g))
    entries = set()
    for r in range(1, p - 1):
        entries.add(enc(model_next(Op, p, ("start", 0), r, h)))
    for k in range(1, p + 1):
        for r in range(1, p):
            entries.add(enc(model_next(Op, p, ("U", k), r, h)))
        for r in range(0, p - 1):
            entries.add(enc(model_next(Op, p, ("V", k), r, h)))
    reach = np.zeros(size, dtype=bool)
    front = np.array(sorted(entries), dtype=np.int64)
    reach[front] = True
    while len(front):
        nxt = np.unique(np.concatenate([t[front] for t in tables]))
        nxt = nxt[~reach[nxt]]
        reach[nxt] = True
        front = nxt
    nW = int(reach.sum())
    ok(bool(reach[0]), f"p={p}: zero state reached")
    ok(all(int(t[0]) == 0 for t in tables), f"p={p}: zero terminal")
    ok(bool(reach[1]), f"p={p}: constant 1 is a state")
    # forward from 1
    fwd = np.zeros(size, dtype=bool)
    front = np.array([1], dtype=np.int64)
    fwd[1] = True
    while len(front):
        nxt = np.unique(np.concatenate([t[front] for t in tables]))
        nxt = nxt[~fwd[nxt]]
        fwd[nxt] = True
        front = nxt
    ok(bool((fwd[reach]).all()), f"p={p}: every state in W is reached from 1")
    # backward to 1, inside all of W (so also for polynomials that are not states)
    back = np.zeros(size, dtype=bool)
    back[1] = True
    while True:
        new = back.copy()
        for t in tables:
            new |= back[t]
        if (new == back).all():
            break
        back = new
    ok(bool(back[1:].all()) and not back[0], f"p={p}: every non-zero polynomial in W leads to 1")
    # reset words of length 2 (first letter a, then b), from every state
    U = [("U", k) for k in range(1, p + 1)]
    Vs = [("V", k) for k in range(1, p + 1)]
    reach_idx = np.nonzero(reach)[0]
    resets = []
    for a in range(p):
        for b in range(p):
            good = bool((tables[b][tables[a][reach_idx]] == 0).all())
            if good:
                for st in [("start", 0), *U, *Vs]:
                    x = model_next(Op, p, model_next(Op, p, st, a, h), b, h)
                    good &= x == [0] * p
            if good:
                resets.append((a, b))
    return nW + 2 * p + 1, nW - 1, resets


def main():
    plan = {3: (1500, 7, 12), 5: (1500, 5, 14), 7: (1500, 4, 16), 11: (1300, 3, 24), 13: (1300, 3, 28), 17: (1300, 2, 36), 19: (1300, 2, 40), 23: (1300, 2, 48), 29: (1300, 2, 40), 31: (1300, 2, 40)}
    keep = {}
    for p, (N, K, Lpre) in plan.items():
        keep[p] = check_prime(p, N, K, Lpre)
    print(f"model exploration (t = {time.time() - T0:.1f}s)")
    for p in (3, 5, 7):
        Op, h, _, _ = keep[p]
        total, core, resets = explore(p, Op, h)
        print(f"   p = {p}: {total} states, {core} non-zero in W, strongly connected; reset words of length 2: {resets}")
        ok((total, core) == {3: (28, 20), 5: (2236, 2224), 7: (571306, 571290)}[p], f"p={p}: numbers of states")
        ok((1, p - 1) in resets, f"p={p}: (1, p-1) resets")
    # recorded words of result.json, typed in by hand from the file (data only)
    words = {
        5: [[1, 1, 1, 2, 2], [1, 1, 1, 1, 2], [1, 1, 1, 1, 2, 2, 2], [1, 2, 2, 2, 2, 2], [1, 1, 1, 1, 1, 2]],
        11: [[4, 5, 4, 5, 6, 4, 6], [4, 4, 5, 5, 6, 4, 6], [4, 4, 6, 4, 5, 5, 5, 6], [4, 4, 4, 4, 4, 6, 6], [4, 4, 6, 4, 6, 5, 5], [4, 4, 6, 4, 5, 6, 5], [4, 4, 4, 4, 4, 4, 5, 6], [4, 4, 6, 5, 4, 4, 6, 6], [4, 4, 5, 5, 5, 4, 6, 5, 6], [4, 4, 5, 5, 4, 6, 5, 6, 5], [4, 5, 4, 6]],
    }
    for p, ws in words.items():
        Op = keep[p][0]
        for k, w in enumerate(ws):
            g = word(Op, p, w, poly(p, 1))
            ok(g[2] != 0 and g == poly(p, 0, -k * g[2], g[2]), f"p={p}: recorded word {k} leads to a multiple of z(z-{k})")
    print(f"   recorded words for p = 5 and 11 lead to multiples of z(z-k), k = 0..p-1: {'yes' if not any('recorded word' in f for f in FAILS) else 'NO'}")
    # (iii) for more primes, and what goes wrong at 11
    print(f"section 4 (ii) and (iii) for more primes (t = {time.time() - T0:.1f}s)")
    def primes(a, b):
        return [q for q in range(a, b) if all(q % d for d in range(2, int(q**0.5) + 1))]
    r11 = section_iii(11, keep[11][0], verbose=False)
    print(f"   p = 11 with A and N only: {r11}")
    bad_iii = []
    for p in primes(7, 110):
        Op = keep[p][0] if p in keep else operators_from_5(p)
        if p not in keep:
            for r in range(p):
                for i in range(p):
                    ok(Op[r][i] == formula_6(p, r, i), f"p={p}: (6)")
        res = section_iii(p, Op, verbose=(p != 11))
        if res["missing"] or res["orbit"] != p * p:
            bad_iii.append((p, res["orbit"], res["missing"]))
    print(f"   primes 7 <= p < 110 where words in A and N do not give all quadratics: {bad_iii}")
    # (ii) for all primes below 3000 by arithmetic alone: e_u = C(n+u, 2u), group generated
    bad_ii = []
    for p in primes(5, 3000):
        n = (p - 1) // 2
        e, cur = [], 1
        for u in range(1, n + 1):
            cur = cur * (n + u) * (n + 1 - u) % p * inv((2 * u) * (2 * u - 1), p) % p
            e.append(cur)
        if p < 300:
            ok(e == [comb(n + u, 2 * u) % p for u in range(1, n + 1)], f"p={p}: e_u")
        # order of the generated subgroup through discrete logarithms
        fac = [q for q in primes(2, p) if (p - 1) % q == 0]
        g = next(a for a in range(2, p) if all(pow(a, (p - 1) // q, p) != 1 for q in fac))
        log, x = {}, 1
        for t in range(p - 1):
            log[x] = t
            x = x * g % p
        from math import gcd
        d = p - 1
        for v in e:
            d = gcd(d, log[v])
        if d != 1:
            bad_ii.append(p)
    print(f"   primes 5 <= p < 3000 where e_1..e_n do not generate everything: {bad_ii}")
    ok(not bad_ii, "(ii) group")
    ok(bad_iii == [(11, r11["orbit"], r11["missing"])], "(iii): 11 is the only exception below 110")
    print()
    for line in NOTES:
        print("  ", line)
    print()
    print(f"failures: {len(FAILS)}")
    for f in FAILS[:40]:
        print("  ", f)
    print(f"run time {time.time() - T0:.1f}s")
    return 1 if FAILS else 0


if __name__ == "__main__":
    raise SystemExit(main())
