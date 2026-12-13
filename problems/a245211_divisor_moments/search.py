"""Search for A245211 / A245212 fixed points.

Run from the repo root:
    python3 problems/a245211_divisor_moments/search.py sieve LO HI   # C sieve, Q1/Q2/Q3 in [LO, HI]
    python3 problems/a245211_divisor_moments/search.py tree X0 X1    # Q1 exact tree, tau(n) in [X0, X1]
    python3 problems/a245211_divisor_moments/search.py omega2 Y      # Q1 with omega(n) = 2, tau(n) <= Y

Q1: F(n) = n*(tau(n)+1) with F(n) = sum_{d|n} d*tau(d), i.e. A245211(n) = n.
Tree: write F(p^e) = (e+1) p^e h(p,e). Q1 is prod h(p_i,e_i) = 1 + 1/T with T = tau(n).
For an ordered exponent tuple (primes increasing) the bounds
    1 + e/((e+1)p) <= h(p,e) < 1 + e/((e+1)(p-1))
bound each prime from both sides given the residual target; the last prime is the unique
integer in [x, x+1), x = e/((e+1)(c-1)). Exact integer arithmetic throughout.
"""

from __future__ import annotations

import subprocess
import sys
import time
from math import gcd
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "divmom_sieve.c"
BIN = Path("/tmp") / "divmom_sieve_bin"

MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_probable_prime(n: int) -> bool:
    """Miller-Rabin with 12 bases (deterministic below 3.3e24). 'False' is always correct."""
    if n < 2:
        return False
    for q in MR_BASES:
        if n % q == 0:
            return n == q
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


def F_pe(p: int, e: int) -> int:
    """F(p^e) = sum_{j=0}^{e} (j+1) p^j (closed form)."""
    return ((e + 1) * p ** (e + 2) - (e + 2) * p ** (e + 1) + 1) // ((p - 1) ** 2)


def ordered_tuples(T: int):
    """Ordered exponent tuples (e_1, ..., e_k) with prod (e_i + 1) = T."""
    if T == 1:
        yield ()
        return
    for d in range(2, T + 1):
        if T % d == 0:
            for r in ordered_tuples(T // d):
                yield (d - 1,) + r


class Tree:
    def __init__(self) -> None:
        self.nodes = 0
        self.closures: list[list[tuple[int, int]]] = []  # integer last factor solving exactly

    def dfs(self, N: int, D: int, ex: tuple[int, ...], j: int, pmin: int, pref: list) -> None:
        e = ex[j]
        num, den = e * D, (e + 1) * (N - D)  # x = num/den
        if j == len(ex) - 1:
            self.nodes += 1
            p = max(pmin, -(-num // den))
            if p * den < num + den and F_pe(p, e) * D == N * (e + 1) * p ** e:
                self.closures.append(pref + [(p, e)])
            return
        rest = ex[j + 1:]
        p = max(pmin, num // den)
        while True:
            Fp, G = F_pe(p, e), (e + 1) * p ** e
            un, ud = Fp, G
            for r in rest:
                un *= (r + 1) * p + r
                ud *= (r + 1) * p
            if un * D <= N * ud:
                break
            if Fp * D < N * G and is_probable_prime(p):
                self.nodes += 1
                n2, d2 = N * G, D * Fp
                g = gcd(n2, d2)
                self.dfs(n2 // g, d2 // g, ex, j + 1, p + 1, pref + [(p, e)])
            p += 1

    def run_tau(self, T: int, max_k: int | None = None) -> None:
        for ex in ordered_tuples(T):
            if len(ex) >= 2 and (max_k is None or len(ex) <= max_k):
                self.dfs(T + 1, T, ex, 0, 2, [])


def solutions(closures):
    """Closures whose factors are all prime (probable prime) and increasing."""
    return [c for c in closures if all(is_probable_prime(p) for p, _ in c)]


def run_sieve(lo: int, hi: int) -> str:
    if not BIN.exists() or BIN.stat().st_mtime < SRC.stat().st_mtime:
        subprocess.run(["gcc", "-O2", "-o", str(BIN), str(SRC)], check=True)
    return subprocess.run([str(BIN), str(lo), str(hi)], check=True, capture_output=True, text=True).stdout


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "sieve":
        t = time.time()
        print(run_sieve(int(args[1]), int(args[2])), end="")
        print(f"time {time.time() - t:.1f}s")
        return 0
    if args and args[0] == "tree":
        tr = Tree()
        for T in range(int(args[1]), int(args[2]) + 1):
            n0, t = tr.nodes, time.time()
            tr.run_tau(T)
            print(f"tau={T} nodes={tr.nodes - n0} time={time.time() - t:.2f}s", flush=True)
        print("closures", len(tr.closures), "solutions", solutions(tr.closures))
        return 0
    if args and args[0] == "omega2":
        tr, t = Tree(), time.time()
        for T in range(4, int(args[1]) + 1):
            tr.run_tau(T, max_k=2)
        print("omega2 closures", tr.closures, "solutions", solutions(tr.closures),
              f"nodes {tr.nodes} time {time.time() - t:.1f}s")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
