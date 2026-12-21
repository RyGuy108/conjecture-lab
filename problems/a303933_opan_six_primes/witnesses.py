"""Explicit six-prime odd primitive abundant numbers with a large exponent of 3 (round 8).

Greedy construction, exact Fractions. Every six-prime odd PAN is N = 3^e R with R a product
of five prime powers (primes >= 5). If h(R) > 4/3 and h(R/t) < 4/3 for every prime t | R,
then N = 3^e R with e the least exponent such that h(3^e) h(R) > 2 is primitive abundant
(h(N/3) = h(3^(e-1)) h(R) < 2 by minimality, h(N/t) < (3/2)(4/3) = 2), and e is large when
h(R) is just above 4/3. R is built greedily: a base of one to three prime powers below 4/3,
then primes (offset k from the least admissible one) that keep h just below 4/3, then the
largest prime that lifts h above 4/3. Each candidate is re-tested against the definition.

    python3 problems/a303933_opan_six_primes/witnesses.py OUT.txt     (about 25 s)

writes one factorisation per line ("3^e p^a ..."), sorted by e, for every N found with
e >= 10. verify.py re-checks the recorded file with its own code.
"""

from __future__ import annotations

import itertools
import sys
from fractions import Fraction as F

MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
MR_LIMIT = 3317044064679887385961981  # bases 2..41 are deterministic below this
T = F(4, 3)


def is_prime(n: int) -> bool:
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


def h(p: int, e: int) -> F:
    return F(p ** (e + 1) - 1, (p - 1) * p**e)


def h_fac(fac: dict[int, int]) -> F:
    r = F(1)
    for p, e in fac.items():
        r *= h(p, e)
    return r


def is_opan(fac: dict[int, int]) -> bool:
    if h_fac(fac) <= 2:
        return False
    for p in fac:
        g = dict(fac)
        g[p] -= 1
        if g[p] == 0:
            del g[p]
        if h_fac(g) >= 2:
            return False
    return True


def next_prime(n: int) -> int:
    n += 1
    while not is_prime(n):
        n += 1
    return n


def prev_prime(n: int) -> int:
    n -= 1
    while n > 2 and not is_prime(n):
        n -= 1
    return n


def greedy(base: dict[int, int], ks: tuple[int, ...]) -> dict[int, int] | None:
    fac = dict(base)
    for k in ks:
        g = T / h_fac(fac)
        if g <= 1:
            return None
        x = 1 / (g - 1)
        p = x.numerator // x.denominator
        for _ in range(k + 1):
            p = next_prime(p)
        if p <= max(fac):
            return None
        fac[p] = 1
    g = T / h_fac(fac)
    if g <= 1:
        return None
    x = 1 / (g - 1)
    top = x.numerator // x.denominator if x.denominator != 1 else x.numerator - 1
    if top >= MR_LIMIT or top <= max(fac):
        return None
    s2 = top if is_prime(top) else prev_prime(top)
    if s2 <= max(fac):
        return None
    fac[s2] = 1
    hr = h_fac(fac)
    e = 1
    while h(3, e) * hr <= 2:
        e += 1
    full = {3: e}
    full.update(fac)
    return full if len(full) == 6 and is_opan(full) else None


def search() -> dict[tuple, int]:
    found: dict[tuple, int] = {}

    def add(r: dict[int, int] | None) -> None:
        if r:
            found[tuple(sorted(r.items()))] = r[3]

    small = [5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53]
    for p, q in itertools.combinations(small[:12], 2):  # two base primes, two greedy
        for a in range(1, 26):
            for b in range(1, 26):
                base = {p: a, q: b}
                if h_fac(base) >= T:
                    break
                for ks in [(0, 0), (1, 0), (0, 1), (2, 0), (0, 2), (1, 1)]:
                    add(greedy(base, ks))
    for p in small:  # one base prime, three greedy
        for a in range(1, 60):
            base = {p: a}
            if h_fac(base) >= T:
                break
            for ks in itertools.product(range(4), repeat=3):
                add(greedy(base, ks))
    for p, q, r in itertools.combinations(small[:8], 3):  # three base primes, one greedy
        for a in range(1, 12):
            for b in range(1, 12):
                for c in range(1, 12):
                    base = {p: a, q: b, r: c}
                    if h_fac(base) >= T:
                        break
                    for k in range(4):
                        add(greedy(base, (k,)))
    return found


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    found = search()
    rows = sorted((e, k) for k, e in found.items() if e >= 10)
    out = "".join(" ".join(f"{p}^{x}" for p, x in k) + "\n" for e, k in rows)
    if args:
        with open(args[0], "w") as fh:
            fh.write(out)
    print(f"witnesses with 3^e, e >= 10: {len(rows)}; largest e = {rows[-1][0]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
