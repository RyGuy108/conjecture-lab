"""Independently re-check the claimed result: lower bounds A(n, d, w) >= M by explicit codes.

A(n, d, w) is the largest number of binary words of length n and weight w with pairwise
Hamming distance at least d. An explicit set of M such words proves A(n, d, w) >= M.

Run from the repo root:
    python3 problems/constant_weight_codes/verify.py            # the recorded result
    python3 problems/constant_weight_codes/verify.py PATH       # another input, e.g. a control

Input: {"codes": [{"n": 28, "d": 8, "w": 7, "claim": "A(28,8,7) >= 300", "group": "...",
"words": [bitmask, ...]}, ...]}. Bit i of a word (an int, 0 <= word < 2^n) is coordinate i.
The words must be distinct, each of weight exactly w, the number of words must equal the
bound in the claim, and every pair must differ in at least d coordinates. "group" is a label
for how the code was found and is not checked. The check reads each word's coordinates with
str.format into a 0/1 string and compares strings position by position: it uses no code from
this folder and only integers.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"n", "d", "w", "claim", "group", "words"}
MAX_PAIRS = 20_000_000


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def reject_decimal(text: str) -> None:
    raise ValueError(f"non-integer number {text!r}")


def is_int(x: object) -> bool:
    return isinstance(x, int) and not isinstance(x, bool)


def check_entry(e: object) -> str | None:
    if not isinstance(e, dict) or set(e) != KEYS:
        return f"each entry must have exactly the keys {sorted(KEYS)}"
    n, d, w, words = e["n"], e["d"], e["w"], e["words"]
    if not (is_int(n) and is_int(d) and is_int(w)):
        return "n, d, w must be integers"
    if not (1 <= w <= n and 1 <= d <= n):
        return f"need 1 <= w <= n and 1 <= d <= n, got n={n}, d={d}, w={w}"
    if not isinstance(e["group"], str):
        return "group must be a string"
    if not isinstance(words, list) or not words:
        return "words must be a non-empty list"
    if e["claim"] != f"A({n},{d},{w}) >= {len(words)}":
        return f"claim {e['claim']!r} does not match n={n}, d={d}, w={w} and {len(words)} words"
    rows = []
    seen = set()
    for x in words:
        if not is_int(x) or x < 0 or x >= 2**n:
            return f"word {x!r} is not an integer in [0, 2^{n})"
        if x in seen:
            return f"word {x} listed twice"
        seen.add(x)
        row = format(x, "b").zfill(n)
        if row.count("1") != w:
            return f"word {x} has weight {row.count('1')}, not {w}"
        rows.append(row)
    m = len(rows)
    if m * (m - 1) // 2 > MAX_PAIRS:
        return f"{m} words is more than this script checks"
    for i in range(m):
        a = rows[i]
        for j in range(i + 1, m):
            b = rows[j]
            dist = sum(1 for k in range(n) if a[k] != b[k])
            if dist < d:
                return f"words {words[i]} and {words[j]} are at distance {dist} < {d}"
    print(f"verify.py: OK A({n},{d},{w}) >= {m} ({m * (m - 1) // 2} pairs checked)")
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(), parse_float=reject_decimal, parse_constant=reject_decimal)
    except (OSError, ValueError) as exc:
        return fail(f"cannot read {path}: {exc}")
    if not isinstance(data, dict) or set(data) != {"codes"}:
        return fail('top level must be {"codes": [...]}')
    codes = data["codes"]
    if not isinstance(codes, list) or not codes:
        return fail("codes must be a non-empty list")
    claims = set()
    for e in codes:
        err = check_entry(e)
        if err:
            return fail(err)
        if e["claim"] in claims:
            return fail(f"claim {e['claim']} repeated")
        claims.add(e["claim"])
    for e in codes:
        print(f"CLAIM: A({e['n']},{e['d']},{e['w']}) >= {len(e['words'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
