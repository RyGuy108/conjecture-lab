"""SAT search for four-colour generalized Schur numbers S(4; t0, t1, t2, t3).

Colour c forbids monochromatic solutions of x_1 + ... + x_{t_c - 1} = x_{t_c} (repeats allowed).
S(4; t) is the least n such that no 4-colouring of [1, n] avoids all of them.

Encoding (CNF over variables v(i, c) = 4 (i - 1) + c + 1, "i has colour c"):
- every i gets at least one colour and at most one colour;
- for every multiset {x_1 <= ... <= x_m} (m = t_c - 1) with y = x_1 + ... + x_m <= n, the
  clause "not all of x_1..x_m, y have colour c" (over the distinct values);
- symmetry breaking for colours with equal t (they are interchangeable): in a group of such
  colours g_0 < g_1 < ..., colour g_k may first appear only after g_{k-1} has appeared
  ("value precedence"): v(i, g_k) -> OR_{j <= i} v(j, g_{k-1}) (with at-most-one colour this
  says some j < i has colour g_{k-1}). Renaming colours inside a
  group turns any good colouring into one that meets this, so the instance with these extra
  clauses is satisfiable iff the plain one is.

Usage (from the repo root, with python-sat available):
    python search.py sat T0 T1 T2 T3 N [--seed FILE]          # a good colouring of [1, N]?
    python search.py prove T0 T1 T2 T3 N --out DIR [--checker BIN]
                                         # writes the CNF, solves it with an LRAT proof, checks it
Floats appear only in timing; claims rest on verify.py and the LRAT checker.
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


def var(i: int, c: int) -> int:
    return 4 * (i - 1) + c + 1


def multisets(m: int, n: int, lo: int = 1):
    """Yield non-decreasing tuples of m positive integers >= lo with sum <= n."""
    if m == 1:
        for x in range(lo, n + 1):
            yield (x,)
        return
    for x in range(lo, n // m + 1):
        for rest in multisets(m - 1, n - x, x):
            yield (x,) + rest


def groups(ts: tuple[int, ...]) -> list[list[int]]:
    out: dict[int, list[int]] = {}
    for c, t in enumerate(ts):
        out.setdefault(t, []).append(c)
    return [g for g in out.values() if len(g) > 1]


def clauses(n: int, ts: tuple[int, ...], symbreak: bool = True):
    """Yield the clauses of the instance 'a good 4-colouring of [1, n] exists'."""
    k = len(ts)
    for i in range(1, n + 1):
        yield [var(i, c) for c in range(k)]
        for a in range(k):
            for b in range(a + 1, k):
                yield [-var(i, a), -var(i, b)]
    for c, t in enumerate(ts):
        for xs in multisets(t - 1, n):
            y = sum(xs)
            yield sorted(-var(x, c) for x in set(xs) | {y})
    if symbreak:
        # v(i, cur) -> OR_{j <= i} v(j, prev). The j = i literal is redundant given at-most-one
        # colour; it keeps every clause at least binary. A unit clause would make CaDiCaL
        # simplify later clauses as they are added and give them fresh ids, which breaks the
        # file-order clause ids the LRAT proof refers to (seen at n = 77 for (3,3,3,4)).
        for g in groups(ts):
            for prev, cur in zip(g, g[1:]):
                for i in range(1, n + 1):
                    yield [-var(i, cur)] + [var(j, prev) for j in range(1, i + 1)]


def clauses_aux(n: int, ts: tuple[int, ...], long_t: int = 6, symbreak: bool = True):
    """Same models (on the colour variables) as clauses(), but colours with t >= long_t use
    auxiliary 'k-fold sum' variables R_k(j, c) ("j is a sum of k elements of colour c",
    only forced true) instead of one clause per multiset: O(t n^2) clauses instead of
    ~n^(t-1). Every model is a good colouring, and every good colouring extends to a model
    (set R_k(j, c) true exactly when j is such a sum), so UNSAT here also refutes n.
    Literals inside a clause are distinct and sorted (a repeated literal would make CaDiCaL
    rewrite the clause under a new id, as a unit clause does)."""
    nxt = [4 * n + 1]

    def fresh():
        nxt[0] += 1
        return nxt[0] - 1

    short = tuple(t if t < long_t else 10**6 for t in ts)  # 10**6: no direct clauses
    for cl in clauses(n, short, symbreak=False):
        yield cl
    for c, t in enumerate(ts):
        if t < long_t:
            continue
        prev = {j: var(j, c) for j in range(1, n + 1)}  # R_1
        for k in range(2, t - 1):
            cur = {j: fresh() for j in range(k, n + 1)}
            for sidx, rv in prev.items():
                for x in range(1, n - sidx + 1):
                    yield sorted({-rv, -var(x, c), cur[sidx + x]})
            prev = cur
        for sidx, rv in prev.items():
            for x in range(1, n - sidx + 1):
                yield sorted({-rv, -var(x, c), -var(sidx + x, c)})
    if symbreak:
        for g in groups(ts):
            for p_, cur_ in zip(g, g[1:]):
                for i in range(1, n + 1):
                    yield [-var(i, cur_)] + [var(j, p_) for j in range(1, i + 1)]


def cnf_bytes(n: int, ts: tuple[int, ...], symbreak: bool = True,
              aux: int = 0) -> tuple[bytes, int]:
    cls = list(clauses_aux(n, ts, aux, symbreak) if aux else clauses(n, ts, symbreak))
    nv = max(abs(x) for cl in cls for x in cl)
    body = "".join(" ".join(map(str, cl)) + " 0\n" for cl in cls)
    return (f"p cnf {max(nv, 4 * n)} {len(cls)}\n" + body).encode("ascii"), len(cls)


def colouring_from_model(model, n: int, k: int = 4) -> list[int]:
    true = {v for v in model if v > 0}
    return [min(c for c in range(k) if var(i, c) in true) for i in range(1, n + 1)]


def solve_sat(n: int, ts, seed: list[int] | None = None, solver_name: str = "cadical195",
              symbreak: bool = True, pal: bool = False, aux: int = 0):
    """pal: only palindromic colourings (colour of i = colour of n + 1 - i), a heuristic
    restriction for finding lower bounds faster (good colourings found so far are nearly
    palindromic); never used for refutations."""
    from pysat.solvers import Solver
    s = Solver(name=solver_name)
    gen = clauses_aux(n, ts, aux, symbreak) if aux else clauses(n, ts, symbreak)
    for cl in gen:
        s.add_clause(cl)
    if pal:
        for i in range(1, n // 2 + 1):
            for c in range(4):
                s.add_clause([-var(i, c), var(n + 1 - i, c)])
                s.add_clause([var(i, c), -var(n + 1 - i, c)])
    if seed:
        s.set_phases([var(i + 1, c) if c == seed[i] else -var(i + 1, c)
                      for i in range(min(len(seed), n)) for c in range(4)])
    res = s.solve()
    model = s.get_model() if res else None
    s.delete()
    return res, (colouring_from_model(model, n) if res else None)


def solve_with_lrat(cnf: bytes, proof_path: Path, solver_name: str = "cadical195"):
    """Solve exactly the clauses of the CNF text, in file order, writing a text LRAT proof."""
    import pysolvers
    from pysat.solvers import Solver
    solver = Solver(name=solver_name)
    backend = solver.solver
    setter = getattr(pysolvers, f"{solver_name}_set")
    setter(backend.cadical, "lrat", 1)
    setter(backend.cadical, "binary", 0)
    f = open(proof_path, "wb+")
    backend.prfile = f
    backend.prfp = getattr(pysolvers, f"{solver_name}_tracepr")(backend.cadical, f)
    for line in cnf.decode("ascii").splitlines()[1:]:
        solver.add_clause([int(x) for x in line.split()[:-1]])
    res = solver.solve()
    pysolvers.flushpr(backend.prfp)
    solver.delete()
    f.close()
    return res


def bad_solution(col: list[int], ts) -> tuple | None:
    """Search-side re-check (verify.py has its own, independent one)."""
    n = len(col)
    for c, t in enumerate(ts):
        cls = [i + 1 for i in range(n) if col[i] == c]
        reach = {0}
        for _ in range(t - 1):
            reach = {s + x for s in reach for x in cls if s + x <= n}
        hit = [y for y in cls if y in reach]
        if hit:
            return (c, hit[0])
    return None


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["sat", "prove", "record"])
    ap.add_argument("t", type=int, nargs=4)
    ap.add_argument("n", type=int)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--seed", type=Path)
    ap.add_argument("--checker", type=Path)
    ap.add_argument("--nosym", action="store_true")
    ap.add_argument("--pal", action="store_true")
    ap.add_argument("--aux", type=int, default=0, help="auxiliary encoding for t >= AUX")
    a = ap.parse_args(argv)
    ts = tuple(a.t)
    if a.mode == "record":  # add the colouring in --seed FILE (output of 'sat') to result.json
        rec = json.loads(a.seed.read_text())
        assert tuple(rec["t"]) == ts and rec["n"] == a.n and bad_solution(rec["colouring"], ts) is None
        path = HERE / "result.json"
        data = json.loads(path.read_text()) if path.exists() else {"records": []}
        data["records"] = [r for r in data["records"] if tuple(r["t"]) != ts]
        data["records"].append({"t": list(ts), "n": a.n, "colouring": rec["colouring"],
                                "lower_bound": a.n + 1})
        data["records"].sort(key=lambda r: r["t"])
        path.write_text("{\"records\": [\n" + ",\n".join(json.dumps(r) for r in data["records"])
                        + "\n]}\n")
        return 0
    t0 = time.time()
    if a.mode == "sat":
        seed = json.loads(a.seed.read_text())["colouring"] if a.seed else None
        res, col = solve_sat(a.n, ts, seed, symbreak=not a.nosym, pal=a.pal,
                             aux=a.aux)
        dt = round(time.time() - t0)
        if res:
            assert bad_solution(col, ts) is None
            print(json.dumps({"t": list(ts), "n": a.n, "colouring": col, "seconds": dt}))
        else:
            print(json.dumps({"t": list(ts), "n": a.n, "result": "UNSAT", "pal": a.pal,
                              "seconds": dt}))
        return 0
    a.out.mkdir(parents=True, exist_ok=True)
    tag = "s4_" + "_".join(map(str, ts)) + f"_n{a.n}" + (f"_aux{a.aux}" if a.aux else "")
    data, ncl = cnf_bytes(a.n, ts, symbreak=not a.nosym, aux=a.aux)
    cnf = a.out / f"{tag}.cnf"
    cnf.write_bytes(data)
    proof = a.out / f"{tag}.lrat"
    res = solve_with_lrat(data, proof)
    entry = {"t": list(ts), "n": a.n, "symmetry_breaking": not a.nosym, "clauses": ncl,
             **({"aux": a.aux} if a.aux else {}),
             "cnf_sha256": hashlib.sha256(data).hexdigest(),
             "result": "SAT" if res else "UNSAT", "solve_seconds": round(time.time() - t0)}
    if not res:
        entry["lrat_bytes"] = proof.stat().st_size
        entry["lrat_sha256"] = hashlib.sha256(proof.read_bytes()).hexdigest()
        if a.checker:
            t1 = time.time()
            r = subprocess.run([str(a.checker), str(cnf), str(proof)], capture_output=True,
                               text=True)
            entry["checker"] = a.checker.name
            entry["checker_exit"] = r.returncode
            entry["checker_out"] = (r.stdout + r.stderr).strip()[-200:]
            entry["check_seconds"] = round(time.time() - t1)
    else:
        proof.unlink()
    print(json.dumps(entry))
    return 0


if __name__ == "__main__":
    sys.exit(main())
