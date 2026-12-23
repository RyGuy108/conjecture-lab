"""Independent check of result.json for weak_schur_lower.

For each recorded colouring of [1, n] with k colours (a string of digits, colour of 1, 2, ..., n),
checks with plain integer bitsets that no colour class contains x < y with x + y in the class
(weakly sum-free), so WS(k) >= n. Also checks the recorded base word is a strongly sum-free
6-colouring (x = y allowed) of [1, 538]. It does not use search.py.
Usage: python3 verify.py [file.json]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
CLAIMED = {7: 2154, 8: 7002, 9: 22620}


def parse(entry: object) -> tuple[int, int, str] | str:
    if not isinstance(entry, dict):
        return "entry is not an object"
    k, n, word = entry.get("k"), entry.get("n"), entry.get("word")
    if type(k) is not int or type(n) is not int or not isinstance(word, str):
        return "k and n must be integers and word a string"
    if not 1 <= k <= 10 or n < 1:
        return f"bad k={k} or n={n}"
    if len(word) != n:
        return f"word has length {len(word)}, not n = {n}"
    allowed = set("0123456789"[:k])
    if not set(word) <= allowed:
        return f"word uses a symbol outside 0..{k - 1}"
    return k, n, word


def first_violation(k: int, n: int, word: str, strong: bool) -> tuple[int, int] | None:
    """Return (x, y) with x <= y, x + y <= n, all three the same colour (x < y unless strong)."""
    classes = [0] * k
    for i, ch in enumerate(word, start=1):
        classes[int(ch)] |= 1 << i
    for s in classes:
        x = 1
        t = s >> 1
        while t:
            if t & 1:
                hits = (s >> x) & s  # bit y set iff y and x + y are both in the class
                if not strong:
                    hits &= ~(1 << x)  # drop y = x
                if hits:
                    y = (hits & -hits).bit_length() - 1
                    return (min(x, y), max(x, y))
            t >>= 1
            x += 1
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        print(f"cannot read {path}: {exc}", file=sys.stderr)
        return 1
    if not isinstance(data, dict):
        print("FAIL: top level is not an object", file=sys.stderr)
        return 1
    if "base" in data:
        b = parse(data["base"])
        if isinstance(b, str):
            print(f"FAIL: base: {b}", file=sys.stderr)
            return 1
        bad = first_violation(*b, strong=True)
        if bad:
            print(f"FAIL: base is not strongly sum-free: {bad[0]} + {bad[1]}", file=sys.stderr)
            return 1
        print(f"ok: base word is a strongly sum-free {b[0]}-colouring of [1, {b[1]}]")
    cols = data.get("colourings")
    if not isinstance(cols, list) or not cols:
        print("FAIL: no colourings", file=sys.stderr)
        return 1
    seen = {}
    for entry in cols:
        p = parse(entry)
        if isinstance(p, str):
            print(f"FAIL: {p}", file=sys.stderr)
            return 1
        k, n, word = p
        bad = first_violation(k, n, word, strong=False)
        if bad:
            x, y = bad
            print(f"FAIL: WS({k}) colouring of [1, {n}]: {x} + {y} = {x + y} in one class", file=sys.stderr)
            return 1
        seen[k] = max(seen.get(k, 0), n)
        print(f"ok: weakly sum-free {k}-colouring of [1, {n}], so WS({k}) >= {n}")
    if path.resolve() == RECORDED.resolve() and seen != CLAIMED:
        print(f"FAIL: recorded bounds {seen} differ from the claim {CLAIMED}", file=sys.stderr)
        return 1
    for k, n in sorted(seen.items()):
        print(f"CLAIM: WS({k}) >= {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
