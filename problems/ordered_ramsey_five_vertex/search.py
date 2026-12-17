"""Search for 2-colourings of ordered K_n with no monochromatic copy of a 5-vertex ordered graph
from Table 7 of arXiv:2511.04364, and write the CNF used for upper bounds.

    uv run python problems/ordered_ramsey_five_vertex/search.py ROW N [OUT.json] [SEED.json]

ROW is a Table 7 row id in PATTERNS. Prints SAT/UNSAT; on SAT writes a lower-bound record
(the format verify.py reads) to OUT.json. SEED.json, a record for n - 1 or fewer vertices,
is used only as phase hints (new vertices appended at the end).

CNF (vertices 0..n-1; variable x(i,j), i < j, is 1 + the rank of (i,j) in lexicographic
order; true = red): for each 5-subset t_1 < ... < t_5 in lexicographic order, the clause
OR_k x(t_a, t_b) and then the clause OR_k -x(t_a, t_b), over the pattern edges (a, b) in the
order listed in PATTERNS (no monochromatic copy); last, the unit clause x(0, 1) (edge {1, 2}
red), which loses nothing because swapping the two colours maps good colourings to good
colourings.
"""

from __future__ import annotations

import itertools
import json
import sys
import time
from pathlib import Path

# Table 7 rows (ids as in the authors' code, github.com/DanielBrosch/Ramsey,
# OrderedRamsey-Table-7/Lower/ordered_ramsey.jl): edges on positions 1..5.
PATTERNS = {
    1: [(1, 2), (1, 3), (2, 4), (3, 5)],          # path P5, permutation [5,3,1,2,4]
    5: [(1, 2), (1, 3), (2, 4), (3, 5), (4, 5)],  # cycle C5, permutation [1,3,5,4,2]
    6: [(1, 2), (1, 3), (2, 3), (2, 5), (3, 4), (4, 5)],  # house, permutation [1,2,5,4,3]
    7: [(1, 2), (2, 3), (2, 4), (2, 5)],          # star K_{1,4}, permutation [2,1,3,4,5]
}


def edge_index(n: int) -> dict[tuple[int, int], int]:
    return {e: k + 1 for k, e in enumerate(itertools.combinations(range(n), 2))}


def build(n: int, row: int) -> tuple[int, list[list[int]]]:
    var = edge_index(n)
    pat = PATTERNS[row]
    clauses: list[list[int]] = []
    for t in itertools.combinations(range(n), 5):
        lits = [var[t[a - 1], t[b - 1]] for a, b in pat]
        clauses.append(lits)
        clauses.append([-v for v in lits])
    clauses.append([var[0, 1]])
    return len(var), clauses


def write_dimacs(nvars: int, clauses: list[list[int]], path: Path) -> None:
    with open(path, "w") as f:
        f.write(f"p cnf {nvars} {len(clauses)}\n")
        for c in clauses:
            f.write(" ".join(map(str, c)) + " 0\n")


def solve(n: int, row: int, phases: list[int] | None = None):
    from pysat.solvers import Solver

    nvars, clauses = build(n, row)
    with Solver(name="cadical195", bootstrap_with=clauses) as s:
        if phases:
            s.set_phases(phases)
        if not s.solve():
            return False, None
        model = set(v for v in s.get_model() if v > 0)
    var = edge_index(n)
    red = sorted([i + 1, j + 1] for (i, j), v in var.items() if v in model)
    return True, red


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    row, n = int(args[0]), int(args[1])
    phases = None
    if len(args) > 3:
        seed = json.loads(Path(args[3]).read_text())["lower_bounds"][0]
        var = edge_index(n)
        red = {tuple(e) for e in seed["red_edges"]}
        m = seed["n"]
        phases = [var[i, j] if (i + 1, j + 1) in red else -var[i, j]
                  for i in range(m) for j in range(i + 1, m)]
    t0 = time.time()
    ok, red = solve(n, row, phases)
    print("SAT" if ok else "UNSAT", f"row {row} n {n} ({time.time() - t0:.1f} s)")
    if ok and len(args) > 2:
        rec = {"lower_bounds": [{"row": row, "n": n, "claim": f"R_ord(G{row}) >= {n + 1}",
                                 "red_edges": red}]}
        Path(args[2]).write_text(json.dumps(rec) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
