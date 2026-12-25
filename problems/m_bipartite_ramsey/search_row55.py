"""Make the data of row55.json: BR_m(K_{2,2}, K_{5,5}) for m = 10..16.

    gcc -O3 -o anneal anneal.c -lm
    ./anneal M N 2 5 0.5 SECONDS SEED 3 5000000     # a good colouring as N column masks, or "none"
    python3 search_row55.py cnf M N T OUT.cnf       # the CNF of verify_row55.py, from other code
    python3 search_row55.py prove M N T OUTDIR      # CNF, then CaDiCaL with a text LRAT proof

The CNF is double lexicographic symmetry breaking plus "row 0 has the most red edges"
(verify_row55.py has the specification and the proof). Without that last constraint CaDiCaL 1.7.3
needed 513 s for K_{10,21} and 363 s for K_{11,20}, and gave no answer for K_{13,17} in 845 s.
"""

from __future__ import annotations

import itertools as it
import subprocess
import sys
import time
from pathlib import Path


def build(m: int, n: int, t: int) -> tuple[int, list[list[int]]]:
    def v(a: int, b: int) -> int:
        return a * n + b + 1

    top = m * n
    cl: list[list[int]] = []

    def fresh() -> int:
        nonlocal top
        top += 1
        return top

    for a in range(m):
        for a2 in range(a + 1, m):
            for b in range(n):
                for b2 in range(b + 1, n):
                    cl.append([-v(a, b), -v(a, b2), -v(a2, b), -v(a2, b2)])
    for rows in it.combinations(range(m), t):
        ys = []
        for b in range(n):
            ys.append(fresh())
            cl.append([v(a, b) for a in rows] + [ys[-1]])
        prev: list[int] | None = None
        for i, y in enumerate(ys):
            if i == n - 1:
                cl.append([-y, -prev[t - 2]])
                break
            s = [fresh() for _ in range(t - 1)]
            cl.append([-y, s[0]])
            if prev:
                cl.append([-prev[0], s[0]])
                for j in range(1, t - 1):
                    cl.append([-y, -prev[j - 1], s[j]])
                    cl.append([-prev[j], s[j]])
                cl.append([-y, -prev[t - 2]])
            prev = s
    for a in range(1, m):
        prev = None
        for i in range(n):
            x = v(a, i)
            s = [fresh() for _ in range(i + 1)]
            for j in range(i + 1):
                if j == 0:
                    cl.append([-x, s[0]])
                elif prev:
                    cl.append([-x, -prev[j - 1], s[j]])
                if prev and j < i:
                    cl.append([-prev[j], s[j]])
            prev = s
        for j in range(n):
            cl.append([-prev[j], v(0, j)])

    def geq(u: list[int], w: list[int]) -> None:
        e = None
        for i in range(len(u)):
            g = [-e] if e else []
            cl.append(g + [u[i], -w[i]])
            if i < len(u) - 1:
                f = fresh()
                cl.append(g + [u[i], w[i], f])
                cl.append(g + [-u[i], -w[i], f])
                e = f

    for a in range(m - 1):
        geq([v(a, b) for b in range(n)], [v(a + 1, b) for b in range(n)])
    for b in range(n - 1):
        geq([v(a, b) for a in range(m)], [v(a, b + 1) for a in range(m)])
    return top, cl


def write(path: Path, m: int, n: int, t: int) -> None:
    top, cl = build(m, n, t)
    with open(path, "w") as out:
        out.write(f"p cnf {top} {len(cl)}\n")
        out.writelines(" ".join(map(str, c)) + " 0\n" for c in cl)


def main() -> int:
    mode, m, n, t = sys.argv[1], *map(int, sys.argv[2:5])
    if mode == "cnf":
        write(Path(sys.argv[5]), m, n, t)
        return 0
    if mode != "prove":
        raise SystemExit(__doc__)
    cnf = Path(sys.argv[5]).joinpath(f"row{m}_{n}_2{t}.cnf")
    write(cnf, m, n, t)
    start = time.time()
    run = subprocess.run(["cadical", "-q", "--lrat=true", "--binary=false", cnf, cnf.with_suffix(".lrat")],
                         stdout=subprocess.PIPE, text=True)
    print({10: "SATISFIABLE", 20: "UNSATISFIABLE"}.get(run.returncode, "no answer"), round(time.time() - start), "s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
