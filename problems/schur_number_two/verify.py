"""Independently re-check S(2) = 4 by exhaustive enumeration, without a solver.

Run from the repo root:
    uv run python problems/schur_number_two/verify.py         # the recorded witness.json
    uv run python problems/schur_number_two/verify.py PATH    # another record, e.g. a control

Checks, starting from the record (witness.json, written by search.py, unless PATH is given):
1. the recorded coloring is a 2-coloring of {1, 2, 3, 4} with no monochromatic x + y = z;
2. none of the 2**5 = 32 colorings of {1, ..., 5} is Schur-free.
Restricting a Schur-free coloring keeps it Schur-free, so 2 rules out every n >= 5 and
together with 1 gives S(2) = 4. Exits 0 only if both checks pass.
"""

from __future__ import annotations

import itertools
import json
import sys
from collections.abc import Sequence
from pathlib import Path

WITNESS = Path(__file__).with_name("witness.json")
COLORS = 2
CLAIMED_S = 4


def is_schur_free(coloring: Sequence[int]) -> bool:
    """coloring[i - 1] is the color of i; checks every ordered x, y with x + y <= n."""
    n = len(coloring)
    return not any(
        coloring[x - 1] == coloring[y - 1] == coloring[x + y - 1]
        for x in range(1, n + 1)
        for y in range(1, n + 1)
        if x + y <= n
    )


def main(argv: Sequence[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else WITNESS
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"verify: FAIL: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    if not isinstance(record, dict):
        print(f"verify: FAIL: {path.name} is not a record object", file=sys.stderr)
        return 1
    coloring = record.get("coloring")
    failures = []
    if record.get("colors") != COLORS or record.get("n") != CLAIMED_S:
        failures.append(f"{path.name} records {record!r}, not a {COLORS}-coloring of 1..{CLAIMED_S}")
    elif not (
        isinstance(coloring, list)
        and len(coloring) == CLAIMED_S
        and all(type(c) is int and c in range(COLORS) for c in coloring)
    ):
        failures.append(f"{path.name} coloring {coloring!r} is not a {COLORS}-coloring of 1..{CLAIMED_S}")
    elif not is_schur_free(coloring):
        failures.append(f"recorded coloring {coloring} has a monochromatic x + y = z")

    counterexamples = [
        c for c in itertools.product(range(COLORS), repeat=CLAIMED_S + 1) if is_schur_free(c)
    ]
    if counterexamples:
        failures.append(f"{list(counterexamples[0])} is a Schur-free coloring of 1..{CLAIMED_S + 1}")

    for failure in failures:
        print(f"verify: FAIL: {failure}", file=sys.stderr)
    if failures:
        return 1
    total = COLORS ** (CLAIMED_S + 1)
    print(
        f"verify: ok: {coloring} is Schur-free on 1..{CLAIMED_S}; "
        f"all {total} colorings of 1..{CLAIMED_S + 1} have a monochromatic x + y = z"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
