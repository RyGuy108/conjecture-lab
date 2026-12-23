"""Independently re-check non-square certificates for OEIS A113257 (formal-conjectures
OeisA113257.conjecture2).

    python3 problems/a113257_no_square/verify.py [PATH]   # default: result.json

a(n) = sum_{i=1}^n (i^2)^((n-i+1)^2). Input JSON: {"sequence": "A113257", "claim_no_square":
[lo, hi], "m": [...], "r": [...]}, entry j for n = lo + j. Claim: a(n) is not a perfect square for
every lo <= n <= hi (requires 2 <= lo <= hi). For each n the check recomputes a(n) mod m itself,
compares it with the recorded r, and confirms r is not a square mod m: m = 4 needs r in {2, 3};
otherwise m must be an odd prime (trial division) and r^((m-1)/2) = -1 mod m (Euler's criterion).

How a(n) mod m is computed (search.py loops over i instead). Write the sum over k = n-i+1 in 1..n:
term(k) = ((n+1-k)^2)^(k^2) mod m. For m = 4, (n+1-k)^2 mod 4 is 0 or 1, so term(k) depends only
on k mod 4 (exponent >= 1). For an odd prime m = q, term(k) depends only on (n+1-k) mod q and,
by Fermat (base nonzero mod q; base 0 gives 0 for any exponent >= 1), on k^2 mod (q-1), hence only
on k mod L with L = q(q-1). So a(n) mod m = sum over c = 1..L of term(c) * #{k <= n : k = c mod L},
with term(c) evaluated by pow with the exact exponent c^2. For n <= DIRECT the plain sum over i is
also evaluated and must agree. Exact integers only.

Optional key "sieve": {"range": [lo2, hi2], "moduli": [m1, m2, ...]} (prime powers). It extends the
claim to every n in [lo2, hi2] (needs 2 <= lo2 <= hi + 1), and the combined claim is [lo, max(hi, hi2)].
Period lemma, for m = p^t: lam = lcm of the multiplicative orders mod m (brute force), e = least d > 0
with 2(k+d)^2 = 2k^2 (mod lam) for all k in [0, lam) (then for all k), K = least k >= 1 with 2k^2 >= t,
P = lcm(m, e). For k >= K the term F(b, k) = b^(2k^2) mod m depends only on b mod m and k mod e (units:
exponent matters mod lam; p | b: b^x = 0 mod p^t for x >= t). Hence for n >= K-1, a(n+P) - a(n) =
sum_{k=n+1}^{n+P} F(n+1-k, k) = C(n mod m) := sum_{k=K}^{K+P-1} F(r+1-k, k) with r = n mod m, so
a(n + jP) = a(n) + j C(n mod m) (mod m) for n >= nb := max(K-1, 1), j >= 0. a(n) for n in [nb, nb+P) comes
from m prefix sums S_r(N) = sum_{k<=N} F(r+1-k, k), a(n) = S_{n mod m}(n). So a(n) mod m, n >= nb, has
period T = P * (m // gcd(m, C(0), ..., C(m-1))); kill[n mod T] = 1 when it is not a square mod m (squares
listed by brute force). The formula is cross-checked against the plain i-sum for nb <= n <= SMALL.
The sieve then checks, with exact big-integer bitsets over blocks of n, that for every n in
[lo2, hi2] some modulus has kill = 1; any n left over fails the check.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
DIRECT = 3000
SMALL = 60
BLOCK_MAX = 1 << 27


def is_odd_prime(q: int) -> bool:
    if q < 3 or q % 2 == 0:
        return False
    return all(q % d for d in range(3, math.isqrt(q) + 1, 2))


def a_mod_grouped(n: int, m: int) -> int:
    period = 4 if m == 4 else m * (m - 1)
    total = 0
    for c in range(1, min(period, n) + 1):
        count = (n - c) // period + 1
        total += count * pow((n + 1 - c) ** 2, c * c, m)
    return total % m


def a_mod_direct(n: int, m: int) -> int:
    return sum(pow(i * i, (n - i + 1) ** 2, m) for i in range(1, n + 1)) % m


def non_square_mod(r: int, m: int) -> bool:
    if m == 4:
        return r in (2, 3)
    return is_odd_prime(m) and 0 < r < m and pow(r, (m - 1) // 2, m) == m - 1


def prime_power(m: int) -> tuple[int, int] | None:
    if m < 2:
        return None
    p = next(d for d in range(2, m + 1) if m % d == 0)
    t = 0
    while m % p == 0:
        m //= p
        t += 1
    return (p, t) if m == 1 else None


def kill_table(m: int, p: int, t: int) -> tuple[int, int, bytes] | str:
    """(nb, T, kill) for the prime power m = p^t, kill[n mod T] = 1 iff a(n) mod m is a non-square, n >= nb."""
    lam = 1
    for b in range(1, m):
        if b % p:
            o, y = 1, b
            while y != 1:
                y = y * b % m
                o += 1
            lam = lam * o // math.gcd(lam, o)
    e = next(d for d in range(1, lam + 1) if all((2 * (k + d) ** 2 - 2 * k * k) % lam == 0 for k in range(lam)))
    K = 1
    while 2 * K * K < t:
        K += 1
    P = m * e // math.gcd(m, e)
    nb = max(K - 1, 1)
    rows: dict[int, list[int]] = {}

    def row(k: int) -> list[int]:  # F(b, k) for b in [0, m); for k >= K only k mod e matters
        key = k if k < K else K + (k - K) % e
        if key not in rows:
            rows[key] = [pow(b, 2 * key * key, m) for b in range(m)]
        return rows[key]

    top = nb + P
    F = [row(k) for k in range(top + 1)] if top >= 0 else []
    A = [0] * top
    for r in range(m):
        s = 0
        for k in range(1, top):
            s += F[k][(r + 1 - k) % m]
            if k % m == r and k >= nb:
                A[k] = s % m
    C = [sum(row(k)[(r + 1 - k) % m] for k in range(K, K + P)) % m for r in range(m)]
    g = m
    for c in C:
        g = math.gcd(g, c)
    T = P * (m // g)

    def amod(n: int) -> int:
        j, n0 = divmod(n - nb, P)
        return (A[n0 + nb] + j * C[(n0 + nb) % m]) % m

    for n in range(nb, SMALL + 1):
        if amod(n) != a_mod_direct(n, m):
            return f"modulus {m}: period formula disagrees with the plain sum at n = {n}"
    squares = {y * y % m for y in range(m)}
    kill = bytearray(T)
    for n in range(nb, nb + T):
        kill[n % T] = amod(n) not in squares
    return nb, T, bytes(kill)


SURVIVE = bytes.maketrans(b"\x00\x01", b"10")


def repeated(kill: bytes, T: int, length: int) -> int:
    """Bitset with bit i set iff residue i mod T survives (a(n) mod m may be a square), for i < length."""
    x = int(kill.translate(SURVIVE)[::-1], 2)
    n = T
    while n < length:
        x |= x << n
        n *= 2
    return x


def sieve_check(lo: int, hi: int, tables: list[tuple[int, bytes]]) -> str | None:
    B, w = 1, 0
    while w < len(tables) and B * tables[w][0] // math.gcd(B, tables[w][0]) <= BLOCK_MAX:
        B = B * tables[w][0] // math.gcd(B, tables[w][0])
        w += 1
    B = max(B, 1 << 16) if w == 0 else B
    full = (1 << B) - 1
    base = full
    for T, kill in tables[:w]:
        base &= repeated(kill, T, B)
    cache: dict[int, int] = {}
    for s in range(lo - lo % B, hi + 1, B):
        x = base
        if s < lo:
            x &= ~((1 << (lo - s)) - 1)
        if s + B - 1 > hi:
            x &= (1 << (hi - s + 1)) - 1
        i = w
        while i < len(tables) and x and x.bit_count() > 64:
            T, kill = tables[i]
            if i not in cache:
                cache[i] = repeated(kill, T, B + T)
            x &= cache[i] >> (s % T)
            i += 1
        if not x:
            continue
        bits = bin(x)[2:]
        top = len(bits) - 1
        pos = bits.find("1")
        while pos != -1:
            n = s + top - pos
            if not any(kill[n % T] for T, kill in tables[i:]):
                return f"n = {n} is not ruled out by any sieve modulus"
            pos = bits.find("1", pos + 1)
    return None


def check_sieve(sv: object, hi: int) -> str | None:
    if not isinstance(sv, dict) or set(sv) != {"range", "moduli"}:
        return "bad sieve keys"
    rng, ms = sv["range"], sv["moduli"]
    if not (isinstance(rng, list) and len(rng) == 2 and all(type(v) is int for v in rng)):
        return "bad sieve range"
    lo2, hi2 = rng
    if not 2 <= lo2 <= hi + 1 or hi2 < lo2:
        return f"sieve range [{lo2}, {hi2}] must satisfy 2 <= lo2 <= {hi + 1} and lo2 <= hi2"
    if not (isinstance(ms, list) and ms and all(type(m) is int for m in ms)) or len(set(ms)) != len(ms):
        return "sieve moduli must be distinct integers"
    tables = []
    for m in ms:
        pt = prime_power(m)
        if pt is None:
            return f"sieve modulus {m} is not a prime power"
        got = kill_table(m, *pt)
        if isinstance(got, str):
            return got
        nb, T, kill = got
        if nb > lo2:
            return f"sieve modulus {m}: period lemma needs n >= {nb}"
        tables.append((T, kill))
    return sieve_check(lo2, hi2, tables)


def check(data: object) -> str | None:
    if not isinstance(data, dict) or not {"sequence", "claim_no_square", "m", "r"} <= set(data) <= {
            "sequence", "claim_no_square", "m", "r", "sieve"}:
        return "bad top-level keys"
    if data["sequence"] != "A113257":
        return "wrong sequence"
    rng, ms, rs = data["claim_no_square"], data["m"], data["r"]
    if not (isinstance(rng, list) and len(rng) == 2 and all(type(v) is int for v in rng)):
        return "bad claim range"
    lo, hi = rng
    if not 2 <= lo <= hi:
        return f"range [{lo}, {hi}] must satisfy 2 <= lo <= hi"
    if not (isinstance(ms, list) and isinstance(rs, list)) or len(ms) != hi - lo + 1 or len(rs) != len(ms):
        return "certificate lists do not cover the range exactly"
    for j, (m, r) in enumerate(zip(ms, rs)):
        n = lo + j
        if type(m) is not int or type(r) is not int:
            return f"n = {n}: non-integer certificate"
        if not (m == 4 or is_odd_prime(m)):
            return f"n = {n}: modulus {m} is not 4 or an odd prime"
        got = a_mod_grouped(n, m)
        if n <= DIRECT and a_mod_direct(n, m) != got:
            return f"n = {n}: grouped and direct a(n) mod {m} disagree"
        if got != r:
            return f"n = {n}: a(n) mod {m} = {got}, recorded {r}"
        if not non_square_mod(r, m):
            return f"n = {n}: {r} is a square mod {m}"
    if "sieve" in data:
        return check_sieve(data["sieve"], hi)
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        print(f"verify.py: cannot read {path}: {e}", file=sys.stderr)
        return 1
    err = check(data)
    if err:
        print(f"verify.py: FAIL ({path.name}): {err}", file=sys.stderr)
        return 1
    lo, hi = data["claim_no_square"]
    if "sieve" in data:
        hi = max(hi, data["sieve"]["range"][1])
    print(f"verify.py: OK ({path.name}): a(n) is not a square for {lo} <= n <= {hi}")
    print(f"CLAIM: a(n) of OEIS A113257 is not a square for any n with {lo} <= n <= {hi}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
