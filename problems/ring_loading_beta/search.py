"""Search for ring loading instances with large alpha (Schrijver–Seymour–Winkler sequence value).

Run from the repo root:  python3 problems/ring_loading_beta/search.py [--quick]

Compiles ring_sa.c (gcc) to a temporary binary and runs, on one core:
  A. simulated annealing from random starts, several (N, m);
  B. annealing warm-started from the published 9/8 certificates (Maks23 m = 14, Nguyen m = 15),
     rescaled to finer denominators and with zero pairs inserted to allow larger m.
Prints one summary line per run and writes the best instance found to result.json
(numerators over a common denominator). Floats appear only in the annealing heuristic;
alpha itself is computed exactly on integers by ring_sa.c and re-checked by verify.py.
"""

from __future__ import annotations

import json
import random
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "ring_sa.c"
OUT = HERE / "result.json"

# Published 9/8 certificates, numerators over 16 (pairs (u_i, v_i)).
MAKS23_M14 = [(6, 2), (3, 13), (12, 2), (8, 8), (2, 12), (11, 5), (4, 4),
              (5, 11), (12, 2), (8, 8), (2, 12), (13, 3), (2, 6), (12, 4)]
NGUYEN_M15 = [(12, 2), (5, 11), (4, 4), (11, 5), (2, 12), (8, 8), (12, 2), (5, 11),
              (4, 4), (4, 12), (12, 0), (1, 15), (12, 2), (8, 8), (0, 14)]


def build() -> Path:
    exe = Path(tempfile.mkdtemp()) / "ring_sa"
    subprocess.run(["gcc", "-O2", "-o", str(exe), str(SRC), "-lm"], check=True)
    return exe


def evaluate(exe: Path, n: int, pairs) -> tuple[int, int]:
    args = [str(x) for p in pairs for x in p]
    out = subprocess.run([str(exe), "eval", str(n), str(len(pairs)), *args],
                         check=True, capture_output=True, text=True).stdout.split()
    return int(out[0]), int(out[1])


def anneal(exe, n, m, seed, iters, t0, t1, dw, ts, start=None):
    cmd = [str(exe), "anneal_from" if start else "anneal", str(n), str(m), str(seed),
           str(iters), str(t0), str(t1), str(dw), str(ts)]
    if start:
        cmd += [str(x) for p in start for x in p]
    out = list(map(int, subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.split()))
    a, c, flat = out[0], out[1], out[2:]
    return a, c, [(flat[2 * i], flat[2 * i + 1]) for i in range(m)]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    quick = "--quick" in args
    exe = build()
    rng = random.Random(20261212)
    best = (Fraction(0), None, None, None)
    runs = []
    t_start = time.time()

    def record(tag, n, a, c, pairs):
        nonlocal best
        val = Fraction(a, n)
        runs.append((tag, n, len(pairs), str(val), c))
        print(f"{tag:28s} N={n:2d} m={len(pairs):2d} alpha={val} ({float(val):.5f}) minimizers={c}", flush=True)
        if val > best[0]:
            best = (val, n, pairs, tag)

    for name, cert in (("maks23", MAKS23_M14), ("nguyen", NGUYEN_M15)):
        a, c = evaluate(exe, 16, cert)
        record(f"published {name}", 16, a, c, cert)

    iters = 20000 if quick else 300000
    # A. random starts
    for n in ([16] if quick else [16, 20, 24, 32]):
        for m in ([14] if quick else [12, 14, 16, 18, 20]):
            for dw in (0, 4):
                a, c, p = anneal(exe, n, m, rng.randrange(10**9), iters, 2.0, 0.05, dw, 1.5)
                record(f"random dw={dw}", n, a, c, p)
    # B. warm starts from the 9/8 certificates
    for name, cert in (("maks23", MAKS23_M14), ("nguyen", NGUYEN_M15)):
        for scale in ([2] if quick else [2, 3]):
            n = 16 * scale
            for extra in ([1] if quick else [0, 1, 2, 4]):
                for t0, dw in ([(0.5, 0)] if quick else [(0.5, 0), (1.5, 0), (1.5, 4)]):
                    pairs = [(u * scale, v * scale) for u, v in cert]
                    for _ in range(extra):
                        pairs.insert(rng.randrange(len(pairs) + 1), (0, 0))
                    a, c, p = anneal(exe, n, len(pairs), rng.randrange(10**9), iters, t0, 0.02, dw, 1.5,
                                     start=pairs)
                    record(f"warm {name} +{extra} T0={t0} dw={dw}", n, a, c, p)

    val, n, pairs, tag = best
    print(f"best alpha = {val} = {float(val):.6f} (N={n}, m={len(pairs)}); total {time.time() - t_start:.0f}s")
    if not quick:
        OUT.write_text(json.dumps({
            "convention": "alpha = min_z max_{k=1..m} |P_k - (S - P_k)|, z_i in {v_i, -u_i}",
            "denominator": n,
            "u": [u for u, _ in pairs],
            "v": [v for _, v in pairs],
            "alpha": [val.numerator, val.denominator],
            "source": f"best instance from search.py, first found by run '{tag}'; see RESULT.md",
        }, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
