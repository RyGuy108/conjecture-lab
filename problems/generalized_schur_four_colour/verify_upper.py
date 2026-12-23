"""Check that each recorded SAT refutation was run on the right CNF.

Run from the repo root:
    uv run python problems/generalized_schur_four_colour/verify_upper.py          # upper_bounds.json
    uv run python problems/generalized_schur_four_colour/verify_upper.py PATH

For each run in the record this script rebuilds, with its own code (not search.py), the CNF
whose models are exactly the good 4-colourings of [1, n] for t that also meet value precedence
inside groups of equal t, and checks that its SHA-256 and clause count match the record and
that the record says UNSAT with an LRAT proof accepted by a checker (exit 0, "s VERIFIED").
It does not re-run the solver or the LRAT checker (the proofs are hundreds of MB and stay out
of the repo); RESULT.md gives the commands that regenerate and check them.

CNF layout (DIMACS, variable 4 (i - 1) + c + 1 means "i has colour c"), in this order:
1. for i = 1..n: the clause (i has some colour), then for colours a < b the clause
   (not both a and b);
2. for each colour c (in order 0..3), each non-decreasing tuple x_1 <= ... <= x_m (m = t_c - 1,
   lexicographic order) with y = x_1 + ... + x_m <= n: the clause "not all of the distinct
   values among x_1..x_m, y have colour c", literals in increasing numeric order;
3. for each value of t shared by colours g_0 < g_1 < ... (groups in order of first colour), for
   consecutive g_{k-1}, g_k and i = 1..n: the clause (i not colour g_k, or some j <= i has
   colour g_{k-1}), literals as listed.
A run with "aux": A >= 4 uses, for every colour c with t_c >= A, auxiliary variables instead
of the clauses of step 2 (those colours get no step-2 clauses; the others keep them). After
step 2, for each such colour c in order, with m = t_c - 1 and R_1(j) = the variable of (j, c):
for k = 2..m-1, new variables R_k(j) for j = k..n are numbered 4n + 1, 4n + 2, ... in order of
creation, and for each j0 in the domain of R_{k-1} (increasing) and x = 1..n - j0 there is the
clause {-R_{k-1}(j0), -(x, c), R_k(j0 + x)}; then for each j0 in the domain of R_{m-1} and
x = 1..n - j0 the clause {-R_{m-1}(j0), -(x, c), -(j0 + x, c)}. Each such clause lists its
distinct literals in increasing order. Then step 3. Why this refutes the same colourings: a
good colouring satisfies every clause when R_k(j) is set to "j is a sum of k elements of
colour c"; conversely in any model R_k(j) is true whenever j is such a sum (induction on k), so
the final clauses forbid every solution of L(t_c) in colour c.
The header is "p cnf V C" with V = 4n plus the number of auxiliary variables.
Exact integers only.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("upper_bounds.json")


def tuples(prefix: tuple, lo: int, left: int, k: int):
    """Non-decreasing k-tuples of integers >= lo with sum <= left, after prefix, lexicographic."""
    if k == 0:
        yield prefix
        return
    x = lo
    while x * k <= left:
        yield from tuples(prefix + (x,), x, left - x, k - 1)
        x += 1


def build_cnf(t: list[int], n: int, aux: int = 0) -> tuple[str, int]:
    def v(i, c):
        return 4 * (i - 1) + c + 1
    lines = []
    for i in range(1, n + 1):
        lines.append([v(i, 0), v(i, 1), v(i, 2), v(i, 3)])
        for a in range(4):
            for b in range(a + 1, 4):
                lines.append([-v(i, a), -v(i, b)])
    long_colours = [c for c in range(4) if aux and t[c] >= aux]
    for c in range(4):
        if c in long_colours:
            continue
        for xs in tuples((), 1, n, t[c] - 1):
            y = sum(xs)
            vals = set(xs)
            vals.add(y)
            lines.append(sorted(-v(x, c) for x in vals))
    top = 4 * n
    for c in long_colours:
        m = t[c] - 1
        level = [(j, v(j, c)) for j in range(1, n + 1)]
        for k in range(2, m):
            new_level = []
            for j in range(k, n + 1):
                top += 1
                new_level.append((j, top))
            index = dict(new_level)
            for j0, r in level:
                for x in range(1, n - j0 + 1):
                    lines.append(sorted({-r, -v(x, c), index[j0 + x]}))
            level = new_level
        for j0, r in level:
            for x in range(1, n - j0 + 1):
                lines.append(sorted({-r, -v(x, c), -v(j0 + x, c)}))
    seen = []
    for c in range(4):
        if t[c] in seen:
            continue
        seen.append(t[c])
        grp = [d for d in range(4) if t[d] == t[c]]
        for k in range(1, len(grp)):
            prev, cur = grp[k - 1], grp[k]
            for i in range(1, n + 1):
                lines.append([-v(i, cur)] + [v(j, prev) for j in range(1, i + 1)])
    text = f"p cnf {top} {len(lines)}\n" + "".join(
        " ".join(str(x) for x in cl) + " 0\n" for cl in lines)
    return text, len(lines)


def check_run(run) -> str | None:
    t, n = run.get("t"), run.get("n")
    if not (isinstance(t, list) and len(t) == 4 and all(type(x) is int and x >= 3 for x in t)):
        return f"bad t {t!r}"
    if not (type(n) is int and n >= 1):
        return f"bad n {n!r}"
    if run.get("result") != "UNSAT":
        return "result is not UNSAT"
    if run.get("symmetry_breaking") is not True:
        return "symmetry_breaking must be true (the layout above includes it)"
    if run.get("checker_exit") != 0 or not str(run.get("checker_out", "")).startswith("s VERIFIED"):
        return "no LRAT proof accepted by a checker"
    if not (isinstance(run.get("lrat_sha256"), str) and len(run["lrat_sha256"]) == 64):
        return "missing lrat_sha256"
    aux = run.get("aux", 0)
    if not (type(aux) is int and (aux == 0 or aux >= 4)):
        return f"bad aux {aux!r}"
    text, count = build_cnf(t, n, aux)
    if count != run.get("clauses"):
        return f"clause count {count} != recorded {run.get('clauses')}"
    sha = hashlib.sha256(text.encode("ascii")).hexdigest()
    if sha != run.get("cnf_sha256"):
        return f"CNF SHA-256 {sha} != recorded {run.get('cnf_sha256')}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        print(f"verify_upper.py: cannot read {path}: {e}", file=sys.stderr)
        return 1
    runs = data.get("runs") if isinstance(data, dict) else None
    if not isinstance(runs, list) or not runs:
        print("verify_upper.py: no runs", file=sys.stderr)
        return 1
    for k, run in enumerate(runs):
        err = check_run(run) if isinstance(run, dict) else "run is not an object"
        if err:
            print(f"verify_upper.py: run {k}: {err}", file=sys.stderr)
            return 1
        enc = f" (auxiliary encoding for t >= {run['aux']})" if run.get("aux") else ""
        print(f"S(4; {','.join(map(str, run['t']))}): CNF{enc} at n = {run['n']} rebuilt, "
              f"{run['clauses']} clauses, SHA-256 matches; recorded UNSAT with checked LRAT")
    for run in runs:
        print(f"CLAIM: S(4;{','.join(map(str, run['t']))}) <= {run['n']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
