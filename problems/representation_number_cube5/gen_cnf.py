"""Print the CNF that says: Q_n has a k-uniform representant with the normalisation of PROOF.md, Lemma 5.

usage: python gen_cnf.py N K > out.cnf     (python gen_cnf.py N K plain: only "the first letter is 0" and nothing else)

This is a second route to the statement that Q_4 has no 3-uniform representant. verify.py does not use it.
Variables: one for each two occurrences of different letters (which is first), one for each edge (which of the
two alternation patterns holds). PROOF.md, Lemma 7, says why satisfying assignments and representants match.
"""

import sys
from itertools import combinations, permutations


def cnf(n: int, k: int, plain: bool = False) -> tuple[int, list[list[int]]]:
    size = 1 << n
    events = [(v, i) for v in range(size) for i in range(k)]
    number: dict = {}
    for a, b in combinations(events, 2):
        if a[0] != b[0]:
            number[a, b] = len(number) + 1

    def lt(a: tuple[int, int], b: tuple[int, int]) -> int:
        return number[a, b] if (a, b) in number else -number[b, a]

    count, clauses = len(number), []
    for a, b, c in combinations(events, 3):  # no cycle on occurrences of three different letters
        if len({a[0], b[0], c[0]}) == 3:
            clauses += [[-lt(a, b), -lt(b, c), lt(a, c)], [lt(a, b), lt(b, c), -lt(a, c)]]
    for x, y in permutations(range(size), 2):  # x_i < y_j gives x_i < y_(j+1)
        for i in range(k):
            for j in range(k - 1):
                clauses.append([-lt((x, i), (y, j)), lt((x, i), (y, j + 1))])
    for x, y in combinations(range(size), 2):
        first = [lt((x, i), (y, i)) for i in range(k)] + [lt((y, i), (x, i + 1)) for i in range(k - 1)]
        second = [lt((y, i), (x, i)) for i in range(k)] + [lt((x, i), (y, i + 1)) for i in range(k - 1)]
        if (x ^ y).bit_count() == 1:
            count += 1
            clauses += [[-count, lit] for lit in first] + [[count, lit] for lit in second]
        else:
            clauses += [[-lit for lit in first], [-lit for lit in second]]
    clauses += [[lt((0, 0), (v, 0))] for v in range(1, size)]
    if not plain:
        clauses += [[lt((1 << i, 0), (2 << i, 0))] for i in range(n - 1)]
    return count, clauses


if __name__ == "__main__":
    variables, formula = cnf(int(sys.argv[1]), int(sys.argv[2]), "plain" in sys.argv[3:])
    print("p cnf", variables, len(formula))
    for clause in formula:
        print(*clause, 0)
