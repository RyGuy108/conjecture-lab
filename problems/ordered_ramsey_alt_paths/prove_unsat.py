"""Write the dp CNF for (K_a, P_b^alt) on ordered K_N, solve it with CaDiCaL 1.9.5 (python-sat)
producing a text LRAT proof, and print a JSON record (sha256 of CNF and proof, sizes, time).

    python problems/ordered_ramsey_alt_paths/prove_unsat.py A B N OUTDIR

The CNF is search.build(N, A, B, "dp") written in DIMACS by search.write_dimacs; clause i of
the file has LRAT id i. Check the proof afterwards with check_lrat.py or lrat_check.c (both
copied from this repo's branches; see RESULT.md), and the CNF with verify_unsat.py.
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


def solve_with_lrat(clauses, cnf_path: Path, proof_path: Path, name: str = "cadical195"):
    import pysolvers
    from pysat.solvers import Solver

    solver = Solver(name=name)
    backend = solver.solver
    setter = getattr(pysolvers, f"{name}_set")
    setter(backend.cadical, "lrat", 1)
    setter(backend.cadical, "binary", 0)
    f = open(proof_path, "wb+")
    backend.prfile = f
    backend.prfp = getattr(pysolvers, f"{name}_tracepr")(backend.cadical, f)
    for cl in clauses:
        solver.add_clause(list(cl))
    res = solver.solve()
    pysolvers.flushpr(backend.prfp)
    solver.delete()
    f.close()
    return res


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    a, b, n = (int(v) for v in args[:3])
    out = Path(args[3])
    out.mkdir(parents=True, exist_ok=True)
    f = search.build(n, a, b, "dp")
    cnf = out / f"K{a}_P{b}_N{n}_dp.cnf"
    proof = out / f"K{a}_P{b}_N{n}_dp.lrat"
    search.write_dimacs(f, cnf)
    t = time.time()
    res = solve_with_lrat(f.clauses, cnf, proof)
    dt = time.time() - t
    from importlib.metadata import version

    rec = {
        "a": a, "b": b, "n": n, "encoding": "dp",
        "result": "SAT" if res else "UNSAT",
        "solver": f"CaDiCaL 1.9.5 (python-sat {version('python-sat')}), lrat=1 binary=0",
        "seconds": int(dt),
        "cnf_vars": f.nv, "cnf_clauses": len(f.clauses),
        "cnf_sha256": sha256(cnf), "lrat_sha256": sha256(proof),
        "lrat_bytes": proof.stat().st_size,
    }
    print(json.dumps(rec), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
