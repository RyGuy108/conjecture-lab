"""Explicit locating-dominating sets of the conjectured density in the k-row hexagonal strip H_k.

    uv run python problems/hex_strip_locating/search.py             # write result.json
    uv run python problems/hex_strip_locating/search.py --upto 200  # test the formula for k = 1..200

The sets are those of PROOF.md, section 4 (k not divisible by 3). Earlier explicit sets of the same
density for every k are Y. Saito's (STATEMENT.md). H_k is as in verify.py. The lower bounds are the
work of lower_a.cpp and lower_b.cpp for large k and of verify.py for the recorded k.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

RECORDED_K = (1, 2, 4, 5, 7, 8, 10, 11, 13, 14)


def perfect(j: int, x: int) -> bool:
    """The set O of PROOF.md: no defects in the whole hexagonal grid; period 6 both ways."""
    j, x = j % 6, x % 6
    if j in (0, 3):
        return x % 3 == 0
    return x in (1, 5) if j in (1, 2) else x in (2, 4)


def half_period(k: int) -> int:
    if k < 1 or k % 3 == 0:
        raise ValueError("k must be positive and not divisible by 3")
    return k + 4 if k % 3 == 1 else k + 2


def conjectured(k: int) -> Fraction:
    return Fraction(1, 3) + Fraction(1, 3 * k * half_period(k))


def rows(k: int) -> list[str]:
    """One period, columns 0..2s-1 of verify.py's H_k."""
    s = half_period(k)
    first, shift = (1, 1) if k % 3 == 1 else (0, -1)
    out = []
    for i in range(k):
        j = i + first
        line = ""
        for column in range(2 * s):
            x = (
                column - first
            )  # moves the vertical edges to verify.py's columns: i + column = j + x
            x = (x + s - 1) % (2 * s) - (s - 1)
            t = abs(x)
            line += (
                "O"
                if (perfect(j, t) if t <= j else perfect(j + shift, t + shift))
                else "."
            )
        out.append(line)
    return out


def main(argv: list[str]) -> int:
    if argv[:1] == ["--upto"]:
        from problems.hex_strip_locating.verify import density_of

        for k in range(1, int(argv[1]) + 1):
            if k % 3 and density_of(k, rows(k)) != conjectured(k):
                print(f"k={k}: wrong density")
                return 1
        print(
            f"the construction is locating-dominating of the conjectured density for every k <= {argv[1]} with 3 not dividing k"
        )
        return 0
    cases = []
    for k in RECORDED_K:
        d = conjectured(k)
        cases.append({"k": k, "density": [d.numerator, d.denominator], "rows": rows(k)})
    document = {
        "problem": "minimum density of a locating-dominating set in the k-row hexagonal strip",
        "cases": cases,
    }
    Path(__file__).with_name("result.json").write_text(
        json.dumps(document, indent=1) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
