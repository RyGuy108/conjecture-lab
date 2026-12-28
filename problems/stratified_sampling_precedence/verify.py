"""Independently re-check when stratified sampling beats simple random sampling, on finite grids of rates, with integers only.

Run from the repo root:
    uv run python problems/stratified_sampling_precedence/verify.py            # result.json
    uv run python problems/stratified_sampling_precedence/verify.py PATH       # another record, e.g. a control

X is the number of successes in n independent trials with the success rates t_1, ..., t_n, and Y is an independent binomial variable with n
trials and the mean rate m = (t_1 + ... + t_n)/n. The script computes the sign of P(X > Y) - P(X < Y) from this definition and checks
  1. for every pair [n, d] in "grids" and all rates that are multiples of 1/d: if max + m <= A, then P(X > Y) >= P(X < Y), with equality only
     if all rates are equal; and if min + m >= 2 - A, then the same with X and Y exchanged; A is "max_plus_mean";
  2. on the same grids: if max + 2 m <= B, then P(X > Y) >= P(X < Y); B is "max_plus_twice_mean";
  3. for every entry [c, t, n] of "losing", in units of 1/"scale": the rates (c, t, ..., t) with n entries have max + 2 m < B + "margin" and
     P(X > Y) < P(X < Y).
Point 1 is proved for all rates in PROOF.md. Point 2 is known on these grids only. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from fractions import Fraction
from math import comb
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST_VECTORS = 100_000
MOST_TRIALS = 1000


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole_list(x: object, length: int, name: str) -> list[int]:
    need(type(x) is list and len(x) == length and all(type(y) is int for y in x), f"{name} must be {length} integers")
    return x


def fraction(x: object, name: str) -> Fraction:
    top, bottom = whole_list(x, 2, name)
    need(top > 0 and bottom > 0, f"{name} must be positive")
    return Fraction(top, bottom)


def one_more(law: list[int], rate: int, unit: int) -> list[int]:
    """The law of a sum after one more trial with the rate rate/unit, times unit."""
    return [(law[j] if j < len(law) else 0) * (unit - rate) + (law[j - 1] if j else 0) * rate for j in range(len(law) + 1)]


def sign(law: list[int], total: int, unit: int) -> int:
    """The sign of P(X > Y) - P(X < Y); X has the given law, up to a factor, and n = len(law) - 1 rates with the sum total/unit."""
    n = len(law) - 1
    good, bad = total, n * unit - total
    y = [comb(n, j) * good**j * bad ** (n - j) for j in range(n + 1)]
    wins = sum(law[i] * sum(y[:i]) for i in range(n + 1))
    losses = sum(law[i] * sum(y[i + 1 :]) for i in range(n + 1))
    return (wins > losses) - (wins < losses)


def vectors(n: int, d: int) -> Iterator[tuple[int, int, int, list[int]]]:
    """Least entry, greatest entry, sum and law of all non-decreasing vectors with n entries from 0, ..., d."""

    def grow(left: int, least: int, last: int, total: int, law: list[int]) -> Iterator[tuple[int, int, int, list[int]]]:
        if not left:
            yield least, last, total, law
            return
        for rate in range(last, d + 1):
            yield from grow(left - 1, least, rate, total + rate, one_more(law, rate, d))

    for first in range(d + 1):
        yield from grow(n - 1, first, first, first, one_more([1], first, d))


def check(record: object) -> tuple[str, str, str]:
    keys = {"grids", "max_plus_mean", "max_plus_twice_mean", "margin", "scale", "losing"}
    need(type(record) is dict and set(record) == keys, "wrong keys")
    a, b = fraction(record["max_plus_mean"], "max_plus_mean"), fraction(record["max_plus_twice_mean"], "max_plus_twice_mean")
    margin, scale = fraction(record["margin"], "margin"), record["scale"]
    need(type(scale) is int and 1 < scale <= 10**6, "scale must be an integer from 2 to 10^6")
    grids, losing = record["grids"], record["losing"]
    need(type(grids) is list and grids and type(losing) is list and losing, "grids and losing must be non-empty lists")

    for entry in losing:
        c, t, n = whole_list(entry, 3, "an entry of losing")
        need(0 < t < c <= scale and 2 <= n <= MOST_TRIALS, f"{entry}: out of range")
        total = c + (n - 1) * t
        need(Fraction(c, scale) + 2 * Fraction(total, n * scale) < b + margin, f"{entry}: max + 2 mean is not that small")
        # the law of n - 1 equal trials in closed form, then the last trial
        law = [comb(n - 1, j) * t**j * (scale - t) ** (n - 1 - j) for j in range(n)]
        need(sign(one_more(law, c, scale), total, scale) < 0, f"{entry}: simple random sampling does not win")

    for grid in grids:
        n, d = whole_list(grid, 2, "a grid")
        need(n >= 2 and d >= 1 and comb(n + d, n) <= MOST_VECTORS, f"grid {grid}: out of range")
        for least, greatest, total, law in vectors(n, d):
            mean = Fraction(total, n * d)
            low, high = Fraction(least, d), Fraction(greatest, d)
            better = sign(law, total, d)
            if least == greatest:
                need(better == 0, f"grid {grid}: equal rates")
                continue
            if high + mean <= a:
                need(better > 0, f"grid {grid}: max + mean <= {a} is not enough")
            if low + mean >= 2 - a:
                need(better < 0, f"grid {grid}: min + mean >= {2 - a} is not enough")
            if high + 2 * mean <= b:
                need(better >= 0, f"grid {grid}: max + 2 mean <= {b} is not enough")
    names = ", ".join(f"({n}, {d})" for n, d in grids)
    where = f"for all n rates that are multiples of 1/d, (n, d) = {names}"
    return (
        f"{where}: if max + mean <= {a}, then P(X > Y) >= P(X < Y), with equality only for equal rates",
        f"{where}: if max + 2 mean <= {b}, then P(X > Y) >= P(X < Y)",
        f"there are rates with max + 2 mean < {b} + {margin} and P(X > Y) < P(X < Y), for {len(losing)} values of max",
    )


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        claims = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for claim in claims:
        print(f"CLAIM: {claim}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
