"""SAT search for small cyclic Ramsey numbers R_cyc(NM_2k, K_l) and R_cyc(NM_2k, MP_l).

Run from the repo root with the tools venv (python-sat):

    python problems/cyclic_ramsey_nested_matching/search.py sat K 5 4 19 out.json
        find a colouring of K_19^cyc with no red NM_10 and no blue K_4; write it to out.json
    python problems/cyclic_ramsey_nested_matching/search.py circ K 5 4 20
        try every circulant colouring (colour depends only on cyclic distance)
    python problems/cyclic_ramsey_nested_matching/search.py unsat K 3 3 9 proof.lrat f.cnf [sb]
        write the CNF (plus the symmetry-breaking clauses `sb`, see below) and run CaDiCaL
        1.9.5 (python-sat) with an LRAT proof (lrat=1, binary=0)
    python problems/cyclic_ramsey_nested_matching/search.py lower
        write lower_bounds.json: one colouring for each lower bound in claims.toml, taken from
        result.json or, for the cells it settles by its construction, built by residues

Encoding. Vertices 0..N-1 on a circle; variable var(i, j) (i < j) is true iff edge ij is red.
Red NM_2k: for each 2k-subset s_0 < ... < s_{2k-1} and each r in 0..k-1, the matching pairing
s_{(r+i) mod 2k} with s_{(r-1-i) mod 2k} (i = 0..k-1) is the nested matching of the rotation
starting at s_r; rotations r and r + k give the same matching, so these k matchings are all the
cyclic nested matchings on the subset. One clause says not all its edges are red.
Blue K_l: for each l-subset, one clause says some edge is red.
Blue MP_l: for each l-subset and each rotation r, the path s_r, s_{r+1}, ..., s_{r+l-1}
(indices mod l); one clause says some edge is red.

Symmetry breaking: see `symmetry_clauses` and RESULT.md for why each option is sound.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import sys
import time
from pathlib import Path


def edge_index(n: int) -> dict[tuple[int, int], int]:
    idx = {}
    v = 1
    for i in range(n):
        for j in range(i + 1, n):
            idx[(i, j)] = v
            v += 1
    return idx


def var(idx, a, b):
    return idx[(a, b)] if a < b else idx[(b, a)]


def nm_clauses(n: int, k: int, idx):
    for s in itertools.combinations(range(n), 2 * k):
        for r in range(k):
            yield [-var(idx, s[(r + i) % (2 * k)], s[(r - 1 - i) % (2 * k)]) for i in range(k)]


def target_clauses(n: int, kind: str, l: int, idx):
    for s in itertools.combinations(range(n), l):
        if kind == "K":
            yield [var(idx, a, b) for a, b in itertools.combinations(s, 2)]
        else:  # cyclic monotone path, every rotation
            for r in range(l):
                yield [var(idx, s[(r + j) % l], s[(r + j + 1) % l]) for j in range(l - 1)]


def group_maps(n: int):
    """The 2n - 1 non-identity symmetries of the n-gon: rotations, then reflections."""
    for t in range(1, n):
        yield [(v + t) % n for v in range(n)]
    for t in range(n):
        yield [(t - v) % n for v in range(n)]


def lex_chain_positions(n: int, idx, g):
    """Edge pairs (x_e, x_{g(e)}) in edge order, skipping edges that g fixes."""
    out = []
    for (a, b), v in sorted(idx.items(), key=lambda kv: kv[1]):
        w = var(idx, g[a], g[b])
        if w != v:
            out.append((v, w))
    return out


def extra_vars(n: int, sb: str) -> int:
    if sb == "none":
        return 0
    idx = edge_index(n)
    return sum(len(lex_chain_positions(n, idx, g)) - 1 for g in group_maps(n))


def symmetry_clauses(n: int, kind: str, l: int, idx, sb: str):
    """Lex-leader clauses x <=_lex x o g for every non-identity symmetry g (sb == "lex").

    Order: edges by variable number, blue (false) < red (true). For each g, pairs
    (x_i, y_i) = (x_e, x_{g(e)}) over the edges e not fixed by g; aux e_i (i >= 1) is forced
    true when the first i pairs are equal: clauses
      e_{i-1} -> (not x_i or y_i)           [x_i <= y_i while the prefix is equal]
      e_{i-1} and x_i = y_i -> e_i          [two clauses]
    with e_0 = true. The lexicographically least colouring in an orbit satisfies all of them
    (set e_i = "first i pairs equal"), so the clauses keep the formula satisfiable whenever it
    was (RESULT.md, "Symmetry breaking").
    """
    if sb == "none":
        return
    if sb != "lex":
        raise ValueError(sb)
    nxt = n * (n - 1) // 2 + 1
    for g in group_maps(n):
        pairs = lex_chain_positions(n, idx, g)
        prev = None  # None means e_0 = true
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


def build(n: int, k: int, kind: str, l: int, sb: str = "none"):
    """All clauses, as a generator (the large instances do not fit in memory as lists)."""
    idx = edge_index(n)
    yield from nm_clauses(n, k, idx)
    yield from target_clauses(n, kind, l, idx)
    yield from symmetry_clauses(n, kind, l, idx, sb)


def nvars(n: int, sb: str = "none") -> int:
    return n * (n - 1) // 2 + extra_vars(n, sb)


def colouring_rows(n: int, model) -> list[str]:
    idx = edge_index(n)
    pos = set(x for x in model if x > 0)
    return ["".join("-" if i == j else ("R" if var(idx, i, j) in pos else "B") for j in range(n))
            for i in range(n)]


def solve_sat(n, k, kind, l, out, extra=()):
    from pysat.solvers import Solver

    t = time.time()
    m = 0
    with Solver(name="cadical195") as s:
        for c in itertools.chain(build(n, k, kind, l), extra):
            s.add_clause(c)
            m += 1
        t1 = time.time()
        res = s.solve()
        model = s.get_model() if res else None
    print(f"N={n} k={k} {kind}{l}: {'SAT' if res else 'UNSAT'} in {time.time() - t1:.1f}s "
          f"(+{t1 - t:.0f}s to build; {m} clauses)", flush=True)
    if res:
        rec = {"kind": kind, "k": k, "l": l, "n": n, "colouring": colouring_rows(n, model)}
        Path(out).write_text(json.dumps(rec, indent=1) + "\n")
    return res


def circulant_extra(n):
    """Clauses forcing a circulant colouring: edge colour depends only on cyclic distance."""
    idx = edge_index(n)
    ex = []
    for i in range(n):
        for j in range(i + 1, n):
            d = min(j - i, n - (j - i))
            if d != j - i or i > 0:
                a = var(idx, 0, d)
                b = var(idx, i, j)
                ex += [[-a, b], [a, -b]]
    return ex


def solve_unsat(n, k, kind, l, proof_path, cnf_path, sb="none"):
    import pysolvers
    from pysat.solvers import Solver

    # write the CNF first (header needs the count), then add the same clauses in the same order
    h = hashlib.sha256()
    m = sum(1 for _ in build(n, k, kind, l, sb))
    with open(cnf_path, "wb") as fc:
        def put(b):
            fc.write(b)
            h.update(b)
        put(f"p cnf {nvars(n, sb)} {m}\n".encode())
        for c in build(n, k, kind, l, sb):
            put((" ".join(map(str, c)) + " 0\n").encode())
    solver = Solver(name="cadical195")
    backend = solver.solver
    pysolvers.cadical195_set(backend.cadical, "lrat", 1)
    pysolvers.cadical195_set(backend.cadical, "binary", 0)
    f = open(proof_path, "wb+")
    backend.prfile = f
    backend.prfp = pysolvers.cadical195_tracepr(backend.cadical, f)
    for c in build(n, k, kind, l, sb):
        solver.add_clause(c)
    t = time.time()
    res = solver.solve()
    secs = time.time() - t
    if res:
        rec = {"kind": kind, "k": k, "l": l, "n": n,
               "colouring": colouring_rows(n, solver.get_model())}
        Path(str(proof_path) + ".sat.json").write_text(json.dumps(rec, indent=1) + "\n")
    pysolvers.flushpr(backend.prfp)
    solver.delete()
    f.close()
    info = {"kind": kind, "k": k, "l": l, "n": n, "sb": sb, "clauses": m,
            "result": "SAT" if res else "UNSAT", "solver_seconds": round(secs),
            "cnf_sha256": h.hexdigest(),
            "lrat_sha256": hashlib.sha256(Path(proof_path).read_bytes()).hexdigest(),
            "lrat_bytes": Path(proof_path).stat().st_size}
    print(json.dumps(info), flush=True)
    return info


# the cells (kind, k, l) of claims.toml
CLAIMED = [("K", 5, 4), ("K", 4, 6), ("K", 3, 8), ("K", 6, 4), ("K", 5, 5), ("K", 7, 4), ("K", 7, 3),
           ("K", 8, 3), ("K", 9, 3), ("K", 10, 3), ("MP", 6, 5), ("MP", 8, 4)]


def residue_rows(k, l):
    """K_(kl-1)^cyc: red iff the clockwise difference is 0 or -1 mod l (RESULT.md)."""
    n = k * l - 1
    return ["".join("-" if i == j else "R" if (j - i) % n % l in (0, l - 1) else "B" for j in range(n))
            for i in range(n)]


def lower_bounds_text() -> str:
    data = json.loads(Path(__file__).with_name("result.json").read_text(encoding="utf-8"))
    stored = {(c["kind"], c["k"], c["l"], c["n"]): c["colouring"] for c in data["colourings"]}
    bound = {(e["kind"], e["k"], e["l"]): e["at_least"] for e in data["entries"]}
    entries, colourings = [], []
    for kind, k, l in CLAIMED:
        n = bound[kind, k, l] - 1
        rows = stored.get((kind, k, l, n)) or (residue_rows(k, l) if kind == "K" else None)
        entries.append({"kind": kind, "k": k, "l": l, "at_least": n + 1, "at_most": None})
        colourings.append({"kind": kind, "k": k, "l": l, "n": n, "colouring": rows})
    text = "R_cyc(NM_2k, K_l) or R_cyc(NM_2k, MP_l) >= n + 1: one good colouring of K_n^cyc each"
    return json.dumps({"definition": text, "entries": entries, "colourings": colourings, "unsat": []}, indent=1) + "\n"


def main(argv=None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if not a:
        print(__doc__)
        return 0
    if a == ["lower"]:
        Path(__file__).with_name("lower_bounds.json").write_text(lower_bounds_text(), encoding="utf-8")
        return 0
    mode, kind, k, l, n = a[0], a[1], int(a[2]), int(a[3]), int(a[4])
    if mode == "sat":
        return 0 if solve_sat(n, k, kind, l, a[5]) else 1
    if mode == "circ":
        return 0 if solve_sat(n, k, kind, l, a[5], circulant_extra(n)) else 1
    if mode == "unsat":
        sb = a[7] if len(a) > 7 else "none"
        return 0 if solve_unsat(n, k, kind, l, a[5], a[6], sb)["result"] == "UNSAT" else 1
    raise SystemExit("unknown mode")


if __name__ == "__main__":
    raise SystemExit(main())
