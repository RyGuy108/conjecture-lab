"""Independently re-check recorded circular words that bound R_cyc(NM_2k, K_l) from below.

Run from the repo root:
    uv run python problems/cyclic_ramsey_nested_words/verify.py            # result.json
    uv run python problems/cyclic_ramsey_nested_words/verify.py PATH       # another input

The record is {"definition": text, "entries": [{"k", "l", "n", "runs"}, ...]}. "runs" is the word
w(0) w(1) ... w(n-1) written as a list of [letter, length] pairs, in order; the word is read around a
circle, so w(n-1) stands next to w(0). It colours the edges of the complete graph on the points
0, ..., n-1 of the circle: {i, j} is red iff w(i) = w(j), and blue otherwise.

For each entry the script checks, with integers only, that

1. the runs are well formed and their lengths add up to exactly n;
2. the word has at most l - 1 different letters. Then any l points contain two with the same letter,
   so there is no blue K_l;
3. there is no red cyclic NM_2k, that is, no k chords {x_i, y_i} with w(x_i) = w(y_i) and
   x_1 < ... < x_k < y_k < ... < y_1 in the order of the circle read from x_1 once around;
4. n >= kl, so that the entry contradicts the equality R_cyc(NM_2k, K_l) = kl.

By 2 and 3, R_cyc(NM_2k, K_l) >= n + 1; the script prints that as a CLAIM line.

How 3 is computed. For a point a and 0 <= m <= n let f(a, m) be the largest number of pairwise nested
red chords with all ends among the m points a, a+1, ..., a+m-1 (mod n), nested in this linear order.
Then f(a, 0) = f(a, 1) = 0, and for m >= 2

    f(a, m) = max( f(a+1, m-1), f(a, m-1), f(a+1, m-2) + [w(a) = w(a+m-1)] ).

Proof. "At least" is clear: the first two terms use fewer points, and in the third a red chord
{a, a+m-1} is put around a nested family on the points strictly between its ends (without the bracket
the term is at most the first). "At most": take a largest family. If the point a or the point a+m-1
is not the end of a chord in it, the family is counted in the first or the second term. Otherwise both
are ends; the outermost chord contains both, so it is {a, a+m-1}, it is red, and the other chords
are nested on the points in between. The x's and y's of a cyclic nested family lie among the n points
that start at x_1, so the largest red cyclic nested matching has max over a of f(a, n) chords. The
table has n(n+1) entries, and only the last two values of m are kept.

Exit 0 only if every entry passes. The input is refused if it holds a float, a repeated key, an unknown
key, a repeated (k, l), or no entry.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MAX_N = 4000  # refuse longer words instead of running for hours
KEYS = {"k", "l", "n", "runs"}


class Reject(Exception):
    """The input is malformed or does not show what it says."""


def _no_float(text: str) -> int:
    raise Reject(f"non-integer number {text}")


def _object(pairs: list[tuple[str, object]]) -> dict:
    out = dict(pairs)
    if len(out) != len(pairs):
        raise Reject("repeated key in an object")
    return out


def load(path: Path) -> object:
    try:
        text = path.read_text(encoding="utf-8")
        return json.loads(
            text, parse_float=_no_float, parse_constant=_no_float, object_pairs_hook=_object
        )
    except (OSError, ValueError, RecursionError) as exc:
        raise Reject(f"cannot read {path}: {exc}") from exc


def is_int(value: object) -> bool:
    return type(value) is int  # not a bool


def expand(runs: object, n: int) -> list[int]:
    """The word as a list of n letters."""
    if not isinstance(runs, list) or not runs:
        raise Reject("runs must be a non-empty list")
    for run in runs:
        if not isinstance(run, list) or len(run) != 2 or not all(map(is_int, run)):
            raise Reject("each run must be [letter, length] with two integers")
        if run[0] < 0 or run[1] < 1:
            raise Reject("a letter must be >= 0 and a run length >= 1")
    total = sum(length for _, length in runs)
    if total != n:
        raise Reject(f"the runs have {total} points, not n = {n}")
    return [letter for letter, length in runs for _ in range(length)]


def max_nested_red(word: list[int]) -> int:
    """Most chords in a cyclic nested matching with equal letters at both ends of each chord."""
    n = len(word)
    if n < 2:
        return 0
    twice = word + word
    before = [0] * (n + 1)  # f(a, m-2) for a = 0..n, where a = n is a = 0 again
    last = [0] * (n + 1)  # f(a, m-1)
    for m in range(2, n + 1):
        now = [
            max(p, q, inner + (x == y))
            for p, q, inner, x, y in zip(last, last[1:], before[1:], twice, twice[m - 1:])
        ]
        # zip stops after n values: last[1:] has n entries
        now.append(now[0])
        before, last = last, now
    return max(last)


def check_entry(entry: object) -> tuple[int, int, int, int]:
    """(k, l, n, largest red nested matching) of a valid entry; raises Reject otherwise."""
    if not isinstance(entry, dict) or set(entry) != KEYS:
        raise Reject(f"an entry must have exactly the keys {', '.join(sorted(KEYS))}")
    k, l, n = entry["k"], entry["l"], entry["n"]
    if not all(map(is_int, (k, l, n))):
        raise Reject("k, l and n must be integers")
    if k < 1 or l < 2 or not 1 <= n <= MAX_N:
        raise Reject(f"need k >= 1, l >= 2 and 1 <= n <= {MAX_N}")
    where = f"(k, l, n) = ({k}, {l}, {n})"
    word = expand(entry["runs"], n)
    letters = len(set(word))
    if letters > l - 1:
        raise Reject(f"{where}: {letters} letters give a blue K_{l}")
    most = max_nested_red(word)
    if most >= k:
        raise Reject(f"{where}: the word has {most} nested red chords, so a red NM_{2 * k}")
    if n < k * l:
        raise Reject(f"{where}: n < kl = {k * l}, so this is no counterexample to R_cyc(NM_2k, K_l) = kl")
    return k, l, n, most


def check(document: object) -> list[tuple[int, int, int, int]]:
    if not isinstance(document, dict) or set(document) != {"definition", "entries"}:
        raise Reject("the record must have exactly the keys definition, entries")
    if not isinstance(document["definition"], str):
        raise Reject("definition must be text")
    entries = document["entries"]
    if not isinstance(entries, list) or not entries:
        raise Reject("entries must be a non-empty list")
    found = [check_entry(entry) for entry in entries]
    if len({(k, l) for k, l, _, _ in found}) != len(found):
        raise Reject("two entries for the same (k, l)")
    return found


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        found = check(load(path))
    except Reject as exc:
        print("REJECT:", exc, file=sys.stderr)
        return 1
    for k, l, n, most in found:
        print(f"ok: k = {k}, l = {l}: word of length {n} >= kl = {k * l}, at most {most} nested red chords")
        print(f"CLAIM: R_cyc(NM_{2 * k},K_{l}) >= {n + 1}")
    print("verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
