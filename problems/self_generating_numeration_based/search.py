"""Compute the Garth-Palmer-Ta system for F = {2x, 4x+1, 16x+3, 32x+11} and write the record for verify.py.

Run from the repo root: uv run python problems/self_generating_numeration_based/search.py [OUT]

This works on words, not numbers: a non-zero element of S_F is an initial word (the expansion of some f(0) != 0)
followed by blocks, the j-digit expansions of the constants c of the maps x -> 2^j x + c (PROOF.md, Lemma 5). The
base is read off by counting: b_i is the number of elements with at most i digits (0 included). The forbidden
words are the minimal binary words that occur in no element. verify.py re-checks all of it with other code.
"""

from __future__ import annotations

import json
import sys
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent
FUNCTIONS = [[2, 0], [4, 1], [16, 3], [32, 11]]
BITS, BRUTE, SHOW = 20, 16, 5


def blocks() -> tuple[list[str], list[str]]:
    out = []
    for a, c in FUNCTIONS:
        j = a.bit_length() - 1
        assert a == 1 << j and c < 1 << j
        out.append(format(c, "b").zfill(j))
    return out, sorted({w.lstrip("0") for w in out if w.lstrip("0")})


def words(length: int) -> set[str]:
    """All elements with exactly `length` binary digits, as words."""
    blk, init = blocks()
    ends: list[set[str]] = [set() for _ in range(length + 1)]
    for w in init:
        if len(w) <= length:
            ends[len(w)].add(w)
    for n in range(1, length + 1):
        for w in list(ends[n]):
            for b in blk:
                if n + len(b) <= length:
                    ends[n + len(b)].add(w + b)
    return ends[length]


def record() -> dict:
    by_length = [words(n) for n in range(BITS + 1)]
    counts = [len(x) for x in by_length]
    b, total = [], 1
    for n in range(BITS + 1):
        b.append(total)
        total += counts[n + 1] if n < BITS else 0
    # the shortest recurrence b_n = sum of b_(n-k) over a set of lags that fits every computed term
    initial, lags = None, None
    for size in range(1, 7):
        for chosen in product([0, 1], repeat=size):
            if chosen[-1] != 1:
                continue
            ks = [k + 1 for k, t in enumerate(chosen) if t]
            if all(b[n] == sum(b[n - k] for k in ks) for n in range(size, BITS + 1)):
                initial, lags = b[:size], ks
                break
        if lags:
            break
    present = set()
    for group in by_length:
        for w in group:
            for i in range(len(w)):
                for j in range(i + 1, min(len(w), i + SHOW + 1) + 1):
                    present.add(w[i:j])
    forbidden = []
    for n in range(1, SHOW + 1):
        for t in product("01", repeat=n):
            w = "".join(t)
            if w not in present and w[1:] in present | {""} and w[:-1] in present | {""}:
                forbidden.append(w)
    return {
        "functions": FUNCTIONS,
        "initial": initial,
        "lags": lags,
        "bits": BITS,
        "brute": BRUTE,
        "forbidden": forbidden,
        "elements": 1 + sum(counts[1:BITS + 1]),
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else HERE / "result.json"
    out.write_text(json.dumps(record()) + "\n")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
