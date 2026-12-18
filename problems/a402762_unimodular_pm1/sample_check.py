"""Spot check of the floating-point decisions at n = 31 (evidence only, not part of the count).

sample_check.c runs program B's decision function on pseudo-random sign vectors with
e_0 = e_31 = +1 and keeps up to K of each kind of decision; this script re-decides each
sampled vector with verify.py's exact Sturm test and reports any disagreement.

Run from the repo root:
    gcc -O2 -o /tmp/sample_check problems/a402762_unimodular_pm1/sample_check.c -lm
    /tmp/sample_check 80 20000000 > /tmp/samples.txt      # about 2 minutes
    python3 problems/a402762_unimodular_pm1/sample_check.py /tmp/samples.txt   # about 5 minutes
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from problems.a402762_unimodular_pm1 import verify  # noqa: E402

NAMES = {0: "grid reject", 1: "grid reject with min |f|^2 in (0.99, 1)", 2: "rejected after the grid",
         3: "certified", 4: "certified after a tangency exclusion", 5: "border (exact fallback)",
         6: "rejected after the grid, exact zero at some pi p/q"}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    cheb = verify.chebyshev(31)
    stats: dict[int, list[int]] = {}
    for line in Path(args[0]).read_text().splitlines():
        if not line.startswith("S"):
            continue
        parts = [int(x) for x in line.split()[1:]]
        cat, res, e = parts[0], parts[1], parts[2:]
        exact = 1 if verify.nonnegative_on_interval(verify.g_poly(e, cheb)) else 0
        s = stats.setdefault(cat, [0, 0, 0])
        s[0] += 1
        s[1] += exact
        s[2] += exact != res
        if exact != res:
            print("MISMATCH", cat, res, exact, *e)
    for c in sorted(stats):
        print(f"category {c} ({NAMES[c]}): {stats[c][0]} samples, exact accepts {stats[c][1]}, mismatches {stats[c][2]}")
    return 0 if all(s[2] == 0 for s in stats.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
