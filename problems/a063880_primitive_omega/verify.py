"""Independently re-check the recorded result: OEIS A063880, primitive terms with few primes.

Run from the repo root:
    python3 problems/a063880_primitive_omega/verify.py            # the recorded result.json
    python3 problems/a063880_primitive_omega/verify.py PATH       # another input, e.g. a control

What it checks (exact arithmetic only: int and fractions.Fraction):
1. The facts the pruning argument rests on (RESULT.md, "Pruning argument"), on a grid of
   primes and exponents: sigma(p^e) computed as a plain sum of powers; f(p, e) < L(p);
   f strictly increasing in e; f(p, 1) = 1; the closed form for L(p) - f(p, e);
   1/(p+1) < f(p, e) - 1 < 1/(p-1); f(p, 2) and L(p) decreasing in p; and the identity that
   makes 108 a term.
2. A separate enumerator (its own refinement policy: always split the cell with the smallest
   lower bound; its own bound for the last prime) re-runs every class listed under "rerun"
   in the input and must return exactly the recorded solutions. For the recorded result these
   are k = 2 (must find 108 only), k = 3 (odd and 2 <= v_2 <= 18), k = 4 (odd and
   2 <= v_2 <= 9); planted-target classes (target F(n0) for a known n0) check that the
   enumerator does find solutions.
3. The recorded large runs (k = 4 up to v_2 = A) are checked for shape and consistency only:
   they are too slow to repeat here (RESULT.md gives the commands and times). Runs made with
   the C port search_fast.c must be backed by "port_check" records: the port's counters on
   k = 4, v_2 = 12, 13, 14 must equal, field by field, the recorded search.py runs.
4. The 2-adic lemma of RESULT.md ("Theory"): v_2(f(q, e)) = -1 for even e and v_2(e+1) - 1
   for odd e (odd primes q, a grid), f(2, a) has odd numerator and denominator, and every
   term n <= 200000 of A063880 (found from its divisors) has sum of these over its odd primes
   equal to 1, so an odd prime exponent = 3 (mod 4).
5. The two-prime identity of RESULT.md ("Theory"): for planted q1 < q2 < q3 and exponents,
   with f(q2,e2) f(q3,e3) = (w+u)/w and y = 1/(f - 1) = A/H in lowest terms,
   (u y2 - w)(u y3 - w) = w(w + u), and s = P2'/H3', t = P3'/H2' are integers with
   s t = w(w + u).

Exit 0 only if every check passes. Does not import search.py or anything else in this folder.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
LIMIT = 3317044064679887385961981


def prime(n: int) -> bool:
    if n < 2:
        return False
    for b in BASES:
        if n % b == 0:
            return n == b
    if n >= LIMIT:
        raise ValueError("number too large for the deterministic test")
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for b in BASES:
        y = pow(b, d, n)
        if y == 1 or y == n - 1:
            continue
        composite = True
        for _ in range(r - 1):
            y = y * y % n
            if y == n - 1:
                composite = False
                break
        if composite:
            return False
    return True


def sigma_pp(p: int, e: int) -> int:
    return sum(p**i for i in range(e + 1))


_cache: dict[tuple[int, int], Fraction] = {}


def F(p: int, e: int) -> Fraction:
    v = _cache.get((p, e))
    if v is None:
        v = Fraction(sigma_pp(p, e), p**e + 1)
        _cache[(p, e)] = v
    return v


def Lim(p: int) -> Fraction:
    return Fraction(p, p - 1)


def over(a: Fraction, b: Fraction) -> Fraction:
    """a / b for nonzero Fractions, written without the true-division operator."""
    return a * Fraction(b.denominator, b.numerator)


def inv_floor(x: Fraction) -> int:
    """floor(1/x) for x > 0."""
    return x.denominator // x.numerator


def check_facts() -> list[str]:
    errs = []
    ps = [p for p in range(2, 400) if prime(p)]
    for p in ps:
        if F(p, 1) != 1:
            errs.append(f"f({p},1) != 1")
        for e in range(2, 40):
            v = F(p, e)
            if not v < Lim(p):
                errs.append(f"f({p},{e}) >= L")
            if Lim(p) - v != Fraction(p + 1, (p - 1) * (p**e + 1)):
                errs.append(f"closed form fails at {p},{e}")
            if not F(p, e - 1) < v:
                errs.append(f"not increasing at {p},{e}")
            if not Fraction(1, p + 1) < v - 1 < Fraction(1, p - 1):
                errs.append(f"window fails at {p},{e}")
    for p in range(1, 2000):
        if not Fraction(p + 1, p * p + 2 * p + 2) < Fraction(p, p * p + 1):
            errs.append(f"f(q,2) not decreasing at {p}")
    for p in range(2, 2000):
        if not Lim(p + 1) < Lim(p):
            errs.append(f"L not decreasing at {p}")
    if F(2, 2) * F(3, 3) != 2:
        errs.append("108 is not a term")
    # sigma(108) = 2 usigma(108) directly from the divisors
    divs = [d for d in range(1, 109) if 108 % d == 0]
    usig = sum(d for d in divs if _gcd(d, 108 // d) == 1)
    if sum(divs) != 2 * usig:
        errs.append("108 fails sigma = 2 usigma")
    return errs


def _gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


def v2(x: int) -> int:
    x = abs(x)
    c = 0
    while x % 2 == 0:
        x //= 2
        c += 1
    return c


def c_two(e: int) -> int:
    """The 2-adic contribution claimed in RESULT.md: -1 for even e, v_2(e+1) - 1 for odd e."""
    return -1 if e % 2 == 0 else v2(e + 1) - 1


def check_two_adic() -> list[str]:
    errs = []
    for q in [p for p in range(3, 200) if prime(p)]:
        for e in range(1, 41):
            got = v2(sigma_pp(q, e)) - v2(q**e + 1)
            if got != c_two(e):
                errs.append(f"v_2(f({q},{e})) = {got}, lemma says {c_two(e)}")
    for a in range(1, 61):
        if (2 ** (a + 1) - 1) % 2 == 0 or (2**a + 1) % 2 == 0:
            errs.append(f"f(2,{a}) not odd/odd")
    # every term n <= N0 of A063880, from a smallest-prime-factor table
    n0 = 200000
    spf = list(range(n0 + 1))
    i = 2
    while i * i <= n0:
        if spf[i] == i:
            for j in range(i * i, n0 + 1, i):
                if spf[j] == j:
                    spf[j] = i
        i += 1
    terms = []
    for n in range(2, n0 + 1):
        m = n
        fac = {}
        while m > 1:
            p = spf[m]
            fac[p] = fac.get(p, 0) + 1
            m //= p
        sig = 1
        usig = 1
        for p, e in fac.items():
            sig *= sigma_pp(p, e)
            usig *= p**e + 1
        if sig == 2 * usig:
            terms.append(n)
            tot = sum(c_two(e) for p, e in fac.items() if p != 2)
            if tot != 1 or not any(e % 4 == 3 for p, e in fac.items() if p != 2):
                errs.append(f"term {n} breaks the 2-adic lemma")
    if terms[:3] != [108, 540, 756] or len(terms) < 50:
        errs.append(f"unexpected term list start {terms[:5]}")
    return errs


def check_two_prime_identity() -> list[str]:
    errs = []
    ps = [p for p in range(3, 400) if prime(p)]
    state = 20261221  # a fixed linear congruential sequence picks the planted cases
    for _ in range(60):
        picks = []
        for _ in range(4):
            state = (state * 6364136223846793005 + 1442695040888963407) % 2**64
            picks.append(state >> 33)
        q2 = ps[picks[0] % (len(ps) - 1)]
        q3 = ps[picks[0] % (len(ps) - 1) + 1 + picks[1] % (len(ps) - 1 - picks[0] % (len(ps) - 1))]
        e2, e3 = 2 + picks[2] % 7, 2 + picks[3] % 7
        r2 = F(q2, e2) * F(q3, e3)
        w = r2.denominator
        u = r2.numerator - w
        nn = w * (w + u)
        ys = []
        for q, e in ((q2, e2), (q3, e3)):
            x = F(q, e) - 1
            ys.append(Fraction(x.denominator, x.numerator))  # 1/x in lowest terms
        y2, y3 = ys
        if (u * y2 - w) * (u * y3 - w) != nn:
            errs.append(f"identity fails at {(q2, e2, q3, e3)}")
            continue
        a2, h2, a3, h3 = y2.numerator, y2.denominator, y3.numerator, y3.denominator
        g2, g3 = _gcd(u, h2), _gcd(u, h3)
        p2, p3 = u * a2 - w * h2, u * a3 - w * h3
        if p2 % g2 or p3 % g3 or h2 % g2 or h3 % g3:
            errs.append("gcd step fails")
            continue
        p2s, p3s, h2s, h3s = p2 // g2, p3 // g3, h2 // g2, h3 // g3
        if _gcd(p2s, h2s) != 1 or _gcd(p3s, h3s) != 1:
            errs.append("coprimality step fails")
        if p2s % h3s or p3s % h2s:
            errs.append(f"divisibility fails at {(q2, e2, q3, e3)}")
            continue
        if (p2s // h3s) * (p3s // h2s) != nn:
            errs.append(f"s t != w(w+u) at {(q2, e2, q3, e3)}")
    return errs


class Enum:
    """All powerful n with exactly k distinct primes in a class and F(n) = target."""

    def __init__(self, k: int, target: Fraction, odd: bool, two_exps: list[int]) -> None:
        self.k = k
        self.T = target
        self.odd = odd
        self.two_exps = two_exps
        self.found: list[dict[int, int]] = []
        self.steps = 0

    def go(self) -> list[dict[int, int]]:
        work = []
        if self.odd:
            work.append(((), 2, self.k))
        for a in self.two_exps:
            work.append((((2, a, False),), 2, self.k - 1))
        while work:
            state, last, m = work.pop()
            work.extend(self.step(state, last, m))
        return sorted(self.found, key=lambda d: sorted(d.items()))

    def step(self, state: tuple, last: int, m: int) -> list:
        self.steps += 1
        if self.steps > 5_000_000:
            raise RuntimeError("step budget exceeded")
        exact = Fraction(1)
        lo = Fraction(1)
        sup = Fraction(1)
        cells = []
        for p, e, is_cell in state:
            if is_cell:
                cells.append((p, e))
                lo *= F(p, e)
                sup *= Lim(p)
            else:
                exact *= F(p, e)
        lo *= exact
        sup *= exact
        T = self.T
        if m == 0:
            if not cells:
                if exact == T:
                    self.found.append({p: e for p, e, _ in state})
            else:
                self.box([(p, e) for p, e, c in state if not c], cells, over(T, exact))
            return []
        if lo >= T:  # each of the m >= 1 missing factors exceeds 1
            return []
        r_max = over(T, lo)
        if cells:
            if sup == T:
                raise RuntimeError(f"closure: {state}")
            r_min = over(T, sup)
            if r_min <= 1 or (r_max - 1) > 2 * (r_min - 1):
                return self.split(state, last, m)
            if m == 1 and inv_floor(r_min - 1) - inv_floor(r_max - 1) > 4:
                return self.split(state, last, m)
        else:
            r_min = r_max
        out = []
        # next prime q > last: f(q, 2) < r_max (<= when m == 1) and L(q)^m > r_min.
        # Start: f(q, 2) - 1 > 1/(q+1) >= r_max - 1 whenever q <= 1/(r_max-1) - 1.
        q = max(last + 1, inv_floor(r_max - 1) - 1)
        while Lim(q) ** m > r_min:
            ok2 = F(q, 2) < r_max if m >= 2 else F(q, 2) <= r_max
            if ok2 and prime(q):
                if m == 1:
                    self.box([(p, e) for p, e, c in state if not c], cells + [(q, 2)], over(T, exact))
                elif Lim(q) > r_max:
                    e = 2
                    while F(q, e) < r_max:
                        out.append((state + ((q, e, False),), q, m - 1))
                        e += 1
                else:
                    out.append((state + ((q, 2, True),), q, m - 1))
            q += 1
        return out

    @staticmethod
    def split(state: tuple, last: int, m: int) -> list:
        idx = min((i for i, s in enumerate(state) if s[2]), key=lambda i: (state[i][1], state[i][0]))
        p, e, _ = state[idx]
        a = state[:idx] + ((p, e, False),) + state[idx + 1 :]
        b = state[:idx] + ((p, e + 1, True),) + state[idx + 1 :]
        return [(a, last, m), (b, last, m)]

    def box(self, fixed: list, cells: list, T: Fraction) -> None:
        todo = [(fixed, cells, T)]
        while todo:
            fixed, cells, T = todo.pop()
            if not cells:
                if T == 1:
                    self.found.append(dict(fixed))
                continue
            lo = Fraction(1)
            sup = Fraction(1)
            for p, e in cells:
                lo *= F(p, e)
                sup *= Lim(p)
            if lo > T or sup <= T:
                continue
            i = min(range(len(cells)), key=lambda j: (cells[j][1], cells[j][0]))
            p, e = cells[i]
            todo.append((fixed + [(p, e)], cells[:i] + cells[i + 1 :], over(T, F(p, e))))
            todo.append((fixed, cells[:i] + [(p, e + 1)] + cells[i + 1 :], T))


def parse_solutions(sols: list) -> list[dict[int, int]]:
    out = []
    for s in sols:
        if not isinstance(s, dict):
            raise ValueError("solution is not an object")
        d = {}
        for p, e in s.items():
            if not isinstance(e, int) or isinstance(e, bool):
                raise ValueError("exponent is not an integer")
            d[int(p)] = e
        out.append(d)
    return sorted(out, key=lambda d: sorted(d.items()))


def check_record(data: dict) -> list[str]:
    errs = []
    for cls in data["rerun"]:
        k = cls["k"]
        target = Fraction(cls.get("target", "2"))
        two = cls["two_exponents"]
        if not all(isinstance(a, int) and a >= 2 for a in two):
            errs.append(f"bad exponents of 2 in {cls}")
            continue
        want = parse_solutions(cls["solutions"])
        for sol in want:
            val = Fraction(1)
            for p, e in sol.items():
                val *= F(p, e)
            if val != target or len(sol) != k or any(e < 2 for e in sol.values()):
                errs.append(f"recorded solution {sol} is not a solution")
        got = Enum(k, target, cls["odd"], two).go()
        if got != want:
            errs.append(f"class k={k} odd={cls['odd']} 2^{two[:1]}..: got {got}, recorded {want}")
    for run in data["large_runs"]:
        if run["solutions"] != [] or run["k"] != 4 or not isinstance(run["nodes"], int):
            errs.append(f"large run malformed: {run.get('two_exponents')}")
        if any(not isinstance(a, int) for a in run["two_exponents"]):
            errs.append("large run exponent not an integer")
    by_a = {}
    for run in data["large_runs"]:
        if not run["odd"] and len(run["two_exponents"]) == 1:
            by_a[run["two_exponents"][0]] = run
    if any(run.get("program") == "search_fast.c" for run in data["large_runs"]):
        ports = data.get("port_check", [])
        seen = set()
        for pc in ports:
            (a,) = pc["two_exponents"]
            ref = by_a.get(a)
            if ref is None or ref.get("program") == "search_fast.c":
                errs.append(f"port check for v_2 = {a} has no search.py run to compare with")
                continue
            for key in ("k", "odd", "solutions", "nodes", "leaf_tests", "refinements", "max_prime_tested"):
                if pc[key] != ref[key]:
                    errs.append(f"port check v_2 = {a}: {key} {pc[key]} != search.py {ref[key]}")
            seen.add(a)
        if not {12, 13, 14} <= seen:
            errs.append("port runs recorded without port checks at v_2 = 12, 13, 14")
    covered = sorted(a for run in data["large_runs"] for a in run["two_exponents"])
    amax = data["claim"]["k4_two_exponent_max"]
    if covered != list(range(2, amax + 1)):
        errs.append(f"large runs cover {covered}, claim says 2..{amax}")
    if not any(run["odd"] for run in data["large_runs"]):
        errs.append("no recorded odd k = 4 run")
    return errs


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        text = path.read_text()
        data = json.loads(text, parse_float=lambda s: (_ for _ in ()).throw(ValueError("float")))
        errs = check_facts() + check_two_adic() + check_two_prime_identity() + check_record(data)
    except (ValueError, KeyError, TypeError, RuntimeError) as exc:
        print(f"verify.py: {path}: {exc}", file=sys.stderr)
        return 1
    for e in errs:
        print(f"verify.py: {path}: {e}", file=sys.stderr)
    if errs:
        return 1
    print(f"verify.py: {path}: OK")
    for cls in data["rerun"]:  # every class here was enumerated by check_record
        two = cls["two_exponents"]
        if Fraction(cls.get("target", "2")) != 2 or not cls["odd"] or not two or two != list(range(2, two[-1] + 1)):
            continue
        found = []
        for sol in parse_solutions(cls["solutions"]):
            n = 1
            for p, e in sol.items():
                n *= p**e
            found.append(str(n))
        other = f"other than {', '.join(found)} " if found else ""
        print(f"CLAIM: there is no powerful n {other}with exactly {cls['k']} distinct primes and "
              f"sigma(n) = 2 usigma(n) that is odd or has 2 <= v_2(n) <= {two[-1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
