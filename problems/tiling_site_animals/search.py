"""Count fixed site animals on the node graphs of the rhombille (dice) and kisrhombille
tilings with two independent C programs, and write result.json.

Run from the repo root:
    uv run python problems/tiling_site_animals/search.py --run dice 12     # quick demo
    uv run python problems/tiling_site_animals/search.py --record          # rebuild result.json from data/

Programs (both plain C, gcc -O2):
- program_a_redelmeier.c: Redelmeier's algorithm on a periodic incidence table over the
  triangular lattice (cell types t per period cell); each animal is rooted at its minimum
  cell in the lattice order (y, x, t). `SWAP=1` reflects the lattice, which changes the
  root order and the search tree. Optional split: `rank P SPLIT` runs every P-th subtree at
  depth SPLIT (sum the ranks for n > SPLIT).
- program_b_geometric.c: written separately; builds nodes from Euclidean coordinates
  (a/12, b*sqrt(3)/12) and joins them by an integer squared-distance rule; each animal is
  attributed to its maximum node in the Euclidean order (y, x). Optional `rank P` splits
  over the period-cell representatives.
The long runs (hours of CPU) are recorded in data/; --record only parses those logs.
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
OEIS_LEN = {"A378416": 16, "A379178": 13}
LAT = {"A378416": "dice", "A379178": "kisrhombille"}


def compile_and_run(src: str, args: list[str]) -> str:
    with tempfile.TemporaryDirectory() as td:
        exe = Path(td) / "prog"
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / src)], check=True)
        return subprocess.run([str(exe), *args], check=True, capture_output=True, text=True).stdout


def parse_counts(text: str) -> dict[int, int]:
    out = {}
    for line in text.splitlines():
        m = re.fullmatch(r"\s*(\d+)\s+(\d+)\s*", line)
        if m:
            out[int(m.group(1))] = int(m.group(2))
    return out


def merged(files: list[str], split: int | None) -> dict[int, int]:
    """Sum split runs: for n <= split every rank holds the full count (program A),
    otherwise the ranks partition the animals."""
    runs = [parse_counts((DATA / f).read_text()) for f in files]
    out = {}
    for n in runs[0]:
        if split is not None and n <= split:
            out[n] = runs[0][n]
        else:
            out[n] = sum(r[n] for r in runs)
    return out


def record() -> int:
    a_dice = parse_counts((DATA / "A_dice_20_merged.txt").read_text())
    a_kisr = parse_counts((DATA / "A_kisr_16_merged.txt").read_text())
    b_dice = merged([f"B_dice20_{r}.txt" for r in range(3)], None)
    b_kisr = merged([f"B_kisr16_{r}.txt" for r in range(3)], None)
    progs = {"A378416": (a_dice, b_dice), "A379178": (a_kisr, b_kisr)}
    seqs = {}
    for name, (a, b) in progs.items():
        top = max(a)
        terms = []
        for n in range(1, top + 1):
            vals = [a[n]] + ([b[n]] if n in b else [])
            terms.append({"n": n, "values": vals})
        seqs[name] = {"lattice": LAT[name], "published_terms": OEIS_LEN[name], "terms": terms}
    out = {
        "description": "fixed site animals (connected node sets up to translation) on tiling node graphs; values = [program A, program B]",
        "sequences": seqs,
    }
    (HERE / "result.json").write_text(json.dumps(out, indent=1) + "\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["--record"]:
        return record()
    if args[:1] == ["--run"] and len(args) == 3:
        lat, n = args[1], args[2]
        a = parse_counts(compile_and_run("program_a_redelmeier.c", ["kisr" if lat == "kisrhombille" else lat, n]))
        b = parse_counts(compile_and_run("program_b_geometric.c", ["kisr" if lat == "kisrhombille" else lat, n]))
        for k in sorted(a):
            print(k, a[k], b.get(k), "ok" if a[k] == b.get(k) else "DIFFER")
        return 0 if a == b else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
