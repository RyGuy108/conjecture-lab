"""Search for large square-free subsets of the n x n grid (OEIS A240443).

Run from the repo root:
    python3 problems/grid_no_square_any_orientation/search.py --tabu N K SECONDS SEED OUT [INIT]
        compile sqw.c and run the swap tabu search (writes OUT each time a larger set is found)
    python3 problems/grid_no_square_any_orientation/search.py --symsat N GROUP K [TIMEOUT]
        exact screen over sets invariant under GROUP (c4, c2, h, d, d4, d2, dd) with CaDiCaL
    python3 problems/grid_no_square_any_orientation/search.py --build
        collect data/tabu_n<n>_k<k>.txt into result.json (the largest set per n)

Grid files: first line "n k", then n rows of '.'/'X' (row x, column y). verify.py re-checks
result.json with its own square tests.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"
CADICAL = "/usr/bin/cadical"


def read_set(path: Path) -> dict:
    tok = path.read_text().split()
    n, k = int(tok[0]), int(tok[1])
    rows = tok[2:2 + n]
    if len(rows) != n or sum(r.count("X") for r in rows) != k:
        raise ValueError(f"{path}: header {n} {k} does not match the grid")
    return {"n": n, "claim_size": k, "rows": rows}


def squares(n: int) -> list[tuple[tuple[int, int], ...]]:
    """Every square of the n x n grid once: corner (x, y), side (a, b) with a >= 1, b >= 0."""
    out = []
    for x in range(n):
        for y in range(n):
            for a in range(1, n):
                for b in range(n):
                    px, py = (x, x + a, x + a - b, x - b), (y, y + b, y + b + a, y + a)
                    if all(0 <= c < n for c in px + py):
                        out.append(tuple(zip(px, py)))
    return out


def build_binary() -> Path:
    exe = Path(tempfile.gettempdir()) / "grid_no_square_sqw"
    src = HERE / "sqw.c"
    if not exe.exists() or exe.stat().st_mtime < src.stat().st_mtime:
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(src)], check=True)
    return exe


def run_tabu(args: list[str]) -> int:
    exe = build_binary()
    return subprocess.run([str(exe), *args]).returncode


def orbits(n: int, group: str) -> tuple[dict[tuple[int, int], int], int]:
    m = n - 1
    maps = {
        "r": lambda p: (p[1], m - p[0]), "r2": lambda p: (m - p[0], m - p[1]),
        "h": lambda p: (m - p[0], p[1]), "v": lambda p: (p[0], m - p[1]),
        "d": lambda p: (p[1], p[0]), "a": lambda p: (m - p[1], m - p[0]),
    }
    gens = {"c4": ["r"], "c2": ["r2"], "h": ["h"], "d": ["d"], "d4": ["r", "h"],
            "d2": ["h", "v"], "dd": ["d", "a"], "1": []}[group]
    orb: dict[tuple[int, int], int] = {}
    k = 0
    for x in range(n):
        for y in range(n):
            if (x, y) in orb:
                continue
            stack = [(x, y)]
            orb[(x, y)] = k
            while stack:
                q = stack.pop()
                for g in gens:
                    r = maps[g](q)
                    if r not in orb:
                        orb[r] = k
                        stack.append(r)
            k += 1
    return orb, k


def symsat(n: int, group: str, k: int, timeout: int = 600) -> str:
    """SAT / UNSAT / UNKNOWN: is there a GROUP-invariant square-free set of >= k points?"""
    orb, nvar = orbits(n, group)
    clauses = {tuple(sorted({-(orb[p] + 1) for p in s})) for s in squares(n)}
    lits = [orb[(x, y)] + 1 for x in range(n) for y in range(n)]
    big_m = len(lits) - k  # at most big_m points absent (sequential counter, Sinz 2005)
    cls = [list(c) for c in clauses]
    if big_m < 0:
        return "UNSAT"
    if big_m == 0:
        cls += [[v] for v in set(lits)]
    else:
        nv = nvar
        s = []
        for _ in lits:
            s.append(list(range(nv + 1, nv + big_m + 1)))
            nv += big_m
        for i, v in enumerate(lits):
            absent = -v
            cls.append([-absent, s[i][0]])
            if i:
                for j in range(big_m):
                    cls.append([-s[i - 1][j], s[i][j]])
                for j in range(1, big_m):
                    cls.append([-absent, -s[i - 1][j - 1], s[i][j]])
                cls.append([-absent, -s[i - 1][big_m - 1]])
        nvar = nv
    with tempfile.NamedTemporaryFile("w", suffix=".cnf", delete=False) as f:
        f.write(f"p cnf {nvar} {len(cls)}\n")
        for c in cls:
            f.write(" ".join(map(str, c)) + " 0\n")
        name = f.name
    try:
        r = subprocess.run(["timeout", str(timeout), CADICAL, "-q", name], capture_output=True, text=True)
    finally:
        os.remove(name)
    status = [line for line in r.stdout.splitlines() if line.startswith("s ")]
    if not status:
        return "UNKNOWN"
    return "UNSAT" if "UNSAT" in status[0] else "SAT"


def build_result() -> dict:
    best: dict[int, dict] = {}
    for f in sorted(DATA.glob("tabu_n*_k*.txt")):
        w = read_set(f)
        if w["n"] not in best or w["claim_size"] > best[w["n"]]["claim_size"]:
            best[w["n"]] = w
    data = {"sequence": "A240443", "witnesses": [best[n] for n in sorted(best)]}
    (HERE / "result.json").write_text(json.dumps(data, indent=1) + "\n")
    return data


def main(argv: list[str]) -> int:
    if argv[:1] == ["--tabu"]:
        if shutil.which("gcc") is None:
            print("gcc not found", file=sys.stderr)
            return 2
        return run_tabu(argv[1:])
    if argv[:1] == ["--symsat"]:
        n, g, k = int(argv[1]), argv[2], int(argv[3])
        t = int(argv[4]) if len(argv) > 4 else 600
        print(n, g, k, symsat(n, g, k, t))
        return 0
    if argv[:1] == ["--build"]:
        data = build_result()
        print(", ".join(f"a({w['n']}) >= {w['claim_size']}" for w in data["witnesses"]))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
