#!/usr/bin/env python3
"""Reviewer's separate checker for problems/a303933_opan_six_primes (account D review).

Own code, Python integers only (no floats, no division operator), no imports from problems/.
It reads the problem's recorded DATA (result.json, data/*.gz) but none of its code.

    python3 docs/review-d/a303933_opan_six_primes_check.py            # quick part (about 1 min)
    python3 docs/review-d/a303933_opan_six_primes_check.py --k5       # + a(5) with no exponent cap
    python3 docs/review-d/a303933_opan_six_primes_check.py --slice1   # + six primes, 3^1 || N
    python3 docs/review-d/a303933_opan_six_primes_check.py --sieve N  # + recount N recorded intervals
    python3 docs/review-d/a303933_opan_six_primes_check.py --record PATH   # another result.json

What the quick part checks
 1. Definition. For every odd N < 60000: "N abundant and every proper divisor deficient"
    (all divisors enumerated) agrees with the reduced test "sigma(N) > 2N and sigma(N/p) < 2N/p
    for every prime p | N", and the numbers found start as OEIS A006038 does.
 2. a(3) = 8 and a(4) = 576 by this file's enumerator with no exponent cap (every exponent loop
    ends by an abundant prefix or by the window test, reaching the safety cap is an error),
    against a second enumerator that uses plain exponent caps and no window test, and against
    the lists of OEIS A188439 (row 3 in full, last term of row 4).
 3. The window witness: N = 3^51 5^5 17^7 251 570407 3235871116301 is primitive abundant, its
    six bases are prime (trial division), 3^50 with the same cofactor is deficient, and its
    cofactor R satisfies the window inequalities L < h(R) < U_E, h(R/t) < V_E for every
    E = 2..51, so no sound stop test for the prime 3 can answer "none" at any E <= 51.
 4. Every six-prime odd primitive abundant number is divisible by 3.
 5. The record: all 7181 witnesses are re-tested, their classes recomputed, the slice sums and
    the lower bound recomputed, and the difference from Liddy's value recomputed.
The optional parts recount a(5) (3913172) and the slice 3^1 || N for six primes (22110180)
with the same enumerator, and recount recorded prime intervals with a plain segmented sieve.

Exit status 0 only if every requested check passes.
"""

from __future__ import annotations

import gzip
import json
import sys
from array import array
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROB = ROOT / "problems" / "a303933_opan_six_primes"

LIDDY = 59687996404445          # Liddy 2018, unverified by its own author (OEIS A303933 comment)
A6_38_ROW3 = [945, 1575, 2205, 7425, 78975, 131625, 342225, 570375]     # OEIS A188439, row 3
ROW4_LAST = 970969744245403125                                           # 3^10 5^5 17^4 251^2
A006038_START = [945, 1575, 2205, 3465, 4095, 5355, 5775, 5985, 6435, 6825, 7245, 7425, 8085]


class CheckFailed(Exception):
    pass


def need(cond: bool, msg: str) -> None:
    if not cond:
        raise CheckFailed(msg)


# ----------------------------------------------------------------------------- primes

class Table:
    """Odd-only sieve up to `limit`, with block counts for pi(x)."""

    BLOCK = 1 << 15

    def __init__(self, limit: int, list_limit: int) -> None:
        self.limit = limit
        half = limit // 2 + 1                      # index i <-> 2i + 1
        sv = bytearray([1]) * half
        sv[0] = 0
        for i in range(1, isqrt(limit) // 2 + 1):
            if sv[i]:
                p = 2 * i + 1
                start = (p * p) // 2
                sv[start::p] = bytes(len(range(start, half, p)))
        self.sv = sv
        cum = array("Q", [0])
        tot = 0
        for b in range(0, half, self.BLOCK):
            tot += sv.count(1, b, min(half, b + self.BLOCK))
            cum.append(tot)
        self.cum = cum
        self.primes = array("Q", (2 * i + 1 for i in range(1, min(half, list_limit // 2 + 1)) if sv[i]))
        self.list_limit = list_limit

    def is_prime(self, n: int) -> bool:
        if n < 3 or n % 2 == 0:
            return n == 2
        return bool(self.sv[n // 2])

    def pi_odd(self, x: int) -> int:
        """Number of odd primes <= x (x <= limit)."""
        if x < 3:
            return 0
        i = (x - 1) // 2                           # last index with 2i + 1 <= x
        b = i // self.BLOCK
        return self.cum[b] + self.sv.count(1, b * self.BLOCK, i + 1)


MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
MR_LIMIT = 3317044064679887385961981   # Sorenson-Webster: the first 13 prime bases decide below this


def is_prime_mr(n: int) -> bool:
    need(n < MR_LIMIT, f"{n} is beyond the range of the deterministic test")
    if n < 2:
        return False
    for p in MR_BASES:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in MR_BASES:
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


def is_prime_trial(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


# ----------------------------------------------------------------------------- definition

def sig(p: int, e: int) -> int:
    return (p ** (e + 1) - 1) // (p - 1)


def sigma_n(fac: list[tuple[int, int]]) -> tuple[int, int]:
    s = n = 1
    for p, e in fac:
        s *= sig(p, e)
        n *= p**e
    return s, n


def is_opan_fac(fac: list[tuple[int, int]]) -> bool:
    """N abundant and N/p deficient for every prime p | N (exact; a perfect value is an error)."""
    s, n = sigma_n(fac)
    need(s != 2 * n, "perfect number met")
    if s < 2 * n:
        return False
    for i, (p, e) in enumerate(fac):
        g = fac[:i] + ([(p, e - 1)] if e > 1 else []) + fac[i + 1:]
        s2, n2 = sigma_n(g)
        need(s2 != 2 * n2, "perfect divisor met")
        if s2 > 2 * n2:
            return False
    return True


def check_definition(bound: int = 60000) -> list[int]:
    """All divisors, straight from the definition, against the reduced test."""
    sigma = [0] * bound
    for d in range(1, bound):
        for mlt in range(d, bound, d):
            sigma[mlt] += d
    divs: list[list[int]] = [[] for _ in range(bound)]
    for d in range(1, bound):
        for mlt in range(2 * d, bound, d):
            divs[mlt].append(d)                     # proper divisors
    found = []
    for n in range(1, bound, 2):
        by_def = sigma[n] > 2 * n and all(sigma[d] < 2 * d for d in divs[n])
        # the second convention: abundant with no abundant proper divisor
        by_def2 = sigma[n] > 2 * n and all(sigma[d] <= 2 * d for d in divs[n])
        fac, m, p = [], n, 3
        while p * p <= m:
            if m % p == 0:
                e = 0
                while m % p == 0:
                    m //= p
                    e += 1
                fac.append((p, e))
            p += 2
        if m > 1:
            fac.append((m, 1))
        reduced = bool(fac) and is_opan_fac(fac)
        need(by_def == reduced, f"definition and reduced test differ at {n}")
        need(by_def == by_def2, f"the two conventions differ at {n}")
        if by_def:
            found.append(n)
    need(found[: len(A006038_START)] == A006038_START, "first terms differ from OEIS A006038")
    return found


# ----------------------------------------------------------------------------- window test

class Enumerator:
    """Depth-first enumeration of odd primitive abundant N with k distinct primes.

    Exponent loops of the first k-1 primes end when the prefix stops being deficient or when
    the window test proves that no completion exists for this or any larger exponent."""

    HARD = 400          # safety cap on exponents; reaching it is an error, never a silent cut
    BUDGET = 200000     # steps of one window test before it gives up (answer "may exist")

    def __init__(self, k: int, tab: Table, use_window: bool = True, cap: int = 0, v3: int = 0) -> None:
        self.k, self.tab, self.use_window, self.cap, self.v3 = k, tab, use_window, cap, v3
        self.pr = tab.primes
        self.count_big = 0                 # N with last exponent >= 2
        self.intervals: list[tuple[int, int]] = []
        self.listed: list[list[tuple[int, int]]] = []
        self.keep = k <= 4
        self.tests = self.unsure = self.prefixes = 0
        self.work = 0
        self.gave_up = False

    # --- fractions as integer pairs; lt(a, b, c, d): a/b < c/d for positive b, d
    @staticmethod
    def lt(a: int, b: int, c: int, d: int) -> bool:
        return a * d < c * b

    def prime_between(self, lo: int, hi: int) -> bool | None:
        """Is there a prime p with lo < p <= hi?  None: not decided."""
        if hi <= lo:
            return False
        if hi <= self.tab.limit:
            return self.tab.pi_odd(hi) > self.tab.pi_odd(max(lo, 2))
        if hi >= 2 * (lo + 1):
            return True                    # Bertrand: a prime in (lo + 1, 2 lo + 2), lo + 1 >= 2
        if hi - lo > 5000 or hi >= MR_LIMIT:
            return None
        return any(is_prime_mr(s) for s in range(lo + 1, hi + 1))

    def none(self, m: int, q: int, Ln: int, Ld: int, Un: int, Ud: int, Vn: int, Vd: int) -> bool:
        """True only if NO R exists with: m distinct primes, all > q, L < h(R) < U, and
        h(R/t) < V for every prime t | R (R/t lowers the exponent of t by one)."""
        if Un <= Ud or Vn <= Vd:
            return True                    # h(R) > 1 and h(R/t) >= 1
        if Ln <= Ld:
            return False                   # not decided (large primes work)
        self.work += 1
        if self.work > self.BUDGET:
            self.gave_up = True
            return False
        if m == 1:
            # R = s^f. Exponent 1: 1/(U-1) < s < 1/(L-1).
            hi = (Ld - 1) // (Ln - Ld)                 # largest integer below 1/(L-1)
            lo = max(q, Ud // (Un - Ud))
            got = self.prime_between(lo, hi)
            if got is None:
                self.gave_up = True
                return False
            if got:
                return False
            # Exponent >= 2 needs h(s) <= L < s/(s-1): only s0 = ceil(1/(L-1)) = hi + 1.
            s0 = hi + 1
            if s0 <= q:
                return True
            if s0 >= MR_LIMIT:
                self.gave_up = True
                return False
            if not (self.tab.is_prime(s0) if s0 <= self.tab.limit else is_prime_mr(s0)):
                return True
            f = 1
            while not self.lt(Ln * s0**f, Ld, sig(s0, f), 1):   # until L < h(s0^f)
                f += 1
                if f > self.HARD:
                    self.gave_up = True
                    return False
            ok = self.lt(sig(s0, f), s0**f, Un, Ud) and self.lt(sig(s0, f - 1), s0 ** (f - 1), Vn, Vd)
            return not ok
        # m >= 2: least prime s of R with exponent f, R2 = R / s^f.
        Wn, Wd = (Un, Ud) if self.lt(Un, Ud, Vn, Vd) else (Vn, Vd)
        smin = max(q, Wd // (Wn - Wd)) + 1             # h(s) < min(U, V)
        pr = self.pr
        if smin > pr[-1]:
            self.gave_up = True
            return False
        a, b = 0, len(pr) - 1                          # first index with pr[idx] >= smin
        while a < b:
            c = (a + b) // 2
            if pr[c] >= smin:
                b = c
            else:
                a = c + 1
        idx = a
        while True:
            self.work += 1
            if self.work > self.BUDGET or idx + m > len(pr):
                self.gave_up = True
                return False
            s = pr[idx]
            bn = bd = 1
            for i in range(m):                         # h(R) < prod p/(p-1), m consecutive primes
                bn *= pr[idx + i]
                bd *= pr[idx + i] - 1
            if not self.lt(Ln, Ld, bn, bd):
                return True                            # the bound only decreases with s
            f = 1
            while True:
                h1n, h1d = sig(s, f), s**f
                h0n, h0d = sig(s, f - 1), s ** (f - 1)
                if not self.lt(h1n, h1d, Un, Ud) or not self.lt(h1n, h1d, Vn, Vd):
                    break
                # U' = min(V / h0, U / h1), V' = V / h1
                U2n, U2d = Vn * h0d, Vd * h0n
                if self.lt(Un * h1d, Ud * h1n, U2n, U2d):
                    U2n, U2d = Un * h1d, Ud * h1n
                V2n, V2d = Vn * h1d, Vd * h1n
                if f >= 2 and self.none(m - 1, s, Ln * (s - 1), Ld * s, U2n, U2d, V2n, V2d):
                    break                              # no exponent >= f of s
                if not self.none(m - 1, s, Ln * h1d, Ld * h1n, U2n, U2d, V2n, V2d):
                    return False
                f += 1
                if f > self.HARD:
                    self.gave_up = True
                    return False
            idx += 1

    def stop(self, S: int, B: int, q: int, E: int, m: int) -> bool:
        """True: no primitive abundant N = P q^e R with e >= E (P the prefix with sigma S, value B)."""
        self.tests += 1
        self.work = 0
        self.gave_up = False
        Ln, Ld = 2 * B * (q - 1), S * q                                # 2 / h(P q^inf)
        Un, Ud = 2 * B * q ** (E - 1), S * sig(q, E - 1)               # 2 / h(P q^(E-1))
        Vn, Vd = 2 * B * q**E, S * sig(q, E)                           # 2 / h(P q^E)
        r = self.none(m, q, Ln, Ld, Un, Ud, Vn, Vd)
        if not r and self.gave_up:
            self.unsure += 1
        return r

    # --- enumeration
    def run(self) -> None:
        self.rec([], 1, 1, 0)

    def rec(self, fac: list[tuple[int, int]], S: int, B: int, start: int) -> None:
        r = self.k - len(fac)
        if r == 1:
            self.last(fac, S, B)
            return
        pr = self.pr
        idx = start
        while True:
            need(idx + r <= len(pr), "prime list too short")
            p = pr[idx]
            num, den = S, B
            for i in range(r):
                num *= pr[idx + i]
                den *= pr[idx + i] - 1
            if num <= 2 * den:
                return                                 # no completion with least new prime >= p
            if self.v3 and not fac and p != 3:
                return
            rn = rd = 1
            for i in range(1, r):
                rn *= pr[idx + i]
                rd *= pr[idx + i] - 1
            e = 1
            while True:
                if self.cap and e > self.cap:
                    break
                need(e <= self.HARD, f"exponent loop of {p} reached the safety cap after {fac}")
                S2, B2 = S * sig(p, e), B * p**e
                need(S2 != 2 * B2, "perfect prefix")
                if S2 > 2 * B2:
                    break                              # abundant proper divisor from here on
                if self.use_window and e >= 2 and self.stop(S, B, p, e, r - 1):
                    break
                wanted = not (self.v3 and not fac and e != self.v3)
                if wanted and S2 * rn > 2 * B2 * rd:   # otherwise only a larger exponent can work
                    self.rec(fac + [(p, e)], S2, B2, idx + 1)
                if self.v3 and not fac and e >= self.v3:
                    break
                e += 1
            idx += 1

    def last(self, fac: list[tuple[int, int]], a: int, b: int) -> None:
        self.prefixes += 1
        d = 2 * b - a
        need(d > 0, "prefix not deficient")
        q = fac[-1][0]
        # exponent 1: s < a / d, and N / p deficient for each prefix prime p:
        # with a_i = sigma(P / p_i), b_i = P / p_i:  a_i (s + 1) < 2 b_i s  <=>  s > a_i / (2 b_i - a_i)
        hi = (a - 1) // d
        lo = q
        for p, e in fac:
            ai = a // sig(p, e) * sig(p, e - 1)
            bi = b // p
            di = 2 * bi - ai
            need(di > 0, "divisor of a deficient prefix not deficient")
            lo = max(lo, ai // di)
        if hi > lo and (not self.cap or self.cap >= 1):
            self.intervals.append((lo, hi))
            if self.keep:
                need(hi <= self.tab.limit, "interval beyond the table")
                for s in range(lo + 1, hi + 1):
                    if self.tab.is_prime(s):
                        self.listed.append(fac + [(s, 1)])
        # exponent >= 2: a/d < s < a/d + 1
        if a % d == 0:
            return
        s0 = a // d + 1
        if s0 <= q:
            return
        need(s0 < MR_LIMIT, "candidate beyond the deterministic primality range")
        if not (self.tab.is_prime(s0) if s0 <= self.tab.limit else is_prime_mr(s0)):
            return
        f = 2
        while a * sig(s0, f) <= 2 * b * s0**f:
            need(a * sig(s0, f) != 2 * b * s0**f, "perfect number met")
            f += 1
            need(f <= self.HARD, "last exponent reached the safety cap")
        if self.cap and f > self.cap:
            return
        full = fac + [(s0, f)]
        if is_opan_fac(full):
            self.count_big += 1
            if self.keep:
                self.listed.append(full)

    def total(self) -> int:
        tab = self.tab
        tot = self.count_big
        for lo, hi in self.intervals:
            need(hi <= tab.limit, f"interval end {hi} beyond the table {tab.limit}")
            tot += tab.pi_odd(hi) - tab.pi_odd(lo)
        return tot


def value(fac: list[tuple[int, int]]) -> int:
    n = 1
    for p, e in fac:
        n *= p**e
    return n


# ----------------------------------------------------------------------------- checks

def check_small(tab: Table) -> None:
    for k, want, cap in ((3, 8, 40), (4, 576, 16)):
        en = Enumerator(k, tab)
        en.run()
        need(en.total() == want, f"a({k}) = {en.total()}, expected {want}")
        need(en.unsure == 0, f"k={k}: a window test gave up")
        for fac in en.listed:
            need(is_opan_fac(fac), "listed number fails the definition")
        vals = sorted(value(f) for f in en.listed)
        need(len(vals) == want == len(set(vals)), f"k={k}: list length")
        capped = Enumerator(k, tab, use_window=False, cap=cap)
        capped.run()
        need(sorted(value(f) for f in capped.listed) == vals, f"k={k}: cap {cap} without the window test differs")
        if k == 3:
            need(vals == A6_38_ROW3, "row 3 differs from OEIS A188439")
        else:
            need(vals[-1] == ROW4_LAST and vals[0] == 3465, "row 4 ends differ from OEIS A188439")
        print(f"  a({k}) = {want}: uncapped with the window test ({en.tests} tests, 0 unsure, "
              f"largest exponent {max(e for f in en.listed for _, e in f)}) = cap {cap} without it")


def check_witness_51() -> None:
    fac = [(3, 51), (5, 5), (17, 7), (251, 1), (570407, 1), (3235871116301, 1)]
    for p, _ in fac:
        need(is_prime_trial(p), f"{p} is not prime")
    need(is_opan_fac(fac), "the 3^51 example is not primitive abundant")
    s50, n50 = sigma_n([(3, 50)] + fac[1:])
    need(s50 < 2 * n50, "3^50 R should be deficient")
    R = fac[1:]
    sR, nR = sigma_n(R)
    for E in range(2, 52):
        # L = 2 / h(3^inf) = 4/3,  U = 2 / h(3^(E-1)),  V = 2 / h(3^E)
        need(4 * nR < 3 * sR, "L < h(R) fails")
        need(sR * sig(3, E - 1) < 2 * 3 ** (E - 1) * nR, f"h(R) < U fails at E={E}")
        for i, (t, f) in enumerate(R):
            g = R[:i] + ([(t, f - 1)] if f > 1 else []) + R[i + 1:]
            sg, ng = sigma_n(g)
            need(sg * sig(3, E) < 2 * 3**E * ng, f"h(R/{t}) < V fails at E={E}")
    # E = 52 is NOT excluded by this witness: h(R) < U_52 = 2/h(3^51) must fail (N is abundant)
    need(not (sR * sig(3, 51) < 2 * 3**51 * nR), "the witness should stop at E = 51")
    print("  3^51 5^5 17^7 251 570407 3235871116301: primitive abundant, bases prime (trial division), "
          "3^50 R deficient, window inequalities hold for E = 2..51 and fail at E = 52")


def check_three_divides() -> None:
    num = den = 1
    for p in (5, 7, 11, 13, 17, 19):
        num *= p
        den *= p - 1
    need(num < 2 * den, "bound for six primes >= 5")
    print(f"  six primes >= 5 give h < {num}/{den} < 2: every six-prime odd abundant number is divisible by 3")


# Table parts (last primes below 2^32) printed by the reviewer's own re-runs of the repository's
# opan2.c on 2026-12-22/23 (Apple arm64 build; logs in the review scratch folder, see the review
# draft). They pin the recorded numbers that no check in CI can recompute.
RERUN_TABLE_PART = {
    1: 22110180, 2: 2619729404, 3: 12638936312, 4: 3313849581, 5: 26417893388,
    6: 196160016044, 7: 16835701274459, 8: 431146785879, 9: 158011462724,
}
RERUN_CAPPED_TABLE_PART: dict[int, int] = {
    10: 21941048204, 11: 24908874481, 12: 32879081975, 13: 40562759652, 14: 38383691156,
    15: 37151681583, 16: 30699495243, 17: 27232776018, 18: 17225012158, 19: 14384519443,
    20: 8986946568, 21: 4087896868, 22: 1713301918, 23: 787916961, 24: 344137377,
}


def check_record(path: Path) -> None:
    r = json.loads(path.read_text())
    slices = r["six_prime_by_v3"]
    need(sorted(int(e) for e in slices) == list(range(1, 10)), "uncapped slices are not e = 1..9")
    tot = 0
    for e, sl in slices.items():
        need(sl["table_part"] + sl["pi_part"] == sl["count"], f"slice {e}: parts")
        need(sl["caphit"] == 0, f"slice {e}: caphit")
        need(sl.get("s0_big", 0) == 0, f"slice {e}: an untested last prime beyond 64 bits (s0_big)")
        need(sl["table_part"] == RERUN_TABLE_PART[int(e)],
             f"slice {e}: table part {sl['table_part']} differs from the reviewer's re-run of opan2")
        tot += sl["count"]
    need(tot == r["six_prime_v3_at_most_9"] == 57331229367038, f"slices e=1..9 add to {tot}")
    cs = r["six_prime_v3_capped"]
    cap = cs["cap_other_exponents"]
    csl = cs["slices"]
    need(sorted(int(e) for e in csl) == list(range(10, 25)) and cap == 40, "capped slices are not e = 10..24, cap 40")
    ctot = 0
    for e, sl in csl.items():
        need(sl["table_part"] + sl["pi_part"] == sl["count"], f"capped slice {e}: parts")
        need(sl["caphit"] == 0 and sl["s0_big"] == 0, f"capped slice {e}: incomplete")
        if int(e) in RERUN_CAPPED_TABLE_PART:
            need(sl["table_part"] == RERUN_CAPPED_TABLE_PART[int(e)],
                 f"capped slice {e}: table part {sl['table_part']} differs from the reviewer's re-run of opan2")
        ctot += sl["count"]
    need(ctot == cs["total"] == 2249383550201, f"capped slices add to {ctot}")
    # data files: sums per slice
    for name, sls in (("pi_counts_k6_v3_2to9.txt.gz", slices), ("pi_counts_k6_v3_capped.txt.gz", csl)):
        sums: dict[str, int] = {}
        nums: dict[str, int] = {}
        with gzip.open(PROB / "data" / name, "rt") as fh:
            for ln in fh:
                if ln.strip():
                    e, lo, hi, c = ln.split()
                    need(0 <= int(lo) < int(hi) and 0 <= int(c) <= int(hi) - int(lo), "bad interval line")
                    sums[e] = sums.get(e, 0) + int(c)
                    nums[e] = nums.get(e, 0) + 1
        need(set(sums) <= set(sls), f"{name}: unknown slice")
        for e, sl in sls.items():
            need(sums.get(e, 0) == sl["pi_part"] and nums.get(e, 0) == sl["big_intervals"], f"{name}: slice {e}")
    # witnesses: each re-tested; classes recomputed
    seen = set()
    by_e: dict[int, int] = {}
    inside = outside = 0
    known: dict[int, bool] = {}
    with gzip.open(PROB / "data" / "witnesses_v3_ge10.txt.gz", "rt") as fh:
        for ln in fh:
            if not ln.strip():
                continue
            fac = [(int(t.split("^")[0]), int(t.split("^")[1])) for t in ln.split()]
            ps = [p for p, _ in fac]
            need(len(fac) == 6 and ps == sorted(set(ps)) and ps[0] == 3, "witness shape")
            need(all(x >= 1 for _, x in fac) and fac[0][1] >= 10, "witness exponents")
            for p in ps:
                if p not in known:
                    known[p] = is_prime_mr(p)
                need(known[p], f"witness base {p} composite")
            need(is_opan_fac(fac), f"witness {ln.strip()} is not primitive abundant")
            key = tuple(fac)
            need(key not in seen, "witness repeated")
            seen.add(key)
            e0 = fac[0][1]
            by_e[e0] = by_e.get(e0, 0) + 1
            if 10 <= e0 <= 24 and max(x for _, x in fac[1:]) <= cap:
                inside += 1                         # already counted in a capped slice
            else:
                need(e0 > 9, "witness inside an uncapped slice")
                outside += 1
    w = r["explicit_v3_witnesses"]
    need(len(seen) == w["count"] == 7181, "witness count")
    need(max(by_e) == w["max_v3"] == 51, "largest exponent of 3")
    need({str(e): c for e, c in by_e.items()} == w["count_by_v3"], "witness counts by e")
    need(sorted(by_e) == list(range(10, 44)) + [45, 51], "witness exponents are not 10..43, 45, 51")
    need(inside == w["inside_capped_slices"] and outside == w["beyond_counted_slices"], "witness classes")
    for e, sl in csl.items():
        need(sl["count"] >= by_e.get(int(e), 0), f"capped slice {e} smaller than its witnesses")
    lb = tot + ctot + outside
    need(lb == r["a6_lower_bound"], f"lower bound: recomputed {lb}, recorded {r['a6_lower_bound']}")
    need(r["a6_lower_bound_minus_liddy"] == lb - LIDDY, "difference from Liddy's value")
    need(lb < LIDDY, "bound not below Liddy's value")
    for k, v in (("3", 8), ("4", 576), ("5", 3913172)):
        need(r["uncapped"][k]["count"] == v and r["uncapped"][k]["caphit"] == 0, f"uncapped k={k}")
    print(f"  record: slices e=1..9 add to {tot}, capped e=10..24 to {ctot}, witnesses {len(seen)} "
          f"({inside} inside capped slices, {outside} outside every counted class), "
          f"bound {lb} = Liddy - {LIDDY - lb}")


def sieve_sample(count: int) -> None:
    """Recount recorded intervals with a plain segmented sieve (different code from pisweep.c)."""
    rows = []
    for name in ("pi_counts_k6_v3_2to9.txt.gz", "pi_counts_k6_v3_capped.txt.gz"):
        with gzip.open(PROB / "data" / name, "rt") as fh:
            for ln in fh:
                if ln.strip():
                    e, lo, hi, c = (int(x) for x in ln.split())
                    if 1000 < hi - lo <= 3000000:
                        rows.append((hi - lo, lo, hi, c, name))
    rows.sort(reverse=True)
    step = max(1, len(rows) // count)
    picked = rows[::step][:count]
    top = max(hi for _, _, hi, _, _ in picked)
    base = Table(isqrt(top) + 1, isqrt(top) + 1).primes
    done = 0
    for _, lo, hi, c, name in picked:
        a = lo + 1
        if a % 2 == 0:
            a += 1
        n = (hi - a) // 2 + 1                      # odd numbers a, a+2, ..., <= hi
        seg = bytearray([1]) * n
        for p in base:
            if p * p > hi:
                break
            st = max(p * p, (a + p - 1) // p * p)
            if st % 2 == 0:
                st += p
            if st <= hi:
                i0 = (st - a) // 2
                seg[i0::p] = bytes(len(range(i0, n, p)))
        got = seg.count(1)
        need(got == c, f"{name}: ({lo},{hi}] has {got} primes, recorded {c}")
        done += 1
    print(f"  segmented sieve: {done} recorded intervals of length 1001..3000000 recounted, all equal "
          f"(longest {picked[0][0]}, largest end {top})")


def main(argv: list[str]) -> int:
    record = PROB / "result.json"
    if "--record" in argv:
        record = Path(argv[argv.index("--record") + 1])
    try:
        print("1. definition (odd N < 60000, all divisors)")
        found = check_definition()
        print(f"  {len(found)} odd primitive abundant numbers below 60000; both conventions and the reduced test agree")
        print("2. a(3), a(4)")
        tab = Table(1 << 22, 1 << 22)
        check_small(tab)
        print("3. window witness")
        check_witness_51()
        print("4. least prime")
        check_three_divides()
        print("5. record")
        check_record(record)
        if "--sieve" in argv:
            print("6. recorded prime intervals")
            sieve_sample(int(argv[argv.index("--sieve") + 1]))
        if "--k5" in argv or "--slice1" in argv:
            big = Table(1 << 27, 1 << 25)
            if "--k5" in argv:
                print("7. a(5), no exponent cap")
                en = Enumerator(5, big)
                en.run()
                got = en.total()
                print(f"  a(5) = {got}: {en.prefixes} prefixes, {len(en.intervals)} intervals, {en.count_big} with last "
                      f"exponent >= 2, {en.tests} window tests, {en.unsure} unsure, largest interval end "
                      f"{max(h for _, h in en.intervals)}")
                need(got == 3913172, "a(5) differs from 3913172")
            if "--slice1" in argv:
                print("8. six primes, 3^1 || N, no cap on the other exponents")
                en = Enumerator(6, big, v3=1)
                en.run()
                got = en.total()
                print(f"  count = {got}: {en.prefixes} prefixes, {len(en.intervals)} intervals, {en.count_big} with last "
                      f"exponent >= 2, {en.tests} window tests, {en.unsure} unsure, largest interval end "
                      f"{max(h for _, h in en.intervals)}")
                rec = json.loads(record.read_text())["six_prime_by_v3"]["1"]["count"]
                need(got == 22110180, "slice 3^1 differs from 22110180")
                need(got == rec, f"slice 3^1: recount {got}, record {rec}")
    except CheckFailed as exc:
        print(f"a303933_opan_six_primes_check: FAIL: {exc}", file=sys.stderr)
        return 1
    except (KeyError, TypeError, ValueError, OSError) as exc:
        print(f"a303933_opan_six_primes_check: FAIL: malformed input ({exc!r})", file=sys.stderr)
        return 1
    print("a303933_opan_six_primes_check: all requested checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
