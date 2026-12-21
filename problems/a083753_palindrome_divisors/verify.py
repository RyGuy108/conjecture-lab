"""Independently re-check the recorded values of OEIS A083753 (smallest palindrome with exactly
n divisors) for n > 45.

Run from the repo root:
    python3 problems/a083753_palindrome_divisors/verify.py            # the recorded result
    python3 problems/a083753_palindrome_divisors/verify.py PATH       # another input, e.g. a control

Input: JSON {"sequence": "A083753", "c_exhaustive_below": B, "c_squares_below": S,
"terms": [{"n", "a", "min"}]}.
For every term this script checks, with its own code and Python integers only:
  * a is a decimal palindrome and tau(a) = n, by factorising a (trial division, Miller-Rabin
    with the 13 prime bases 2..41, deterministic below 3.3e24, Pollard-Brent rho; a number
    >= 3.3e24 whose primality is needed is an error, never a guess);
  * minimality, by the method named in "min":
      "scan"    every palindrome P < a is factored and tau(P) != n (allowed only for a < 10^9);
      "squares" n is odd, so a palindrome with n divisors is a square x^2; every x with
                x^2 < a and x^2 a palindrome has tau(x^2) != n;
      "shape"   from n alone it derives pairs (t, B) such that every P < a with tau(P) = n is
                divisible by p^t for some prime p <= B (lemma below); it lists every palindrome
                below a divisible by such a p^t (prefix/residue enumeration, a different method
                from the C meet-in-the-middle search) and checks tau != n for each;
      "c_exhaustive"  rests on the recorded exhaustive C scan of all palindromes below
                c_exhaustive_below (paltau.c); only a < c_exhaustive_below is checked here.
      "c_squares"  n is odd (so a palindrome with n divisors is a square); rests on the
                recorded C scan of all palindromic squares below c_squares_below (palsq.c);
                only that n is odd and a < c_squares_below are checked here.
Shape lemma: if tau(P) = n then the exponents of P, plus one, multiply to n. For one exponent
multiset and a threshold t among its values, let S_t be the sum of the exponents >= t; the least
prime p with exponent >= t has p^S_t <= P, so p^t | P with p <= P^(1/S_t). Any threshold per
multiset is sound; the script picks a cheap one.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MR_LIMIT = 3317044064679887385961981  # bases 2..41 are deterministic below this
SMALL = [p for p in range(2, 1000) if all(p % d for d in range(2, math.isqrt(p) + 1))]


def is_pal(x: int) -> bool:
    s = str(x)
    return s == s[::-1]


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for p in SMALL[:13]:
        if n % p == 0:
            return n == p
    if n >= MR_LIMIT:
        raise ValueError(f"cannot certify primality of {n}")
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in SMALL[:13]:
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


def brent(n: int) -> int:
    """A nontrivial factor of the odd composite n (Pollard rho, Brent's cycle finding)."""
    for c in range(1, 500):
        y, r, q, g, x, ys = 2, 1, 1, 1, 2, 2
        m = 64
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = math.gcd(q, n)
                k += m
            r *= 2
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = math.gcd(abs(x - ys), n)
        if g != n:
            return g
    raise ValueError(f"rho failed on {n}")


def factor(n: int) -> dict[int, int]:
    f: dict[int, int] = {}
    for p in SMALL:
        if p * p > n:
            break
        while n % p == 0:
            f[p] = f.get(p, 0) + 1
            n //= p
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if m < SMALL[-1] ** 2 or is_prime(m):  # m has no prime factor below 997
            f[m] = f.get(m, 0) + 1
            continue
        r = math.isqrt(m)
        if r * r == m:
            stack += [r, r]
            continue
        d = brent(m)
        stack += [d, m // d]
    return f


def tau(n: int) -> int:
    t = 1
    for e in factor(n).values():
        t *= e + 1
    return t


def multisets(n: int, maxf: int = 0) -> list[list[int]]:
    """Factorisations n = f1 * f2 * ... with f1 >= f2 >= ... >= 2, as exponent lists f - 1."""
    if n == 1:
        return [[]]
    out = []
    for f in range(min(n, maxf or n), 1, -1):
        if n % f == 0:
            for rest in multisets(n // f, f):
                out.append([f - 1] + rest)
    return out


def iroot(x: int, k: int) -> int:
    """floor(x^(1/k)) for x >= 0, k >= 1, by bisection on integers."""
    lo, hi = 0, 1 << (x.bit_length() // k + 1)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid**k <= x:
            lo = mid
        else:
            hi = mid - 1
    return lo


def primes_upto(b: int) -> list[int]:
    return [p for p in range(2, b + 1) if all(p % d for d in range(2, math.isqrt(p) + 1))]


def shape_pairs(n: int, x: int) -> list[tuple[int, int]]:
    """Pairs (t, B): every P <= x with tau(P) = n has p^t | P for some prime p <= B."""
    pairs = set()
    for ms in multisets(n):
        best = None
        for t in sorted(set(ms)):
            s = sum(a for a in ms if a >= t)
            b = iroot(x, s)
            cost = sum(x // p**t for p in primes_upto(b))  # rough count of multiples; choice only
            if best is None or cost < best[0]:
                best = (cost, t, b)
        assert best is not None
        pairs.add((best[1], best[2]))
    keep = [p for p in pairs if not any(q != p and q[0] <= p[0] and q[1] >= p[1] for q in pairs)]
    return sorted(keep)


def inverse(a: int, m: int) -> int:
    """a^(-1) mod m for gcd(a, m) = 1 (extended Euclid)."""
    r0, r1, s0, s1 = a % m, m, 1, 0
    while r1:
        qq = r0 // r1
        r0, r1, s0, s1 = r1, r0 - qq * r1, s1, s0 - qq * s1
    assert r0 == 1
    return s0 % m


def pals_divisible(m: int, x: int):
    """Every palindrome P < x with m | P. For a digit length L and a prefix length j <= L, the
    last j digits of P are its first j digits reversed (R), so P = k*m and P = R (mod 10^j) fix
    k modulo 10^j / gcd(m, 10^j); k then runs over that class inside the prefix's interval."""
    for L in range(1, len(str(x - 1)) + 1):
        hi_l = min(10**L - 1, x - 1)
        if m > hi_l:
            continue
        best = None
        for j in range(1, L + 1):
            cost = 9 * 10 ** (j - 1) // math.gcd(m, 10**j) + 10 ** (L - j) // m
            if best is None or cost < best[0]:
                best = (cost, j)
        assert best is not None
        j = best[1]
        g = math.gcd(m, 10**j)
        mm = 10**j // g
        minv = inverse(m // g, mm) if mm > 1 else 0
        # R's digits from the units digit up (the units digit is P's leading digit, nonzero),
        # pruned by R = 0 (mod gcd(m, 10^i)) at each depth i, a necessary condition for m | P
        stack = [(0, 0)]
        while stack:
            r, i = stack.pop()
            if i < j:
                for d in range(1 if i == 0 else 0, 10):
                    r2 = r + d * 10**i
                    if r2 % math.gcd(m, 10 ** (i + 1)) == 0:
                        stack.append((r2, i + 1))
                continue
            a = int(str(r).zfill(j)[::-1])
            plo, phi = a * 10 ** (L - j), min((a + 1) * 10 ** (L - j) - 1, hi_l)
            k0 = (r // g) * minv % mm if mm > 1 else 0
            k = -(-plo // m)
            k += (k0 - k) % mm
            while k * m <= phi:
                if is_pal(k * m):
                    yield k * m
                k += mm


def check_shape(n: int, a: int) -> tuple[bool, int]:
    done: set[int] = set()
    for t, b in shape_pairs(n, a - 1):
        for p in primes_upto(b):
            for pal in pals_divisible(p**t, a):
                if pal in done:
                    continue
                done.add(pal)
                if tau(pal) == n:
                    return False, len(done)
    return True, len(done)


def pal_list(below: int) -> list[int]:
    out = []
    for L in range(1, len(str(below - 1)) + 1):
        h = (L + 1) // 2
        for f in range(10 ** (h - 1) if h > 1 else 1, 10**h):
            s = str(f)
            p = int(s + s[::-1][L % 2 :])
            if p < below:
                out.append(p)
    return out


def check(data: dict) -> list[str]:
    keys = {"sequence", "c_exhaustive_below", "c_squares_below", "terms"}
    assert isinstance(data, dict) and set(data) == keys, "keys"
    assert data["sequence"] == "A083753", "sequence"
    cb = data["c_exhaustive_below"]
    assert type(cb) is int and cb > 0, "c_exhaustive_below"
    cs = data["c_squares_below"]
    assert type(cs) is int and cs > 0, "c_squares_below"
    terms = data["terms"]
    assert isinstance(terms, list) and terms, "terms"
    ns = [t["n"] for t in terms]
    assert len(set(ns)) == len(ns), "duplicate n"
    log = []
    scan = []
    for t in terms:
        assert isinstance(t, dict) and set(t) == {"n", "a", "min"}, f"term keys {t}"
        n, a, how = t["n"], t["a"], t["min"]
        assert type(n) is int and type(a) is int and 46 <= n <= 100 and a >= 1, f"term {t}"
        assert how in ("scan", "squares", "shape", "c_exhaustive", "c_squares"), f"method {how}"
        assert is_pal(a), f"a({n}) = {a} is not a palindrome"
        ta = tau(a)
        assert ta == n, f"tau({a}) = {ta}, not {n}"
        if how == "scan":
            assert a < 10**9, "scan is only for terms below 10^9"
            scan.append(t)
        elif how == "squares":
            assert n % 2 == 1, "squares needs odd n"
            x = 1
            while x * x < a:
                if is_pal(x * x):
                    tt = 1
                    for e in factor(x).values():
                        tt *= 2 * e + 1
                    assert tt != n, f"square {x * x} < {a} has {n} divisors"
                x += 1
            log.append(f"a({n}) = {a}: every palindromic square below it checked")
        elif how == "shape":
            ok, seen = check_shape(n, a)
            assert ok, f"a palindrome below {a} has {n} divisors"
            log.append(f"a({n}) = {a}: {seen} forced-shape palindromes below it, none with tau = {n}")
        elif how == "c_squares":
            assert n % 2 == 1 and a < cs, f"a({n}) = {a}: c_squares needs odd n and a < {cs}"
            log.append(f"a({n}) = {a}: minimality rests on the C scan of squares below {cs}")
        else:
            assert a < cb, f"a({n}) = {a} is not below the exhaustive bound {cb}"
            log.append(f"a({n}) = {a}: minimality rests on the C scan below {cb}")
    if scan:
        top = max(t["a"] for t in scan)
        first: dict[int, int] = {}
        for p in pal_list(top):
            tp = tau(p)
            first.setdefault(tp, p)
        for t in scan:
            assert t["n"] not in first or first[t["n"]] >= t["a"], (
                f"{first.get(t['n'])} < {t['a']} has {t['n']} divisors"
            )
        log.append(f"{len(scan)} terms: every palindrome below {top} factored")
    return log


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        log = check(json.loads(path.read_text()))
    except (AssertionError, KeyError, TypeError, ValueError) as exc:
        print(f"verify.py: rejected {path}: {exc}", file=sys.stderr)
        return 1
    for line in log:
        print(line)
    print(f"verify.py: accepted {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
