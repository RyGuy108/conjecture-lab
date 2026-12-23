"""Separate checker for problems/a245211_divisor_moments (review by account D).

Own code, exact integer arithmetic only (int and Fraction), no imports from problems/.
It re-derives the finite content of the record with methods that differ from the
repository's verify.py:

  A  OEIS data: A245211 (66 terms) and A245212 (61 terms) from the definitions, by brute force.
  B  n <= sieve_N: tau, sigma, F from a smallest-prime-factor table and the multiplicative
     formulas (verify.py adds over divisors instead); Q1/Q2/Q3 hit lists and the checksum.
     Also the contrapositive of Lemma 1 on every n in range: if some p^e || n (omega >= 2)
     has p <= e*tau(n/p^e), then A245211(n) > n.
  C  The inequalities (i), (ii) for h(p,e), exactly, on a box of (p, e); the closed form of F.
  D  Lemma 2, b = 1: for n = p^a q the equation is LINEAR in q, so q is solved for directly
     (no assumption p < q, no size limit on q) for all primes p <= 2000, a <= 60.
     Lemma 2, b > a: direct test of the equation on a box.
  E  omega(n) = 2, tau(n) <= omega2_max_tau by divisibility instead of the repository's
     "last prime = ceil(x)": q^b must equal F(p^a)/u for a divisor u of tau(n)+1.
  F  tau(n) <= tree_max_tau, omega >= 2: own branch and bound; reports integer closures.
  G  The record: recorded lists must be exactly what A-F find, the recorded C runs must
     state exactly the claimed hits, and (with --c-sieve or --reuse) their checksums and
     hits must equal those of my own C sieve docs/review-d/a245211_divisor_moments_sieve.c.

Usage (from the repository root):
  python3 docs/review-d/a245211_divisor_moments_check.py [RESULT.json] [--fast]
          [--c-sieve] [--reuse FILE]
  RESULT.json defaults to problems/a245211_divisor_moments/result.json (read as data only).
  --fast      tau <= 20 for the tree and tau <= 200 for omega = 2 (a quick self-test).
  --c-sieve   compile my C sieve and run it over every recorded C range (minutes).
  --reuse F   compare against earlier output of my C sieve saved in F (its Q*/DONE lines).
Exit 0 only if everything agrees.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from math import gcd, isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT / "problems" / "a245211_divisor_moments" / "result.json"
C_SRC = Path(__file__).with_name("a245211_divisor_moments_sieve.c")
MASK = (1 << 64) - 1

# OEIS data lines, fetched 2026-12-22 from https://oeis.org/search?q=id:A245211&fmt=text
# and id:A245212 (%S, %T, %U lines), offset 1.
OEIS_A245211 = [
    0, 1, 1, 5, 1, 11, 1, 17, 7, 15, 1, 47, 1, 19, 17, 49, 1, 62, 1, 67, 21, 27, 1, 151, 11, 31,
    34, 87, 1, 145, 1, 129, 29, 39, 25, 254, 1, 43, 33, 219, 1, 189, 1, 127, 104, 51, 1, 423,
    15, 130, 41, 147, 1, 278, 33, 287, 45, 63, 1, 589, 1, 67, 132, 321, 37, 277]
OEIS_A245212 = [
    1, 3, 5, 7, 9, 13, 13, 15, 20, 25, 21, 25, 25, 37, 43, 31, 33, 46, 37, 53, 63, 61, 45, 41,
    64, 73, 74, 81, 57, 95, 61, 63, 103, 97, 115, 70, 73, 109, 123, 101, 81, 147, 85, 137,
    166, 133, 93, 57, 132, 170, 163, 165, 105, 154, 187, 161, 183, 169, 117, 131, 121]

FAILS: list[str] = []


def fail(msg: str) -> None:
    FAILS.append(msg)
    print("FAIL:", msg)


# ---------------------------------------------------------------- basic arithmetic
def divisors(n: int) -> list[int]:
    small, large = [], []
    for d in range(1, isqrt(n) + 1):
        if n % d == 0:
            small.append(d)
            if d * d != n:
                large.append(n // d)
    return small + large[::-1]


def tau_def(n: int) -> int:
    return len(divisors(n))


def a_def(n: int) -> int:
    """A245211 from its OEIS name: sum over divisors d < n of d*tau(d)."""
    return sum(d * tau_def(d) for d in divisors(n) if d < n)


def F_explicit(p: int, e: int) -> int:
    return sum((j + 1) * p ** j for j in range(e + 1))


def F_closed(p: int, e: int) -> int:
    num = (e + 1) * p ** (e + 2) - (e + 2) * p ** (e + 1) + 1
    den = (p - 1) ** 2
    assert num % den == 0
    return num // den


def trial_prime(n: int) -> bool:
    """Deterministic primality by trial division (used for final answers, n < 10^14)."""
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


def not_proved_composite(n: int) -> bool:
    """Strong pseudoprime test to 12 prime bases.  False is a proof of compositeness, so a
    search that only discards on False never loses a prime."""
    if n < 2:
        return False
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for q in bases:
        if n == q:
            return True
        if n % q == 0:
            return False
    d, s = n - 1, 0
    while d % 2 == 0:
        d, s = d // 2, s + 1
    for b in bases:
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


def primes_upto(n: int) -> list[int]:
    flags = bytearray([1]) * (n + 1)
    flags[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if flags[i]:
            flags[i * i::i] = bytearray(len(range(i * i, n + 1, i)))
    return [i for i in range(n + 1) if flags[i]]


def iroot(m: int, k: int) -> int:
    """floor(m^(1/k)) by integer Newton iteration."""
    if k == 1 or m < 2:
        return m
    x = 1 << -(-m.bit_length() // k)
    while True:
        y = ((k - 1) * x + m // x ** (k - 1)) // k
        if y >= x:
            return x
        x = y


# ---------------------------------------------------------------- A: OEIS data
def check_oeis() -> None:
    a = [a_def(n) for n in range(1, len(OEIS_A245211) + 1)]
    if a != OEIS_A245211:
        fail("A245211 data differ from the definition")
    b = [n * tau_def(n) - a_def(n) for n in range(1, len(OEIS_A245212) + 1)]
    if b != OEIS_A245212:
        fail("A245212 data differ from the definition")
    # powers of two solve Q2 (the excluded family): b(2^k) = 2^(k+1) - 1 = sigma(2^k)
    for k in range(0, 300):
        n = 1 << k
        Fn = F_explicit(2, k)
        if 2 * n * (k + 1) - Fn != 2 * n - 1:
            fail(f"2^{k} does not satisfy A245212 = sigma")
    print(f"A  OEIS data: {len(OEIS_A245211)} terms of A245211 and {len(OEIS_A245212)} of A245212 "
          "match the definitions; 2^k solves Q2 for k < 300")


# ---------------------------------------------------------------- B: range n <= N
def check_range(N: int):
    spf = list(range(N + 1))
    for i in range(2, isqrt(N) + 1):
        if spf[i] == i:
            for j in range(i * i, N + 1, i):
                if spf[j] == j:
                    spf[j] = i
    q1, q2, q3, chk = [], [], [], 0
    dominated = 0
    for n in range(1, N + 1):
        m, fac = n, []
        while m > 1:
            p, e = spf[m], 0
            while m % p == 0:
                m //= p
                e += 1
            fac.append((p, e))
        T = S = F = 1
        for p, e in fac:
            T *= e + 1
            S *= (p ** (e + 1) - 1) // (p - 1)
            F *= F_explicit(p, e)
        a = F - n * T
        b = n * T - a
        chk = (chk + F + 3 * T + 7 * S) & MASK
        if a == n:
            q1.append(n)
        if b == S and n & (n - 1):
            q2.append(n)
        if b == 0:
            q3.append(n)
        if len(fac) >= 2 and any(p <= e * (T // (e + 1)) for p, e in fac):
            dominated += 1
            if not a > n:
                fail(f"Lemma 1 contrapositive fails at n = {n}")
    return q1, q2, q3, chk, dominated


def check_factor_route(limit: int = 3000) -> None:
    for n in range(1, limit + 1):
        m, F, T = n, 1, 1
        p = 2
        while m > 1:
            if m % p == 0:
                e = 0
                while m % p == 0:
                    m //= p
                    e += 1
                F *= F_explicit(p, e)
                T *= e + 1
            p += 1
        if F - n * T != a_def(n):
            fail(f"multiplicative F disagrees with the definition at {n}")


# ---------------------------------------------------------------- C: inequalities
def check_inequalities() -> None:
    for p in primes_upto(200):
        for e in range(1, 41):
            if F_closed(p, e) != F_explicit(p, e):
                fail("closed form of F")
            h = Fraction(F_explicit(p, e), (e + 1) * p ** e)
            lower = 1 + Fraction(e, (e + 1) * p)
            upper = 1 + Fraction(e, (e + 1) * (p - 1))
            if not (lower <= h and (h == lower) == (e == 1) and h < upper < Fraction(p, p - 1)):
                fail(f"inequality (i)/(ii) at p={p}, e={e}")
            if F_explicit(p, e) % p != 1:
                fail("F(p^e) = 1 mod p")
    print("C  (i) 1 + e/((e+1)p) <= h(p,e) (equality iff e = 1) and (ii) h(p,e) < 1 + e/((e+1)(p-1)) "
          "< p/(p-1): exact on primes p < 200, e <= 40; F(p^e) = 1 mod p")


# ---------------------------------------------------------------- D: Lemma 2
def check_lemma2() -> None:
    sols = []
    for p in primes_upto(2000):
        for a in range(1, 61):
            Fa = F_closed(p, a)
            den = (2 * a + 3) * p ** a - 2 * Fa      # F(p^a)(2q+1) = (2a+3) p^a q
            if den != p ** a - 2 * F_closed(p, a - 1):
                fail("u = p^a - 2F(p^(a-1))")
            if p > 2 * a and den <= 0:
                fail(f"u <= 0 with p > 2a at p={p}, a={a}")
            if p > 2 * a and a >= 3 and den <= 2 * a + 3:
                fail(f"u <= 2a+3 with p > 2a, a >= 3 at p={p}, a={a}")
            if den > 0 and Fa % den == 0:
                q = Fa // den
                if q != p and not_proved_composite(q):
                    if Fa * (2 * q + 1) != p ** a * q * (2 * a + 3):
                        fail("b = 1 solve")
                    sols.append((p, a, q, trial_prime(q) if q < 10 ** 14 else None))
    if sols != [(3, 1, 7, True), (7, 1, 3, True)]:
        fail(f"b = 1 solutions on the box: {sols}")
    ps = primes_upto(400)
    hits = []
    for a in range(1, 7):
        for b in range(a + 1, 9):
            T = (a + 1) * (b + 1)
            for i, p in enumerate(ps):
                Fa, pa = F_explicit(p, a), p ** a
                for q in ps[i + 1:]:
                    if Fa * F_explicit(q, b) == pa * q ** b * (T + 1):
                        hits.append((p, a, q, b))
    if hits:
        fail(f"solution with b > a: {hits}")
    print("D  Lemma 2: n = p^a q solved for q on primes p <= 2000, a <= 60: only {3, 7}, a = 1; "
          "u > 2a+3 for p > 2a, a >= 3 on that box; no solution p^a q^b, p < q < 400, a < b <= 8")


# ---------------------------------------------------------------- E: omega = 2
def omega2_by_divisibility(max_tau: int) -> tuple[list, int]:
    ps = primes_upto(4 * max_tau + 100)
    found, tested = [], 0
    for T in range(4, max_tau + 1):
        divs = divisors(T + 1)
        for a1 in divisors(T):
            a, b = a1 - 1, T // a1 - 1
            if a < 1 or b < 1:
                continue
            for p in ps:
                pa = p ** a
                Fa = F_closed(p, a)
                # p < q forces h(q,b) < 1 + b/((b+1)p); stop once even that cannot reach 1 + 1/T
                if Fa * ((b + 1) * p + b) * T <= (T + 1) * (a + 1) * pa * (b + 1) * p:
                    break
                tested += 1
                for u in divs:                    # q^b = F(p^a)/u with u | T+1
                    if Fa % u:
                        continue
                    m = Fa // u
                    q = iroot(m, b)
                    if q ** b != m or q <= p:
                        continue
                    if Fa * F_closed(q, b) == pa * m * (T + 1) and not_proved_composite(q):
                        found.append(((p, a), (q, b)))
            else:
                fail("prime table too short in omega2")
    return found, tested


# ---------------------------------------------------------------- F: tree
class Tree:
    def __init__(self) -> None:
        self.nodes = 0
        self.closures: list[tuple] = []

    def run(self, T: int) -> None:
        for ex in ordered_patterns(T):
            if len(ex) >= 2:
                self.rec(ex, 0, T + 1, T, 2, ())

    def rec(self, ex, i, N, D, low, chosen) -> None:
        """Primes low <= p_i < p_(i+1) < ... with prod h(p_j, ex[j]) = N/D (> 1)."""
        e = ex[i]
        xn, xd = e * D, (e + 1) * (N - D)          # x = e / ((e+1)(c-1)), c = N/D
        if i == len(ex) - 1:
            p = -(-xn // xd)                       # the only integer in [x, x+1)
            if p >= low and F_explicit(p, e) * D == N * (e + 1) * p ** e:
                self.closures.append(chosen + ((p, e),))
            return
        p = max(low, xn // xd + 1)                 # (i) and h < c give p > x
        later = ex[i + 1:]
        while True:
            Fp, Gp = F_explicit(p, e), (e + 1) * p ** e
            un, ud = Fp, Gp
            for r in later:                        # later primes are >= p+1: h < 1 + r/((r+1)p)
                un *= (r + 1) * p + r
                ud *= (r + 1) * p
            if un * D <= N * ud:
                return
            if Fp * D < N * Gp and not_proved_composite(p):
                self.nodes += 1
                n2, d2 = N * Gp, D * Fp
                g = gcd(n2, d2)
                self.rec(ex, i + 1, n2 // g, d2 // g, p + 1, chosen + ((p, e),))
            p += 1


def ordered_patterns(T: int):
    if T == 1:
        yield ()
        return
    for f in range(2, T + 1):
        if T % f == 0:
            for rest in ordered_patterns(T // f):
                yield (f - 1,) + rest


def is_solution(c) -> bool:
    """All factors prime, strictly increasing, and F(n) = n (tau + 1) recomputed."""
    if any(not (trial_prime(p) if p < 10 ** 14 else not_proved_composite(p)) for p, _ in c):
        return False
    if any(c[i][0] >= c[i + 1][0] for i in range(len(c) - 1)):
        return False
    n = T = F = 1
    for p, e in c:
        n, T, F = n * p ** e, T * (e + 1), F * F_explicit(p, e)
    return F == n * (T + 1)


# ---------------------------------------------------------------- G: the record
def parse_c_output(text: str) -> dict:
    runs, hits = {}, {"Q1": [], "Q2": [], "Q3": []}
    for line in text.splitlines():
        w = line.split()
        if len(w) == 2 and w[0] in hits:
            hits[w[0]].append(int(w[1]))
        elif w and w[0] == "DONE":
            kv = dict(x.split("=") for x in w[1:])
            runs[(int(kv["lo"]), int(kv["hi"]))] = (hits["Q1"], hits["Q2"], hits["Q3"], int(kv["checksum"]))
            hits = {"Q1": [], "Q2": [], "Q3": []}
    return runs


def run_c(ranges) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "a245211_sieve"
        subprocess.run(["cc", "-O2", "-o", str(exe), str(C_SRC)], check=True)
        out = ""
        for lo, hi in ranges:
            out += subprocess.run([str(exe), str(lo), str(hi)], check=True, capture_output=True, text=True).stdout
    return parse_c_output(out)


def main(argv: list[str]) -> int:
    fast = "--fast" in argv
    use_c = "--c-sieve" in argv
    reuse = argv[argv.index("--reuse") + 1] if "--reuse" in argv else None
    pos = [x for i, x in enumerate(argv) if not x.startswith("--") and (i == 0 or argv[i - 1] != "--reuse")]
    path = Path(pos[0]) if pos else DEFAULT
    rec = json.loads(path.read_text())
    t0 = time.monotonic_ns()

    def ints(v) -> bool:
        return isinstance(v, list) and all(type(x) is int for x in v)

    for key in ("sieve_N", "sieve_checksum", "tree_max_tau", "omega2_max_tau"):
        if type(rec.get(key)) is not int or rec[key] < 1:
            fail(f"record: {key} must be a positive int")
            return 1

    check_oeis()
    check_factor_route()

    N = rec["sieve_N"]
    q1, q2, q3, chk, dominated = check_range(N)
    print(f"B  n <= {N}: Q1 {q1}, Q2 (not a power of 2) {q2}, Q3 {q3}, checksum {chk}; "
          f"Lemma 1 contrapositive holds on all {dominated} n with a small prime")
    if [q1, q2, q3, chk] != [rec.get("sieve_q1"), rec.get("sieve_q2"), rec.get("sieve_q3"), rec["sieve_checksum"]]:
        fail("record: sieve lists or checksum differ from my recomputation")

    check_inequalities()
    check_lemma2()

    o2max = min(rec["omega2_max_tau"], 200) if fast else rec["omega2_max_tau"]
    found2, tested = omega2_by_divisibility(o2max)
    sols2 = sorted(sorted([list(x) for x in s]) for s in found2 if is_solution(tuple(sorted(s))))
    print(f"E  omega = 2, tau <= {o2max}, by q^b = F(p^a)/u: {tested} (exponent pair, p) cases, "
          f"candidates {found2}, solutions {sols2}")

    tmax = min(rec["tree_max_tau"], 20) if fast else rec["tree_max_tau"]
    tree = Tree()
    for T in range(4, tmax + 1):
        tree.run(T)
    sols = sorted(sorted([list(x) for x in c]) for c in tree.closures if is_solution(c))
    composite = [c for c in tree.closures if not is_solution(c)]
    print(f"F  tau <= {tmax}, omega >= 2: {tree.nodes} inner nodes, {len(tree.closures)} integer closures, "
          f"{len(composite)} of them with a composite last factor, solutions {sols}")
    for c in composite:
        print("     closure with composite factor:", " * ".join(f"{p}^{e}" for p, e in c))

    want = rec.get("q1_solutions")
    if not fast:
        shaped = isinstance(want, list) and all(
            isinstance(s, list) and all(isinstance(pe, list) and len(pe) == 2 and ints(pe) for pe in s)
            for s in want)
        if not shaped:
            fail("record: q1_solutions malformed")
        elif sols != sorted(sorted(s) for s in want):
            fail("record: q1_solutions differ from my tree")
        elif sols2 != sorted(sorted(s) for s in want if len(s) == 2):
            fail("record: two-prime solutions differ from my omega = 2 enumeration")
        if sols != [[[3, 1], [7, 1]]] or sols2 != [[[3, 1], [7, 1]]]:
            fail("solutions other than 21 (or 21 missing)")

    runs = rec.get("c_sieve_runs")
    nxt = 1
    if not isinstance(runs, list) or not runs:
        fail("record: c_sieve_runs missing")
        runs = []
    for r in runs:
        ok = (isinstance(r, dict) and set(r) == {"lo", "hi", "q1", "q2", "q3", "checksum"}
              and all(type(r[k]) is int for k in ("lo", "hi", "checksum"))
              and all(ints(r[k]) for k in ("q1", "q2", "q3")))
        if not ok or r["lo"] != nxt or r["hi"] < r["lo"]:
            fail("record: a C run is malformed or the runs are not contiguous from 1")
            break
        nxt = r["hi"] + 1
        expect_q1 = [21] if r["lo"] <= 21 <= r["hi"] else []
        if r["q1"] != expect_q1 or r["q2"] or r["q3"]:
            fail(f"record: C run {r['lo']}..{r['hi']} lists hits {r['q1']} {r['q2']} {r['q3']}, "
                 f"the claim needs {expect_q1} [] []")
    mine = None
    if reuse:
        mine = parse_c_output(Path(reuse).read_text())
    elif use_c:
        mine = run_c([(r["lo"], r["hi"]) for r in runs if isinstance(r, dict)])
    if mine is None:
        print("G  recorded C runs: format, contiguity and stated hits checked; checksums NOT recomputed "
              "(use --c-sieve or --reuse)")
    else:
        for r in runs:
            key = (r["lo"], r["hi"])
            if key not in mine:
                fail(f"no run of my sieve for {key}")
            elif mine[key] != (r["q1"], r["q2"], r["q3"], r["checksum"]):
                fail(f"record: C run {key} differs from my sieve: mine {mine[key]}")
            else:
                print(f"G  C run {key[0]}..{key[1]}: hits and checksum {r['checksum']} equal my own sieve")
    print(f"time {(time.monotonic_ns() - t0) // 10 ** 9} s")
    if FAILS:
        print(f"REJECTED ({len(FAILS)} failures)")
        return 1
    print("ACCEPTED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
