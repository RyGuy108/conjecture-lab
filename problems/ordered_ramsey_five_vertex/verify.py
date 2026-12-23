"""Re-check lower bounds R_ord(G_row) >= n + 1 for the Table 7 graphs of arXiv:2511.04364.

Run from the repo root:
    uv run python problems/ordered_ramsey_five_vertex/verify.py            # result.json
    uv run python problems/ordered_ramsey_five_vertex/verify.py PATH       # another input

Input: JSON {"lower_bounds": [entry, ...]} (non-empty), each entry
    {"row": int (a key of GRAPHS), "n": int >= 5, "claim": "R_ord(G<row>) >= <n+1>",
     "red_edges": [[i, j], ...]}  with 1 <= i < j <= n, no repeats; every other pair is blue.

The ordered graph G_row is rebuilt here the way the source's code builds it (base graph on
{1..5} and a permutation p; edge {u, v} becomes {p(u), p(v)}), not copied from search.py.
A copy of G_row in ordered K_n is an increasing map f: {1..5} -> {1..n}; the check runs over
every 5-subset of {1..n} (its increasing enumeration is f) and fails if all edges
{f(a), f(b)} of G_row have one colour. Integers only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")

C5 = [(1, 2), (2, 3), (3, 4), (4, 5), (1, 5)]
GRAPHS = {
    1: ([(1, 2), (2, 3), (3, 4), (4, 5)], [5, 3, 1, 2, 4]),  # path, Table 7 row 1
    5: (C5, [1, 3, 5, 4, 2]),                                  # pentagon, row 5
    6: (C5 + [(2, 5)], [1, 2, 5, 4, 3]),                       # house, row 6
    7: ([(1, 2), (1, 3), (1, 4), (1, 5)], [2, 1, 3, 4, 5]),    # star, row 7
}


def pattern(row: int) -> list[tuple[int, int]]:
    base, p = GRAPHS[row]
    return sorted({(min(p[u - 1], p[v - 1]), max(p[u - 1], p[v - 1])) for u, v in base})


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def check_entry(e: object) -> str | None:
    if not isinstance(e, dict) or set(e) != {"row", "n", "claim", "red_edges"}:
        return "entry keys must be row, n, claim, red_edges"
    row, n, red = e["row"], e["n"], e["red_edges"]
    if type(row) is not int or row not in GRAPHS:
        return f"unknown row {row!r}"
    if type(n) is not int or n < 5 or n > 200:
        return f"bad n {n!r}"
    if e["claim"] != f"R_ord(G{row}) >= {n + 1}":
        return f"claim {e['claim']!r} does not match row {row}, n {n}"
    if not isinstance(red, list):
        return "red_edges must be a list"
    colour = [[0] * (n + 1) for _ in range(n + 1)]
    for pair in red:
        if (not isinstance(pair, list) or len(pair) != 2
                or any(type(x) is not int for x in pair)):
            return f"bad edge {pair!r}"
        i, j = pair
        if not 1 <= i < j <= n:
            return f"edge {pair} out of range for n = {n}"
        if colour[i][j]:
            return f"edge {pair} listed twice"
        colour[i][j] = 1
    pat = pattern(row)
    for a in range(1, n + 1):
        for b in range(a + 1, n + 1):
            for c in range(b + 1, n + 1):
                for d in range(c + 1, n + 1):
                    for f5 in range(d + 1, n + 1):
                        f = (0, a, b, c, d, f5)
                        cols = {colour[f[x]][f[y]] for x, y in pat}
                        if len(cols) == 1:
                            return (f"monochromatic copy of G{row} on vertices "
                                    f"{f[1:]} (colour {'red' if cols.pop() else 'blue'})")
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
        print(f"verify.py: OK {e['claim']} (colouring of ordered K_{e['n']}, every 5-subset checked)")
    for e in entries:
        print(f"CLAIM: R_ord(G{e['row']}) >= {e['n'] + 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
