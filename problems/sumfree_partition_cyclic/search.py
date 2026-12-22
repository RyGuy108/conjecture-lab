"""SAT search for S_k(n), the largest subset of Z/nZ that splits into k sum-free sets (A396815, A396816).

Run from the repo root (CaDiCaL on PATH as `cadical`; drat-trim's `lrat-check` for `prove`):

    python3 problems/sumfree_partition_cyclic/search.py scan K N_LO N_HI [--even] [--cap S]
        for each n in [N_LO, N_HI] (only even n with --even): start at the lifting lower bound
        (from values already in result.json), solve at m, m + 1, ... until not SAT; store the
        witness of the largest m in result.json
    python3 problems/sumfree_partition_cyclic/search.py prove K N M --dir SCRATCH [--checker PATH]
        refute "some M-subset of Z/NZ is K-colourable" with an LRAT proof, check it with
        lrat-check, and store the run (hashes, sizes, checker output) in upper_bounds.json;
        the CNF and proof are deleted from SCRATCH afterwards

CNF (DIMACS). Elements i = 1..N with N = n - 1, colours c = 0..k-1.
  variable k (i - 1) + c + 1 : "i has colour c"
  variable k N + i           : "i is used" (y_i)
  sequential-counter variables numbered from k N + N + 1 on (see build_cnf)
Clauses, in this order:
  1. for i = 1..N: (-y_i, (i,0), ..., (i,k-1))
  2. for each set T = {x, y, z} with 1 <= x <= y <= N, z = x + y mod n, z != 0, in order of
     (x, y), skipping sets already seen, and for c = 0..k-1: (-(t,c) for t in sorted T)
  3. at most K = N - m of the literals -y_1..-y_N are true (Sinz sequential counter)
  4. for c = 1..k-1 and i = 1..N: (-(i,c), (1,c-1), ..., (i-1,c-1))   [value precedence]
Why UNSAT at m means S_k(n) < m is argued in verify_upper.py, which rebuilds this CNF with its
own code.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "result.json"
UPPER = HERE / "upper_bounds.json"
DEFINITION = (
    "S_k(n) = max |A|, A a subset of Z/nZ split into k pairwise disjoint sum-free sets "
    "(no x + y = z mod n inside a part, x = y allowed); A396815(n) = S_2(n), A396816(n) = S_3(n)"
)


def build_cnf(n: int, k: int, m: int) -> tuple[int, list[list[int]]]:
    big_n = n - 1

    def v(i: int, c: int) -> int:
        return k * (i - 1) + c + 1

    def y(i: int) -> int:
        return k * big_n + i

    nvars = k * big_n + big_n
    clauses: list[list[int]] = []
    for i in range(1, n):
        clauses.append([-y(i)] + [v(i, c) for c in range(k)])
    seen = set()
    for a in range(1, n):
        for b in range(a, n):
            z = (a + b) % n
            if z == 0:
                continue
            t = tuple(sorted({a, b, z}))
            if t in seen:
                continue
            seen.add(t)
            for c in range(k):
                clauses.append([-v(e, c) for e in t])
    cap = big_n - m
    lits = [-y(i) for i in range(1, n)]
    if cap < 0:
        clauses.append([])
    elif cap == 0:
        for lit in lits:
            clauses.append([-lit])
    else:
        s = {}
        for i in range(1, big_n + 1):
            for j in range(1, cap + 1):
                nvars += 1
                s[i, j] = nvars
        for i in range(1, big_n + 1):
            lit = lits[i - 1]
            clauses.append([-lit, s[i, 1]])
            if i > 1:
                for j in range(1, cap + 1):
                    clauses.append([-s[i - 1, j], s[i, j]])
                for j in range(2, cap + 1):
                    clauses.append([-lit, -s[i - 1, j - 1], s[i, j]])
                clauses.append([-lit, -s[i - 1, cap]])
    for c in range(1, k):
        for i in range(1, n):
            clauses.append([-v(i, c)] + [v(j, c - 1) for j in range(1, i)])
    return nvars, clauses


def dimacs(nvars: int, clauses: list[list[int]]) -> str:
    lines = [f"p cnf {nvars} {len(clauses)}"]
    lines += [" ".join(map(str, cl)) + " 0" for cl in clauses]
    return "\n".join(lines) + "\n"


def solve(text: str, cap: int, proof: Path | None = None, keep: Path | None = None):
    """Run CaDiCaL; return (status, set of true variables, seconds)."""
    path = keep or Path(f"/tmp/sfp_{os.getpid()}.cnf")
    path.write_text(text)
    cmd = ["nice", "-n", "10", "cadical", "-q", "-t", str(cap)]
    if proof is not None:
        cmd += ["--lrat=true", "--binary=false", str(path), str(proof)]
    else:
        cmd += [str(path)]
    t0 = time.time()
    out = subprocess.run(cmd, capture_output=True, text=True).stdout
    dt = time.time() - t0
    if keep is None:
        path.unlink()
    status, true = "UNKNOWN", set()
    for line in out.splitlines():
        if line.startswith("s "):
            status = line[2:].strip()
        elif line.startswith("v "):
            true.update(int(x) for x in line[2:].split() if int(x) > 0)
    return status, true, dt


def decode(n: int, k: int, true: set[int]) -> list[list[int]]:
    classes: list[list[int]] = [[] for _ in range(k)]
    for i in range(1, n):
        if k * (n - 1) + i not in true:
            continue
        for c in range(k):
            if k * (i - 1) + c + 1 in true:
                classes[c].append(i)
                break
    return classes


def is_good(n: int, classes: list[list[int]]) -> bool:
    for cl in classes:
        s = set(cl)
        if any((a + b) % n in s for a in cl for b in cl):
            return False
    return len(set().union(*map(set, classes))) == sum(map(len, classes))


def load(path: Path, key: str) -> list[dict]:
    if path.exists():
        return json.loads(path.read_text())[key]
    return []


def save(path: Path, key: str, rows: list[dict]) -> None:
    rows.sort(key=lambda r: (r["k"], r["n"], r.get("m", 0)))
    body = ",\n".join(json.dumps(r, separators=(", ", ": ")) for r in rows)
    path.write_text("{\"definition\": " + json.dumps(DEFINITION) + ", \"" + key + "\": [\n" + body + "\n]}\n")


def scan(k: int, lo: int, hi: int, even: bool, cap: int) -> int:
    rows = load(RESULT, "witnesses")
    best = {(r["k"], r["n"]): r["value"] for r in rows}
    for n in range(lo, hi + 1):
        if even and n % 2:
            continue
        lift = max([1] + [(n // d) * best[k, d] for d in range(2, n) if n % d == 0 and (k, d) in best])
        m, witness, st = lift, None, "UNKNOWN"
        while m <= n - 1:
            st, true, dt = solve(dimacs(*build_cnf(n, k, m)), cap)
            print(f"k={k} n={n} m={m}: {st} {dt:.2f}s", flush=True)
            if st != "SATISFIABLE":
                break
            witness = decode(n, k, true)
            assert is_good(n, witness), "solver model is not a good colouring"
            m = sum(map(len, witness)) + 1
        if witness is None:
            print(f"k={k} n={n}: no witness at the lifting bound {lift}", flush=True)
            continue
        value = sum(map(len, witness))
        tag = "max" if (st == "UNSATISFIABLE" or value == n - 1) else "lower_bound_only"
        rows = [r for r in rows if (r["k"], r["n"]) != (k, n)]
        rows.append({"k": k, "n": n, "value": value, "classes": witness})
        best[k, n] = value
        save(RESULT, "witnesses", rows)
        print(f"RESULT k={k} n={n} value={value} {tag}", flush=True)
    return 0


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def prove(k: int, n: int, m: int, scratch: Path, checker: str, cap: int) -> int:
    scratch.mkdir(parents=True, exist_ok=True)
    text = dimacs(*build_cnf(n, k, m))
    cnf = scratch / f"k{k}_n{n}_m{m}.cnf"
    lrat = scratch / f"k{k}_n{n}_m{m}.lrat"
    st, _, dt = solve(text, cap, proof=lrat, keep=cnf)
    print(f"k={k} n={n} m={m}: {st} {dt:.1f}s", flush=True)
    if st != "UNSATISFIABLE":
        return 1
    t0 = time.time()
    chk = subprocess.run(["nice", "-n", "10", checker, str(cnf), str(lrat)], capture_output=True, text=True)
    ct = time.time() - t0
    verified = any(ln.strip() == "c VERIFIED" for ln in chk.stdout.splitlines())
    print(f"  lrat-check exit {chk.returncode}, {'VERIFIED' if verified else 'NOT VERIFIED'}, {ct:.1f}s", flush=True)
    run = {
        "k": k, "n": n, "m": m, "clauses": text.count("\n") - 1,
        "cnf_sha256": hashlib.sha256(text.encode()).hexdigest(), "result": "UNSAT",
        "solve_seconds": max(1, round(dt)), "lrat_bytes": lrat.stat().st_size, "lrat_sha256": sha256_file(lrat),
        "checker": "drat-trim lrat-check", "checker_exit": chk.returncode,
        "checker_out": "c VERIFIED" if verified else "NOT VERIFIED", "check_seconds": max(1, round(ct)),
        "solver": "CaDiCaL 1.7.3, --lrat=true --binary=false",
    }
    rows = [r for r in load(UPPER, "runs") if (r["k"], r["n"], r["m"]) != (k, n, m)]
    rows.append(run)
    save(UPPER, "runs", rows)
    lrat.unlink()
    cnf.unlink()
    return 0 if chk.returncode == 0 and verified else 1


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    cap = 600
    if "--cap" in args:
        i = args.index("--cap")
        cap = int(args[i + 1])
        del args[i : i + 2]
    if args and args[0] == "scan":
        k, lo, hi = (int(a) for a in args[1:4])
        return scan(k, lo, hi, "--even" in args, cap)
    if args and args[0] == "prove":
        k, n, m = (int(a) for a in args[1:4])
        scratch = Path(args[args.index("--dir") + 1])
        checker = args[args.index("--checker") + 1] if "--checker" in args else "lrat-check"
        return prove(k, n, m, scratch, checker, cap)
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
