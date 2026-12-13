"""Decide 3-colourability of the sampler's HARD graphs with CaDiCaL (search side, not trusted).

Usage: python sat_filter.py OUT_JSONL < sampler_output
Reads "HARD <tag> n m u v u v ..." lines and the final "STAT ..." line from stdin. For each
graph, SAT-solves "proper 3-colouring" (variable 3v + c + 1: vertex v has colour c; vertex 0
fixed to colour 0). A satisfying assignment is checked edge by edge here. Graphs reported
unsatisfiable are appended to OUT_JSONL as candidate witnesses (girth and the certificate are
re-checked later by verify.py, never trusted from here). Prints running counts.
"""
from __future__ import annotations

import json
import sys
import time

from pysat.solvers import Solver


def colouring_cnf(n: int, edges: list[tuple[int, int]]) -> list[list[int]]:
    var = lambda v, c: 3 * v + c + 1  # noqa: E731
    cls = [[var(v, 0), var(v, 1), var(v, 2)] for v in range(n)]
    for u, v in edges:
        for c in range(3):
            cls.append([-var(u, c), -var(v, c)])
    cls.append([var(0, 0)])
    return cls


def main() -> int:
    out = sys.argv[1]
    seen = sat = unsat = 0
    t0 = time.time()
    for line in sys.stdin:
        if line.startswith("STAT"):
            print(line.strip(), flush=True)
            continue
        if not line.startswith("HARD"):
            continue
        t = line.split()
        n = int(t[2])
        nums = list(map(int, t[4:]))
        edges = list(zip(nums[0::2], nums[1::2]))
        seen += 1
        with Solver(name="cadical195", bootstrap_with=colouring_cnf(n, edges)) as s:
            res = s.solve()
            model = s.get_model() if res else None
        if res:
            pos = set(x for x in model if x > 0)
            col = {}
            for v in range(n):
                cs = [c for c in range(3) if 3 * v + c + 1 in pos]
                col[v] = cs[0]
            assert all(col[u] != col[v] for u, v in edges)
            sat += 1
        else:
            unsat += 1
            with open(out, "a") as f:
                f.write(json.dumps({"n": n, "edges": edges, "tag": t[1]}) + "\n")
            print(f"UNSAT candidate n={n} m={len(edges)}", flush=True)
        if seen % 100 == 0:
            print(f"progress hard={seen} sat={sat} unsat={unsat} t={time.time() - t0:.0f}s", flush=True)
    print(f"done hard={seen} sat={sat} unsat={unsat} t={time.time() - t0:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
