"""Find Schur-free k-colorings of {1, ..., n} with a SAT solver and compute S(k).

Run from the repo root:
    uv run python problems/schur_number_two/search.py             # S(2) and a witness
    uv run python problems/schur_number_two/search.py --write     # also writes witness.json
    uv run python problems/schur_number_two/search.py --colors 3  # S(3) = 13, a sanity check

Encoding: variable v(i, c) means "integer i gets color c". Every integer gets at least one
color, and for every triple x + y = z (x <= y) and every color c, not all of x, y, z get c.
Integer 1 gets color 0, which only breaks the symmetry between colors. A model gives a
coloring (each integer's first true color); UNSAT for n means no Schur-free k-coloring of
{1, ..., n} exists, and then none exists for larger n either, since restricting a
Schur-free coloring to {1, ..., n} keeps it Schur-free.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from pysat.solvers import Solver

WITNESS = Path(__file__).with_name("witness.json")


def schur_triples(n: int) -> list[tuple[int, int, int]]:
    return [(x, y, x + y) for x in range(1, n + 1) for y in range(x, n + 1 - x)]


def find_coloring(n: int, colors: int) -> list[int] | None:
    """A Schur-free coloring of {1, ..., n} (entry i - 1 is the color of i), or None."""

    def var(i: int, c: int) -> int:
        return (i - 1) * colors + c + 1

    with Solver(name="cadical153") as solver:
        if n >= 1:
            solver.add_clause([var(1, 0)])
        for i in range(1, n + 1):
            solver.add_clause([var(i, c) for c in range(colors)])
        for x, y, z in schur_triples(n):
            for c in range(colors):
                solver.add_clause(sorted({-var(x, c), -var(y, c), -var(z, c)}))
        if not solver.solve():
            return None
        true_vars = {lit for lit in solver.get_model() or () if lit > 0}
    return [next(c for c in range(colors) if var(i, c) in true_vars) for i in range(1, n + 1)]


def schur_number(colors: int, limit: int = 200) -> tuple[int, list[int]]:
    """S(colors) and a Schur-free coloring of {1, ..., S(colors)}."""
    witness: list[int] = []
    for n in range(1, limit + 1):
        coloring = find_coloring(n, colors)
        if coloring is None:
            return n - 1, witness
        witness = coloring
    raise RuntimeError(f"every n up to {limit} has a Schur-free {colors}-coloring")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--colors", type=int, default=2)
    parser.add_argument("--write", action="store_true", help=f"write {WITNESS.name}")
    args = parser.parse_args(argv)

    n, coloring = schur_number(args.colors)
    record = {"colors": args.colors, "n": n, "coloring": coloring}
    print(json.dumps(record))
    if args.write:
        WITNESS.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
