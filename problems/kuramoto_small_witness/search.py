"""Search for small witnesses: twisted states on clique blow-ups of circulants (numpy floats).

Run from the repo root:
    python3 problems/kuramoto_small_witness/search.py            # writes result.json
    python3 problems/kuramoto_small_witness/search.py --exhaustive 26 2/3

Family: G = C_n(S)[K_m] (vertex (j,i) ~ (j',i') iff j = j', i != i' or j'-j in S), phases
2 pi q j / n. By Cayley-graph characters the nontrivial Hessian eigenvalues are
m * sum_{k in S} cos(2 pi q k/n)(1 - cos(2 pi p k/n)), p = 1..n-1, and, when m >= 2,
m * (1 + sum_{k in S} cos(2 pi q k/n)). mu = (m(|S|+1) - 1)/(nm - 1).
Floats here are evidence only; verify.py re-checks every witness exactly.
"""

from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

OUT = Path(__file__).with_name("result.json")
THRESHOLDS = [Fraction(2, 3), Fraction(17, 25)]


def sym(n: int, half) -> list[int]:
    return sorted(set(half) | {(n - h) % n for h in half})


def margins(n: int, S: list[int], q: int = 1) -> tuple[float, float]:
    """(min quotient eigenvalue per unit m, transverse eigenvalue per unit m)."""
    k = np.array(S)
    c = np.cos(2 * np.pi * q * k / n)
    p = np.arange(1, n)[:, None]
    lam = (c[None, :] * (1 - np.cos(2 * np.pi * p * k[None, :] / n))).sum(1).min()
    return float(lam), float(1 + c.sum())


def smallest_m(n: int, size: int, r: Fraction, need_transverse_ok: bool) -> int | None:
    """Least m with (m(size+1)-1)/(nm-1) > r (m = 1 is the plain circulant)."""
    if Fraction(size, n - 1) > r:
        return 1
    if not need_transverse_ok or Fraction(size + 1, n) <= r:
        return None
    m = 2
    while not Fraction(m * (size + 1) - 1, n * m - 1) > r:
        m += 1
    return m


def knn_best(r: Fraction, nmax: int = 400):
    """Smallest N over k-nearest-neighbour rings (q = 1) and their clique blow-ups."""
    best = None
    for n in range(4, nmax):
        for k in range(1, (n - 1) // 2 + 1):
            S = sym(n, range(1, k + 1))
            if Fraction(len(S) + 1, n) <= r:
                continue
            lam, tr = margins(n, S)
            if lam <= 1e-9:
                continue
            m = smallest_m(n, len(S), r, tr > 1e-9)
            if m and (best is None or n * m < best[0]):
                best = (n * m, n, m, S)
    return best


def exhaustive(nmax: int, r: Fraction):
    """All symmetric S and q for n < nmax; return the smallest N found (or None)."""
    best = None
    for n in range(4, nmax):
        half = list(range(1, n // 2 + 1))
        for size in range(len(half), 0, -1):
            for H in itertools.combinations(half, size):
                S = sym(n, H)
                if Fraction(len(S) + 1, n) <= r:
                    continue
                for q in range(1, n // 2 + 1):
                    lam, tr = margins(n, S, q)
                    if lam <= 1e-9:
                        continue
                    m = smallest_m(n, len(S), r, tr > 1e-9)
                    if m and (best is None or n * m < best[0]):
                        best = (n * m, n, m, S, q)
    return best


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "--exhaustive":
        print(exhaustive(int(args[1]), Fraction(args[2])))
        return 0
    witnesses = []
    for r in THRESHOLDS:
        N, n, m, S = knn_best(r)
        print(f"mu > {r}: N = {N} (n = {n}, m = {m}, |S| = {len(S)})")
        witnesses.append({"n": n, "m": m, "q": 1, "S": S, "threshold": {"num": r.numerator, "den": r.denominator}})
    print("mu > 11/16:", knn_best(Fraction(11, 16)))
    OUT.write_text(json.dumps({"witnesses": witnesses}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
