"""Re-check lower bounds R_ord(H1, H2) >= n + 1 for orderings H1, H2 of K4 minus an edge.

Run from the repo root:
    uv run python problems/ordered_ramsey_k4_minus_edge/verify.py            # result.json
    uv run python problems/ordered_ramsey_k4_minus_edge/verify.py PATH       # another input

Input: JSON {"lower_bounds": [entry, ...]} (non-empty), each entry
    {"red_avoids": "D<ab>", "blue_avoids": "D<cd>", "n": int, "claim":
     "R_ord(D<ab>, D<cd>) >= <n+1>", "red_edges": [[i, j], ...]}
with 1 <= i < j <= n and no repeats; every other pair of {1..n} is blue.

D<ab> (1 <= a < b <= 4) is the ordered graph on 1 < 2 < 3 < 4 whose edges are all six pairs
except {a, b}. A copy of it in the ordered K_n is an increasing map f: {1..4} -> {1..n}. The
check runs over every 4-subset of {1..n} (its increasing enumeration is f) and fails if every
edge {f(p), f(q)} of D<ab> is red, or every edge of D<cd> is blue. Integers only; this file
does not use search.py.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
NAMES = {"D12", "D13", "D14", "D23", "D24", "D34"}
ALL_PAIRS = [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]


def edges_of(name: str) -> list[tuple[int, int]]:
    missing = (int(name[1]), int(name[2]))
    return [e for e in ALL_PAIRS if e != missing]


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def check_entry(e: object) -> str | None:
    keys = {"red_avoids", "blue_avoids", "n", "claim", "red_edges"}
    if not isinstance(e, dict) or set(e) != keys:
        return f"entry keys must be {sorted(keys)}"
    h1, h2, n, red = e["red_avoids"], e["blue_avoids"], e["n"], e["red_edges"]
    if h1 not in NAMES or h2 not in NAMES:
        return f"unknown ordering {h1!r} or {h2!r}"
    if type(n) is not int or not 4 <= n <= 60:
        return f"bad n {n!r}"
    if e["claim"] != f"R_ord({h1}, {h2}) >= {n + 1}":
        return f"claim {e['claim']!r} does not match {h1}, {h2}, n = {n}"
    if not isinstance(red, list):
        return "red_edges must be a list"
    is_red = [[False] * (n + 1) for _ in range(n + 1)]
    for pair in red:
        if (not isinstance(pair, list) or len(pair) != 2
                or any(type(x) is not int for x in pair)):
            return f"bad edge {pair!r}"
        i, j = pair
        if not 1 <= i < j <= n:
            return f"edge {pair} out of range for n = {n}"
        if is_red[i][j]:
            return f"edge {pair} listed twice"
        is_red[i][j] = True
    e1, e2 = edges_of(h1), edges_of(h2)
    for a in range(1, n + 1):
        for b in range(a + 1, n + 1):
            for c in range(b + 1, n + 1):
                for d in range(c + 1, n + 1):
                    f = (0, a, b, c, d)
                    if all(is_red[f[p]][f[q]] for p, q in e1):
                        return f"red copy of {h1} on vertices {f[1:]}"
                    if not any(is_red[f[p]][f[q]] for p, q in e2):
                        return f"blue copy of {h2} on vertices {f[1:]}"
    return None


def reject_decimal(text: str) -> None:
    raise ValueError(f"non-integer number {text!r}")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(Path(path).read_text(), parse_float=reject_decimal)
    except (OSError, ValueError) as err:
        return fail(f"cannot read {path}: {err}")
    if not isinstance(data, dict) or set(data) != {"lower_bounds"}:
        return fail("top level must be {\"lower_bounds\": [...]}")
    entries = data["lower_bounds"]
    if not isinstance(entries, list) or not entries:
        return fail("lower_bounds must be a non-empty list")
    for e in entries:
        msg = check_entry(e)
        if msg:
            return fail(msg)
        print(f"verify.py: OK {e['claim']} (colouring of ordered K_{e['n']}, "
              f"every 4-subset checked)")
    for e in entries:
        print(f"CLAIM: R_ord({e['red_avoids']},{e['blue_avoids']}) >= {e['n'] + 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
