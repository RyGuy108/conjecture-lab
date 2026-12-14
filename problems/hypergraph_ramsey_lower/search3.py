"""Search for group-invariant colourings of triples: lower bounds for R(s,t;3).

Run from the repo root, e.g.:
    uv run python problems/hypergraph_ramsey_lower/search3.py --s 4 --t 5 --n 37 --a 10
    uv run python problems/hypergraph_ramsey_lower/search3.py --s 4 --t 5 --n 37 --a 6 --fixed 1

Points: Z_n plus `fixed` extra points (fixed by the group). The group G(n,a) is the maps
x -> a^i x + b of Z_n (gcd(a, n) = 1), as in arXiv:2611.25143. A colour (0 or 1) is chosen
per G-orbit of triples; every s-subset must contain a triple of colour 1 and every t-subset
a triple of colour 0. Orbits of triples, s-subsets and t-subsets are found with union-find
over the two generators x -> x+1 and x -> a x; one clause per orbit of s- and t-subsets.
CaDiCaL (python-sat) decides. A found colouring is written as an explicit list of the
colour-0 triples (see verify.py); verify.py checks every subset directly.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from math import gcd
from pathlib import Path

try:
    from .search import run_solver
except ImportError:  # run as a script
    from search import run_solver


def orbits(N: int, n: int, a: int, k: int) -> dict[tuple[int, ...], int]:
    """Map each k-subset of the N points to an orbit id under <x+1, a x> on Z_n."""
    def g1(x: int) -> int:
        return (x + 1) % n if x < n else x

    def g2(x: int) -> int:
        return (a * x) % n if x < n else x

    subs = list(itertools.combinations(range(N), k))
    idx = {S: i for i, S in enumerate(subs)}
    parent = list(range(len(subs)))

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, S in enumerate(subs):
        for g in (g1, g2):
            j = idx[tuple(sorted(g(x) for x in S))]
            ri, rj = find(i), find(j)
            if ri != rj:
                parent[ri] = rj
    roots: dict[int, int] = {}
    return {S: roots.setdefault(find(i), len(roots)) for i, S in enumerate(subs)}


def solve(n: int, a: int, fixed: int, s: int, t: int, timeout: float = 300.0,
          verbose: bool = True) -> tuple[str, dict | None]:
    assert gcd(a, n) == 1
    t0 = time.time()
    N = n + fixed
    orb3 = orbits(N, n, a, 3)
    nv = max(orb3.values()) + 1

    def clauses_for(m: int, colour: int) -> set[tuple[int, ...]]:
        out = set()
        orbm = orbits(N, n, a, m)
        seen = set()
        for S, o in orbm.items():
            if o in seen:
                continue
            seen.add(o)
            vs = sorted({orb3[T] + 1 for T in itertools.combinations(S, 3)})
            # variable v true <=> orbit has colour 1; an all-colour-`colour` m-set is banned
            out.add(tuple(v if colour == 0 else -v for v in vs))
        return out

    cls = clauses_for(s, 0) | clauses_for(t, 1)
    if verbose:
        print(f"n={n} a={a} fixed={fixed}: {nv} triple orbits, {len(cls)} clauses "
              f"({time.time() - t0:.1f}s)", flush=True)
    res, model = run_solver([list(c) for c in cls], "cadical195", timeout)
    dt = time.time() - t0
    if res is None:
        return f"TIMEOUT {dt:.0f}s", None
    if not res:
        return f"UNSAT {dt:.0f}s", None
    pos = {v for v in model if v > 0}
    zero = [list(T) for T, o in orb3.items() if o + 1 not in pos]
    return f"SAT {dt:.0f}s", {"k": 3, "s": s, "t": t, "points": N, "colour0_triples": zero}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s", type=int, required=True)
    ap.add_argument("--t", type=int, required=True)
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--a", type=int, nargs="+", required=True)
    ap.add_argument("--fixed", type=int, default=0)
    ap.add_argument("--timeout", type=float, default=300.0)
    ap.add_argument("--out", type=str, default=None)
    o = ap.parse_args(argv)
    for a in o.a:
        status, rec = solve(o.n, a, o.fixed, o.s, o.t, o.timeout)
        print(f"R({o.s},{o.t};3) Z_{o.n}+{o.fixed} G(n,{a}): {status}", flush=True)
        if rec is not None and o.out:
            Path(o.out).write_text(json.dumps(rec) + "\n")
            print(f"wrote {o.out}")
            return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
