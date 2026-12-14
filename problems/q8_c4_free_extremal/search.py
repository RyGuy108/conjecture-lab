"""Search for large C4-free subgraphs of the hypercube Q_n (target: 683 edges in Q_8).

Run from the repo root:
    uv run python problems/q8_c4_free_extremal/search.py            # rewrite result.json
    uv run python problems/q8_c4_free_extremal/search.py --try683 SECONDS [SEED]

A subgraph of Q_n is C4-free exactly when it contains no whole square (2-face), so the
search works on the complement: a set R of edges meeting every square. c4free_ls.c is a
weighted local search (NuMVC-style square weights) over such R. This script compiles it with
gcc -O2 in a temporary directory, runs it on one core, and writes the resulting edge sets to
result.json, which verify.py re-checks.

The default run records, for n = 3..8, the first edge set the search finds of the known
optimal size ex(Q_n, C_4) = 9, 24, 56, 132, 304 (arXiv:2611.27284, Table 1) and 682 for
n = 8 (the best known; arXiv:2611.27284 Theorem 1.2), each with seed 1. It is deterministic
(about 1 s). --try683 runs the search on Q_8 with target 683 edges for the given time.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULT = HERE / "result.json"
SOURCE = HERE / "c4free_ls.c"

# n -> number of edges to look for (known values; 682 is the best known for n = 8)
TARGETS = {3: 9, 4: 24, 5: 56, 6: 132, 7: 304, 8: 682}


def n_edges(n: int) -> int:
    return n << (n - 1)


def run_ls(n: int, edges_wanted: int, seed: int = 1, max_steps: int = 10**9,
           time_limit: int | None = None) -> list[list[int]]:
    """Run c4free_ls on Q_n and return the best C4-free edge set it wrote."""
    with tempfile.TemporaryDirectory() as tmp:
        exe, out = Path(tmp) / "c4free_ls", Path(tmp) / "out.txt"
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(SOURCE)], check=True)
        cmd = [str(exe), str(n), str(n_edges(n) - edges_wanted), str(seed), str(max_steps), str(out)]
        if time_limit is not None:
            cmd.append(str(time_limit))
        subprocess.run(cmd, check=True, capture_output=True)
        return sorted([int(a), int(b)] for a, b in (line.split() for line in out.read_text().splitlines()))


def is_c4_free(n: int, edges: list[list[int]]) -> bool:
    es = {(min(u, v), max(u, v)) for u, v in edges}
    for x in range(1 << n):
        for i in range(n):
            for j in range(i + 1, n):
                if x >> i & 1 or x >> j & 1:
                    continue
                a, b = x | 1 << i, x | 1 << j
                if {(x, a), (x, b), (a, a | b), (b, a | b)} <= es:
                    return False
    return True


def record() -> dict:
    entries = []
    for n, want in TARGETS.items():
        edges = run_ls(n, want)
        assert len(edges) == want and is_c4_free(n, edges)
        entries.append({"n": n, "size": len(edges), "edges": edges})
    return {
        "description": "C4-free subgraphs of Q_n found by search.py (c4free_ls.c, seed 1); "
                       "vertices are integers 0..2^n-1, edges are pairs differing in one bit.",
        "entries": entries,
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "--try683":
        secs = int(args[1])
        seed = int(args[2]) if len(args) > 2 else 1
        edges = run_ls(8, 683, seed=seed, max_steps=10**15, time_limit=secs)
        ok = is_c4_free(8, edges)
        print(f"best: {len(edges)} edges, C4-free: {ok}")
        if len(edges) >= 683 and ok:
            out = HERE / "q8_683_candidate.json"
            out.write_text(json.dumps({"entries": [{"n": 8, "size": len(edges), "edges": edges}]}))
            print(f"wrote {out}")
        return 0
    RESULT.write_text(json.dumps(record(), separators=(",", ":")) + "\n")
    print(f"wrote {RESULT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
