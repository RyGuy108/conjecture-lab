"""Independently re-check the recorded point sets: each is in general position and has the
claimed number of halving lines.

Run from the repo root:
    uv run python problems/halving_lines_lower/verify.py            # the recorded result
    uv run python problems/halving_lines_lower/verify.py PATH       # another input, e.g. a control

A halving line of an n-point set P (no three collinear) is a line through two points of P
with (n-2)/2 points strictly on each side (n even), or with (n-3)/2 and (n-1)/2 points on
the two sides (n odd). h(n) is the maximum over all such P.

Method: plain Python ints, no shortcuts. Every triple is tested for collinearity with the
integer cross product, and for every pair {p, q} the points strictly left of p->q are
counted one by one. O(n^3); n <= 60 takes a few seconds.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def cross(o: tuple[int, int], a: tuple[int, int], b: tuple[int, int]) -> int:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def halving_lines(pts: list[tuple[int, int]]) -> int:
    n = len(pts)
    low = (n - 2) // 2 if n % 2 == 0 else (n - 3) // 2
    count = 0
    for i, j in combinations(range(n), 2):
        left = 0
        for k in range(n):
            if k != i and k != j and cross(pts[i], pts[j], pts[k]) > 0:
                left += 1
        if min(left, n - 2 - left) == low:
            count += 1
    return count


def check_witness(w: object) -> str | None:
    if not isinstance(w, dict):
        return "witness is not an object"
    n, claim, raw = w.get("n"), w.get("halving_lines"), w.get("points")
    if type(n) is not int or type(claim) is not int or not isinstance(raw, list):
        return "witness needs int n, int halving_lines and a list of points"
    if len(raw) != n or n < 3:
        return f"n = {n} but {len(raw) if isinstance(raw, list) else '?'} points"
    pts = []
    for p in raw:
        if not isinstance(p, list) or len(p) != 2 or any(type(v) is not int for v in p):
            return f"n = {n}: point {p!r} is not a pair of ints"
        pts.append((p[0], p[1]))
    if len(set(pts)) != n:
        return f"n = {n}: repeated point"
    for a, b, c in combinations(pts, 3):
        if cross(a, b, c) == 0:
            return f"n = {n}: collinear triple {a} {b} {c}"
    h = halving_lines(pts)
    if h != claim:
        return f"n = {n}: claimed {claim} halving lines, counted {h}"
    print(f"n = {n}: {n} points in general position, {h} halving lines")
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        return fail(f"cannot read {path}: {e}")
    ws = data.get("witnesses") if isinstance(data, dict) else None
    if not isinstance(ws, list) or not ws:
        return fail("record needs a non-empty list 'witnesses'")
    for w in ws:
        err = check_witness(w)
        if err:
            return fail(err)
    for w in ws:
        print(f"CLAIM: h({w['n']}) >= {w['halving_lines']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
