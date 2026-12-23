"""Independently re-check lower bounds for S(4; t0, t1, t2, t3) from recorded good colourings.

Run from the repo root:
    uv run python problems/generalized_schur_four_colour/verify.py            # result.json
    uv run python problems/generalized_schur_four_colour/verify.py PATH       # another input

Input: JSON {"records": [{"t": [t0, t1, t2, t3], "n": n, "colouring": [c_1, ..., c_n],
"lower_bound": n + 1}, ...]} with at least one record. Each record claims that the colouring
of [1, n] (c_i in {0, 1, 2, 3} is the colour of i) has, for every colour c, no solution of
x_1 + ... + x_{t_c - 1} = x_{t_c} with all x_j of colour c (repeats allowed), hence
S(4; t) >= n + 1 (least-n convention).

The check uses Python integers as bitsets: bit s of R_k is set iff s <= n is a sum of k
elements of class c (with repetition). R_1 is the class, R_{k+1} = OR over x in the class of
(R_k << x), cut to [1, n]. The colouring is good for c iff R_{t_c - 1} and the class share no
bit. Exact integers only; no code from search.py.
Exit 0 only if every record passes.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def is_int(v) -> bool:
    return type(v) is int  # rejects bool, float and str


def check_record(rec) -> str | None:
    if not isinstance(rec, dict):
        return "record is not an object"
    if set(rec) != {"t", "n", "colouring", "lower_bound"}:
        return f"unexpected keys {sorted(rec)}"
    t, n, col, lb = rec["t"], rec["n"], rec["colouring"], rec["lower_bound"]
    if not (isinstance(t, list) and len(t) == 4 and all(is_int(x) and x >= 3 for x in t)):
        return f"bad t {t!r}"
    if not (is_int(n) and n >= 1):
        return f"bad n {n!r}"
    if not (isinstance(col, list) and len(col) == n):
        return f"colouring has length {len(col) if isinstance(col, list) else '?'} != n = {n}"
    if not all(is_int(c) and 0 <= c <= 3 for c in col):
        return "colouring entries must be integers 0..3"
    if not (is_int(lb) and lb == n + 1):
        return f"lower_bound {lb!r} != n + 1 = {n + 1}"
    full = (1 << (n + 1)) - 2  # bits 1..n
    for c in range(4):
        cls = [i + 1 for i in range(n) if col[i] == c]
        mask = 0
        for x in cls:
            mask |= 1 << x
        reach = mask
        for _ in range(t[c] - 2):
            nxt = 0
            for x in cls:
                nxt |= reach << x
            reach = nxt & full
        hit = reach & mask
        if hit:
            y = (hit & -hit).bit_length() - 1
            return f"colour {c} (t = {t[c]}): {y} is a sum of {t[c] - 1} elements of its class"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        print(f"verify.py: cannot read {path}: {e}", file=sys.stderr)
        return 1
    recs = data.get("records") if isinstance(data, dict) else None
    if not isinstance(recs, list) or not recs:
        print("verify.py: no records", file=sys.stderr)
        return 1
    for k, rec in enumerate(recs):
        err = check_record(rec)
        if err:
            print(f"verify.py: record {k}: {err}", file=sys.stderr)
            return 1
        print(f"S(4; {','.join(map(str, rec['t']))}) >= {rec['lower_bound']}: "
              f"colouring of [1, {rec['n']}] checked")
    for rec in recs:
        print(f"CLAIM: S(4;{','.join(map(str, rec['t']))}) >= {rec['lower_bound']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
