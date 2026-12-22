"""Re-prove the recorded refutations of problems/chromatic_gallai_ramsey_cliques (account D).

    cc -O2 -o SCRATCH/lratcheck docs/review-d/chromatic_gallai_ramsey_cliques_lrat.c
    python3 docs/review-d/chromatic_gallai_ramsey_cliques_reprove.py SCRATCH [--jobs 2] [--selftest]

For every "upper" run in table3.json and four_colour.json (361 in all):
 1. the recorded formula is rebuilt here (clause order as documented in the record: edge
    clauses, triangle clauses, clique clauses, the optional unit, the optional vertex-0
    ordering) and its SHA-256 and clause count are compared with the record, so the formula
    refuted below is byte for byte the recorded one;
 2. its clause set is compared with the plain encoding written from STATEMENT.md in
    chromatic_gallai_ramsey_cliques_check.py (own_cnf): the two must be equal after removing
    the symmetry clauses and the clique clauses of saturated arguments (pairs > 5, triples
    > 10), which own_cnf has and the record omits. So the recorded formula is the statement
    plus symmetry breaking and minus clauses, and its unsatisfiability gives the upper bound
    once the symmetry breaking is sound (argued in the review text);
 3. the cadical on PATH writes a fresh text LRAT proof (--lrat=true --binary=false
    --factor=false, so no extension variables);
 4. the proof is checked by SCRATCH/lratcheck (the C checker next to this file);
 5. the formula and the proof are deleted. One JSON line per run goes to SCRATCH/reprove.jsonl.

The proofs are new ones (a different CaDiCaL version from the recorded 1.7.3), so their
hashes are not expected to equal the recorded lrat_sha256; what is re-established is that
each recorded formula has an LRAT refutation accepted by an independent checker.
--selftest corrupts one proof in four ways and requires the checker to reject each.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations, permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chromatic_gallai_ramsey_cliques_check as own  # noqa: E402

PROB = own.PROB


def recorded_formula(fam, params, n, sym, sort0):
    t = own.FAMILY_COLOURS[fam]
    edges = list(combinations(range(n), 2))
    num = {e: k for k, e in enumerate(edges)}

    def x(e, c):
        return t * num[e] + c + 1

    out = []
    for e in edges:
        out.append([x(e, c) for c in range(t)])
        out.extend([-x(e, a), -x(e, b)] for a, b in combinations(range(t), 2))
    for u, v, w in combinations(range(n), 3):
        tri = ((u, v), (u, w), (v, w))
        out.extend([-x(e, c) for e in tri] for c in range(t))
        out.extend([-x(tri[0], a), -x(tri[1], b), -x(tri[2], c)] for a, b, c in permutations(range(t), 3))
    core = len(out)
    for s, p in zip(own.FAMILY_SETS[fam], params):
        if p > (5 if len(s) == 2 else 10):
            continue
        rest = [c for c in range(t) if c not in s]
        for sub in combinations(range(n), p):
            out.append([x(e, c) for e in combinations(sub, 2) for c in rest])
    plain = len(out)
    if sym:
        out.append([x((0, 1), 0)])
    if sort0:
        for v in range(1, n - 1):
            for c in range(t):
                for c2 in range(c):
                    out.append([-x((0, v), c), -x((0, v + 1), c2)])
    return t * len(edges), out, plain


def same_as_statement(fam, params, n, clauses, plain):
    capped = [p if p <= (5 if len(s) == 2 else 10) else n + 1
              for s, p in zip(own.FAMILY_SETS[fam], params)]   # n + 1: no such clique clause
    _, mine = own.own_cnf(fam, capped, n)
    return {frozenset(c) for c in clauses[:plain]} == {frozenset(c) for c in mine}


def one(run, scratch, tag):
    fam, params, n = run["family"], run["params"], run["n"]
    row = {"family": fam, "params": params, "n": n, "cnf_sha256": run["cnf_sha256"]}
    nv, clauses, plain = recorded_formula(fam, params, n, run["sym"], run.get("sort0", False))
    text = f"p cnf {nv} {len(clauses)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses)
    row["formula_matches_record"] = (hashlib.sha256(text.encode()).hexdigest() == run["cnf_sha256"]
                                     and len(clauses) == run["clauses"])
    row["formula_is_statement"] = same_as_statement(fam, params, n, clauses, plain)
    cnf, proof = scratch / f"{tag}.cnf", scratch / f"{tag}.lrat"
    cnf.write_text(text)
    t0 = time.time()
    r = subprocess.run(["nice", "-n", "10", "cadical", "-q", "-t", "3000", "--lrat=true",
                        "--binary=false", "--factor=false", str(cnf), str(proof)],
                       capture_output=True, text=True)
    row["solver_s"] = round(time.time() - t0)
    row["solver"] = {10: "SAT", 20: "UNSAT"}.get(r.returncode, "UNKNOWN")
    row["proof_bytes"] = proof.stat().st_size if proof.exists() else 0
    t0 = time.time()
    c = subprocess.run(["nice", "-n", "10", str(scratch / "lratcheck"), str(cnf), str(proof)],
                       capture_output=True, text=True)
    row["check_s"] = round(time.time() - t0)
    row["checker"] = "VERIFIED" if c.returncode == 0 and "s VERIFIED" in c.stdout else c.stdout.strip()[-120:]
    row["ok"] = bool(row["formula_matches_record"] and row["formula_is_statement"]
                     and row["solver"] == "UNSAT" and row["checker"] == "VERIFIED")
    for f in (cnf, proof):
        if f.exists():
            f.unlink()
    return row


def selftest(run, scratch):
    nv, clauses, _ = recorded_formula(run["family"], run["params"], run["n"], run["sym"], run.get("sort0", False))
    cnf, proof = scratch / "self.cnf", scratch / "self.lrat"
    cnf.write_text(f"p cnf {nv} {len(clauses)}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses))
    subprocess.run(["cadical", "-q", "--lrat=true", "--binary=false", "--factor=false", str(cnf), str(proof)],
                   capture_output=True)
    lines = proof.read_text().splitlines()

    def verdict(ls, formula=cnf):
        bad = scratch / "self_bad.lrat"
        bad.write_text("".join(l + "\n" for l in ls))
        r = subprocess.run([str(scratch / "lratcheck"), str(formula), str(bad)], capture_output=True, text=True)
        bad.unlink()
        return r.returncode == 0

    res = {"good proof accepted": verdict(lines)}
    adds = [k for k, l in enumerate(lines) if l.split()[1] != "d"]
    res["truncated (last step removed) rejected"] = not verdict(lines[:adds[-1]])
    for k in adds:                       # drop the last hint of a step with >= 2 hints
        tk = lines[k].split()
        z = tk.index("0", 1)
        if len(tk) - z > 3:
            mod = lines[:k] + [" ".join(tk[:-2] + ["0"])] + lines[k + 1:]
            res["dropped hint rejected"] = not verdict(mod)
            break
    for k in adds:                       # drop a literal of a learnt clause with >= 2 literals
        tk = lines[k].split()
        z = tk.index("0", 1)
        if z >= 3:
            mod = lines[:k] + [" ".join(tk[:1] + tk[2:])] + lines[k + 1:]
            res["dropped literal rejected"] = not verdict(mod)
            break
    weak = scratch / "self_weak.cnf"     # the same proof against a formula missing a clause
    weak.write_text(f"p cnf {nv} {len(clauses) - 1}\n" + "".join(" ".join(map(str, c)) + " 0\n" for c in clauses[1:]))
    res["proof against a formula with one clause removed rejected"] = not verdict(lines, weak)
    for f in (cnf, proof, weak):
        f.unlink()
    return res


def main(argv):
    scratch = Path(argv[0])
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 2
    runs = []
    for f in ("table3.json", "four_colour.json"):
        runs += [r for r in json.loads((PROB / f).read_text())["runs"] if r["kind"] == "upper"]
    if "--selftest" in argv:
        pick = next(r for r in runs if r["family"] == "gr3_12" and r["params"] == [5, 5, 5])
        res = selftest(pick, scratch)
        for k, v in res.items():
            print(f"selftest: {k}: {v}")
        return 0 if all(res.values()) else 1
    runs.sort(key=lambda r: r["lrat_bytes"])
    log = scratch / "reprove.jsonl"
    done = 0
    t0 = time.time()
    with ThreadPoolExecutor(jobs) as pool, log.open("w") as out:
        for row in pool.map(lambda kr: one(kr[1], scratch, f"r{kr[0]}_{os.getpid()}"), enumerate(runs)):
            out.write(json.dumps(row) + "\n")
            out.flush()
            done += row["ok"]
            if not row["ok"]:
                print("NOT OK:", row, flush=True)
    print(f"{done} of {len(runs)} recorded refutations re-proved and accepted by the checker "
          f"({int(time.time() - t0)} s wall)")
    return 0 if done == len(runs) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
