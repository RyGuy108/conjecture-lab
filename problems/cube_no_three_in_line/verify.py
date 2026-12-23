"""Independently re-check recorded no-three-in-line sets in the n x n x n grid.

Run from the repo root:
    python3 problems/cube_no_three_in_line/verify.py            # the recorded result.json
    python3 problems/cube_no_three_in_line/verify.py PATH       # another input, e.g. a control

Input JSON: {"witnesses": [{"n": int, "points": [[x, y, z], ...], "claim_size": int}, ...]}.
Exit 0 only if every witness has integer coordinates in 0..n-1, distinct points,
len(points) == claim_size, and no three collinear: for every triple p, q, r the cross
product (q - p) x (r - p) is nonzero (plain Python ints, all C(k,3) triples).
Does not import anything from this folder.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def check_witness(wit: object) -> str | None:
    if not isinstance(wit, dict):
        return "witness is not an object"
    n, pts, claim = wit.get("n"), wit.get("points"), wit.get("claim_size")
    if type(n) is not int or n < 1:
        return "n is not a positive int"
    if type(claim) is not int or not isinstance(pts, list) or len(pts) != claim:
        return "claim_size missing or does not match the number of points"
    for p in pts:
        if not isinstance(p, list) or len(p) != 3 or any(type(c) is not int for c in p):
            return f"bad point {p!r}"
        if any(c < 0 or c >= n for c in p):
            return f"point {p} out of range for n={n}"
    if len({tuple(p) for p in pts}) != len(pts):
        return "duplicate points"
    for a, b, c in itertools.combinations(pts, 3):
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        cross = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        if cross == (0, 0, 0):
            return f"collinear triple {a} {b} {c}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        wits = json.loads(path.read_text(encoding="utf-8"))["witnesses"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"verify.py: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    if not isinstance(wits, list) or not wits:
        print("verify.py: no witnesses", file=sys.stderr)
        return 1
    for wit in wits:
        reason = check_witness(wit)
        if reason is not None:
            print(f"verify.py: FAIL: {reason}", file=sys.stderr)
            return 1
        print(f"ok: n={wit['n']} size={wit['claim_size']} no three collinear")
    for wit in wits:
        print(f"CLAIM: A399138({wit['n']}) >= {wit['claim_size']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
