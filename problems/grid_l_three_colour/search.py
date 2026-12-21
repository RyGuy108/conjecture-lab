"""Search for an L-free 3-colouring of the n x n grid with the weighted local search in lsw.c.

Run from the repo root:
    python3 problems/grid_l_three_colour/search.py N SEED SECONDS [SMOOTH] [--write]

Compiles lsw.c with gcc (-O3) into a temporary folder and runs it. With --write and a success,
writes result.json in the format verify.py reads. Other tools here (evidence only, see
RESULT.md): lns.py (CaDiCaL repair of near misses), extend.py (CaDiCaL extension of 20 x 20
colourings to 21 x 21), encode.py (CNF, optionally anti-diagonal symmetric).
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent


def build(outdir: Path) -> Path:
    exe = outdir / "lsw"
    subprocess.run(["gcc", "-O3", "-o", str(exe), str(HERE / "lsw.c")], check=True)
    return exe


def run(exe: Path, n: int, seed: int, seconds: int, smooth: int = 20) -> tuple[bool, int, list[str]]:
    """Return (found, least number of monochromatic L's seen, best grid rows)."""
    out = subprocess.run([str(exe), str(n), "100000000000", str(seed), "-", "0", str(smooth), str(seconds)],
                         capture_output=True, text=True).stdout.split("\n")
    head = out[0].split()
    rows = [r for r in out[1:] if r]
    if head[0] == "FOUND":
        return True, 0, rows
    return False, int(head[1]), rows


def main(argv: list[str]) -> int:
    n, seed, seconds = int(argv[0]), int(argv[1]), int(argv[2])
    smooth = int(argv[3]) if len(argv) > 3 and argv[3] != "--write" else 20
    with tempfile.TemporaryDirectory() as d:
        found, best, rows = run(build(Path(d)), n, seed, seconds, smooth)
    print(("FOUND" if found else f"best {best} monochromatic L's"), *rows, sep="\n")
    if found and "--write" in argv:
        rec = {"n": n, "lower_bound": n + 1, "colouring": rows,
               "source": f"lsw.c, seed {seed}, smoothing period {smooth}"}
        (HERE / "result.json").write_text(json.dumps(rec, indent=1) + "\n")
    return 0 if found else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
