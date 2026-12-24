"""Re-check the recorded counts of self-avoiding polygons on the half-Manhattan lattice
(OEIS A336742).

Run from the repo root:
    uv run python problems/half_manhattan_polygons/verify.py          # the recorded result
    uv run python problems/half_manhattan_polygons/verify.py PATH     # another input, e.g. a control

The record holds, for each n, the values computed by two programs. This script checks
that: the record has the right shape and every value is a positive int (n >= 2); the
programs agree on every n; the published terms a(0..22) equal OEIS A336742 (hard-coded
below, read 2026-12-21); every term beyond them has values from two programs; and
a(2..LIMIT) equal a recount by a third method written here: plain depth-first search on
the directed lattice itself (row y one-way, eastward iff y is even; columns two-way),
following each cycle in its street direction from its lowest, then leftmost vertex.
Exact arithmetic only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
OEIS = [
    1, 0, 1, 1, 2, 6, 17, 49, 156, 520, 1762, 6110, 21713, 78469, 287393, 1065951,
    3998286, 15140500, 57817817, 222478829, 861952579, 3360043843, 13171307962,
]
LIMIT = 13


def count_cycles(nmax: int) -> list[int]:
    """a(n) for n <= nmax: directed cycles whose lowest row is y = 0 and whose leftmost
    vertex in that row is the origin. Row 0 is eastward, so such a cycle leaves the
    origin east and comes back down the edge from (0, 1)."""
    lmax = 2 * nmax
    counts = [0] * (lmax + 1)
    on = {(0, 0)}

    def dfs(x: int, y: int, length: int) -> None:
        east = 1 if y % 2 == 0 else -1
        for nx, ny in ((x + east, y), (x, y + 1), (x, y - 1)):
            if ny < 0 or (ny == 0 and nx < 0):
                continue
            if (nx, ny) == (0, 0):
                if length + 1 >= 4:
                    counts[length + 1] += 1
                continue
            if (nx, ny) in on:
                continue
            if abs(nx) + ny > lmax - length - 1:
                continue
            on.add((nx, ny))
            dfs(nx, ny, length + 1)
            on.remove((nx, ny))

    on.add((1, 0))
    dfs(1, 0, 1)
    return [1, 0] + [counts[2 * n] for n in range(2, nmax + 1)]


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        return fail(f"cannot read {path}: {e}")
    terms = data.get("terms") if isinstance(data, dict) else None
    if not isinstance(terms, list) or len(terms) <= len(OEIS):
        return fail(f"record needs a list 'terms' extending the {len(OEIS)} published terms")
    for i, t in enumerate(terms):
        if not isinstance(t, dict) or t.get("n") != i:
            return fail(f"term {i} missing or out of order")
        vals = t.get("values")
        if not isinstance(vals, list) or not vals:
            return fail(f"a({i}) has no values")
        for v in vals:
            if type(v) is not int or v < 0 or (i >= 2 and v == 0):
                return fail(f"a({i}) value {v!r} is not a valid count")
        if len(set(vals)) != 1:
            return fail(f"a({i}) programs disagree: {vals}")
        if i < len(OEIS):
            if vals[0] != OEIS[i]:
                return fail(f"a({i}) = {vals[0]} differs from OEIS {OEIS[i]}")
        elif len(vals) < 2:
            return fail(f"new term a({i}) needs values from two programs")
    for i, c in enumerate(count_cycles(LIMIT)):
        if terms[i]["values"][0] != c:
            return fail(f"a({i}) recorded {terms[i]['values'][0]}, recount gives {c}")
    new = [t["values"][0] for t in terms[len(OEIS):]]
    print(
        f"A336742: recount n<={LIMIT} ok, OEIS terms ok, {len(new)} new terms "
        f"a({len(OEIS)})..a({len(terms) - 1}) agree across programs"
    )
    low = ", ".join(str(t["values"][0]) for t in terms[: LIMIT + 1])
    print(f"CLAIM: A336742: a(n) = {low} for every n from 0 to {LIMIT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
