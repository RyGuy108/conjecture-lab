"""Reviewer's check of the corrected third point of "Dead ends" in problems/even_shift_rado_numbers/RESULT.md:
"For c <= a the longest colouring with first 1 at c is not a s c + b - 1 (as it is in case A, for c > b')".

Imports nothing from problems/. A SAT solver (python-sat) only PROPOSES colourings; every colouring it returns is
checked here by plain loops over all triples, so each "a colouring exists" below is exact. The answers
"no colouring" are the solver's word only and are printed as evidence (the proof's case A covers them).

 1. case A (c > b'), all pairs with a + b <= 12 and every c in (b', s-1]: a colouring of [1, a s c + b - 1] with
    0 on [1, c-1], 1 at c and no monochromatic triple exists; the solver finds none of [1, a s c + b].
 2. outside case A the length a s c + b - 1 is passed: (3, 11) with c = 5 (c > a, the old wording) and (5, 19)
    with c = 3 (c <= a) have such a colouring of [1, a s c + b].
Exit code 1 on any failure.
"""

import sys
from math import gcd

from pysat.solvers import Cadical153

CHECKS = 0
FAIL = []


def ok(cond: bool, what: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAIL.append(what)
        print("FAIL:", what)


def triples(a: int, b: int, n: int):
    for x in range(1, n + 1):
        if a * x + b > n:
            break
        for y in range(1, (n - a * x) // b + 1):
            yield x, y, a * x + b * y


def propose(a: int, b: int, n: int, c: int):
    """a colouring of [1, n] (list, index 0 unused) with 0 on [1, c-1], 1 at c, as the solver proposes it, or None"""
    with Cadical153() as sol:
        for i in range(1, c):
            sol.add_clause([-i])
        sol.add_clause([c])
        for x, y, z in triples(a, b, n):
            lits = sorted({x, y, z})
            sol.add_clause(lits)
            sol.add_clause([-v for v in lits])
        if not sol.solve():
            return None
        model = sol.get_model()
    true = {v for v in model if v > 0}  # a position in no triple is not in the model; it gets colour 0
    return [None] + [1 if i in true else 0 for i in range(1, n + 1)]


def valid(a: int, b: int, n: int, c: int, chi) -> bool:
    """plain check: length, first 1 at c, no monochromatic triple"""
    if chi is None or len(chi) != n + 1:
        return False
    if any(chi[i] != 0 for i in range(1, c)) or chi[c] != 1:
        return False
    return all(not (chi[x] == chi[y] == chi[z]) for x, y, z in triples(a, b, n))


def main() -> int:
    cases = 0
    unsat = 0
    for b in range(2, 11):
        for a in range(2, b + 1):
            s = a + b
            if s % 2 or s > 12:
                continue
            b1 = b // gcd(a, b)
            for c in range(b1 + 1, s):
                top = a * s * c + b - 1
                ok(valid(a, b, top, c, propose(a, b, top, c)), f"case A: colouring of [1, {top}] for ({a},{b}), c={c}")
                cases += 1
                if propose(a, b, top + 1, c) is None:
                    unsat += 1
    ok(cases > 0, "case A was reached")
    ok(unsat == cases, f"the solver finds no colouring one longer in {unsat} of {cases} cases (evidence)")
    print(f"1. case A, a + b <= 12: {cases} pairs (a, b, c); a colouring of length a s c + b - 1 exists in each "
          f"(checked by plain loops); the solver finds none of length a s c + b in {unsat} of them")
    for a, b, c in ((3, 11, 5), (5, 19, 3)):
        s = a + b
        n = a * s * c + b
        ok(valid(a, b, n, c, propose(a, b, n, c)), f"({a},{b}), c={c}: a colouring of [1, {n}] exists")
        print(f"2. ({a},{b}), c = {c}: a colouring of [1, {n}] = [1, a s c + b] exists, so the longest is not "
              f"a s c + b - 1 = {n - 1}")
    # the plain check can fail: a colouring with a triple made monochromatic must be refused
    a, b, c = 2, 2, 3
    n = a * (a + b) * c + b - 1
    chi = propose(a, b, n, c)
    bad = list(chi)
    x, y, z = next(iter(triples(a, b, n)))
    bad[z] = bad[x] = bad[y]
    ok(valid(a, b, n, c, chi) and not valid(a, b, n, c, bad), "a wrong colouring is refused")
    print(f"checks: {CHECKS}, failures: {len(FAIL)}")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
