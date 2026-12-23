#!/usr/bin/env python3
"""Reviewer's separate checker for problems/total_collapse_primes (account D review, 2026-12-22).

Own code, exact integers only, nothing imported from problems/. It reads the recorded data
(result.json and the codes_<oeis>.xz files beside it) and re-derives what it can.

    python3 docs/review-d/total_collapse_primes_check.py [PATH] [options]

PATH      a result.json (default: problems/total_collapse_primes/result.json)
--small=N the bound below which every prime is decided from the definition (default 200000)
--sample=K random certificates per family above that bound (default 300)
--lemmas  also test, at EVERY prime of A401667, A400024, A400025, that code 1 sits exactly where
          the lemma condition holds (Jacobi symbols / residue classes; about 17 million primes)
--c       also build total_collapse_primes_check.c and decide every prime <= N by the whole
          functional graph (in-degree peeling) in C, and compare with this script and the codes
--c-certs also re-check EVERY recorded code in C (all orbit, escape and lemma certificates up
          to the recorded bounds, and a full traversal of every term)

Families (p prime, f a map on GF(p), A a set with f(A) in A; p is a term iff every x reaches A,
that is, iff every periodic point of f lies in A):
  A401667  p >= 5, f(u) = (u^3 - 7u)/6,                A = {-1, 0, 1}
  A400024  f(x) = V8(x)^2, V8 = V2 o V2 o V2, V2 = x^2 - 2,   A = {1}
  A400025  f(x) = V9(x)^2, V9 = V3 o V3, V3 = x(x^2 - 3),     A = {0}
  A402158  f(z) = (z + 2) P(z) + z,                     A = {-2}
           P(z) = z^7 + 5z^6 + 6z^5 - 2z^4 - 4z^3 + 2z^2 + 9z - 1

What it checks:
  1. the polynomial identities behind the four exclusion lemmas, over Z;
  2. the record: one code per prime 5 <= p <= hi (own sieve), code 0 exactly at the terms,
     code 255 exactly at the escape primes; the terms against the OEIS data read 2026-12-22;
     how many certificates the repository's verify.py does not re-check;
  3. every prime p < N (2 and 3 included where the sequence is defined): term or not, decided
     here from the definition by a traversal that finds every cycle and tests it against A
     (for p <= 3000 a second time by removing in-degree-0 points); compared with the codes,
     the recorded terms and the OEIS data;
  4. every recorded certificate with p < N, every escape, and K random certificates per family
     above N, each by this script's own reading of the certificate kind: orbit codes by Floyd's
     method (a cycle point m, then the whole cycle, which must avoid A and close); lemma codes
     by an explicit periodic point outside A checked by direct evaluation.
Exit code 0 iff everything agrees.
"""

from __future__ import annotations

import base64
import bisect
import hashlib
import json
import lzma
import random
import subprocess
import sys
import tempfile
import time
from array import array
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECORD = HERE.parents[1] / "problems" / "total_collapse_primes" / "result.json"
CSRC = HERE / "total_collapse_primes_check.c"

# OEIS data, read 2026-12-22 (A401667 #7, A400024 #5, A400025 #5, A402158 #6)
OEIS = {
    "A401667": [5, 7, 13, 19, 31, 47, 59, 73, 151, 331, 401, 1943069, 83584483, 158450797, 1554906533],
    "A400024": [3, 5, 13, 17, 23, 47, 71, 89, 193, 313, 863, 1103, 1777, 107183, 84814153, 342037921],
    "A400025": [2, 11, 73, 1297, 6733, 7393, 658871, 1295447],
    "A402158": [3, 7, 17, 233, 1373, 1531, 5861, 27427, 52937, 125287],
}
FIRST_PRIME = {"A401667": 5, "A400024": 2, "A400025": 2, "A402158": 2}
CFAM = {"A401667": 1, "A400024": 2, "A400025": 3, "A402158": 4}
PCOEF = [1, 5, 6, -2, -4, 2, 9, -1]  # P(z), leading coefficient first

# constants of the repository's verify.py, used only to count what it leaves unchecked
VERIFY_CERT_BOUND = 100000
VERIFY_SAMPLE = 300
VERIFY_TERM_BOUND = 2000000


class Failure(Exception):
    pass


def need(cond: bool, msg: str) -> None:
    if not cond:
        raise Failure(msg)


# --- 1. polynomial identities over Z (coefficient lists, lowest degree first) ----------------


def padd(a, b):
    n = max(len(a), len(b))
    r = [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]
    while len(r) > 1 and r[-1] == 0:
        r.pop()
    return r


def pmul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    while len(r) > 1 and r[-1] == 0:
        r.pop()
    return r


def pscale(a, k):
    return padd([0], [k * c for c in a])


def pcomp(a, b):
    r = [0]
    for c in reversed(a):
        r = padd(pmul(r, b), [c])
    return r


def peval(a, x):
    s = 0
    for c in reversed(a):
        s = s * x + c
    return s


def check_identities() -> None:
    u = [0, 1]
    # A401667. N = 6 K(u) = u^3 - 7u.
    N = [0, -7, 0, 1]
    need(padd(N, [-6]) == pmul(pmul([1, 1], [2, 1]), [-3, 1]), "6(K - 1) = (u+1)(u+2)(u-3)")
    need(padd(N, [6]) == pmul(pmul([-1, 1], [-2, 1]), [3, 1]), "6(K + 1) = (u-1)(u-2)(u+3)")
    need(peval(N, 0) == 0 and peval(N, 1) == -6 and peval(N, -1) == 6, "K(0)=0, K(1)=-1, K(-1)=1")
    need(padd(N, pscale(u, -6)) == pmul(u, [-13, 0, 1]), "6(K(u) - u) = u(u^2 - 13)")
    # 6^4 (K(K(u)) - u) = N^3 - 7*36 N - 6^4 u
    lhs = padd(padd(pmul(pmul(N, N), N), pscale(N, -252)), pscale(u, -1296))
    quartic = [36, 0, -7, 0, 1]
    need(lhs == pmul(pmul(pmul(u, [-1, 0, 1]), [-13, 0, 1]), quartic),
         "6^4 (K(K(u)) - u) = u(u^2-1)(u^2-13)(u^4-7u^2+36)")
    # (u^2 + 6)^2 - 19 u^2 = quartic, so with a^2 = 19: quartic = (u^2 - au + 6)(u^2 + au + 6)
    need(padd(pmul([6, 0, 1], [6, 0, 1]), pscale([0, 0, 1], -19)) == quartic, "quartic = (u^2+6)^2 - 19u^2")
    # u = (a + s)/2, a^2 = 19, s^2 = -5: 4(u^2 - au + 6) = s^2 - a^2 + 24
    need(-5 - 19 + 24 == 0, "u = (a+s)/2 is a root of u^2 - au + 6")
    # a root in A = {0, 1, -1}: quartic(0) = 36, quartic(+-1) = 30; u^2 - 13 at 0, +-1: -13, -12
    need(peval(quartic, 0) == 36 and peval(quartic, 1) == 30 and peval(quartic, -1) == 30, "quartic on A")
    need(peval([-13, 0, 1], 0) == -13 and peval([-13, 0, 1], 1) == -12, "u^2 - 13 on A")
    # A400024. V2(w) - 1 = w^2 - 3, V2(w) + 1 = w^2 - 1, V8 = V2 o V2 o V2, V8(+-1) = -1.
    V2 = [-2, 0, 1]
    need(padd(V2, [-1]) == [-3, 0, 1] and padd(V2, [1]) == [-1, 0, 1], "V2 -+ 1")
    V8 = pcomp(V2, pcomp(V2, V2))
    need(len(V8) == 9 and V8[-1] == 1, "deg V8 = 8, monic")
    need(peval(V8, 1) == -1 and peval(V8, -1) == -1 and peval(V8, 0) == 2, "V8(+-1) = -1, V8(0) = 2")
    need(V8 == padd(pmul(pmul(padd(pmul(V2, V2), [-2]), padd(pmul(V2, V2), [-2])), [1]), [-2]),
         "V8 = ((x^2-2)^2-2)^2 - 2")
    # A400025. V3 = x(x^2 - 3); V9 = V3 o V3 = x(x^2-3)(x^6 - 6x^4 + 9x^2 - 3).
    V3 = [0, -3, 0, 1]
    V9 = pcomp(V3, V3)
    need(V9 == pmul(pmul(u, [-3, 0, 1]), [-3, 0, 9, 0, -6, 0, 1]), "V9 factorisation")
    need(V3 == pmul(u, [-3, 0, 1]), "V3 = x(x^2 - 3)")
    # A402158. P(-2) = -11, T(-2) = -2, T(0) = -2, T(z) - z = (z + 2) P(z) by definition.
    P = list(reversed(PCOEF))
    T = padd(pmul([2, 1], P), u)
    need(peval(P, -2) == -11 and peval(T, -2) == -2 and peval(T, 0) == -2, "P(-2) = -11, T(-2) = T(0) = -2")
    need(padd(T, pscale(u, -1)) == pmul([2, 1], P) and len(T) == 9, "T - z = (z+2)P, deg 8")


# --- the four maps ---------------------------------------------------------------------------


def make(name: str, p: int):
    """(f, A) over GF(p), straight from the OEIS names."""
    if name == "A401667":
        need(p >= 5, "A401667 needs p >= 5")
        i6 = pow(6, -1, p)
        return (lambda x: (x * x * x - 7 * x) * i6 % p), frozenset({0, 1, p - 1})
    if name == "A400024":
        def f(x):
            x = (x * x - 2) % p
            x = (x * x - 2) % p
            x = (x * x - 2) % p
            return x * x % p
        return f, frozenset({1 % p})
    if name == "A400025":
        def g(x):
            x = (x * x * x - 3 * x) % p
            x = (x * x * x - 3 * x) % p
            return x * x % p
        return g, frozenset({0})
    if name == "A402158":
        c1, c2, c3, c4, c5, c6, c7 = PCOEF[1:]
        def h(z):
            s = ((((((z + c1) * z + c2) * z + c3) * z + c4) * z + c5) * z + c6) * z + c7
            return ((z + 2) * s + z) % p
        return h, frozenset({(-2) % p})
    raise Failure(f"unknown family {name}")


def is_term(name: str, p: int) -> bool:
    """Every cycle of f on GF(p) is found and tested: True iff all of them lie in A."""
    f, A = make(name, p)
    st = bytearray(p)  # 0 new, 1 on the current path, 2 finished
    for x in range(p):
        if st[x]:
            continue
        c = x
        while st[c] == 0:
            st[c] = 1
            c = f(c)
        if st[c] == 1:  # the path from x closed a cycle through c
            d = c
            while True:
                if d not in A:
                    return False
                d = f(d)
                if d == c:
                    break
        c = x
        while st[c] == 1:
            st[c] = 2
            c = f(c)
    return True


def is_term_peel(name: str, p: int) -> bool:
    """Second method: remove points of in-degree 0 until none is left; the rest is the set of
    periodic points; term iff that set is exactly A."""
    f, A = make(name, p)
    F = [f(x) for x in range(p)]
    deg = [0] * p
    for y in F:
        deg[y] += 1
    stack = [x for x in range(p) if deg[x] == 0]
    gone = bytearray(p)
    while stack:
        x = stack.pop()
        gone[x] = 1
        y = F[x]
        deg[y] -= 1
        if deg[y] == 0:
            stack.append(y)
    periodic = {x for x in range(p) if not gone[x]}
    need(A <= periodic, f"{name}: A is not periodic at p = {p}")
    return periodic == set(A)


def orbit_cert(name: str, p: int, x: int) -> bool:
    """True iff the orbit of x ends in a cycle none of whose points is in A (Floyd)."""
    f, A = make(name, p)
    x %= p
    t, h = f(x), f(f(x))
    while t != h:
        t, h = f(t), f(f(h))
    c = t  # t = f^k(x) = f^(2k)(x) with k >= 1, so t is periodic
    while True:
        if c in A:
            return False
        c = f(c)
        if c == t:
            return True


# --- lemma conditions and explicit witnesses --------------------------------------------------


def jacobi(a: int, n: int) -> int:
    """Jacobi symbol (a/n), n odd positive; own binary algorithm (no modular powers)."""
    a %= n
    r = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                r = -r
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            r = -r
        a %= n
    return r if n == 1 else 0


def lemma_condition(name: str, p: int) -> bool:
    """The condition under which the lemma (proved in the review draft) excludes p >= 5."""
    if name == "A401667":
        return jacobi(13, p) == 1 or (jacobi(19, p) == 1 and jacobi(-5, p) == 1)
    if name == "A400024":
        return p % 12 == 7
    if name == "A400025":
        return jacobi(3, p) == -1
    raise Failure("no arithmetic condition is used for A402158")


def sqrt_mod(a: int, p: int) -> int:
    """A square root of a mod p by Cipolla's method in GF(p)[t]/(t^2 - w); the caller checks it."""
    a %= p
    if a == 0:
        return 0
    b = 0
    while jacobi(b * b - a, p) != -1:
        b += 1
    w = (b * b - a) % p
    r0, r1, s0, s1, e = 1, 0, b, 1, (p + 1) // 2  # (b + t)^((p+1)/2)
    while e:
        if e & 1:
            r0, r1 = (r0 * s0 + r1 * s1 * w) % p, (r0 * s1 + r1 * s0) % p
        s0, s1 = (s0 * s0 + s1 * s1 * w) % p, 2 * s0 * s1 % p
        e >>= 1
    return r0


def pm_rem(a, g, p):
    a = [c % p for c in a]
    dg = len(g) - 1
    inv = pow(g[-1], -1, p)
    for i in range(len(a) - 1, dg - 1, -1):
        q = a[i] * inv % p
        if q:
            for j in range(dg + 1):
                a[i - dg + j] = (a[i - dg + j] - q * g[j]) % p
    a = a[:dg]
    while a and a[-1] == 0:
        a.pop()
    return a


def pm_mulrem(a, b, g, p):
    if not a or not b:
        return []
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return pm_rem(r, g, p)


def pm_pow(base, e, g, p):
    r, b = pm_rem([1], g, p), pm_rem(base, g, p)
    while e:
        if e & 1:
            r = pm_mulrem(r, b, g, p)
        b = pm_mulrem(b, b, g, p)
        e >>= 1
    return r


def pm_gcd(a, b, p):
    while b:
        a, b = b, pm_rem(a, b, p)
    return a


def root_of_P(p: int):
    """A root of P in GF(p) (p odd), or None. gcd with x^p - x, then equal-degree splitting."""
    g = [c % p for c in reversed(PCOEF)]
    h = pm_pow([0, 1], p, g, p)
    h = h + [0] * (2 - len(h))
    h[1] = (h[1] - 1) % p
    while h and h[-1] == 0:
        h.pop()
    lin = pm_gcd(g, h, p) if h else g
    a = 0
    while len(lin) > 2 and a < 400:
        w = pm_pow([a, 1], (p - 1) // 2, lin, p)
        w = w + [0] * (1 - len(w))
        w[0] = (w[0] - 1) % p
        while w and w[-1] == 0:
            w.pop()
        if w:
            d = pm_gcd(lin, w, p)
            if 2 <= len(d) < len(lin):
                lin = d
        a += 1
    if len(lin) != 2:
        return None
    return (-lin[0]) * pow(lin[1], -1, p) % p


def lemma_cert(name: str, p: int) -> bool:
    """Code 1 at p: an explicit periodic point outside A, checked by direct evaluation."""
    f, A = make(name, p)
    if name == "A401667":
        if jacobi(13, p) == 1:
            r = sqrt_mod(13, p)
            return r * r % p == 13 % p and f(r) == r and r not in A
        if jacobi(19, p) == 1 and jacobi(-5, p) == 1:
            a, s = sqrt_mod(19, p), sqrt_mod(-5, p)
            u = (a + s) * pow(2, -1, p) % p
            return a * a % p == 19 % p and s * s % p == (-5) % p and f(f(u)) == u and u not in A
        return False
    if name == "A400024":
        # lemma: for p = 7 mod 12 the basin of 1 is {1, -1}; so the orbit of 2 never meets 1
        return p % 12 == 7 and orbit_cert(name, p, 2)
    if name == "A400025":
        # lemma: for (3/p) = -1 the basin of 0 is {0}; so the orbit of 2 never meets 0
        return jacobi(3, p) == -1 and orbit_cert(name, p, 2)
    r = root_of_P(p)
    return r is not None and peval(list(reversed(PCOEF)), r) % p == 0 and f(r) == r and r not in A


def cert_ok(name: str, p: int, code: int, esc: dict[int, int]) -> bool:
    if code == 1:
        return lemma_cert(name, p)
    if 2 <= code <= 254:
        return code < p and orbit_cert(name, p, code)
    if code == 255:
        return p in esc and 0 <= esc[p] < p and orbit_cert(name, p, esc[p])
    return False


# --- primes ----------------------------------------------------------------------------------


def primes_upto(n: int) -> array:
    """All primes <= n (own sieve over the odd numbers)."""
    out = array("I", [2] if n >= 2 else [])
    half = (n + 1) // 2  # index i stands for 2i + 1
    s = bytearray(b"\x01") * half
    if half:
        s[0] = 0
    i = 1
    while (2 * i + 1) * (2 * i + 1) <= n:
        if s[i]:
            q = 2 * i + 1
            first = (q * q) // 2
            s[first::q] = bytes(len(range(first, half, q)))
        i += 1
    i = s.find(1)
    while i != -1:
        out.append(2 * i + 1)
        i = s.find(1, i + 1)
    return out


# --- the record ------------------------------------------------------------------------------


def load(path: Path):
    def nofloat(s):
        raise Failure(f"float {s} in the record")
    data = json.loads(path.read_text(), parse_float=nofloat)
    fams = {}
    for fam in data["families"]:
        name = fam["oeis"]
        need(name in OEIS and name not in fams, f"unexpected or repeated family {name}")
        need(type(fam["hi"]) is int and fam["lo"] == 5 and 5 <= fam["hi"] < 2**31, f"{name}: lo/hi")
        if "codes_file" in fam:
            raw = (path.parent / fam["codes_file"]).read_bytes()
            need(hashlib.sha256(raw).hexdigest() == fam["codes_sha256"], f"{name}: codes hash")
        else:
            raw = base64.b64decode(fam["codes_b64"], validate=True)
        fam["codes"] = lzma.decompress(raw)
        need(all(type(t) is int for t in fam["terms"]), f"{name}: terms")
        need(all(type(e) is list and len(e) == 2 and type(e[0]) is int and type(e[1]) is int
                 for e in fam["escapes"]), f"{name}: escapes")
        fams[name] = fam
    return fams


def check_family(name: str, fam: dict, allp: array, small: int, sample: int, opts: set[str]) -> None:
    hi, codes, terms = fam["hi"], fam["codes"], fam["terms"]
    esc = {}
    for p, x in fam["escapes"]:
        need(p not in esc, f"{name}: escape prime {p} twice")
        esc[p] = x
    lo_i = bisect.bisect_left(allp, 5)
    hi_i = bisect.bisect_right(allp, hi)
    n = hi_i - lo_i
    # 2. coverage
    need(len(codes) == n, f"{name}: {len(codes)} codes for {n} primes in [5, {hi}]")
    zero = [allp[lo_i + k] for k in range(n) if codes[k] == 0] if codes.count(0) <= 1000 else None
    need(zero is not None, f"{name}: too many code-0 primes")
    need(terms == sorted(set(terms)) and all(2 <= t <= hi for t in terms), f"{name}: terms not sorted in [2, hi]")
    need(zero == [t for t in terms if t >= 5], f"{name}: code 0 is not exactly at the terms >= 5")
    e255 = [allp[lo_i + k] for k in range(n) if codes[k] == 255] if codes.count(255) <= 100000 else None
    need(e255 is not None and e255 == sorted(esc), f"{name}: code 255 is not exactly at the escape primes")
    need(terms == [t for t in OEIS[name] if t <= hi], f"{name}: terms differ from the OEIS data up to {hi}")
    nl = codes.count(1)
    no = n - len(zero) - nl - len(e255)
    print(f"{name}: {n} primes in [5, {hi}]: {len(zero)} terms, {nl} lemma codes, {no} orbit codes 2..254, "
          f"{len(e255)} escapes; terms {terms} = OEIS data <= {hi}")
    # what the repository's verify.py leaves to the C scan (its constants; its seeded sample replayed)
    kc = bisect.bisect_right(allp, VERIFY_CERT_BOUND) - lo_i
    kc = max(0, min(kc, n))
    rng = random.Random(hashlib.sha256(codes).digest())
    pos = set(rng.sample(range(kc, n), min(VERIFY_SAMPLE, n - kc))) | {n - 1} if n > kc else set()
    above = codes[kc:]
    ab_l, ab_e = above.count(1), above.count(255)
    ab_o = len(above) - above.count(0) - ab_l - ab_e
    s_l = sum(1 for k in pos if codes[k] == 1)
    s_o = sum(1 for k in pos if 2 <= codes[k] <= 254)
    big_terms = [t for t in terms if t > VERIFY_TERM_BOUND]
    print(f"   above {VERIFY_CERT_BOUND}: {ab_o} orbit codes ({s_o} in verify.py's sample, {ab_o - s_o} not), "
          f"{ab_l} lemma codes ({s_l} in the sample, {ab_l - s_l} not), {ab_e} escapes (all re-checked there); "
          f"terms above {VERIFY_TERM_BOUND} (traversed by verify.py only with --terms): {big_terms}")
    # 3. every prime below `small` from the definition
    t0 = time.time()
    mine = []
    kmax = bisect.bisect_left(allp, min(small, hi + 1))
    for k in range(kmax):
        p = allp[k]
        if p < FIRST_PRIME[name]:
            continue
        t = is_term(name, p)
        if p <= 3000:
            need(is_term_peel(name, p) == t, f"{name}: the two methods disagree at p = {p}")
        if t:
            mine.append(p)
        if p >= 5:
            code = codes[k - lo_i]
            need((code == 0) == t, f"{name}: p = {p} is {'a term' if t else 'not a term'} but has code {code}")
            # 4a. the recorded certificate, by this script's reading
            if code:
                need(cert_ok(name, p, code, esc), f"{name}: certificate (code {code}) fails at p = {p}")
                if code == 1 and name != "A402158":
                    need(lemma_condition(name, p), f"{name}: code 1 without the lemma condition at p = {p}")
    bound = min(small, hi + 1)
    need(mine == [t for t in terms if t < bound], f"{name}: terms below {bound} differ: mine {mine}")
    need(mine == [t for t in OEIS[name] if t < bound], f"{name}: OEIS terms below {bound} differ: mine {mine}")
    print(f"   every prime < {bound} decided from the definition: terms {mine}; codes, recorded terms and "
          f"OEIS agree; every nonzero code there re-checked as a certificate ({time.time() - t0:.0f} s)")
    # 4b. escapes and a random sample above
    for p, x in esc.items():
        need(orbit_cert(name, p, x) and 0 <= x < p, f"{name}: escape certificate fails at p = {p}")
    rng2 = random.Random(f"review-d total_collapse_primes {name} 2026-12-22")
    k0 = kmax - lo_i
    pick = sorted(rng2.sample(range(k0, n), min(sample, n - k0))) if n > k0 else []
    cnt = {"lemma": 0, "orbit": 0}
    t0 = time.time()
    for k in pick:
        p, code = allp[lo_i + k], codes[k]
        if code in (0, 255):
            continue
        need(cert_ok(name, p, code, esc), f"{name}: sampled certificate (code {code}) fails at p = {p}")
        cnt["lemma" if code == 1 else "orbit"] += 1
    print(f"   {len(esc)} escapes re-checked; {len(pick)} random primes above {bound}: {cnt['orbit']} orbit and "
          f"{cnt['lemma']} lemma certificates re-checked ({time.time() - t0:.0f} s)")
    # --lemmas: code 1 exactly where the lemma condition holds, at every prime
    if "--lemmas" in opts and name != "A402158":
        t0 = time.time()
        c1 = 0
        for k in range(n):
            p, code = allp[lo_i + k], codes[k]
            cond = lemma_condition(name, p)
            if code == 1:
                c1 += 1
                need(cond, f"{name}: code 1 without the lemma condition at p = {p}")
            else:
                need(not cond, f"{name}: lemma condition holds at p = {p} but the code is {code}")
        print(f"   --lemmas: the lemma condition holds at all {c1} code-1 primes and at no other prime "
              f"({time.time() - t0:.0f} s)")


def run_c(fams: dict, small: int, opts: set[str]) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "tcp_check"
        subprocess.run(["cc", "-O2", "-o", str(exe), str(CSRC)], check=True)
        for name, fam in fams.items():
            if "--c" in opts:
                n = min(small - 1, fam["hi"])
                res = subprocess.run([str(exe), "full", str(CFAM[name]), str(n)], capture_output=True, text=True)
                need(res.returncode == 0, f"{name}: C full mode failed: {res.stderr[-300:]}")
                cterms = [int(line.split()[1]) for line in res.stdout.splitlines() if line.startswith("T ")]
                need(cterms == [t for t in fam["terms"] if t <= n], f"{name}: C full-graph terms differ: {cterms}")
                print(f"{name}: C in-degree peeling over every prime <= {n}: terms {cterms} (agree)")
            if "--c-certs" in opts:
                cf, ef = Path(tmp) / "codes.bin", Path(tmp) / "escapes.txt"
                cf.write_bytes(fam["codes"])
                ef.write_text("".join(f"{p} {x}\n" for p, x in fam["escapes"]))
                res = subprocess.run([str(exe), "certs", str(CFAM[name]), str(fam["hi"]), str(cf), str(ef)],
                                     capture_output=True, text=True)
                tail = [line for line in res.stdout.splitlines() if not line.startswith("TERM")]
                print(f"{name}: C certs: " + " | ".join(tail[-2:]))
                need(res.returncode == 0 and tail and tail[-1] == "RESULT ok",
                     f"{name}: C certificate check failed: " + " | ".join(tail[:5]))
                cterm = [int(line.split()[1]) for line in res.stdout.splitlines()
                         if line.startswith("TERM") and line.endswith(" collapses")]
                need(cterm == [t for t in fam["terms"] if t >= 5], f"{name}: C term traversals differ: {cterm}")


def main(argv: list[str]) -> int:
    opts = {a for a in argv if a.startswith("--")}
    paths = [a for a in argv if not a.startswith("--")]
    small, sample = 200000, 300
    for o in opts:
        if o.startswith("--small="):
            small = int(o.split("=", 1)[1])
        if o.startswith("--sample="):
            sample = int(o.split("=", 1)[1])
    path = Path(paths[0]) if paths else RECORD
    try:
        check_identities()
        print("identities behind the lemmas: ok")
        fams = load(path)
        allp = primes_upto(max(max(f["hi"] for f in fams.values()), small))
        for name, fam in fams.items():
            check_family(name, fam, allp, small, sample, opts)
        if opts & {"--c", "--c-certs"}:
            run_c(fams, small, opts)
    except (Failure, KeyError, ValueError, TypeError, lzma.LZMAError, OSError, subprocess.CalledProcessError) as exc:
        print(f"total_collapse_primes_check: FAIL: {exc}", file=sys.stderr)
        return 1
    print("total_collapse_primes_check: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
