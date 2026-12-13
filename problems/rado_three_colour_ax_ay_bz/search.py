"""Lower and upper bounds for R3(a, b), the three-colour Rado number of ax + ay = bz.

Run from the repo root:

    uv run python problems/rado_three_colour_ax_ay_bz/search.py lower 15 26 15 28 15 29
    uv run python problems/rado_three_colour_ax_ay_bz/search.py upper 15 26 --out DIR

`lower A B ...` builds, for each pair (a, b), the colouring of {1, ..., a^3 b - 1} described
below and records its parameters in lower_bounds.json (verify.py re-checks every solution).
`upper A B ... --out DIR` writes CNF(S) for the subset S below, solves it with CaDiCaL 1.9.5
(python-sat) with an LRAT proof, checks the proof with check_lrat.py and records the run in
subset_upper.json (or the file given with --record); the CNF and the proof stay in DIR.

Equation. With gcd(a, b) = 1, a*x + a*y = b*z forces z = a*t and x + y = b*t (t >= 1).
Solutions are triples, x, y, z not necessarily distinct.

Lower-bound colouring (n = a^3 b - 1, a odd, gcd(a, b) = 1). Let v(i) be the exponent of a
in i.
  - v(i) = 1: colour 2.
  - v(i) = 0: colour 0 if 2 (i mod ab) < ab, else colour 1.
  - v(i) >= 2: colour d(i / a^2), where i / a^2 <= ab - 1 and d is a 2-colouring of
    {1, ..., ab - 1} (colours 0, 1) with no monochromatic solution, found by SAT.
Why it works (the check is verify.py's, not this argument): in a solution, v(z) > min(v(x),
v(y)); if v(x) = v(y) = 0 and z is not colour 2 then ab | x + y, so x and y are mutually
negative mod ab and get different colours (x = y is impossible: 2x = 0 mod ab would make a | x);
if exactly one of x, y has v = 0 then v(z) = 1, colour 2; triples with every term of
v = 1 have v(z) >= 2; triples with all terms of v >= 2 are a^2 times a solution in {1, ..., ab - 1}.

Upper-bound subset. S(a, b) = { i <= a^3 b : a^2 | i, or b | i, or (a | i and i/a = 1 mod b) }.
CNF(S) holds the clauses of the full instance on {1, ..., a^3 b} that mention only integers
of S ("i has a colour" for i in S; "not all of x, y, z have colour c" for each solution inside
S and each c) plus the unit clause "a^3 b has colour 0" (colours are interchangeable). It is a
subset of the full CNF (plus a symmetry unit), so CNF(S) unsatisfiable means every 3-colouring
of {1, ..., a^3 b} has a monochromatic solution. S was found from refutation cores at small a
(sessions/2026-12-13-structure-and-subset-sat.md).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import time
from math import gcd
from pathlib import Path

HERE = Path(__file__).parent
LOWER = HERE / "lower_bounds.json"
UPPER = HERE / "subset_upper.json"


def conjectured(a: int, b: int) -> int:
    return a**3 * b


def admissible(a: int, b: int) -> bool:
    return a % 2 == 1 and 3 <= a < b <= 2 * a - 1 and gcd(a, b) == 1


def solutions(a: int, b: int, n: int, members: bytearray | None = None):
    """Every solution (x, y, z), x <= y, of a x + a y = b z inside {1, ..., n}
    (inside S if members is given: members[i] = 1 iff i in S)."""
    t = 1
    while a * t <= n:
        z, s = a * t, b * t
        if members is None or members[z]:
            for x in range(max(1, s - n), s // 2 + 1):
                y = s - x
                if members is None or (members[x] and members[y]):
                    yield x, y, z
        t += 1


def var(i: int, c: int) -> int:
    return 3 * (i - 1) + c + 1


# ------------------------------------------------------------------------- lower bound

def two_colouring(a: int, b: int, m: int) -> list[int] | None:
    """d[1..m] in {0, 1} with no monochromatic solution in {1, ..., m}, or None."""
    from pysat.solvers import Solver
    clauses = []
    for sol in solutions(a, b, m):
        mem = sorted(set(sol))
        clauses.append([-i for i in mem])
        clauses.append(list(mem))
    with Solver(name="cadical195", bootstrap_with=clauses) as s:
        s.add_clause([-1])  # d(1) = 0
        if not s.solve():
            return None
        model = s.get_model()
    return [0] + [1 if model[i - 1] > 0 else 0 for i in range(1, m + 1)]


def a_exponent(i: int, a: int) -> int:
    e = 0
    while i % a == 0:
        i //= a
        e += 1
    return e


def colouring(a: int, b: int, d: list[int]) -> list[int]:
    n = conjectured(a, b) - 1
    col = [-1] * (n + 1)
    for i in range(1, n + 1):
        e = a_exponent(i, a)
        if e == 1:
            col[i] = 2
        elif e == 0:
            col[i] = 0 if 2 * (i % (a * b)) < a * b else 1
        else:
            col[i] = d[i // (a * a)]
    return col


def monochromatic_count(a: int, b: int, col: list[int]) -> int:
    """Number of t with a monochromatic solution (x, b t - x, a t); bit-parallel."""
    n = len(col) - 1
    fwd, rev = [0, 0, 0], [0, 0, 0]
    for i in range(1, n + 1):
        fwd[col[i]] |= 1 << i
        rev[col[i]] |= 1 << (n + 1 - i)
    bad, t = 0, 1
    while a * t <= n:
        k, s = col[a * t], b * t
        sh = n + 1 - s
        r = rev[k] >> sh if sh >= 0 else rev[k] << -sh
        bad += (fwd[k] & r) != 0
        t += 1
    return bad


def lower(a: int, b: int) -> dict:
    assert admissible(a, b)
    d = two_colouring(a, b, a * b - 1)
    assert d is not None, "no 2-colouring of {1, ..., ab - 1}"
    col = colouring(a, b, d)
    assert monochromatic_count(a, b, col) == 0
    return {"a": a, "b": b, "n": conjectured(a, b) - 1, "d": "".join(map(str, d[1:]))}


# ------------------------------------------------------------------------- upper bound

def subset(a: int, b: int) -> list[int]:
    n = conjectured(a, b)
    return [i for i in range(1, n + 1)
            if i % (a * a) == 0 or i % b == 0 or (i % a == 0 and (i // a) % b == 1)]


def subset_clauses(a: int, b: int, s: list[int]):
    """Canonical order: colour clauses in increasing i; for t = 1, 2, ... and x increasing,
    the solutions (x, bt - x, at) inside S with x <= bt - x, colours 0, 1, 2 for each, over the
    distinct members in increasing order; finally the unit clause for a^3 b."""
    n = conjectured(a, b)
    members = bytearray(n + 1)
    for i in s:
        members[i] = 1
    for i in s:
        yield (var(i, 0), var(i, 1), var(i, 2))
    for sol in solutions(a, b, n, members):
        m = sorted(set(sol))
        for c in range(3):
            yield tuple(-var(i, c) for i in m)
    yield (var(n, 0),)


def write_cnf(clauses, nvars: int, count: int, path: Path) -> str:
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


def solve_with_lrat(cnf: Path, proof: Path) -> bool | None:
    """CaDiCaL 1.9.5 through python-sat, LRAT proof (text) written to `proof`.
    The solver gets exactly the clauses of the file, in its order."""
    import pysolvers
    from pysat.solvers import Solver
    solver = Solver(name="cadical195")
    backend = solver.solver
    pysolvers.cadical195_set(backend.cadical, "lrat", 1)
    pysolvers.cadical195_set(backend.cadical, "binary", 0)
    f = open(proof, "wb+")
    backend.prfile = f
    backend.prfp = pysolvers.cadical195_tracepr(backend.cadical, f)
    with open(cnf, encoding="ascii") as g:
        next(g)
        for line in g:
            solver.add_clause([int(v) for v in line.split()[:-1]])
    res = solver.solve()
    pysolvers.flushpr(backend.prfp)
    solver.delete()
    f.close()
    return res


def upper(a: int, b: int, out: Path, log=print) -> dict:
    assert admissible(a, b)
    n = conjectured(a, b)
    s = subset(a, b)
    count = sum(1 for _ in subset_clauses(a, b, s))
    out.mkdir(parents=True, exist_ok=True)
    cnf, proof = out / f"subset_{a}_{b}.cnf", out / f"subset_{a}_{b}.lrat"
    cnf_sha = write_cnf(subset_clauses(a, b, s), 3 * n, count, cnf)
    log(f"a={a} b={b}: |S| = {len(s)}, {count} clauses, sha256 {cnf_sha}")
    t0 = time.time()
    res = solve_with_lrat(cnf, proof)
    from importlib.metadata import version
    entry = {"a": a, "b": b, "n": n, "subset_size": len(s), "clauses": count,
             "result": {True: "SAT", False: "UNSAT"}.get(res, "unknown"),
             "solver": f"CaDiCaL 1.9.5 (python-sat {version('python-sat')})",
             "solver_seconds": round(time.time() - t0), "cnf_sha256": cnf_sha}
    if res is False:
        entry["lrat_sha256"] = sha256(proof)
        entry["lrat_bytes"] = proof.stat().st_size
        t0 = time.time()
        chk = subprocess.run([sys.executable, str(HERE / "check_lrat.py"), str(cnf), str(proof)],
                             capture_output=True, text=True, check=False)
        entry["lrat_checked"] = chk.returncode == 0
        entry["check_seconds"] = round(time.time() - t0)
        log((chk.stdout + chk.stderr).strip())
    log(json.dumps(entry))
    return entry


def record(path: Path, entry: dict, key) -> None:
    data = json.loads(path.read_text()) if path.exists() else {"runs": []}
    data["runs"] = sorted([r for r in data["runs"] if key(r) != key(entry)] + [entry], key=key)
    path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["lower", "upper"])
    p.add_argument("pairs", type=int, nargs="+", help="a b [a b ...]")
    p.add_argument("--out", type=Path)
    p.add_argument("--no-record", action="store_true")
    p.add_argument("--record", type=Path, help="record file (default lower_bounds.json or "
                   "subset_upper.json)")
    args = p.parse_args(argv)
    pairs = list(zip(args.pairs[::2], args.pairs[1::2]))
    key = lambda r: (r["a"], r["b"])  # noqa: E731
    for a, b in pairs:
        if args.mode == "lower":
            entry = lower(a, b)
            print(f"a={a} b={b}: colouring of 1..{entry['n']} has no monochromatic solution")
            if not args.no_record:
                record(args.record or LOWER, entry, key)
        else:
            entry = upper(a, b, args.out / f"a{a}_b{b}", log=lambda m: print(m, flush=True))
            if not args.no_record:
                record(args.record or UPPER, entry, key)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
