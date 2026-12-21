"""Cube-and-conquer probe for row 6 at n = 26: split the CNF on the colours of pairs at
vertex 1 and run CaDiCaL (the `cadical` binary on PATH; 1.7.3 was used) on each cube with a
wall-clock limit, two cubes at a time. Search-side code: an UNSAT cube here has no proof.

    python3 cube_g6.py CNF K SECONDS OUT.jsonl [FIRST LAST [sample=COUNT:SEED]] [--sat]

CNF is search.build(26, 6) in DIMACS (search.write_dimacs). The cube variables are x(0, j)
for j = 2..K+1, i.e. the pairs {1,3}, ..., {1,K+2} in 1-based labels ({1,2} is already the
CNF's unit clause). Cube c (0 <= c < 2^K) sets x(0, 1+b) true (red) iff bit b-1 of c is 1.
FIRST..LAST is a range of cube numbers; sample=COUNT:SEED instead runs COUNT cubes drawn by
random.Random(SEED). Each line of OUT.jsonl: {"cube", "units", "result" (SAT, UNSAT or
UNKNOWN), "seconds"}; a SAT model goes to OUT.cube<c>.model. CaDiCaL runs with --unsat
unless --sat is given.
"""

from __future__ import annotations

import json
import random
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

N = 26


def var(i: int, j: int, n: int = N) -> int:
    """Variable of pair (i, j), 0-based, i < j: 1 + its rank in lexicographic order."""
    return i * n - i * (i + 1) // 2 + (j - i)


def cube_units(c: int, k: int) -> list[int]:
    return [var(0, 1 + b) if (c >> (b - 1)) & 1 else -var(0, 1 + b) for b in range(1, k + 1)]


def main(argv: list[str]) -> int:
    cnf_path, k, sec, out = argv[0], int(argv[1]), int(argv[2]), argv[3]
    first = int(argv[4]) if len(argv) > 4 else 0
    last = int(argv[5]) if len(argv) > 5 else (1 << k) - 1
    cubes: list[int] | range = range(first, last + 1)
    if len(argv) > 6 and argv[6].startswith("sample="):
        cnt, sd = map(int, argv[6][len("sample="):].split(":"))
        cubes = sorted(random.Random(sd).sample(range(1 << k), cnt))
    mode = "--sat" if "--sat" in argv else "--unsat"
    head, body = open(cnf_path).read().split("\n", 1)
    _, _, nv, nc = head.split()

    def run(c: int) -> dict:
        units = cube_units(c, k)
        text = f"p cnf {nv} {int(nc) + k}\n" + body + "".join(f"{u} 0\n" for u in units)
        t0 = time.time()
        p = subprocess.run(["nice", "-n", "10", "timeout", str(sec + 5), "cadical", "-q",
                            "-t", str(sec), mode], input=text, capture_output=True, text=True)
        res = {10: "SAT", 20: "UNSAT"}.get(p.returncode, "UNKNOWN")
        if res == "SAT":
            open(f"{out}.cube{c}.model", "w").write(p.stdout)
        return {"cube": c, "units": units, "result": res, "seconds": round(time.time() - t0, 1)}

    with ThreadPoolExecutor(2) as ex, open(out, "a") as f:
        for r in ex.map(run, cubes):
            f.write(json.dumps(r) + "\n")
            f.flush()
            print(r["cube"], r["result"], r["seconds"], flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
