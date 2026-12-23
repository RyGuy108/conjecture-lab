"""Independently re-check a van der Waerden lower bound W(r, k) > n from an explicit colouring.

Run from the repo root:
    uv run python problems/van_der_waerden_lower/verify.py            # the recorded result
    uv run python problems/van_der_waerden_lower/verify.py PATH       # another input, e.g. a control

The input is JSON {"r": int, "k": int, "n": int, "colouring": [c(1), ..., c(n)]}. The check
confirms that r >= 1, k >= 2 and n >= 1 are integers, that the colouring is a list of exactly
n integers in 0..r-1, and that for every start a >= 1 and difference d >= 1 with
a + (k-1)d <= n the k numbers a, a+d, ..., a+(k-1)d do not all get one colour. Then
W(r, k) > n. Exits 0 only if every check passes.

Plain loops over all progressions, integers only; this file imports nothing from search.py
or from anything else in problems/.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def is_int(v: object) -> bool:
    return type(v) is int  # rejects bool and float


def first_mono_progression(colouring: list[int], k: int) -> tuple[int, int] | None:
    """(a, d) of the first monochromatic k-term progression in 1..n, or None."""
    n = len(colouring)
    for a in range(1, n + 1):
        ca = colouring[a - 1]
        d = 1
        while a + (k - 1) * d <= n:
            i = 1
            while i < k and colouring[a + i * d - 1] == ca:
                i += 1
            if i == k:
                return a, d
            d += 1
    return None


def check(record: object) -> list[str]:
    if not isinstance(record, dict):
        return ["record is not a JSON object"]
    for key in ("r", "k", "n", "colouring"):
        if key not in record:
            return [f"record has no {key!r}"]
    r, k, n, col = record["r"], record["k"], record["n"], record["colouring"]
    if not (is_int(r) and is_int(k) and is_int(n)):
        return [f"r, k, n must be integers, got {r!r}, {k!r}, {n!r}"]
    if r < 1 or k < 2 or n < 1:
        return [f"need r >= 1, k >= 2, n >= 1, got r={r}, k={k}, n={n}"]
    if not isinstance(col, list):
        return ["colouring is not a list"]
    if len(col) != n:
        return [f"colouring has {len(col)} entries, record says n = {n}"]
    for i, c in enumerate(col, start=1):
        if not is_int(c) or not 0 <= c < r:
            return [f"colour of {i} is {c!r}, not an integer in 0..{r - 1}"]
    bad = first_mono_progression(col, k)
    if bad is not None:
        a, d = bad
        terms = [a + i * d for i in range(k)]
        return [f"monochromatic {k}-term progression {terms} (colour {col[a - 1]})"]
    return []


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"verify: FAIL: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    failures = check(record)
    for failure in failures:
        print(f"verify: FAIL: {path.name}: {failure}", file=sys.stderr)
    if failures:
        return 1
    print(
        f"verify: ok: {path.name}: {record['r']}-colouring of 1..{record['n']} with no "
        f"monochromatic {record['k']}-term progression, so W({record['r']},{record['k']}) > {record['n']}"
    )
    print(f"CLAIM: W({record['r']},{record['k']}) > {record['n']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
