"""Test the steps of PROOF.md on the beginning of the sequence.

Run from the repo root: uv run python problems/inverse_period_doubling_zeros/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import re
import sys
from bisect import bisect_left
from itertools import pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.inverse_period_doubling_zeros import search, verify

BITS = 20
C = 0.6942419136306174  # log_2 of the golden ratio


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def times(a: int, b: int, size: int) -> int:
    """Product of series over the field with two elements; bit n is the coefficient of X^n."""
    out = 0
    while b:
        low = b & -b
        out ^= a * low
        b ^= low
    return out & (2**size - 1)


def section_1(change: str = "") -> None:
    """The equation of D, and (1) and the identities of Lemma 1 for the series from the recurrence."""
    size = 1500
    d = sum(((n + 1 & -(n + 1)).bit_length() - 1) % 2 << n for n in range(size))
    square = times(d, d, size)
    left = d ^ (square << 1)
    need(times(left, 5, size) == 2, "equation of D")
    u = verify.inverse_sequence(2 * size)
    if change == "recurrence":
        for n in range(3, 2 * size, 2):
            u[n] = u[n // 4] if n % 4 == 1 else u[n // 2 - 1]
    series = sum(u[n] << n for n in range(size))
    second = times(series, series, size)
    third = times(second, series, size)
    need((third << 2 ^ second << 1 ^ series ^ series << 2 ^ 2) & (2**size - 1) == 0, "(1)")
    v = sum(u[2 * n + 1] << n for n in range(size))
    v2 = times(v, v, size)
    v3, v4 = times(v2, v, size), times(v2, v2, size)
    mask = 2**size - 1
    e = (1 ^ v ^ v << 1 ^ v2 << 1 ^ v3 << 2) & mask
    need(e == 0, "E = 0")
    # the identity (1 + XV) E = 1 + V + X^2 V^2 + X^3 V^4 for a series that is not a solution
    w = v ^ 0b1011000
    w2 = times(w, w, size)
    e = (1 ^ w ^ w << 1 ^ w2 << 1 ^ times(w2, w, size) << 2) & mask
    need(times(1 ^ w << 1, e, size) == (1 ^ w ^ w2 << 2 ^ times(w2, w2, size) << 3) & mask, "identity for E")
    need(v == (1 ^ v2 << 2 ^ v4 << 3) & mask, "recurrence for V")


def section_2(change: str = "") -> None:
    """Lemmas 2 and 3 and (2)."""
    u = verify.inverse_sequence(2**BITS)
    a = [n for n in range(2**BITS) if u[n]]
    need(a == search.ones(BITS), "Lemma 2, list")
    word = re.compile("1(11)*|1(1|00)*01(11)*" if change != "odd blocks" else "1(11)*|1(1|0)*01(11)*")
    need(all((word.fullmatch(f"{n:b}") is not None) == bool(u[n]) for n in range(1, 2**16)), "Lemma 2, words")
    need(not any(re.match("10*1010", f"{n:b}") for n in a), "(2)")
    fibonacci = [0, 1]
    while len(fibonacci) < BITS + 2:
        fibonacci.append(fibonacci[-1] + fibonacci[-2])
    for m in range(BITS):
        below = bisect_left(a, 2**m)
        need(below == fibonacci[m + 1] - (0 if m % 2 else 1), "Lemma 3, below 2^m")
        need(bisect_left(a, 2 ** (m + 1)) - below == fibonacci[m] + (-1) ** m, "Lemma 3, from 2^m on")


def section_3(change: str = "") -> None:
    """(3), and the numbers z of section 5."""
    u = verify.inverse_sequence(2**BITS)
    zeros = [n for n in range(2**BITS) if not u[n]]
    need(zeros[:9] == [0, 2, 3, 4, 6, 8, 9, 10, 11], "first terms of A317544")
    gaps = [y - x for x, y in pairwise(zeros)]
    need(set(gaps) == {1, 2}, "gaps are 1 or 2")
    a = [n for n in range(2**BITS) if u[n]]
    shift = 0 if change == "shift" else 1
    found = [n for n, g in enumerate(gaps) if g == 2]
    need(found == [x - j - shift for j, x in enumerate(a)][: len(found)], "(3)")
    for m in range(8, BITS - 1):
        # the least element of S from 2^m on belongs to a_j = 2^m + z with z close to K_m
        i = bisect_left(found, 2**m)
        z, t, below = a[i] - 2**m, found[i] - 2**m, bisect_left(a, 2**m)
        need(z == t + 1 + below + (i - below), "(5)")
        inside = [x - 2**m for x in a[below:i]]
        known = set(a)
        need(all(x in known or f"{x:b}".strip("1") == "" for x in inside), "the elements counted by i")
        need(i - below <= 3 * z**C + m, "size of i")


SECTIONS = {"section 1": (section_1, ["recurrence"]), "section 2": (section_2, ["odd blocks"]), "sections 3 and 5": (section_3, ["shift"])}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {error}")
                else:
                    print(f"FAIL: the wrong variant {change!r} of {name} was not noticed")
                    return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"FAIL {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
