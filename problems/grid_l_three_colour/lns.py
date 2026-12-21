"""Large-neighbourhood search with CaDiCaL: repair a near-L-free colouring of the n x n grid.

Run from the repo root:
    python3 problems/grid_l_three_colour/lns.py GRID_FILE ROUNDS FREE SEED [TIMEOUT]

GRID_FILE holds an n x n digit grid (for example the best grid printed by lsw). Each round frees
FREE cells (the cells of the remaining monochromatic L's plus a random window around them),
fixes every other cell as a unit clause, and asks CaDiCaL (/usr/bin/cadical) for an L-free
completion. A SAT answer is checked by brute force before it is accepted; an UNSAT answer only
says that neighbourhood cannot be repaired (no certificate kept: evidence, not proof).
Prints FOUND and the grid, or the number of rounds tried.
"""

from __future__ import annotations

import random
import subprocess
import sys
import tempfile
from pathlib import Path

CADICAL = "/usr/bin/cadical"
LAST_STATUS = ""


def read_grid(path: str) -> list[list[int]]:
    rows = []
    for line in Path(path).read_text().splitlines():
        digits = [int(ch) for ch in line if ch in "012"]
        if digits and len(digits) == len(line.strip()):
            rows.append(digits)
    return rows


def ls_of(n: int) -> list[tuple[tuple[int, int], tuple[int, int], tuple[int, int]]]:
    return [((i, j), (i, j + t), (i + t, j + t))
            for i in range(n) for j in range(n) for t in range(1, n) if i + t < n and j + t < n]


def mono(g: list[list[int]], Ls) -> list:
    return [L for L in Ls if g[L[0][0]][L[0][1]] == g[L[1][0]][L[1][1]] == g[L[2][0]][L[2][1]]]


def solve(g: list[list[int]], free: set[tuple[int, int]], Ls, timeout: int):
    n = len(g)
    var = {}
    for cell in sorted(free):
        var[cell] = len(var)
    cls: list[list[int]] = []

    def lit(cell, c):
        return 3 * var[cell] + c + 1

    for cell in var:
        cls.append([lit(cell, c) for c in range(3)])
        for a in range(3):
            for b in range(a + 1, 3):
                cls.append([-lit(cell, a), -lit(cell, b)])
    for L in Ls:
        fr = [p for p in L if p in free]
        if not fr:
            continue
        fixed = [g[p[0]][p[1]] for p in L if p not in free]
        for c in range(3):
            if any(x != c for x in fixed):
                continue
            cls.append([-lit(p, c) for p in fr])
    with tempfile.NamedTemporaryFile("w", suffix=".cnf", delete=False) as f:
        f.write(f"p cnf {3 * len(var)} {len(cls)}\n")
        for cl in cls:
            f.write(" ".join(map(str, cl)) + " 0\n")
        name = f.name
    try:
        out = subprocess.run([CADICAL, "-q", "-t", str(timeout), name], capture_output=True, text=True).stdout
    finally:
        Path(name).unlink()
    global LAST_STATUS
    LAST_STATUS = "UNSAT" if "s UNSATISFIABLE" in out else ("SAT" if "s SATISFIABLE" in out else "UNKNOWN")
    if "s SATISFIABLE" not in out:
        return None
    true = {int(x) for line in out.splitlines() if line.startswith("v") for x in line.split()[1:] if int(x) > 0}
    h = [row[:] for row in g]
    for cell, k in var.items():
        for c in range(3):
            if 3 * k + c + 1 in true:
                h[cell[0]][cell[1]] = c
    return h


def main(argv: list[str]) -> int:
    g = read_grid(argv[0])
    rounds, nfree, seed = int(argv[1]), int(argv[2]), int(argv[3])
    timeout = int(argv[4]) if len(argv) > 4 else 20
    rng = random.Random(seed)
    n = len(g)
    Ls = ls_of(n)
    for r in range(rounds):
        bad = mono(g, Ls)
        if not bad:
            break
        free = {p for L in bad for p in L}
        centre = rng.choice([p for L in bad for p in L])
        rad = 1
        while len(free) < nfree:
            for di in range(-rad, rad + 1):
                for dj in range(-rad, rad + 1):
                    p = (centre[0] + di, centre[1] + dj)
                    if 0 <= p[0] < n and 0 <= p[1] < n and len(free) < nfree and rng.random() < 0.6:
                        free.add(p)
            rad += 1
        h = solve(g, free, Ls, timeout)
        print(f"round {r}: mono={len(bad)} free={len(free)} -> {LAST_STATUS}", flush=True)
        if h is not None and not mono(h, Ls):
            g = h
            break
    if not mono(g, Ls):
        print(f"FOUND {n}")
        for row in g:
            print("".join(map(str, row)))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
