"""Independently re-check where the zeros of the inverse period-doubling sequence have gaps of 2.

Run from the repo root:
    uv run python problems/inverse_period_doubling_zeros/verify.py            # result.json
    uv run python problems/inverse_period_doubling_zeros/verify.py PATH       # another record, e.g. a control

D = sum d_n X^n over the field with two elements, with d_n the exponent of 2 in n + 1, mod 2; U = sum u_n X^n is its inverse under
composition; b_0 < b_1 < ... are the n with u_n = 0. The record gives, for m = first_m, first_m + 1, ..., the least t >= 0 with
b_(n+1) - b_n = 2 for n = 2^m + t. If b were 2-regular, this list would be periodic from some m on (PROOF.md, section 5). This script
  1. checks the recurrence of PROOF.md, Lemma 1, on the first 1024 terms: with these u_n, D(U(X)) = X up to that power;
  2. finds the u_n from the recurrence, then b and its gaps, and compares the list.
That the list is not periodic for ever is the written proof. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LARGEST_M = 23
TERMS = 1024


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


def inverse_sequence(size: int) -> bytearray:
    u = bytearray(size)
    u[1] = 1
    for n in range(3, size, 2):
        u[n] = u[n // 4] if n % 4 == 3 else u[n // 2 - 1]
    return u


def recurrence_holds(u: bytearray) -> bool:
    """D(U) = X up to X^(TERMS - 1). A series is an integer whose bit n is the coefficient of X^n."""
    mask = 2**TERMS - 1
    series = sum(u[n] << n for n in range(TERMS))

    def times(a: int, b: int) -> int:
        out = 0
        while b:
            low = b & -b
            out ^= a * low
            b ^= low
        return out & mask

    def exponent_of_two(n: int) -> int:
        return (n & -n).bit_length() - 1

    total = 0
    for n in range(TERMS - 1, -1, -1):
        total = times(total, series) ^ exponent_of_two(n + 1) % 2
    return total == 2


def check(record: object) -> tuple[int, list[int]]:
    need(type(record) is dict and set(record) == {"first_m", "least_t"}, "wrong keys")
    first, least = record["first_m"], record["least_t"]
    need(whole(first) and 0 <= first <= LARGEST_M, f"first_m must be an integer from 0 to {LARGEST_M}")
    need(type(least) is list and least and all(whole(t) for t in least), "least_t must be a non-empty list of integers")
    last = first + len(least) - 1
    need(last <= LARGEST_M, f"m goes up to {LARGEST_M} at most")
    u = inverse_sequence(max(2 ** (last + 1) + 2 ** (last - 1), TERMS))
    need(recurrence_holds(u), "the recurrence does not give the inverse series")
    m, n, after = first, -1, None  # n is the index of the zero found last; b_n = zero
    for place, value in enumerate(u):
        if value:
            continue
        if after is not None and place - after == 2:
            # b_n = after, b_(n+1) = place; for small m one gap can be the first one for two values of m
            while n >= 2**m:
                t = n - 2**m
                need(least[m - first] == t, f"m = {m}: the least t is {t}")
                m += 1
                if m > last:
                    return first, least
        after = place
        n += 1
    raise Refused("the sequence was not computed far enough")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        first, least = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: for m = {first} to {first + len(least) - 1}, the least t >= 0 with b_(n+1) - b_n = 2 at n = 2^m + t is " + ", ".join(map(str, least)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
