"""Constructions and local search for no-three-in-line sets in {0..n-1}^3.

Run from the repo root:
    python3 problems/cube_no_three_in_line/search.py               # list what is recorded
    python3 problems/cube_no_three_in_line/search.py --record      # rewrite result.json
    python3 problems/cube_no_three_in_line/search.py --ls n seed seconds out.txt [c3l_ls options]

1. Quadric sets (reproduction of a(p) >= p^2). For a prime p and Q(x, y) = x^2 - e*y^2 with e a
   non-square mod p (Q = 0 mod p only at x = y = 0), the p^2 points (x, y, Q(x, y) mod p) have
   no three collinear.
2. Local search (session 2026-12-13): `--ls` compiles c3l_ls.c with gcc -O2 and runs it on one
   core; it writes the best set found as text ("n size" then "x y z" lines). Sets kept for the
   record are copied to found/n<n>_<size>.txt, and `--record` puts every file in found/ into
   result.json next to the quadric sets. The exact commands are in RESULT.md.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
RESULT = HERE / "result.json"
FOUND = HERE / "found"


def nonsquare(p: int) -> int:
    squares = {(t * t) % p for t in range(1, p)}
    return next(e for e in range(1, p) if e not in squares)


def quadric_set(p: int) -> list[list[int]]:
    e = nonsquare(p)
    return [[x, y, (x * x - e * y * y) % p] for x in range(p) for y in range(p)]


def read_found(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").split("\n")
    n, k = (int(t) for t in lines[0].split())
    pts = sorted([int(t) for t in line.split()] for line in lines[1 : 1 + k])
    if len(pts) != k or any(len(p) != 3 for p in pts):
        raise ValueError(f"{path}: truncated")
    return {"n": n, "claim_size": k, "points": pts}


def witnesses() -> list[dict]:
    wits = [{"n": p, "claim_size": p * p, "points": quadric_set(p)} for p in (5, 7, 11)]
    if FOUND.is_dir():
        wits += [read_found(f) for f in sorted(FOUND.glob("n*_*.txt"))]
    return wits


def run_ls(args: list[str]) -> int:
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "c3l_ls"
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "c3l_ls.c")], check=True)
        return subprocess.run([str(exe), *args], check=False).returncode


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "--ls":
        return run_ls(args[1:])
    wits = witnesses()
    for w in wits:
        print(f"n={w['n']}: {w['claim_size']} points")
    if "--record" in args:
        RESULT.write_text(json.dumps({"witnesses": wits}, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
