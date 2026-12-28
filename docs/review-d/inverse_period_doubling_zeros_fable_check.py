"""Referee check of problems/inverse_period_doubling_zeros/PROOF.md. Imports nothing from the checkout.

Part A works from the definitions only: d_n = v_2(n+1) mod 2, U = compositional inverse of D over GF(2)
(found by Newton steps, then confirmed by evaluating D(U) with Horner's rule).
Part B extends u with the recurrence of Lemma 1 (confirmed in part A for n < NA) up to 2^B and tests
Lemmas 2, 3, statements (2), (3), (5) and the side claims of sections 3 to 5. Integers only.
"""

from __future__ import annotations

import sys
import time
from bisect import bisect_left
from fractions import Fraction

import numpy as np

T0 = time.time()
NA = 1 << int(sys.argv[1]) if len(sys.argv) > 1 else 1 << 13  # terms from the definition
B = int(sys.argv[2]) if len(sys.argv) > 2 else 24  # recurrence range 2^B
FAILS: list[str] = []


def check(ok: bool, what: str) -> None:
    if not ok:
        FAILS.append(what)
        print("FAIL:", what, flush=True)


def said(what: str) -> None:
    print(f"[{time.time() - T0:6.1f}s] {what}", flush=True)


def mul(a: int, b: int, size: int) -> int:
    """Product in GF(2)[X] mod X^size; bit n is the coefficient of X^n."""
    if a.bit_count() < b.bit_count():
        a, b = b, a
    out = 0
    while b:
        low = b & -b
        out ^= a * low
        b ^= low
    return out & ((1 << size) - 1)


def v2(n: int) -> int:
    e = 0
    while n % 2 == 0:
        n //= 2
        e += 1
    return e


def compose(coeffs: list[int], inner: int, size: int) -> int:
    """sum coeffs[n] * inner^n mod X^size, Horner."""
    total = 0
    for n in range(min(len(coeffs), size) - 1, -1, -1):
        total = mul(total, inner, size) ^ coeffs[n]
    return total


def inverse_series(f: int, size: int) -> int:
    g, have = 1, 1
    while have < size:
        have = min(2 * have, size)
        g = mul(f, mul(g, g, have), have)  # g(2 - fg) over GF(2)
    return g


# ---------------------------------------------------------------- part A: definitions
d = [v2(n + 1) % 2 for n in range(NA + 1)]
check("".join(map(str, d[:21])) == "010001010100010001000", "d prefix against the source")
dprime = [d[n + 1] if (n + 1) % 2 else 0 for n in range(NA)]  # D' = sum n d_n X^(n-1)
Dint = sum(d[n] << n for n in range(NA))

# Lemma 1, first lines: XD = sum of X^m with v_2(m) odd; (XD)^2 = sum with v_2 even and >= 2; (1+X^2)(D + X D^2) = X
XD = (Dint << 1) & ((1 << NA) - 1)
check(XD == sum(1 << m for m in range(1, NA) if v2(m) % 2 == 1), "XD = sum over odd valuation")
XD2 = mul(XD, XD, NA)
check(XD2 == sum(1 << m for m in range(1, NA) if v2(m) % 2 == 0 and v2(m) > 0), "(XD)^2 = sum over even valuation >= 2")
check(XD ^ XD2 == sum(1 << m for m in range(2, NA, 2)), "XD + (XD)^2 = X^2/(1+X^2)")
D2 = mul(Dint, Dint, NA)
check(mul(0b101, Dint ^ (D2 << 1), NA) == 0b10, "(1+X^2)(D + X D^2) = X")

# U by Newton from the definition D(U) = X
U, have = 0b10, 2
while have < NA:
    have = min(2 * have, NA)
    err = compose(d, U, have) ^ 0b10
    U ^= mul(err, inverse_series(compose(dprime, U, have), have), have)
check(compose(d, U, NA) == 0b10, "D(U) = X mod X^NA (definition)")
check(U & 1 == 0, "u_0 = 0")
u_def = [(U >> n) & 1 for n in range(NA)]
said(f"A: U from the definition, {NA} terms, {sum(u_def)} ones")
check("".join(map(str, u_def[:41])) == "01000101000001000100000100000101000001000", "u prefix against the source")

# Lemma 1 recurrence, every n in range
check(u_def[1] == 1, "u_1 = 1")
check(all(u_def[2 * n] == 0 for n in range(NA // 2)), "u_2n = 0")
check(all(u_def[4 * n + 1] == u_def[2 * n - 1] for n in range(1, (NA - 1) // 4)), "u_(4n+1) = u_(2n-1), n >= 1")
check(all(u_def[4 * n + 3] == u_def[n] for n in range((NA - 3) // 4)), "u_(4n+3) = u_n")
# the n = 0 instance of the second rule would be false or meaningless: u_1 = 1
# equation (1) and the series identities of the proof
U2 = mul(U, U, NA)
U3 = mul(U2, U, NA)
mask = (1 << NA) - 1
check(((U3 << 2) ^ (U2 << 1) ^ U ^ (U << 2) ^ 0b10) & mask == 0, "(1)")
half = NA // 2
V = sum(u_def[2 * n + 1] << n for n in range(half))
V2 = mul(V, V, half)
V3, V4 = mul(V2, V, half), mul(V2, V2, half)
hm = (1 << half) - 1
Vsq_full = sum(u_def[2 * n + 1] << (2 * n) for n in range(half))  # V(X^2)
check(U == Vsq_full << 1, "U = X V(X^2)")
check(mul(V, V, half) == Vsq_full & hm, "V(X^2) = V^2 mod X^(NA/2)")
check(V == (1 ^ (V2 << 2) ^ (V4 << 3)) & hm, "V = 1 + X^2 V^2 + X^3 V^4")
E = (1 ^ V ^ (V << 1) ^ (V2 << 1) ^ (V3 << 2)) & hm
check(E == 0, "E = 0")
# formal identities with a random series W in place of V
import random

rng = random.Random(12345)
for _ in range(20):
    W = rng.getrandbits(600) | 1 if rng.random() < 0.5 else rng.getrandbits(600)
    s = 600
    sm = (1 << s) - 1
    W2 = mul(W, W, s)
    W3, W4 = mul(W2, W, s), mul(W2, W2, s)
    Ew = (1 ^ W ^ (W << 1) ^ (W2 << 1) ^ (W3 << 2)) & sm
    check(mul(1 ^ (W << 1), Ew, s) == (1 ^ W ^ (W2 << 2) ^ (W4 << 3)) & sm, "(1+XV)E = 1+V+X^2V^2+X^3V^4 (identity)")
    Uw = (W2 << 1) & sm
    Uw2 = mul(Uw, Uw, s)
    Uw3 = mul(Uw2, Uw, s)
    lhs = ((Uw3 << 2) ^ (Uw2 << 1) ^ Uw ^ (Uw << 2) ^ 0b10) & sm
    check(lhs == (mul(Ew, Ew, s) << 1) & sm, "left side of (1) = X E^2 for U = X V^2 (identity)")
# uniqueness in (1): the coefficient of X^n in X U^2 + X^2 U + X^2 U^3 uses only u_j with j < n
for _ in range(20):
    s = 300
    W = rng.getrandbits(s) & ~1
    n = rng.randrange(1, s)
    Wb = W ^ (rng.getrandbits(s) >> n << n)  # same coefficients below n
    def rhs(Y: int) -> int:
        Y2 = mul(Y, Y, s)
        return ((Y2 << 1) ^ (Y << 2) ^ (mul(Y2, Y, s) << 2)) & ((1 << s) - 1)
    check((rhs(W) ^ rhs(Wb)) & ((1 << (n + 1)) - 1) == 0, "(1) gives each coefficient from the earlier ones")
said("A: Lemma 1 (equation of D, (1), V, E, recurrence) done")

# ---------------------------------------------------------------- part B: recurrence to 2^B
SIZE = 1 << B
u = np.zeros(SIZE, dtype=np.uint8)
u[1] = 1
for k in range(1, B):
    n3 = np.arange((1 << k) + 3, 1 << (k + 1), 4, dtype=np.int64)
    u[n3] = u[n3 // 4]
    n1 = np.arange((1 << k) + 1, 1 << (k + 1), 4, dtype=np.int64)
    n1 = n1[n1 >= 5]
    u[n1] = u[n1 // 2 - 1]
check(u[:NA].tolist() == u_def, "recurrence array agrees with the definition below NA")
A = np.flatnonzero(u).tolist()
Aset = set(A)
said(f"B: u below 2^{B} from the recurrence, {len(A)} ones")
check(A[:23] == [1, 5, 7, 13, 17, 23, 29, 31, 37, 49, 55, 61, 65, 71, 77, 95, 101, 113, 119, 125, 127, 133, 145], "a prefix against the source")
check(all(a % 2 == 1 for a in A), "A is odd")

# Lemma 2 by enumeration of the words, all lengths <= B
P = {1: [1], 2: [3]}
for L in range(3, B):
    P[L] = [2 * v + 1 for v in P[L - 1]] + [4 * v for v in P[L - 2]]
lang = {(1 << L) - 1 for L in range(1, B + 1, 2)}
for L in range(1, B - 1):
    for x in P[L]:
        tail = 1
        while L + 1 + tail <= B:
            lang.add((2 * x << tail) + (1 << tail) - 1)
            tail += 2
check(lang == Aset, f"Lemma 2: language = A below 2^{B}")
# Lemma 2 by parsing runs, n < 2^20: remark after the lemma (blocks of zeros)
def by_blocks(n: int) -> bool:
    w = bin(n)[2:]
    runs = []
    i = 0
    while i < len(w):
        j = i
        while j < len(w) and w[j] == w[i]:
            j += 1
        runs.append((w[i], j - i))
        i = j
    if runs[-1][0] == "0" or runs[-1][1] % 2 == 0:
        return False
    zeros = [length for digit, length in runs if digit == "0"]
    if not zeros:
        return True
    return zeros[-1] % 2 == 1 and all(z % 2 == 0 for z in zeros[:-1])
lim = min(SIZE, 1 << 20)
check(all(by_blocks(n) == bool(u[n]) for n in range(1, lim)), "block description of A below 2^20")
# (2)
def starts_bad(n: int) -> bool:
    w = bin(n)[2:]
    rest = w[1:].lstrip("0")
    return rest.startswith("1010") or w.startswith("1010")
check(not any(starts_bad(a) for a in A), "(2)")
# (2) is not empty talk: such prefixes exist among all numbers, and e = 0 is covered by the first half
said("B: Lemma 2, block remark, (2) done")

# Lemma 3
F = [0, 1]
while len(F) < B + 5:
    F.append(F[-1] + F[-2])
for m in range(B):
    below = bisect_left(A, 1 << m)
    inside = bisect_left(A, 1 << (m + 1)) - below
    check(inside == F[m] + (-1) ** m, f"Lemma 3 count in [2^{m}, 2^{m + 1})")
    check(below == (F[m + 1] - 1 if m % 2 == 0 else F[m + 1]), f"Lemma 3 K_{m}")
    check(len(P.get(m, [])) == F[m] if 1 <= m < B else True, f"F_L words x of length {m}")
    check(sum(F[:m]) == F[m + 1] - 1, "sum of Fibonacci numbers")
K = [F[m + 1] - 1 if m % 2 == 0 else F[m + 1] for m in range(B + 1)]
# irrationality of c: 2 phi^q = L_q + F_q sqrt 5 with F_q > 0
Lq, Fq = 1, 1  # 2 phi = 1 + sqrt 5
for q in range(1, 200):
    check(Fq > 0 and Lq * Lq - 5 * Fq * Fq in (4, -4), "phi^q = (L + F sqrt 5)/2, F > 0")
    Lq, Fq = (Lq + 5 * Fq) // 2, (Lq + Fq) // 2
said("B: Lemma 3 done")

# section 3: gaps, (3)
zeros = np.flatnonzero(u == 0)
check(zeros[:28].tolist() == [0, 2, 3, 4, 6, 8, 9, 10, 11, 12, 14, 15, 16, 18, 19, 20, 21, 22, 24, 25, 26, 27, 28, 30, 32, 33, 34, 35], "b prefix against the source")
gaps = np.diff(zeros)
check(set(np.unique(gaps).tolist()) == {1, 2}, "gaps are 1 or 2")
S = np.flatnonzero(gaps == 2).tolist()
del gaps
formula = [a - j - 1 for j, a in enumerate(A)]
check(S == formula[: len(S)] and len(formula) - len(S) <= 1, "(3) S = {a_j - j - 1}")
check(all(x < y for x, y in zip(formula, formula[1:])), "(3) no value twice")
# a_j = n + O(n^c): j + 1 <= 2 F_(L+1) where L = bit length of n  (so <= 2 phi^2 n^c roughly); integer form
check(all(j + 1 <= F[max(a.bit_length(), 1) + 1] + 1 for j, a in enumerate(A)), "j + 1 <= F_(len+1) + 1 (j = O(a_j^c))")
said(f"B: section 3 done, |S| = {len(S)}")

# section 4: n_i = alpha k^(s i) + beta
for _ in range(200):
    k = rng.choice([3, 5, 6, 7, 10, 12])
    x = [rng.randrange(k) for _ in range(rng.randrange(0, 4))]
    y = [rng.randrange(k) for _ in range(rng.randrange(1, 4))]
    w = [rng.randrange(k) for _ in range(rng.randrange(0, 4))]
    val = lambda digits: sum(dg * k ** (len(digits) - 1 - p) for p, dg in enumerate(digits))
    s, t = len(y), len(w)
    alpha = k**t * (val(x) + Fraction(val(y), k**s - 1))
    beta = val(w) - Fraction(val(y) * k**t, k**s - 1)
    for i in range(6):
        check(val(x + y * i + w) == alpha * k ** (s * i) + beta, "n_i = alpha k^(si) + beta")
    check((alpha > 0) or all(dg == 0 for dg in x + y), "alpha > 0 unless x y is all zeros")

# section 5
recorded = [1, 1, 7, 15, 4, 10, 5, 30, 100, 0, 1, 125, 4, 395, 1424, 3866, 226, 1110, 432, 3733]  # typed from claims.toml, m = 3..22
least = {}
for m in range(1, B):
    p = bisect_left(S, 1 << m)
    if p == len(S) or p >= len(formula):
        break
    t = S[p] - (1 << m)
    least[m] = t
    j = p  # (3) is increasing, so S[p] = a_p - p - 1
    a = A[j]
    z = a - (1 << m)
    lo = bisect_left(A, 1 << m)
    i = j - lo
    check(lo == K[m], "K_m elements below 2^m")
    check(z == t + 1 + K[m] + i, f"(5) at m = {m}")
    if z < 1 << (m - 1):
        inside = [x - (1 << m) for x in A[lo:j]]
        check(all(zp in Aset or (zp & (zp + 1)) == 0 for zp in inside), f"z' in A or all ones, m = {m}")
        check(i <= bisect_left(A, z) + z.bit_length(), f"bound for i, m = {m}")
top = min(22, max(least))
check([least[m] for m in range(3, top + 1)] == recorded[: top - 2], f"least t for m = 3..{top} against claims.toml")
print("least t, m = 1..:", [least[m] for m in sorted(least)])
print("z >= 2^(m-1) at m =", [m for m in least if A[bisect_left(S, 1 << m)] - (1 << m) >= 1 << (m - 1)])
# general form of the step "its word is 1 0^e z', so z' in A or all ones": every element of A in (2^m, 2^m + 2^(m-1))
only_ones = 0
for m in range(1, B):
    lo, hi = bisect_left(A, 1 << m), bisect_left(A, (1 << m) + (1 << (m - 1)))
    for a in A[lo:hi]:
        zp = a - (1 << m)
        ok_a, ok_1 = zp in Aset, zp > 0 and (zp & (zp + 1)) == 0
        check(ok_a or ok_1, "1 0^e z' in A, e >= 1  =>  z' in A or z' all ones")
        only_ones += ok_1 and not ok_a
print("elements with z' all ones but not in A:", only_ones)
# T_m not empty: the word 1 0^e 1^(m-e-2) 0 1
first_ok = {}
for e in (2, 4, 6, 8):
    good_from = None
    for m in range(e + 3, B):
        zz = (((1 << (m - e - 2)) - 1) << 2) | 1
        a = (1 << m) + zz
        check(a in Aset, "1 0^e 1..1 0 1 is in A")
        check(1 << (m - e - 1) <= zz < 1 << (m - e), "size of z in the non-emptiness step")
        j = bisect_left(A, a)
        t = a - j - 1 - (1 << m)
        if 0 <= t < 1 << (m - e):
            good_from = m if good_from is None else good_from
        else:
            good_from = None
    first_ok[e] = good_from
print("non-emptiness step holds from m = (by e):", first_ok)
said("B: sections 4, 5 done")
print("FAILS:", FAILS if FAILS else "none")
raise SystemExit(1 if FAILS else 0)
