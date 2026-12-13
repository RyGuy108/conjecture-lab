"""Search for n >= 2 with a(n) = n, where a = OEIS A067599 (prime factorization written as
p1 e1 p2 e2 ... in decimal, exponent 1 included).

Every n >= 2 is n = m * P^e with P its largest prime, e its exponent and m = 1 or a number whose
primes are all < P. With c = a(m), L = len(str(P)), l = len(str(e)), a(n) = n reads
    m = 1 : P^e = P*10^l + e
    m >= 2: m*P^e = c*10^(L+l) + P*10^l + e.
For e = 1 this is P*(m - 10) = c*10^(L+1) + 1. The scan runs over 2 <= m <= M:
    e = 1 : every L <= LMAX (only 10c < m - 10 <= 100c + 1 can give len(P) = L), P from the linear
            equation, then P > maxprime(m), len(P) = L, P prime (a Miller-Rabin base proves a
            composite at any size; a probable prime above 3.3e24 stops the run);
    e >= 2: every (e, L) the size bounds allow, P by binary search on the convex polynomial.
Every n <= 3M has m <= M (P >= 3 when m >= 2), so the scan is exhaustive for n <= 3M.

Run from the repo root:
    uv run python problems/a067599_fixed_point/search.py [M] [LMAX]
"""

from __future__ import annotations

import json
import sys
import time
from array import array
from pathlib import Path

OUT = Path(__file__).with_name("result.json")
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
MR_LIMIT = 3317044064679887385961981  # deterministic for n < this with the 13 bases above


def is_prime(n: int) -> bool:
    """Deterministic Miller-Rabin for n < MR_LIMIT; above it, raises unless a base proves n
    composite (then returns False)."""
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
    if n >= MR_LIMIT:
        raise ValueError(f"probable prime outside the deterministic range: {n}")
    return True


def spf_sieve(n: int) -> array:
    spf = array("i", range(n + 1))
    i = 2
    while i * i <= n:
        if spf[i] == i:
            for j in range(i * i, n + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    return spf


def factor(m: int, spf: array) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    while m > 1:
        p = spf[m]
        e = 0
        while m % p == 0:
            m //= p
            e += 1
        out.append((p, e))
    return out


def encode(fac: list[tuple[int, int]]) -> int:
    return int("".join(f"{p}{e}" for p, e in fac))


def a(n: int) -> int:
    """a(n) by trial division (for small n and tests)."""
    fac = []
    p = 2
    while p * p <= n:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            fac.append((p, e))
        p += 1
    if n > 1:
        fac.append((n, 1))
    return encode(fac)


def solve_e_ge2(m: int, c: int, q: int, e: int) -> list[int]:
    """All P > q with m*P^e = c*10^(L+l) + P*10^l + e and len(str(P)) = L."""
    l = len(str(e))
    tl = 10**l
    sols = []
    L = len(str(q + 1))
    while True:
        lo, hi = max(q + 1, 10 ** (L - 1)), 10**L - 1
        rhs_c = c * 10 ** (L + l) + e

        def g(P: int) -> int:
            return m * P**e - P * tl - rhs_c

        if g(10 ** (L - 1)) > 0 and 10 ** (L - 1) >= q + 1:
            break  # root below this digit range, and larger L only moves m*P^e up faster
        if lo <= hi and g(lo) <= 0 <= g(hi):
            while lo < hi:
                mid = (lo + hi) // 2
                if g(mid) < 0:
                    lo = mid + 1
                else:
                    hi = mid
            if g(lo) == 0:
                sols.append(lo)
        L += 1
    return sols


def scan(M: int, lmax: int) -> dict:
    spf = spf_sieve(M)
    witnesses = []
    e1_candidates = 0  # (m, L) with integral P of the right length and P > maxprime(m)
    e2_pairs = 0
    # m = 1: P^e = P*10^l + e  =>  P | e, so P <= e; e < 200 suffices (see verify.py)
    for e in range(1, 200):
        l = len(str(e))
        for P in range(2, e + 1):
            if P**e == P * 10**l + e and is_prime(P):
                witnesses.append({"m": 1, "P": P, "e": e})
    for m in range(2, M + 1):
        fac = factor(m, spf)
        c = encode(fac)
        q = fac[-1][0]
        D = m - 10
        # P < 10^L and P >= 10^(L-1) force 10c < D <= 100c + 1
        if 10 * c < D <= 100 * c + 1 and D % 2 and D % 5:
            t = c * 100 % D
            for L in range(1, lmax + 1):
                if (t + 1) % D == 0:
                    P = (c * 10 ** (L + 1) + 1) // D
                    if 10 ** (L - 1) <= P < 10**L and P > q:
                        e1_candidates += 1
                        if is_prime(P):
                            witnesses.append({"m": m, "P": P, "e": 1})
                t = t * 10 % D
        e = 2
        # m*P^(e-1) <= (10c+2)*10^l and 10^l <= 10e, P >= q+1; the left side over e grows
        while m * (q + 1) ** (e - 1) <= (10 * c + 2) * 10 * e:
            e2_pairs += 1
            for P in solve_e_ge2(m, c, q, e):
                if is_prime(P):
                    witnesses.append({"m": m, "P": P, "e": e})
            e += 1
    return {"witnesses": witnesses, "e1_candidates": e1_candidates, "e2_pairs": e2_pairs}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    M = int(args[0]) if args else 10**6
    lmax = int(args[1]) if len(args) > 1 else 400
    t0 = time.time()
    res = scan(M, lmax)
    rec = {
        "M": M,
        "LMAX": lmax,
        "exhaustive_bound": 3 * M,
        "witnesses": res["witnesses"],
        "e1_candidates": res["e1_candidates"],
        "e2_pairs": res["e2_pairs"],
    }
    print(json.dumps(rec), f"time {time.time() - t0:.1f}s")
    if not args or (len(args) > 2 and args[2] == "--write"):
        OUT.write_text(json.dumps(rec, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
