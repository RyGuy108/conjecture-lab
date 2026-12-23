"""Re-check the recorded witnesses for S_k(n) (OEIS A396815 for k = 2, A396816 for k = 3).

Run from the repo root:
    python3 problems/sumfree_partition_cyclic/verify.py            # result.json
    python3 problems/sumfree_partition_cyclic/verify.py PATH       # another record, e.g. a control

S_k(n) is the largest |A| for A a subset of Z/nZ that is a union of k pairwise disjoint
sum-free sets (no x, y, z in one part with x + y = z mod n; x = y allowed). Each entry
{k, n, value, classes} must give exactly k lists of distinct integers in 1..n-1 (lists may be
empty), pairwise disjoint, with total size `value`, and with no part containing x, y and
(x + y) mod n. That shows S_k(n) >= value. For n in the published OEIS range the value must
equal the published term (a larger value would contradict OEIS, a smaller one is no use).
The matching upper bounds are checked by verify_upper.py. No solver, no code from search.py,
integers only. Exits 0 only if every entry passes.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")

# OEIS data read 2026-12-21: A396815 (k = 2) for n = 2..41, A396816 (k = 3) for n = 2..40.
PUBLISHED = {
    2: [1, 2, 3, 4, 4, 4, 6, 6, 8, 8, 9, 8, 9, 12, 12, 12, 12, 12, 16, 14, 16, 16, 18, 20, 17,
        18, 21, 20, 24, 20, 24, 24, 24, 28, 27, 24, 25, 26, 32, 28],
    3: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 13, 14, 14, 16, 16, 18, 18, 20, 20, 22, 22,
        24, 24, 26, 26, 27, 26, 28, 30, 29, 30, 33, 32, 33, 36, 36],
}


def published(k: int, n: int) -> int | None:
    terms = PUBLISHED.get(k, [])
    return terms[n - 2] if 2 <= n < 2 + len(terms) else None


def check_entry(entry: object) -> str | None:
    if not isinstance(entry, dict) or set(entry) != {"k", "n", "value", "classes"}:
        return f"entry {entry!r:.80} is not {{k, n, value, classes}}"
    k, n, value, classes = entry["k"], entry["n"], entry["value"], entry["classes"]
    if not all(type(x) is int for x in (k, n, value)):
        return f"entry {entry!r:.60}: k, n, value must be integers"
    if k not in (2, 3) or n < 2:
        return f"k = {k}, n = {n} out of range"
    tag = f"k = {k}, n = {n}"
    if not isinstance(classes, list) or len(classes) != k:
        return f"{tag}: needs exactly {k} parts"
    used: set[int] = set()
    for part in classes:
        if not isinstance(part, list) or not all(type(x) is int for x in part):
            return f"{tag}: a part is not a list of integers"
        for x in part:
            if not 1 <= x <= n - 1:
                return f"{tag}: element {x} is not in 1..{n - 1}"
            if x in used:
                return f"{tag}: element {x} appears twice"
            used.add(x)
        members = set(part)
        for x in part:
            for y in part:
                if (x + y) % n in members:
                    return f"{tag}: {x} + {y} = {(x + y) % n} mod {n} inside one part"
    if len(used) != value:
        return f"{tag}: parts hold {len(used)} elements, record says {value}"
    pub = published(k, n)
    if pub is not None and value != pub:
        return f"{tag}: value {value} differs from the published term {pub}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"verify: FAIL: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    entries = record.get("witnesses") if isinstance(record, dict) else None
    if not isinstance(entries, list) or not entries:
        print(f"verify: FAIL: {path.name} has no witnesses", file=sys.stderr)
        return 1
    keys = [(e.get("k"), e.get("n")) if isinstance(e, dict) else None for e in entries]
    if len(set(keys)) != len(keys):
        print(f"verify: FAIL: {path.name} lists some (k, n) twice", file=sys.stderr)
        return 1
    failures = [f for f in map(check_entry, entries) if f]
    for failure in failures:
        print(f"verify: FAIL: {failure}", file=sys.stderr)
    if failures:
        return 1
    print(f"verify: OK: {len(entries)} witnesses re-checked ({path.name})")
    for e in entries:
        print(f"CLAIM: S_{e['k']}({e['n']}) >= {e['value']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
