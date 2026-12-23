"""Second check of the upper bounds of problems/quadratic_vdw_four_colour (account D, claude-opus-5-6).

    uv run python docs/review-d/quadratic_vdw_upper_check.py

verify.py shows by its own backtracking that [W] has no good 4-colouring. Here the same is asked of a SAT solver
(CaDiCaL 1.9.5 in python-sat) with a formula built from the definition: one variable per integer and colour, a colour
for each integer, no two integers at a distance |e d^2 + f d| alike. The colours of one clique are fixed, which
loses nothing. The solver must also find a colouring of [W - 1], and that colouring is tested. The answers "no colouring" carry no
certificate, so this is a second program agreeing, not a proof.
"""

import sys
from itertools import combinations
from multiprocessing import Pool

from pysat.solvers import Cadical195
from second_checks_held import QUADRATIC

KNOWN = {(1, 1): 97, (2, 1): 49, (3, 1): 33, (2, 7): 25, (1, 7): 49, (2, 9): 29, (1, 9): 57, (3, 7): 41, (3, 11): 17, (1, 0): 58}


def colouring(n, steps):
    """A 4-colouring of 1..n with no two integers alike at a distance in steps, or None."""
    clique = [1]
    for x in range(2, n + 1):
        if len(clique) < 4 and all(x - y in steps for y in clique):
            clique.append(x)
    var = lambda x, c: 4 * (x - 1) + c + 1
    with Cadical195() as solver:
        for x in range(1, n + 1):
            solver.add_clause([var(x, c) for c in range(4)])
            for s in steps:
                if x + s <= n:
                    for c in range(4):
                        solver.add_clause([-var(x, c), -var(x + s, c)])
        for c, x in enumerate(clique):
            solver.add_clause([var(x, c)])
        if not solver.solve():
            return None
        true = {v for v in solver.get_model() if v > 0}
    return [next(c for c in range(4) if var(x, c) in true) for x in range(1, n + 1)]


def job(item):
    (e, f), w = item
    steps = {abs(e * d * d + f * d) for d in range(-w, w + 1)} - {0}
    word = colouring(w - 1, steps)
    good = word is not None and not any(word[x] == word[y] and y - x in steps for x, y in combinations(range(w - 1), 2))
    return e, f, w, good, colouring(w, steps) is None


def main():
    failed = False
    with Pool(6) as pool:
        for e, f, w, below, at in pool.imap(job, [*QUADRATIC.items(), *KNOWN.items()]):
            failed |= not (below and at)
            print(f"{'ok  ' if below and at else 'FAIL'} W({e}x^2 + {f}x; 4) = {w}", flush=True)
    return failed


if __name__ == "__main__":
    sys.exit(main())
