"""Search for C6-free graphs with many edges: ex(n, C6) for n = 38..41.

Run from the repo root:
    uv run python problems/ex_c6_small/search.py lns N SECONDS [SEED] [--start FILE] [--out FILE]
    uv run python problems/ex_c6_small/search.py anneal N SECONDS [SEED] [--out FILE]

Both commands compile a C program from this folder with gcc -O2 in a temporary directory,
run it on one core, and write the best C6-free graph found as JSON
{"n": N, "edges": [[u, v], ...], "edge_count": E}. Every graph is re-checked here with
is_c6_free before it is written.

- lns: c6_lns.c, an iterated local search. Its main move deletes the edges at a random
  vertex x and re-adds the largest neighbourhood x can have: a set S with no simple path of
  length 4 between two members of S in G - x (exactly the condition for G to stay C6-free).
- anneal: c6_anneal.c, simulated annealing on E - 1.5 * (number of 6-cycles) with cyclic
  cooling restarts; at each C6-free state with at least best(N) - 1 edges it also computes
  the best one-vertex extension and reports graphs on N + 1 vertices ("EXT" lines).

The recorded witnesses in result.json (n = 37..41) came from these programs; RESULT.md gives
the runs and times. Building them again takes minutes, so the tests run short checks only.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def is_c6_free(n: int, edges: list[list[int]]) -> bool:
    """True iff the graph has no 6-cycle. Path search from the smallest cycle vertex."""
    nbrs = [set() for _ in range(n)]
    for u, v in edges:
        nbrs[u].add(v)
        nbrs[v].add(u)

    def extend(s: int, path: list[int]) -> bool:
        v = path[-1]
        if len(path) == 6:
            return s in nbrs[v]
        for w in nbrs[v]:
            if w > s and w not in path:
                path.append(w)
                if extend(s, path):
                    return True
                path.pop()
        return False

    return not any(extend(s, [s]) for s in range(n))


def parse_edges(text: str) -> list[list[int]]:
    out = []
    for tok in text.split():
        if "-" in tok:
            a, b = tok.split("-")
            out.append(sorted([int(a), int(b)]))
    return sorted(out)


def compile_run(source: str, args: list[str]) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / "prog"
        subprocess.run(["gcc", "-O2", "-o", str(exe), str(HERE / source), "-lm"], check=True)
        res = subprocess.run([str(exe), *args], check=True, capture_output=True, text=True)
        return res.stdout


def best_graph(stdout: str, prefix: str, n: int) -> list[list[int]]:
    lines = [ln for ln in stdout.splitlines() if ln.startswith(prefix)]
    if not lines:
        return []
    return parse_edges(lines[-1].split(":", 1)[1])


def run_lns(n: int, seconds: int, seed: int = 1, start: str | None = None) -> list[list[int]]:
    args = [str(n), str(seed), str(seconds), "0.05", "3"]
    if start is not None:
        args.append(start)
    return best_graph(compile_run("c6_lns.c", args), "BEST", n)


def run_anneal(n: int, seconds: int, seed: int = 1) -> list[list[int]]:
    args = [str(n), "1", str(seed), "100000000000", "2.0", "1.5", str(seconds), "1000000", "1000000",
            "300000000"]
    return best_graph(compile_run("c6_anneal.c", args), "BEST", n)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["lns", "anneal"])
    ap.add_argument("n", type=int)
    ap.add_argument("seconds", type=int)
    ap.add_argument("seed", type=int, nargs="?", default=1)
    ap.add_argument("--start")
    ap.add_argument("--out")
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    if a.mode == "lns":
        edges = run_lns(a.n, a.seconds, a.seed, a.start)
    else:
        edges = run_anneal(a.n, a.seconds, a.seed)
    if not is_c6_free(a.n, edges):
        print("search output contains a C6", file=sys.stderr)
        return 1
    rec = {"n": a.n, "edges": edges, "edge_count": len(edges)}
    print(f"n={a.n}: {len(edges)} edges, C6-free")
    if a.out:
        Path(a.out).write_text(json.dumps(rec) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
