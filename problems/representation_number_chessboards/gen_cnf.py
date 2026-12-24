"""Print the CNF "the knight graph on a set of squares has a k-uniform representing word that begins with a given square".

usage: python gen_cnf.py M N K FIRST [REMOVED ...] > out.cnf
Squares are numbered r*N + c. FIRST must not be removed. PROOF.md, Lemma 12, says why a satisfying assignment exists exactly when a
representing word does.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from itertools import combinations, permutations

Event = tuple[int, int]
Compare = Callable[[Event, Event], int]


def cnf(squares: list[int], n: int, k: int, first: int) -> tuple[int, list[list[int]], Compare]:
    events = [(x, i) for x in squares for i in range(k)]
    number: dict[tuple[Event, Event], int] = {}
    for a, b in combinations(events, 2):
        if a[0] != b[0]:
            number[a, b] = len(number) + 1

    def lt(a: Event, b: Event) -> int:
        return number[a, b] if (a, b) in number else -number[b, a]

    count, clauses = len(number), []
    for a, b, c in combinations(events, 3):  # no cycle on occurrences of three different letters
        if len({a[0], b[0], c[0]}) == 3:
            clauses += [[-lt(a, b), -lt(b, c), lt(a, c)], [lt(a, b), lt(b, c), -lt(a, c)]]
    for x, y in permutations(squares, 2):  # x_i < y_j gives x_i < y_(j+1)
        for i in range(k):
            for j in range(k - 1):
                clauses.append([-lt((x, i), (y, j)), lt((x, i), (y, j + 1))])
    for x, y in combinations(squares, 2):
        one = [lt((x, i), (y, i)) for i in range(k)] + [lt((y, i), (x, i + 1)) for i in range(k - 1)]
        two = [lt((y, i), (x, i)) for i in range(k)] + [lt((x, i), (y, i + 1)) for i in range(k - 1)]
        if {abs(x // n - y // n), abs(x % n - y % n)} == {1, 2}:
            count += 1
            clauses += [[-count, lit] for lit in one] + [[count, lit] for lit in two]
        else:
            clauses += [[-lit for lit in one], [-lit for lit in two]]
    clauses += [[lt((first, 0), (x, 0))] for x in squares if x != first]
    return count, clauses, lt


if __name__ == "__main__":
    m, n, k, first, *removed = map(int, sys.argv[1:])
    variables, formula, _ = cnf([x for x in range(m * n) if x not in removed], n, k, first)
    print("p cnf", variables, len(formula))
    for clause in formula:
        print(*clause, 0)
