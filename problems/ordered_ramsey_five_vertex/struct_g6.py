"""Structured search for 2-colourings of ordered K_n with no monochromatic increasing G6
(row 6): colourings constant on the orbits of a group acting on the pairs of [n].

    python3 struct_g6.py CLASS N SECONDS OUT_PREFIX [--seed=S]

CLASS is one of
  rev      c{i,j} = c{n+1-j, n+1-i}            (invariant under reversing the order)
  perP     c{i,j} = c{i+P, j+P} when j+P <= n   (P = 2, 3, ...; P = 1 is "depends on j - i")
  revperP  both
Pairs in one orbit share a variable (union-find). Reversal with colour swap is impossible:
the pairs {i, n+1-i} are fixed by reversal and would need c != c. The CNF has, for every
increasing 5-subset, the clauses "not all red" and "not all blue" on its six G6 pairs
(duplicates and tautologies removed), and the unit clause "orbit of {1,2} is red" (colour
swap commutes with the group, so this loses nothing). Runs `cadical` (1.7.3 was used) under
nice and timeout; on SAT writes OUT_PREFIX.json in the format verify.py reads. Search-side
code: verify.py rechecks any colouring it writes; UNSAT here concerns only the class.
"""
from __future__ import annotations

import itertools
import json
import subprocess
import sys

G6 = [(1, 2), (1, 3), (2, 3), (2, 5), (3, 4), (4, 5)]


def orbits(cls: str, n: int) -> dict[tuple[int, int], int]:
    pairs = list(itertools.combinations(range(1, n + 1), 2))
    parent = {e: e for e in pairs}

    def find(e):
        while parent[e] != e:
            parent[e] = parent[parent[e]]
            e = parent[e]
        return e

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)

    period = None
    if cls.startswith("revper"):
        period = int(cls[6:])
    elif cls.startswith("per"):
        period = int(cls[3:])
    for i, j in pairs:
        if cls.startswith("rev"):
            union((i, j), (n + 1 - j, n + 1 - i))
        if period and j + period <= n:
            union((i, j), (i + period, j + period))
    reps = sorted({find(e) for e in pairs})
    num = {r: k + 1 for k, r in enumerate(reps)}
    return {e: num[find(e)] for e in pairs}


def build(cls: str, n: int) -> tuple[int, list[list[int]], dict]:
    var = orbits(cls, n)
    cl = set()
    for t in itertools.combinations(range(1, n + 1), 5):
        vs = sorted({var[t[a - 1], t[b - 1]] for a, b in G6})
        cl.add(tuple(vs))
        cl.add(tuple(-v for v in vs))
    clauses = sorted(cl) + [(var[1, 2],)]
    return max(var.values()), [list(c) for c in clauses], var


def main(argv: list[str]) -> int:
    cls, n, sec, out = argv[0], int(argv[1]), int(argv[2]), argv[3]
    seed = next((a.split("=")[1] for a in argv if a.startswith("--seed=")), "0")
    nv, clauses, var = build(cls, n)
    text = f"p cnf {nv} {len(clauses)}\n" + "".join(" ".join(map(str, c)) + " 0\n"
                                                     for c in clauses)
    p = subprocess.run(["nice", "-n", "10", "timeout", str(sec + 10), "cadical", "-q",
                        f"--seed={seed}", "-t", str(sec)], input=text, capture_output=True,
                       text=True)
    res = {10: "SAT", 20: "UNSAT"}.get(p.returncode, "UNKNOWN")
    print(cls, n, "vars", nv, "clauses", len(clauses), res, flush=True)
    if res == "SAT":
        lits = {int(x) for line in p.stdout.splitlines() if line.startswith("v")
                for x in line.split()[1:]}
        red = sorted([i, j] for (i, j), v in var.items() if v in lits)
        rec = {"lower_bounds": [{"row": 6, "n": n, "claim": f"R_ord(G6) >= {n + 1}",
                                 "red_edges": red}]}
        open(out + ".json", "w").write(json.dumps(rec) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
