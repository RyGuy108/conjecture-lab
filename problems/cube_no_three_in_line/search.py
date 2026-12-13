"""Build no-three-in-line sets in {0..p-1}^3 from an anisotropic quadratic form (Por-Wood type).

Run from the repo root: python3 problems/cube_no_three_in_line/search.py [--record]

For a prime p and a binary quadratic form Q(x, y) = x^2 - e*y^2 with e a non-square mod p
(so Q(x, y) = 0 mod p only at x = y = 0), the p^2 points (x, y, Q(x, y) mod p) have no three
collinear. This reproduces a(p) >= p^2; it is far below the CP-SAT bounds of arXiv:2609.25133
for n >= 7, so it is recorded as a reproduction only. No local search was run this session.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RESULT = Path(__file__).with_name("result.json")


def nonsquare(p: int) -> int:
    squares = {(t * t) % p for t in range(1, p)}
    return next(e for e in range(1, p) if e not in squares)


def quadric_set(p: int) -> list[list[int]]:
    e = nonsquare(p)
    return [[x, y, (x * x - e * y * y) % p] for x in range(p) for y in range(p)]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    wits = [{"n": p, "claim_size": p * p, "points": quadric_set(p)} for p in (5, 7, 11)]
    for w in wits:
        print(f"n={w['n']}: {w['claim_size']} points")
    if "--record" in args:
        RESULT.write_text(json.dumps({"witnesses": wits}, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
