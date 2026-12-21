"""Re-check the recorded chromatic Gallai-Ramsey values for cliques (see STATEMENT.md).

Run from the repo root:
    python3 problems/chromatic_gallai_ramsey_cliques/verify.py          # all records
    python3 problems/chromatic_gallai_ramsey_cliques/verify.py PATH     # one record file

A record file is {"values": [...], "runs": [...]}. Families (t colours, colour sets in order):
gr3_12 = (3; {0,1},{0,2},{1,2}), gr4_12 = (4; {0,1},{0,2},{0,3},{1,2},{1,3},{2,3}),
gr4_13 = (4; {1,2,3},{0,2,3},{0,1,3},{0,1,2}); "params" gives one clique size >= 2 per set.

- A lower run {kind: "lower", family, params, n, colouring} is a colouring of K_n given as one
  digit per edge, edges uv (u < v) in lexicographic order. This script checks that it is Gallai
  (no triangle with three colours), has no monochromatic triangle, and that for each set S the
  largest S-coloured clique (found by its own exhaustive bitmask search) is smaller than the
  set's parameter. So the number is > n.
- An upper run {kind: "upper", ..., result: "UNSAT", lrat_checked: true, cnf_sha256, clauses,
  sym} says the canonical CNF at n (described in search.py's docstring) was refuted with a text
  LRAT proof that check_lrat.py accepted when the run was made. This script rebuilds the CNF
  with its own code, checks the clause count and SHA-256, and checks that the symmetry unit
  (if any) is justified: for every colour c some colour permutation sending c to 0 maps the
  family of (colour set, size) pairs to itself. With "sort0": true the CNF also says the colours
  of the edges 01, 02, ..., 0(n-1) are non-decreasing (sound for every cell: permute the
  vertices 1, ..., n - 1; with the unit, first map the least colour at vertex 0 to 0). The proofs are kept outside the repository, so
  the refutation is computational evidence (only this repo's own LRAT checker was run).
- An upper run {kind: "cited", family, params, n, source} uses gr_t(K3) (Chung-Graham 1983:
  11 for t = 3, 26 for t = 4); it is accepted only with that n. A cited run with source
  "LBW2022" uses gr^2_4(K5) = 17 (Li-Broersma-Wang, J. Graph Theory 2022) and is accepted only
  for gr4_12 with every parameter <= 5 and n = 17.
- A lower bound {family, params, at_least} is accepted when a lower run at at_least - 1 for
  exactly these params is in the file and passes (the matching upper bound is not claimed).
- A value {family, params, value} is accepted when a lower run at value - 1 (n = 1 means the
  empty colouring of K_1, which needs no run) and an upper run at value, both for exactly these
  params, are in the file and pass.

Exits 0 only if every run and every value in the input passes.
"""

from __future__ import annotations

import hashlib
import json
import sys
from itertools import combinations, permutations
from pathlib import Path

HERE = Path(__file__).parent
RECORDS = [HERE.joinpath("table3.json"), HERE.joinpath("four_colour.json")]

SETS = {
    "gr3_12": (3, [{0, 1}, {0, 2}, {1, 2}]),
    "gr4_12": (4, [{0, 1}, {0, 2}, {0, 3}, {1, 2}, {1, 3}, {2, 3}]),
    "gr4_13": (4, [{1, 2, 3}, {0, 2, 3}, {0, 1, 3}, {0, 1, 2}]),
}
CHUNG_GRAHAM = {3: 11, 4: 26}


def family_of(run):
    fam = run["family"]
    assert fam in SETS, f"unknown family {fam!r}"
    t, sets = SETS[fam]
    params = run["params"]
    assert isinstance(params, list) and len(params) == len(sets), "wrong number of params"
    for p in params:
        assert type(p) is int and p >= 2, f"bad clique size {p!r}"
    n = run["n"]
    assert type(n) is int and n >= 1, f"bad n {n!r}"
    return t, sets, params, n


def matrix(n, colouring, t):
    assert isinstance(colouring, str), "colouring must be a string"
    assert len(colouring) == n * (n - 1) // 2, "colouring has the wrong length"
    col = [[-1] * n for _ in range(n)]
    k = 0
    for u in range(n):
        for v in range(u + 1, n):
            ch = colouring[k]
            assert ch in "0123"[:t], f"bad colour {ch!r}"
            col[u][v] = col[v][u] = int(ch)
            k += 1
    return col


def max_clique(n, adj):
    """Exact clique number of the graph with neighbour bitmasks adj (simple branch and bound)."""
    best = 0

    def grow(size, cand):
        nonlocal best
        if cand == 0:
            best = max(best, size)
            return
        if size + bin(cand).count("1") <= best:
            return
        while cand:
            if size + bin(cand).count("1") <= best:
                return
            v = cand.bit_length() - 1
            cand &= ~(1 << v)
            grow(size + 1, cand & adj[v])

    grow(0, (1 << n) - 1)
    return best


def check_lower(run):
    t, sets, params, n = family_of(run)
    col = matrix(n, run["colouring"], t)
    for a, b, c in combinations(range(n), 3):
        x, y, z = col[a][b], col[a][c], col[b][c]
        assert not (x == y == z), f"monochromatic triangle {a, b, c}"
        assert x == y or x == z or y == z, f"rainbow triangle {a, b, c}"
    for s, p in zip(sets, params):
        adj = [sum(1 << v for v in range(n) if v != u and col[u][v] in s) for u in range(n)]
        w = max_clique(n, adj)
        assert w < p, f"clique of size {w} in colours {sorted(s)} (limit {p})"


def rebuild_sha(t, sets, params, n, sym, sort0=False):
    """The canonical CNF, built here without the search code; returns (sha256, clauses)."""
    index = {}
    for u in range(n):
        for v in range(u + 1, n):
            index[(u, v)] = len(index)

    def lit(u, v, c):
        return t * index[(u, v)] + c + 1

    lines = []
    for (u, v) in index:
        lines.append([lit(u, v, c) for c in range(t)])
        for a in range(t):
            for b in range(a + 1, t):
                lines.append([-lit(u, v, a), -lit(u, v, b)])
    for u, v, w in combinations(range(n), 3):
        tri = ((u, v), (u, w), (v, w))
        for c in range(t):
            lines.append([-lit(*e, c) for e in tri])
        for cs in permutations(range(t), 3):
            lines.append([-lit(*tri[0], cs[0]), -lit(*tri[1], cs[1]), -lit(*tri[2], cs[2])])
    for s, p in zip(sets, params):
        if p > (5 if len(s) == 2 else 10):
            continue
        other = [c for c in range(t) if c not in s]
        for sub in combinations(range(n), p):
            lines.append([lit(a, b, c) for a, b in combinations(sub, 2) for c in other])
    if sym:
        lines.append([lit(0, 1, 0)])
    if sort0:
        # colours at vertex 0 non-decreasing: never colour c on 0v and a smaller c2 on 0(v+1)
        for v in range(1, n - 1):
            for c in range(t):
                for c2 in range(c):
                    lines.append([-lit(0, v, c), -lit(0, v + 1, c2)])
    h = hashlib.sha256(f"p cnf {t * len(index)} {len(lines)}\n".encode())
    for k in range(0, len(lines), 50000):
        h.update("".join(" ".join(map(str, c)) + " 0\n" for c in lines[k:k + 50000]).encode())
    return h.hexdigest(), len(lines)


def symmetric_enough(t, sets, params):
    pairs = {(frozenset(s), p) for s, p in zip(sets, params)}
    for c in range(t):
        ok = False
        for perm in permutations(range(t)):
            if perm[c] == 0 and {(frozenset(perm[x] for x in s), p) for s, p in pairs} == pairs:
                ok = True
        if not ok:
            return False
    return True


def check_upper(run):
    need = {"kind", "family", "params", "n", "sym", "clauses", "cnf_sha256", "result", "solver",
            "solver_seconds", "lrat_sha256", "lrat_bytes", "lrat_checked", "check_seconds"}
    sort0 = run.get("sort0", False)
    assert sort0 is True or "sort0" not in run, "sort0, when present, is true"
    assert set(run) - {"sort0"} == need, f"unexpected fields {sorted((set(run) - {'sort0'}) ^ need)}"
    t, sets, params, n = family_of(run)
    assert run["result"] == "UNSAT" and run["lrat_checked"] is True, "not a checked refutation"
    for key in ("clauses", "lrat_bytes", "solver_seconds", "check_seconds"):
        assert type(run[key]) is int and run[key] >= 0, f"bad {key}"
    assert run["sym"] in (True, False), "sym must be a boolean"
    if run["sym"]:
        assert symmetric_enough(t, sets, params), "symmetry unit not justified for this cell"
    sha, count = rebuild_sha(t, sets, params, n, run["sym"], sort0)
    assert count == run["clauses"], f"{count} clauses, recorded {run['clauses']}"
    assert sha == run["cnf_sha256"], "CNF SHA-256 differs from the record"


def check_cited(run):
    assert set(run) == {"kind", "family", "params", "n", "source"}, "unexpected fields"
    t, sets, params, n = family_of(run)
    if run["source"] == "ChungGraham1983":
        assert n == CHUNG_GRAHAM[t], "gr_t(K3) gives only n = 11 (t = 3) or 26 (t = 4)"
    elif run["source"] == "LBW2022":
        assert run["family"] == "gr4_12" and max(params) <= 5 and n == 17, "LBW2022 misapplied"
    else:
        raise AssertionError(f"unknown source {run['source']!r}")


def key(run):
    return (run["family"], tuple(run["params"]), run["n"])


def check_file(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    assert set(data) in ({"values", "runs"}, {"values", "lower_bounds", "runs"}), \
        "a record has 'values', 'runs' and optionally 'lower_bounds'"
    lowers, uppers = set(), set()
    for run in data["runs"]:
        kind = run["kind"]
        if kind == "lower":
            check_lower(run)
            lowers.add(key(run))
        elif kind == "upper":
            check_upper(run)
            uppers.add(key(run))
        elif kind == "cited":
            check_cited(run)
            uppers.add(key(run))
        else:
            raise AssertionError(f"unknown kind {kind!r}")
    assert data["values"] or data.get("lower_bounds"), "nothing claimed"
    for lb in data.get("lower_bounds", []):
        assert set(lb) == {"family", "params", "at_least"}, "bad lower bound entry"
        v = lb["at_least"]
        assert type(v) is int and v >= 3, f"bad bound {v!r}"
        assert (lb["family"], tuple(lb["params"]), v - 1) in lowers, f"no witness for {lb}"
        print(f"{path.name}: {lb['family']}{lb['params']} >= {v}")
    for val in data["values"]:
        assert set(val) == {"family", "params", "value"}, "bad value entry"
        v = val["value"]
        assert type(v) is int and v >= 2, f"bad value {v!r}"
        fam, params = val["family"], tuple(val["params"])
        assert v - 1 == 1 or (fam, params, v - 1) in lowers, f"no witness for {fam} {params} > {v - 1}"
        assert (fam, params, v) in uppers, f"no refutation for {fam} {params} <= {v}"
        print(f"{path.name}: {fam}{list(params)} = {v}")


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    paths = [Path(args[0])] if args else RECORDS
    try:
        for p in paths:
            check_file(p)
    except (AssertionError, KeyError, TypeError, ValueError, IndexError) as e:
        print(f"verify.py: FAILED: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
