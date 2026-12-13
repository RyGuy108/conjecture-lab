"""Search: cycles of 1..n with every 2ab-1 (or 2ab+1) prime (Sun, arXiv:1309.1679, Conj. 3.18).

    python3 problems/sun_2ab_prime_cycles/search.py HI [OUT] [STATS_EVERY]
    python3 problems/sun_2ab_prime_cycles/search.py heuristic [N1 N2 ...]   # evidence, floats

Compiles cycles.c (gcc -O2), runs it for s = -1 (n = 2..HI) and s = +1 (n = 1..HI), and writes the
insertion-chain certificate that verify.py replays to OUT (default result.json.gz next to this
file). n = 4 for s = +1 has no cycle and is recorded in "skip"; any other n without a cycle
("F" from the helper) is printed and makes the run fail. With STATS_EVERY = k, also prints, for n
divisible by k, the number of valid insertion slots and the degree of n (see RESULT.md).
"""

from __future__ import annotations

import gzip
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "cycles.c"
EXE = Path("/tmp/sun_2ab_cycles")


def build() -> Path:
    subprocess.run(["gcc", "-O2", "-o", str(EXE), str(SRC)], check=True)
    return EXE


def run(sign: int, lo: int, hi: int, seed: int = 1, stats: int = 0) -> tuple[dict, list, list]:
    """Return (version record, list of n with no cycle found, stats rows (n, slots, deg))."""
    out = subprocess.run([str(EXE), str(sign), str(lo), str(hi), str(seed), str(stats)],
                         capture_output=True, text=True, check=True).stdout
    steps: list = []
    fails: list[int] = []
    rows: list[tuple[int, int, int]] = []
    for line in out.splitlines():
        f = line.split()
        if f[0] == "I":
            steps.append(int(f[2]))
        elif f[0] == "B":
            steps.append([int(x) for x in f[2:]])
        elif f[0] == "F":
            fails.append(int(f[1]))
        elif f[0] == "S":
            rows.append((int(f[1]), int(f[2]), int(f[3])))
    # n = 1 for s = -1 is outside the conjecture (2*1*1 - 1 = 1); the helper reports it as F.
    fails = [n for n in fails if not (sign == -1 and n == 1)]
    first = 2 if sign == -1 else lo
    skip = [n for n in fails if sign == 1 and n == 4]
    rec = {"sign": sign, "lo": first, "hi": hi, "skip": skip, "steps": steps}
    return rec, [n for n in fails if n not in skip], rows


SMALL = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)


def weight(m: int) -> float:
    """Heuristic probability that the odd number m is prime: 0 if a prime in SMALL divides it,
    else (2 / ln m) * prod_{p in SMALL} p / (p - 1) (Cramer model on SMALL-rough numbers)."""
    corr = 1.0
    for p in SMALL:
        if m % p == 0:
            return 0.0
        corr *= p / (p - 1)
    return 2 * corr / math.log(m)


def is_prime_small(m: int) -> bool:
    """Deterministic Miller-Rabin for m < 3.3 * 10^24 (first 13 prime bases)."""
    if m < 2:
        return False
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
    for p in bases:
        if m % p == 0:
            return m == p
    d, r = m - 1, 0
    while d % 2 == 0:
        d, r = d // 2, r + 1
    for a in bases:
        x = pow(a, d, m)
        if x in (1, m - 1):
            continue
        for _ in range(r - 1):
            x = x * x % m
            if x == m - 1:
                break
        else:
            return False
    return True


def heuristic(samples: list[int], path: Path = HERE / "result.json.gz") -> list[tuple]:
    """Replay the recorded chains; at each sample n compare the actual degree of n and number of
    valid insertion slots in the cycle for n - 1 with the weighted predictions
    deg_pred = sum_j weight(2jn + s), slots_pred = sum over cycle edges ab of
    weight(2an + s) * weight(2bn + s). Returns rows (s, n, deg, deg_pred, slots, slots_pred)."""
    data = json.loads(gzip.decompress(path.read_bytes()))
    rows = []
    for v in data["versions"]:
        s = v["sign"]
        succ = [0] * (v["hi"] + 2)
        ns = [n for n in range(v["lo"], v["hi"] + 1) if n not in v["skip"]]
        for n, st in zip(ns, v["steps"]):
            if n in samples:
                deg = slots = 0
                dp = sp = 0.0
                for a in range(1, n):
                    b, ma, mb = succ[a], 2 * a * n + s, 2 * succ[a] * n + s
                    pa = is_prime_small(ma)
                    deg += pa
                    slots += pa and is_prime_small(mb)
                    dp += weight(ma)
                    sp += weight(ma) * weight(mb)
                rows.append((s, n, deg, dp, slots, sp))
            if isinstance(st, list):
                for k in range(n):
                    succ[st[k]] = st[(k + 1) % n]
            else:
                succ[n], succ[st] = succ[st], n
            if n >= max(samples):
                break
    return rows


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args and args[0] == "heuristic":
        samples = [int(x) for x in args[1:]] or [1000, 3000, 10000, 30000, 100000, 300000]
        for s, n, deg, dp, slots, sp in heuristic(samples):
            print(f"s={s:+d} n={n} deg={deg} deg_pred={dp:.0f} slots={slots} "
                  f"slots_pred={sp:.0f} ratio={slots / sp:.3f} naive={slots * n / deg**2:.3f}")
        return 0
    hi = int(args[0]) if args else 3000
    out = Path(args[1]) if len(args) > 1 else HERE / "result.json.gz"
    stats = int(args[2]) if len(args) > 2 else 0
    build()
    versions = []
    bad = False
    for sign in (-1, 1):
        rec, fails, rows = run(sign, 1, hi, stats=stats)
        nb = [len(st) for st in rec["steps"] if isinstance(st, list)]
        print(f"s={sign:+d}: n={rec['lo']}..{hi}, skip {rec['skip']}, full cycles at sizes {nb}, "
              f"no cycle found for {fails}")
        for n, slots, deg in rows:
            print(f"  n={n} slots={slots} deg={deg} slots*n/deg^2={slots * n / deg**2:.3f}")
        bad |= bool(fails)
        versions.append(rec)
    data = json.dumps({"versions": versions}, separators=(",", ":")).encode()
    if out.suffix == ".gz":
        data = gzip.compress(data, compresslevel=9, mtime=0)
    out.write_bytes(data)
    print(f"wrote {out} ({len(data)} bytes)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
