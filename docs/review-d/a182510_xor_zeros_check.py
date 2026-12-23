"""Separate re-check of every stretch of problems/a182510_xor_zeros/result.json, outside CI.

    cc -O2 -o CHECK docs/review-d/a182510_xor_zeros_check.c
    python3 docs/review-d/a182510_xor_zeros_check.py CHECK [JOBS] [RECORD]

Runs the C program on each stretch between neighbouring checkpoints (the first from a(0), a(1)) and
compares all nine recorded numbers at its end. Exit 0 only if every stretch agrees and the zeros met
are exactly the recorded ones. About 20 CPU-minutes.
"""

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RECORD = Path(__file__).parents[2] / "problems/a182510_xor_zeros/result.json"


def short(state):
    n, before, now, pos, neg, zeros, last, low, high = state
    if pos + neg + zeros != n + 1:
        raise SystemExit(f"FAIL: counts at n = {n} do not add up to n + 1")
    return [n, before, now, pos - neg, zeros, last, low, high]


def main(program, jobs="4", record=RECORD):
    data = json.loads(Path(record).read_text())
    ends = [short(s) for s in data["checkpoints"]]
    starts = [[1, 0, 1, 1, 1, 0, 0, 1], *ends[:-1]]  # n = 1: a = 0, 1; D = 1; one zero; D(0) = 0, D(1) = 1
    if ends[-1][0] != data["N"]:
        raise SystemExit("FAIL: the last checkpoint is not N")

    def stretch(pair):
        start, end = pair
        line = " ".join(map(str, [*start, end[0]]))
        out = subprocess.run([program], input=line, capture_output=True, text=True).stdout.splitlines()
        zeros = [int(x.split()[1]) for x in out if x.startswith("zero ")]
        return out[-1:] == ["state " + " ".join(map(str, end))], zeros

    with ThreadPoolExecutor(int(jobs)) as pool:
        results = list(pool.map(stretch, zip(starts, ends)))
    wrong = [end[0] for (ok, _), end in zip(results, ends) if not ok]
    zeros = [0] + [z for _, found in results for z in found]
    if wrong or zeros != data["zeros"]:
        print(f"FAIL: stretches ending at {wrong[:5]} disagree; zeros {zeros[:12]}")
        return 1
    final = ends[-1]
    print(f"OK: {len(ends)} stretches agree; zeros up to n = {final[0]}: {zeros}")
    print(f"largest m with D(m) <= 0: {final[5]}; D({final[0]}) = {final[3]}, D in [{final[6]}, {final[7]}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
