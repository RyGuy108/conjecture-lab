"""Search for chromatic Gallai-Ramsey numbers with clique arguments (Budden-Poudel's next step).

Run from the repo root:
    python3 problems/chromatic_gallai_ramsey_cliques/search.py table3 --out DIR > table3.json
    python3 problems/chromatic_gallai_ramsey_cliques/search.py cell FAMILY P1 P2 ... --out DIR
    python3 problems/chromatic_gallai_ramsey_cliques/search.py lower FAMILY N P1 P2 ...
    python3 problems/chromatic_gallai_ramsey_cliques/search.py upper FAMILY N P1 P2 ... --out DIR
    python3 problems/chromatic_gallai_ramsey_cliques/search.py blowup16 | cg25

A family fixes t colours (0, ..., t-1) and a list of colour sets S_1, ..., S_r; a cell gives
one clique size p_l per set. gr(family; p) is the least n such that every Gallai t-colouring
of K_n (no rainbow triangle) has a monochromatic triangle or, for some l, a K_{p_l} all of
whose edges have colours in S_l.

- gr3_12: t = 3, sets {0,1}, {0,2}, {1,2}                  = gr^3_{1,2}(K3,K3,K3; K_i,K_j,K_k)
- gr4_12: t = 4, sets {0,1},{0,2},{0,3},{1,2},{1,3},{2,3}  = gr^4_{1,2}(K3 x 4; K_i,...,K_p)
- gr4_13: t = 4, sets {1,2,3},{0,2,3},{0,1,3},{0,1,2}      = gr^4_{1,3}(K3 x 4; K_i,...,K_m)

A lower bound gr > n is a colouring of K_n (one digit per edge, edges in lexicographic order)
that is Gallai, has no monochromatic triangle and no clique of size p_l in the colours S_l.
An upper bound gr <= n is "the canonical CNF below is UNSAT", with a text LRAT proof from
CaDiCaL that check_lrat.py (this folder's own checker) accepted.

Canonical CNF (verify.py rebuilds it and compares its SHA-256): edges uv (u < v) are numbered
e = 0, 1, ... in lexicographic order; variable t*e + c + 1 means "edge e has colour c".
Clauses, in this order:
  1. for each edge: the clause [all its colours]; then [-c_a, -c_b] for a < b;
  2. for each triangle u < v < w (lexicographic), with edges uv, uw, vw: for each colour c the
     clause forbidding uv = uw = vw = c; then for each ordered triple (c1, c2, c3) of distinct
     colours (itertools.permutations order) the clause forbidding uv = c1, uw = c2, vw = c3;
  3. for each set S_l in family order whose clause family is kept (p_l <= 5 for a 2-colour
     set, p_l <= 10 for a 3-colour set: larger cliques are already impossible without a
     monochromatic triangle, since R(3,3) = 6 and gr_3(K3) = 11, so dropping them only
     weakens the formula), for each p_l-subset in lexicographic order: the clause listing, for
     each of its edges in lexicographic order, each colour outside S_l in increasing order;
  4. if sym is true, the unit clause [colour 0 on edge 01] (allowed only when every colour c
     has a colour permutation mapping c to 0 that preserves the cell, see verify.py);
  5. if sort0 is true, for v = 1, ..., n - 2 and colours c' < c, the clause
     [-(edge 0v has colour c), -(edge 0(v+1) has colour c')]: the colours of the edges at
     vertex 0 are non-decreasing in v. Any colouring can be brought to this form by
     permuting vertices 1, ..., n - 1, so this is sound for every cell; with 4. it is still
     sound (first map the least colour at vertex 0 to colour 0, then sort).
Dropping clauses never makes an unsatisfiable formula satisfiable, so UNSAT of this CNF
implies that every Gallai colouring of K_n has one of the forbidden structures.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
CADICAL = "cadical"

FAMILIES: dict[str, tuple[int, list[tuple[int, ...]]]] = {
    "gr3_12": (3, [(0, 1), (0, 2), (1, 2)]),
    "gr4_12": (4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]),
    "gr4_13": (4, [(1, 2, 3), (0, 2, 3), (0, 1, 3), (0, 1, 2)]),
}


def keep(colour_set: tuple[int, ...], p: int) -> bool:
    return p <= (5 if len(colour_set) == 2 else 10)


def edges(n: int) -> list[tuple[int, int]]:
    return list(itertools.combinations(range(n), 2))


def clauses(family: str, params: list[int], n: int, sym: bool, sort0: bool = False):
    t, sets = FAMILIES[family]
    eid = {e: k for k, e in enumerate(edges(n))}

    def v(e, c):
        return t * eid[e] + c + 1

    for e in eid:
        yield [v(e, c) for c in range(t)]
        for a, b in itertools.combinations(range(t), 2):
            yield [-v(e, a), -v(e, b)]
    for u, w, x in itertools.combinations(range(n), 3):
        tri = [(u, w), (u, x), (w, x)]
        for c in range(t):
            yield [-v(f, c) for f in tri]
        for cs in itertools.permutations(range(t), 3):
            yield [-v(f, c) for f, c in zip(tri, cs)]
    for s, p in zip(sets, params):
        if not keep(s, p):
            continue
        out = [c for c in range(t) if c not in s]
        for sub in itertools.combinations(range(n), p):
            yield [v(f, c) for f in itertools.combinations(sub, 2) for c in out]
    if sym:
        yield [v((0, 1), 0)]
    if sort0:
        for w in range(1, n - 1):
            for c in range(t):
                for c2 in range(c):
                    yield [-v((0, w), c), -v((0, w + 1), c2)]


def cnf_text(family, params, n, sym, sort0=False) -> str:
    t = FAMILIES[family][0]
    body = "".join(" ".join(map(str, c)) + " 0\n"
                   for c in clauses(family, params, n, sym, sort0))
    return f"p cnf {t * len(edges(n))} {body.count(chr(10))}\n" + body


def write_cnf(family, params, n, sym, path: Path, sort0=False) -> tuple[str, int]:
    text = cnf_text(family, params, n, sym, sort0)
    path.write_text(text)
    return hashlib.sha256(text.encode()).hexdigest(), text.count("\n") - 1


def sym_ok(family: str, params: list[int]) -> bool:
    t, sets = FAMILIES[family]
    cell = {frozenset(s): p for s, p in zip(sets, params)}
    for c in range(t):
        if not any(perm[c] == 0 and all(cell[frozenset(perm[x] for x in s)] == p
                                        for s, p in cell.items())
                   for perm in itertools.permutations(range(t))):
            return False
    return True


def solve(cnf: Path, proof: Path | None, timeout: int) -> tuple[str, list[int], int]:
    cmd = ["nice", "-n", "10", "timeout", str(timeout), CADICAL, "-q"]
    cmd += ["--lrat=true", "--binary=false", str(cnf), str(proof)] if proof else [str(cnf)]
    t0 = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True)
    secs = int(time.time() - t0 + 0.999)
    if r.returncode == 10:
        model = [int(x) for line in r.stdout.splitlines() if line.startswith("v")
                 for x in line.split()[1:]]
        return "SAT", model, secs
    if r.returncode == 20:
        return "UNSAT", [], secs
    return "UNKNOWN", [], secs


def colouring_from_model(family: str, n: int, model: list[int]) -> str:
    t = FAMILIES[family][0]
    true = {x for x in model if x > 0}
    out = []
    for k in range(len(edges(n))):
        cs = [c for c in range(t) if t * k + c + 1 in true]
        assert len(cs) == 1
        out.append(str(cs[0]))
    return "".join(out)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def lower(family, params, n, out: Path, timeout=600) -> dict | None:
    cnf = out / f"{family}_{'_'.join(map(str, params))}_n{n}_sat.cnf"
    write_cnf(family, params, n, False, cnf)
    res, model, _ = solve(cnf, None, timeout)
    cnf.unlink()
    if res != "SAT":
        return None
    return {"kind": "lower", "family": family, "params": list(params), "n": n,
            "colouring": colouring_from_model(family, n, model)}


def upper(family, params, n, out: Path, timeout=1800, check=True, sort0=False) -> dict:
    sym = sym_ok(family, params)
    stem = f"{family}_{'_'.join(map(str, params))}_n{n}"
    cnf, proof = out / f"{stem}.cnf", out / f"{stem}.lrat"
    sha, count = write_cnf(family, params, n, sym, cnf, sort0)
    res, _, secs = solve(cnf, proof, timeout)
    entry = {"kind": "upper", "family": family, "params": list(params), "n": n, "sym": sym,
             "clauses": count, "cnf_sha256": sha, "result": res,
             "solver": "CaDiCaL 1.7.3 (--lrat=true --binary=false)", "solver_seconds": secs}
    if sort0:
        entry["sort0"] = True
    if res == "UNSAT":
        entry["lrat_sha256"] = sha256_file(proof)
        entry["lrat_bytes"] = proof.stat().st_size
        t0 = time.time()
        ok = False
        if check:
            chk = subprocess.run(["nice", "-n", "10", sys.executable, str(HERE / "check_lrat.py"),
                                  str(cnf), str(proof)], capture_output=True, text=True)
            ok = chk.returncode == 0
        entry["lrat_checked"] = ok
        entry["check_seconds"] = int(time.time() - t0 + 0.999)
    return entry


def value(family, params, out: Path, start=2, log=print, timeout=600):
    """Least n with UNSAT: the witness at n - 1 (None if n = start) and the refutation at n."""
    n, last = start, None
    while True:
        w = lower(family, params, n, out, timeout)
        if w is None:
            break
        last, n = w, n + 1
    up = upper(family, params, n, out, timeout)
    log(f"{family} {params}: value {n} ({up['result']}, {up['solver_seconds']} s)")
    return n, last, up


def table3(out: Path, log=print) -> dict:
    runs = []
    for cell in itertools.combinations_with_replacement(range(2, 7), 3):
        n, w, up = value("gr3_12", list(cell), out, log=log)
        runs += ([w] if w else []) + [up]
    return {"runs": runs}


# --- constructions ----------------------------------------------------------------------

def blowup(base_n: int, base: dict, blocks: list[tuple[int, dict]]) -> str:
    """Substitute block colourings into a base colouring; returns the edge-colour string.

    base: {(a, b): colour} for a < b < base_n; blocks[a] = (size, {(x, y): colour})."""
    verts = [(a, x) for a in range(base_n) for x in range(blocks[a][0])]
    return "".join(str(blocks[a][1][(x, y)] if a == b else base[(a, b)])
                   for (a, x), (b, y) in itertools.combinations(verts, 2))


def blowup16() -> dict:
    """A Gallai 4-colouring of K16 with no monochromatic triangle and no 2-coloured K5.

    Base: K4 in colours 0, 1 (colour 0 on the path 0-1-2-3, colour 1 on the other three
    edges). Blocks: K4 in colours 2, 3 (colour 2 on the 4-cycle 0-1-2-3-0, colour 3 on the
    two diagonals)."""
    path = {(0, 1), (1, 2), (2, 3)}
    base = {e: (0 if e in path else 1) for e in edges(4)}
    cyc = {(0, 1), (1, 2), (2, 3), (0, 3)}
    blk = (4, {e: (2 if e in cyc else 3) for e in edges(4)})
    return {"kind": "lower", "family": "gr4_12", "params": [5] * 6, "n": 16,
            "colouring": blowup(4, base, [blk] * 4)}


def chung_graham25() -> dict:
    """Gallai 4-colouring of K25 with no monochromatic triangle: the pentagon colouring blown
    up by pentagon colourings (colours 0/1 between blocks, 2/3 inside)."""
    pent = {e: (0 if (e[1] - e[0]) in (1, 4) else 1) for e in edges(5)}
    inner = (5, {e: (2 if (e[1] - e[0]) in (1, 4) else 3) for e in edges(5)})
    return {"kind": "lower", "family": "gr4_12", "params": [6] * 6, "n": 25,
            "colouring": blowup(5, pent, [inner] * 5)}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(os.environ.get("GR_SCRATCH", "/tmp"))
    if "--out" in args:
        k = args.index("--out")
        out = Path(args[k + 1])
        args = args[:k] + args[k + 2:]
    out.mkdir(parents=True, exist_ok=True)
    err = lambda m: print(m, file=sys.stderr, flush=True)  # noqa: E731
    if args[0] == "table3":
        result = table3(out, log=err)
    elif args[0] == "cell":
        family, params = args[1], [int(x) for x in args[2:]]
        n, w, up = value(family, params, out, log=err)
        result = {"runs": ([w] if w else []) + [up]}
    elif args[0] == "lower":
        family, n, params = args[1], int(args[2]), [int(x) for x in args[3:]]
        result = lower(family, params, n, out, timeout=3000)
    elif args[0] in ("upper", "upper-sorted"):
        family, n, params = args[1], int(args[2]), [int(x) for x in args[3:]]
        result = upper(family, params, n, out, timeout=3000, sort0=args[0] == "upper-sorted")
    elif args[0] == "blowup16":
        result = blowup16()
    elif args[0] == "cg25":
        result = chung_graham25()
    else:
        raise SystemExit(f"unknown command {args[0]}")
    json.dump(result, sys.stdout, indent=1)
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
