"""Search for small Turán (n, k, r)-systems: b r-subsets of [n] such that every k-subset contains one.

search.c is a weighted local search (tabu swaps that add an r-subset inside an uncovered
k-subset and drop the block whose removal uncovers the least weight; weights of uncovered
k-subsets grow each step). Its seed is a command-line argument, so runs are reproducible.

Run from the repo root:
    uv run python problems/turan_four_uniform_small/search.py N K R B [SEED] [OUT.json]

Writes {"upper_bounds": [{"n", "k", "r", "claim", "blocks"}]} with vertices 1..n when the
search covers every k-subset with B blocks.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build(outdir: Path) -> Path:
    exe = outdir / "turan_search"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / "search.c")], check=True)
    return exe


def search(n: int, k: int, r: int, b: int, seed: int = 1, iters: int = 50_000_000) -> list[list[int]] | None:
    """Return b blocks (1-based, sorted) covering every k-subset, or None if the run fails."""
    with tempfile.TemporaryDirectory() as tmp:
        exe = build(Path(tmp))
        out = subprocess.run(
            [str(exe), str(n), str(k), str(r), str(b), str(iters), str(seed)],
            check=True, capture_output=True, text=True,
        ).stdout.splitlines()
    if not out or not out[0].endswith("uncovered=0"):
        return None
    return sorted(sorted(int(x) + 1 for x in line.split()) for line in out[1:] if line.strip())


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    n, k, r, b = (int(a) for a in args[:4])
    seed = int(args[4]) if len(args) > 4 else 1
    blocks = search(n, k, r, b, seed)
    if blocks is None:
        print(f"no {b}-block ({n},{k},{r}) system found with seed {seed}", file=sys.stderr)
        return 1
    entry = {"n": n, "k": k, "r": r, "claim": f"T({n},{k},{r}) <= {b}", "blocks": blocks}
    text = '{"upper_bounds": [\n' + json.dumps(entry) + "\n]}\n"
    if len(args) > 5:
        Path(args[5]).write_text(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
