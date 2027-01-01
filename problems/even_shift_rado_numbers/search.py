"""Compute R^e_0(a,b) for all 2 <= a <= b with a + b even and a + b <= S, and write the record.

    uv run python problems/even_shift_rado_numbers/search.py [OUT] [--s S] [--lower L]

Method (not the one verify.py uses): a SAT solver (python-sat, CaDiCaL 1.5.3) on the not-all-equal clauses of the
triples a x + b y = z in [1, n] (variable i true when chi(i) = 1), one call for each possible first 1:
  * at n = N = a s (s-1) + b and every odd c with 3 <= c <= s-1, the colouring 0 on [1, c-1], 1 at c is fixed
    and the solver must answer unsatisfiable; a first 1 at c >= s+1, or none, is refuted by (1, 1, s) directly;
  * at n = N - 1 the colouring of PROOF.md, section 1, is built, checked against every triple with numpy, and
    checked to lie in the even shift; it is recorded as runs [first, last, colour].
The solver's answers are evidence only: verify.py re-derives both halves by its own exhaustive search. With --lower L
the colouring is checked (numpy) for every pair with a + b <= L as well; those are not recorded one by one.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from pysat.solvers import Solver

HERE = Path(__file__).parent


def formula_n(a: int, b: int) -> int:
    s = a + b
    return a * s * (s - 1) + b


def colouring(a: int, b: int) -> np.ndarray:
    """index 0 unused; the colouring of [1, N-1] of PROOF.md, section 1"""
    s = a + b
    n = formula_n(a, b) - 1
    chi = np.zeros(n + 1, dtype=np.int8)
    chi[s - 1 : s * (s - 1)] = 1
    return chi


def runs(chi: np.ndarray) -> list[list[int]]:
    out: list[list[int]] = []
    for i in range(1, len(chi)):
        c = int(chi[i])
        if out and out[-1][2] == c:
            out[-1][1] = i
        else:
            out.append([i, i, c])
    return out


def colouring_ok(a: int, b: int, chi: np.ndarray) -> bool:
    n = len(chi) - 1
    if chi[1] != 0:
        return False
    r = runs(chi)
    if any(c == 0 and (last - first + 1) % 2 for first, last, c in r[:-1]):
        return False
    for x in range(1, n + 1):
        ys = np.arange(1, (n - a * x) // b + 1)
        if len(ys) == 0:
            break
        zs = a * x + b * ys
        same = (chi[ys] == chi[x]) & (chi[zs] == chi[x])
        if same.any():
            return False
    return True


def clauses(a: int, b: int, n: int) -> list[list[int]]:
    out = []
    for x in range(1, n + 1):
        for y in range(1, (n - a * x) // b + 1):
            t = sorted({x, y, a * x + b * y})
            out.append(t)
            out.append([-v for v in t])
    return out


def unsat_every_odd_first_one(a: int, b: int, n: int) -> bool:
    s = a + b
    with Solver(name="cadical153", bootstrap_with=clauses(a, b, n)) as solver:
        for c in range(3, s, 2):
            if solver.solve(assumptions=[-i for i in range(1, c)] + [c]):
                return False
    return True


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out, smax, lmax = HERE / "result.json", 26, 40
    rest = list(args)
    while rest:
        arg = rest.pop(0)
        if arg == "--s":
            smax = int(rest.pop(0))
        elif arg == "--lower":
            lmax = int(rest.pop(0))
        else:
            out = Path(arg)
    pairs = []
    for s in range(4, smax + 1, 2):
        for a in range(2, s // 2 + 1):
            b = s - a
            n = formula_n(a, b)
            chi = colouring(a, b)
            if not colouring_ok(a, b, chi):
                print(f"({a},{b}): the colouring of [1,{n - 1}] fails")
                return 1
            if not unsat_every_odd_first_one(a, b, n):
                print(
                    f"({a},{b}): a colouring of [1,{n}] avoids monochromatic solutions"
                )
                return 1
            pairs.append({"a": a, "b": b, "N": n, "colouring": runs(chi)})
            print(f"R^e_0({a},{b}) = {n}", flush=True)
    for s in range(smax + 2, lmax + 1, 2):
        for a in range(2, s // 2 + 1):
            if not colouring_ok(a, s - a, colouring(a, s - a)):
                print(f"({a},{s - a}): the colouring fails")
                return 1
    record = {
        "problem": "even_shift_rado_numbers",
        "equation": "a x + b y = z",
        "source": "B. Hopkins, Introducing shift-constrained Rado numbers, INTEGERS 21A (2021) A16, p. 12",
        "s_max": smax,
        "lower_s_max": lmax,
        "pairs": pairs,
    }
    Path(out).write_text(json.dumps(record, indent=1) + "\n")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
