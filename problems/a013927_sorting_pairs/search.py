"""Rebuild result.json for a013927_sorting_pairs.

Each solution has the shape P + core + reverse(P) (Lemma 9 of arXiv:2612.11309): P is the paper's
phase A, the waves W(ceil(f/2) <- f) for f = 2..n-1, played from the start; reverse(P) is P played
backwards with every card relabelled v -> n+1-v. core_search.c finds the middle part by
depth-first search over whole waves (longest first) using only the paper's standard moves, and
prunes with an invariant: for each pair of values u < v, the sum over the four copy pairs of
sgn(pos u - pos v) never increases, so it must stay at least its value at the target.
Usage: python3 search.py [--out FILE] [--quick]   (--quick rebuilds n = 23 only, under a second)
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
# n: (seed, node limit in millions); found with these settings on 2026-12-17
RUNS = {29: (1, 300), 35: (1, 1500)}
QUICK = {23: (1, 100)}


def phase_a(n: int) -> list[int]:
    moves: list[int] = []
    for f in range(2, n):
        moves.extend(range(f - 1, (f + 1) // 2 - 1, -1))  # W(ceil(f/2) <- f): boundaries f-1 down to ceil(f/2)
    return moves


def solve(binary: Path, workdir: Path, n: int, seed: int, limit: int) -> list[int]:
    pfile = workdir.joinpath(f"A_{n}.txt")
    pfile.write_text(" ".join(map(str, phase_a(n))) + "\n")
    out = subprocess.run(
        [str(binary), str(n), "s", str(pfile), str(pfile), str(seed), str(limit), "3"],
        capture_output=True, text=True, check=True,
    ).stdout.split()
    assert int(out[0]) == n
    return [int(t) for t in out[2:]]


def main(argv: list[str]) -> int:
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else HERE.joinpath("result.json")
    runs = QUICK if "--quick" in argv else RUNS
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        binary = work.joinpath("core")
        subprocess.run(["gcc", "-O2", "-o", str(binary), str(HERE.joinpath("core_search.c"))], check=True)
        sols = [{"n": n, "moves": solve(binary, work, n, s, lim)} for n, (s, lim) in runs.items()]
    out.write_text(json.dumps({"solutions": sols}) + "\n")
    print(f"wrote {out}: " + ", ".join(f"n={s['n']} ({len(s['moves'])} moves)" for s in sols))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
