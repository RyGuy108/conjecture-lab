"""Check recorded two-sided bounds lower <= BR_m(K_{s,s}, K_{t,t}) <= upper from bounds.json.

Run from the repo root:
    python3 problems/m_bipartite_ramsey/verify_bounds.py            # bounds.json
    python3 problems/m_bipartite_ramsey/verify_bounds.py PATH       # another input, e.g. a control

BR_m(K_{s,s}, K_{t,t}) is the least n such that every red/blue colouring of the edges of K_{m,n}
(m rows, n columns) has a red K_{s,s} or a blue K_{t,t}. A colouring is good if it has neither.

Input: JSON {"bounds": [B, ...]} (non-empty), each
    B = {"m": int, "s": int, "t": int, "lower": int, "upper": int,
         "red": [str, ...], "red_weight": [p, q], "blue_weight": [p, q]}
"red" is a colouring of K_{m, lower-1}: m strings of lower-1 characters '0'/'1', character b of
string a being '1' iff edge (row a, column b) is red. The weights are the fractions p/q.

Checks, with exact integer and rational arithmetic only:
1. Lower bound. The colouring is good: every s rows have at most s-1 columns that are red on all
   of them, and every t rows at most t-1 columns blue on all of them. A monochromatic K_{k,k} is k
   rows and k columns, so this is every copy. Hence BR_m > lower - 1.
2. Upper bound, by counting. Let a = red_weight >= 0 and b = blue_weight >= 0. In a good colouring
   of K_{m,n}, count pairs (column, s-set of rows all red in that column): each s-set of rows is in
   at most s-1 such pairs, so the count is at most (s-1) C(m,s); likewise at most (t-1) C(m,t)
   pairs (column, t-set of rows all blue in it). A column with r red rows is in C(r,s) pairs of
   the first kind and C(m-r,t) of the second. The script checks a C(r,s) + b C(m-r,t) >= 1 for
   every r = 0..m. Summing over the n columns then gives
       n <= a (s-1) C(m,s) + b (t-1) C(m,t) =: cap,
   so no good colouring of K_{m,n} exists for n > cap, and BR_m <= floor(cap) + 1. The script
   requires upper = floor(cap) + 1 exactly.
3. lower <= upper, and lower >= m, so the convention "least n >= m" gives the same number.
This script imports nothing from this folder.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path

RECORDED = Path(__file__).with_name("bounds.json")
KEYS = {"m", "s", "t", "lower", "upper", "red", "red_weight", "blue_weight"}


def reject_float(text: str) -> None:
    raise ValueError(f"non-integer number {text!r}")


def weight(v: object) -> Fraction | None:
    if (not isinstance(v, list) or len(v) != 2 or any(type(x) is not int for x in v)
            or v[0] < 0 or v[1] <= 0):
        return None
    return Fraction(v[0], v[1])


def check_bound(e: object) -> str | None:
    if not isinstance(e, dict) or set(e) != KEYS:
        return f"entry keys must be {sorted(KEYS)}"
    for k in ("m", "s", "t", "lower", "upper"):
        if type(e[k]) is not int or e[k] < 1:
            return f"{k} must be a positive integer"
    m, s, t, lower, upper = e["m"], e["s"], e["t"], e["lower"], e["upper"]
    name = f"BR_{m}(K_{{{s},{s}}}, K_{{{t},{t}}})"
    if not 2 <= s <= m or not 2 <= t <= m or m > 20:
        return f"{name}: need 2 <= s, t <= m <= 20"
    if not m <= lower <= upper:
        return f"{name}: need m <= lower <= upper"
    n = lower - 1
    rows = e["red"]
    if not isinstance(rows, list) or len(rows) != m:
        return f"{name}: red must list {m} rows"
    for r in rows:
        if not isinstance(r, str) or len(r) != n or set(r) - {"0", "1"}:
            return f"{name}: each row must be {n} characters 0/1"
    for k, colour, word in ((s, "1", "red"), (t, "0", "blue")):
        for rows_k in combinations(range(m), k):
            same = sum(1 for b in range(n) if all(rows[a][b] == colour for a in rows_k))
            if same >= k:
                return f"{name}: the colouring has a {word} K_{{{k},{k}}} on rows {rows_k}"
    a, b = weight(e["red_weight"]), weight(e["blue_weight"])
    if a is None or b is None:
        return f"{name}: each weight must be [p, q] with integers p >= 0, q > 0"
    for r in range(m + 1):
        if a * comb(r, s) + b * comb(m - r, t) < 1:
            return f"{name}: a column with {r} red rows has weight below 1"
    cap = a * (s - 1) * comb(m, s) + b * (t - 1) * comb(m, t)
    best = cap.numerator // cap.denominator + 1
    if upper != best:
        return f"{name}: these weights give BR <= {best}, the record says {upper}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(Path(path).read_text(), parse_float=reject_float)
    except (OSError, ValueError) as err:
        print(f"verify_bounds.py: FAIL: cannot read {path}: {err}", file=sys.stderr)
        return 1
    if not isinstance(data, dict) or set(data) != {"bounds"}:
        print('verify_bounds.py: FAIL: top level must be {"bounds": [...]}', file=sys.stderr)
        return 1
    entries = data["bounds"]
    if not isinstance(entries, list) or not entries:
        print("verify_bounds.py: FAIL: bounds must be a non-empty list", file=sys.stderr)
        return 1
    for e in entries:
        msg = check_bound(e)
        if msg:
            print(f"verify_bounds.py: FAIL: {msg}", file=sys.stderr)
            return 1
        print(f"verify_bounds.py: OK {e['lower']} <= BR_{e['m']}(K_{{{e['s']},{e['s']}}}, "
              f"K_{{{e['t']},{e['t']}}}) <= {e['upper']}")
    for e in entries:
        name = f"BR_{e['m']}(K_{{{e['s']},{e['s']}}},K_{{{e['t']},{e['t']}}})"
        print(f"CLAIM: {name} >= {e['lower']}")
        print(f"CLAIM: {name} <= {e['upper']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
