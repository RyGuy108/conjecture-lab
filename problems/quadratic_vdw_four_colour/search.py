"""Find W(e x^2 + f x; 4) by SAT and record a 4-colouring of [W - 1] for each polynomial.

Run from the repo root: uv run python problems/quadratic_vdw_four_colour/search.py

Definition (arXiv:2611.14913, Definition 1.3): W(P; r) is the least N such that every
r-colouring of [N] = {1, ..., N} has distinct u, v of the same colour with |u - v| in
D(P) = {|P(d)| : d in Z, P(d) != 0}. A proper r-colouring of [N] restricts to [N - 1], so W is
the least N for which the graph on [N] (u ~ v when |u - v| in D(P)) has no proper r-colouring.

For each polynomial this tries N = 1, 2, ... with CaDiCaL 1.9.5 (python-sat) until the
instance is unsatisfiable, and records that N and the satisfying colouring of [N - 1] in
result.json. The SAT answer is only the search: verify.py re-checks every colouring and
re-proves each unsatisfiable case by its own exhaustive backtracking, without SAT.
"""

from __future__ import annotations

import json
from pathlib import Path

from pysat.solvers import Solver

COLOURS = 4
RECORD = Path(__file__).with_name("result.json")
SOLVER = "cadical195"

# (e, f, source). `source` says where the value stands in print; nothing here is claimed as new
# (STATEMENT.md, Literature check of 2026-12-24). The first nine are the exact values of
# arXiv:2611.14913 Table 1, recorded to show that this reading of the definition reproduces the
# paper; the next six are the polynomials x^2 + jx for which that paper gives only W <= 97
# (Lemma 4.2) and which O'Neill, Kirkby and Astra published before this search was run.
# Then x^2 (W = 58, known), and further coprime (e, f) with e >= 1, f >= 1, e + f <= 14 whose
# W verify.py re-proves within its time limit with margin (sessions/2026-12-14-ef-sweep.md;
# 5x^2 + 4x, 5x^2 + 6x and 5x^2 + 8x are the slowest and stand in result_slow.json). Coprime
# pairs suffice: W(n P; 4) = n (W(P; 4) - 1) + 1, and D(e x^2 - f x) = D(e x^2 + f x).
TABLE_1 = "reproduces arXiv:2611.14913 Table 1"
ONEILL = "reproduces O'Neill, Kirkby and Astra (25 November 2026), Theorem 2"
SQUARES = "reproduces W(x^2; 4) = 58 (Canakci et al., arXiv:2312.01159)"
HALF = (
    "one-line corollary: O'Neill, Kirkby and Astra (25 November 2026), Theorem 2, "
    "with arXiv:2611.14913 Proposition 2.9"
)
SWEEP = "small computation; no earlier source found by 2026-12-24, no novelty claimed"
POLYNOMIALS: tuple[tuple[int, int, str], ...] = (
    (1, 1, TABLE_1),
    (2, 1, TABLE_1),
    (3, 1, TABLE_1),
    (2, 7, TABLE_1),
    (1, 7, TABLE_1),
    (2, 9, TABLE_1),
    (1, 9, TABLE_1),
    (3, 7, TABLE_1),
    (3, 11, TABLE_1),
    (1, 2, ONEILL),
    (1, 3, ONEILL),
    (1, 4, ONEILL),
    (1, 5, ONEILL),
    (1, 6, ONEILL),
    (1, 8, ONEILL),
    (1, 0, SQUARES),
    *((e, f, HALF if (e, f) in ((2, 3), (2, 5)) else SWEEP) for e, f in (
        (2, 3), (3, 2), (4, 1), (5, 1), (2, 5), (3, 4), (4, 3), (5, 2), (3, 5), (5, 3), (7, 1),
        (4, 5), (7, 3), (9, 1), (1, 10), (3, 8), (4, 7), (1, 11), (5, 7),
        (7, 5), (1, 12), (2, 11), (3, 10), (4, 9), (1, 13), (5, 9),
    )),
)


def differences(e: int, f: int, n: int) -> list[int]:
    """Sorted D(e x^2 + f x) intersected with [1, n - 1] (the distances that occur in [n])."""
    if e < 1:
        raise ValueError("need e >= 1")
    out = set()
    # For |d| > |f| + n: |e d^2 + f d| >= |d| (e |d| - |f|) >= |d| > n, so this range is enough.
    for d in range(-(abs(f) + n + 1), abs(f) + n + 2):
        v = abs(e * d * d + f * d)
        if 0 < v < n:
            out.add(v)
    return sorted(out)


def sat_colouring(n: int, diffs: list[int], k: int = COLOURS) -> list[int] | None:
    """A proper k-colouring of [n] (as colours of 1..n) or None if the SAT solver finds none."""

    def var(i: int, c: int) -> int:
        return i * k + c + 1

    clauses = [[var(i, c) for c in range(k)] for i in range(n)]
    for i in range(n):
        for dd in diffs:
            if i + dd < n:
                clauses.extend([-var(i, c), -var(i + dd, c)] for c in range(k))
    if n:
        clauses.append([var(0, 0)])  # colour symmetry: vertex 1 gets colour 0
    with Solver(name=SOLVER, bootstrap_with=clauses) as s:
        if not s.solve():
            return None
        model = {x for x in s.get_model() if x > 0}
    colouring = [next(c for c in range(k) if var(i, c) in model) for i in range(n)]
    return canonical(colouring)


def canonical(colouring: list[int]) -> list[int]:
    """Rename colours in order of first appearance."""
    names: dict[int, int] = {}
    return [names.setdefault(c, len(names)) for c in colouring]


def find_w(e: int, f: int, k: int = COLOURS) -> tuple[int, list[int]]:
    """(W, colouring of [W - 1]) by trying n = 1, 2, ... in turn."""
    best: list[int] = []
    n = 1
    while True:
        col = sat_colouring(n, differences(e, f, n), k)
        if col is None:
            return n, best
        best = col
        n += 1


def record() -> dict:
    entries = []
    for e, f, source in POLYNOMIALS:
        w, col = find_w(e, f)
        entries.append(
            {"e": e, "f": f, "W": w, "source": source, "colouring": "".join(map(str, col))}
        )
    return {
        "problem": "quadratic_vdw_four_colour",
        "definition": "W(e x^2 + f x; 4): least N such that every 4-colouring of [N] has u != v "
        "of one colour with |u - v| = |e d^2 + f d| != 0 for some integer d "
        "(arXiv:2611.14913, Definition 1.3)",
        "colours": COLOURS,
        "colouring_note": "character i of colouring is the colour (0-3) of the integer i + 1, "
        "for 1 <= i + 1 <= W - 1",
        "entries": entries,
    }


def main() -> int:
    data = record()
    RECORD.write_text(json.dumps(data, indent=1) + "\n")
    for ent in data["entries"]:
        print(f"W({ent['e']}x^2 + {ent['f']}x; 4) = {ent['W']}  [{ent['source']}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
