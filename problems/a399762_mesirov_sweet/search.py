"""Compute OEIS A399762 (min N(g)) and A398229 (sum N(g)^2) with two C programs and write
result.json. N(g) counts the sequences of polynomials of degree 1 or 2 over GF(2) whose
continuant is the monic degree-n polynomial g (see STATEMENT.md).

Run from the repo root:
    uv run python problems/a399762_mesirov_sweet/search.py --run 18          # both programs, n <= 18
    uv run python problems/a399762_mesirov_sweet/search.py --run 20 --save   # ... and save data/runs_small.txt
    uv run python problems/a399762_mesirov_sweet/search.py --record          # rebuild result.json from data/

Programs (gcc -O2; written by a helper on 2026-12-18 as ms3.c and msorig.c):
- program_a_tails.c (needs -mpclmul): recursion over the head of the sequence down to
  remaining degree R = 8, then precomputed tail tables, g = P*u + Q*v by carry-less multiply;
  uses the substitution x -> x + 1 to fold the first quotients x, x^2 onto x + 1, x^2 + 1.
  Usage: program_a N 8 0 [histogram.bin].
- program_b_plain.c: plain recursion over all sequences, one histogram increment per
  sequence, no tables and no symmetry. Usage: program_b N [histogram.bin].
- single_g_euclid.c: N(g) for one g by the Euclidean algorithm over all p (spot checks).
Both print the total, the minimum and the sum of squares of the histogram over the 2^n g.
The long runs (program A for n = 21..23, program B for n = 23) are recorded in data/;
--record only parses files.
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
LINE = re.compile(r"n=(\d+) total=(\d+) min=(\d+) .*?sumsq=(\d+)")


def compile_program(src: str, td: str) -> Path:
    exe = Path(td) / src.removesuffix(".c")
    subprocess.run(["gcc", "-O2", "-mpclmul", "-o", str(exe), str(HERE / src)], check=True)
    return exe


def parse(line: str) -> tuple[int, dict[str, int]] | None:
    m = LINE.search(line)
    if not m:
        return None
    return int(m.group(1)), {"min": int(m.group(3)), "sumsq": int(m.group(4)), "total": int(m.group(2))}


def run(nmax: int, save: bool) -> int:
    rows, ok = [], True
    with tempfile.TemporaryDirectory() as td:
        a_exe = compile_program("program_a_tails.c", td)
        b_exe = compile_program("program_b_plain.c", td)
        for n in range(1, nmax + 1):
            a = subprocess.run([str(a_exe), str(n), "8", "0"], check=True, capture_output=True, text=True).stdout.strip()
            b = subprocess.run([str(b_exe), str(n)], check=True, capture_output=True, text=True).stdout.strip()
            rows += [f"A {a}", f"B {b}"]
            same = parse(a)[1] == parse(b)[1]
            ok &= same
            print(n, parse(a)[1], "ok" if same else f"DIFFER {parse(b)[1]}", flush=True)
    if save:
        (DATA / "runs_small.txt").write_text("\n".join(rows) + "\n")
    return 0 if ok else 1


def record() -> int:
    vals: dict[int, dict[str, dict[str, int]]] = {}

    def add(prog: str, line: str) -> None:
        p = parse(line)
        if p is None:
            return
        n, v = p
        old = vals.setdefault(n, {}).get(prog)
        if old is not None and old != v:
            raise RuntimeError(f"program {prog} gave {old} and {v} for n = {n}")
        vals[n][prog] = v

    for line in (DATA / "runs_small.txt").read_text().splitlines():
        if line.strip():
            add(line[0], line[2:])
    for name, prog in [("helper_res_ms3_n21_23.txt", "A"), ("helper_orig_n23.txt", "B")]:
        for line in (DATA / name).read_text().splitlines():
            if name == "helper_res_ms3_n21_23.txt" and "first g" not in line:
                continue  # skip its wall-time lines
            add(prog, line)
    terms = [{"n": n, "values": [vals[n][p] for p in "AB" if p in vals[n]]} for n in range(1, max(vals) + 1)]
    out = {"description": "A399762 (min) and A398229 (sumsq) with total = sum N(g); values = [program A (program_a_tails.c), program B (program_b_plain.c)]",
           "terms": terms}
    (HERE / "result.json").write_text(json.dumps(out, indent=1) + "\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["--record"]:
        return record()
    if args[:1] == ["--run"] and len(args) >= 2:
        return run(int(args[1]), "--save" in args)
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
