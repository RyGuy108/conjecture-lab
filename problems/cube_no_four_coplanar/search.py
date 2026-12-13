"""Search for large no-four-coplanar sets in {0..n-1}^3 with the C helper coplanar_ls.c.

Run from the repo root:
    python3 problems/cube_no_four_coplanar/search.py N K0 SEED SECONDS [--record]

Compiles coplanar_ls.c with gcc, runs it once (one core) for SECONDS, and prints the largest
valid set found. With --record the set is merged into result.json (kept only if larger than
the recorded witness for that n). verify.py re-checks result.json independently.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
RESULT = HERE / "result.json"


def build(tmp: Path) -> Path:
    exe = tmp / "coplanar_ls"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "coplanar_ls.c")], check=True)
    return exe


def parse_sets(text: str) -> list[tuple[int, list[list[int]]]]:
    toks = text.split()
    out, i = [], 0
    while i < len(toks):
        n, k = int(toks[i]), int(toks[i + 1])
        pts = [[int(toks[i + 2 + 3 * j + t]) for t in range(3)] for j in range(k)]
        out.append((n, pts))
        i += 2 + 3 * k
    return out


def run(n: int, k0: int, seed: int, seconds: int, init: Path | None = None) -> list[list[int]]:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        exe = build(tmp)
        out = tmp / "sets.txt"
        cmd = [str(exe), str(n), str(k0), str(seed), str(seconds), str(out)]
        if init is not None:
            cmd.append(str(init))
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
        sets = parse_sets(out.read_text()) if out.exists() else []
    return max((p for _, p in sets), key=len, default=[])


def record(n: int, pts: list[list[int]]) -> None:
    data = json.loads(RESULT.read_text()) if RESULT.exists() else {"witnesses": []}
    wits = [w for w in data["witnesses"] if w["n"] != n]
    old = [w for w in data["witnesses"] if w["n"] == n]
    if old and old[0]["claim_size"] >= len(pts):
        return
    wits.append({"n": n, "claim_size": len(pts), "points": sorted(pts)})
    data["witnesses"] = sorted(wits, key=lambda w: w["n"])
    RESULT.write_text(json.dumps(data, separators=(",", ":")) + "\n")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    rec = "--record" in args
    args = [a for a in args if a != "--record"]
    n, k0, seed, secs = (int(a) for a in args[:4])
    init = Path(args[4]) if len(args) > 4 else None
    pts = run(n, k0, seed, secs, init)
    print(f"n={n}: best size {len(pts)}")
    if rec and pts:
        record(n, pts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
