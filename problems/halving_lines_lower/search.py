"""Search for point sets with many halving lines, and record them.

Run from the repo root:
    uv run python problems/halving_lines_lower/search.py SEEDFILE OUTPREFIX SECONDS RNGSEED
        compiles hopt.c (gcc -O2) and anneals the integer point set in SEEDFILE (one "x y" per
        line); every improvement is written to OUTPREFIX_n{n}_h{h}.txt
    uv run python problems/halving_lines_lower/search.py --record FILE...
        writes result.json from hopt output files (one witness per file; h read from the name)
    uv run python problems/halving_lines_lower/search.py --random N RNGSEED OUT
        writes N random integer points in general position (a seed for small tests)

Seeds used for the recorded sets: public rectilinear-crossing-number certificates from the
leaps-in-bounds collection (named in RESULT.md); they are not copied into this repo.
"""

from __future__ import annotations

import json
import random
import re
import subprocess
import sys
import tempfile
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).parent


def run(seedfile: str, outprefix: str, seconds: int, rngseed: int) -> str:
    with tempfile.TemporaryDirectory() as td:
        exe = Path(td) / "hopt"
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "hopt.c"), "-lm"], check=True)
        r = subprocess.run([str(exe), seedfile, outprefix, str(seconds), str(rngseed)],
                           check=True, capture_output=True, text=True)
        return r.stdout + r.stderr


def random_points(n: int, rngseed: int) -> list[tuple[int, int]]:
    rng = random.Random(rngseed)
    while True:
        pts = list({(rng.randrange(10**6), rng.randrange(10**6)) for _ in range(n)})
        if len(pts) == n and all(
            (b[0] - a[0]) * (c[1] - a[1]) != (b[1] - a[1]) * (c[0] - a[0]) for a, b, c in combinations(pts, 3)
        ):
            return pts


def record(files: list[str]) -> int:
    ws = []
    for f in files:
        pts = [[int(v) for v in line.split()] for line in Path(f).read_text().splitlines() if line.strip()]
        h = int(re.search(r"_h(\d+)", Path(f).name).group(1))
        ws.append({"n": len(pts), "halving_lines": h, "points": pts})
    ws.sort(key=lambda w: w["n"])
    out = {"description": "point sets in general position (integer coordinates) and their number of halving lines",
           "witnesses": ws}
    (HERE / "result.json").write_text(json.dumps(out) + "\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["--record"]:
        return record(args[1:])
    if args[:1] == ["--random"] and len(args) == 4:
        pts = random_points(int(args[1]), int(args[2]))
        Path(args[3]).write_text("".join(f"{x} {y}\n" for x, y in pts))
        return 0
    if len(args) == 4:
        print(run(args[0], args[1], int(args[2]), int(args[3])))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
