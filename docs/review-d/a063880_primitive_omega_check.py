"""Reviewer's separate checker for problems/a063880_primitive_omega (account D review).

Own code, exact integer arithmetic only, no import from problems/.

    python3 docs/review-d/a063880_primitive_omega_check.py              # all built-in checks
    python3 docs/review-d/a063880_primitive_omega_check.py --quick      # smaller ranges
    python3 docs/review-d/a063880_primitive_omega_check.py --claims F   # check the claims in a JSON file
    python3 docs/review-d/a063880_primitive_omega_check.py --class K ODD AMIN AMAX   # one class, prints counters

Notation: f(p, e) = sigma(p^e)/(p^e + 1), L(p) = p/(p-1), F(n) = prod f(p, v_p(n)).
n is a term of OEIS A063880 iff sigma(n) = 2 usigma(n) iff F(n) = 2.

What is checked (sections print PASS/FAIL; exit 0 only if every section passes):

 A. Definitions, by brute force from divisors (no multiplicativity used): the terms n <= N0,
    that the primitive terms (no proper divisor is a term) are exactly the powerful terms, and
    that 108 is the only one; all terms are 108 mod 216.
 B. The facts F1-F3 of RESULT.md as polynomial identities on a grid (all integers p >= 2, not
    only primes), and the 2-adic lemma T2: v_2(f(q, e)) for every odd q on a grid, and
    sum of c(e) = 1 with an exponent = 3 (mod 4) on every term n <= N0.
 C. A different method for small n: every powerful n <= X is generated from its factorisation
    and tested; only 108 has F(n) = 2.
 D. A separate branch-and-bound (exponents of odd primes unbounded) for the classes of the
    claim that are cheap enough: k = 2, k = 3, k = 4 and k = 5 (ranges printed). Its leaf solver
    is a closed form, not a scan: f(p, e) = U/V  iff  p^e (pV - (p-1)U) = (p-1)U + V.
    It is validated against method C on targets F(n0) != 2: every solution C finds below X
    must be found, and n0 itself must be found.
 E. The consequences stated in the claim for four primes: the bound q > (2^(a+1)-4)/3 for
    every odd prime (re-derived in the review draft), 87380 at a = 17, the three smallest
    primes above it, and 2^17 (q1 q2 q3)^2 > 5.8 * 10^34.

A claims file is a JSON list of objects {"k", "odd", "two_exponents", "solutions"[, "target"]}
with solutions as {"prime": exponent} objects; the checker recomputes each class and fails on
any difference. This is how near misses are fed to it.
"""

from __future__ import annotations

import json
import sys
import time
from fractions import Fraction
from math import gcd, isqrt

SIEVE_LIMIT = 3_000_000
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
MR_LIMIT = 3317044064679887385961981  # the 13 bases are a proof of primality below this


def make_sieve(limit: int) -> bytearray:
    s = bytearray([1]) * (limit + 1)
    s[0] = s[1] = 0
    i = 2
    while i * i <= limit:
        if s[i]:
            s[i * i :: i] = bytearray(len(range(i * i, limit + 1, i)))
        i += 1
    return s


SIEVE = make_sieve(SIEVE_LIMIT)


def is_prime(n: int) -> bool:
    if n <= SIEVE_LIMIT:
        return bool(SIEVE[n]) if n >= 0 else False
    for b in MR_BASES:
        if n % b == 0:
            return False
    if n >= MR_LIMIT:
        raise OverflowError(f"primality of {n} is beyond the proved range of the test")
    d, s = n - 1, 0
    while d & 1 == 0:
        d >>= 1
        s += 1
    for b in MR_BASES:
        x = pow(b, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


_FC: dict[tuple[int, int], tuple[int, int]] = {}


def f(p: int, e: int) -> tuple[int, int]:
    """(sigma(p^e), p^e + 1), sigma by Horner's rule."""
    v = _FC.get((p, e))
    if v is None:
        s = 1
        for _ in range(e):
            s = s * p + 1
        v = (s, p**e + 1)
        if len(_FC) < 2_000_000:
            _FC[(p, e)] = v
    return v


def v2(x: int) -> int:
    c = 0
    while x % 2 == 0:
        x //= 2
        c += 1
    return c


# --------------------------------------------------------------------------------------------
# A, B: definitions and lemmas
# --------------------------------------------------------------------------------------------
def section_a_b(n0: int) -> list[str]:
    errs: list[str] = []
    # sigma and usigma straight from the divisors
    sig = [0] * (n0 + 1)
    usig = [0] * (n0 + 1)
    for d in range(1, n0 + 1):
        for m in range(d, n0 + 1, d):
            sig[m] += d
            if gcd(d, m // d) == 1:
                usig[m] += d
    is_term = bytearray(n0 + 1)
    terms = []
    for n in range(1, n0 + 1):
        if sig[n] == 2 * usig[n]:
            is_term[n] = 1
            terms.append(n)
    # primitive by definition: no proper divisor is a term
    has_term_divisor = bytearray(n0 + 1)
    for t in terms:
        for m in range(2 * t, n0 + 1, t):
            has_term_divisor[m] = 1
    primitive = [t for t in terms if not has_term_divisor[t]]

    def factor(n: int) -> dict[int, int]:
        out, p = {}, 2
        while p * p <= n:
            while n % p == 0:
                out[p] = out.get(p, 0) + 1
                n //= p
            p += 1
        if n > 1:
            out[n] = out.get(n, 0) + 1
        return out

    powerful_terms = []
    for t in terms:
        fac = factor(t)
        if all(e >= 2 for e in fac.values()):
            powerful_terms.append(t)
        # multiplicative form agrees with the divisor form
        num = den = 1
        for p, e in fac.items():
            a, b = f(p, e)
            num *= a
            den *= b
        if num != 2 * den:
            errs.append(f"term {t}: F(n) != 2")
        # T2 on the term
        tot = 0
        for p, e in fac.items():
            if p != 2:
                tot += -1 if e % 2 == 0 else v2(e + 1) - 1
        if tot != 1:
            errs.append(f"term {t}: 2-adic sum is {tot}, not 1")
        if not any(p != 2 and e % 4 == 3 for p, e in fac.items()):
            errs.append(f"term {t}: no odd prime with exponent 3 mod 4")
        if t % 216 != 108:
            errs.append(f"term {t} is not 108 mod 216")
    if primitive != [108]:
        errs.append(f"primitive terms <= {n0}: {primitive}")
    if powerful_terms != primitive:
        errs.append(f"powerful terms {powerful_terms} != primitive terms {primitive}")
    if terms[:6] != [108, 540, 756, 1188, 1404, 1836]:
        errs.append(f"term list starts {terms[:6]}, OEIS data starts 108, 540, 756, 1188, 1404, 1836")
    print(f"  terms <= {n0}: {len(terms)}; primitive: {primitive}; powerful: {powerful_terms}")

    # F1-F3 as identities, every integer p >= 2 on a grid
    for p in range(2, 300):
        if f(p, 1)[0] != f(p, 1)[1]:
            errs.append(f"f({p},1) != 1")
        for e in range(1, 30):
            a, b = f(p, e)
            # F1: L(p) - f(p,e) = (p+1)/((p-1)(p^e+1))   <=>   p*b - (p-1)*a = p + 1
            if p * b - (p - 1) * a != p + 1:
                errs.append(f"F1 fails at {p},{e}")
            a2, b2 = f(p, e + 1)
            if not a * b2 < a2 * b:
                errs.append(f"f not increasing at {p},{e}")
            if e >= 2:
                # F2: 1/(p+1) < f - 1 < 1/(p-1)
                if not (b < (a - b) * (p + 1) and (a - b) * (p - 1) < b):
                    errs.append(f"F2 fails at {p},{e}")
        # F2 at e = 2: f(p,2) - 1 = p/(p^2+1)
        a, b = f(p, 2)
        if (a - b) * (p * p + 1) != p * b:
            errs.append(f"f({p},2) - 1 != p/(p^2+1)")
        # F3: p/(p^2+1) and 1/(p-1) decreasing; T1 step: L(p+2) - 1 <= 1/(p+1) < f(p,2) - 1
        if not (p + 1) * (p * p + 1) < p * ((p + 1) ** 2 + 1):
            errs.append(f"F3 fails at {p}")
        if not (p * p + 1) < p * (p + 1):
            errs.append(f"T1 step fails at {p}")
    # T2: v_2 of f(q, e) for every odd q >= 3 (primes or not: the proof never uses primality)
    for q in range(3, 400, 2):
        for e in range(1, 70):
            a, b = f(q, e)
            want = -1 if e % 2 == 0 else v2(e + 1) - 1
            if v2(a) - v2(b) != want:
                errs.append(f"T2 fails at q={q}, e={e}")
    for a in range(1, 200):
        x, y = f(2, a)
        if x % 2 == 0 or y % 2 == 0 or x != 2 ** (a + 1) - 1:
            errs.append(f"f(2,{a}) is not odd/odd")
        # 2/f(2,a) = 1 + 3/(2^(a+1)-1)
        if 2 * y != x + 3:
            errs.append(f"2/f(2,{a}) != 1 + 3/M")
    return errs


# --------------------------------------------------------------------------------------------
# C: every powerful n <= X, generated from its factorisation
# --------------------------------------------------------------------------------------------
def powerful_scan(limit: int, tn: int, td: int, small_primes: list[int]) -> tuple[list[dict[int, int]], int]:
    """All powerful n <= limit (n > 1) with F(n) = tn/td; returns (solutions, number tested)."""
    out: list[dict[int, int]] = []
    count = 0
    stack = [(0, 1, 1, 1, ())]  # (index of next prime, n, sigma-product, usigma-product, factorisation)
    while stack:
        i, n, sn, un, fac = stack.pop()
        for j in range(i, len(small_primes)):
            p = small_primes[j]
            pe = p * p
            if n * pe > limit:
                break
            e = 2
            while n * pe <= limit:
                a, b = f(p, e)
                count += 1
                n2, s2, u2 = n * pe, sn * a, un * b
                fac2 = fac + ((p, e),)
                if s2 * td == tn * u2:
                    out.append(dict(fac2))
                stack.append((j + 1, n2, s2, u2, fac2))
                pe *= p
                e += 1
    return out, count


# --------------------------------------------------------------------------------------------
# D: branch and bound with unbounded exponents
# --------------------------------------------------------------------------------------------
class Closure(Exception):
    pass


class Budget(Exception):
    pass


class BB:
    """All n = prod p_i^e_i, p_1 < ... < p_k, every e_i >= 2, with F(n) = tn/td, in one class.

    An item is (p, e, tail): tail False means the exponent is exactly e, tail True means it
    is some integer >= e. The factor of a tail item lies in [f(p, e), L(p)).
    """

    def __init__(self, k: int, target: Fraction, budget: int = 0) -> None:
        self.k = k
        self.tn, self.td = target.numerator, target.denominator
        self.found: list[dict[int, int]] = []
        self.nodes = 0
        self.splits = 0
        self.max_prime = 0
        self.budget = budget

    # ----- all primes chosen: solve for the exponents -----
    def leaf(self, items: tuple) -> None:
        en, ed = 1, 1
        tails = []
        fixed = []
        for p, e, tail in items:
            if tail:
                tails.append((p, e))
            else:
                a, b = f(p, e)
                en *= a
                ed *= b
                fixed.append((p, e))
        self.exponents(fixed, tails, self.tn * ed, self.td * en)

    def exponents(self, fixed: list, tails: list, un: int, ud: int) -> None:
        """prod over tails of f(p, e) = un/ud with e >= E for each (p, E)."""
        work = [(fixed, tails, un, ud)]
        while work:
            fixed, tails, un, ud = work.pop()
            if not tails:
                if un == ud:
                    self.record(fixed)
                continue
            if len(tails) == 1:
                # f(p, e) = U/V  <=>  p^e (pV - (p-1)U) = (p-1)U + V
                p, e_min = tails[0]
                den = p * ud - (p - 1) * un
                if den <= 0:
                    continue  # U/V >= L(p)
                num = (p - 1) * un + ud
                if num % den:
                    continue
                w, e = num // den, 0
                while w % p == 0:
                    w //= p
                    e += 1
                if w == 1 and e >= e_min:
                    self.record(fixed + [(p, e)])
                continue
            ln = ld = hn = hd = 1
            for p, e in tails:
                a, b = f(p, e)
                ln *= a
                ld *= b
                hn *= p
                hd *= p - 1
            if ln * ud > un * ld or hn * ud <= un * hd:
                continue  # every admissible product is > U/V, or every one is < U/V
            i = min(range(len(tails)), key=lambda j: tails[j][0] ** tails[j][1])
            p, e = tails[i]
            a, b = f(p, e)
            rest = tails[:i] + tails[i + 1 :]
            work.append((fixed + [(p, e)], rest, un * b, ud * a))
            work.append((fixed, tails[:i] + [(p, e + 1)] + tails[i + 1 :], un, ud))

    def record(self, fixed: list) -> None:
        num = den = 1
        for p, e in fixed:
            s = sum(p**i for i in range(e + 1))
            num *= s
            den *= p**e + 1
            if e < 2 or not is_prime(p):
                raise AssertionError("recorded a non-candidate")
        if num * self.td != self.tn * den or len(fixed) != self.k:
            raise AssertionError("recorded a non-solution")
        self.found.append(dict(sorted(fixed)))

    def split(self, items: tuple, last: int, m: int) -> None:
        self.splits += 1
        idx = min((i for i, it in enumerate(items) if it[2]), key=lambda i: items[i][0] ** items[i][1])
        p, e, _ = items[idx]
        self.node(items[:idx] + ((p, e, False),) + items[idx + 1 :], last, m)
        self.node(items[:idx] + ((p, e + 1, True),) + items[idx + 1 :], last, m)

    def node(self, items: tuple, last: int, m: int) -> None:
        """m primes > last still to choose."""
        self.nodes += 1
        if self.budget and self.nodes > self.budget:
            raise Budget()
        if m == 0:
            self.leaf(items)
            return
        tn, td = self.tn, self.td
        ln = ld = hn = hd = 1
        tails = False
        for p, e, tail in items:
            a, b = f(p, e)
            ln *= a
            ld *= b
            if tail:
                tails = True
                hn *= p
                hd *= p - 1
            else:
                hn *= a
                hd *= b
        # the m missing factors are each > 1 and the present product is >= lo
        if ln * td >= tn * ld:
            return
        xn, xd = tn * ld, td * ln  # R_max = T/lo > 1
        if tails:
            c = hn * td - tn * hd  # sign of hi - T
            if c == 0:
                raise Closure(f"hi = T at {items}, m = {m}")
            if c > 0:
                self.split(items, last, m)
                return
            yn, yd = tn * hd, td * hn  # R_min = T/hi > 1
        else:
            yn, yd = xn, xd
        dx, dy = xn - xd, yn - yd  # (R_max - 1) xd, (R_min - 1) yd, both > 0
        first = max(last + 1, xd // dx)  # a missing prime q has 1/(q+1) < R_max - 1
        if m == 1:
            # the last factor is R itself: 1/(s+1) < R - 1 < 1/(s-1), R in [R_min, R_max]
            s_hi = -((-yd) // dy)  # s < 1/(R_min - 1) + 1
            if tails and s_hi - first > 8:
                self.split(items, last, m)
                return
            for s in range(first, s_hi + 1):
                if is_prime(s):
                    if s > self.max_prime:
                        self.max_prime = s
                    self.leaf(items + ((s, 2, True),))
            return
        if tails and 2 * dx * yd > 3 * dy * xd:  # R_max - 1 > (3/2)(R_min - 1): narrow first
            self.split(items, last, m)
            return
        q = first
        while (q * q + q + 1) * xd >= xn * (q * q + 1):  # need f(q, 2) < R_max
            q += 1
        while q**m * yd > yn * (q - 1) ** m:  # need L(q)^m > R_min
            if is_prime(q):
                if q > self.max_prime:
                    self.max_prime = q
                if q * xd > xn * (q - 1):  # L(q) > R_max: the exponent is bounded
                    e = 2
                    while True:
                        a, b = f(q, e)
                        if a * xd >= xn * b:
                            break
                        self.node(items + ((q, e, False),), q, m - 1)
                        e += 1
                else:
                    self.node(items + ((q, 2, True),), q, m - 1)
            q += 1


def run_class(k: int, odd: bool, two_exps: list[int], target: Fraction = Fraction(2), budget: int = 0) -> BB:
    bb = BB(k, target, budget)
    if odd:
        bb.node((), 2, k)
    for a in two_exps:
        if a < 2:
            raise ValueError("exponent of 2 below 2")
        bb.node(((2, a, False),), 2, k - 1)
    bb.found.sort(key=lambda d: sorted(d.items()))
    return bb


def run_all_primes(k: int, target: Fraction, budget: int = 0) -> BB:
    """Every prime >= 2 treated alike; only for targets below 2 (then f(2, a) < T bounds a)."""
    if target >= 2:
        raise ValueError("generic run needs a target below 2")
    bb = BB(k, target, budget)
    bb.node((), 1, k)
    bb.found.sort(key=lambda d: sorted(d.items()))
    return bb


def n_of(sol: dict[int, int]) -> int:
    n = 1
    for p, e in sol.items():
        n *= p**e
    return n


def section_d_validation(limit: int, how_many: int) -> list[str]:
    """Branch and bound against the scan of powerful numbers, on targets F(n0) < 2."""
    errs: list[str] = []
    primes = [p for p in range(2, 40000) if SIEVE[p]]
    # candidates n0: powerful, 2 or 3 primes, below 3 * 10^5, F(n0) < 2
    pool = []
    stack = [(0, 1, ())]
    while stack:
        i, n, fac = stack.pop()
        for j in range(i, len(primes)):
            p = primes[j]
            if n * p * p > 300000:
                break
            pe, e = p * p, 2
            while n * pe <= 300000:
                fac2 = fac + ((p, e),)
                if len(fac2) in (2, 3):
                    pool.append(fac2)
                if len(fac2) < 3:
                    stack.append((j + 1, n * pe, fac2))
                pe *= p
                e += 1
    pool.sort(key=lambda fac: n_of(dict(fac)))
    state, picked = 20261222, []
    for _ in range(how_many * 4):
        state = (state * 6364136223846793005 + 1442695040888963407) % 2**64
        picked.append(pool[(state >> 20) % len(pool)])
    done = skipped = extra = 0
    for fac in picked:
        if done >= how_many:
            break
        num = den = 1
        for p, e in fac:
            a, b = f(p, e)
            num *= a
            den *= b
        t = Fraction(num, den)
        if t >= 2:
            continue
        k = len(fac)
        try:
            bb = run_all_primes(k, t, budget=400000)
        except (Closure, Budget):
            skipped += 1
            continue
        scan, _ = powerful_scan(limit, t.numerator, t.denominator, primes)
        scan = [s for s in scan if len(s) == k]
        if dict(fac) not in bb.found:
            errs.append(f"planted {dict(fac)} not found")
        for s in scan:
            if s not in bb.found:
                errs.append(f"target {t}: scan finds {s}, branch and bound does not")
        extra += sum(1 for s in bb.found if n_of(s) > limit)
        done += 1
    print(f"  validation: {done} targets compared with the scan up to {limit}, {skipped} skipped "
          f"(closure or budget), {extra} solutions beyond the scan range")
    if done < how_many // 2:
        errs.append("too few validation targets completed")
    return errs


def check_claims(claims: list) -> list[str]:
    errs: list[str] = []
    for c in claims:
        k, odd, two = c["k"], c["odd"], c["two_exponents"]
        if type(k) is not int or type(odd) is not bool or not all(type(a) is int and a >= 2 for a in two):
            errs.append(f"malformed class {c}")
            continue
        target = Fraction(c.get("target", "2"))
        want = []
        bad = False
        for s in c["solutions"]:
            d = {}
            for p, e in s.items():
                if type(e) is not int:
                    bad = True
                    break
                d[int(p)] = e
            want.append(d)
        if bad:
            errs.append(f"non-integer exponent in {c['solutions']}")
            continue
        for d in want:
            num = den = 1
            for p, e in d.items():
                a, b = f(p, e)
                num *= a
                den *= b
            if Fraction(num, den) != target or len(d) != k or any(e < 2 for e in d.values()) \
                    or not all(is_prime(p) for p in d):
                errs.append(f"claimed solution {d} is not a powerful {k}-prime solution of F = {target}")
        want.sort(key=lambda d: sorted(d.items()))
        t0 = time.monotonic_ns()
        bb = run_class(k, odd, two, target)
        secs = (time.monotonic_ns() - t0) // 10**9
        rng = f"v_2 = {two[0]}..{two[-1]}" if two else "no even part"
        print(f"  k = {k}, odd = {odd}, {rng}, target {target}: solutions {[n_of(s) for s in bb.found]}, "
              f"nodes {bb.nodes}, splits {bb.splits}, largest prime tested {bb.max_prime}, {secs} s", flush=True)
        if bb.found != want:
            errs.append(f"class k = {k}, odd = {odd}, {rng}: found {bb.found}, claimed {want}")
    return errs


def section_e() -> list[str]:
    errs: list[str] = []
    a = 17
    m = 2 ** (a + 1) - 1
    # every odd prime q of an even powerful term with v_2 = a has 3q + 4 > 2^(a+1)
    bound = (2 ** (a + 1) - 4) // 3
    if (2 ** (a + 1) - 4) % 3 != 0 or bound != 87380 or 3 * bound != m - 3:
        errs.append(f"bound at a = 17 is {bound}, claim says 87380")
    three = []
    q = bound + 1
    while len(three) < 3:
        if is_prime(q) and q % 2 == 1:
            three.append(q)
        q += 1
    if three != [87383, 87403, 87407]:
        errs.append(f"three smallest primes above 87380 are {three}")
    low = 2**a * (three[0] * three[1] * three[2]) ** 2
    if not low > 58 * 10**33:
        errs.append(f"2^17 (q1 q2 q3)^2 = {low} is not above 5.8 * 10^34")
    # the bound grows with a, so a = 17 gives the smallest value
    prev = bound
    for b in range(18, 200):
        cur = -((-(2 ** (b + 1) - 4)) // 3)
        if cur < prev:
            errs.append("bound not monotone in a")
        prev = cur
    # with the 2-adic lemma (one odd exponent >= 3) the bound is larger still
    low3 = 2**a * three[0] ** 3 * (three[1] * three[2]) ** 2
    print(f"  a = 17: every odd prime > {bound}; smallest primes {three}; 2^17 (q1 q2 q3)^2 = {low}")
    print(f"  with one odd exponent >= 3 (2-adic lemma): n >= {low3}")
    return errs


def main(argv: list[str]) -> int:
    quick = "--quick" in argv
    if "--class" in argv:
        i = argv.index("--class")
        k, odd, amin, amax = int(argv[i + 1]), argv[i + 2] == "1", int(argv[i + 3]), int(argv[i + 4])
        two = list(range(amin, amax + 1)) if amax >= amin else []
        errs = check_claims([{"k": k, "odd": odd, "two_exponents": two, "solutions": []}])
        for e in errs:
            print("FAIL:", e)
        return 1 if errs else 0
    if "--claims" in argv:
        path = argv[argv.index("--claims") + 1]
        try:
            claims = json.loads(open(path).read(), parse_float=lambda s: (_ for _ in ()).throw(ValueError("float")))
            errs = check_claims(claims)
        except (ValueError, KeyError, TypeError, AttributeError, Closure, OverflowError) as exc:
            print(f"FAIL: {path}: {exc!r}")
            return 1
        for e in errs:
            print("FAIL:", e)
        print("claims:", "FAIL" if errs else "PASS")
        return 1 if errs else 0

    ok = True

    def report(name: str, errs: list[str]) -> None:
        nonlocal ok
        for e in errs[:20]:
            print("  FAIL:", e)
        print(f"{name}: {'PASS' if not errs else 'FAIL'}", flush=True)
        ok = ok and not errs

    print("A/B. definitions, F1-F3, 2-adic lemma")
    report("A/B", section_a_b(60000 if quick else 200000))

    print("C. scan of all powerful numbers")
    limit = 10**10 if quick else 10**12
    primes = [p for p in range(2, min(SIEVE_LIMIT, 1 + isqrt(limit))) if SIEVE[p]]
    sols, count = powerful_scan(limit, 2, 1, primes)
    print(f"  powerful n <= {limit} tested: {count}; with F(n) = 2: {[n_of(s) for s in sols]}")
    report("C", [] if sols == [{2: 2, 3: 3}] else [f"scan gives {sols}"])

    print("D. branch and bound, exponents of odd primes unbounded")
    report("D (validation)", section_d_validation(10**8 if quick else 10**9, 20 if quick else 60))
    builtin = [
        {"k": 2, "odd": True, "two_exponents": list(range(2, 61)), "solutions": [{"2": 2, "3": 3}]},
        {"k": 3, "odd": True, "two_exponents": list(range(2, 13 if quick else 23)), "solutions": []},
        {"k": 4, "odd": True, "two_exponents": list(range(2, 7 if quick else 11)), "solutions": []},
        {"k": 5, "odd": True, "two_exponents": [2] if quick else [2, 3], "solutions": []},
    ]
    report("D (classes)", check_claims(builtin))

    print("E. consequences for four primes")
    report("E", section_e())
    print("ALL PASS" if ok else "SOME CHECK FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
