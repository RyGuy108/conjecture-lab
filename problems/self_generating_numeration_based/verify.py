"""Independently re-check the Garth-Palmer-Ta numeration system on all elements below 2^bits, in exact integers.

Run from the repo root:
    uv run python problems/self_generating_numeration_based/verify.py            # result.json
    uv run python problems/self_generating_numeration_based/verify.py PATH       # another record, e.g. a control

S_F is the smallest set of non-negative integers that contains 0 and is closed under every map x -> a x + c in F.
Words are binary expansions, most significant digit first, and 0 is the empty word; the radix order (shorter
first, then lexicographic) is the numeric order. N(w) is the index of w in S_F in this order, starting at 0.
From the record this script checks, for F and the base b given there:
  1. b starts as recorded and follows the recorded recurrence, and is strictly increasing;
  2. based: N(w) = sum_i b_i w_i for every element w of S_F below 2^bits (w_i the digit of weight 2^i);
  3. greedy: for every n < b_brute, the word of the n-th element is the largest, in radix order, of all binary
     words v with sum_i b_i v_i = n (found by listing all words of at most brute digits);
  4. the elements below 2^bits other than 0 are exactly the binary words that start with 1 and contain none of
     the recorded forbidden words, and their number is the recorded one.
The words below 2^bits are all elements of S_F below 2^bits: every map gives f(x) >= 2x, so a smaller element
comes from a smaller one. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"functions", "initial", "lags", "bits", "brute", "forbidden", "elements"}
MOST_BITS = 22
MOST_BRUTE = 16


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object) -> bool:
    return type(x) is int


def value(x: int, b: list[int]) -> int:
    total, i = 0, 0
    while x:
        if x & 1:
            total += b[i]
        x >>= 1
        i += 1
    return total


def check(record: object) -> tuple[list[list[int]], list[int], int, int]:
    need(type(record) is dict and set(record) == KEYS, f"the record must have exactly the keys {sorted(KEYS)}")
    functions, initial, lags = record["functions"], record["initial"], record["lags"]
    bits, brute, forbidden, elements = record["bits"], record["brute"], record["forbidden"], record["elements"]
    need(type(functions) is list and functions, "functions must be a non-empty list")
    for f in functions:
        need(type(f) is list and len(f) == 2 and all(whole(x) for x in f) and f[0] >= 2 and f[1] >= 0, "a function is [a, c] with a >= 2, c >= 0")
    need(type(initial) is list and initial and all(whole(x) for x in initial) and initial[0] == 1, "initial must be integers from b_0 = 1")
    need(type(lags) is list and lags and all(whole(x) and 1 <= x <= len(initial) for x in lags), "each lag must be between 1 and len(initial)")
    need(whole(bits) and 1 <= bits <= MOST_BITS, f"bits must be an integer from 1 to {MOST_BITS}")
    need(whole(brute) and 1 <= brute <= min(bits, MOST_BRUTE), f"brute must be an integer from 1 to min(bits, {MOST_BRUTE})")
    need(type(forbidden) is list and all(type(w) is str and w and set(w) <= {"0", "1"} for w in forbidden), "forbidden must be binary words")
    need(whole(elements), "elements must be an integer")
    # 1. the base
    b = list(initial)
    while len(b) < bits + 1:
        b.append(sum(b[len(b) - k] for k in lags))
    need(all(b[i] < b[i + 1] for i in range(len(b) - 1)), "the base is not strictly increasing")
    # 2. S_F below 2^bits, then based
    limit = 1 << bits
    found, todo = {0}, [0]
    while todo:
        x = todo.pop()
        for a, c in functions:
            y = a * x + c
            if y < limit and y not in found:
                found.add(y)
                todo.append(y)
    ordered = sorted(found)
    for n, x in enumerate(ordered):
        need(value(x, b) == n, f"N({x:b}) = {n} but the base gives {value(x, b)}")
    # 3. greedy, by listing every word of at most `brute` digits
    need(len(ordered) >= b[brute], "fewer elements than b_brute")
    best: dict[int, int] = {}
    for v in range(1 << brute):
        n = value(v, b)
        if n < b[brute] and v > best.get(n, -1):  # for these n every representation has at most `brute` digits
            best[n] = v
    need(sorted(best) == list(range(b[brute])), "some n below b_brute has no representation")
    for n in range(b[brute]):
        need(best[n] == ordered[n], f"n = {n}: the element {ordered[n]:b} is not the radix-largest representation {best[n]:b}")
    # 4. the forbidden words
    words = {format(x, "b") for x in range(1, limit) if not any(w in format(x, "b") for w in forbidden)}
    need(words == {format(x, "b") for x in ordered if x}, "S_F is not the set of words avoiding the forbidden words")
    need(elements == len(ordered), f"S_F has {len(ordered)} elements below 2^bits")
    return functions, initial, bits, elements


def describe(functions: list[list[int]]) -> str:
    return "{" + ", ".join(f"{a}x" if c == 0 else f"{a}x+{c}" for a, c in functions) + "}"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text(), object_pairs_hook=no_repeats)
        functions, initial, bits, elements = check(record)
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    lags = " + ".join(f"b_(n-{k})" for k in record["lags"])
    print(
        f"CLAIM: S_F with F = {describe(functions)} is based and greedy with base b = {', '.join(map(str, initial))}, "
        f"b_n = {lags}, checked on its {elements} elements below 2^bits for bits = {bits}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
