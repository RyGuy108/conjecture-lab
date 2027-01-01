"""Write result.json: the two-colour Rado numbers of Dwivedi and Tripathi's equations on the boxes of the record.

Run from the repo root:
    uv run python problems/rado_numbers_dwivedi_tripathi/search.py [OUT] [--small]

For each case of (E) x_1 + ... + x_k + a w + d = z (STATEMENT.md) the script takes N from the formula, writes the
colouring of PROOF.md, section 1, on [1, N-1], and asks CaDiCaL (python-sat) two questions: is the colouring a model
of the clauses for [1, N-1] (it must be), and are the clauses for [1, N] unsatisfiable (they must be). A SAT answer is
evidence only; verify.py re-checks everything with its own complete search and no solver.

Encoding: variable v (1 <= v <= n) is true when chi(v) = 1. For k = 1 every solution (x, w, z) gives two clauses
forbidding it in either colour. For k >= 2 auxiliary variables s(colour, j, u) say "u is a sum of j elements of that
colour"; clauses force s(colour, j, u + e) whenever s(colour, j-1, u) and e has that colour, and forbid s(colour, k, u)
together with w and u + a w + d of that colour. Any colouring with no monochromatic solution satisfies them with the
true sums, and a model gives such a colouring, because s can only be forced up. For c > 0 (d < 0) the sums run
up to n - d, since z = u + a w + d can then lie in [1, n] with u > n.

The cases with c > 0 and a < m (positive_c; PROOF.md, section 6) have no formula: for each the script finds the least
n whose clauses with chi(1) = 0 are UNSAT and records a model of the clauses of [1, n - 1] as the colouring.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from pysat.solvers import Cadical153

HERE = Path(__file__).parent
SOURCE = (
    "Dwivedi and Tripathi, INTEGERS 20 (2020) #A36, p. 10, Conjecture 1; INTEGERS 22 (2022) #A90, p. 11, "
    "Conjecture 1"
)
FULL = {"three": (6, 8), "m": (6, 5, 4), "extra": [(7, 4, -2), (3, 4, -6), (7, 4, -6), (6, 5, -2), (4, 7, -2)],
        "positive": (6, 6)}
SMALL = {"three": (3, 3), "m": (4, 3, 2), "extra": [(3, 4, -6)], "positive": (4, 4)}
OBSTRUCTED_TO = 400


def nu2(n: int) -> int:
    if n == 0:
        return 10**9
    v, n = 0, abs(n)
    while n % 2 == 0:
        n, v = n // 2, v + 1
    return v


def clauses(k: int, a: int, d: int, n: int) -> list[list[int]]:
    out: list[list[int]] = []
    if k == 1:
        for x in range(1, n + 1):
            w = 1
            while w <= n and x + a * w + d <= n:
                z = x + a * w + d
                if z >= 1:
                    lits = sorted({x, w, z})
                    out.append(lits)
                    out.append([-v for v in lits])
                w += 1
        return out
    top = n
    most = n + max(0, -d)  # the largest k-fold sum that can still give z <= n (d < 0 when c > 0)

    def fresh() -> int:
        nonlocal top
        top += 1
        return top

    for sign in (1, -1):  # sign 1: colour 1 (variable true); sign -1: colour 0
        level = {u: sign * u for u in range(1, n + 1)}  # literal meaning "u is a 1-fold sum"
        for j in range(2, k + 1):
            nxt: dict[int, int] = {}
            for u, lit in level.items():
                for e in range(1, min(n, most - u) + 1):
                    t = u + e
                    if t not in nxt:
                        nxt[t] = fresh()
                    out.append([-lit, -sign * e, nxt[t]])
            level = nxt
        for u, lit in level.items():
            w = 1
            while w <= n and u + a * w + d <= n:
                if u + a * w + d >= 1:
                    out.append([-lit, -sign * w, -sign * (u + a * w + d)])
                w += 1
    return out


def lower(k: int, a: int, d: int) -> list[list[int]]:
    s = k + a
    t = s - 1 + d
    return [[1, t, 0], [t + 1, (s + 1) * t, 1], [(s + 1) * t + 1, (s + 2) * t, 0]]


def confirmed(k: int, a: int, d: int, n: int) -> bool:
    """the colouring of PROOF.md, section 1, satisfies the clauses of [1, n-1], and those of [1, n] are UNSAT"""
    runs = lower(k, a, d)
    assert runs[-1][1] == n - 1
    model = [v if runs[1][0] <= v <= runs[1][1] else -v for v in range(1, n)]
    with Cadical153(bootstrap_with=clauses(k, a, d, n - 1)) as solver:
        colourable = solver.solve(assumptions=model)
    with Cadical153(bootstrap_with=clauses(k, a, d, n) + [[-1]]) as solver:
        unsat = not solver.solve()
    return colourable and unsat


def case3(a: int, c: int) -> dict:
    n = (a + 3) * (a - c) + 1
    assert confirmed(1, a, -c, n), (a, c)
    return {"a": a, "c": c, "N": n, "colouring": lower(1, a, -c)}


def case_m(a: int, m: int, c: int) -> dict:
    n = (a + m) * (a + m - c - 3) + 1
    assert confirmed(m - 2, a, -c, n), (a, m, c)
    return {"a": a, "m": m, "c": c, "N": n, "colouring": lower(m - 2, a, -c)}


def runs_of(model: list[int], n: int) -> list[list[int]]:
    colours = [1 if v in model else 0 for v in range(1, n + 1)]
    out: list[list[int]] = []
    for v, colour in enumerate(colours, start=1):
        if out and out[-1][2] == colour:
            out[-1][1] = v
        else:
            out.append([v, v, colour])
    return out


def case_pos(a: int, m: int, c: int) -> dict:
    """the least n for which the clauses of [1, n] with chi(1) = 0 are UNSAT, and a model for [1, n - 1]"""
    k, d = m - 2, -c
    n = 1
    while True:
        with Cadical153(bootstrap_with=clauses(k, a, d, n) + [[-1]]) as solver:
            if not solver.solve():
                break
        n += 1
    runs: list[list[int]] = []
    if n > 1:
        with Cadical153(bootstrap_with=clauses(k, a, d, n - 1) + [[-1]]) as solver:
            assert solver.solve()
            model = [v for v in solver.get_model() if 0 < v <= n - 1]
        runs = runs_of(model, n - 1)
    return {"a": a, "m": m, "c": c, "N": n, "colouring": runs}


def build(spec: dict) -> dict:
    a3, d3 = spec["three"]
    mm, am, dm = spec["m"]
    three = [case3(a, -d) for a in range(1, a3 + 1) for d in range(0, d3 + 1) if nu2(a) <= nu2(d)]
    box = [
        case_m(a, m, -d)
        for m in range(4, mm + 1)
        for a in range(1, am + 1)
        for d in range(0, dm + 1)
        if (d * (a + m)) % 2 == 0
    ]
    extra = [case_m(a, m, c) for a, m, c in spec["extra"]]
    pm, pc = spec["positive"]
    positive = [
        case_pos(a, m, c)
        for m in range(4, pm + 1)
        for a in range(1, m)
        for c in range(1, pc + 1)
        if (c * (a + m)) % 2 == 0
    ]
    return {
        "problem": "rado_numbers_dwivedi_tripathi",
        "source": SOURCE,
        "three_variable": {"equation": "x1 + a x2 - x3 = c", "a_max": a3, "d_max": d3, "cases": three},
        "m_variable": {
            "equation": "x1 + ... + x(m-2) + a x(m-1) - xm = c",
            "m_max": mm,
            "a_max": am,
            "d_max": dm,
            "cases": box,
            "extra": extra,
        },
        "positive_c": {
            "equation": "x1 + ... + x(m-2) + a x(m-1) - xm = c",
            "m_max": pm,
            "c_max": pc,
            "cases": positive,
        },
        "obstructed_checked_to": OBSTRUCTED_TO,
    }


def main(argv: list[str]) -> int:
    small = "--small" in argv
    rest = [x for x in argv if x != "--small"]
    out = Path(rest[0]) if rest else HERE.joinpath("result.json")
    record = build(SMALL if small else FULL)
    out.write_text(json.dumps(record, indent=1) + "\n")
    print(f"wrote {out}: {len(record['three_variable']['cases'])} three-variable cases, "
          f"{len(record['m_variable']['cases']) + len(record['m_variable']['extra'])} m-variable cases, "
          f"{len(record['positive_c']['cases'])} cases with c > 0 and a < m")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
