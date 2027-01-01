"""Re-check the recorded distances in undirected de Bruijn networks, and the recorded limits c(d).

Run from the repo root:
    uv run python problems/de_bruijn_mean_eccentricity/verify.py           # result.json
    uv run python problems/de_bruijn_mean_eccentricity/verify.py PATH      # another record, e.g. a control

UB(d, D) has the words of length D over d letters as vertices. A word x_0 ... x_(D-1) is joined to the words x_1 ... x_(D-1) b and
b x_0 ... x_(D-2), b any letter. A word is kept here as the number with the digits x_0 ... x_(D-1) in base d.

For each recorded network this script runs a breadth-first search from every vertex and checks that
  - the number of vertices within distance k of a constant word is the recorded constant_balls[k], for k = 0, ..., D;
  - no vertex has fewer vertices within distance k, for any k;
  - the sum of the distances from a vertex to all others is largest_total exactly for the constant words, and the largest sum among the
    words that are not constant is second_total.
S(d, D) below is that largest sum, so (d^D - 1) times the largest mean eccentricity.

For each recorded limit it encloses c(d) = sum over r >= 1 of (1 - q_r^2), where q_r is the probability that an infinite word of independent
uniform letters has for no i >= 0 the letter a at all places i, i + 1, ..., r + 2i - 1 (PROOF.md, Proposition 3). Only the recursion
q_r = sum over j < r of (1 - 1/d) d^(-j) q_(r+j+1) and the bounds 1 - d^(1-r)/(d-1) <= q_r <= 1 are used, with fractions. The recorded number must be
the largest multiple of 10^(-6) that is not above c(d).
Nothing is imported from this folder, and only whole numbers and fractions are used.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST_WORDS = 1100
MILLION = 10**6


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object, least: int) -> int:
    need(type(x) is int and x >= least, f"a whole number of at least {least} is needed, not {x!r}")
    return x


def table(x: object, keys: set[str]) -> dict[str, object]:
    need(type(x) is dict and set(x) == keys, f"an entry must have exactly the keys {sorted(keys)}")
    return x


def balls(d: int, D: int) -> list[list[int]]:
    """For each vertex, the numbers of vertices within distance 0, 1, ..., D."""
    n, high = d**D, d ** (D - 1)
    near = [sorted({x * d % n + b for b in range(d)} | {x // d + b * high for b in range(d)}) for x in range(n)]
    out = []
    for start in range(n):
        seen = bytearray(n)
        seen[start] = 1
        front, sizes = [start], [1]
        while front:
            after = []
            for x in front:
                for y in near[x]:
                    if not seen[y]:
                        seen[y] = 1
                        after.append(y)
            front = after
            if front:
                sizes.append(sizes[-1] + len(front))
        need(sizes[-1] == n and len(sizes) <= D + 1, "the network is not connected with diameter at most D")
        out.append(sizes + [n] * (D + 1 - len(sizes)))
    return out


def check_network(entry: object) -> tuple[int, int, int]:
    entry = table(entry, {"d", "D", "constant_balls", "largest_total", "second_total"})
    d, D = whole(entry["d"], 2), whole(entry["D"], 2)
    need(d <= MOST_WORDS and D <= 10 and d**D <= MOST_WORDS, f"at most {MOST_WORDS} words, please")
    recorded = entry["constant_balls"]
    need(type(recorded) is list and len(recorded) == D + 1, "constant_balls must list the sizes for k = 0, ..., D")
    for size in recorded:
        whole(size, 1)
    largest, second = whole(entry["largest_total"], 1), whole(entry["second_total"], 1)
    n = d**D
    constant = {a * ((n - 1) // (d - 1)) for a in range(d)}
    totals = []
    for x, sizes in enumerate(balls(d, D)):
        if x in constant:
            need(sizes == recorded, f"d = {d}, D = {D}: the balls around a constant word have sizes {sizes}")
        need(all(s >= t for s, t in zip(sizes, recorded, strict=True)), f"d = {d}, D = {D}: the word {x} has a smaller ball than a constant word")
        totals.append(sum(n - s for s in sizes))
    need(max(totals) == largest and {x for x in range(n) if totals[x] == largest} == constant, f"d = {d}, D = {D}: the largest sum is {max(totals)}")
    rest = max(totals[x] for x in range(n) if x not in constant)
    need(rest == second, f"d = {d}, D = {D}: the largest sum for the other words is {rest}")
    return d, D, largest


def enclosure(d: int) -> tuple[Fraction, Fraction]:
    """Lower and upper bound for c(d)."""
    top = next(r for r in range(1, 200) if d ** (r - 1) > 10**10)
    low = [Fraction(0)] + [1 - Fraction(1, d ** (r - 1) * (d - 1)) for r in range(1, 2 * top + 2)]
    high = [Fraction(1)] * (2 * top + 2)
    for r in range(top, 0, -1):
        for q in (low, high):
            q[r] = sum(Fraction(d - 1, d ** (j + 1)) * q[r + j + 1] for j in range(r))
    tail = Fraction(2, d ** (top - 1) * (d - 1) ** 2)  # at least the sum of 2 (1 - q_r) over r > top
    return sum(1 - high[r] ** 2 for r in range(1, top + 1)), sum(1 - low[r] ** 2 for r in range(1, top + 1)) + tail


def check_limit(entry: object) -> tuple[int, Fraction]:
    entry = table(entry, {"d", "lower"})
    d, pair = whole(entry["d"], 2), entry["lower"]
    need(d <= 100, "d is at most 100 here")
    need(type(pair) is list and len(pair) == 2, "lower must be [numerator, denominator]")
    value = Fraction(whole(pair[0], 1), whole(pair[1], 1))
    need([value.numerator, value.denominator] == pair, "the fraction must be in lowest terms")
    need(MILLION % value.denominator == 0, "a multiple of 1/1000000 is needed")
    low, high = enclosure(d)
    need(value <= low, f"c({d}) is not shown to be at least {value}")
    need(high < value + Fraction(1, MILLION), f"c({d}) is not shown to be less than {value} + 1/1000000")
    return d, value


def check(record: object) -> list[str]:
    record = table(record, {"networks", "limits"})
    need(type(record["networks"]) is list and type(record["limits"]) is list, "networks and limits must be lists")
    need(1 <= len(record["networks"]) <= 30 and len(record["limits"]) <= 30, "from 1 to 30 networks and at most 30 limits")
    sums = [check_network(entry) for entry in record["networks"]]
    limits = [check_limit(entry) for entry in record["limits"]]
    need(len({s[:2] for s in sums}) == len(sums) and len({v[0] for v in limits}) == len(limits), "an entry is given twice")
    return [f"S({d},{D}) = {largest}" for d, D, largest in sums] + [f"c({d}) >= {value}" for d, value in limits]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rows = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for row in rows:
        print(f"CLAIM: {row}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
