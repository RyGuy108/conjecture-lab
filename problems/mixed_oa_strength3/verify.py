"""Independently re-check the recorded strength-3 mixed orthogonal arrays.

Run from the repo root:
    uv run python problems/mixed_oa_strength3/verify.py            # the recorded result
    uv run python problems/mixed_oa_strength3/verify.py PATH       # another input, e.g. a control

The input is a JSON file {"arrays": [entry, ...]}. Each entry has:
  * "N": the number of runs, "levels": the list of factor levels (one per column),
  * "array": N rows, each a list of len(levels) integers, entry c in [0, levels[c]),
  * "best_known": the largest number of two-level factors published for this N and these
    non-two-level factors before this record,
  * optional "reproduction": true when the array only matches best_known.
For every entry this script checks, with integers only and by brute-force counting:
  * the shape and ranges above, and that every level of every column occurs;
  * strength 3: for every set of three columns, the product P of their levels divides N
    and every one of the P level combinations occurs in exactly N // P rows;
  * the number a of two-level columns satisfies a > best_known, or a == best_known with
    "reproduction": true.
Strength 3 implies strength 2 and 1 (sum over the third column), so no separate check is
needed for those; the script checks them anyway for arrays with fewer than 3 columns.
It shares no code with search.py.

Exit 0 only if every entry passes.
"""

from __future__ import annotations

import itertools
import json
import sys
from collections import Counter
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def is_int(v: object) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def check_entry(e: dict) -> str | None:
    for f in ("N", "levels", "array", "best_known"):
        if f not in e:
            return f"missing field {f}"
    N, L, A, best = e["N"], e["levels"], e["array"], e["best_known"]
    if not is_int(N) or N < 1 or not is_int(best) or best < 0:
        return "N and best_known must be non-negative integers"
    if not isinstance(L, list) or len(L) < 3 or not all(is_int(s) and s >= 2 for s in L):
        return "levels must be a list of at least 3 integers >= 2"
    if not isinstance(A, list) or len(A) != N:
        return f"array has {len(A) if isinstance(A, list) else '?'} rows, expected {N}"
    k = len(L)
    for r in A:
        if not isinstance(r, list) or len(r) != k:
            return "a row has the wrong length"
        for c in range(k):
            if not is_int(r[c]) or not 0 <= r[c] < L[c]:
                return f"entry {r[c]!r} out of range in column {c}"
    for cols in itertools.combinations(range(k), 3):
        prod = L[cols[0]] * L[cols[1]] * L[cols[2]]
        if N % prod:
            return f"N not divisible by the level product of columns {cols}"
        cnt = Counter((r[cols[0]], r[cols[1]], r[cols[2]]) for r in A)
        if len(cnt) != prod or any(v != N // prod for v in cnt.values()):
            return f"columns {cols} are not balanced"
    a = sum(1 for s in L if s == 2)
    if a < best or (a == best and e.get("reproduction") is not True):
        return f"{a} two-level factors does not beat best_known {best}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
        entries = data["arrays"]
        assert isinstance(entries, list) and entries
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    ok = True
    for i, e in enumerate(entries):
        err = check_entry(e) if isinstance(e, dict) else "entry is not an object"
        if err:
            print(f"FAIL entry {i}: {err}", file=sys.stderr)
            ok = False
        else:
            L = e["levels"]
            big = [s for s in L if s != 2]
            tag = " (reproduction)" if e.get("reproduction") else ""
            print(f"ok: OA({e['N']}; {'*'.join(map(str, big))}*2^{len(L) - len(big)}; 3){tag}")
    if ok:
        for e in entries:
            factors = " ".join(f"{s}^{m}" for s, m in Counter(e["levels"]).items())
            print(f"CLAIM: an OA({e['N']}; {factors}; 3) exists")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
