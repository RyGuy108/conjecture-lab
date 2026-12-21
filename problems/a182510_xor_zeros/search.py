"""Scan OEIS A182510 (formal-conjectures OeisA182510.conjecture1 / conjecture2) for zeros and sign counts.

    python3 problems/a182510_xor_zeros/search.py N [OUT.json] [LOG]

a(0) = 0, a(1) = 1, a(n) = (a(n-1) XOR n) - a(n-2), two's complement XOR. Builds the C helper
a182510_scan.c (gcc -O2, __int128) and runs it from a(0), a(1) twice: to PREFIX = 10^7 (the state
verify.py recomputes from scratch) and to N with a state every STEP = 10^9 and WINDOW = 10^5 steps
after each. The raw output goes to LOG (default /tmp/a182510_scan.log) as it is produced; then
OUT.json (default result.json beside this file) gets

    {"sequence": "A182510", "N", "step", "window", "zeros": [...],
     "prefix": state at 10^7, "checkpoints": [state at k*STEP ..., state at N],
     "windows": [state at k*STEP + WINDOW, ...]}

with state = [n, a(n-1), a(n), pos, neg, zeros, L, minD, maxD]: pos/neg/zeros count k in 0..n with
a(k) > 0, < 0, = 0; D(m) = pos(m) - neg(m); L = largest m <= n with D(m) <= 0; minD, maxD over
0 <= m <= n. Python's `terms` is the plain reference used by the tests.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE / "a182510_scan.c"
EXE = Path("/tmp/a182510_scan")
PREFIX = 10**7
STEP = 10**9
WINDOW = 10**5
START = ["1", "0", "1", "1", "0", "1", "0", "0", "1"]  # n0=1, a(0), a(1), pos, neg, zeros, L, minD, maxD


def terms(n: int) -> list[int]:
    """a(0..n) by the plain recurrence."""
    a = [0, 1]
    for k in range(2, n + 1):
        a.append((a[k - 1] ^ k) - a[k - 2])
    return a[: n + 1]


def build() -> Path:
    if not EXE.exists() or EXE.stat().st_mtime < SRC.stat().st_mtime:
        subprocess.run(["gcc", "-O2", "-o", str(EXE), str(SRC)], check=True)
    return EXE


def run_from(start: list[str], n: int, step: int, window: int, log: Path) -> list[str]:
    exe = build()
    with log.open("w") as fh:
        subprocess.run([str(exe), *start, str(n), str(step), str(window)], stdout=fh, check=True)
    return log.read_text().splitlines()


def parse(lines: list[str]) -> tuple[list[int], list[list[int]]]:
    zeros = [0]
    states = []
    for ln in lines:
        w = ln.split()
        if w[0] == "zero":
            zeros.append(int(w[1]))
        elif w[0] == "state":
            states.append([int(x) for x in w[1:]])
    return zeros, states


def main(argv: list[str]) -> int:
    n = int(argv[0])
    out = Path(argv[1]) if len(argv) > 1 else HERE / "result.json"
    log = Path(argv[2]) if len(argv) > 2 else Path("/tmp/a182510_scan.log")
    t = time.time()
    _, pre = parse(run_from(START, PREFIX, PREFIX, 1, log.with_suffix(".prefix.log")))
    zeros, states = parse(run_from(START, n, STEP, WINDOW, log))
    print(f"scan to {n}: {time.time() - t:.0f} s, zeros {zeros}")
    checkpoints = [s for s in states if s[0] % STEP == 0 or s[0] == n]
    windows = [s for s in states if s[0] % STEP == WINDOW and s[0] != n]
    data = {"sequence": "A182510", "N": n, "step": STEP, "window": WINDOW, "zeros": zeros,
            "prefix": pre[0], "checkpoints": checkpoints, "windows": windows}
    out.write_text(json.dumps(data, separators=(",", ":")) + "\n")
    last = checkpoints[-1]
    print(f"pos {last[3]} neg {last[4]} D {last[3] - last[4]} L {last[6]} minD {last[7]} maxD {last[8]}")
    return 0 if zeros == [0, 6, 11, 23, 36, 42, 48, 54] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
