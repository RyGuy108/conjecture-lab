"""Independently re-check the least variance of the time to ruin, from the rules of the game.

Run from the repo root:
    uv run python problems/ruin_time_least_variance/verify.py            # result.json
    uv run python problems/ruin_time_least_variance/verify.py PATH       # another record, e.g. a control

Several players hold whole-number fortunes. In each round two players with positive fortunes are chosen, a fair coin is flipped, and the loser
gives one unit to the winner. T is the number of rounds until one player has everything. The record gives a number V for every state with
`total` units. This script shows that V is the least variance of T over all strategies, and that every strategy that always plays a pair
with the least difference attains it, without any formula from PROOF.md:

  1. E = sum of a_i a_j over the pairs i < j is 0 at the end and is one more than its mean after a round, for every pair that may play.
     So E is the mean of T for every strategy.
  2. Let S = V + E^2. If the next state has mean E' and second moment S', then the second moment is the mean of 1 + 2E' + S'. The script checks
     that S is 0 at the end, is at most the mean of 1 + 2E' + S' for every pair that may play, and is equal to it for every closest pair.
     So S is the least second moment of T: whatever the strategy, S(state at time t) + 2t E(state) + t^2 grows in the mean up to T, and T has
     moments of all orders, because from every state the game ends within N^2 rounds with a chance that is bounded away from 0.

All numbers are integers; means are doubled. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST = 20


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


def all_states(total: int) -> set[tuple[int, ...]]:
    """Every state with `total` units, reached from the one where each player has one unit by letting one unit change hands."""
    found = {(1,) * total}
    todo = list(found)
    while todo:
        state = todo.pop()
        for i in range(len(state)):
            for j in range(len(state)):
                if i != j:
                    new = after(state, i, j)
                    if new not in found:
                        found.add(new)
                        todo.append(new)
    return found


def after(state: tuple[int, ...], winner: int, loser: int) -> tuple[int, ...]:
    hands = list(state)
    hands[winner] += 1
    hands[loser] -= 1
    return tuple(sorted((x for x in hands if x), reverse=True))


def mean(state: tuple[int, ...]) -> int:
    return sum(state[i] * state[j] for j in range(len(state)) for i in range(j))


def check_total(total: int, least: dict[tuple[int, ...], int]) -> None:
    need(set(least) == all_states(total), f"total {total}: not exactly the states with {total} units")
    second = {state: value + mean(state) ** 2 for state, value in least.items()}
    for state in least:
        if len(state) == 1:
            need(mean(state) == 0 and second[state] == 0, f"{state}: the game is over, so the variance is 0")
            continue
        pairs = [(i, j) for j in range(len(state)) for i in range(j)]
        closest = min(abs(state[i] - state[j]) for i, j in pairs)
        for i, j in pairs:
            one, two = after(state, i, j), after(state, j, i)
            need(2 * mean(state) == 2 + mean(one) + mean(two), f"{state}: the mean is wrong")
            doubled = 2 + 2 * (mean(one) + mean(two)) + second[one] + second[two]
            need(2 * second[state] <= doubled, f"{state}: playing {state[i]} against {state[j]} gives a smaller variance")
            if abs(state[i] - state[j]) == closest:
                need(2 * second[state] == doubled, f"{state}: the closest pair {state[i]}, {state[j]} does not attain the value")


def check(record: object) -> list[tuple[int, int]]:
    need(type(record) is list and len(record) > 0, "the record must be a list that is not empty")
    out: list[tuple[int, int]] = []
    for entry in record:
        need(type(entry) is dict and set(entry) == {"total", "least"}, "wrong keys")
        total, rows = entry["total"], entry["least"]
        need(whole(total) and 1 <= total <= MOST, f"total must be an integer from 1 to {MOST}")
        need(total not in [t for t, _ in out], f"total {total} is given twice")
        need(type(rows) is list, "least must be a list")
        least: dict[tuple[int, ...], int] = {}
        for row in rows:
            need(type(row) is list and len(row) == 2 and type(row[0]) is list, "a row must be [fortunes, variance]")
            need(whole(row[1]) and all(whole(x) and x > 0 for x in row[0]), f"{row}: positive integers and an integer are expected")
            need(tuple(row[0]) not in least, f"{row[0]} is given twice")
            least[tuple(row[0])] = row[1]
        check_total(total, least)
        out.append((total, len(least)))
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rows = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for total, count in rows:
        print(f"ok: {total} units, {count} states")
    most = max(total for total, _ in rows)
    if len(rows) == most:  # the totals are different and lie from 1 to most, so all of them are there
        print(
            f"CLAIM: for all {sum(count for _, count in rows)} states with at most {most} units, the least variance of T over all strategies "
            f"is the number in result.json, and always playing a closest pair attains it"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
