"""SAT search for m-bipartite Ramsey numbers BR_m(K_{s,s}, K_{t,t}).

Run from the repo root:

    python3 problems/m_bipartite_ramsey/search.py cnf  M N S T OUT.cnf
    python3 problems/m_bipartite_ramsey/search.py sat  M N S T [SECONDS]
    python3 problems/m_bipartite_ramsey/search.py unsat M N S T OUTDIR [SECONDS]
    python3 problems/m_bipartite_ramsey/search.py threshold M S T LO HI [SECONDS]

Any command takes --enc XY (default dd): X and Y are d (direct) or c (counting) for the red
K_{S,S} and the blue K_{T,T} constraints; see build().

`sat` solves the CNF for K_{M,N} with CaDiCaL and, when it is satisfiable, prints a JSON
witness record (an M x N 0/1 matrix, 1 = red) for witnesses.json. `unsat` writes
OUTDIR/br<M>_<N>_<S><T>.cnf and a text LRAT proof beside it and prints a JSON record for
unsat.json (the LRAT checks are run separately, see RESULT.md). `threshold` bisects N.

The CNF (verify_unsat.py rebuilds it with its own code; the docstring there is the spec):
variable x(a, b) = a*N + b + 1 for a in [0, M), b in [0, N) is true iff edge a-b is red.
Direct ('d'): for every S-subset A of rows and S-subset B of columns, the clause "some edge
of A x B is blue"; likewise for T and red (subsets in lexicographic order, rows outer).
Counting ('c'): for every S-subset A of rows, new variables y(A, b) for b = 0..N-1 with
clauses "some edge of A x {b} is blue, or y(A, b)", then "at most S-1 of y(A, .)" by Sinz's
sequential counter (at_most). Red constraints come before blue ones. Then double-lex symmetry breaking:
row a <=_lex row a+1 for each a, and column b <=_lex column b+1 for each b, each with the
auxiliary "equal so far" encoding in lex_le below.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import subprocess
import sys
import time
from pathlib import Path

CADICAL = "/usr/bin/cadical"


def lex_le(u: list[int], v: list[int], newvar, clauses: list[list[int]]) -> None:
    """Clauses forcing bit vector u <=_lex v (first position most significant)."""
    n = len(u)
    e_prev = None
    for i in range(n):
        c = [-u[i], v[i]]
        if e_prev is not None:
            c = [-e_prev] + c
        clauses.append(c)
        if i < n - 1:
            e = newvar()
            if e_prev is not None:
                clauses.append([-e, e_prev])
            clauses.append([-e, -u[i], v[i]])
            clauses.append([-e, u[i], -v[i]])
            base = [] if e_prev is None else [-e_prev]
            clauses.append(base + [u[i], v[i], e])
            clauses.append(base + [-u[i], -v[i], e])
            e_prev = e


def at_most(xs: list[int], k: int, newvar, clauses: list[list[int]]) -> None:
    """Sinz sequential counter: at most k of the literals xs are true (k >= 1)."""
    n = len(xs)
    if n <= k:
        return
    s = [[newvar() for _ in range(k)] for _ in range(n - 1)]
    clauses.append([-xs[0], s[0][0]])
    for j in range(1, k):
        clauses.append([-s[0][j]])
    for i in range(1, n - 1):
        clauses.append([-xs[i], s[i][0]])
        clauses.append([-s[i - 1][0], s[i][0]])
        for j in range(1, k):
            clauses.append([-xs[i], -s[i - 1][j - 1], s[i][j]])
            clauses.append([-s[i - 1][j], s[i][j]])
        clauses.append([-xs[i], -s[i - 1][k - 1]])
    clauses.append([-xs[n - 1], -s[n - 2][k - 1]])


def build(m: int, n: int, s: int, t: int, enc: str = "dd") -> tuple[int, list[list[int]]]:
    """enc[0] / enc[1]: 'd' (direct) or 'c' (counting) for the red K_{s,s} / blue K_{t,t}."""
    def x(a: int, b: int) -> int:
        return a * n + b + 1

    clauses: list[list[int]] = []
    count = [m * n]

    def newvar() -> int:
        count[0] += 1
        return count[0]

    for (k, sign), e in zip(((s, -1), (t, 1)), enc):
        if k > m or k > n:
            continue
        for rows in itertools.combinations(range(m), k):
            if e == "d":
                for cols in itertools.combinations(range(n), k):
                    clauses.append([sign * x(a, b) for a in rows for b in cols])
            else:
                ys = []
                for b in range(n):
                    y = newvar()
                    clauses.append([sign * x(a, b) for a in rows] + [y])
                    ys.append(y)
                at_most(ys, k - 1, newvar, clauses)

    for a in range(m - 1):
        lex_le([x(a, b) for b in range(n)], [x(a + 1, b) for b in range(n)], newvar, clauses)
    for b in range(n - 1):
        lex_le([x(a, b) for a in range(m)], [x(a, b + 1) for a in range(m)], newvar, clauses)
    return count[0], clauses


def dimacs(nvars: int, clauses: list[list[int]]) -> bytes:
    lines = [f"p cnf {nvars} {len(clauses)}"]
    lines += [" ".join(map(str, c)) + " 0" for c in clauses]
    return ("\n".join(lines) + "\n").encode("ascii")


def run_cadical(cnf: Path, seconds: int, lrat: Path | None = None):
    cmd = ["nice", "-n", "10", "timeout", str(seconds), CADICAL, "-q"]
    if lrat is not None:
        cmd += ["--lrat=true", "--binary=false", str(cnf), str(lrat)]
    else:
        cmd += [str(cnf)]
    t0 = time.time()
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    dt = time.time() - t0
    status, model = "UNKNOWN", {}
    for line in out.splitlines():
        if line.startswith("s "):
            status = line[2:].strip()
        elif line.startswith("v "):
            for tok in line[2:].split():
                v = int(tok)
                if v:
                    model[abs(v)] = v > 0
    return status, model, dt


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def solve_sat(m: int, n: int, s: int, t: int, seconds: int = 600, enc: str = "dd"):
    nv, cl = build(m, n, s, t, enc)
    tmp = Path(f"/tmp/brm_{m}_{n}_{s}{t}{enc}.cnf")
    tmp.write_bytes(dimacs(nv, cl))
    status, model, dt = run_cadical(tmp, seconds)
    tmp.unlink()
    rec = None
    if status == "SATISFIABLE":
        rows = ["".join("1" if model.get(a * n + b + 1, False) else "0" for b in range(n))
                for a in range(m)]
        rec = {"m": m, "n": n, "s": s, "t": t, "red": rows}
    return status, dt, rec


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    enc = "dd"
    if "--enc" in args:
        i = args.index("--enc")
        enc = args[i + 1]
        del args[i:i + 2]
    cmd = args[0]
    if cmd == "cnf":
        m, n, s, t = map(int, args[1:5])
        Path(args[5]).write_bytes(dimacs(*build(m, n, s, t, enc)))
        return 0
    if cmd == "sat":
        m, n, s, t = map(int, args[1:5])
        sec = int(args[5]) if len(args) > 5 else 600
        status, dt, rec = solve_sat(m, n, s, t, sec, enc)
        print(f"# K_{{{m},{n}}} s={s} t={t}: {status} in {dt:.1f} s", file=sys.stderr)
        if rec:
            print(json.dumps(rec))
        return 0
    if cmd == "unsat":
        m, n, s, t = map(int, args[1:5])
        out = Path(args[5])
        sec = int(args[6]) if len(args) > 6 else 1800
        out.mkdir(parents=True, exist_ok=True)
        nv, cl = build(m, n, s, t, enc)
        cnf = out / f"br{m}_{n}_{s}{t}{enc}.cnf"
        lrat = out / f"br{m}_{n}_{s}{t}{enc}.lrat"
        cnf.write_bytes(dimacs(nv, cl))
        status, _, dt = run_cadical(cnf, sec, lrat)
        rec = {"m": m, "n": n, "s": s, "t": t, "encoding": enc, "result": status, "seconds": round(dt, 1),
               "cnf_vars": nv, "cnf_clauses": len(cl), "cnf_sha256": sha256_file(cnf),
               "lrat_sha256": sha256_file(lrat), "lrat_bytes": lrat.stat().st_size}
        print(json.dumps(rec))
        return 0
    if cmd == "threshold":
        m, s, t, lo, hi = map(int, args[1:6])
        sec = int(args[6]) if len(args) > 6 else 600
        while lo < hi:
            mid = (lo + hi) // 2
            status, dt, _ = solve_sat(m, mid, s, t, sec, enc)
            print(f"K_{{{m},{mid}}}: {status} {dt:.1f} s", flush=True)
            if status == "UNSATISFIABLE":
                hi = mid
            elif status == "SATISFIABLE":
                lo = mid + 1
            else:
                print("undetermined")
                return 1
        print(f"least UNSAT N in range: {lo}")
        return 0
    raise SystemExit(f"unknown command {cmd}")


if __name__ == "__main__":
    raise SystemExit(main())
