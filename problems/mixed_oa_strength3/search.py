"""Search for strength-3 mixed orthogonal arrays OA(g * 2^m; g * 2^a; 3) built from g blocks of
regular 2^m-run two-level designs.

Run from the repo root:
    uv run python problems/mixed_oa_strength3/search.py record          # rebuild result.json from blocks.json
    uv run --with python-sat python problems/mixed_oa_strength3/search.py sat G M A   # new SAT search
    uv run --with python-sat python problems/mixed_oa_strength3/search.py sat G M A --fix V1,...,VA
        # same, with block 0's column vectors fixed to V1..VA in increasing order

Structure. Give the g-level factor value b to the rows of block b. Block b is the regular
design whose rows are the 2^m vectors u of F_2^m and whose two-level column c is
<u, v_bc> + e_bc (mod 2), for a nonzero v_bc in F_2^m and a sign bit e_bc; the v_bc of one
block are distinct. In +-1 form column c is s_bc * (-1)^<u, v_bc>.
  * Each block is then a strength-2 array (distinct nonzero v's), which gives every
    condition that involves the g-level factor.
  * For three two-level columns i, j, k the block sum of the +-1 product is
    +-2^m if v_bi + v_bj + v_bk = 0 (sign s_bi s_bj s_bk) and 0 otherwise, so the two-level
    part has strength 3 iff, for every triple, the signed "line" occurrences over the g
    blocks cancel.
SAT encodes exactly this (v's as m bits, signs as bits, a cardinality constraint per
triple), with symmetry breaking: block 0 has all signs + and its first min(m, a) columns are
the unit vectors (WLOG by a global column permutation and a GL(m, 2) change of basis of
block 0, since block 0's columns span F_2^m once a >= 2^(m-1): a hyperplane holds only 2^(m-1) - 1 nonzero vectors).
With --fix, block 0's point set is fixed instead (columns in increasing order; any order is
WLOG by a column permutation). Up to GL(m, 2) the point set of block 0 can be taken to be the
complement of one representative per orbit, which splits a search into a few cases: for
m = 4, a = 11 the complement is a 4-set of PG(3, 2) of one of three types, {1,2,3,4} (contains
a line), {1,2,4,7} (coplanar, no line) and {1,2,4,8} (a basis).
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
BLOCKS = HERE / "blocks.json"
RESULT = HERE / "result.json"


def expand(g: int, m: int, blocks: list[list[list[int]]]) -> list[list[int]]:
    """Rows [b, x_1, ..., x_a] of the array given by the blocks ([v, sign] per column)."""
    rows = []
    for b in range(g):
        for u in range(1 << m):
            row = [b]
            for v, s in blocks[b]:
                bit = bin(u & v).count("1") & 1
                row.append(bit ^ (1 if s < 0 else 0))
            rows.append(row)
    return rows


def record() -> dict:
    out = []
    for e in json.loads(BLOCKS.read_text())["entries"]:
        g, m, a = e["g"], e["m"], len(e["blocks"][0])
        entry = {
            "N": g << m,
            "levels": [g] + [2] * a,
            "best_known": e["best_known"],
            "source": e["source"],
            "array": expand(g, m, e["blocks"]),
        }
        if e.get("reproduction"):
            entry["reproduction"] = True
        out.append(entry)
    return {"arrays": out}


def sat(g: int, m: int, a: int, fix: list[int] | None = None) -> list[list[list[int]]] | None:
    from pysat.card import CardEnc, EncType
    from pysat.formula import CNF, IDPool
    from pysat.solvers import Solver

    pool, cnf, seen = IDPool(), CNF(), set()

    def x(u: int, v: int) -> int:
        z = pool.id(("x", min(u, v), max(u, v)))
        if z not in seen:
            seen.add(z)
            cnf.extend([[-z, u, v], [-z, -u, -v], [z, -u, v], [z, u, -v]])
        return z

    Z = [[[pool.id(("z", b, c, t)) for t in range(m)] for c in range(a)] for b in range(g)]
    S = [[pool.id(("s", b, c)) for c in range(a)] for b in range(g)]
    for b in range(g):
        for c in range(a):
            cnf.append(Z[b][c])
        for c, d in itertools.combinations(range(a), 2):
            cnf.append([x(Z[b][c][t], Z[b][d][t]) for t in range(m)])
    for i, j, k in itertools.combinations(range(a), 3):
        lits = []
        for b in range(g):
            e = [x(x(Z[b][i][t], Z[b][j][t]), Z[b][k][t]) for t in range(m)]
            ln = pool.id(("L", b, i, j, k))
            cnf.append([ln] + e)
            cnf.extend([[-ln, -q] for q in e])
            sg = x(x(S[b][i], S[b][j]), S[b][k])
            pos, neg = pool.id(("pos", b, i, j, k)), pool.id(("neg", b, i, j, k))
            cnf.extend([[-pos, ln], [-pos, -sg], [pos, -ln, sg]])
            cnf.extend([[-neg, ln], [-neg, sg], [neg, -ln, -sg]])
            lits += [pos, -neg]
        cnf.extend(CardEnc.equals(lits=lits, bound=g, vpool=pool, encoding=EncType.kmtotalizer).clauses)
    for c in range(a):
        cnf.append([-S[0][c]])
    if fix is not None:
        assert len(fix) == a and len(set(fix)) == a and all(0 < v < 1 << m for v in fix)
        for c, v in enumerate(fix):
            for t in range(m):
                cnf.append([Z[0][c][t]] if v >> t & 1 else [-Z[0][c][t]])
    else:
        for c in range(min(m, a)):
            for t in range(m):
                cnf.append([Z[0][c][t]] if t == c else [-Z[0][c][t]])
    with Solver(name="cadical195", bootstrap_with=cnf.clauses) as s:
        if not s.solve():
            return None
        M = {lit for lit in s.get_model() if lit > 0}
    return [
        [[sum(1 << t for t in range(m) if Z[b][c][t] in M), -1 if S[b][c] in M else 1] for c in range(a)]
        for b in range(g)
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["record"]:
        RESULT.write_text(json.dumps(record(), separators=(",", ":")) + "\n")
        print(f"wrote {RESULT}")
        return 0
    if args[:1] == ["sat"] and len(args) in (4, 6) and (len(args) == 4 or args[4] == "--fix"):
        g, m, a = map(int, args[1:4])
        fix = [int(v) for v in args[5].split(",")] if len(args) == 6 else None
        blocks = sat(g, m, a, fix)
        print(json.dumps(blocks) if blocks else "UNSAT (no array from regular blocks)")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
