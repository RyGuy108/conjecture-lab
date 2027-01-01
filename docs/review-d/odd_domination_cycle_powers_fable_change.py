"""Task J2a, item 1: section 6 of odd_domination_cycle_powers/PROOF.md (Theorem D and the new remark).

Everything is computed from the definitions in STATEMENT.md / PROOF.md with exact integer arithmetic.
Nothing is imported from the repository.

Checked for every k in 1..KMAX:
  a. q (q(0) = 1, q(1..2k) = 0, q(j) + q(j+k) + q(j+k+1) + q(j+2k+1) even) is continued to the right and to
     the left; its least period P is found by brute force (first return of the window of 2k + 1 values, searched
     far beyond 2k(k+1), and confirmed on a long stretch of the sequence).
  b. The least N >= 1 with f | 1 + x^N, f = 1 + x^k + x^(k+1) + x^(2k+1), by polynomial arithmetic over F_2
     (x^N mod f == 1), searched far beyond 2k(k+1).  P == N == 2k(k+1).
  c. The triangular claim: E^(-i) q is 1 at place i and 0 at places i+1..2k (i = 0..2k); the windows of
     q, Eq, ..., E^(2k) q on places 0..2k have rank 2k + 1.
  d. n = 2k(k+1): D = {j mod n : q(j) = 1}.  G(n, k) is built from its definition (u ~ v iff u - v mod n is in
     k+1..n-k-1) and |N[v] & D| is odd for every v.  Also: f is its own reciprocal, D f = 0 in R, D A = J,
     d = L, e = K, v2(n) = v2(K) + 1, |D| = n/2, least cyclic period of D is n.
For small (n, k), all n with 2k + 2 <= n <= NMAX:
  e. every odd dominating set of G(n, k) (all of them, by elimination over F_2, cross-checked by brute force
     over all subsets for n <= 14) satisfies the recurrence round the cycle, and its least cyclic period divides
     2k(k+1).  This is what "largest period" needs.
"""

import sys
from math import gcd

KMAX = 30
NMAX = 26
checks = 0
fails = []


def need(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)
        print("FAIL:", msg)


def polymod(a, f):
    df = f.bit_length() - 1
    while a.bit_length() - 1 >= df and a:
        a ^= f << (a.bit_length() - 1 - df)
    return a


def v2(m):
    c = 0
    while m % 2 == 0:
        m //= 2
        c += 1
    return c


def least_cyclic_period(bits, n):
    for p in range(1, n + 1):
        if n % p == 0 and all(bits[j] == bits[(j + p) % n] for j in range(n)):
            return p


def solutions(rows, rhs, n):
    """All x with rows x = rhs over F_2 (rows as bitmasks); returns (particular, kernel basis) or None."""
    piv = {}
    for i, row in enumerate(rows):
        r = row | ((rhs >> i) & 1) << n
        for p, q in piv.items():
            if r >> p & 1:
                r ^= q
        low = r & ((1 << n) - 1)
        if not low:
            if r:
                return None
            continue
        p = low.bit_length() - 1
        for o in piv:
            if piv[o] >> p & 1:
                piv[o] ^= r
        piv[p] = r
    x = sum(1 << p for p, q in piv.items() if q >> n & 1)
    ker = [1 << fr | sum(1 << p for p, q in piv.items() if q >> fr & 1) for fr in range(n) if fr not in piv]
    return x, ker


def closed_nbhds(n, k):
    out = []
    for v in range(n):
        m = 1 << v
        for u in range(n):
            if k + 1 <= (u - v) % n <= n - k - 1:
                m |= 1 << u
        out.append(m)
    return out


for k in range(1, KMAX + 1):
    M = 2 * k * (k + 1)
    w = 2 * k + 1
    # a. the sequence, to the right and to the left, as a dict
    span_r = 6 * M + 4 * w
    q = {0: 1}
    for j in range(1, w):
        q[j] = 0
    for j in range(0, span_r):
        q[j + w] = (q[j] + q[j + k] + q[j + k + 1]) % 2
    for j in range(-1, -(2 * M + 2 * w) - 1, -1):
        q[j] = (q[j + k] + q[j + k + 1] + q[j + w]) % 2
    for j in range(-(2 * M + 2 * w), span_r):  # the defining relation, everywhere it is computed
        if (q[j] + q[j + k] + q[j + k + 1] + q[j + w]) % 2:
            need(False, f"k={k}: recurrence broken at {j}")
            break
    start = tuple(q[j] for j in range(w))
    P = None
    for p in range(1, 4 * M + 1):
        if tuple(q[j + p] for j in range(w)) == start:
            P = p
            break
    need(P == M, f"k={k}: least period {P}, expected {M}")
    need(all(q[j] == q[j + M] for j in range(-(2 * M + 2 * w), span_r + w - M)), f"k={k}: M is not a period on the stretch")
    # no smaller shift works on a long stretch either (second brute force, not through the window)
    smaller = [p for p in range(1, M) if all(q[j] == q[j + p] for j in range(0, 3 * M))]
    need(smaller == [], f"k={k}: smaller periods {smaller[:3]}")
    # b. least N with f | 1 + x^N
    f = 1 | 1 << k | 1 << (k + 1) | 1 << w
    N, xp = None, 1
    for e in range(1, 4 * M + 1):
        xp = polymod(xp << 1, f)
        if xp == 1:
            N = e
            break
    need(N == M, f"k={k}: least N with f | 1+x^N is {N}, expected {M}")
    need(polymod((1 << M) | 1, f) == 0, f"k={k}: f does not divide 1+x^(2k(k+1))")
    # c. triangular shape and independence
    for i in range(w):
        need(q[i - i] == 1 and all(q[j - i] == 0 for j in range(i + 1, w)), f"k={k}: triangular claim, i={i}")
    rows = [sum(q[j + i] << j for j in range(w)) for i in range(w)]  # windows of E^i q
    top = {}
    for v in rows:
        while v and v.bit_length() in top:
            v ^= top[v.bit_length()]
        if v:
            top[v.bit_length()] = v
    need(len(top) == w, f"k={k}: q, Eq, ..., E^(2k)q have rank {len(top)}")
    # d. the remark
    n = M
    K, L = (k, k + 1) if k % 2 == 0 else (k + 1, k)
    need(n >= 2 * k + 2, f"k={k}: n < 2k+2")
    need(gcd(n, L) == L and gcd(n, K) == K, f"k={k}: d, e")
    need(v2(n) == v2(K) + 1, f"k={k}: v2(n)")
    frev = sum(1 << (w - i) for i in range(w + 1) if f >> i & 1)
    need(frev == f, f"k={k}: f is not self-reciprocal")
    bits = [q[j] for j in range(n)]
    Dmask = sum(b << j for j, b in enumerate(bits))
    full = (1 << n) - 1

    def rot(s, by):
        by %= n
        return ((s << by) | (s >> (n - by))) & full

    Df = Dmask ^ rot(Dmask, k) ^ rot(Dmask, k + 1) ^ rot(Dmask, w)
    need(Df == 0, f"k={k}: D f != 0 in R")
    # A = (1+x^k)(1+x^(k+1))/(1+x) = (1 + x + ... + x^(k-1))(1 + x^(k+1))
    DA = 0
    for i in range(k):
        DA ^= rot(Dmask, i) ^ rot(Dmask, i + k + 1)
    need(DA == full, f"k={k}: D A != J")
    cl = closed_nbhds(n, k)
    need(all(bin(m & Dmask).count("1") % 2 == 1 for m in cl), f"k={k}: D is not odd dominating in G({n},{k})")
    need(bin(Dmask).count("1") == n // 2, f"k={k}: |D| != n/2")
    need(least_cyclic_period(bits, n) == n, f"k={k}: cyclic period of D")

# e. all odd dominating sets of G(n, k), small n
count_sets = 0
largest = {}
for n in range(4, NMAX + 1):
    for k in range(1, (n - 2) // 2 + 1):
        cl = closed_nbhds(n, k)
        full = (1 << n) - 1
        ans = solutions(cl, full, n)
        need(ans is not None, f"n={n},k={k}: no odd dominating set")
        x0, ker = ans
        if len(ker) > 16:
            need(False, f"n={n},k={k}: solution space too large for this program")
            continue
        sets = {x0}
        for b in ker:
            sets |= {s ^ b for s in sets}
        if n <= 14:  # brute force over all subsets, from the definition only
            brute = {D for D in range(1 << n) if all(bin(m & D).count("1") % 2 for m in cl)}
            need(brute == sets, f"n={n},k={k}: elimination and brute force differ")
        M = 2 * k * (k + 1)
        for D in sets:
            count_sets += 1
            bits = [D >> j & 1 for j in range(n)]
            ok = all((bits[j] + bits[(j + k) % n] + bits[(j + k + 1) % n] + bits[(j + 2 * k + 1) % n]) % 2 == 0 for j in range(n))
            p = least_cyclic_period(bits, n)
            if not ok or M % p:
                need(False, f"n={n},k={k}: set {D:b} recurrence {ok}, period {p}")
                break
            largest[k] = max(largest.get(k, 0), p)
        checks += 1
# n <= 2k + 1: no edges, the only odd dominating set is everything (period 1)
for n in range(1, 12):
    for k in range((n - 1 + 1) // 2, n):
        if n <= 2 * k + 1:
            edges = [(u, v) for u in range(n) for v in range(n) if u != v and k + 1 <= (u - v) % n <= n - k - 1]
            need(edges == [], f"n={n},k={k}: edges for n <= 2k+1")

print(f"k = 1..{KMAX}: least period of q, least N with f | 1+x^N, both = 2k(k+1); triangular claim; rank; remark for n = 2k(k+1)")
print(f"n = 4..{NMAX}, all k with n >= 2k+2: {count_sets} odd dominating sets, all satisfy the recurrence, period | 2k(k+1)")
print("largest least period seen per k (n <= %d):" % NMAX, {k: (v, 2 * k * (k + 1)) for k, v in sorted(largest.items())})
print(f"{checks} checks, {len(fails)} failed")
print("OK" if not fails else "FAIL")
sys.exit(0 if not fails else 1)
