"""Search tools for ordered Ramsey numbers of the orderings of K4 minus an edge.

Run from the repo root:
    uv run python problems/ordered_ramsey_k4_minus_edge/search.py solve D14 D14 14
    uv run python problems/ordered_ramsey_k4_minus_edge/search.py cnf D14 D14 15 OUT.cnf
    uv run python problems/ordered_ramsey_k4_minus_edge/search.py cubes D14 15 OUTDIR
    uv run python problems/ordered_ramsey_k4_minus_edge/search.py cubes D13 D24 15 OUTDIR
    uv run python problems/ordered_ramsey_k4_minus_edge/search.py record OUT.json

D<ab> (1 <= a < b <= 4) is the ordered graph on positions 1 < 2 < 3 < 4 with every edge except
{a, b}. R_ord(H1, H2) is the least N such that every red/blue colouring of the ordered K_N has a
red copy of H1 or a blue copy of H2 (vertices in the same order).

The CNF for (H1, H2, N): variable x(i, j) for 0 <= i < j < N is 1 + the rank of (i, j) in
lexicographic order (true = red). For every 4-subset t_0 < t_1 < t_2 < t_3 in lexicographic
order, two clauses: "not all edges of H1 on t red" (negated literals), then "not all edges of
H2 on t blue" (positive literals), each over the pattern edges in lexicographic order. When
H1 = H2 the unit clause x(0, 1) follows (colour swap). A cube adds unit clauses on the split
edges after that. The solver here is python-sat's CaDiCaL; the UNSAT proofs in unsat.json were
made with the CaDiCaL binary (see RESULT.md), this file only rebuilds their CNFs.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

ORDERINGS = [f"D{a}{b}" for a in range(1, 5) for b in range(a + 1, 5)]

# Split edges (0-based vertices) for every cube-and-conquer proof here (R_ord(D14) <= 15 and
# the five slow off-diagonal pairs).
SPLIT_D14_15 = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 3), (2, 4)]


def pattern(name: str) -> list[tuple[int, int]]:
    """Edges of D<ab> as 0-based position pairs in lexicographic order."""
    a, b = int(name[1]) - 1, int(name[2]) - 1
    return [(p, q) for p in range(4) for q in range(p + 1, 4) if (p, q) != (a, b)]


def var(i: int, j: int, n: int) -> int:
    return i * n - i * (i + 1) // 2 + (j - i)


def clauses(h1: str, h2: str, n: int, units=()) -> list[list[int]]:
    p1, p2 = pattern(h1), pattern(h2)
    out = []
    for t in itertools.combinations(range(n), 4):
        out.append([-var(t[p], t[q], n) for p, q in p1])
        out.append([var(t[p], t[q], n) for p, q in p2])
    if h1 == h2:
        out.append([var(0, 1, n)])
    out.extend([u] for u in units)
    return out


def dimacs(h1: str, h2: str, n: int, units=()) -> str:
    cl = clauses(h1, h2, n, units)
    return f"p cnf {n * (n - 1) // 2} {len(cl)}\n" + "".join(
        " ".join(map(str, c)) + " 0\n" for c in cl)


def cube_units(m: int, n: int, split=SPLIT_D14_15) -> list[int]:
    """Cube number m: bit t of m set means split edge t is red."""
    return [var(i, j, n) if (m >> t) & 1 else -var(i, j, n) for t, (i, j) in enumerate(split)]


def solve(h1: str, h2: str, n: int) -> tuple[bool, list[list[int]]]:
    """Return (satisfiable, red edges as 1-based pairs) for the CNF of (h1, h2, n)."""
    from pysat.solvers import Cadical195

    with Cadical195(bootstrap_with=clauses(h1, h2, n)) as s:
        if not s.solve():
            return False, []
        model = set(l for l in s.get_model() if l > 0)
    return True, [[i + 1, j + 1] for i in range(n) for j in range(i + 1, n)
                  if var(i, j, n) in model]


# Lower bounds recorded in result.json: (H1, H2, n) with a colouring of ordered K_n.
LOWER = [("D12", "D12", 11), ("D13", "D13", 13), ("D14", "D14", 14), ("D23", "D23", 12),
         ("D24", "D24", 13), ("D34", "D34", 11), ("D13", "D14", 14)]

# Off-diagonal values R_ord(H1, H2) for the nine pairs up to reflection (2026-12-23); every
# other pair of distinct orderings is the mirror image of one of these.
OFF_DIAGONAL = {("D12", "D13"): 14, ("D12", "D14"): 14, ("D12", "D23"): 13,
                ("D12", "D24"): 14, ("D12", "D34"): 13, ("D13", "D14"): 15,
                ("D13", "D23"): 14, ("D13", "D24"): 15, ("D14", "D23"): 14}
MIRROR = {"D12": "D34", "D34": "D12", "D13": "D24", "D24": "D13", "D14": "D14", "D23": "D23"}
LOWER += [(h1, h2, v - 1) for (h1, h2), v in OFF_DIAGONAL.items() if (h1, h2) != ("D13", "D14")]
LOWER += [(MIRROR[h1], MIRROR[h2], v - 1) for (h1, h2), v in OFF_DIAGONAL.items()
          if {MIRROR[h1], MIRROR[h2]} != {h1, h2}]


def record(path: Path) -> None:
    entries = []
    for h1, h2, n in LOWER:
        ok, red = solve(h1, h2, n)
        assert ok, (h1, h2, n)
        entries.append({"red_avoids": h1, "blue_avoids": h2, "n": n,
                        "claim": f"R_ord({h1}, {h2}) >= {n + 1}", "red_edges": red})
    path.write_text('{"lower_bounds": [\n' + ",\n".join(json.dumps(e) for e in entries)
                    + "\n]}\n")


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else ""
    if cmd == "solve":
        h1, h2, n = argv[1], argv[2], int(argv[3])
        ok, red = solve(h1, h2, n)
        print("SAT" if ok else "UNSAT", red if ok else "")
    elif cmd == "cnf":
        Path(argv[4]).write_text(dimacs(argv[1], argv[2], int(argv[3])))
    elif cmd == "cubes":
        # cubes H N OUTDIR (diagonal) or cubes H1 H2 N OUTDIR
        h1, h2 = argv[1], (argv[2] if len(argv) == 5 else argv[1])
        n, out = int(argv[-2]), Path(argv[-1])
        out.mkdir(parents=True, exist_ok=True)
        for m in range(2 ** len(SPLIT_D14_15)):
            (out / f"c{m:04d}.cnf").write_text(dimacs(h1, h2, n, cube_units(m, n)))
    elif cmd == "record":
        record(Path(argv[1]))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
