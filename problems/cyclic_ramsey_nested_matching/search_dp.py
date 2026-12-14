"""Interval-DP CNF for R_cyc(NM_2k, K_l), solved with CaDiCaL, with LRAT output.

Run from the repo root with the tools venv (python-sat):

    python problems/cyclic_ramsey_nested_matching/search_dp.py sat 8 3 23 out.json [sb]
        solve the dp CNF; on SAT write the colouring (verify.py format)
    python problems/cyclic_ramsey_nested_matching/search_dp.py rot 8 3 24 s out.json
        same, restricted to colourings invariant under the rotation v -> v + s (no sb)
    python problems/cyclic_ramsey_nested_matching/search_dp.py unsat 8 3 24 p.lrat f.cnf [sb]
        write the CNF and run CaDiCaL 1.9.5 (python-sat, lrat=1, binary=0) with an LRAT proof

Encoding (kind K only). Vertices 0..n-1 on a circle; variable x(i, j), i < j, numbered as in
search.py (row by row), is true iff edge ij is red. For a vertex a and 1 <= L <= n-1 the arc
A(a, L) is the vertex sequence a, a+1, ..., a+L (mod n), in that order. For 1 <= t <= k-1
with 2t - 1 <= L there is a variable F(a, L, t), meant as "A(a, L) contains t red chords that
are pairwise nested in the order of the arc". Clauses (only "structure present => F true"):
  F(a+1, L-1, t) -> F(a, L, t)                 [vertex a unused]
  F(a, L-1, t)   -> F(a, L, t)                 [vertex a+L unused]
  x(a, a+L) -> F(a, L, 1);  x(a, a+L) and F(a+1, L-2, t-1) -> F(a, L, t)   [outer chord]
and for every a and L >= 2k - 1 the clause not(x(a, a+L) and F(a+1, L-2, k-1)) (for k = 1:
not x(a, a+L)). A cyclic NM_2k is a red chord {x_1, y_1} with k - 1 nested red chords strictly
inside the arc from x_1 to y_1 (STATEMENT.md), so:
  - a good colouring (no red NM_2k, no blue K_l) extends to a model by giving each F its
    intended meaning (every clause above is then true);
  - in any model, by induction on L, F(a, L, t) is true whenever A(a, L) really contains t
    nested red chords, so the forbidding clauses exclude every red NM_2k.
Hence the CNF is satisfiable iff a good colouring of K_n exists. Then one clause per l-subset
(some edge red), then (sb = "lex") the dihedral lex-leader clauses of search.py over the edge
variables only, with their auxiliary variables numbered after the F variables. They are sound
for the same reason as in RESULT.md: the lex-least colouring of an orbit is good and its F
values are its own DP values.

verify.py rebuilds this CNF with its own code (`dp_cnf_lines` there).
"""

from __future__ import annotations

import hashlib
import itertools
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from search import colouring_rows, edge_index, group_maps, lex_chain_positions, var  # noqa: E402


def f_index(n: int, k: int, start: int) -> dict[tuple[int, int, int], int]:
    """F(a, L, t) variable numbers, L ascending, then a, then t."""
    out = {}
    v = start
    for L in range(1, n):
        for a in range(n):
            for t in range(1, k):
                if 2 * t - 1 <= L:
                    out[(a, L, t)] = v
                    v += 1
    return out


def dp_clauses(n: int, k: int, idx, F):
    for L in range(1, n):
        for a in range(n):
            x = var(idx, a, (a + L) % n)
            for t in range(1, k):
                if (a, L, t) not in F:
                    continue
                h = F[(a, L, t)]
                b = (a + 1, L - 1, t) if a + 1 < n else (0, L - 1, t)
                if b in F:
                    yield [-F[b], h]
                if (a, L - 1, t) in F:
                    yield [-F[(a, L - 1, t)], h]
                if t == 1:
                    yield [-x, h]
                else:
                    inner = ((a + 1) % n, L - 2, t - 1)
                    if inner in F:
                        yield [-x, -F[inner], h]
    for L in range(2 * k - 1, n):
        for a in range(n):
            x = var(idx, a, (a + L) % n)
            if k == 1:
                yield [-x]
            else:
                yield [-x, -F[((a + 1) % n, L - 2, k - 1)]]


def lex_clauses(n: int, idx, first_aux: int):
    nxt = first_aux
    for g in group_maps(n):
        pairs = lex_chain_positions(n, idx, g)
        prev = None
        for i, (x, y) in enumerate(pairs):
            pre = [] if prev is None else [-prev]
            yield pre + [-x, y]
            if i == len(pairs) - 1:
                break
            e = nxt
            nxt += 1
            yield pre + [x, y, e]
            yield pre + [-x, -y, e]
            prev = e


def build(n: int, k: int, l: int, sb: str = "none"):
    idx = edge_index(n)
    E = len(idx)
    F = f_index(n, k, E + 1)
    yield from dp_clauses(n, k, idx, F)
    for s in itertools.combinations(range(n), l):
        yield [var(idx, a, b) for a, b in itertools.combinations(s, 2)]
    if sb == "lex":
        yield from lex_clauses(n, idx, E + len(F) + 1)
    elif sb != "none":
        raise ValueError(sb)


def nvars(n: int, k: int, sb: str = "none") -> int:
    idx = edge_index(n)
    tot = len(idx) + len(f_index(n, k, 1))
    if sb == "lex":
        tot += sum(len(lex_chain_positions(n, idx, g)) - 1 for g in group_maps(n))
    return tot


def rotation_extra(n: int, s: int):
    idx = edge_index(n)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = var(idx, i, j), var(idx, (i + s) % n, (j + s) % n)
            if a != b:
                yield [-a, b]
                yield [a, -b]


def solve_plain(n, k, l, out, sb="none", extra=(), assumptions=()):
    from pysat.solvers import Solver

    t0 = time.time()
    with Solver(name="cadical195") as s:
        m = 0
        for c in itertools.chain(build(n, k, l, sb), extra):
            s.add_clause(c)
            m += 1
        res = s.solve(assumptions=list(assumptions))
        model = s.get_model() if res else None
    print(f"n={n} k={k} K{l} sb={sb}: {'SAT' if res else 'UNSAT'} in {time.time() - t0:.1f}s"
          f" ({m} clauses)", flush=True)
    if res and out:
        rec = {"kind": "K", "k": k, "l": l, "n": n, "colouring": colouring_rows(n, model)}
        Path(out).write_text(json.dumps(rec, indent=1) + "\n")
    return res


def write_cnf(clauses, nv, path):
    h = hashlib.sha256()
    cl = list(clauses)
    with open(path, "wb") as fc:
        def put(b):
            fc.write(b)
            h.update(b)
        put(f"p cnf {nv} {len(cl)}\n".encode())
        for c in cl:
            put((" ".join(map(str, c)) + " 0\n").encode())
    return cl, h.hexdigest()


def solve_lrat(clauses, nv, proof_path, cnf_path):
    import pysolvers
    from pysat.solvers import Solver

    cl, digest = write_cnf(clauses, nv, cnf_path)
    solver = Solver(name="cadical195")
    backend = solver.solver
    pysolvers.cadical195_set(backend.cadical, "lrat", 1)
    pysolvers.cadical195_set(backend.cadical, "binary", 0)
    f = open(proof_path, "wb+")
    backend.prfile = f
    backend.prfp = pysolvers.cadical195_tracepr(backend.cadical, f)
    for c in cl:
        solver.add_clause(c)
    t = time.time()
    res = solver.solve()
    secs = time.time() - t
    model = solver.get_model() if res else None
    pysolvers.flushpr(backend.prfp)
    solver.delete()
    f.close()
    info = {"clauses": len(cl), "result": "SAT" if res else "UNSAT",
            "solver_seconds": round(secs), "cnf_sha256": digest,
            "lrat_sha256": hashlib.sha256(Path(proof_path).read_bytes()).hexdigest(),
            "lrat_bytes": Path(proof_path).stat().st_size}
    return info, model


def main(argv=None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if not a:
        print(__doc__)
        return 0
    mode, k, l, n = a[0], int(a[1]), int(a[2]), int(a[3])
    if mode == "sat":
        return 0 if solve_plain(n, k, l, a[4], a[5] if len(a) > 5 else "none") else 1
    if mode == "rot":
        s = int(a[4])
        return 0 if solve_plain(n, k, l, a[5], "none", list(rotation_extra(n, s))) else 1
    if mode == "unsat":
        sb = a[6] if len(a) > 6 else "none"
        info, model = solve_lrat(build(n, k, l, sb), nvars(n, k, sb), a[4], a[5])
        info = {"kind": "K", "k": k, "l": l, "n": n, "enc": "dp", "sb": sb, **info}
        if model:
            rec = {"kind": "K", "k": k, "l": l, "n": n, "colouring": colouring_rows(n, model)}
            Path(a[4] + ".sat.json").write_text(json.dumps(rec, indent=1) + "\n")
        print(json.dumps(info), flush=True)
        return 0 if info["result"] == "UNSAT" else 1
    raise SystemExit("unknown mode")


if __name__ == "__main__":
    raise SystemExit(main())
