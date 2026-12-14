"""SAT search for 2-colourings of ordered K_N with no red K_a and no blue P_b^alt.

Run from the repo root, for example:
    uv run python problems/ordered_ramsey_alt_paths/search.py 3 7 14      # expect SAT
    uv run python problems/ordered_ramsey_alt_paths/search.py 3 7 15      # expect UNSAT

Vertices are 0..N-1 in their natural order. Variable x(i, j) (i < j) is true when the edge
{i, j} is BLUE. P_b^alt has vertex sequence 0, b-1, 1, b-2, 2, ... (STATEMENT.md shifted by
one).

Two encodings of "no blue P_b^alt":
- direct: one clause per increasing b-tuple (the encoding of arXiv:2604.16188);
- dp (default): auxiliary variables by interval dynamic programming. For 3 <= m <= b let
  A_m(i, j) mean "some blue alternating path on m vertices, all in [i, j], starts at one end
  of [i, j] and goes next to the other end". Level b starts at the left end (that is
  P_b^alt), level b-1 at the right end, and so on, alternating; A_2(i, j) = x(i, j).
  Clauses (only the direction "structure present => aux true" is needed):
    left-start level m:  x(i,j) and A_{m-1}(k, j) => A_m(i, j)   for i < k < j
    right-start level m: x(i,j) and A_{m-1}(i, k) => A_m(i, j)   for i < k < j
  and at the top level m = b the head is dropped (A_b must be false). A colouring with no
  blue P_b^alt extends to a model by giving each A_m its intended meaning; a model's
  x-part has no blue P_b^alt by induction on m. So the dp CNF is satisfiable iff a good
  colouring exists. verify_unsat.py rebuilds this CNF independently.
"""

from __future__ import annotations

import itertools
import json
import sys
import time
from pathlib import Path


def alt_path_edges(b: int) -> list[tuple[int, int]]:
    seq = []
    lo, hi = 0, b - 1
    while lo <= hi:
        seq.append(lo)
        if lo != hi:
            seq.append(hi)
        lo += 1
        hi -= 1
    return [tuple(sorted((seq[k], seq[k + 1]))) for k in range(b - 1)]


class CNF:
    def __init__(self, n: int):
        self.n = n
        self.var: dict[tuple[int, int], int] = {}
        for i in range(n):
            for j in range(i + 1, n):
                self.var[(i, j)] = len(self.var) + 1
        self.nv = len(self.var)
        self.clauses: list[list[int]] = []

    def new(self) -> int:
        self.nv += 1
        return self.nv

    def x(self, i: int, j: int) -> int:
        return self.var[(i, j)]


def build(n: int, a: int, b: int, enc: str = "dp") -> CNF:
    """CNF satisfiable iff some colouring of ordered K_n has no red K_a and no blue P_b^alt."""
    f = CNF(n)
    for S in itertools.combinations(range(n), a):  # no red K_a
        f.clauses.append([f.x(S[p], S[q]) for p, q in itertools.combinations(range(a), 2)])
    if enc == "direct":
        E = alt_path_edges(b)
        for S in itertools.combinations(range(n), b):
            f.clauses.append([-f.x(S[p], S[q]) for p, q in E])
        return f
    assert enc == "dp"
    prev = {(i, j): f.x(i, j) for i in range(n) for j in range(i + 1, n)}
    for m in range(3, b + 1):
        left = (b - m) % 2 == 0
        top = m == b
        cur = {}
        for i in range(n):
            for j in range(i + m - 1, n):
                head = None if top else f.new()
                for k in range(i + 1, j):
                    sub = (k, j) if left else (i, k)
                    if sub[1] - sub[0] + 1 < m - 1:
                        continue
                    cl = [-f.x(i, j), -prev[sub]]
                    if head is not None:
                        cl.append(head)
                    f.clauses.append(cl)
                if head is not None:
                    cur[(i, j)] = head
        prev = cur
    return f


def write_dimacs(f: CNF, path: Path) -> None:
    with open(path, "w") as out:
        out.write(f"p cnf {f.nv} {len(f.clauses)}\n")
        for c in f.clauses:
            out.write(" ".join(map(str, c)) + " 0\n")


def red_edges(f: CNF, model: list[int]) -> list[list[int]]:
    pos = set(l for l in model if l > 0)
    return [[i, j] for (i, j), v in f.var.items() if v not in pos]


def solve(n: int, a: int, b: int, enc: str = "dp", solver: str = "cadical195",
          extra: list[list[int]] | None = None):
    from pysat.solvers import Solver

    f = build(n, a, b, enc)
    t = time.time()
    with Solver(name=solver, bootstrap_with=f.clauses + (extra or [])) as s:
        ok = s.solve()
        model = s.get_model() if ok else None
    dt = time.time() - t
    return ok, (red_edges(f, model) if ok else None), dt, f


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    a, b, n = (int(v) for v in args[:3])
    enc = args[3] if len(args) > 3 else "dp"
    solver = args[4] if len(args) > 4 else "cadical195"
    ok, red, dt, f = solve(n, a, b, enc, solver)
    print(f"a={a} b={b} N={n} enc={enc} solver={solver} vars={f.nv} clauses={len(f.clauses)} "
          f"{'SAT' if ok else 'UNSAT'} {dt:.1f}s", flush=True)
    if ok:
        out = Path(f"colouring_K{a}_P{b}_N{n}.json")
        out.write_text(json.dumps({"a": a, "b": b, "n": n, "red_edges": red}) + "\n")
        print("wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
