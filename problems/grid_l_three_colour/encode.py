"""Write the CNF for an L-free 3-colouring of the n x n grid (evidence only; solve with CaDiCaL).

Run from the repo root:
    python3 problems/grid_l_three_colour/encode.py n {none|anti} OUT.cnf

Variable 3*k + c + 1 means "cell orbit k has colour c" (c in 0, 1, 2). With `anti`, the cells
(i, j) and (n-1-j, n-1-i) share a variable (colourings symmetric under the anti-diagonal
reflection, the one non-trivial symmetry of the square that maps L's to L's). Clauses: each
orbit has exactly one colour; no L {(i,j),(i,j+t),(i+t,j+t)} is monochromatic; cell (0,0) has
colour 0 (colour permutations are free, so this keeps satisfiability). An L whose three cells
lie in fewer than three orbits still gives its (shorter) clause, so the encoding is exact.
"""

from __future__ import annotations

import sys


def encode(n: int, sym: str) -> tuple[int, list[tuple[int, ...]]]:
    ids: dict[tuple[int, int], int] = {}

    def orbit(i: int, j: int) -> tuple[int, int]:
        if sym == "anti":
            return min((i, j), (n - 1 - j, n - 1 - i))
        return (i, j)

    def var(i: int, j: int, c: int) -> int:
        k = orbit(i, j)
        if k not in ids:
            ids[k] = len(ids)
        return 3 * ids[k] + c + 1

    cls: set[tuple[int, ...]] = set()
    for i in range(n):
        for j in range(n):
            cls.add(tuple(var(i, j, c) for c in range(3)))
            for a in range(3):
                for b in range(a + 1, 3):
                    cls.add((-var(i, j, a), -var(i, j, b)))
    for c in range(3):
        for i in range(n):
            for j in range(n):
                for t in range(1, n):
                    if i + t < n and j + t < n:
                        cls.add(tuple(sorted({-var(i, j, c), -var(i, j + t, c), -var(i + t, j + t, c)})))
    cls.add((var(0, 0, 0),))
    return 3 * len(ids), sorted(cls)


def main(argv: list[str]) -> int:
    n, sym, out = int(argv[0]), argv[1], argv[2]
    nv, cls = encode(n, sym)
    with open(out, "w") as f:
        f.write(f"p cnf {nv} {len(cls)}\n")
        for cl in cls:
            f.write(" ".join(map(str, cl)) + " 0\n")
    print(nv, len(cls))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
