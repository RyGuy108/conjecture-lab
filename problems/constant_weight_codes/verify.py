"""Independently re-check recorded codes: Constant-weight codes: new lower bounds in Brouwer's table.

Run from the repo root:
    uv run python problems/constant_weight_codes/verify.py            # the recorded result
    uv run python problems/constant_weight_codes/verify.py PATH       # another input, e.g. a control

Input: JSON {"codes": [{"n": n, "d": d, "w": w, "table_lower_bound": t, "table_read": "date",
"words": [[support positions], ...]}, ...]}. For each code this checks, with Python ints only:
every word is a list of w distinct ints in 0..n-1; no word repeats; every pair of words is at
Hamming distance >= d (popcount of the XOR of bitmasks); and the number of words is strictly
larger than table_lower_bound, the value recorded from Brouwer's table on table_read.
Exit 0 only if every code passes. Does not import search code from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")


def check_code(c: object) -> str | None:
    if not isinstance(c, dict):
        return "code is not an object"
    n, d, w, t, words = c.get("n"), c.get("d"), c.get("w"), c.get("table_lower_bound"), c.get("words")
    for name, v in (("n", n), ("d", d), ("w", w), ("table_lower_bound", t)):
        if type(v) is not int:
            return f"{name} is not an int"
    if not (1 <= w <= n <= 128 and d >= 2):
        return "parameters out of range"
    if not isinstance(words, list):
        return "words is not a list"
    masks = []
    for k, s in enumerate(words):
        if not isinstance(s, list) or any(type(x) is not int for x in s):
            return f"word {k} is not a list of ints"
        if len(s) != w or len(set(s)) != w:
            return f"word {k} does not have {w} distinct positions"
        if any(x < 0 or x >= n for x in s):
            return f"word {k} has a position outside 0..{n - 1}"
        m = 0
        for x in s:
            m |= 1 << x
        masks.append(m)
    if len(set(masks)) != len(masks):
        return "a word repeats"
    for i in range(len(masks)):
        a = masks[i]
        for j in range(i + 1, len(masks)):
            if (a ^ masks[j]).bit_count() < d:
                return f"words {i} and {j} are at distance < {d}"
    if len(masks) <= t:
        return f"{len(masks)} words do not beat the table's lower bound {t}"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        print(f"verify.py: cannot read {path}: {e}", file=sys.stderr)
        return 1
    codes = data.get("codes") if isinstance(data, dict) else None
    if not isinstance(codes, list) or not codes:
        print("verify.py: no codes", file=sys.stderr)
        return 1
    for k, c in enumerate(codes):
        err = check_code(c)
        if err:
            print(f"verify.py: code {k}: {err}", file=sys.stderr)
            return 1
        print(f"code {k}: A({c['n']},{c['d']},{c['w']}) >= {len(c['words'])} > table {c['table_lower_bound']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
