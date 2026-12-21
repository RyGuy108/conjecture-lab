"""SAT solver for g-invariant universal cycles of k-subsets of [n].

Finds a block B of length m = C(n,k)/ord(g) such that B g(B) g^2(B) ... g^{t-1}(B)
is a universal cycle for the k-subsets of [n], where g acts freely on k-subsets.

Uses exact orbit-bijection encoding with y[p][a] window-membership variables,
sliding-window distinctness, exact g-orbit letter-count constraints, and wlog
rotation symmetry breaking fixing window 0 to {0, ..., k-1}.
"""

from __future__ import annotations

import argparse
import sys
import time
from itertools import combinations
from math import comb
from threading import Timer

from pysat.card import CardEnc, EncType
from pysat.solvers import Solver

DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def perm_from_cycles(n: int, cycles: list[int]) -> list[int]:
    assert sum(cycles) == n
    g = list(range(n))
    off = 0
    for c in cycles:
        for i in range(c):
            g[off + i] = off + (i + 1) % c
        off += c
    return g


def perm_order(g: list[int]) -> int:
    n = len(g)
    cur = list(range(n))
    t = 0
    while True:
        cur = [g[x] for x in cur]
        t += 1
        if cur == list(range(n)):
            return t


def perm_pow(g: list[int], e: int) -> list[int]:
    n = len(g)
    t = perm_order(g)
    e %= t
    cur = list(range(n))
    for _ in range(e):
        cur = [g[x] for x in cur]
    return cur


def perm_inv(g: list[int]) -> list[int]:
    inv = [0] * len(g)
    for i, v in enumerate(g):
        inv[v] = i
    return inv


def build_orbits(n: int, k: int, g: list[int]) -> tuple[int, list[list[tuple[int, ...]]]]:
    t = perm_order(g)
    seen: set[tuple[int, ...]] = set()
    orbits: list[list[tuple[int, ...]]] = []
    for a in combinations(range(n), k):
        if a in seen:
            continue
        orb = []
        cur = a
        while cur not in seen:
            seen.add(cur)
            orb.append(cur)
            cur = tuple(sorted(g[x] for x in cur))
        if len(orb) != t:
            raise ValueError(f"g does not act freely on {k}-subsets: orbit size {len(orb)} != {t}")
        orbits.append(orb)
    return t, orbits


def solve_ucycle(
    n: int,
    k: int,
    g: list[int],
    solver_name: str = "cadical300",
    timeout: float = 60.0,
    use_w_amo: bool = True,
    use_both_dirs: bool = False,
) -> tuple[str, str | None, float, int, int]:
    t, orbits = build_orbits(n, k, g)
    m = len(orbits)
    assert m * t == comb(n, k)

    # Precompute powers of g^{-1} for wrap-around indexing:
    # Position q in expanded cycle has symbol g^{q // m}(B[q % m]) == a
    # iff B[q % m] == g^{-(q // m)}(a).
    ginv = perm_inv(g)
    max_wrap = (m + k - 1) // m + 1
    ginv_pows = [perm_pow(ginv, e) for e in range(max_wrap + 1)]

    nv = 0

    def new_var() -> int:
        nonlocal nv
        nv += 1
        return nv

    # x[p][a]: B[p] == a
    x = [[new_var() for _ in range(n)] for _ in range(m)]

    def sym_var(q: int, a: int) -> int:
        # s[q] == a  <=>  B[q % m] == g^{-(q // m)}(a)
        return x[q % m][ginv_pows[q // m][a]]

    clauses: list[list[int]] = []

    # 1. Exactly one symbol per position in B
    for p in range(m):
        clauses.append(x[p][:])
        for a, b in combinations(range(n), 2):
            clauses.append([-x[p][a], -x[p][b]])

    # 2. Sliding-window distinctness: no symbol repeated within distance 1..k-1
    for p in range(m):
        for d in range(1, k):
            for a in range(n):
                u = sym_var(p, a)
                v = sym_var(p + d, a)
                if u == v:
                    # Impossible for this symbol to be at p
                    clauses.append([-u])
                else:
                    clauses.append([-u, -v])

    # 3. Exact g-cycle letter counts in B
    # Each symbol appears occ = C(n,k)/n times in full cycle.
    # A g-cycle O of length z contributes (t/z) occurrences of each symbol in O per occurrence in B.
    occ = comb(n, k) // n
    visited = [False] * n
    g_cycles = []
    for i in range(n):
        if not visited[i]:
            cyc = []
            cur = i
            while not visited[cur]:
                visited[cur] = True
                cyc.append(cur)
                cur = g[cur]
            g_cycles.append(cyc)

    if len(g_cycles) > 1:
        for cyc in g_cycles:
            z = len(cyc)
            per = t // z
            if occ % per != 0:
                return "UNSAT_COUNT", None, 0.0, nv, len(clauses)
            need = occ // per
            # Indicator c_p: B[p] in cyc
            if z == 1:
                lits = [x[p][cyc[0]] for p in range(m)]
            else:
                lits = []
                for p in range(m):
                    v = new_var()
                    lits.append(v)
                    for a in cyc:
                        clauses.append([-x[p][a], v])
                    clauses.append([-v] + [x[p][a] for a in cyc])
            cnf = CardEnc.equals(lits=lits, bound=need, top_id=nv, encoding=EncType.seqcounter)
            nv = max(nv, cnf.nv)
            clauses.extend(cnf.clauses)

    # 4. Window membership variables y[p][a]
    y = [[new_var() for _ in range(n)] for _ in range(m)]
    use_comp = (n - k) < k
    for p in range(m):
        for a in range(n):
            svs = [sym_var(p + j, a) for j in range(k)]
            # sym -> y
            for sv in svs:
                clauses.append([-sv, y[p][a]])
            # y -> OR sym (needed when using positive inclusion, helpful in general)
            if not use_comp or use_both_dirs:
                clauses.append([-y[p][a]] + svs)

    # 5. WLOG rotation symmetry breaking: window 0 covers {0, 1, ..., k-1}
    first_set = tuple(range(k))
    for a in range(n):
        clauses.append([y[0][a] if a < k else -y[0][a]])

    # 6. Orbit coverage: each orbit o is hit by some window p (and w[o][p] forms an m x m permutation)
    first_orb = next(idx for idx, orb in enumerate(orbits) if first_set in orb)
    w_by_o: list[list[int]] = [[] for _ in range(m)]
    w_by_p: list[list[int]] = [[] for _ in range(m)]

    for o, orb in enumerate(orbits):
        if o == first_orb:
            continue
        o_lits = []
        for p in range(1, m):
            w_op = new_var() if use_w_amo else 0
            z_list = []
            for A in orb:
                z = new_var()
                z_list.append(z)
                if use_comp:
                    A_set = set(A)
                    for b in range(n):
                        if b not in A_set:
                            clauses.append([-z, -y[p][b]])
                    if use_both_dirs:
                        for a in A:
                            clauses.append([-z, y[p][a]])
                else:
                    for a in A:
                        clauses.append([-z, y[p][a]])
                    if use_both_dirs:
                        A_set = set(A)
                        for b in range(n):
                            if b not in A_set:
                                clauses.append([-z, -y[p][b]])
                if use_w_amo:
                    clauses.append([-z, w_op])
            if use_w_amo:
                clauses.append([-w_op] + z_list)
                w_by_o[o].append(w_op)
                w_by_p[p].append(w_op)
                o_lits.append(w_op)
            else:
                o_lits.extend(z_list)
        clauses.append(o_lits)

    if use_w_amo:
        # At-most-one window per orbit, and exactly-one orbit per window p >= 1
        for o in range(m):
            if o == first_orb:
                continue
            cnf = CardEnc.atmost(lits=w_by_o[o], bound=1, top_id=nv, encoding=EncType.seqcounter)
            nv = max(nv, cnf.nv)
            clauses.extend(cnf.clauses)
        for p in range(1, m):
            clauses.append(w_by_p[p])
            cnf = CardEnc.atmost(lits=w_by_p[p], bound=1, top_id=nv, encoding=EncType.seqcounter)
            nv = max(nv, cnf.nv)
            clauses.extend(cnf.clauses)

    t0 = time.time()
    # Use a subprocess or SIGALRM via python? CaDiCaL/Kissat C++ solve() ignores SIGALRM until done,
    # so caller should enforce timeout via process timeout (e.g. `perl -e 'alarm shift; exec @ARGV'`),
    # or for solvers supporting solve_limited (glucose/minisat) we can use Timer.
    with Solver(name=solver_name, bootstrap_with=clauses) as s:
        res = s.solve()
        dt = time.time() - t0
        if res is True:
            model = set(v for v in s.get_model() if v > 0)
            block = [next(a for a in range(n) if x[p][a] in model) for p in range(m)]
            return "SAT", "".join(DIGITS[a] for a in block), dt, nv, len(clauses)
        elif res is False:
            return "UNSAT", None, dt, nv, len(clauses)
        else:
            return "TIMEOUT", None, dt, nv, len(clauses)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int)
    ap.add_argument("k", type=int)
    ap.add_argument("cycles", type=int, nargs="+", help="cycle lengths of g summing to n")
    ap.add_argument("--solver", default="cadical300")
    ap.add_argument("--timeout", type=float, default=60.0)
    ap.add_argument("--no-w-amo", action="store_true")
    ap.add_argument("--both-dirs", action="store_true")
    args = ap.parse_args()

    g = perm_from_cycles(args.n, args.cycles)
    status, block, dt, nv, nc = solve_ucycle(
        args.n, args.k, g,
        solver_name=args.solver,
        timeout=args.timeout,
        use_w_amo=not args.no_w_amo,
        use_both_dirs=args.both_dirs,
    )
    print(f"({args.n},{args.k}) cycles={args.cycles} solver={args.solver} vars={nv} clauses={nc} status={status} time={dt:.2f}s", file=sys.stderr)
    if block is not None:
        print(block)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
