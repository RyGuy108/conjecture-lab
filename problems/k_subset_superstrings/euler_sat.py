"""Incremental SAT + lazy cut elimination on the quotient (k-1)-tuple graph Q = D(n,k)/<g>.

Finds a connected Eulerian rainbow subgraph (one orientation per <g>-orbit of k-subsets)
with monodromy coprime to ord(g), then extracts an exact g'-invariant universal cycle via
Hierholzer's algorithm.

Usage:
    uv run python problems/k_subset_superstrings/euler_sat.py N K c1 c2 ... [--max-deg D] [--solver cadical300]
"""

from __future__ import annotations

import argparse
import sys
import time
from itertools import combinations, permutations
from math import comb, gcd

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


def build_quotient(n: int, k: int, g: list[int]):
    t = perm_order(g)
    g_pow = [list(range(n))]
    for _ in range(t):
        g_pow.append([g[x] for x in g_pow[-1]])

    # Build k-subset orbits
    seen_k: set[tuple[int, ...]] = set()
    orb_reps: list[tuple[int, ...]] = []
    orbit_of: dict[tuple[int, ...], int] = {}
    for a in combinations(range(n), k):
        if a in seen_k:
            continue
        oid = len(orb_reps)
        cur = a
        sz = 0
        while cur not in seen_k:
            seen_k.add(cur)
            orbit_of[cur] = oid
            cur = tuple(sorted(g[x] for x in cur))
            sz += 1
        if sz != t:
            raise ValueError(f"g not free on k-subsets: sz={sz} != t={t}")
        orb_reps.append(a)

    # Canonicalize (k-1)-tuples
    v_id: dict[tuple[int, ...], int] = {}
    v_rep: list[tuple[int, ...]] = []

    def canon_tuple(tup: tuple[int, ...]) -> tuple[int, int] | None:
        best = None
        best_r = 0
        for r in range(t):
            cur = tuple(g_pow[r][x] for x in tup)
            if r > 0 and cur == tup:
                return None  # nontrivial stabilizer
            if best is None or cur < best:
                best = cur
                best_r = r
        assert best is not None
        if best not in v_id:
            v_id[best] = len(v_rep)
            v_rep.append(best)
        return v_id[best], (t - best_r) % t

    # For each color o, generate all k! oriented edges (u, v, delta)
    color_edges: list[list[tuple[int, int, int]]] = []
    for rep in orb_reps:
        edges = []
        for p in permutations(rep):
            cu = canon_tuple(p[:-1])
            cv = canon_tuple(p[1:])
            if cu is None or cv is None:
                continue
            u, phi_u = cu
            v, phi_v = cv
            edges.append((u, v, (phi_v - phi_u) % t))
        if not edges:
            raise ValueError(f"color {rep} has 0 free edges")
        color_edges.append(edges)

    return t, g_pow, orbit_of, v_rep, color_edges


def hierholzer_and_verify(
    n: int,
    k: int,
    t: int,
    g_pow: list[list[int]],
    orbit_of: dict[tuple[int, ...], int],
    v_rep: list[tuple[int, ...]],
    chosen: list[tuple[int, int, int]],
) -> tuple[list[int], str]:
    adj: dict[int, list[tuple[int, int]]] = {}
    for u, v, d in chosen:
        adj.setdefault(u, []).append((v, d))
    start_v = chosen[0][0]
    st: list[tuple[int, int]] = [(start_v, -1)]
    tour_v: list[int] = []
    tour_d: list[int] = []
    while st:
        u = st[-1][0]
        if adj.get(u):
            v, d = adj[u].pop()
            st.append((v, d))
        else:
            v, d = st.pop()
            if st:
                tour_v.append(st[-1][0])
                tour_d.append(d)
    tour_v.reverse()
    tour_d.reverse()
    m = len(chosen)
    assert len(tour_v) == m
    B = []
    P = 0
    for v, d in zip(tour_v, tour_d):
        B.append(g_pow[P][v_rep[v][0]])
        P = (P + d) % t
    R = P
    assert gcd(R, t) == 1
    gp = g_pow[R]
    # Independent check
    seen = set()
    for p in range(m):
        w = []
        for j in range(k):
            q = p + j
            wrap = q // m
            sym = B[q % m]
            for _ in range(wrap):
                sym = gp[sym]
            w.append(sym)
        assert len(set(w)) == k
        o = orbit_of[tuple(sorted(w))]
        assert o not in seen
        seen.add(o)
    assert len(seen) == m
    return gp, "".join(DIGITS[x] for x in B)


def solve_euler_sat(
    n: int,
    k: int,
    g: list[int],
    max_deg: int = 2,
    solver_name: str = "cadical300",
    forbid_self_loops: bool = False,
) -> tuple[list[int], str] | None:
    t0 = time.time()
    t, g_pow, orbit_of, v_rep, color_edges = build_quotient(n, k, g)
    m = len(color_edges)
    V = len(v_rep)
    print(f"euler_sat n={n} k={k} t={t} m={m} V={V} max_deg={max_deg}", file=sys.stderr, flush=True)

    nv = 0

    def new_var() -> int:
        nonlocal nv
        nv += 1
        return nv

    # Decision variables x[o][j]
    x: list[list[int]] = []
    in_vars: list[list[int]] = [[] for _ in range(V)]
    out_vars: list[list[int]] = [[] for _ in range(V)]
    var_info: dict[int, tuple[int, int, int, int]] = {}  # var -> (o, u, v, d)

    clauses: list[list[int]] = []

    for o, edges in enumerate(color_edges):
        xo = []
        for j, (u, v, d) in enumerate(edges):
            if forbid_self_loops and u == v:
                continue
            var = new_var()
            xo.append(var)
            var_info[var] = (o, u, v, d)
            if u != v:
                out_vars[u].append(var)
                in_vars[v].append(var)
        x.append(xo)
        # Exactly one orientation per color
        clauses.append(xo[:])
        if len(xo) <= 24:
            for a, b in combinations(xo, 2):
                clauses.append([-a, -b])
        else:
            cnf = CardEnc.atmost(lits=xo, bound=1, top_id=nv, encoding=EncType.seqcounter)
            nv = max(nv, cnf.nv)
            clauses.extend(cnf.clauses)

    # For each vertex v, encode in_deg(v) == out_deg(v) <= max_deg via sequential unary counts!
    def unary_count(lits: list[int], cap: int) -> list[int]:
        """Returns variables s[1..cap] where s[c] is true iff sum(lits) >= c, and enforces sum <= cap."""
        nonlocal nv
        if not lits:
            return []
        # DP over prefix of lits: dp[c] = (prefix sum >= c) for c = 1..cap
        dp = [0] * (cap + 1)
        for idx, lit in enumerate(lits):
            new_dp = [0] * (cap + 1)
            max_c = min(idx + 1, cap)
            for c in range(1, max_c + 1):
                v = new_var()
                new_dp[c] = v
                if c == 1:
                    if dp[1]:
                        clauses.append([-dp[1], v])
                        clauses.append([-lit, v])
                        clauses.append([-v, dp[1], lit])
                    else:
                        clauses.append([-lit, v])
                        clauses.append([-v, lit])
                else:
                    if dp[c]:
                        clauses.append([-dp[c], v])
                        clauses.append([-dp[c - 1], -lit, v])
                        clauses.append([-v, dp[c], dp[c - 1]])
                        clauses.append([-v, dp[c], lit])
                    else:
                        clauses.append([-dp[c - 1], -lit, v])
                        clauses.append([-v, dp[c - 1]])
                        clauses.append([-v, lit])
            # Enforce <= cap: cannot have dp[cap] and lit both true
            if dp[cap]:
                clauses.append([-dp[cap], -lit])
            dp = new_dp
        return dp[1:]

    for v in range(V):
        iv = in_vars[v]
        ov = out_vars[v]
        if not iv and not ov:
            continue
        cap = min(max_deg, len(iv), len(ov))
        si = unary_count(iv, cap)
        so = unary_count(ov, cap)
        for c in range(cap):
            # si[c] <-> so[c]
            clauses.append([-si[c], so[c]])
            clauses.append([-so[c], si[c]])
        # If len(iv) > cap, already enforced <= cap; if cap == 0, forbid all
        if cap == 0:
            for lit in iv:
                clauses.append([-lit])
            for lit in ov:
                clauses.append([-lit])

    print(f"  built CNF: vars={nv} clauses={len(clauses)} in {time.time() - t0:.2f}s", file=sys.stderr, flush=True)

    with Solver(name=solver_name, bootstrap_with=clauses) as s:
        cuts = 0
        while True:
            t1 = time.time()
            ok = s.solve()
            dt = time.time() - t1
            if not ok:
                print(f"  UNSAT after {cuts} cuts (total {time.time() - t0:.2f}s)", file=sys.stderr, flush=True)
                return None
            model = set(v for v in s.get_model() if v > 0)
            chosen = []
            chosen_vars = []
            adj_undir: dict[int, list[int]] = {}
            R = 0
            for o, xo in enumerate(x):
                v_hit = next(var for var in xo if var in model)
                _, u, v, d = var_info[v_hit]
                chosen.append((u, v, d))
                chosen_vars.append(v_hit)
                adj_undir.setdefault(u, []).append(v)
                adj_undir.setdefault(v, []).append(u)
                R = (R + d) % t

            # Find connected components of active vertices
            active = set(adj_undir.keys())
            comps: list[set[int]] = []
            vis: set[int] = set()
            for u in active:
                if u in vis:
                    continue
                comp: set[int] = set()
                q = [u]
                vis.add(u)
                while q:
                    cur = q.pop()
                    comp.add(cur)
                    for nb in adj_undir[cur]:
                        if nb not in vis:
                            vis.add(nb)
                            q.append(nb)
                comps.append(comp)

            if len(comps) == 1 and gcd(R, t) == 1:
                print(f"  SOLVED after {cuts} cuts (last solve {dt:.2f}s, total {time.time() - t0:.2f}s, R={R})!",
                      file=sys.stderr, flush=True)
                return hierholzer_and_verify(n, k, t, g_pow, orbit_of, v_rep, chosen)

            cuts += 1
            if len(comps) > 1:
                # Add subtour-elimination cut for EVERY proper component S:
                # at least one chosen edge must leave S (or one edge in S must be turned off)
                comps.sort(key=len)
                for comp in comps[:-1]:
                    # All possible edges leaving comp!
                    cut_lits = []
                    for u in comp:
                        for var in out_vars[u]:
                            _, eu, ev, _ = var_info[var]
                            if ev not in comp:
                                cut_lits.append(var)
                    # Wait: only require leaving comp IF comp is still active (at least one edge inside comp is used)
                    # Better: pick one currently-chosen edge var_in inside comp; if var_in is used, some edge must leave comp!
                    # Actually, if we pick ONE chosen edge var_in inside comp, (-var_in OR OR cut_lits) is 100% SOUND!
                    var_in = next(var for var in chosen_vars if var_info[var][1] in comp)
                    s.add_clause([-var_in] + cut_lits)
                if cuts <= 10 or cuts % 10 == 0:
                    print(f"  cut #{cuts}: {len(comps)} comps (sizes={[len(c) for c in comps[:5]]}), R={R}, dt={dt:.2f}s",
                          file=sys.stderr, flush=True)
            else:
                # 1 component, bad monodromy R (gcd(R, t) > 1): block this exact edge set
                s.add_clause([-v for v in chosen_vars])
                print(f"  cut #{cuts}: 1 comp but gcd(R={R}, t={t}) > 1, blocking, dt={dt:.2f}s",
                      file=sys.stderr, flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int)
    ap.add_argument("k", type=int)
    ap.add_argument("cycles", type=int, nargs="+")
    ap.add_argument("--max-deg", type=int, default=2)
    ap.add_argument("--solver", default="cadical300")
    ap.add_argument("--no-self-loops", action="store_true")
    args = ap.parse_args()

    g = perm_from_cycles(args.n, args.cycles)
    res = solve_euler_sat(args.n, args.k, g, max_deg=args.max_deg, solver_name=args.solver,
                          forbid_self_loops=args.no_self_loops)
    if res is None:
        return 1
    gp, block = res
    print(" ".join(map(str, gp)))
    print(block)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
