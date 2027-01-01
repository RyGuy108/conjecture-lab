"""Reviewer's own check of problems/consecutive_k_ifr_preservation (account D, model claude-fable-5-2).

Imports nothing from problems/.  Everything starts from the definitions in STATEMENT.md:

  system "F":  n parts in a line or a circle, fails as soon as some k neighbouring parts have all failed;
  system "W":  fails as soon as some k neighbouring parts contain two failed ones (2-within-consecutive-k).
  N_i = number of sets of i failed parts with which the system still works,
  h(p) = sum_i N_i p^(n-i) (1-p)^i,
  the system preserves IFR  <=>  p h'(p)/h(p) does not increase on (0,1)
                            <=>  Q(p) = (h' + p h'') h - p h'^2 <= 0 on (0,1).

Parts of the program
  A  all 2^n sets, window by window (n <= NB): N_i, and the number of critical parts.
  B  exact decision of "Q <= 0 on (0,1)" by a Sturm chain over the integers (no floats).
  C  N_i for larger n by reading the parts one by one (own recurrences), compared with A.
  D  a second exact decision in z = (1-p)/p: all coefficients of W(z) >= 0, or a point with W < 0,
     where W = (1+z) M'^2 - (M' + (1+z) M'') M and M = sum N_i z^i; compared with B.
  E  the lemmas of PROOF.md on compositions, from the definition of a composition.
  F  Theorems 1, 2, 3 and Corollaries 1, 2, 3 against the decisions of B and D.
  G  wrong variants that must be noticed.

Run:  python consecutive_k_ifr_preservation_fable_own.py [path to result.json]
Exit code 0 only if every check holds and every wrong variant is noticed.
"""

from __future__ import annotations

import json
import sys
import time
from fractions import Fraction as Fr
from itertools import product
from math import comb, gcd, prod

import numpy as np

NB = 21  # all 2^n sets up to this n
KBIG = 24  # part C/D/F: all k up to this, n up to 8k
KREC = 16  # the recorded table of the folder stops here
KMORE = 40  # consecutive-k systems only, n up to 5k + 1, for KBIG < k <= KMORE
CHECKS = 0
FINDINGS: list[str] = []


class Fail(Exception):
    pass


def need(cond: bool, msg: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        raise Fail(msg)


# ---------------------------------------------------------------- A: the definition, all 2^n sets


def windows(shape: str, n: int, k: int) -> list[int]:
    if shape == "line":
        return [sum(1 << (a + j) for j in range(k)) for a in range(n - k + 1)]
    return sorted({sum(1 << ((a + j) % n) for j in range(k)) for a in range(n)})


def works_all_sets(system: str, shape: str, n: int, k: int, masks: np.ndarray) -> np.ndarray:
    ok = np.ones(len(masks), dtype=bool)
    for w in windows(shape, n, k):
        w32 = np.uint32(w)
        if system == "F":
            ok &= (masks & w32) != w32
        else:
            ok &= np.bitwise_count(masks & w32) <= 1
    return ok


def counts_all_sets(system: str, shape: str, n: int, k: int, masks: np.ndarray, pc: np.ndarray):
    """N_i and the number of pairs (state with i failed parts, critical working part)."""
    ok = works_all_sets(system, shape, n, k, masks)
    N = [int(x) for x in np.bincount(pc[ok], minlength=n + 1)]
    crit = np.zeros(n + 1, dtype=np.int64)
    for j in range(n):
        bit = np.uint32(1 << j)
        sel = ok & ((masks & bit) == 0)
        sel &= ~ok[masks | bit]
        crit += np.bincount(pc[sel], minlength=n + 1)
    return N, [int(x) for x in crit]


def strip(N: list[int]) -> list[int]:
    N = list(N)
    while N and N[-1] == 0:
        N.pop()
    return N


# ---------------------------------------------------------------- B: exact decision with a Sturm chain


def ptrim(a: list[int]) -> list[int]:
    while a and a[-1] == 0:
        a.pop()
    return a


def pder(a: list[int]) -> list[int]:
    return [i * a[i] for i in range(1, len(a))]


def pmul(a: list[int], b: list[int]) -> list[int]:
    if not a or not b:
        return []
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return out


def padd(a: list[int], b: list[int], sb: int = 1) -> list[int]:
    out = [0] * max(len(a), len(b))
    for i, x in enumerate(a):
        out[i] += x
    for i, x in enumerate(b):
        out[i] += sb * x
    return ptrim(out)


def prim(a: list[int]) -> list[int]:
    if not a:
        return a
    g = gcd(*a)
    return [x // g for x in a]


def prem_pos(a: list[int], b: list[int]) -> list[int]:
    """A positive multiple of the remainder of a by b."""
    r = list(a)
    db = len(b) - 1
    lb = b[-1]
    al, sg = abs(lb), (1 if lb > 0 else -1)
    while r and len(r) - 1 >= db:
        c = r[-1] * sg
        sh = len(r) - 1 - db
        r = [x * al for x in r]
        for j, y in enumerate(b):
            r[sh + j] -= c * y
        ptrim(r)
    return prim(r)


def sign_at(a: list[int], u: int, w: int) -> int:
    """sign of a(u/w) for w > 0, through w^deg * a(u/w)"""
    acc, pw = a[-1], 1
    for c in reversed(a[:-1]):
        pw *= w
        acc = acc * u + c * pw
    return (acc > 0) - (acc < 0)


def sturm_chain(P: list[int]) -> list[list[int]]:
    chain = [prim(list(P)), prim(pder(P))]
    while chain[-1]:
        r = prem_pos(chain[-2], chain[-1])
        chain.append([-x for x in r])
    chain.pop()
    return chain


def variations(chain: list[list[int]], u: int, w: int) -> int:
    signs = [s for s in (sign_at(c, u, w) for c in chain) if s]
    return sum(1 for x, y in zip(signs, signs[1:]) if x != y)


def gap_signs(P: list[int]) -> list[int]:
    """Signs of P on the pieces of (0,1) between its distinct roots, from p near 0 to p near 1."""
    P = ptrim(list(P))
    if not P:
        return [0]
    while P[0] == 0:  # divide by p > 0
        P = P[1:]
    while sum(P) == 0:  # divide by (1 - p) > 0
        q, acc = [], 0
        for c in reversed(P):  # synthetic division by (p - 1)
            acc += c
            q.append(acc)
        assert q[-1] == 0
        q = q[:-1][::-1]
        P = [-x for x in q]
    if len(P) == 1:
        return [(P[0] > 0) - (P[0] < 0)]
    chain = sturm_chain(P)
    out = [sign_at(P, 0, 1)]
    todo = [(Fr(0), Fr(1))]
    leaves: list[tuple[Fr, Fr, int]] = []
    while todo:
        a, b = todo.pop()
        cnt = variations(chain, a.numerator, a.denominator) - variations(chain, b.numerator, b.denominator)
        if cnt <= 1:
            leaves.append((a, b, cnt))
            continue
        num, den = 1, 2
        while True:
            m = a + (b - a) * Fr(num, den)
            if sign_at(P, m.numerator, m.denominator) != 0:
                break
            num, den = 2 * num + 1, 2 * den + 3
        todo.append((m, b))
        todo.append((a, m))
    leaves.sort()
    for a, b, cnt in leaves:
        if cnt == 1:
            out.append(sign_at(P, b.numerator, b.denominator))
    return out


def h_poly(N: list[int], n: int) -> list[int]:
    h = [0] * (n + 1)
    for i, Ni in enumerate(N):
        for j in range(i + 1):
            h[n - i + j] += Ni * comb(i, j) * (-1) ** j
    return h


def q_poly(N: list[int], n: int) -> list[int]:
    h = h_poly(N, n)
    h1 = pder(h)
    h2 = pder(h1)
    first = pmul(padd(h1, [0] + h2), h)
    second = [0] + pmul(h1, h1)
    return padd(first, second, -1)


def decide_p(N: list[int], n: int) -> tuple[bool, list[int]]:
    """(IFR is preserved, signs of Q between its roots)."""
    signs = gap_signs(q_poly(N, n))
    return all(s <= 0 for s in signs), signs


# ---------------------------------------------------------------- C: N_i by reading the parts one by one


def shifted_add(target: np.ndarray, source: np.ndarray, shift: int, factor: int = 1) -> None:
    if shift < len(target):
        target[shift:] += factor * source[: len(target) - shift]


def tables_F(k: int, most: int):
    """line[n], circle[n] for the consecutive-k system, as arrays over the number of failed parts."""
    size = most + 1
    zero = lambda: np.array([0] * size, dtype=object)  # noqa: E731
    # A[L]: strings of length L, empty or ending with a working part, every run of failed parts < k
    # E[L]: the same, but starting and ending with a working part (L >= 1)
    A = [zero() for _ in range(most + 1)]
    E = [zero() for _ in range(most + 1)]
    A[0][0] = 1
    if most >= 1:
        E[1][0] = 1
    for L in range(1, most + 1):
        for t in range(k):
            if L - t - 1 >= 0:
                shifted_add(A[L], A[L - t - 1], t)
            if L >= 2 and L - t - 1 >= 1:
                shifted_add(E[L], E[L - t - 1], t)
    line, circle = {}, {}
    for n in range(k, most + 1):
        tot = zero()
        for t in range(min(k - 1, n) + 1):
            shifted_add(tot, A[n - t], t)
        line[n] = strip([int(x) for x in tot])
        tot = zero()
        for u in range(k):
            if n - u >= 1:
                shifted_add(tot, E[n - u], u, u + 1)
        circle[n] = strip([int(x) for x in tot])
    return line, circle


def tables_W(k: int, most: int):
    size = most + 1
    zero = lambda: np.array([0] * size, dtype=object)  # noqa: E731
    one = zero()
    one[0] = 1
    S = {m: one for m in range(-2 * k - 2, 1)}
    for n in range(1, most + 1):
        S[n] = S[n - 1].copy()
        shifted_add(S[n], S[n - k], 1)
    line, circle = {}, {}
    for n in range(k, most + 1):
        line[n] = strip([int(x) for x in S[n]])
        tot = zero()
        tot[0] = 1
        tot[1] = n
        for L in range(k + 1, n - k + 2):  # from the first failed part to the last one
            # failed, k-1 working, then a string of length L-k that ends with a failed part: y * (y * S[L-2k])
            shifted_add(tot, S[L - 2 * k], 2, n - L + 1)
        circle[n] = strip([int(x) for x in tot])
    return line, circle


# ---------------------------------------------------------------- D: second exact decision, in z


def w_coeffs(N: list[int]) -> list[int]:
    M = list(N)
    M1 = pder(M)
    M2 = pder(M1)
    a = padd(pmul(M1, M1), [0] + pmul(M1, M1))  # (1+z) M'^2
    inner = padd(M1, padd(M2, [0] + M2))  # M' + (1+z) M''
    return padd(a, pmul(inner, M), -1)


def w_sign_at(N: list[int], z: int) -> int:
    """sign of W at an integer z"""
    m0 = m1 = m2 = 0
    for i in reversed(range(len(N))):
        m0 = m0 * z + N[i]
    for i in reversed(range(1, len(N))):
        m1 = m1 * z + i * N[i]
    for i in reversed(range(2, len(N))):
        m2 = m2 * z + i * (i - 1) * N[i]
    val = (1 + z) * m1 * m1 - (m1 + (1 + z) * m2) * m0
    return (val > 0) - (val < 0)


def decide_z(N: list[int], n: int) -> tuple[bool | None, str]:
    for e in range(0, 61):
        if w_sign_at(N, 2**e) < 0:
            return False, f"W < 0 at z = 2^{e}"
    if all(c >= 0 for c in w_coeffs(N)):
        return True, "all coefficients of W are >= 0"
    for e in range(61, 400):
        if w_sign_at(N, 2**e) < 0:
            return False, f"W < 0 at z = 2^{e}"
    return None, "not decided in z"


# ---------------------------------------------------------------- the lists of PROOF.md, as printed


def G(q: int, x: int, k: int) -> Fr:
    return Fr(prod(x + k + j for j in range(1, q + 2)), prod(x + j for j in range(1, q + 1)))


def thm2(shape: str, n: int, k: int, variant: str = "") -> bool:
    if shape == "line":
        q, r = divmod(n, k)
        x = k - 1 - r
        if q == 1:
            return 2 * r <= k - 1
        if q == 2:
            return G(2, x, k) <= x + 9 * k + 3
        if q == 3:
            return G(3, x, k) <= x + 16 * k + (3 if variant == "line q=3 with +3" else 4)
        return (n, k) == (8, 2)
    if n == k:
        return True
    q = (n - 1) // k
    s = n - q * k
    x = k - s
    if q == 1:
        return x * x - (4 * k - 3) * x + (k - 1) * (k - 2) <= 0
    if q == 2:
        return G(2, x, k) <= 12 * k
    if q == 3:
        return G(3, x, k) <= 20 * k
    if n == 4 * k + 1 and k <= (13 if variant == "circle 4k+1 up to k=13" else 12):
        return True
    return (n, k) == (11, 2)


def thm3(shape: str, n: int, k: int, variant: str = "") -> bool:
    if shape == "line":
        d, l = divmod(n + k - 1, k)
        if variant == "within: line with the circle's product":
            return prod(l + j for j in range(1, k + 1)) >= prod(l + d + j for j in range(0, k - 1))
        return prod(l + j for j in range(1, k + 1)) >= prod(l + d + j for j in range(1, k))
    d, l = divmod(n, k)
    return d == 1 or prod(l + j for j in range(1, k + 1)) >= prod(l + d + j for j in range(0, k - 1))


def rule(N: list[int], variant: str = "") -> bool:
    d = len(N) - 1
    if variant == "rule with <":
        return N[d - 1] < d * N[d]
    return N[d - 1] <= d * N[d]


# ---------------------------------------------------------------- E: compositions (sections 4 to 9)


class Comp:
    """a_M(v) and pi_m(v) for parts from {1..k}, from the definition."""

    def __init__(self, k: int, vmax: int):
        self.k, self.vmax = k, vmax
        row = [0] * (vmax + 1)
        row[0] = 1
        self.a = [row]  # a[M][v]
        for _ in range(vmax + 1):
            prev = self.a[-1]
            new = [0] * (vmax + 1)
            for v in range(vmax + 1):
                new[v] = sum(prev[v - f] for f in range(1, k + 1) if v - f >= 0)
            self.a.append(new)

    def A(self, M: int, v: int) -> int:
        return self.a[M][v] if 0 <= v <= self.vmax and M >= 0 else 0

    def pi(self, m: int, v: int) -> Fr:
        """chance that f_0 + f_1 >= k + 1 among the compositions of v into m + 1 parts"""
        k = self.k
        tot = self.A(m + 1, v)
        assert tot > 0
        hit = sum((2 * k + 1 - t) * self.A(m - 1, v - t) for t in range(k + 1, 2 * k + 1))
        return Fr(hit, tot)


def compositions(v: int, parts: int, k: int):
    if parts == 0:
        if v == 0:
            yield ()
        return
    for f in range(1, min(k, v) + 1):
        for rest in compositions(v - f, parts - 1, k):
            yield (f, *rest)


def check_compositions() -> None:
    # pi from literally listed compositions; adjacent pairs have the same law
    for k in range(2, 5):
        C = Comp(k, 14)
        for v in range(2, 13):
            for m in range(1, v):
                allc = list(compositions(v, m + 1, k))
                need(len(allc) == C.A(m + 1, v), f"a_{m+1}({v}), k={k}")
                if allc:
                    for j in range(1, m + 1):
                        hit = sum(1 for f in allc if f[j - 1] + f[j] >= k + 1)
                        need(Fr(hit, len(allc)) == C.pi(m, v), f"pi_{m}({v}), k={k}, place {j}")
                    hit = sum(1 for f in allc if f[0] + f[m] >= k + 1)
                    need(Fr(hit, len(allc)) == C.pi(m, v), f"pi_{m}({v}), k={k}, first and last")
    for k in range(2, 17):
        vmax = 7 * k + 2
        C = Comp(k, vmax)
        good = {}
        for v in range(1, vmax + 1):
            q = (v - 1) // k
            s = v - q * k
            x = k - s
            rng = [m for m in range(1, v) if C.A(m + 1, v) > 0]
            need(rng == list(range(max(q, 1), v)), f"range of m, k={k}, v={v}")
            pis = {m: C.pi(m, v) for m in rng}
            # (4), (5)
            for m in rng:
                need(m * C.A(m + 1, v) * (1 - pis[m]) == (v - m) * C.A(m, v), f"(4) k={k} v={v} m={m}")
                need(m * C.A(m + 1, v) * pis[m] == (m * (k + 1) + k - v) * C.A(m, v - k), f"(5) k={k} v={v} m={m}")
            if v <= k:
                need(all(p == 0 for p in pis.values()), "pi = 0 for v <= k")
                continue
            need(pis[q] == 1, f"pi_q(v) = 1, k={k}, v={v}")
            need(q + 1 in pis, "m = q + 1 is in the range")
            Ks, Fs = {}, {}
            prev = {m: C.pi(m, v - k) for m in range(1, v - k) if C.A(m + 1, v - k) > 0}
            for m in range(q, v - k):
                Am, Bm = v - m, m * (k + 1) + k - v
                need(Bm >= m and Am - k >= 1, "A - k >= 1, B >= m")
                Ks[m] = Fr((Am - 1) * Bm, (Am - k) * (Bm + k + 1))
                Fs[m] = Ks[m] * (1 - prev[m])
                need(pis[m] > 0 and pis[m + 1] == pis[m] / (pis[m] + Fs[m]), f"(6) k={k} v={v} m={m}")
                need((Ks[m] >= 1) == (2 * v <= (k + 1) * (m + 1) + k - 1), f"(8) k={k} v={v} m={m}")
                need((Ks[m] > 1) == (2 * v < (k + 1) * (m + 1) + k - 1), f"(8) strict k={k} v={v} m={m}")
                if m > q:
                    need(Ks[m] >= Ks[m - 1], f"Lemma 3a k={k} v={v} m={m}")
            for m in range(max(v - k, q), v - 1):
                need(pis[m + 1] == 0, "pi = 0 beyond v - k")
            if q >= 2:
                need(q <= v - k - 1 and Ks[q] <= 1, f"Lemma 3c k={k} v={v}")
            for c in (0, 1):
                gd = (q + 1 + c) * pis[q + 1] <= q + c
                good[v, c] = gd
                mono = all((m + 1 + c) * pis[m + 1] <= (m + c) * pis[m] for m in range(q, v - 1))
                # Lemma 6
                rhs = x + (q + 1) ** 2 * k + q + 1 if c == 0 else (q + 1) * (q + 2) * k
                need(gd == (G(q, x, k) <= rhs), f"Lemma 6 k={k} v={v} c={c}")
                need(C.A(q + 1, v) == comb(x + q, q), "a_(q+1)(v)")
                need(C.A(q + 1, v - k) == comb(x + k + q, q) - (q + 1) * comb(x + q, q), "a_(q+1)(v-k)")
                if q <= v - k - 1:
                    need(gd == (Fs[q] >= Fr(1, q + c)), f"good <=> F_q >= 1/(q+c), k={k} v={v}")
                # the list at the end of section 8
                if q in (1, 2, 3):
                    listed = G(q, x, k) <= rhs
                elif c == 0:
                    listed = (v, k) == (9, 2)
                else:
                    listed = (v == 4 * k + 1 and k <= 12) or (v, k) == (11, 2)
                need(gd == listed, f"list of good v, k={k} v={v} c={c}")
                # Proposition
                if gd:
                    need(mono, f"Proposition k={k} v={v} c={c}")
                # Lemma 5
                if gd and q >= 2:
                    need(good[v - k, c], f"Lemma 5 k={k} v={v} c={c}")
                if c == 0 and gd:
                    need(good.get((v, 1), (q + 2) * pis[q + 1] <= q + 1), "good for c=0 gives good for c=1")
                # (7) and Lemma 4, with its hypotheses only (v need not be good)
                seven = {m: pis[m] + Fs[m] >= 1 + Fr(1, m + c) for m in range(q, v - k)}
                for m in range(q, v - k):
                    need(seven[m] == ((m + 1 + c) * pis[m + 1] <= (m + c) * pis[m]), f"(7) k={k} v={v} m={m}")
                for m in range(q, v - k - 1):
                    hyp2 = (m + 1 + c) * prev[m + 1] <= (m + c) * prev[m]
                    one = Ks[m + 1] >= 1
                    two = m == q and Ks[q + 1] * (1 + 1 / Ks[q]) >= 2
                    if seven[m] and hyp2 and (one or two):
                        need(seven[m + 1], f"Lemma 4 k={k} v={v} m={m} c={c}")
                    if gd and q == 3 and m == 3:
                        need(two, f"(ii) for q = 3, k={k} v={v}")
                    if gd and q == 4 and m == 4:
                        need(two, f"(ii) for q = 4, k={k} v={v}")
                    if gd and not (q in (3, 4) and m == q):
                        need(one, f"(i) for good v, k={k} v={v} m={m}")
            # good s form an interval from s = 1
        for c in (0, 1):
            for q in range(1, 7):
                gs = [s for s in range(1, k + 1) if q * k + s <= vmax and good[q * k + s, c]]
                need(gs == list(range(1, len(gs) + 1)), f"interval, k={k} q={q} c={c}")
                if q <= 3:
                    need(1 in gs, "s = 1 is good for q <= 3")


def check_formulas() -> None:
    """The closed forms used in sections 8 to 10, on many k (rational identities of small degree)."""
    for k in range(2, 400):
        need(G(1, k - 1, k) == 2 * (2 * k + 1) <= 5 * k + 1, "G_1(k-1)")
        need(G(2, k - 1, k) == 4 * (2 * k + 1) <= 10 * k + 2, "G_2(k-1)")
        need(G(3, k - 1, k) == Fr(4 * (2 * k + 1) * (2 * k + 3), k + 2) == 16 * k + Fr(12, k + 2) <= 17 * k + 3, "G_3(k-1)")
        need(G(3, k - 1, k) <= 20 * k, "G_3(k-1) <= 20k")
        need(G(4, k - 1, k) == Fr(8 * (2 * k + 1) * (2 * k + 3), k + 3), "G_4(k-1)")
        need((G(4, k - 1, k) <= 26 * k + 4) == ((k - 1) * (k - 2) <= 0), "q=4, c=0")
        need((G(4, k - 1, k) <= 30 * k) == ((k - 1) * (k - 12) <= 0), "q=4, c=1")
        need(G(4, k - 2, k) == Fr(4 * (4 * k * k - 1) * (2 * k + 3), (k - 1) * (k + 2)) > 30 * k, "G_4(k-2)")
        need(G(5, k - 1, k) == Fr(8 * (2 * k + 1) * (2 * k + 3) * (2 * k + 5), (k + 3) * (k + 4)), "G_5(k-1)")
        need((G(5, k - 1, k) <= 42 * k) == ((k - 1) * (k - 2) * (22 * k + 60) <= 0), "q=5, c=1")
        need(G(3, k - 2, k) == Fr(4 * (4 * k * k - 1), k - 1), "G_3(k-2)")
        need((G(3, k - 2, k) <= 17 * k + 2) == (k * k - 15 * k + 2 >= 0) == (k >= 15), "3k is the largest iff k <= 14")
        # G_q falls strictly on 0..k-1
        for q in range(1, 7):
            if k <= 60:
                need(all(G(q, x, k) > G(q, x + 1, k) for x in range(k - 1)), "G_q falls")
        # q = 1
        for x in range(k):
            need((G(1, x, k) <= x + 4 * k + 2) == (2 * x >= k - 1), "q=1 line")
            need((G(1, x, k) <= 6 * k) == (x * x - (4 * k - 3) * x + (k - 1) * (k - 2) <= 0), "q=1 circle")
        # q = 2: s > (k+3)/2 is never good
        if k <= 120:
            for s in range(1, k + 1):
                if 2 * s > k + 3:
                    need(G(2, k - s, k) > 12 * k, "q=2, s > (k+3)/2")
        if k >= 4:
            x0 = Fr(k - 3, 2)
            g = (x0 + k + 1) * (x0 + k + 2) * (x0 + k + 3) / ((x0 + 1) * (x0 + 2))
            need(g == Fr(3 * (9 * k * k - 1), 2 * (k - 1)) > Fr(27 * (k + 1), 2) > 12 * k, "G_2(x_0)")
        # q = 4: K_4, K_5 and (ii)
        v = 4 * k + 1
        K = lambda m: Fr((v - m - 1) * (m * (k + 1) + k - v), (v - m - k) * (m * (k + 1) + 2 * k + 1 - v))  # noqa: E731
        need(K(4) == Fr(2 * (k + 3), 3 * (k + 2)), "K_4 for v = 4k+1")
        need(K(5) == Fr((4 * k - 5) * (2 * k + 4), (3 * k - 4) * (3 * k + 5)), "K_5 for v = 4k+1")
        need(K(5) * (1 + 1 / K(4)) >= 2, "(ii) for v = 4k+1")
        need((4 * k - 5) * (k + 2) * (5 * k + 12) - 2 * (3 * k - 4) * (3 * k + 5) * (k + 3) == 2 * k**3 + 3 * k**2 + 8 * k, "difference")
    # (11): the numerator for q = 3, m = 3, on a grid that fixes a polynomial of degree 4 in two variables many times over
    for u, w in product(range(0, 40), repeat=2):
        if u + w < 1:
            continue
        s, k = 1 + u, 1 + u + w
        K3 = Fr((3 * k + s - 4) * (k + 3 - s), (2 * k + s - 3) * (2 * k + 4 - s))
        K4 = Fr((3 * k + s - 5) * (2 * k + 4 - s), (2 * k + s - 4) * (3 * k + 5 - s))
        v = 3 * k + s
        K = lambda m: Fr((v - m - 1) * (m * (k + 1) + k - v), (v - m - k) * (m * (k + 1) + 2 * k + 1 - v))  # noqa: E731
        need(K(3) == K3 and K(4) == K4, "K_3, K_4 for q = 3")
        den = (3 * u + 2 * w) * (u + 2 * w + 5) * (2 * u + 3 * w + 7) * (3 * u + 2 * w - 1)
        num = (
            12 * u**4 + 33 * u**3 * w + 38 * u**2 * w**2 + 23 * u * w**3 + 6 * w**4 + 21 * u**3 + 68 * u**2 * w
            + 80 * u * w**2 + 31 * w**3 + 42 * u**2 + 102 * u * w + 56 * w**2 + 33 * u + 31 * w
        )  # fmt: skip
        need(den > 0 and K4 * (1 + K3) - 2 * K3 == Fr(num, den), f"(11) at u={u}, w={w}")
        need(K3 > 0 and K4 * (1 + 1 / K3) >= 2, "(ii) for q = 3")


# ---------------------------------------------------------------- F: theorems and corollaries


KINDS = [("F", "line"), ("F", "circle"), ("W", "line"), ("W", "circle")]


def build_small(report) -> dict:
    """Part A and B for all n <= NB: counts from all sets, decision by Sturm."""
    dec = {}
    for n in range(2, NB + 1):
        masks = np.arange(1 << n, dtype=np.uint32)
        pc = np.bitwise_count(masks).astype(np.int64)
        for k in range(2, n + 1):
            for system, shape in KINDS:
                N, crit = counts_all_sets(system, shape, n, k, masks, pc)
                N = strip(N)
                need(N[0] == 1 and N[1] == n and len(N) - 1 <= n - 1, "N_0 = 1, N_1 = n, d <= n - 1")
                kept, signs = decide_p(N, n)
                dec[system, shape, n, k] = (kept, N, crit, signs)
    report(f"A+B: all sets and Sturm decision for n <= {NB}: {len(dec)} systems")
    return dec


def check_small(dec: dict, variant: str = "") -> None:
    for (system, shape, n, k), (kept, N, crit, signs) in dec.items():
        name = f"{system} {shape} n={n} k={k}"
        d = len(N) - 1
        # Theorem 1 / first part of Theorem 3
        need(kept == rule(N, variant), f"rule N_(d-1) <= d N_d, {name}")
        # lists
        if system == "F":
            need(kept == thm2(shape, n, k, variant), f"Theorem 2, {name}")
        else:
            need(kept == thm3(shape, n, k, variant), f"Theorem 3 in numbers, {name}")
        if variant:
            continue
        # k = 2: the two systems are the same
        if k == 2:
            need(N == dec["W" if system == "F" else "F", shape, n, k][1], f"k = 2, {name}")
        # (1): b_i from the critical parts
        b = [Fr(crit[i], N[i]) for i in range(d + 1)]
        for i in range(d + 1):
            nxt = N[i + 1] if i < d else 0
            need(b[i] == n - i - Fr((i + 1) * nxt, N[i]), f"(1), {name}, i={i}")
        need(b[d] == n - d, "b_d = n - d")
        mono = all(b[i] <= b[i + 1] for i in range(d))
        # Lemma 1: (a), (b), (c) against the exact decision
        need((b[d - 1] <= b[d]) == rule(N), f"Lemma 1c, {name}")
        need(kept == mono, f"kept <=> b nondecreasing, {name}")
        # second decision
        kz, how = decide_z(N, n)
        need(kz is not None and kz == kept, f"decision in z ({how}) against Sturm, {name}")
        # W from the proof's formula (3) equals the W from M alone
        wc = w_coeffs(N)
        w3 = [Fr(0)] * max(1, 2 * d)
        for i in range(d + 1):
            for j in range(i + 1, d + 1):
                w3[i + j - 1] += (j - i) * (b[j] - b[i]) * N[i] * N[j]
        need([Fr(c) for c in wc] == ptrim(w3)[: len(wc)] and len(ptrim(w3)) == len(wc), f"(3), {name}")
        if system == "F":
            if shape == "line" or n > k:
                c = 0 if shape == "line" else 1
                v = n + 1 - c
                C = comp_for(k)
                for i in range(d + 1):
                    m = n - i - c
                    need(b[i] == (m + c) * C.pi(m, v), f"Lemma 2, {name}, i={i}")
                need(d == n - ((v - 1) // k) - c, f"d = n - q - c, {name}")
            else:
                need(d == k - 1 and b[:d] == [0] * d and b[d] == 1, f"circle with n = k, {name}")
        else:
            cc = k - 1
            if shape == "line":
                need(N == [comb(n + cc - cc * i, i) for i in range(d + 1)] and d == (n + cc) // k, f"N_i, {name}")
            else:
                need(N == [1] + [n * comb(n - cc * i - 1, i - 1) // i for i in range(1, d + 1)] and d == n // k, f"N_i, {name}")
            g = [Fr((i + 1) * (N[i + 1] if i < d else 0), N[i]) for i in range(d + 1)]
            lo = 0 if shape == "line" else 1
            for i in range(lo, d - 1):
                need(g[i] - g[i + 1] >= g[i + 1] - g[i + 2], f"Lemma 7/8: g convex, {name}")
            if shape == "circle":
                need(b[0] == 0 and b[1] >= b[0], "b_0 = 0 in a circle")
            # b first rises, then falls
            dif = [b[i + 1] - b[i] for i in range(d)]
            first_fall = next((i for i, x in enumerate(dif) if x < 0), d)
            need(all(x <= 0 for x in dif[first_fall:]), f"b unimodal, {name}")
            # failure rate with exponential parts: Q > 0 (rate falls in time) never comes before Q < 0, read from p = 1 down to 0
            rev = [s for s in reversed(signs) if s]
            need(all(not (x > 0 and y < 0) for x, y in zip(rev, rev[1:])), f"one turn at most, {name}: {signs}")
            need(rev[0] < 0, "the rate increases at first")


_COMPS: dict[int, Comp] = {}


def comp_for(k: int) -> Comp:
    if k not in _COMPS:
        _COMPS[k] = Comp(k, NB + 2)
    return _COMPS[k]


def build_big(dec_small: dict, report, kmax: int = KBIG) -> dict:
    """Part C and D: k <= kmax, n <= 8k."""
    big = {}
    undecided = 0
    for k in range(2, kmax + 1):
        most = 8 * k
        fl, fc = tables_F(k, most)
        wl, wc = tables_W(k, most)
        for (system, shape), tab in zip(KINDS, (fl, fc, wl, wc)):
            for n in range(k, most + 1):
                N = tab[n]
                if n <= NB:
                    need(N == dec_small[system, shape, n, k][1], f"counts part by part against all sets, {system} {shape} n={n} k={k}")
                kept, how = decide_z(N, n)
                if kept is None:
                    undecided += 1
                    kept = decide_p(N, n)[0]
                big[system, shape, n, k] = (kept, N)
    report(f"C+D: {len(big)} systems with k <= {kmax}, n <= 8k decided exactly; {undecided} of them needed the Sturm chain")
    return big


def paper_place(shape: str, n: int, k: int) -> tuple[int, int]:
    """n = kq + r in a line, n = kq - r in a circle, 0 <= r < k (as STATEMENT.md reports the paper)"""
    if shape == "line":
        return divmod(n, k)
    q = -(-n // k)
    return q, k * q - n


def check_big(big: dict, variant: str = "", kmax: int = KBIG) -> None:
    kept_all = {key: val[0] for key, val in big.items()}
    for (system, shape, n, k), (kept, N) in big.items():
        name = f"{system} {shape} n={n} k={k}"
        need(kept == rule(N, variant), f"rule, {name}")
        need(kept == (thm2 if system == "F" else thm3)(shape, n, k, variant), f"list, {name}")
    # Corollary 1 (within n <= 8k)
    for k in range(2, kmax + 1):
        top = {sh: max(n for n in range(k, 8 * k + 1) if kept_all["F", sh, n, k]) for sh in ("line", "circle")}
        if k == 2:
            need(top == {"line": 8, "circle": 11}, "Corollary 1, k = 2")
        else:
            r = max(r for r in range(k) if G(3, k - 1 - r, k) <= 17 * k + 3 - r)
            need(top["line"] == 3 * k + r, f"Corollary 1, line, k={k}")
            need((top["line"] == 3 * k) == (k <= 14), f"3k exactly for 3 <= k <= 14, k={k}")
            if k <= (13 if variant == "circle 4k+1 up to k=13" else 12):
                need(top["circle"] == 4 * k + 1, f"Corollary 1, circle, k={k}")
            else:
                s = max(s for s in range(1, k + 1) if G(3, k - s, k) <= 20 * k)
                need(top["circle"] == 3 * k + s, f"Corollary 1, circle, k={k}")
        # Corollary 2
        D = 1
        while prod(k + D + 1 + j for j in range(k - 1)) <= prod(k + j for j in range(k)):
            D += 1
        if variant == "Corollary 2 with D + 1":
            D += 1
        if k * (D + 2) - 1 <= 8 * k:
            wtop = {sh: max(n for n in range(k, 8 * k + 1) if kept_all["W", sh, n, k]) for sh in ("line", "circle")}
            need(wtop == {"line": k * D, "circle": k * (D + 2) - 1}, f"Corollary 2, k={k}: {wtop}, D={D}")
    # Corollary 3, in the notation q, r of the paper as STATEMENT.md reports it; q up to 8 (line: n <= 8k; circle: n <= 8k)
    for k in range(2, kmax + 1):
        for shape in ("line", "circle"):
            kept = {}
            for n in range(k, 8 * k + 1):
                q, r = paper_place(shape, n, k)
                need(0 <= r < k, "0 <= r < k")
                N = big["F", shape, n, k][1]
                d = len(N) - 1
                need(d == n - q, f"d = n - q, {shape} n={n} k={k}")
                delta = N[n - q - 1] - (n - q) * N[n - q]
                need(kept_all["F", shape, n, k] == (not delta > 0), f"conjecture 5, {shape} n={n} k={k}")
                kept[q, r] = kept_all["F", shape, n, k]
            least = {}  # least q0 such that IFR is lost for all q0 <= q <= 7 (as far as computed)
            for r in range(k):
                qs = [q for (q, rr), yes in kept.items() if rr == r and yes]
                least[r] = max(qs) + 1 if qs else 1
            if shape == "line":
                if k >= 3:
                    need(max(least.values()) <= 4 and least[0] == 4, f"conjecture 1, k={k}")
                else:
                    need(least[0] == 5, "L(8,2) has q = 4")
            else:
                if k >= 3:
                    need(max(least.values()) <= 6, f"conjecture 2, first half, k={k}")
                    six = [r for r in range(k) if least[r] == 6]
                    need(six == ([k - 1] if k <= 12 else []), f"q(k,r) = 6 exactly for k <= 12, r = k-1; k={k}")
                    if k >= 13:
                        bound = 4 if variant == "conjecture 2 as printed" else 5
                        need(max(least.values()) <= bound, f"conjecture 2, second half with {bound}, k={k}")
                        if not variant:
                            need(least[k - 1] == 5 and kept[4, k - 1], f"C(3k+1,k) preserves IFR, k={k}")
                            need([r for r in range(k) if least[r] == 5] == [r for r in range(k) if G(3, r, k) <= 20 * k], f"q(k,r) = 5, k={k}")
                else:
                    need(least[1] == 7, "C(11,2) has q = 6")
            # conjectures 3 and 4
            for (q0, r0), yes in kept.items():
                if yes:
                    for (q, r), y2 in kept.items():
                        if q <= q0 and (r <= r0 if shape == "line" else r >= r0):
                            need(y2, f"conjecture {'3' if shape == 'line' else '4'}, k={k}: ({q0},{r0}) kept but ({q},{r}) not")
    if variant:
        return
    # the named boundary cases, decided by the Sturm chain in p
    named = [
        ("F", "line", 8, 2, True), ("F", "line", 9, 2, False), ("F", "circle", 11, 2, True), ("F", "circle", 12, 2, False),
        ("F", "circle", 13, 2, False), ("F", "line", 42, 14, True), ("F", "line", 43, 14, False), ("F", "line", 45, 15, True),
        ("F", "line", 46, 15, True), ("F", "line", 47, 15, False), ("F", "circle", 49, 12, True), ("F", "circle", 50, 12, False),
        ("F", "circle", 53, 13, False), ("F", "circle", 40, 13, True), ("F", "circle", 41, 13, True), ("F", "circle", 42, 13, True),
        ("F", "circle", 43, 13, False), ("F", "circle", 39, 13, False), ("F", "circle", 45, 11, True),
        ("W", "line", 50, 10, True), ("W", "line", 51, 10, False), ("W", "circle", 69, 10, True), ("W", "circle", 70, 10, False),
    ]  # fmt: skip
    for system, shape, n, k, expect in named:
        N = big[system, shape, n, k][1]
        kept, signs = decide_p(N, n)
        need(kept == expect == big[system, shape, n, k][0], f"named case {system} {shape} n={n} k={k}: Sturm says {kept}, signs {signs}")
    # equality N_(d-1) = d N_d at C(49,12), L(8,2), C(11,2); and the closest misses
    for shape, n, k in (("circle", 49, 12), ("line", 8, 2), ("circle", 11, 2)):
        N = big["F", shape, n, k][1]
        need(N[-2] == (len(N) - 1) * N[-1], f"equality case {shape} n={n} k={k}")
    # the smallest circle against the second half of conjecture 2: none with k >= 13, q >= 4 and n < 40
    for k in range(13, kmax + 1):
        for n in range(3 * k + 1, 8 * k + 1):
            if kept_all["F", "circle", n, k]:
                need(n >= 40 and paper_place("circle", n, k)[0] == 4, "kept circles with k >= 13 and q >= 4 have q = 4, n >= 40")
    need(kept_all["F", "circle", 40, 13], "C(40,13) preserves IFR")
    need([n for n in range(40, 53) if kept_all["F", "circle", n, 13]] == [40, 41, 42], "k = 13: n = 40, 41, 42")
    need(G(3, 9, 13) > 260 > G(3, 10, 13), "G_3(9), G_3(10) for k = 13")


def check_more(report) -> None:
    """Consecutive-k systems for KBIG < k <= KMORE and k <= n <= 5k + 1: the rule, Theorem 2, and where the answers stop."""
    count = 0
    for k in range(KBIG + 1, KMORE + 1):
        most = 5 * k + 1
        tabs = dict(zip(("line", "circle"), tables_F(k, most)))
        for shape in ("line", "circle"):
            kept = {}
            for n in range(k, most + 1):
                N = tabs[shape][n]
                yes, how = decide_z(N, n)
                need(yes is not None, f"decided, {shape} n={n} k={k}")
                need(yes == rule(N), f"rule, {shape} n={n} k={k}")
                need(yes == thm2(shape, n, k), f"Theorem 2, {shape} n={n} k={k}")
                q, r = paper_place(shape, n, k)
                need(len(N) - 1 == n - q, "d = n - q")
                kept[n] = yes
                count += 1
            top = max(n for n, yes in kept.items() if yes)
            if shape == "line":
                r = max(r for r in range(k) if G(3, k - 1 - r, k) <= 17 * k + 3 - r)
                need(top == 3 * k + r > 3 * k, f"Corollary 1, line, k={k} (among n <= 5k + 1)")
            else:
                s_ = max(s for s in range(1, k + 1) if G(3, k - s, k) <= 20 * k)
                need(top == 3 * k + s_, f"Corollary 1, circle, k={k} (among n <= 5k + 1)")
                need(kept[3 * k + 1], f"C(3k+1, k) preserves IFR, k={k}")
                # second half of conjecture 2: q = 4 is n = 3k+1 .. 4k, q = 5 is n = 4k+1 .. 5k
                need(all(not kept[n] for n in range(4 * k + 1, 5 * k + 2)), f"q = 5 loses IFR, k={k}")
                need([4 * k - n for n in range(3 * k + 1, 4 * k + 1) if kept[n]] == [r for r in reversed(range(k)) if G(3, r, k) <= 20 * k], f"q = 4, k={k}")
    report(f"F: consecutive-k systems for {KBIG} < k <= {KMORE}, n <= 5k + 1: {count} systems")


def check_formula_values() -> None:
    """Numbers quoted in PROOF.md that are evaluations of its formulas (not from the definition, except where said)."""

    def cor1(k: int) -> tuple[int, int]:
        r = max(r for r in range(k) if G(3, k - 1 - r, k) <= 17 * k + 3 - r)
        s = max(s for s in range(1, k + 1) if G(3, k - s, k) <= 20 * k)
        return 3 * k + r, (4 * k + 1 if k <= 12 else 3 * k + s)

    need(cor1(100) == (305, 319), f"Corollary 1, k = 100: {cor1(100)}")
    need(cor1(1000) == (3054, 3184), f"Corollary 1, k = 1000: {cor1(1000)}")

    def cor2(k: int) -> tuple[int, int]:
        D = 1
        while prod(k + D + 1 + j for j in range(k - 1)) <= prod(k + j for j in range(k)):
            D += 1
        return k * D, k * (D + 2) - 1

    need([cor2(k) for k in (2, 3, 10, 100)] == [(8, 11), (12, 17), (50, 69), (700, 899)], "Corollary 2, examples")
    P = lambda t: 12 * t**3 - 6 * t**2 - 4 * t - 1  # noqa: E731
    R = lambda t: (1 + t) ** 4 - 20 * t**3  # noqa: E731
    # tau = 0.945668..., sigma = 0.816567...: exact signs at six places
    need(P(Fr(945668, 10**6)) < 0 < P(Fr(945669, 10**6)), "tau is in (0.945668, 0.945669)")
    need(R(Fr(816567, 10**6)) > 0 > R(Fr(816568, 10**6)), "sigma is in (0.816567, 0.816568)")
    need(all(P(Fr(i, 1000)) < 0 for i in range(0, 946)) and all(P(Fr(i, 1000)) > 0 for i in range(946, 1001)), "P: one change of sign (grid)")
    need(all(R(Fr(i, 1000)) > 0 for i in range(1, 817)) and all(R(Fr(i, 1000)) < 0 for i in range(817, 1001)), "R: one change of sign (grid)")
    # the decimals printed in PROOF.md: "tau = 0.9457...", "3.0543...", "sigma = 0.8165...", "3.1835...", "0.1835..."
    for label, value, printed in (
        ("tau", Fr(945668, 10**6), "0.9457"), ("4 - tau", 4 - Fr(945669, 10**6), "3.0543"), ("sigma", Fr(816567, 10**6), "0.8165"),
        ("4 - sigma", 4 - Fr(816568, 10**6), "3.1835"), ("1 - sigma", 1 - Fr(816568, 10**6), "0.1835"),
    ):  # fmt: skip
        lo = Fr(printed)
        if not lo <= value < lo + Fr(1, 10**4):
            FINDINGS.append(f"{label} = {float(value):.6f}..., but PROOF.md prints {printed}... (these are not its first four decimals)")
    # the asymptotic statements, as far as a finite run can see them: largest n minus the leading term stays bounded
    tau, sigma = Fr(945668, 10**6), Fr(816567, 10**6)
    devs = [(cor1(k)[0] - (4 - tau) * k, cor1(k)[1] - (4 - sigma) * k) for k in (50, 100, 200, 400, 800, 1600)]
    print("   largest n minus (4 - tau)k and (4 - sigma)k for k = 50 .. 1600:", [(round(float(a), 2), round(float(b), 2)) for a, b in devs])
    need(all(abs(a) < 3 and abs(b) < 3 for a, b in devs), f"(4 - tau)k + O(1), (4 - sigma)k + O(1): {[(float(a), float(b)) for a, b in devs]}")
    # k = 100 from the definition (counts part by part, decision in z): the two boundaries of Corollary 1
    fl, fc = tables_F(100, 320)
    for tab, n, expect in ((fl, 305, True), (fl, 306, False), (fc, 319, True), (fc, 320, False)):
        kept, how = decide_z(tab[n], n)
        need(kept is expect, f"k = 100, n = {n}: {how}")


# ---------------------------------------------------------------- G: wrong variants


def wrong_variants(dec: dict, big: dict, report) -> None:
    global CHECKS
    before = CHECKS
    noticed = 0
    for variant, fn in [
        ("rule with <", lambda v: check_small(dec, v)),
        ("line q=3 with +3", lambda v: check_big(big, v)),
        ("circle 4k+1 up to k=13", lambda v: check_big(big, v)),
        ("within: line with the circle's product", lambda v: check_small(dec, v)),
        ("Corollary 2 with D + 1", lambda v: check_big(big, v)),
        ("conjecture 2 as printed", lambda v: check_big(big, v)),
    ]:
        try:
            fn(variant)
        except Fail as e:
            noticed += 1
            report(f"   noticed [{variant}]: {e}")
        else:
            raise Fail(f"wrong variant not noticed: {variant}")
    # a wrong count: the circle counted like a line
    try:
        masks = np.arange(1 << 9, dtype=np.uint32)
        pc = np.bitwise_count(masks).astype(np.int64)
        N = strip(counts_all_sets("F", "line", 9, 3, masks, pc)[0])
        if N != tables_F(3, 9)[1][9]:
            raise Fail("line counts are not circle counts")
    except Fail as e:
        noticed += 1
        report(f"   noticed [circle counted like a line]: {e}")
    else:
        raise Fail("wrong variant not noticed: circle counted like a line")
    CHECKS = before
    report(f"G: {noticed} wrong variants, all noticed")


# ---------------------------------------------------------------- main


def main(argv: list[str]) -> int:
    t0 = time.time()

    def report(msg: str) -> None:
        print(f"[{time.time() - t0:6.1f} s] {msg}   (checks so far: {CHECKS})", flush=True)

    try:
        # self-test of the Sturm machinery on polynomials with known roots
        need(gap_signs([-1, 3]) == [-1, 1], "3p - 1")
        need(gap_signs([2, -9, 9]) == [1, -1, 1], "(3p-1)(3p-2)")
        need(gap_signs([1, -4, 4]) == [1, 1], "(2p-1)^2: sign does not change")
        need(gap_signs([0, -1, 4, -4]) == [-1, -1], "-p(2p-1)^2")
        need(gap_signs([0, 1, -1]) == [1], "p(1-p)")
        need(gap_signs(pmul([-1, 4], pmul([-1, 2], pmul([-3, 4], [5, -7])))) == [-1, 1, -1, 1, -1], "four roots, one of them at a bisection point")
        need(gap_signs([1, 0, 1]) == [1] and gap_signs([-2, 1]) == [-1], "no root in (0,1)")
        check_formulas()
        report("E: closed forms of sections 8 to 10, and (11)")
        check_compositions()
        report("E: (4) to (10), Lemmas 3 to 6, the Proposition, the list of good v: k <= 16, v <= 7k + 2")
        dec = build_small(report)
        check_small(dec)
        report("F: Theorems 1 to 3, Lemmas 1, 2, 7, 8, formulas (1), (3) on these")
        big = build_big(dec, report)
        check_big(big)
        report(f"F: Theorems 1 to 3 and Corollaries 1 to 3 for k <= {KBIG}, n <= 8k; named boundary cases by Sturm")
        check_more(report)
        check_formula_values()
        report("F: quoted numbers for k = 100, 1000; roots tau and sigma")
        if len(argv) > 1:
            rec = json.loads(open(argv[1]).read())
            name = {"consecutive": "F", "within": "W"}
            cnt = 0
            for entry in rec:
                k = entry["k"]
                for n, wit in enumerate(entry["witness"], start=k):
                    key = (name[entry["system"]], entry["shape"], n, k)
                    need(key in big and (wit is None) == big[key][0], f"record against own table at {key}")
                    cnt += 1
            mine = {key: v for key, v in big.items() if key[3] <= KREC}
            kept = sum(1 for v in mine.values() if v[0])
            need(cnt == len(mine) == 3840 and kept == 1099, f"3840 systems, 1099 preserve IFR: {cnt}, {len(mine)}, {kept}")
            report(f"record: all {cnt} entries agree with the own table; {kept} preserve IFR")
        total = CHECKS
        wrong_variants(dec, big, report)
    except Fail as e:
        print(f"FAILED: {e}")
        return 1
    for f in FINDINGS:
        print("FINDING (a printed decimal, not a theorem):", f)
    print(f"OK: {total} checks passed, wrong variants all noticed, {time.time() - t0:.1f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
