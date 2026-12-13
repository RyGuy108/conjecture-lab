"""Build and record no-three-in-line sets in {0..n-1}^3.

Run from the repo root:
    python3 problems/cube_no_three_in_line/search.py [--record]
    python3 problems/cube_no_three_in_line/search.py --ls n K seed seconds outfile [initfile]
    python3 problems/cube_no_three_in_line/search.py --tabu n seed seconds out.txt [c3l_ls options]

1. Quadric sets: for a prime p and Q(x, y) = x^2 - e*y^2 with e a non-square mod p, the p^2
   points (x, y, Q(x, y) mod p) have no three collinear (a(p) >= p^2, a reproduction).
2. Local search: noline_ls.c (tabu / min-conflicts on collinear triples; env ILS=1 for iterated
   local search on valid sets; env GENS for symmetric search). --ls compiles it with gcc and
   runs it; its saved sets were copied to data/ls_n*_k*.txt (format "n K" then K lines x y z).
3. Account B's tabu search: c3l_ls.c (tabu over cube-symmetry orbits). --tabu compiles it with
   gcc -O2 in a temporary directory and runs it on one core; it writes the best set found in the
   same text format. Sets kept for the record are in data/tabu_n*_k*.txt.
--record writes result.json with the quadric sets for p = 5, 7, 11, every data/ls_*.txt set and
every data/tabu_*.txt set.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
RESULT = HERE / "result.json"
BIN = Path("/tmp/noline_ls")


def nonsquare(p: int) -> int:
    squares = {(t * t) % p for t in range(1, p)}
    return next(e for e in range(1, p) if e not in squares)


def quadric_set(p: int) -> list[list[int]]:
    e = nonsquare(p)
    return [[x, y, (x * x - e * y * y) % p] for x in range(p) for y in range(p)]


def read_set(path: Path) -> dict:
    lines = path.read_text().split("\n")
    n, k = map(int, lines[0].split())
    pts = [list(map(int, ln.split())) for ln in lines[1 : 1 + k]]
    return {"n": n, "claim_size": k, "points": pts}


def run_ls(args: list[str]) -> int:
    subprocess.run(["gcc", "-O2", "-o", str(BIN), str(HERE / "noline_ls.c")], check=True)
    return subprocess.run([str(BIN), *args], check=False).returncode


def run_tabu(args: list[str]) -> int:
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "c3l_ls"
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "c3l_ls.c")], check=True)
        return subprocess.run([str(exe), *args], check=False).returncode


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["--ls"]:
        return run_ls(args[1:])
    if args[:1] == ["--tabu"]:
        return run_tabu(args[1:])
    wits = [{"n": p, "claim_size": p * p, "points": quadric_set(p)} for p in (5, 7, 11)]
    wits += [read_set(f) for f in sorted(HERE.glob("data/ls_*.txt"))]
    wits += [read_set(f) for f in sorted(HERE.glob("data/tabu_*.txt"))]
    for w in wits:
        print(f"n={w['n']}: {w['claim_size']} points")
    if "--record" in args:
        RESULT.write_text(json.dumps({"witnesses": wits}, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
