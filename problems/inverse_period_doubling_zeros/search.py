"""For m = 3, 4, ..., 22 find the least t >= 0 for which the gap b_(n+1) - b_n at n = 2^m + t is 2, and write the list for verify.py.

Run from the repo root: uv run python problems/inverse_period_doubling_zeros/search.py [OUT]

The ones of the sequence are written down from their binary words (PROOF.md, Lemma 2); verify.py finds them from the recurrence.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

FIRST, LAST = 3, 22


def ones(digits: int) -> list[int]:
    """All n < 2^digits with u_n = 1, in increasing order."""
    out = [2**length - 1 for length in range(1, digits + 1, 2)]
    heads = {1: ["1"], 2: ["11"]}  # products of 1 and 00 that start with 1, by length
    for length in range(1, digits - 1):
        if length > 2:
            heads[length] = [x + "1" for x in heads[length - 1]] + [x + "00" for x in heads[length - 2]]
        for x in heads[length]:
            n = 2 * int(x, 2)
            for tail in range(1, digits - length, 2):
                out.append((n << tail) + 2**tail - 1)
    return sorted(out)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    double_gaps = [a - j - 1 for j, a in enumerate(ones(LAST + 1))]
    least = [min(s for s in double_gaps if s >= 2**m) - 2**m for m in range(FIRST, LAST + 1)]
    print(least)
    out.write_text(json.dumps({"first_m": FIRST, "least_t": least}) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
