"""Compile and run search.cpp, and write what it finds to order13.json (order 13) or print it.

Run from the repo root (needs g++ and the nauty library, Debian package libnauty-dev):
    uv run python problems/attacking_robber_small/search.py          # orders 7 to 12: under a second of CPU time
    uv run python problems/attacking_robber_small/search.py 13       # order 13: about 40 seconds; rewrites order13.json

search.cpp is a separate program from verify.py: other language, other solver code, isomorphism by nauty.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(order: int, binary: str) -> list[list]:
    done = subprocess.run(
        [binary, str(order)], capture_output=True, text=True, check=True
    )
    print(done.stderr, end="", file=sys.stderr)
    rows = [line.split() for line in done.stdout.splitlines()]
    return sorted([graph, int(cc), int(c)] for graph, cc, c in rows)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    orders = [int(a) for a in args] or list(range(7, 13))
    with tempfile.TemporaryDirectory() as folder:
        binary = str(Path(folder) / "robber")
        subprocess.run(
            [
                "g++",
                "-O2",
                "-std=c++17",
                "-o",
                binary,
                str(HERE / "search.cpp"),
                "-lnauty",
            ],
            check=True,
            capture_output=True,
        )
        for order in orders:
            rows = run(order, binary)
            print(f"order {order}: {len(rows)} connected graphs with cc >= 4")
            for graph, cc, c in rows:
                print(f"  {graph} cc = {cc} c = {c}")
            if order == 13:
                record = {
                    "order": 13,
                    "count": len(rows),
                    "count_gap_two": sum(1 for _, cc, c in rows if cc - c >= 2),
                    "graphs_cc_c": rows,
                }
                (HERE / "order13.json").write_text(
                    json.dumps(record, indent=1) + "\n", encoding="utf-8"
                )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
