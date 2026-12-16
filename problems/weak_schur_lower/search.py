"""Build weak Schur colourings of [1, N] from a strongly sum-free 6-colouring of [1, 538].

Three published constructions, applied to the base word in s6_538.txt (colours 0..5, position i
is the colour of i):
  * Rowley, arXiv:2011.11292, WS(r+1) >= 4 S(r) + 2   -> 7 colours on [1, 2154]
  * Rowley, arXiv:2011.11292, WS(r+2) >= 13 S(r) + 8  -> 8 colours on [1, 7002]
  * Ageron et al., arXiv:2112.03175, WS(r+3) >= 42 S(r) + 24 (23-WS-template of width 42)
                                                        -> 9 colours on [1, 22620]
Usage: python3 search.py [--out result.json]
The output records every colouring as a string of digits (colour of 1, 2, ..., N).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
BASE = HERE / "s6_538.txt"


def read_base(path: Path = BASE) -> list[int]:
    word = path.read_text().strip()
    return [int(c) for c in word]


def rowley_4(q: list[int], r: int) -> list[int]:
    """[1, 4m+2] with r+1 colours: 1 and x = 2 mod 4 get colour r, the rest follow q."""
    m = len(q)
    col = []
    for x in range(1, 4 * m + 3):
        if x == 1 or x % 4 == 2:
            col.append(r)
        elif x % 4 == 3:
            col.append(q[(x + 1) // 4 - 1])
        elif x % 4 == 0:
            col.append(q[x // 4 - 1])
        else:
            col.append(q[(x - 1) // 4 - 1])
    return col


def rowley_13(q: list[int], r: int) -> list[int]:
    """[1, 13m+8] with r+2 colours; the block [13i-4, 13i+4] follows q[i]."""
    m = len(q)
    col = []
    for x in range(1, 13 * m + 9):
        if x in (1, 2, 4) or x % 13 == 8:
            col.append(r)
        elif x == 3 or x % 13 in (5, 6, 7):
            col.append(r + 1)
        else:
            col.append(q[(x + 4) // 13 - 1])
    return col


# The 23-WS-template of width 42 from Ageron et al. (classes 1..3 fixed, class 4 is the "free" class).
TEMPLATE_42 = {
    1: [1, 2, 4, 8, 11, 22, 25, 48, 53],
    2: [3, 5, 6, 7, 19, 21, 23, 36, 50, 51, 52, 63, 64, 65],
    3: [9, 10, *range(12, 19), 20, *range(54, 63)],
    4: [24, *range(26, 36), *range(37, 48), 49],
}


def ageron_42(q: list[int]) -> list[int]:
    """[1, 42m+24] with 3 + len(set(q)) colours (9 for a 6-colour base)."""
    a, b = 42, 23
    f = {x: c for c, xs in TEMPLATE_42.items() for x in xs}
    assert sorted(f) == list(range(1, a + b + 1))
    m = len(q)
    n = a * m + b
    col = []
    for x in range(1, n + 1):
        if x <= b:
            col.append(f[x] - 1)
            continue
        px = x % a
        if px <= b:
            px += a
        lam = (x - px) // a + 1
        col.append(f[px] - 1 if f[px] < 4 else 3 + q[lam - 1])
    col.append(0)  # one more number, n + 1, joins class 1
    return col


def build(q: list[int]) -> dict:
    r = len(set(q))
    out = []
    for k, name, col in (
        (r + 1, "Rowley 4S(r)+2", rowley_4(q, r)),
        (r + 2, "Rowley 13S(r)+8", rowley_13(q, r)),
        (r + 3, "Ageron et al. 42S(r)+24", ageron_42(q)),
    ):
        out.append({"k": k, "n": len(col), "construction": name, "word": "".join(map(str, col))})
    return {"base": {"k": r, "n": len(q), "word": "".join(map(str, q))}, "colourings": out}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, help="write result-style JSON here")
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)
    data = build(read_base())
    for c in data["colourings"]:
        print(f"WS({c['k']}) >= {c['n']}  ({c['construction']})")
    if args.out:
        args.out.write_text(json.dumps(data, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
