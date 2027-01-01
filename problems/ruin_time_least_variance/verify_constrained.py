"""Independently re-check the constrained game on small cases: least variances, and when a list of numbers can be split into equal sums.

Run from the repo root:
    uv run python problems/ruin_time_least_variance/verify_constrained.py            # constrained.json
    uv run python problems/ruin_time_least_variance/verify_constrained.py PATH       # another record, e.g. a control

Players hold whole-number fortunes. A chosen pair plays fair rounds for one unit until one of the two has nothing (a duel); then the next pair is
chosen. T is the number of rounds until one player has everything.

"least": for each start the least variance of T over all strategies. The script uses the following, and no formula from PROOF_CONSTRAINED.md.
  1. A duel of a against b has the mean ab and a variance U(a, b) that is 0 if a or b is 0 and is otherwise (a - b)^2 more than the mean of
     U(a + 1, b - 1) and U(a - 1, b + 1), because the mean of the time that is left is ab - 1 + (a - b) or ab - 1 - (a - b) after one round.
     This determines U. The script finds U(a, b) from these equations by exact elimination along the line a + b = n.
  2. After a duel of a and b the fortunes are a + b and those of the others, whoever won and however long it took. The mean of the time
     that is left is then a fixed number for every strategy. So the variance of T is that of the duel plus the mean of the variance of
     the rest, and the least variance is the least value of U(a, b) + (least variance after the duel) over the pairs that can play.

"splits": lists of positive integers with the sum mB that can be split into m sets of sum B. Let H = 10 (mB)^4. The script finds, for every list with
this sum, the least sum of ab(a - b)^2 over the duels (a, b) of a constrained game that starts from the list and m players with the fortune H, by
going from fewer players to more. It checks that this least sum is at most mHB(H - B)^2 + mB^4/4 exactly for the lists in the record, and that
exactly these lists can be split, by listing all sums of parts.

All numbers are integers. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("constrained.json")
MOST = 20
SPLITS = [(2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (2, 8), (4, 1), (4, 2), (4, 3), (4, 4), (8, 1)]
State = tuple[int, ...]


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


def duels(n: int) -> list[Fraction]:
    """U(a, n - a) for a = 0, ..., n: U(a) = (a - b)^2 + (U(a + 1) + U(a - 1))/2, with U(0) = U(n) = 0"""
    # U(a) = slope * a + bend(a), where bend(0) = bend(1) = 0 and bend(a + 1) = 2 bend(a) - bend(a - 1) - 2 (2a - n)^2
    bend = [Fraction(0), Fraction(0)]
    for a in range(1, n):
        bend.append(2 * bend[a] - bend[a - 1] - 2 * (2 * a - n) ** 2)
    slope = bend[n] * Fraction(-1, n)
    return [slope * a + bend[a] for a in range(n + 1)]


def joined(state: State, i: int, j: int) -> State:
    return tuple(sorted([state[i] + state[j], *(v for k, v in enumerate(state) if k not in (i, j))], reverse=True))


def levels(start: State) -> list[set[State]]:
    """Every list of fortunes that duels can lead to from the start, by the number of duels"""
    out = [{start}]
    for _ in start[1:]:
        out.append({joined(x, i, j) for x in out[-1] for j in range(len(x)) for i in range(j)})
    return out


def check_least(entry: object) -> tuple[int, int]:
    need(type(entry) is dict and set(entry) == {"total", "values"}, "wrong keys")
    total, rows = entry["total"], entry["values"]
    need(whole(total) and 1 <= total <= MOST, f"total must be an integer from 1 to {MOST}")
    need(type(rows) is list, "values must be a list")
    least: dict[State, int] = {}
    for row in rows:
        need(type(row) is list and len(row) == 2 and type(row[0]) is list, "a row must be [fortunes, variance]")
        need(whole(row[1]) and all(whole(x) and x > 0 for x in row[0]), f"{row}: positive integers and an integer are expected")
        need(tuple(row[0]) not in least, f"{row[0]} is given twice")
        least[tuple(row[0])] = row[1]
    duel = {n: duels(n) for n in range(2, total + 1)}
    need(set(least) == set().union(*levels((1,) * total)), f"total {total}: not exactly the states with {total} units")
    for state, value in least.items():
        if len(state) == 1:
            need(value == 0, f"{state}: the game is over, so the variance is 0")
            continue
        options = [duel[state[i] + state[j]][state[i]] + least[joined(state, i, j)] for j in range(len(state)) for i in range(j)]
        need(value == min(options), f"{state}: the least variance is {min(options)}, not {value}")
    return total, len(least)


def sums_of_parts(numbers: State, sets: int) -> set[State]:
    """All lists of sums when the numbers are put into this many sets"""
    found = {(0,) * sets}
    for number in numbers:
        found = {tuple(sorted(v + number * (k == here) for k, v in enumerate(x))) for x in found for here in range(sets)}
    return found


def check_split(entry: object) -> tuple[int, int, int, int]:
    need(type(entry) is dict and set(entry) == {"sets", "sum", "lists"}, "wrong keys")
    m, b, rows = entry["sets"], entry["sum"], entry["lists"]
    need(whole(m) and whole(b) and (m, b) in SPLITS, f"sets and sum must be one of {SPLITS}")
    need(type(rows) is list and all(type(row) is list and all(whole(x) and x > 0 for x in row) for row in rows), "lists of positive integers are expected")
    wanted = [tuple(row) for row in rows]
    need(len(set(wanted)) == len(wanted), "a list is given twice")
    total = m * b
    big = 10 * total**4
    limit = 4 * m * big * b * (big - b) ** 2 + m * b**4  # four times the bound
    cost: dict[State, int] = {}
    steps = levels((big,) * m + (1,) * total)
    for level in reversed(steps):
        for x in level:
            pairs = [(i, j) for j in range(len(x)) for i in range(j)]
            cost[x] = min((x[i] * x[j] * (x[i] - x[j]) ** 2 + cost[joined(x, i, j)] for i, j in pairs), default=0)
    lists = [x[m:] for level in steps for x in level if x[:m] == (big,) * m]
    need(set(wanted) <= set(lists), f"m = {m}, B = {b}: a list that is not sorted or has another sum")
    for numbers in lists:
        cheap = 4 * cost[(big,) * m + numbers] <= limit
        need(cheap == ((b,) * m in sums_of_parts(numbers, m)), f"m = {m}, B = {b}, {numbers}: the bound and the split do not agree")
        need(cheap == (numbers in wanted), f"m = {m}, B = {b}, {numbers}: the record has the wrong answer")
    return m, b, len(wanted), len(lists)


def check(record: object) -> tuple[list[tuple[int, int]], list[tuple[int, int, int, int]]]:
    need(type(record) is dict and set(record) == {"least", "splits"}, "wrong keys")
    need(type(record["least"]) is list and type(record["splits"]) is list and bool(record["least"] or record["splits"]), "two lists, not both empty")
    least = [check_least(entry) for entry in record["least"]]
    need(len({total for total, _ in least}) == len(least), "a total is given twice")
    splits = [check_split(entry) for entry in record["splits"]]
    need(len({(m, b) for m, b, _, _ in splits}) == len(splits), "a pair of sets and sum is given twice")
    return least, splits


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        least, splits = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
        need(path.resolve() != RECORDED.resolve() or (len(least) == MOST and len(splits) == len(SPLITS)), "the record is not complete")
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for total, count in least:
        print(f"ok: {total} units, {count} states")
    for m, b, yes, every in splits:
        print(f"ok: {m} sets of sum {b}, {yes} of {every} lists can be split")
    if len(least) == MOST:  # the totals are different and lie from 1 to MOST, so all of them are there
        print(
            f"CLAIM: in the constrained game, where a chosen pair plays on until one of the two is ruined, the least variance of T over all strategies is "
            f"the number in constrained.json, for all {sum(count for _, count in least)} states with at most {MOST} units"
        )
    if len(splits) == len(SPLITS):
        print(
            f"CLAIM: for (m, B) = {', '.join(str(x) for x in SPLITS)} and each of the {sum(x[3] for x in splits)} lists of positive integers with the sum mB: "
            f"the least sum of ab(a - b)^2 over the duels of a constrained game that starts from the list and m fortunes H = 10 (mB)^4 is at most "
            f"mHB(H - B)^2 + mB^4/4 exactly if the list can be split into m sets of sum B"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
