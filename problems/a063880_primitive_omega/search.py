"""Exact enumeration of powerful n with k distinct primes and F(n) = 2 (OEIS A063880).

F(n) = prod_{p^e || n} f(p, e), f(p, e) = sigma(p^e)/(p^e + 1); n is a term of A063880 iff
F(n) = 2, and the primitive terms are exactly the powerful terms (STATEMENT.md). This program
lists every powerful n with exactly k distinct primes, in a class given by the exponent of 2,
with F(n) = 2. The pruning argument is written out in RESULT.md ("Pruning argument"); the
comments below name the step (B1..B6) each test implements.

Run from the repo root:
    python3 problems/a063880_primitive_omega/search.py --k 3 --amax 40
    python3 problems/a063880_primitive_omega/search.py --k 4 --odd
    python3 problems/a063880_primitive_omega/search.py --k 4 --amin 2 --amax 6
    python3 problems/a063880_primitive_omega/search.py --quick       # small runs for tests

All arithmetic is exact (Python integers and fractions.Fraction). Primality: deterministic
Miller-Rabin with the first 13 prime bases, valid below 3.3 * 10^24; the program raises an
error if it ever needs to test a larger number.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
MR_LIMIT = 3317044064679887385961981  # bases above are deterministic below this


class Closure(Exception):
    """A node whose supremum is exactly 2 while primes remain (not handled by the argument)."""


def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for p in MR_BASES:
        if n % p == 0:
            return n == p
    if n >= MR_LIMIT:
        raise ValueError(f"primality test asked for {n} >= {MR_LIMIT}")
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


_F: dict[tuple[int, int], tuple[int, int]] = {}


def f(p: int, e: int) -> tuple[int, int]:
    """f(p, e) = sigma(p^e)/(p^e + 1) as an (unreduced) pair (numerator, denominator)."""
    key = (p, e)
    v = _F.get(key)
    if v is None:
        pe = p**e
        v = ((pe * p - 1) // (p - 1), pe + 1)
        _F[key] = v
    return v


def slack_key(cell: tuple[int, int]) -> int:
    """Heuristic only (which cell to split): L(p)/f(p, E) - 1 = (p+1)/(p^(E+1)-1)."""
    p, e = cell
    return (p ** (e + 1) - 1) // (p + 1)


class Search:
    def __init__(self, k: int, two_exps: list[int], include_odd: bool, target: Fraction = Fraction(2)) -> None:
        self.k = k
        self.tn = target.numerator
        self.td = target.denominator
        self.two_exps = two_exps
        self.include_odd = include_odd
        self.solutions: list[dict[int, int]] = []
        self.nodes = 0
        self.leaf_tests = 0
        self.refinements = 0
        self.max_prime = 0

    # ----- fixed primes: all exponents in cells [E, inf) (step B6) -----
    def box_solve(self, fixed_exps: dict[int, int], cells: list[tuple[int, int]], tn: int, td: int) -> None:
        """All e_i >= E_i with prod f(p_i, e_i) = tn/td."""
        lo_n = lo_d = sup_n = sup_d = 1
        for p, e0 in cells:
            a, b = f(p, e0)
            lo_n *= a
            lo_d *= b
            sup_n *= p
            sup_d *= p - 1
        if lo_n * td > tn * lo_d or sup_n * td <= tn * sup_d:
            return
        if len(cells) == 1:
            p, e = cells[0]
            while True:  # terminates: f(p, e) increases to L(p) > target
                a, b = f(p, e)
                if a * td >= tn * b:
                    break
                e += 1
            if a * td == tn * b:
                sol = dict(fixed_exps)
                sol[p] = e
                self.record(sol)
            return
        i = min(range(len(cells)), key=lambda j: slack_key(cells[j]))
        p, e0 = cells[i]
        a, b = f(p, e0)
        fe = dict(fixed_exps)
        fe[p] = e0
        self.box_solve(fe, cells[:i] + cells[i + 1 :], tn * b, td * a)
        self.box_solve(fixed_exps, cells[:i] + [(p, e0 + 1)] + cells[i + 1 :], tn, td)

    def record(self, exps: dict[int, int]) -> None:
        prod = Fraction(1)
        for p, e in exps.items():
            prod *= Fraction(*f(p, e))
        assert prod == Fraction(self.tn, self.td) and all(e >= 2 for e in exps.values())
        assert len(exps) == self.k
        self.solutions.append(dict(sorted(exps.items())))

    # ----- main depth-first search -----
    def run(self) -> None:
        if self.include_odd:
            self.dfs({}, 1, 1, [], 2, self.k)  # last = 2: next prime >= 3
        for a in self.two_exps:
            self.dfs({2: a}, *f(2, a), [], 2, self.k - 1)

    def dfs(self, exps: dict[int, int], fn: int, fd: int, cells: list[tuple[int, int]], last: int, m: int) -> None:
        """Partial product = (fn/fd) * prod over cells; m primes still to choose, all > last."""
        self.nodes += 1
        tn, td = self.tn, self.td
        if m == 0:
            if not cells:
                self.leaf_tests += 1
                if fn * td == tn * fd:
                    self.record(exps)
            else:
                self.box_solve(exps, cells, tn * fd, td * fn)
            return
        pl_n, pl_d, ps_n, ps_d = fn, fd, fn, fd
        for p, e0 in cells:
            a, b = f(p, e0)
            pl_n *= a
            pl_d *= b
            ps_n *= p
            ps_d *= p - 1
        # B1: the m >= 1 remaining factors are each > 1, so the total exceeds P >= P_lo.
        if pl_n * td >= tn * pl_d:
            return
        # R_max = T/P_lo, R_min = T/P_sup (R_min = R_max = R when there are no cells)
        xn, xd = tn * pl_d, td * pl_n  # R_max
        if cells:
            if ps_n * td == tn * ps_d:
                raise Closure(f"closure at exps={exps} cells={cells} m={m}")
            nn, nd = tn * ps_d, td * ps_n  # R_min
            ra, rb = nn - nd, xn - xd  # rho_min * nd, rho_max * xd
            # B5: refine a cell when R_min <= 1 or the interval for R is too wide.
            if ra <= 0 or (m >= 2 and rb * nd > 2 * ra * xd) or (m == 1 and nd * rb - xd * ra > 6 * ra * rb):
                self.refinements += 1
                i = min(range(len(cells)), key=lambda j: slack_key(cells[j]))
                p, e0 = cells[i]
                a, b = f(p, e0)
                ex = dict(exps)
                ex[p] = e0
                self.dfs(ex, fn * a, fd * b, cells[:i] + cells[i + 1 :], last, m)
                self.dfs(exps, fn, fd, cells[:i] + [(p, e0 + 1)] + cells[i + 1 :], last, m)
                return
        else:
            nn, nd = xn, xd
            ra = rb = nn - nd
        if m == 1:
            # B3: f(s, d) - 1 lies in (1/(s+1), 1/(s-1)), so 1/rho_max - 1 < s < 1/rho_min + 1.
            lo_s = max(last + 1, xd // rb - 1)
            hi_s = nd // ra + 2
            for s in range(lo_s, hi_s + 1):
                if not (s * rb > xd - rb and s * ra < nd + ra):
                    continue
                if not is_prime(s):
                    continue
                if s > self.max_prime:
                    self.max_prime = s
                if cells:
                    self.box_solve(exps, cells + [(s, 2)], tn * fd, td * fn)
                else:
                    self.box_solve(exps, [(s, 2)], nn, nd)
            return
        # m >= 2.  B2: the next prime q has f(q, 2) < R_max and L(q)^m > R_min.
        q = max(last + 1, xd // rb - 1)
        while (q * q + q + 1) * xd >= xn * (q * q + 1):
            q += 1
        while q**m * nd > nn * (q - 1) ** m:
            if is_prime(q):
                if q > self.max_prime:
                    self.max_prime = q
                if q * xd > xn * (q - 1):
                    # B4: L(q) > R_max, so the exponent is bounded: f(q, e) < R <= R_max.
                    e = 2
                    while True:
                        a, b = f(q, e)
                        if a * xd >= xn * b:
                            break
                        ex = dict(exps)
                        ex[q] = e
                        self.dfs(ex, fn * a, fd * b, cells, q, m - 1)
                        e += 1
                else:
                    self.dfs(exps, fn, fd, cells + [(q, 2)], q, m - 1)
            q += 1


def run_class(k: int, two_exps: list[int], include_odd: bool, target: Fraction = Fraction(2)) -> dict:
    t0 = time.time()
    s = Search(k, two_exps, include_odd, target)
    s.run()
    return {
        "k": k,
        "target": str(target),
        "two_exponents": two_exps,
        "odd": include_odd,
        "solutions": [{str(p): e for p, e in sol.items()} for sol in s.solutions],
        "nodes": s.nodes,
        "leaf_tests": s.leaf_tests,
        "refinements": s.refinements,
        "max_prime_tested": s.max_prime,
        "seconds": max(1, round(time.time() - t0)),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--odd", action="store_true", help="odd n only")
    ap.add_argument("--amin", type=int, default=2)
    ap.add_argument("--amax", type=int, default=0, help="exponents of 2 from amin to amax")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", type=str, default="")
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)
    if args.quick:
        ok = True
        r2 = run_class(2, list(range(2, 41)), True)
        ok &= r2["solutions"] == [{"2": 2, "3": 3}]
        r3 = run_class(3, list(range(2, 9)), True)
        ok &= r3["solutions"] == []
        print(json.dumps([r2, r3]))
        return 0 if ok else 1
    two = list(range(args.amin, args.amax + 1)) if args.amax else []
    res = run_class(args.k, two, args.odd)
    print(json.dumps(res))
    if args.out:
        Path(args.out).write_text(json.dumps(res, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
