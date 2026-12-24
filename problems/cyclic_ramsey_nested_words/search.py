"""Build the circular words of result.json and families.json.

    uv run python problems/cyclic_ramsey_nested_words/search.py            # rewrite both files
    uv run python problems/cyclic_ramsey_nested_words/search.py --scan     # n, M(w), n - kl per family

A word over r letters colours the pairs of points of a circle: red iff equal letters. With M(w) the
largest red cyclic nested matching, a word of length n gives R_cyc(NM_2k, K_l) >= n + 1 for
k = M(w) + 1 and l = r + 1. Four sources of words:

- `family(j, r)`, j = 1, 2, 3: runs s = 0, 1, ..., r(jr+1) - 1 with letter s mod r and a length that
  depends only on s mod (jr+1). PROOF.md bounds M(w) for every r >= 4 (Theorems 1 and 9).
- `pattern(r)`: the same with run lengths of period 3r + 2. Only computed, no proof; good for even r.
- `segments(r, text)`: words found by the annealing program anneal_segments.cpp, whose output line
  lists segments "A/e/f/o": segment i has A points and majority letter i mod r; if e > 0 it repeats
  (f majority letters, then e of each other letter, ascending for o = 0 and descending for o = 1).
  The block of all segments is repeated with its letters shifted by the number of segments.
"""

from __future__ import annotations

import json
import sys
from itertools import groupby
from math import gcd
from pathlib import Path

HERE = Path(__file__).parent

# run lengths that are not 1, by type s mod (jr + 1), as (a, b, length) for the type ar + b;
# D and the bound on the low group are those of Theorem 9 in PROOF.md
HEAVY = {
    1: [(0, 0, 7), (0, 1, 2), (1, 0, 4)],
    2: [(0, 0, 3), (0, 1, 6), (0, 2, 8), (1, 2, 5)],
    3: [(0, 0, 8), (0, 1, 15), (0, 2, 3), (1, 1, 2), (2, 1, 2), (2, 2, 2)],
}
SPREAD = {1: 2, 2: 4, 3: 6}
LOW_GROUP = {1: 6, 2: 11, 3: 16}

# lines printed by anneal_segments.cpp (segment lists only)
FOUND = {
    (67, 7): "31/0/0/0,6/0/0/0,3/0/0/0,3/0/0/0,3/0/0/0,3/0/0/0,5/0/0/0,8/0/0/0,3/0/0/0,3/0/0/0,"
    "3/0/0/0,3/0/0/0,3/0/0/0,4/0/0/0,3/0/0/0,3/0/0/0,3/0/0/0,3/0/0/0,10/0/0/0,6/0/0/0,3/0/0/0,"
    "3/0/0/0,3/0/0/0,3/0/0/0,6/0/0/0,31/0/0/0",
    (137, 8): "3/2/10/0,3/3/10/0,14/1/5/0,5/3/10/0,41/1/1/0,0/3/11/0,0/2/1/0,0/2/9/0,0/1/3/0,"
    "6/3/11/1,47/0/6/1,29/0/10/1,3/2/19/1,3/0/10/1,3/3/8/1",
}


def periodic(r: int, lengths: list[int]) -> list[list[int]]:
    """Runs s = 0, 1, ... with letter s mod r and length lengths[s mod p], up to the common period."""
    p = len(lengths)
    return [[s % r, lengths[s % p]] for s in range(p * r // gcd(p, r))]


def family(j: int, r: int) -> list[list[int]]:
    lengths = [1] * (j * r + 1)
    for a, b, c in HEAVY[j]:
        lengths[a * r + b] = c
    return periodic(r, lengths)


def pattern(r: int) -> list[list[int]]:
    two = [2] * (r - 2)
    return periodic(r, [15, 15, 4, *two, 4, 5, *two, 4, *[1] * (r - 1), 2])


def segments(r: int, text: str) -> list[list[int]]:
    block: list[int] = []
    parts = [tuple(map(int, part.split("/"))) for part in text.split(",")]
    for i, (size, e, f, down) in enumerate(parts):
        for at in range(size):
            z = at % (f + (r - 1) * e) if e else 0
            shift = 1 + (z - f) // e if e and z >= f else 0
            block.append((i + (-shift if down else shift)) % r)
    d = len(parts) % r
    copies = r // gcd(r, d) if d else 1
    word = [(x + c * d) % r for c in range(copies) for x in block]
    return [[letter, len(list(group))] for letter, group in groupby(word)]


def points(runs: list[list[int]]) -> list[int]:
    return [letter for letter, length in runs for _ in range(length)]


def largest_nested(word: list[int]) -> int:
    """M(w) by a method that is not verify.py's.

    Cut the circle before the point a and split the linear word at some place: the x's lie before it
    and the y's after it, so a nested red family is a common subsequence of the part before the split
    and the reverse of the part after it. The longest one for every split comes out of one table of
    common subsequences of the cut word u and its reverse: with i points of u and j points of the
    reverse, i + j = n. The table is kept as bit vectors (one row per i): bit j of the row is 0
    exactly when the longest common subsequence grows from j to j + 1 points of the reverse.
    """
    n = len(word)
    full = (1 << n) - 1
    best = 0
    for a in range(n):
        u = word[a:] + word[:a]
        where: dict[int, int] = {}
        for at, letter in enumerate(reversed(u)):
            where[letter] = where.get(letter, 0) | 1 << at
        row = full
        for i, letter in enumerate(u, 1):
            hit = row & where[letter]
            row = ((row + hit) | (row - hit)) & full
            left = n - i
            if min(i, left) > best:  # a common subsequence is no longer than either part
                best = max(best, left - (row & ((1 << left) - 1)).bit_count())
    return best


def entry(k: int, l: int, runs: list[list[int]]) -> dict:
    return {"k": k, "l": l, "n": sum(c for _, c in runs), "runs": runs}


def entries() -> list[dict]:
    return [
        entry(18, 10, family(1, 9)),
        entry(30, 7, pattern(6)),
        entry(42, 8, family(3, 7)),
        entry(31, 9, family(2, 8)),
        entry(35, 9, pattern(8)),
        entry(33, 10, family(2, 9)),
        entry(40, 11, pattern(10)),
        entry(37, 12, family(2, 11)),
        entry(45, 13, pattern(12)),
        entry(67, 7, segments(6, FOUND[67, 7])),
        entry(137, 8, segments(7, FOUND[137, 8])),
    ]


def result_text() -> str:
    head = (
        "circular words as [letter, length] runs; points i, j of the circle are joined by a red edge iff "
        "their letters are equal; each word has no red cyclic NM_2k and at most l - 1 letters, so "
        "R_cyc(NM_2k,K_l) >= n + 1 > kl"
    )
    rows = ",\n".join("  " + json.dumps(e, separators=(", ", ": ")) for e in entries())
    return f'{{\n "definition": {json.dumps(head)},\n "entries": [\n{rows}\n ]\n}}\n'


def families_text() -> str:
    head = (
        "run-length profiles of Theorem 9 in PROOF.md: period p = jr + 1, letters s mod r, runs of type "
        "ar + b have the length given as [a, b, length], all other runs have length 1; low_group_max bounds "
        "g_0 + ... + g_D for every r >= 4"
    )
    rows = ",\n".join(
        "  " + json.dumps(
            {"j": j, "D": SPREAD[j], "low_group_max": LOW_GROUP[j], "heavy": [list(h) for h in HEAVY[j]]}
        )
        for j in HEAVY
    )
    return f'{{\n "definition": {json.dumps(head)},\n "families": [\n{rows}\n ]\n}}\n'


def main(argv: list[str]) -> int:
    if argv == ["--scan"]:
        for name, build, rs in (
            ("family 1", lambda r: family(1, r), range(4, 13)),
            ("family 2", lambda r: family(2, r), range(4, 12)),
            ("family 3", lambda r: family(3, r), range(4, 10)),
            ("pattern", pattern, range(4, 17)),
        ):
            for r in rs:
                word = points(build(r))
                n, k = len(word), largest_nested(word) + 1
                print(f"{name}: r = {r}, l = {r + 1}, n = {n}, k = {k}, n - kl = {n - k * (r + 1)}", flush=True)
        return 0
    if argv:
        print(__doc__, file=sys.stderr)
        return 2
    (HERE / "result.json").write_text(result_text(), encoding="utf-8")
    (HERE / "families.json").write_text(families_text(), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
