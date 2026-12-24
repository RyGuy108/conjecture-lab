"""Search for (C4, C4, K4, K4)-colourings of K_n and rebuild result.json.

Run from the repo root:
    uv run python problems/ramsey_c4c4k4k4/search.py build [--out FILE]
        Rebuild result.json from data/n96.txt (the recorded 96-vertex colouring).
    uv run python problems/ramsey_c4c4k4k4/search.py rerun96 [--out FILE]
        Recompute data/n96.txt from the design in data/design96.txt with split_search.c (about 30 s
        on one core): FM=".31 5e6 2" split_search 11 600 57 .45 .2 1e6 0 1 0 01234 DIR 1
    uv run python problems/ramsey_c4c4k4k4/search.py rerun89 [--out FILE]
        Recompute data/n89.txt from data/init89c.txt with gsa.c (about 90 s on one core):
        REINIT=1 gsa 89 1 89 0 0,0,4,4 600 22 data/init89c.txt 0.5 0.08 3000000
    uv run python problems/ramsey_c4c4k4k4/search.py sa N SECS SEED [INIT]
        Plain simulated annealing at N vertices (no symmetry), optionally seeded.

split_search.c searches split-block colourings (LEMMA.md): colours 2 and 3 have no K4 by
construction and only the 4-cycles in colours 0 and 1 are left to remove. gsa.c is a
simulated-annealing search (floating-point temperatures; its output is
re-checked exactly by verify.py). data/blowup85.py writes the classical 85-vertex start
(Paley(17) in colours 2, 3 blown up by C5/C5 colourings of K5 in colours 0, 1).
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE.joinpath("data")
RESULT = HERE.joinpath("result.json")
FORBIDDEN = ["C4", "C4", "K4", "K4"]


def read_rows(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text().splitlines() if line.strip()]


def record(rows: list[str]) -> dict:
    n = len(rows)
    return {"n": n, "forbidden": FORBIDDEN, "lower_bound": n + 1, "rows": rows}


def write(obj: dict, out: Path) -> None:
    out.write_text(json.dumps(obj, indent=1) + "\n")


def compile_gsa(tmp: Path) -> Path:
    exe = tmp.joinpath("gsa")
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE.joinpath("gsa.c")), "-lm"], check=True)
    return exe


def run_gsa(n: int, secs: int, seed: int, init: Path | None, sweep: int = 3000000) -> list[str] | None:
    with tempfile.TemporaryDirectory() as t:
        exe = compile_gsa(Path(t))
        cmd = [str(exe), str(n), "1", str(n), "0", "0,0,4,4", str(secs), str(seed),
               str(init) if init else "-", "0.5", "0.08", str(sweep)]
        env = dict(os.environ)
        if init:
            env["REINIT"] = "1"
        out = subprocess.run(cmd, capture_output=True, text=True, env=env).stdout.splitlines()
    if not out or not out[0].startswith("FOUND"):
        return None
    return [line.strip() for line in out[-n:]]


def run_split96() -> list[str] | None:
    with tempfile.TemporaryDirectory() as t:
        exe = Path(t).joinpath("split_search")
        source = str(HERE.joinpath("split_search.c"))
        subprocess.run(["gcc", "-O3", "-o", str(exe), source, "-lm"], check=True)
        env = dict(os.environ, DES=str(DATA.joinpath("design96.txt")), LINE="0", FM=".31 5e6 2")
        cmd = [str(exe), "11", "600", "57", ".45", ".2", "1e6", "0", "1", "0", "01234", t, "1"]
        subprocess.run(cmd, capture_output=True, env=env)
        found = sorted(Path(t).glob("n96_*.txt"))
        return read_rows(found[0]) if found else None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if not args:
        print(__doc__)
        return 2
    out = RESULT
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        args = args[:i] + args[i + 2:]
    if args[0] == "build":
        write(record(read_rows(DATA.joinpath("n96.txt"))), out)
        return 0
    if args[0] == "rerun96":
        rows = run_split96()
        if rows is None:
            print("search.py: no colouring found", file=sys.stderr)
            return 1
        write(record(rows), out)
        return 0
    if args[0] == "rerun89":
        rows = run_gsa(89, 600, 22, DATA.joinpath("init89c.txt"))
        if rows is None:
            print("search.py: no colouring found", file=sys.stderr)
            return 1
        write(record(rows), out)
        return 0
    if args[0] == "sa":
        n, secs, seed = int(args[1]), int(args[2]), int(args[3])
        init = Path(args[4]) if len(args) > 4 else None
        rows = run_gsa(n, secs, seed, init)
        if rows is None:
            print("search.py: no colouring found", file=sys.stderr)
            return 1
        write(record(rows), out)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
