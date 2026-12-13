"""Upper bound R3(a) <= N(a) by SAT on a structured subset S of {1, ..., N(a)}.

Run from the repo root (python-sat's CaDiCaL 1.9.5 is the solver; no command-line tools):

    uv run python problems/rado_three_colour_b11/subset_sat.py 34 --out DIR

Why a subset is enough: let CNF(S) be the clauses of the full instance (sat_upper.py) that
mention only integers of S: "i has a colour" for i in S, and for every solution
a*x + 11*y = 11*z with x, y, z in S and every colour c, "not all of x, y, z have colour c",
plus the unit clause "1 has colour 0" (1 is in S). CNF(S) is a subset of the full CNF, so
if CNF(S) is unsatisfiable so is the full instance: every 3-colouring of {1, ..., N(a)} has
a monochromatic solution.

The subset used is S(a) = {1} with every x <= N(a) that is 1 (mod a) or 0 (mod 11)
(structured_subset). It was found from the refutation cores at a = 17 (RESULT.md). The script
writes CNF(S(a)), solves it from scratch with an LRAT proof (CaDiCaL's `lrat` option, set
through python-sat), and checks the proof with check_lrat.py. The CNF and the proof stay in
DIR; their SHA-256 sums and sizes go into subset_upper.json.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
B = 11


def conjectured_value(a: int) -> int:
    return a**3 + a**2 + (2 * B + 1) * a + 1


def var(i: int, c: int) -> int:
    return 3 * (i - 1) + c + 1


def solutions_in(a: int, s: list[int]):
    """Every (x, y, z) with a*x + 11*y = 11*z and x, y, z in s (gcd(a, 11) = 1 forces
    x = 11k, z = y + a*k)."""
    members = set(s)
    mx = max(s)
    for x in s:
        if x % B:
            continue
        step = a * (x // B)
        for y in s:
            z = y + step
            if z > mx:
                break
            if z in members:
                yield x, y, z


def subset_clauses(a: int, s: list[int]):
    """CNF(S): the clauses of the full instance that mention only integers of S.
    Order: colour clauses in increasing i, then solutions in the order of solutions_in,
    colours 0, 1, 2 for each, then the unit clause for 1."""
    s = sorted(set(s))
    assert s[0] == 1
    for i in s:
        yield (var(i, 0), var(i, 1), var(i, 2))
    for sol in solutions_in(a, s):
        members = sorted(set(sol))
        for c in range(3):
            yield tuple(-var(i, c) for i in members)
    yield (var(1, 0),)


def write_cnf(clauses, nvars: int, path: Path, count: int | None = None) -> str:
    """Write DIMACS; with count given, clauses may be a one-pass iterator."""
    if count is None:
        clauses = list(clauses)
        count = len(clauses)
    h = hashlib.sha256()
    with open(path, "w", encoding="ascii") as f:
        def put(line: str) -> None:
            f.write(line)
            h.update(line.encode())
        put(f"p cnf {nvars} {count}\n")
        for cl in clauses:
            put(" ".join(map(str, cl)) + " 0\n")
    return h.hexdigest()


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def structured_subset(a: int, r: int = 1) -> list[int]:
    """S(a) = {1} together with every x <= N(a) with x = r (mod a) or x = 0 (mod 11).
    With r = 1 this class holds N(a) itself, since N(a) = 1 (mod a)."""
    n = conjectured_value(a)
    return [x for x in range(1, n + 1) if x == 1 or x % a == r or x % B == 0]


# ---------------------------------------------------------------- prove (certificate)

def solve_with_lrat(cnf_clauses, nvars, cnf_path: Path, proof_path: Path,
                    solver_name: str = "cadical195",
                    options: dict[str, int] | None = None) -> bool | None:
    """options: extra CaDiCaL options (name -> int), set before the proof tracer."""
    import pysolvers
    from pysat.solvers import Solver
    solver = Solver(name=solver_name)
    backend = solver.solver
    setter = getattr(pysolvers, f"{solver_name}_set")
    setter(backend.cadical, "lrat", 1)
    setter(backend.cadical, "binary", 0)
    for name, value in (options or {}).items():
        setter(backend.cadical, name, value)
    f = open(proof_path, "wb+")
    backend.prfile = f
    backend.prfp = getattr(pysolvers, f"{solver_name}_tracepr")(backend.cadical, f)
    for cl in cnf_clauses:
        solver.add_clause(list(cl))
    res = solver.solve()
    pysolvers.flushpr(backend.prfp)
    solver.delete()
    return res


def solver_label(solver_name: str) -> str:
    from importlib.metadata import version
    cadical = {"cadical153": "1.5.3", "cadical195": "1.9.5", "cadical300": "3.0.0"}
    return f"CaDiCaL {cadical.get(solver_name, solver_name)} (python-sat {version('python-sat')})"


def prove(a: int, subset: list[int], out: Path, solver_name: str = "cadical195",
          log=print, gen: Path | None = None, checker2: Path | None = None,
          residue: int = 1, options: dict[str, int] | None = None) -> dict:
    """With gen (a gen_subset binary built from gen_subset.c), the CNF is written by the C
    generator instead of Python (same bytes, far less memory; only for the structured subset
    with this residue). With checker2 (an lrat_check binary built from lrat_check.c) the proof
    is also checked by the second checker; its verdict goes into the returned entry under
    "lrat_check_c" (not into subset_upper.json, whose fields verify_subset.py fixes)."""
    n = conjectured_value(a)
    s = sorted(set(subset))
    assert s[0] == 1 and s[-1] <= n
    out.mkdir(parents=True, exist_ok=True)
    cnf, proof = out / f"subset_a{a}.cnf", out / f"subset_a{a}.lrat"
    if gen is None:
        count = sum(1 for _ in subset_clauses(a, s))
        cnf_sha = write_cnf(subset_clauses(a, s), 3 * s[-1], cnf, count)
    else:
        assert s == structured_subset(a, residue)
        done = subprocess.run([str(gen), str(a), str(cnf), str(residue)], capture_output=True,
                              text=True, check=True)
        size, count = map(int, done.stdout.split())
        assert size == len(s)
        cnf_sha = sha256(cnf)
    log(f"CNF(S): {len(s)} integers, {count} clauses, sha256 {cnf_sha}")

    def read_back():  # the solver gets exactly the clauses of the file, in its order
        with open(cnf, encoding="ascii") as f:
            next(f)
            for line in f:
                yield [int(v) for v in line.split()[:-1]]

    t0 = time.time()
    res = solve_with_lrat(read_back(), 3 * s[-1], cnf, proof, solver_name, options)
    seconds = round(time.time() - t0)
    entry = {"a": a, "n": n, "subset_size": len(s), "clauses": count,
             "result": {True: "SAT", False: "UNSAT"}.get(res, "unknown"),
             "solver": solver_label(solver_name) + "".join(
                 f" {k}={v}" for k, v in sorted((options or {}).items())),
             "solver_seconds": seconds,
             "cnf_sha256": cnf_sha}
    if res is False:
        entry["lrat_sha256"] = sha256(proof)
        entry["lrat_bytes"] = proof.stat().st_size
        t0 = time.time()
        chk = subprocess.run([sys.executable, str(HERE / "check_lrat.py"), str(cnf), str(proof)],
                             capture_output=True, text=True, check=False)
        entry["lrat_checked"] = chk.returncode == 0
        entry["check_seconds"] = round(time.time() - t0)
        log(chk.stdout.strip() or chk.stderr.strip())
        if checker2 is not None:
            t0 = time.time()
            chk = subprocess.run([str(checker2), str(cnf), str(proof)], capture_output=True,
                                 text=True, check=False)
            entry["lrat_check_c"] = chk.returncode == 0
            entry["check_c_seconds"] = round(time.time() - t0)
            log(chk.stdout.strip() or chk.stderr.strip())
    log(json.dumps(entry))
    return entry


RECORD = HERE / "subset_upper.json"


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("a", type=int, nargs="+")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--residue", type=int, default=1)
    p.add_argument("--solver", default="cadical195")
    p.add_argument("--no-record", action="store_true")
    p.add_argument("--gen", type=Path, help="gen_subset binary (gen_subset.c) for the CNF")
    p.add_argument("--checker2", type=Path, help="lrat_check binary (lrat_check.c)")
    p.add_argument("--second-record", type=Path,
                   help="JSON file for the second checker's verdicts (lrat_second_check.json)")
    p.add_argument("--option", action="append", default=[],
                   help="extra CaDiCaL option name=int (recorded in the solver field)")
    p.add_argument("--discard", action="store_true",
                   help="delete the CNF and proof after checking (to save disk)")
    args = p.parse_args(argv)
    log = lambda m: print(m, flush=True)  # noqa: E731
    for a in args.a:
        entry = prove(a, structured_subset(a, args.residue), args.out / f"a{a}", args.solver,
                      log=log, gen=args.gen, checker2=args.checker2, residue=args.residue,
                      options={k: int(v) for k, v in (o.split("=") for o in args.option)})
        entry = {"a": a, "n": entry.pop("n"), "residue": args.residue} | entry
        if args.second_record is not None and "lrat_check_c" in entry:
            sec = (json.loads(args.second_record.read_text()) if args.second_record.exists()
                   else {"b": B, "runs": []})
            keep = ("a", "residue", "clauses", "solver", "cnf_sha256", "lrat_sha256", "lrat_bytes",
                    "lrat_checked", "check_seconds", "lrat_check_c", "check_c_seconds")
            row = {k: entry[k] for k in keep if k in entry}
            sec["runs"] = sorted([r for r in sec["runs"] if r["a"] != a] + [row],
                                 key=lambda r: r["a"])
            args.second_record.write_text(json.dumps(sec, indent=1) + "\n", encoding="utf-8")
        if args.discard:
            for f in (args.out / f"a{a}").glob(f"subset_a{a}.*"):
                f.unlink()
        entry.pop("lrat_check_c", None)
        entry.pop("check_c_seconds", None)
        if args.no_record:
            continue
        record = json.loads(RECORD.read_text()) if RECORD.exists() else {"b": B, "runs": []}
        record["runs"] = sorted([r for r in record["runs"] if r["a"] != a] + [entry],
                                key=lambda r: r["a"])
        RECORD.write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
