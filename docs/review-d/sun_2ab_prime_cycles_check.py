"""Second check of problems/sun_2ab_prime_cycles (account D, claude-opus-5-6).

    cc -O2 -o CHECK docs/review-d/sun_2ab_prime_cycles_check.c
    python3 docs/review-d/sun_2ab_prime_cycles_check.py CHECK

A cycle of 1..n-1 with n put between neighbours a and b is a cycle of 1..n; only the pairs (a, n) and
(n, b) are new, so 2an + s and 2nb + s prime is all there is to check. The C program does that for every
recorded step. The case n = 4 with s = +1 is settled here by trying all cycles.
"""

import gzip
import json
import subprocess
import sys
from itertools import permutations
from pathlib import Path

RECORD = Path(__file__).parents[2] / "problems/sun_2ab_prime_cycles/result.json.gz"


def replay(program, version):
    steps, skip = iter(version["steps"]), set(version["skip"])
    lines = [f"{version['sign']} {version['lo']} {version['hi']}"]
    for n in range(version["lo"], version["hi"] + 1):
        step = None if n in skip else next(steps)
        lines.append("s" if step is None else f"i {step}" if isinstance(step, int) else "c " + " ".join(map(str, step)))
        if isinstance(step, list) and len(step) != n:
            return f"FAIL: {len(step)} members at n = {n}"
    if next(steps, None) is not None:
        return "FAIL: steps left over"
    return subprocess.run([program], input="\n".join(lines) + "\n", capture_output=True, text=True).stdout


def main(program):
    versions = {v["sign"]: v for v in json.loads(gzip.decompress(RECORD.read_bytes()))["versions"]}
    million = 10**6
    want = {-1: f"cycles for {million - 1} values of n in 2..{million}\n",
            1: f"skipped 4\ncycles for {million - 1} values of n in 1..{million}\n"}
    ok = True
    for sign, version in versions.items():
        out = replay(program, version)
        ok &= out == want[sign]
        print(f"2ab{sign:+d}: {out.strip()}")
        for name, at, step in (("a wrong place", 5000, 2), ("a place not in the cycle", 6000, 7000)):
            wrong = dict(version, steps=[*version["steps"][:at], step, *version["steps"][at + 1 :]])
            refused = version["steps"][at] != step and "FAIL" in replay(program, wrong)
            ok &= refused
            print(f"  {name} at one step: {'refused' if refused else 'ACCEPTED'}")
    small = {3, 5, 7, 11, 13, 17, 19, 23}
    four = [p for p in permutations((1, 2, 3, 4)) if all(2 * p[i] * p[i - 1] + 1 in small for i in range(4))]
    print(f"cycles for n = 4 with 2ab+1: {len(four)}")
    return 0 if ok and set(versions) == {-1, 1} and not four else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
