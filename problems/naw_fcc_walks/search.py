"""Count neighbour-avoiding self-avoiding walks on the fcc lattice (OEIS A336907) with
independent programs, and write result.json.

Run from the repo root:
    uv run python problems/naw_fcc_walks/search.py --run 12     # compile both, compare to n = 12
    uv run python problems/naw_fcc_walks/search.py --record     # rebuild result.json from data/

Programs (plain C, gcc -O2):
- program_a_symmetric.c: Cartesian coordinates (steps: permutations of (+-1,+-1,0)), occupancy grid plus
  per-site counters of adjacent walk sites; prefixes of length K are expanded only if they
  are lexicographically minimal under the 48-element cubic group, weighted by orbit size.
  Usage: naw_fcc N [K rank P] (ranks take prefixes round-robin; sum them).
- program_b_basis.c: written separately; coordinates in the primitive basis a1=(0,1,1),
  a2=(1,0,1), a3=(1,1,0), neighbours of each candidate scanned directly; symmetry used only
  for the first two steps (factor 12, then second-step weights 1, 4, 2).
  Usage: naw_fcc_b N [rank P D] (ranks take depth-D prefixes round-robin; sum them).
- program_c_halves.cpp and program_d_halves.py: cut each walk in the middle; not run by this script, only their stored output is read.
The long runs are recorded in data/; --record only parses those logs.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"


def compile_and_run(src: str, args: list[str]) -> str:
    with tempfile.TemporaryDirectory() as td:
        exe = Path(td) / "prog"
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / src)], check=True)
        return subprocess.run(
            [str(exe), *args], check=True, capture_output=True, text=True
        ).stdout


def parse_counts(text: str) -> dict[int, int]:
    out = {}
    for line in text.splitlines():
        m = re.fullmatch(r"\s*(\d+)\s+(\d+)\s*", line)
        if m:
            out[int(m.group(1))] = int(m.group(2))
    return out


def summed(files: list[str], first: int) -> dict[int, int]:
    """Add rank outputs for n >= first (smaller n are not split)."""
    runs = [parse_counts((DATA / f).read_text()) for f in files]
    return {n: sum(r[n] for r in runs) for n in runs[0] if n >= first}


def halves_runs() -> dict[int, int]:
    """Program C (program_c_halves.cpp): one file per run in data/program_c, which may hold several splits p+q; all splits of one n must agree."""
    out: dict[int, int] = {}
    for f in sorted((DATA / "program_c").glob("fcc_*.out")):
        for line in f.read_text().splitlines():
            m = re.fullmatch(r"fcc part 0/1 .* a\((\d+)\) part-sum (\d+)", line)
            assert m, (f.name, line)
            n, total = int(m[1]), int(m[2])
            assert out.setdefault(n, total) == total, f.name
    return out


def record() -> int:
    # program A ranks each print the unsplit counts for n <= K = 6; take those from rank 0
    a_runs = [parse_counts((DATA / f"A16_{r}.log").read_text()) for r in range(4)]
    a = {n: (a_runs[0][n] if n <= 6 else sum(r[n] for r in a_runs)) for n in a_runs[0]}
    # program B ranks split prefixes of depth D = 7, so only n >= 8 are complete when summed
    b = summed([f"B16_{r}.txt" for r in range(4)], 8)
    terms = []
    for n in range(max(a) + 1):
        vals = [a[n]] + ([b[n]] if n in b else [])
        terms.append({"n": n, "values": vals})
    c = halves_runs()
    d = {int(n): int(v) for _, n, v in (line.split() for line in (DATA / "program_d.txt").read_text().splitlines() if line)}
    terms += [{"n": n, "values": [c.pop(n), d[n]]} for n in range(max(a) + 1, max(d) + 1)]
    out = {
        "description": "A336907: n-step neighbour-avoiding SAWs on fcc; values = [program A, program B] to n = 16 (B only for n >= 8), then [program C, program D]",
        "terms": terms, "one_program_only": {str(n): v for n, v in sorted(c.items()) if n > max(a)}
    }
    (HERE / "result.json").write_text(json.dumps(out, indent=1) + "\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["--record"]:
        return record()
    if args[:1] == ["--run"] and len(args) == 2:
        a = parse_counts(compile_and_run("program_a_symmetric.c", [args[1]]))
        b = parse_counts(compile_and_run("program_b_basis.c", [args[1]]))
        for k in sorted(a):
            print(k, a[k], b.get(k), "ok" if a[k] == b.get(k) else "DIFFER")
        return 0 if a == b else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
