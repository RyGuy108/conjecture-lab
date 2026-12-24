"""Re-check the recorded counts of neighbour-avoiding walks on the fcc lattice (OEIS A336907).

Run from the repo root:
    uv run python problems/naw_fcc_walks/verify.py            # the recorded result
    uv run python problems/naw_fcc_walks/verify.py PATH       # another input, e.g. a control

The record holds, for each n, the values computed by two programs. This script checks that:
the record has the right shape and every value is a positive int; the programs agree on
every n; the published terms a(0..15) equal OEIS A336907 (hard-coded below, read 2026-12-17);
every term beyond them has values from two programs; and a(0..LIMIT) equal a recount by a
third method written here (plain depth-first search in Cartesian coordinates, all 12 first
steps, no symmetry, distances checked with integer arithmetic). Exact arithmetic only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
OEIS = [
    1,
    12,
    84,
    564,
    3804,
    25308,
    167796,
    1108452,
    7305132,
    48043044,
    315466884,
    2068604028,
    13549151244,
    88658702484,
    579649775796,
    3786953782764,
]
LIMIT = 7
STEPS = [
    (x, y, z)
    for x in (-1, 0, 1)
    for y in (-1, 0, 1)
    for z in (-1, 0, 1)
    if abs(x) + abs(y) + abs(z) == 2
]


def adjacent(p: tuple[int, int, int], q: tuple[int, int, int]) -> bool:
    return sum((a - b) ** 2 for a, b in zip(p, q)) == 2


def count_walks(nmax: int) -> list[int]:
    counts = [0] * (nmax + 1)
    walk = [(0, 0, 0)]

    def dfs() -> None:
        counts[len(walk) - 1] += 1
        if len(walk) - 1 == nmax:
            return
        cur = walk[-1]
        for s in STEPS:
            q = (cur[0] + s[0], cur[1] + s[1], cur[2] + s[2])
            if q in walk:
                continue
            if any(adjacent(q, w) for w in walk[:-1]):
                continue
            walk.append(q)
            dfs()
            walk.pop()

    dfs()
    return counts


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
        return fail(
            f"record needs a list 'terms' extending the {len(OEIS)} published terms"
        )
    for i, t in enumerate(terms):
        if not isinstance(t, dict) or t.get("n") != i:
            return fail(f"term {i} missing or out of order")
        vals = t.get("values")
        if not isinstance(vals, list) or not vals:
            return fail(f"a({i}) has no values")
        for v in vals:
            if type(v) is not int or v <= 0:
                return fail(f"a({i}) value {v!r} is not a positive int")
        if len(set(vals)) != 1:
            return fail(f"a({i}) programs disagree: {vals}")
        if i < len(OEIS):
            if vals[0] != OEIS[i]:
                return fail(f"a({i}) = {vals[0]} differs from OEIS {OEIS[i]}")
        elif len(vals) < 2:
            return fail(f"new term a({i}) needs values from two programs")
    for i, c in enumerate(count_walks(LIMIT)):
        if terms[i]["values"][0] != c:
            return fail(f"a({i}) recorded {terms[i]['values'][0]}, recount gives {c}")
    new = [t["values"][0] for t in terms[len(OEIS) :]]
    print(
        f"A336907: recount n<={LIMIT} ok, OEIS terms ok, new terms {new} agree across programs"
    )
    low = ", ".join(str(t["values"][0]) for t in terms[: LIMIT + 1])
    print(f"CLAIM: A336907: a(n) = {low} for every n from 0 to {LIMIT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
