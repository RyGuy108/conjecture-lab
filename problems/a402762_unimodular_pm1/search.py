"""Count OEIS A402762 (degree-n polynomials with coefficients +-1 and |f(z)| >= 1 on |z| = 1)
with two C programs, decide their undecided cases exactly, and write result.json.

Run from the repo root:
    uv run python problems/a402762_unimodular_pm1/search.py --run 21          # both programs, n <= 21
    uv run python problems/a402762_unimodular_pm1/search.py --run 26 --save   # ... and save data/runs_small.txt
    uv run python problems/a402762_unimodular_pm1/search.py --record          # rebuild result.json from data/

Programs (gcc -O2 -lm; written by a helper on 2026-12-18 as lw8.c and lw9.c):
- program_a_e0e1.c: fixes e_0 = e_1 = +1 (the group {f -> -f, f(z) -> f(-z)} has orbits of
  size 4), Gray code over e_2..e_n, grid filter on 240 points of [0, pi], then a
  floating-point certification of |f|^2 - 1 >= 0 (interval subdivision with Taylor bounds,
  exact cyclotomic detection of zeros at t = pi p/q, q <= 12). Any n >= 1.
- program_b_e0en.c: the same decision code with a 211-point grid, fixing e_0 = e_n = +1
  (Gray code over e_1..e_(n-1)); valid for odd n only.
Both print a line "B e_0 ... e_n" for each polynomial they could neither reject nor certify
and count it as accepted; border_exact.py decides those lines exactly (Yun decomposition and
Sturm sequences over Fraction), and the value is 4 * (count - number of B lines that fail).
Every other decision is made in double precision (see RESULT.md, "Floating point").
The long runs (n = 27..31) are recorded in data/*.log; --record only parses files.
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
sys.path.insert(0, str(HERE))
import border_exact  # noqa: E402

PROGRAMS = {"A": "program_a_e0e1.c", "B": "program_b_e0en.c"}


def compile_program(src: str, td: str) -> Path:
    exe = Path(td) / src.removesuffix(".c")
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / src), "-lm"], check=True)
    return exe


def run_one(exe: Path, n: int) -> int:
    p = subprocess.run([str(exe), str(n)], check=True, capture_output=True, text=True)
    m = re.search(r"a\(n\)=(\d+)", p.stderr)
    if not m:
        raise RuntimeError(f"no count in {p.stderr!r}")
    bad = sum(1 for line in p.stdout.splitlines() if line.startswith("B") and not border_exact.decide(line))
    return int(m.group(1)) - 4 * bad


def run(nmax: int, save: bool) -> int:
    rows = []
    with tempfile.TemporaryDirectory() as td:
        exes = {k: compile_program(v, td) for k, v in PROGRAMS.items()}
        for n in range(1, nmax + 1):
            a = run_one(exes["A"], n)
            rows.append(f"A {n} {a}")
            line = f"n={n} A={a}"
            if n % 2 == 1:
                b = run_one(exes["B"], n)
                rows.append(f"B {n} {b}")
                line += f" B={b}" + ("" if a == b else " DIFFER")
            print(line, flush=True)
    if save:
        (DATA / "runs_small.txt").write_text("\n".join(rows) + "\n")
    vals: dict[int, set[int]] = {}
    for r in rows:
        _, n, v = r.split()
        vals.setdefault(int(n), set()).add(int(v))
    return 0 if all(len(s) == 1 for s in vals.values()) else 1


def parse_log(path: Path) -> tuple[int, int]:
    """(n, value) from a run log: the C program's count minus 4 per B line that failed exactly."""
    text = path.read_text()
    m = re.search(r"n=(\d+) a\(n\)=(\d+)", text)
    b = re.search(r"border good (\d+) bad (\d+)", text)
    if not m or not b:
        raise RuntimeError(f"cannot parse {path}")
    return int(m.group(1)), int(m.group(2)) - 4 * int(b.group(2))


def record() -> int:
    vals: dict[int, dict[str, int]] = {}
    for line in (DATA / "runs_small.txt").read_text().split("\n"):
        if line.strip():
            prog, n, v = line.split()
            vals.setdefault(int(n), {})[prog] = int(v)
    for log in sorted(DATA.glob("*.log")):
        prog = "B" if log.name.startswith("P") else "A"
        n, v = parse_log(log)
        old = vals.setdefault(n, {}).get(prog)
        if old is not None and old != v:
            raise RuntimeError(f"program {prog} gave {old} and {v} for n = {n}")
        vals[n][prog] = v
    terms = [{"n": n, "values": [vals[n][p] for p in "AB" if p in vals[n]]} for n in range(1, max(vals) + 1)]
    out = {"description": "A402762 a(n) for n >= 1: values = [program A (program_a_e0e1.c), program B (program_b_e0en.c, odd n only)], border cases decided by border_exact.py",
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
