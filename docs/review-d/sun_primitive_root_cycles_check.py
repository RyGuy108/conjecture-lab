"""Account D review, 2026-12-22: separate checks for PROOF.md of sun_primitive_root_cycles.

Written from PROOF.md (Parts A, C, D, E), not from verify_proof.py. Exact integers and Fractions,
except part 5, which is a floating-point sanity test and proves nothing.

  1. Part A: the two exponent orders for a0 = 0, for 4 <= n <= 4000.
  2. Part C2 (r <= 7) and C3 (r >= 8): the constants, recomputed.
  3. Part D: the per-q criterion re-implemented; the list of q < 8100 where it fails must be the
     52 values of PROOF.md. For q <= --brute (default 400) a direct search over every (k, a)
     confirms that the criterion never holds when (C6)-(C10) have an integer solution.
  4. Part E: for the exceptional q <= --cycles (default 200; 4621 for all 52), every a0 in F_q:
     a Hamilton cycle found by this script's own search and checked with this script's own field
     arithmetic; (11, 2) has none (exhaustive).
  5. B3(b) twisted-sum bound, numerically, for a few prime q.

Run from the repo root:
  uv run python docs/review-d/sun_primitive_root_cycles_check.py [--cycles 4621] [--brute 400]
"""
from __future__ import annotations

import cmath
import random
import sys
from fractions import Fraction as F
from itertools import combinations, product
from math import gcd, isqrt

EXCEPTIONAL = [int(t) for t in """8 9 11 13 16 19 23 25 27 29 31 37 41 43 49 61 67 71 73 79 103
121 127 131 139 151 157 169 181 211 241 271 331 337 361 421 463 547 571 631 661 691 841 991 1051
1321 1471 1681 2311 2731 3571 4621""".split()]
PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23]


def prime_factors(m: int) -> list[int]:
    out, d = [], 2
    while d * d <= m:
        if m % d == 0:
            out.append(d)
            while m % d == 0:
                m //= d
        d += 1
    return out + ([m] if m > 1 else [])


def as_prime_power(q: int):
    ps = prime_factors(q)
    if q < 2 or len(ps) != 1:
        return None
    k = 0
    while q > 1:
        q //= ps[0]
        k += 1
    return ps[0], k


def theta(ps) -> F:
    t = F(1)
    for p in ps:
        t *= F(p - 1, p)
    return t


# --- 1. Part A ---------------------------------------------------------------------------
def part_a(n_hi: int = 4000) -> None:
    for n in range(4, n_hi + 1):
        if n % 2 == 0:
            cyc = [(-k) % n if k % 2 == 0 else k for k in range(n)]
        elif n >= 7:
            y = [(1 + m) % n if j == 0 else (-m) % n for m in range((n + 1) // 2) for j in (0, 1)][:n]
            cyc = y[:4] + y[:3:-1]
        else:
            continue
        assert sorted(cyc) == list(range(n)), n
        assert all(gcd(cyc[i] + cyc[(i + 1) % n], n) == 1 for i in range(n)), n
    print(f"1. Part A: a0 = 0 orders are Hamilton cycles for every n in 4..{n_hi} (odd n from 7)")


# --- 2. Part C ---------------------------------------------------------------------------
def c1_margin(r: int, n_lo: int, sieve: bool):
    """(lhs, rhs) of the final inequality of C1 for omega(n) = r and n >= n_lo, or None if a
    hypothesis of C1 (c0 <= 1/2, theta1 > alpha0) fails."""
    th_lo = theta(PRIMES[:r])
    root = isqrt(n_lo + 1)
    root += root * root < n_lo + 1                      # ceil(sqrt(n_lo + 1)) >= sqrt(q) at n_lo
    if sieve:                                           # E = two smallest primes, S = the rest
        d_lo = 1 - sum(F(1, p) for p in PRIMES[2:r])
        assert d_lo > 0
        delta_lo, k_hi = d_lo / 3, 4 * (F(r - 3) / d_lo + 2) - 1
    else:                                               # E = P
        delta_lo, k_hi = th_lo, F(2**r - 1)
    u0 = (k_hi * root + 1) / n_lo
    c0 = 1 / (delta_lo * n_lo)
    if c0 > F(1, 2):
        return None
    alpha0 = (u0 + c0) / (1 + u0 - c0)
    th1 = th_lo - F(1, n_lo)
    if th1 <= alpha0:
        return None
    m = min((th1 - alpha0) * (1 - th1), ((1 - alpha0) / 2) ** 2)
    return m * ((1 - c0) ** 2 - u0**2), u0**2 * alpha0


def part_c() -> None:
    primorial = {r: 1 for r in range(1, 9)}
    for r in primorial:
        for p in PRIMES[:r]:
            primorial[r] *= p
    rows = {1: False, 2: False, 3: False, 4: True, 5: True, 6: True, 7: False}
    for q0 in (8100, 8000, 7000):
        ok = {}
        for r, sieve in rows.items():
            n_lo = max(q0 - 1, primorial[r] - 1)        # n >= q0 - 1 and n >= primorial(r)
            got = c1_margin(r, n_lo, sieve)
            ok[r] = got is not None and got[0] > got[1]
            if q0 == 8100:
                assert ok[r], r
                if r == 5:
                    print(f"2. C2 at Q0 = 8100, r = 5: {float(got[0]):.5f} > {float(got[1]):.5f}")
        print(f"   C2 rows hold for Q0 = {q0}: {ok}")
    plain5 = c1_margin(5, 8099, False)
    assert plain5 is None or plain5[0] <= plain5[1]
    print("   r = 5 with E = P at n_lo = 8099 fails, as PROOF.md says")

    # C3, r >= 8, E = P
    g = [F((p - 1) ** 2, 4 * p) for p in PRIMES]
    assert all(x < y for x, y in zip(g, g[1:])) and g[3] > 1
    prod8 = F(1)
    for x in g[:8]:
        prod8 *= x
    assert prod8 > F(43, 10)
    p8 = primorial[8]
    assert p8 == 9699690
    q_over_n = F(p8 + 1, p8)
    l_over_phi_sq = F(10, 43) * q_over_n                # (L/phi)^2 < this
    u_sq = F(4**8, p8) * q_over_n                       # (L/n)^2 <= this
    assert u_sq < F(677, 100000)
    t = F(43, 10) * 4**8                                # theta^2 n > t, so phi > t
    assert t > 281804
    kappa_hi = F(4823, 10000)                           # claim: alpha <= kappa phi, kappa < 0.4823
    # (L/phi + 1/(theta phi)) / (1 - 1/phi) < kappa_hi; squares compared to stay exact
    need = kappa_hi * (1 - 1 / t) - 1 / t               # must exceed L/phi
    assert need > 0 and need**2 > l_over_phi_sq
    low = (1 - kappa_hi - 1 / t) * (1 - kappa_hi) / 2   # ab >= low * phi * n
    assert low > F(1339, 10000)
    lhs, rhs = low * ((1 - 1 / t) ** 2 - u_sq), u_sq * kappa_hi
    assert lhs > rhs
    print(f"   C3: prod g = {float(prod8):.4f} > 4.3; ab((1-c)^2-u^2) > {float(lhs):.5f} phi n,"
          f" u^2 k n < {float(rhs):.5f} phi n")


# --- 3. Part D ---------------------------------------------------------------------------
def sieve_data(q: int, eps: int):
    n = q - 1
    ps = prime_factors(n)
    phi = n
    for p in ps:
        phi = phi // p * (p - 1)
    deg = phi - 1 - eps
    root = F(isqrt(256 * q - 1) + 1, 16)                # the rational bound of Part D
    assert root * root >= q
    alpha_max, ratio = n, None
    for mask in product((0, 1), repeat=len(ps)):
        s = [p for p, bit in zip(ps, mask) if bit]
        e = [p for p, bit in zip(ps, mask) if not bit]
        big = 1 - sum(F(1, p) for p in s)
        if big <= 0:
            continue
        delta = theta(e) * big
        if delta * n <= 2:
            continue
        kk = 2 ** len(e) * (F(len(s) - 1) / big + 2) - 1 if s else F(2 ** len(e) - 1)
        lam = kk * root + 1
        bound = n * (1 + delta * lam) / (delta * n - eps + delta * lam)       # (C7)
        alpha_max = min(alpha_max, bound.numerator // bound.denominator)
        rr = ((delta * n - eps) / (delta * lam)) ** 2
        ratio = rr if ratio is None or rr > ratio else ratio
    c10 = []
    for size in range(len(ps) + 1):
        for e in combinations(ps, size):
            th, le = theta(e), (2 ** len(e) - 1) * root + 1
            c10.append((th, le))
            # (C9): deg n <= th (n - alpha)(n + le)  =>  alpha <= n - deg n / (th (n + le))
            lb = F(deg * n) / (th * (n + le))
            alpha_max = min(alpha_max, n - (lb.numerator + lb.denominator - 1) // lb.denominator)
    return n, deg, alpha_max, ratio, c10


def criterion(q: int, eps: int = 1) -> bool:
    """Part D as written: True if every a is killed."""
    n, deg, alpha_max, ratio, c10 = sieve_data(q, eps)
    k = alpha_max - 1
    for a in range(max(1, deg + 1 - k), n // 2 + 1):
        b = n - a - k
        if ratio is not None and b > 0 and ratio * a * b > (a + k) * (n - a):
            continue
        for th, le in c10:
            gap = deg * n - th * (a + k) * n
            if gap > 0 and gap * gap * a > th * th * le * le * (n - deg - 1) * (a + k) * (n - a):
                break
        else:
            return False
    return True


def has_solution(q: int, eps: int = 1) -> bool:
    """Direct search: is there (k, a, b) with k <= alpha_max - 1 meeting (C6), (C8), (C10)?"""
    n, deg, alpha_max, ratio, c10 = sieve_data(q, eps)
    for k in range(0, alpha_max):
        for a in range(max(1, deg + 1 - k), (n - k) // 2 + 1):
            b = n - a - k
            if b < a:
                continue
            if ratio is not None and ratio * a * b > (a + k) * (b + k):
                continue                                                       # (C8) violated
            for th, le in c10:
                gap = a * deg * n - th * a * (a + k) * n
                if gap > 0 and gap * gap > th * th * le * le * a * b * (a + k) * (b + k):
                    break                                                      # (C10) violated
            else:
                return True
    return False


def part_d(brute: int) -> None:
    qs = [q for q in range(8, 8100) if as_prime_power(q)]
    fails = [q for q in qs if not criterion(q)]
    assert fails == EXCEPTIONAL, (sorted(set(fails) ^ set(EXCEPTIONAL)))
    fails0 = [q for q in qs if not criterion(q, eps=0)]
    print(f"3. Part D: criterion fails for exactly the 52 listed q among {len(qs)} prime powers"
          f" in [8, 8099]; with eps = 0 it fails for {len(fails0)}")
    assert set(fails0) <= set(fails)
    small = [q for q in qs if q <= brute]
    solvable = [q for q in small if has_solution(q)]
    assert set(solvable) <= set(EXCEPTIONAL), sorted(set(solvable) - set(EXCEPTIONAL))
    print(f"   direct (k, a) search for q <= {brute}: solutions exist for {len(solvable)} q, all"
          f" among the listed ones ({len([q for q in small if q in EXCEPTIONAL])} listed there)")


# --- 4. Part E ---------------------------------------------------------------------------
class Field:
    """F_q with elements 0..q-1. Prime q: integers mod q. q = p^k: coefficient tuples of
    polynomials mod an irreducible f found here by trial division, coded in base p."""

    def __init__(self, q: int) -> None:
        self.q = q
        self.p, self.k = as_prime_power(q)
        if self.k > 1:
            self.f = self._irreducible()
        n = q - 1
        rs = prime_factors(n)
        self.primitive = [False] * q
        for z in range(1, q):
            self.primitive[z] = all(self.power(z, n // r) != 1 for r in rs)
        assert sum(self.primitive) == sum(1 for j in range(1, n + 1) if gcd(j, n) == 1)

    def _poly(self, code: int, length: int) -> list[int]:
        return [(code // self.p**i) % self.p for i in range(length)]

    def _irreducible(self) -> list[int]:
        p, k = self.p, self.k

        def divides(d: list[int], f: list[int]) -> bool:      # monic d divides monic f?
            rem = f[:]
            for i in range(len(rem) - 1, len(d) - 2, -1):
                c = rem[i]
                if c:
                    for j, dj in enumerate(d):
                        rem[i - len(d) + 1 + j] = (rem[i - len(d) + 1 + j] - c * dj) % p
            return not any(rem)

        for low in range(p**k):
            f = self._poly(low, k) + [1]
            if not any(divides(self._poly(c, m) + [1], f)
                       for m in range(1, k // 2 + 1) for c in range(p**m)):
                return f
        raise AssertionError

    def add(self, a: int, b: int) -> int:
        if self.k == 1:
            return (a + b) % self.q
        return sum(((x + y) % self.p) * self.p**i
                   for i, (x, y) in enumerate(zip(self._poly(a, self.k), self._poly(b, self.k))))

    def mul(self, a: int, b: int) -> int:
        if self.k == 1:
            return a * b % self.q
        p, k = self.p, self.k
        out = [0] * (2 * k - 1)
        for i, x in enumerate(self._poly(a, k)):
            if x:
                for j, y in enumerate(self._poly(b, k)):
                    out[i + j] = (out[i + j] + x * y) % p
        for i in range(2 * k - 2, k - 1, -1):
            c = out[i]
            if c:
                for j in range(k + 1):
                    out[i - k + j] = (out[i - k + j] - c * self.f[j]) % p
        return sum(c * p**i for i, c in enumerate(out[:k]))

    def power(self, a: int, e: int) -> int:
        r = 1
        while e:
            if e & 1:
                r = self.mul(r, a)
            a = self.mul(a, a)
            e >>= 1
        return r


def hamilton_order(n: int, good: list[bool], rng: random.Random):
    """Vertices 0..n-1, i ~ j iff i != j and good[(i + j) % n]. Rotation-extension."""
    full = (1 << n) - 1
    base = sum(1 << t for t in range(n) if good[t])
    nbr = [(((base >> i) | (base << (n - i))) & full) & ~(1 << i) for i in range(n)]

    def some_bit(mask: int) -> int:
        cut = rng.randrange(n)
        hi = mask >> cut
        low = hi & -hi if hi else mask & -mask
        return low.bit_length() - 1 + (cut if hi else 0)

    for _ in range(20):
        path = [rng.randrange(n)]
        seen = 1 << path[0]
        where = {path[0]: 0}
        for _ in range(80 * n + 500):
            end = path[-1]
            free = nbr[end] & ~seen
            if free:
                v = some_bit(free)
                where[v] = len(path)
                path.append(v)
                seen |= 1 << v
            elif len(path) == n and nbr[end] >> path[0] & 1:
                return path
            else:
                back = nbr[end] & seen & ~(1 << path[-2]) if len(path) > 1 else 0
                if not back or rng.random() < 0.1:
                    path.reverse()
                else:
                    i = where[some_bit(back)]
                    path[i + 1:] = path[:i:-1]
                for j, v in enumerate(path):
                    where[v] = j
    return None


def part_e(q_max: int) -> None:
    rng = random.Random(20261222)
    # (11, 2): no Hamilton cycle, by exhaustive search with integers mod 11
    prim11 = {z for z in range(1, 11) if all(pow(z, 10 // r, 11) != 1 for r in (2, 5))}
    nb = {x: [y for y in range(1, 11) if y != x and (2 + x * y) % 11 in prim11] for x in range(1, 11)}
    assert set(nb[2]) == set(nb[9]) == {3, 8}

    def extend(path: list[int]) -> bool:
        if len(path) == 10:
            return path[0] in nb[path[-1]]
        return any(extend(path + [y]) for y in nb[path[-1]] if y not in path)

    assert not extend([1])
    done = 0
    for q in [x for x in EXCEPTIONAL if x <= q_max]:
        fld = Field(q)
        n = q - 1
        gen = next(z for z in range(1, q) if fld.primitive[z])
        powers = [1]
        for _ in range(n - 1):
            powers.append(fld.mul(powers[-1], gen))
        assert sorted(powers) == list(range(1, q))
        for a0 in range(q):
            if (q, a0) == (11, 2):
                continue
            good = [fld.primitive[fld.add(a0, powers[t])] for t in range(n)]
            order = hamilton_order(n, good, rng)
            assert order is not None, (q, a0)
            cyc = [powers[i] for i in order]
            assert sorted(cyc) == list(range(1, q)), (q, a0)
            assert all(fld.primitive[fld.add(a0, fld.mul(cyc[i], cyc[(i + 1) % n]))]
                       for i in range(n)), (q, a0)
            done += 1
        print(f"   q = {q}: Hamilton cycle checked for every a0" + (" except 2" if q == 11 else ""),
              flush=True)
    print(f"4. Part E: {done} pairs (q, a0) checked for exceptional q <= {q_max};"
          " G(11, 2) has no Hamilton cycle")


# --- 5. B3(b), floating point, evidence only -----------------------------------------------
def part_b3() -> None:
    worst = 0.0
    for q in (31, 43, 61, 211):
        n = q - 1
        ps = prime_factors(n)
        g = next(z for z in range(2, q) if all(pow(z, n // r, q) != 1 for r in ps))
        log = {pow(g, t, q): t for t in range(n)}
        for mask in product((0, 1), repeat=len(ps)):
            s = [p for p, bit in zip(ps, mask) if bit]
            e = [p for p, bit in zip(ps, mask) if not bit]
            big = 1 - sum(F(1, p) for p in s)
            if big <= 0:
                continue
            delta = float(theta(e) * big)
            kk = 2 ** len(e) * (float(len(s) - 1) / float(big) + 2) - 1 if s else 2 ** len(e) - 1

            def ind(x: int, primes) -> int:
                return int(x != 0 and all(log[x] % p for p in primes))

            def w(x: int) -> int:
                return sum(ind(x, e + [p]) for p in s) - (len(s) - 1) * ind(x, e) if s else ind(x, e)

            assert all(w(x) <= ind(x, ps) for x in range(q))
            assert abs(sum(w(x) for x in range(q)) - delta * n) < 1e-9
            for a0 in (1, g, q - 1, pow(g, 2, q)):
                for j in range(1, n):
                    tw = abs(sum(w((a0 + u) % q) * cmath.exp(2j * cmath.pi * j * log[u] / n)
                                 for u in range(1, q)))
                    worst = max(worst, tw / (delta * (kk * q**0.5 + 1)))
    assert worst <= 1 + 1e-9
    print(f"5. B3(b), numerically: largest |twisted sum| / (delta L) seen = {worst:.4f} (<= 1)")


if __name__ == "__main__":
    args = sys.argv[1:]
    cyc_max = int(args[args.index("--cycles") + 1]) if "--cycles" in args else 200
    brute = int(args[args.index("--brute") + 1]) if "--brute" in args else 400
    part_a()
    part_c()
    part_d(brute)
    part_b3()
    part_e(cyc_max)
    print("ok")
