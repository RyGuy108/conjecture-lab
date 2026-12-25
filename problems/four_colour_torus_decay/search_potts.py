"""Build the records potts_*.json.gz from crosscheck_potts.c, or compare them with it.

    gcc -O3 -march=native -o /tmp/crosscheck_potts problems/four_colour_torus_decay/crosscheck_potts.c -lgmp
    uv run python problems/four_colour_torus_decay/search_potts.py /tmp/crosscheck_potts compare [name ...]
    uv run python problems/four_colour_torus_decay/search_potts.py /tmp/crosscheck_potts write [name ...]

names: q4 q5 q3 q4_upper q3_upper. Run times are in RESULT.md. The constants were found by hand from floating-point
values of the defects; verify_potts.py checks them. This file is no part of the check.
"""

from __future__ import annotations

import gzip
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
CONSTANTS = {
    "q4": (4, [0, 1], 8, 7, [353, 2000], [13, 125], [47, 50], [24, 25], [1, 100]),
    "q5": (5, [0, 1], 6, 5, [67, 1000], [37, 1000], [37, 50], [77, 100], [1, 100]),
    "q3": (3, [61, 256], 8, 9, [193, 1000], [29, 250], [97, 100], [973, 1000], [1, 125]),
    "q4_upper": (4, [3, 32], 6, 5, [17, 100], [49, 500], [91, 100], [47, 50], [1, 100]),
    "q3_upper": (3, [19, 64], 6, 5, [37, 200], [27, 250], [47, 50], [24, 25], [1, 125]),
}
NAMES = ("q", "w0", "seed", "height", "q_seed", "p_seed", "gap_even", "gap_all", "decay")


def run(binary: str, q: int, sites: int, cyclic: bool, lengths: list[int]) -> dict[str, list[int]]:
    command = [binary, str(q), str(sites), str(int(cyclic)), *map(str, lengths)]
    lines = subprocess.run(command, capture_output=True, text=True, check=True).stdout.splitlines()
    return {line.split()[0]: [int(x) for x in line.split()[1:]] for line in lines}


def build(binary: str, name: str) -> dict:
    record = dict(zip(NAMES, CONSTANTS[name], strict=True))
    q, seed, height = record["q"], record["seed"], record["height"]
    record["ring"] = {str(m): run(binary, q, m, True, [seed, 2 * seed]) for m in range(2, seed + 1)}
    record["path"] = {str(h): run(binary, q, h, False, [2 * seed])[str(2 * seed)] for h in (height - 2, height)}
    return record


def main() -> int:
    binary, action, names = sys.argv[1], sys.argv[2], sys.argv[3:] or list(CONSTANTS)
    for name in names:
        path = HERE / f"potts_{name}.json.gz"
        record = build(binary, name)
        if action == "write":
            path.write_bytes(gzip.compress(json.dumps(record).encode(), mtime=0))
        elif json.loads(gzip.decompress(path.read_bytes())) != record:
            print(f"{path.name}: DIFFERENT")
            return 1
        print(f"{path.name}: {'written' if action == 'write' else 'equal'}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
