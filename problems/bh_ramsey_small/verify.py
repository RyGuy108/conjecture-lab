"""Independently re-check the B_h-Ramsey table in result.json.

Run from the repo root:
    uv run python problems/bh_ramsey_small/verify.py            # the recorded result.json
    uv run python problems/bh_ramsey_small/verify.py PATH       # another record, e.g. a control

A set is B_h if all multisets of h of its elements (repetition allowed) have distinct sums.
BR_h(k) is the least n such that {1, ..., n} has no partition into k B_h sets (empty parts allowed).

For every entry the record gives a partition of {1, ..., m} into at most k classes; this script
checks it covers each of 1..m exactly once and that every class is B_h, by listing all
h-multiset sums. That proves BR_h(k) > m.
- "exact" entries {h, k, value, partition}: m = value - 1, and in addition this script searches
  every partition of {1, ..., value} into k B_h sets and must find none, so BR_h(k) = value.
  The search puts 1, 2, ... in turn into a non-empty class or the first empty class (classes are
  unlabelled, so this loses nothing) and keeps a class only while it stays B_h.
- "evidence" entries {h, k, value, partition}: only the partition is checked here (BR_h(k) > value - 1);
  the upper bound rests on the searches described in RESULT.md.
- "lower_bounds" entries {h, k, greater_than, partition}: m = greater_than.
Run on the recorded file it also requires the exact values to be the claimed table below.
Exact integer arithmetic only; no code from search.py. Exits 0 only if everything passes.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations_with_replacement
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")

# (h, k): BR_h(k). h = 2 rows are the known Sidon-Ramsey numbers (arXiv:2309.08553), a control.
CLAIMED_EXACT = {
    (2, 1): 3, (2, 2): 8, (2, 3): 15, (2, 4): 25,
    (3, 1): 3, (3, 2): 7, (3, 3): 10, (3, 4): 17, (3, 5): 21,
    (4, 1): 3, (4, 2): 5, (4, 3): 10, (4, 4): 13, (4, 5): 18,
}
MAX_H = 4


def is_int(v: object) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def is_bh(cls: list[int], h: int) -> bool:
    sums = [sum(ms) for ms in combinations_with_replacement(sorted(cls), h)]
    return len(sums) == len(set(sums))


def check_partition(part: object, m: int, k: int, h: int) -> str | None:
    if not isinstance(part, list) or len(part) > k:
        return f"partition is not a list of at most {k} classes"
    seen: list[int] = []
    for cls in part:
        if not isinstance(cls, list) or not all(is_int(x) for x in cls):
            return "a class is not a list of integers"
        if not is_bh(cls, h):
            return f"class {cls} is not B_{h}"
        seen.extend(cls)
    if sorted(seen) != list(range(1, m + 1)):
        return f"classes do not cover 1..{m} exactly once"
    return None


def splits(h: int, n: int, k: int) -> bool:
    """Exhaustive search: can {1..n} be partitioned into k B_h sets?"""
    # sums[c][j] = list of sums of all j-multisets of class c (sums[c][0] = [0]); full[c] = set(sums[c][h]).
    sums = [[[0]] + [[] for _ in range(h)] for _ in range(k)]
    full: list[set[int]] = [set() for _ in range(k)]
    size = [0] * k

    def grow(c: int, y: int) -> tuple[list[list[int]], set[int]] | None:
        old = sums[c]
        new = [[0]]
        for j in range(1, h + 1):
            # j-multisets of class + {y}: those without y, and y plus a (j-1)-multiset of class + {y}
            new.append(old[j] + [y + s for s in new[j - 1]])
        fresh = [y + s for s in new[h - 1]]  # sums of the h-multisets that contain y
        fresh_set = set(fresh)
        if len(fresh_set) != len(fresh) or not fresh_set.isdisjoint(full[c]):
            return None
        return new, fresh_set

    def place(y: int) -> bool:
        if y > n:
            return True
        for c in range(k):
            if size[c] == 0 and c > 0 and size[c - 1] == 0:
                break  # only the first empty class is tried
            grown = grow(c, y)
            if grown is None:
                continue
            saved = sums[c], full[c]
            sums[c], full[c] = grown[0], full[c] | grown[1]
            size[c] += 1
            if place(y + 1):
                return True
            sums[c], full[c] = saved
            size[c] -= 1
        return False

    return place(1)


def check(record: object, recorded: bool) -> list[str]:
    if not isinstance(record, dict):
        return ["record is not an object"]
    fails: list[str] = []
    passed: list[tuple[str, int, int, int]] = []
    found: dict[tuple[int, int], int] = {}
    for key, bound_key in (("exact", "value"), ("evidence", "value"), ("lower_bounds", "greater_than")):
        entries = record.get(key, [])
        if not isinstance(entries, list):
            fails.append(f"{key} is not a list")
            continue
        for e in entries:
            if not isinstance(e, dict):
                fails.append(f"{key}: entry is not an object")
                continue
            h, k, b = e.get("h"), e.get("k"), e.get(bound_key)
            if not (is_int(h) and is_int(k) and is_int(b)) or not (2 <= h <= MAX_H and k >= 1 and b >= 1):
                fails.append(f"{key}: bad h, k or {bound_key} in {e!r}"[:200])
                continue
            m = b - 1 if bound_key == "value" else b
            err = check_partition(e.get("partition"), m, k, h)
            if err:
                fails.append(f"{key} h={h} k={k}: {err}")
                continue
            passed.append((key, h, k, b))
    if fails:
        return fails  # before the exhaustive searches, which take a minute or more
    for key, h, k, b in passed:
        if key == "exact":
            if splits(h, b, k):
                fails.append(f"exact h={h} k={k}: [1, {b}] does split into {k} B_{h} sets")
                continue
            found[(h, k)] = b
        print(f"verify: ok {key} h={h} k={k} {'greater_than' if key == 'lower_bounds' else 'value'}={b}")
    if not found and not fails:
        fails.append("no exact entry")
    if recorded and found != CLAIMED_EXACT:
        fails.append(f"exact values {sorted(found.items())} differ from the claimed table")
    return fails


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"verify: FAIL: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    fails = check(record, recorded=not args)
    for f in fails:
        print(f"verify: FAIL: {f}", file=sys.stderr)
    if fails:
        return 1
    print("verify: PASS")
    for e in record.get("exact", []):
        print(f"CLAIM: BR_{e['h']}({e['k']}) = {e['value']}")
    for e in record.get("evidence", []):
        print(f"CLAIM: BR_{e['h']}({e['k']}) >= {e['value']}")
    for e in record.get("lower_bounds", []):
        print(f"CLAIM: BR_{e['h']}({e['k']}) > {e['greater_than']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
