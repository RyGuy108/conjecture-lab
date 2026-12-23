"""Independently re-check complete lists of total-collapse primes (OEIS A401667, A400024, A400025,
A402158).

    python3 problems/total_collapse_primes/verify.py [PATH]          # default: result.json
    python3 problems/total_collapse_primes/verify.py PATH --terms    # also traverse large terms
    python3 problems/total_collapse_primes/verify.py PATH --all-lemmas --families=A401667,A400024

Families (p prime; f on GF(p); A an f-invariant set; p is a term iff every x reaches A):
  A401667  p >= 5, f(u) = (u^3 - 7u)/6,                         A = {-1, 0, 1}
  A400024  f(x) = V8(x)^2, V8(x) = ((x^2 - 2)^2 - 2)^2 - 2,        A = {1}
  A400025  f(x) = V9(x)^2, V9 = V3(V3(x)), V3(x) = x(x^2 - 3),     A = {0}
  A402158  f(z) = (z + 2) P(z) + z, A = {-2},
           P(z) = z^7 + 5z^6 + 6z^5 - 2z^4 - 4z^3 + 2z^2 + 9z - 1
Since A is invariant, p is not a term iff some periodic point lies outside A.

Input (JSON): {"families": [F, ...]}, F = {"oeis": name, "lo": 5, "hi": N, "terms": [...],
"escapes": [[p, x], ...], and "codes_file" (lzma file beside the JSON, with "codes_sha256" of
the file) or "codes_b64" (base64 of the lzma data)}. The codes hold one byte per prime p in
[lo, hi], in increasing order:
  0    p is a term
  1    lemma: an explicit obstruction (lemma_witness)
  c    2 <= c <= 254: the orbit of x = c reaches a cycle avoiding A
  255  the same with the start x given in "escapes"
Claim of F: the terms p <= hi are exactly F["terms"].

Checks (exact integers only; nothing from this folder is imported):
  1. the primes in [lo, hi] (own sieve) match the codes one for one; code 0 sits exactly at the
     terms >= lo and code 255 exactly at the escape primes; the primes 2, 3 (below lo) are
     traversed in full and compared with the terms;
  2. every prime p <= FULL_BOUND: the full functional graph is computed and compared;
  3. every certificate with p <= CERT_BOUND, every escape, and SAMPLE seeded random
     certificates above CERT_BOUND (plus the largest prime): re-checked from scratch. Orbit:
     Brent's method from x gives a periodic point m; the whole cycle of m is walked and must
     avoid A. Lemma: an explicit periodic point outside A from Tonelli-Shanks square roots
     (A401667), or root counts deg gcd(g, x^p - x) showing that the preimages of A add no new
     points (A400024: T - 1 has only the roots +-1 and T + 1 none; A400025: V9 has only the
     root 0), so the basin of A is a proper subset of GF(p), or (A402158) that P has a root r,
     a fixed point (f(z) - z = (z + 2) P(z)) other than -2 because P(-2) = -11 != 0 mod p;
  4. every term p <= TERM_BOUND, and with --terms every term, traversed in full;
  5. with --all-lemmas, the lemma condition re-tested at every code-1 prime (slow for A402158,
     whose condition is a root count per prime).
--families=NAME,... restricts every check to the named families.
"""

from __future__ import annotations

import base64
import bisect
import hashlib
import json
import lzma
import random
import sys
from array import array
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
FULL_BOUND = 5000
CERT_BOUND = 100000
TERM_BOUND = 2_000_000
SAMPLE = 300
NAMES = ("A401667", "A400024", "A400025", "A402158")
P7 = [-1, 9, 2, -4, -2, 6, 5, 1]  # P(z) of A402158, lowest degree first


def make_family(name: str, p: int):
    """Return (f, A) for the family over GF(p)."""
    if name == "A401667":
        if p < 5:
            raise ValueError("A401667 is defined for p >= 5")
        inv6 = pow(6, p - 2, p)

        def f(u: int) -> int:
            return u * (u * u - 7) * inv6 % p

        return f, {0, 1, p - 1}
    if name == "A400024":

        def f(x: int) -> int:
            v = (x * x - 2) % p
            v = (v * v - 2) % p
            v = (v * v - 2) % p
            return v * v % p

        return f, {1 % p}
    if name == "A400025":

        def f(x: int) -> int:
            v = x * (x * x - 3) % p
            v = v * (v * v - 3) % p
            return v * v % p

        return f, {0}
    if name == "A402158":

        def f(z: int) -> int:
            s = 0
            for c in reversed(P7):
                s = (s * z + c) % p
            return ((z + 2) * s + z) % p

        return f, {(-2) % p}
    raise ValueError(f"unknown family {name!r}")


def collapses(name: str, p: int) -> bool:
    """Full traversal: True iff every x in GF(p) reaches A."""
    f, A = make_family(name, p)
    state = bytearray(p)  # 0 unseen, 1 on the current path, 2 reaches A
    for a in A:
        state[a] = 2
    for x in range(p):
        if state[x]:
            continue
        c = x
        while state[c] == 0:
            state[c] = 1
            c = f(c)
        if state[c] == 1:  # the path closed a cycle without meeting A
            return False
        c = x
        while state[c] == 1:
            state[c] = 2
            c = f(c)
    return True


def orbit_cert(name: str, p: int, x: int) -> bool:
    """True iff the orbit of x reaches a cycle avoiding A (so p is not a term)."""
    f, A = make_family(name, p)
    x %= p
    power = lam = 1
    tort, hare = x, f(x)
    while tort != hare:  # Brent; on exit tort is periodic
        if power == lam:
            tort, power, lam = hare, power * 2, 0
        hare = f(hare)
        lam += 1
    m = c = tort
    while True:
        if c in A:
            return False
        c = f(c)
        if c == m:
            return True


# --- exact helpers for the lemmas -----------------------------------------------------------


def legendre(a: int, p: int) -> int:
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def sqrt_mod(a: int, p: int) -> int:
    """Tonelli-Shanks for a nonzero square a mod an odd prime p; the result is checked."""
    a %= p
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while legendre(z, p) != -1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(a, q, p), pow(a, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1:
            t2 = t2 * t2 % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c, t, r = i, b * b % p, t * b * b % p, r * b % p
    if r * r % p != a:
        raise ArithmeticError("square root failed")
    return r


def trim(a: list[int]) -> list[int]:
    while a and a[-1] == 0:
        a.pop()
    return a


def pmod(a: list[int], g: list[int], p: int) -> list[int]:
    """a mod g over GF(p); lists are coefficients, lowest degree first; g monic, deg g >= 1."""
    a = [c % p for c in a]
    dg = len(g) - 1
    for i in range(len(a) - 1, dg - 1, -1):
        c = a[i]
        if c:
            for j in range(dg + 1):
                a[i - dg + j] = (a[i - dg + j] - c * g[j]) % p
    return trim(a[:dg])


def pmulmod(a: list[int], b: list[int], g: list[int], p: int) -> list[int]:
    if not a or not b:
        return []
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] += x * y
    return pmod(r, g, p)


def monic(a: list[int], p: int) -> list[int]:
    a = trim([c % p for c in a])
    inv = pow(a[-1], p - 2, p)
    return [c * inv % p for c in a]


def roots_count(poly: list[int], p: int) -> int:
    """Number of distinct roots in GF(p) of a nonzero poly: deg gcd(poly, x^p - x)."""
    g = monic(poly, p)
    if len(g) == 1:
        return 0
    r, base, e = [1], pmod([0, 1], g, p), p  # x^p mod g
    while e:
        if e & 1:
            r = pmulmod(r, base, g, p)
        base = pmulmod(base, base, g, p)
        e >>= 1
    h = list(r) + [0] * max(0, 2 - len(r))
    h[1] = (h[1] - 1) % p  # x^p - x mod g
    h = trim(h)
    a = g
    while h:  # Euclid
        a, h = h, pmod(a, monic(h, p), p)
    return len(a) - 1


def poly_mul(a: list[int], b: list[int]) -> list[int]:
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r


def poly_compose(a: list[int], b: list[int]) -> list[int]:
    """a(b(x)) over Z."""
    r = [0]
    for c in reversed(a):
        r = poly_mul(r, b)
        r[0] += c
    return r


V2 = [-2, 0, 1]
V8 = poly_compose(V2, poly_compose(V2, V2))
T8 = poly_mul(V8, V8)
T8_MINUS_1 = [T8[0] - 1] + T8[1:]
T8_PLUS_1 = [T8[0] + 1] + T8[1:]
V3 = [0, -3, 0, 1]
V9 = poly_compose(V3, V3)


def lemma_holds(name: str, p: int) -> bool:
    """The search's lemma condition (cross-check only)."""
    if name == "A401667":
        return (p > 13 and legendre(13, p) == 1) or (
            p > 19 and legendre(19, p) == 1 and legendre(-5, p) == 1)
    if name == "A400024":
        return p % 12 == 7
    if name == "A402158":
        return p > 11 and roots_count(P7, p) > 0
    return legendre(3, p) == -1


def lemma_witness(name: str, p: int) -> bool:
    """True iff an explicit obstruction shows that p (>= 5) is not a term."""
    f, A = make_family(name, p)
    if name == "A401667":
        if legendre(13, p) == 1:  # fixed point r = sqrt(13)
            r = sqrt_mod(13, p)
            return f(r) == r and r not in A
        if legendre(19, p) == 1 and legendre(-5, p) == 1:  # root u of u^2 - a u + 6, a^2 = 19
            a, s = sqrt_mod(19, p), sqrt_mod(-5, p)
            u = (a + s) * pow(2, p - 2, p) % p
            return (u * u - a * u + 6) % p == 0 and f(f(u)) == u and u not in A
        return False
    if name == "A400024":
        # The preimages of 1 are the roots of T - 1 and those of -1 the roots of T + 1. With
        # T(+-1) = 1 and no other roots, {1, -1} is closed under preimages, so it is the whole
        # basin of A = {1}, a proper subset of GF(p).
        return f(1) == 1 and f(p - 1) == 1 and roots_count(T8_MINUS_1, p) == 2 and roots_count(T8_PLUS_1, p) == 0
    if name == "A402158":
        # a root r of P is fixed (f(z) - z = (z + 2) P(z)) and r != -2 since P(-2) = -11
        p_at_minus2 = sum(c * (-2) ** i for i, c in enumerate(P7))
        return p_at_minus2 == -11 and p != 11 and roots_count(P7, p) > 0
    # A400025: T(x) = 0 iff V9(x) = 0; with 0 the only root the basin of A = {0} is {0}.
    return roots_count(V9, p) == 1


def check_cert(name: str, p: int, code: int, esc: dict[int, int]) -> bool:
    if code == 1:
        return lemma_witness(name, p)
    if 2 <= code <= 254:
        return orbit_cert(name, p, code)
    if code == 255:
        return p in esc and orbit_cert(name, p, esc[p])
    return False


# --- primes ---------------------------------------------------------------------------------


def primes_from_5(n: int) -> array:
    """All primes 5 <= p <= n, by an odd-only sieve (s[i] = 1 iff 2i + 1 is prime)."""
    m = (n - 1) // 2 + 1
    s = bytearray([1]) * m
    s[0] = 0
    i = 1
    while (2 * i + 1) ** 2 <= n:
        if s[i]:
            q = 2 * i + 1
            start = (q * q - 1) // 2
            s[start::q] = bytes(len(range(start, m, q)))
        i += 1
    out = array("I")
    idx = s.find(1, 2)  # 2*2+1 = 5
    while idx != -1:
        out.append(2 * idx + 1)
        idx = s.find(1, idx + 1)
    return out


def is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def load_codes(fam: dict, base: Path) -> bytes:
    if "codes_file" in fam:
        name = fam["codes_file"]
        if not isinstance(name, str) or "/" in name or name.startswith("."):
            raise ValueError("bad codes_file")
        raw = base.joinpath(name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != fam.get("codes_sha256"):
            raise ValueError("codes_sha256 mismatch")
    else:
        raw = base64.b64decode(fam["codes_b64"], validate=True)
    return lzma.decompress(raw)


def check_family(fam: dict, base: Path, allp: array, opts: set[str]) -> list[str]:
    name, lo, hi = fam.get("oeis"), fam.get("lo"), fam.get("hi")
    terms, escapes = fam.get("terms"), fam.get("escapes")
    if name not in NAMES:
        return [f"unknown family {name!r}"]
    if not (is_int(lo) and is_int(hi) and lo == 5 and lo <= hi < 2**31):
        return [f"{name}: bad lo/hi"]
    if not (isinstance(terms, list) and all(is_int(t) for t in terms) and terms == sorted(set(terms))):
        return [f"{name}: bad terms list"]
    if not (isinstance(escapes, list) and all(
            isinstance(e, list) and len(e) == 2 and is_int(e[0]) and is_int(e[1]) for e in escapes)):
        return [f"{name}: bad escapes"]
    if any(t > hi or t < 2 for t in terms):
        return [f"{name}: term outside [2, hi]"]
    esc = {e[0]: e[1] for e in escapes}
    codes = load_codes(fam, base)
    plist = allp[: bisect.bisect_right(allp, hi)]
    n = len(plist)
    errs: list[str] = []
    # 1. coverage
    if len(codes) != n:
        return [f"{name}: {len(codes)} codes for {n} primes in [5, {hi}]"]
    zero = {plist[k] for k in range(n) if codes[k] == 0} if codes.count(0) < 1000 else None
    if zero is None or zero != {t for t in terms if t >= 5}:
        errs.append(f"{name}: code-0 primes disagree with the terms")
    if codes.count(255) != len(esc) or any(
            codes[bisect.bisect_left(plist, p)] != 255 or plist[bisect.bisect_left(plist, p)] != p for p in esc):
        errs.append(f"{name}: escapes disagree with the codes")
    if errs:
        return errs
    for q in (2, 3):
        if name == "A401667":
            if q in terms:
                errs.append(f"{name}: {q} is outside the definition")
        elif collapses(name, q) != (q in terms):
            errs.append(f"{name}: p = {q} wrong")
    # positions to check: all p <= CERT_BOUND, a seeded sample above, the last prime
    kcert = bisect.bisect_right(plist, CERT_BOUND)
    rng = random.Random(hashlib.sha256(codes).digest())
    pos = list(range(kcert))
    if n > kcert:
        pos += sorted(set(rng.sample(range(kcert, n), min(SAMPLE, n - kcert))) | {n - 1})
    for k in pos:
        p, c = plist[k], codes[k]
        # 2. full graphs
        if p <= FULL_BOUND and collapses(name, p) != (c == 0):
            errs.append(f"{name}: full traversal disagrees at p = {p}")
        # 3. certificates
        if c != 0:
            if not check_cert(name, p, c, esc):
                errs.append(f"{name}: certificate (code {c}) fails at p = {p}")
            elif c == 1 and not lemma_holds(name, p):
                errs.append(f"{name}: lemma code without the lemma condition at p = {p}")
    for p, x in esc.items():
        if not orbit_cert(name, p, x):
            errs.append(f"{name}: escape certificate fails at p = {p}")
    # 4. terms
    for t in terms:
        if t >= 5 and (t <= TERM_BOUND or "--terms" in opts) and not collapses(name, t):
            errs.append(f"{name}: claimed term {t} does not collapse")
    # 5. every lemma condition
    if "--all-lemmas" in opts:
        for k in range(n):
            if codes[k] == 1 and not lemma_holds(name, plist[k]):
                errs.append(f"{name}: lemma code without the condition at p = {plist[k]}")
    return errs


def _no_float(s: str):
    raise ValueError(f"float {s} in input")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    opts = {a for a in args if a.startswith("--")}
    paths = [a for a in args if not a.startswith("--")]
    path = Path(paths[0]) if paths else RECORDED
    try:
        data = json.loads(path.read_text(), parse_float=_no_float)
        fams = data["families"]
        if not isinstance(fams, list) or not fams:
            raise ValueError("no families")
        names = [fam.get("oeis") for fam in fams]
        if len(set(names)) != len(names):
            raise ValueError("duplicate family")
        his = [fam.get("hi") for fam in fams]
        if not all(is_int(h) and 5 <= h < 2**31 for h in his):
            raise ValueError("bad hi")
        allp = primes_from_5(max(his))
        only = [o.split("=", 1)[1].split(",") for o in opts if o.startswith("--families=")]
        if only:
            fams = [fam for fam in fams if fam.get("oeis") in only[0]]
            if not fams:
                raise ValueError("no family selected")
        errs: list[str] = []
        for fam in fams:
            errs += check_family(fam, path.parent, allp, opts)
    except (ValueError, KeyError, TypeError, AttributeError, lzma.LZMAError, OSError,
            ArithmeticError) as exc:
        print(f"verify.py: FAIL ({path}): {exc}", file=sys.stderr)
        return 1
    if errs:
        for e in errs:
            print(f"verify.py: FAIL: {e}", file=sys.stderr)
        return 1
    for fam in fams:
        print(f"verify.py: OK {fam['oeis']}: the terms p <= {fam['hi']} are {fam['terms']}")
    for fam in fams:
        bound = min(fam["hi"], CERT_BOUND)
        low = ", ".join(str(t) for t in fam["terms"] if t <= bound)
        print(f"CLAIM: {fam['oeis']}: the total-collapse primes p <= {bound} are {low} and no others")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
