"""Independently re-check recorded no-four-coplanar sets in the n x n x n grid.

Run from the repo root:
    python3 problems/cube_no_four_coplanar/verify.py            # the recorded result.json
    python3 problems/cube_no_four_coplanar/verify.py PATH       # another input, e.g. a control

Input JSON: {"witnesses": [{"n": int, "points": [[x, y, z], ...], "claim_size": int}, ...]}.
Exit 0 only if every witness has integer coordinates in 0..n-1, distinct points,
len(points) == claim_size, and no four points coplanar: every 4-subset {p,q,r,s} has
det[q-p, r-p, s-p] != 0 (plain Python ints, all C(k,4) subsets).
Does not import anything from this folder.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def det3(u: list[int], v: list[int], w: list[int]) -> int:
    return (
        u[0] * (v[1] * w[2] - v[2] * w[1])
        - u[1] * (v[0] * w[2] - v[2] * w[0])
        + u[2] * (v[0] * w[1] - v[1] * w[0])
    )


def check_witness(wit: object) -> str | None:
    """Return None if the witness is valid, else a reason."""
    if not isinstance(wit, dict):
        return "witness is not an object"
    n, pts, claim = wit.get("n"), wit.get("points"), wit.get("claim_size")
    if type(n) is not int or n < 1:
        return "n is not a positive int"
    if type(claim) is not int or not isinstance(pts, list) or len(pts) != claim:
        return "claim_size missing or does not match the number of points"
    clean: list[list[int]] = []
    for p in pts:
        if not isinstance(p, list) or len(p) != 3 or any(type(c) is not int for c in p):
            return f"bad point {p!r}"
        if any(c < 0 or c >= n for c in p):
            return f"point {p} out of range for n={n}"
        clean.append(p)
    if len({tuple(p) for p in clean}) != len(clean):
        return "duplicate points"
    for a, b, c, d in itertools.combinations(clean, 4):
        u = [b[i] - a[i] for i in range(3)]
        v = [c[i] - a[i] for i in range(3)]
        w = [d[i] - a[i] for i in range(3)]
        if det3(u, v, w) == 0:
            return f"coplanar quadruple {a} {b} {c} {d}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        wits = data["witnesses"]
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
        print(f"ok: n={wit['n']} size={wit['claim_size']} no four coplanar")
    for wit in wits:
        print(f"CLAIM: b({wit['n']}) >= {wit['claim_size']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
