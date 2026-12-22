"""Independent review check for problems/chromatic_gallai_ramsey_cliques (account D).

Run from the repo root:
    python3 docs/review-d/chromatic_gallai_ramsey_cliques_check.py            # parts A, B, C
    python3 docs/review-d/chromatic_gallai_ramsey_cliques_check.py --sat N    # also part D

Written from the definitions in STATEMENT.md and arXiv:2612.23738; it imports nothing from
problems/ and uses integers only.

Part A (witnesses). Every "lower" run in table3.json and four_colour.json is decoded and
checked directly: every triangle has exactly two colours (so: Gallai, and no monochromatic
K3), and for each colour set S of the family there is no clique of the forbidden size all of
whose edges have colours in S (plain recursive search over common neighbourhoods).

Part B (all values, by Gallai's structure theorem; a second route to every upper bound that
does not use SAT). Theorem (Gallai 1967; Gyarfas-Simonyi 2004, Thm 1.1 of arXiv:2612.23738):
a Gallai colouring of K_n, n >= 2, is a 2-coloured complete base graph on m >= 2 blocks with
a Gallai colouring inside each block. With no monochromatic triangle the base has none, so
m <= 5, and the 2-coloured base is one of
    m = 2: one edge;
    m = 3: a path of colour a plus one edge of colour b = a join (colour a) of a block and a
           join (colour b) of two blocks;
    m = 4: (C4, 2K2) = a join (colour a) of two joins (colour b), or (P4, P4);
    m = 5: (C5, C5)
(the triangle-free graphs on 4 or 5 vertices with triangle-free complement). So every
Gallai colouring with no monochromatic K3 on >= 2 vertices is
    J: a join of two such colourings by one colour a, neither of which uses a (an a-edge
       inside a block and a vertex of the other block would be an a-triangle), or
    P/C: a (P4, P4) or (C5, C5) base in colours a, b with blocks that use neither a nor b
       (every base vertex meets both colours),
and conversely each of these operations gives such a colouring. The profile of a colouring
is (n, w_S for every non-empty S of colours), w_S = the largest clique with all edges in S
(1 if none). For a base H on blocks X_1..X_m, w_S = max over cliques Q of the base graph
restricted to colours in S of sum_{i in Q} w_S(X_i). The programme generates the set of all
profiles (finite: n <= 25) and reads every table value from it:
    value = 1 + max{ n : a profile with w_S < p_S for every S of the family }.
It compares with every "values" and "lower_bounds" entry and with dp_table.json.

Part C (the structure step checked by brute force). For n <= NMAX_BRUTE every 4-colouring
of K_n with exactly two colours on every triangle is enumerated edge by edge, and the set
of profiles is compared with part B's set for that n. This checks the use of the theorem
and the profile rule on small cases without relying on either.

Part D (optional, evidence only). --sat SECONDS: for each recorded value v, an own CNF (one
variable per edge and colour, two-colours-per-triangle clauses, one clause per forbidden
clique, no symmetry breaking) is given to the cadical binary on PATH: satisfiable at v - 1
and unsatisfiable at v, cells in increasing v until the time budget is spent. No proof is
logged or checked, so this is a re-solve, not a certificate check.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from itertools import combinations, product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROB = ROOT / "problems" / "chromatic_gallai_ramsey_cliques"

FAMILY_SETS = {
    "gr3_12": [(0, 1), (0, 2), (1, 2)],
    "gr4_12": [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)],
    "gr4_13": [(1, 2, 3), (0, 2, 3), (0, 1, 3), (0, 1, 2)],
}
FAMILY_COLOURS = {"gr3_12": 3, "gr4_12": 4, "gr4_13": 4}

# all non-empty subsets of {0,1,2,3} as bitmasks 1..15; a profile is (n, w[1], ..., w[15])
MASKS = list(range(1, 16))


def mask_of(colours):
    return sum(1 << c for c in colours)


# ---------------------------------------------------------------- part A

def decode(n, text, t):
    if not isinstance(text, str) or len(text) != n * (n - 1) // 2:
        raise ValueError("colouring length")
    col = [[None] * n for _ in range(n)]
    pos = 0
    for u in range(n):
        for v in range(u + 1, n):
            ch = text[pos]
            pos += 1
            if ch not in "0123"[:t]:
                raise ValueError("bad colour symbol")
            col[u][v] = col[v][u] = int(ch)
    return col


def has_clique(n, col, allowed, size):
    """Is there a set of `size` vertices with every edge coloured in `allowed`?"""
    if size <= 1:
        return n >= size
    nbr = [[v for v in range(n) if v != u and col[u][v] in allowed] for u in range(n)]

    def extend(chosen_count, cands):
        if chosen_count == size:
            return True
        if chosen_count + len(cands) < size:
            return False
        for idx, v in enumerate(cands):
            rest = [w for w in cands[idx + 1:] if col[v][w] in allowed]
            if extend(chosen_count + 1, rest):
                return True
        return False

    del nbr
    return extend(0, list(range(n)))


def check_witness(run):
    fam = run["family"]
    t = FAMILY_COLOURS[fam]
    n = run["n"]
    params = run["params"]
    if type(n) is not int or n < 1 or len(params) != len(FAMILY_SETS[fam]):
        raise ValueError("bad n or params")
    col = decode(n, run["colouring"], t)
    for a, b, c in combinations(range(n), 3):
        if len({col[a][b], col[a][c], col[b][c]}) != 2:
            raise ValueError(f"triangle {a, b, c} is monochromatic or rainbow")
    for s, p in zip(FAMILY_SETS[fam], params):
        if type(p) is not int or p < 2:
            raise ValueError("bad parameter")
        if has_clique(n, col, set(s), p):
            raise ValueError(f"K_{p} in colours {s}")


# ---------------------------------------------------------------- part B

def base_cliques(m, edges):
    """edges: {(i, j): colour}. For each colour mask S, the maximal list of cliques (as index
    tuples) of the base graph restricted to colours in S (all cliques, singletons included)."""
    out = {}
    for s in MASKS:
        cl = []
        for r in range(1, m + 1):
            for q in combinations(range(m), r):
                if all((s >> edges[(i, j)]) & 1 for i, j in combinations(q, 2)):
                    cl.append(q)
        out[s] = cl
    return out


def compose(blocks, cliques):
    n = sum(b[0] for b in blocks)
    w = [n]
    for s in MASKS:
        w.append(max(sum(blocks[i][s] for i in q) for q in cliques[s]))
    return tuple(w)


def uses(profile, colour):
    return profile[1 << colour] >= 2


def all_profiles():
    """Every profile of a Gallai colouring of K_n (n >= 1) in colours 0..3 with no
    monochromatic triangle."""
    single = tuple([1] * 16)
    known = {single}
    join_cl = {a: base_cliques(2, {(0, 1): a}) for a in range(4)}
    p4_cl, c5_cl = {}, {}
    for a in range(4):
        for b in range(4):
            if a == b:
                continue
            # P4 0-1-2-3 in colour a, the complementary path 1-3-0-2 in colour b
            e = {(i, j): b for i, j in combinations(range(4), 2)}
            e[(0, 1)] = e[(1, 2)] = e[(2, 3)] = a
            p4_cl[(a, b)] = base_cliques(4, e)
            if a < b:
                e = {(i, j): (a if (j - i) in (1, 4) else b) for i, j in combinations(range(5), 2)}
                c5_cl[(a, b)] = base_cliques(5, e)
    changed = True
    while changed:
        changed = False
        new = set()
        plist = list(known)
        for a in range(4):
            avoid = [p for p in plist if not uses(p, a)]
            for i, x in enumerate(avoid):
                for y in avoid[i:]:
                    q = compose((x, y), join_cl[a])
                    if q not in known:
                        new.add(q)
        for (a, b), cl in p4_cl.items():
            avoid = [p for p in plist if not uses(p, a) and not uses(p, b)]
            for blocks in product(avoid, repeat=4):
                q = compose(blocks, cl)
                if q not in known:
                    new.add(q)
        for (a, b), cl in c5_cl.items():
            avoid = [p for p in plist if not uses(p, a) and not uses(p, b)]
            for blocks in product(avoid, repeat=5):
                q = compose(blocks, cl)
                if q not in known:
                    new.add(q)
        if new:
            # sanity: a monochromatic triangle would show as w_{c} >= 3
            for q in new:
                assert all(q[1 << c] <= 2 for c in range(4)), "monochromatic triangle generated"
            known |= new
            changed = True
    return known


def table_value(profiles, fam, params):
    t = FAMILY_COLOURS[fam]
    sets = [mask_of(s) for s in FAMILY_SETS[fam]]
    best = 0
    for p in profiles:
        if t == 3 and uses(p, 3):
            continue
        if all(p[s] < q for s, q in zip(sets, params)):
            if p[0] > best:
                best = p[0]
    return best + 1


# ---------------------------------------------------------------- part C

def brute_profiles(n):
    """Profiles of all 4-colourings of K_n with exactly two colours on every triangle."""
    edges = list(combinations(range(n), 2))
    col = [[None] * n for _ in range(n)]
    found = set()
    subsets = [c for r in range(1, n + 1) for c in combinations(range(n), r)]

    def profile():
        w = [n]
        for s in MASKS:
            best = 1
            for sub in subsets:
                if len(sub) > best and all((s >> col[x][y]) & 1 for x, y in combinations(sub, 2)):
                    best = len(sub)
            w.append(best)
        return tuple(w)

    def place(k):
        if k == len(edges):
            found.add(profile())
            return
        u, v = edges[k]
        # symmetry: colourings are taken up to nothing; plain enumeration with pruning
        for c in range(4):
            ok = True
            for x in range(u):          # triangles x-u-v are complete once uv is coloured
                if len({col[x][u], col[x][v], c}) != 2:
                    ok = False
                    break
            if ok:
                col[u][v] = col[v][u] = c
                place(k + 1)
        col[u][v] = col[v][u] = None

    place(0)
    return found


# ---------------------------------------------------------------- part D

def own_cnf(fam, params, n):
    t = FAMILY_COLOURS[fam]
    var = {}
    for e in combinations(range(n), 2):
        for c in range(t):
            var[(e, c)] = len(var) + 1
    cl = []
    for e in combinations(range(n), 2):
        cl.append([var[(e, c)] for c in range(t)])
        for c, d in combinations(range(t), 2):
            cl.append([-var[(e, c)], -var[(e, d)]])
    for tri in combinations(range(n), 3):
        e1, e2, e3 = (tri[0], tri[1]), (tri[0], tri[2]), (tri[1], tri[2])
        for c1 in range(t):
            for c2 in range(t):
                for c3 in range(t):
                    if len({c1, c2, c3}) != 2:
                        cl.append([-var[(e1, c1)], -var[(e2, c2)], -var[(e3, c3)]])
    for s, p in zip(FAMILY_SETS[fam], params):
        outside = [c for c in range(t) if c not in s]
        for sub in combinations(range(n), p):
            cl.append([var[(e, c)] for e in combinations(sub, 2) for c in outside])
    return len(var), cl


def solve(fam, params, n, limit):
    if n == 1:
        return "SAT"
    nv, cl = own_cnf(fam, params, n)
    if any(len(c) == 0 for c in cl):
        return "UNSAT"
    with tempfile.NamedTemporaryFile("w", suffix=".cnf", delete=True) as f:
        f.write(f"p cnf {nv} {len(cl)}\n")
        for c in cl:
            f.write(" ".join(map(str, c)) + " 0\n")
        f.flush()
        r = subprocess.run(["cadical", "-q", "-t", str(max(1, int(limit))), f.name],
                           capture_output=True, text=True)
    return {10: "SAT", 20: "UNSAT"}.get(r.returncode, "UNKNOWN")


# ---------------------------------------------------------------- main

NMAX_BRUTE = 6


def main(argv):
    sat_budget = int(argv[argv.index("--sat") + 1]) if "--sat" in argv else 0
    records = [json.loads((PROB / f).read_text()) for f in ("table3.json", "four_colour.json")]
    ok = True

    t0 = time.time()
    lowers = set()
    for rec in records:
        for run in rec["runs"]:
            if run["kind"] == "lower":
                check_witness(run)
                lowers.add((run["family"], tuple(run["params"]), run["n"]))
    print(f"A: {len(lowers)} witness colourings pass ({int(time.time() - t0)} s)")

    t0 = time.time()
    profiles = all_profiles()
    print(f"B: {len(profiles)} profiles, largest n = {max(p[0] for p in profiles)} "
          f"({int(time.time() - t0)} s)")
    values = [v for rec in records for v in rec["values"]]
    bad = 0
    for v in values:
        mine = table_value(profiles, v["family"], v["params"])
        if mine != v["value"]:
            bad += 1
            print(f"   MISMATCH {v['family']} {v['params']}: recorded {v['value']}, mine {mine}")
        if v["value"] > 2 and (v["family"], tuple(v["params"]), v["value"] - 1) not in lowers:
            bad += 1
            print(f"   no witness at value - 1 for {v}")
    print(f"B: {len(values) - bad} of {len(values)} recorded values agree with the structure programme")
    lbs = [b for rec in records for b in rec.get("lower_bounds", [])]
    for b in lbs:
        mine = table_value(profiles, b["family"], b["params"])
        tag = "equal" if mine == b["at_least"] else ("BELOW" if mine < b["at_least"] else "above")
        if mine < b["at_least"] or (b["family"], tuple(b["params"]), b["at_least"] - 1) not in lowers:
            bad += 1
        print(f"   lower bound {b['family']} {b['params']} >= {b['at_least']}: exact value by "
              f"the structure programme = {mine} ({tag})")
    dp = json.loads((PROB / "dp_table.json").read_text())["cells"]
    dpbad = sum(1 for c in dp if table_value(profiles, c["family"], c["params"]) != c["value"])
    print(f"B: dp_table.json: {len(dp) - dpbad} of {len(dp)} cells agree")
    extra = [("gr4_12", [m] * 6) for m in (2, 3, 4, 5, 6)] + [("gr4_13", [q] * 4) for q in range(2, 12)]
    print("B: diagonals:", ", ".join(f"{f}{p[0]}^{len(p)}={table_value(profiles, f, p)}" for f, p in extra))
    ok &= bad == 0 and dpbad == 0

    t0 = time.time()
    for n in range(1, NMAX_BRUTE + 1):
        bp = brute_profiles(n)
        sp = {p for p in profiles if p[0] == n}
        same = bp == sp
        ok &= same
        print(f"C: n = {n}: brute force {len(bp)} profiles, structure programme {len(sp)}, "
              f"{'equal' if same else 'DIFFERENT'} ({int(time.time() - t0)} s)")

    if sat_budget:
        t0 = time.time()
        done = 0
        for v in sorted(values, key=lambda v: (v["value"], v["family"], v["params"])):
            left = sat_budget - (time.time() - t0)
            if left <= 0:
                break
            lo = solve(v["family"], v["params"], v["value"] - 1, left)
            hi = solve(v["family"], v["params"], v["value"], left) if lo == "SAT" else "-"
            if (lo, hi) == ("SAT", "UNSAT"):
                done += 1
            else:
                print(f"D: {v['family']} {v['params']} = {v['value']}: {lo} / {hi}")
                if "UNKNOWN" not in (lo, hi):
                    ok = False
        print(f"D: {done} of {len(values)} values re-solved (SAT at v - 1, UNSAT at v) "
              f"in {int(time.time() - t0)} s")

    print("RESULT:", "all checks passed" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
