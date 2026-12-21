"""Search for large induced forests in Q_n (upper bounds on the decycling number of Q_n).

Run from the repo root:
    python3 problems/hypercube_decycling/search.py N SECS SEED OUT.json [--m M --gens G1,...,GN]
                                                   [--p P] [--start FILE]

Compiles search.c (gcc) and anneals induced forests in the Cayley graph Cay(F_2^M, S),
S = {G1..GN} (default M = N and S = unit vectors, which is Q_N itself). The generators must
be distinct and nonzero; then pi: F_2^N -> F_2^M with pi(e_i) = G_i makes every forest F' of
the Cayley graph lift to the forest pi^{-1}(F') of Q_N with 2^(N-M) |F'| vertices (a cycle
in the lift would map to a closed walk in F' that never steps straight back, which a forest
does not have). The lifted forest is written to OUT.json in verify.py's format.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def build(workdir: Path) -> Path:
    exe = workdir / "hd_search"
    gcc = shutil.which("gcc") or shutil.which("cc")
    if gcc is None:
        raise RuntimeError("gcc not found")
    subprocess.run([gcc, "-O2", "-o", str(exe), str(HERE / "search.c"), "-lm"], check=True)
    return exe


def anneal(m: int, gens: list[int], secs: float, seed: int, p: float = 0.02,
           start: list[int] | None = None) -> list[int]:
    """Best forest found in Cay(F_2^m, gens), as a sorted vertex list."""
    if len(set(gens)) != len(gens) or any(not 0 < g < (1 << m) for g in gens):
        raise ValueError("generators must be distinct and nonzero")
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        exe = build(tdp)
        startf = "-"
        if start is not None:
            startf = str(tdp / "start.txt")
            Path(startf).write_text("".join(f"{v}\n" for v in start))
        out = tdp / "best.txt"
        subprocess.run([str(exe), str(m), str(secs), str(seed), str(p), str(out), startf,
                        *map(str, gens)], check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
        return sorted(int(x) for x in out.read_text().split())


def lift(n: int, m: int, gens: list[int], quotient_forest: list[int]) -> list[int]:
    """pi^{-1}(F') in Q_n, pi(x) = xor of gens[i] over the set bits i of x."""
    if m == n and gens == [1 << i for i in range(n)]:
        return sorted(quotient_forest)
    want = set(quotient_forest)
    out = []
    for x in range(1 << n):
        y = 0
        for i in range(n):
            if x >> i & 1:
                y ^= gens[i]
        if y in want:
            out.append(x)
    return out


def entry(n: int, forest: list[int]) -> dict:
    return {"n": n, "claim": f"decycling(Q_{n}) <= {(1 << n) - len(forest)}", "forest": forest}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int)
    ap.add_argument("secs", type=float)
    ap.add_argument("seed", type=int)
    ap.add_argument("out")
    ap.add_argument("--m", type=int)
    ap.add_argument("--gens")
    ap.add_argument("--p", type=float, default=0.02)
    ap.add_argument("--start")
    a = ap.parse_args(argv)
    m = a.m if a.m is not None else a.n
    gens = [int(g) for g in a.gens.split(",")] if a.gens else [1 << i for i in range(a.n)]
    if len(gens) != a.n:
        raise SystemExit("need exactly n generators")
    start = [int(v) for v in Path(a.start).read_text().split()] if a.start else None
    fq = anneal(m, gens, a.secs, a.seed, a.p, start)
    forest = lift(a.n, m, gens, fq)
    Path(a.out).write_text(json.dumps({"upper_bounds": [entry(a.n, forest)]}) + "\n")
    print(f"quotient forest {len(fq)} of {1 << m}; lifted forest {len(forest)} in Q_{a.n}; "
          f"decycling(Q_{a.n}) <= {(1 << a.n) - len(forest)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
