"""Write the CNF for row ROW on ordered K_N (search.build), solve it with CaDiCaL 1.9.5
(python-sat) writing a text LRAT proof, and print a JSON record for unsat.json.

    uv run python problems/ordered_ramsey_five_vertex/prove_unsat.py ROW N OUTDIR

Writes OUTDIR/G<ROW>_N<N>.cnf and OUTDIR/G<ROW>_N<N>.lrat. Check the proof afterwards with an
LRAT checker (RESULT.md lists the ones used: drat-trim's lrat-check, lrat_check.c,
check_lrat.py) and the CNF with verify_unsat.py.
"""

from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import search  # noqa: E402


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    import pysolvers
    from pysat.solvers import Solver

    args = sys.argv[1:] if argv is None else argv
    row, n, out = int(args[0]), int(args[1]), Path(args[2])
    out.mkdir(parents=True, exist_ok=True)
    nvars, clauses = search.build(n, row)
    cnf, proof = out / f"G{row}_N{n}.cnf", out / f"G{row}_N{n}.lrat"
    search.write_dimacs(nvars, clauses, cnf)
    solver = Solver(name="cadical195")
    backend = solver.solver
    pysolvers.cadical195_set(backend.cadical, "lrat", 1)
    pysolvers.cadical195_set(backend.cadical, "binary", 0)
    f = open(proof, "wb+")
    backend.prfile = f
    backend.prfp = pysolvers.cadical195_tracepr(backend.cadical, f)
    for c in clauses:
        solver.add_clause(c)
    t0 = time.time()
    res = solver.solve()
    pysolvers.flushpr(backend.prfp)
    solver.delete()
    f.close()
    rec = {"row": row, "n": n, "result": "SAT" if res else "UNSAT",
           "seconds": round(time.time() - t0, 1), "cnf_vars": nvars,
           "cnf_clauses": len(clauses), "cnf_sha256": sha256(cnf),
           "lrat_sha256": sha256(proof), "lrat_bytes": proof.stat().st_size}
    print(json.dumps(rec))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
