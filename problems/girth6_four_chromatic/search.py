"""Search for a small 4-chromatic graph of girth at least 6 (search side; nothing here is trusted).

Run from the repo root (python-sat is needed for `sample` and `prove`; the lab used
/home/claude/tools-venv/bin/python, which has it):

    python problems/girth6_four_chromatic/search.py sample S R CAP SAMPLES SEED [NODES] [MINCAP]
    python problems/girth6_four_chromatic/search.py prove CANDIDATES.jsonl INDEX OUT.json S
    python problems/girth6_four_chromatic/search.py tally LOG [LOG ...] > search_log.json

`sample` compiles sampler.c (gcc -O2) and samples maximal girth->=6 graphs on n = R*S vertices
with the semiregular cyclic automorphism (i, x) -> (i, x + 1 mod S) (R orbits of size S),
per-vertex degree cap drawn from [MINCAP, CAP]. Graphs that DSATUR backtracking does not
3-colour within NODES nodes go to CaDiCaL (sat_filter.py); unsatisfiable ones are appended to
candidates.jsonl. One sample = one random maximal edge-orbit set (see sampler.c).

`tally` sums the STAT and "done" lines of campaign logs per configuration (sampled graphs,
graphs DSATUR did not colour within the node budget, how many CaDiCaL found satisfiable or
unsatisfiable, and the edge-count histogram).

`prove` re-solves candidate INDEX of CANDIDATES.jsonl from scratch with CaDiCaL 1.9.5 writing a
text LRAT proof of non-3-colourability of the canonical CNF (the one verify.py rebuilds), and
writes a record OUT.json plus the gzipped proof next to it. verify.py then re-checks girth,
the automorphism and the proof with its own code.

Canonical CNF (verify.py rebuilds it the same way): variable 3v + c + 1 means "vertex v has
colour c". Clauses, in order: for v = 0..n-1 the clause (v has colour 0, 1 or 2); for each edge
u < v in the sorted edge list and c = 0, 1, 2 the clause (not both u and v have colour c);
then the unit clause (vertex 0 has colour 0).
"""

from __future__ import annotations

import gzip
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build_sampler() -> Path:
    exe = Path(tempfile.gettempdir()) / "girth6_sampler"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "sampler.c")], check=True)
    return exe


def canonical_cnf(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    cls = [[3 * v + 1, 3 * v + 2, 3 * v + 3] for v in range(n)]
    for u, v in sorted((min(a, b), max(a, b)) for a, b in edges):
        for c in range(3):
            cls.append([-(3 * u + c + 1), -(3 * v + c + 1)])
    cls.append([1])
    return cls


def solve_with_lrat(cnf: list[list[int]], proof_path: Path) -> bool:
    import pysolvers
    from pysat.solvers import Solver

    solver = Solver(name="cadical195")
    backend = solver.solver
    pysolvers.cadical195_set(backend.cadical, "lrat", 1)
    pysolvers.cadical195_set(backend.cadical, "binary", 0)
    f = open(proof_path, "wb+")
    backend.prfile = f
    backend.prfp = pysolvers.cadical195_tracepr(backend.cadical, f)
    for cl in cnf:
        solver.add_clause(cl)
    res = solver.solve()
    pysolvers.flushpr(backend.prfp)
    solver.delete()
    f.close()
    return bool(res)


def prove(cands: Path, index: int, out: Path, s: int) -> int:
    rec = [json.loads(line) for line in cands.read_text().splitlines() if line.strip()][index]
    n = rec["n"]
    edges = sorted((min(a, b), max(a, b)) for a, b in rec["edges"])
    cnf = canonical_cnf(n, edges)
    with tempfile.TemporaryDirectory() as td:
        proof = Path(td) / "proof.lrat"
        if solve_with_lrat(cnf, proof):
            print("satisfiable: not a witness")
            return 1
        raw = proof.read_bytes()
    gz_name = out.name.removesuffix(".json") + ".lrat.gz"
    (out.parent / gz_name).write_bytes(gzip.compress(raw, compresslevel=9, mtime=0))
    from importlib.metadata import version

    record = {
        "n": n,
        "orbit_size": s,
        "edges": [list(e) for e in edges],
        "lrat": gz_name,
        "lrat_sha256": hashlib.sha256(raw).hexdigest(),
        "solver": f"CaDiCaL 1.9.5 (python-sat {version('python-sat')}), options lrat=1 binary=0",
    }
    out.write_text(json.dumps(record, separators=(",", ":")) + "\n")
    print(f"wrote {out} and {gz_name}: n={n} m={len(edges)} proof {len(raw)} bytes")
    return 0


def tally(logs: list[str]) -> dict:
    import re

    out: dict[str, dict] = {}
    for log in logs:
        key = None
        for line in Path(log).read_text().splitlines():
            if line.startswith("STAT"):
                kv = dict(re.findall(r"(\w+)=([^ ]+)", line.split(" edges:")[0]))
                key = (f"f={kv.get('f', '0')} fcap={kv.get('fcap', '0')} s={kv['s']} r={kv['r']} "
                       f"n={kv['n']} cap={kv['cap']}")
                d = out.setdefault(key, {"samples": 0, "dsatur_limit": 0, "sat": 0, "unsat": 0,
                                         "edges": {}})
                d["samples"] += int(kv["samples"])
                d["dsatur_limit"] += int(kv["hard_limit"])
                for tok in line.split(" edges:")[1].split():
                    e, c = tok.split(":")
                    d["edges"][e] = d["edges"].get(e, 0) + int(c)
            elif line.startswith("done") and key is not None:
                kv = dict(re.findall(r"(\w+)=(\d+)", line))
                out[key]["sat"] += int(kv["sat"])
                out[key]["unsat"] += int(kv["unsat"])
                key = None
    return out


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "sample":
        s, r, cap, samples, seed = argv[1:6]
        nodes = argv[6] if len(argv) > 6 else "20000"
        mincap = argv[7] if len(argv) > 7 else cap
        exe = build_sampler()
        p = subprocess.Popen([str(exe), s, r, cap, samples, seed, nodes, mincap],
                             stdout=subprocess.PIPE)
        q = subprocess.run([sys.executable, str(HERE / "sat_filter.py"),
                            str(HERE / "candidates.jsonl")], stdin=p.stdout)
        p.wait()
        return q.returncode or p.returncode
    if argv[0] == "tally":
        print(json.dumps(tally(argv[1:]), indent=1, sort_keys=True))
        return 0
    if argv[0] == "prove":
        return prove(Path(argv[1]), int(argv[2]), Path(argv[3]), int(argv[4]))
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
