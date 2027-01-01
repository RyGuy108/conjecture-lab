"""Independently re-check the two largest fortunes and the law of the time to ruin for the first 100 rounds, from the rules of the game.

Run from the repo root:
    uv run python problems/ruin_time_least_variance/verify_top_pair.py            # top_pair.json
    uv run python problems/ruin_time_least_variance/verify_top_pair.py PATH       # another record, e.g. a control

Several players hold whole-number fortunes. In each round two players with positive fortunes are chosen, a fair coin is flipped, and the loser
gives one unit to the winner. T is the number of rounds until one player has everything. For every state with `total` units the record gives
a list of whole numbers g_1, g_2, ... The script checks, for every t from 0 to 100, without any formula from PROOF_TOP_PAIR.md but the last:

  1. Let F_t be the smallest mean of min(T, t) over all strategies. F_0 = 0, F_t = 0 if the game is over, and otherwise F_(t+1) is one more
     than the smallest mean of F_t after a round, over the pairs that may play. (By induction on t: whatever the past was, the mean of
     min(T, t) for the rest of the game is at least F_t of the state that is reached.) Every pair that holds the two largest fortunes attains
     this smallest mean. So always playing such a pair, whichever it is, attains F_t for all t at once.
  2. P(T > t) = F_(t+1) - F_t under that rule. It is the chance that a sum of independent times is larger than t, one time for each g in the
     list: the first time at which a walk with steps +2 and -2, started at g, is at g + 2 or at -(g + 2).

A record may hold some totals only; then there is no line CLAIM. top_pair.json itself is refused unless it has every total from 1 to 16.

All numbers are integers; means and chances for t rounds are multiplied by 2^t. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from functools import cache
from pathlib import Path

RECORDED = Path(__file__).with_name("top_pair.json")
MOST = 16
ROUNDS = 100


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


def after(state: tuple[int, ...], winner: int, loser: int) -> tuple[int, ...]:
    hands = list(state)
    hands[winner] += 1
    hands[loser] -= 1
    return tuple(sorted((x for x in hands if x), reverse=True))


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


@cache
def hitting_time(g: int) -> tuple[int, ...]:
    """2^t times the chance that the walk from g is for the first time at g + 2 or -(g + 2) after t steps, t = 0, ..., ROUNDS"""
    paths = {g: 1}
    out = [0]
    for _ in range(ROUNDS):
        now: dict[int, int] = {}
        hit = 0
        for place, count in paths.items():
            for new in (place + 2, place - 2):
                if abs(new) == g + 2:
                    hit += count
                else:
                    now[new] = now.get(new, 0) + count
        out.append(hit)
        paths = now
    return tuple(out)


@cache
def law_of_sum(times: tuple[int, ...]) -> tuple[int, ...]:
    if not times:
        return (1,) + (0,) * ROUNDS
    first, rest = hitting_time(times[-1]), law_of_sum(times[:-1])
    return tuple(sum(first[s] * rest[t - s] for s in range(t + 1) if first[s]) for t in range(ROUNDS + 1))


def check_total(total: int, lists: dict[tuple[int, ...], tuple[int, ...]]) -> None:
    need(set(lists) == all_states(total), f"total {total}: not exactly the states with {total} units")
    rounds = {}
    for state in lists:
        pairs = [(i, j) for j in range(len(state)) for i in range(j)]
        # a state is sorted, so the pair holds the two largest fortunes if its fortunes are state[0] and state[1]
        rounds[state] = [((state[i], state[j]) == state[:2], after(state, i, j), after(state, j, i)) for i, j in pairs]
    laws = {state: law_of_sum(times) for state, times in lists.items()}
    best = dict.fromkeys(lists, 0)  # 2^t F_t
    over = dict.fromkeys(lists, 0)  # 2^t P(sum of the times <= t)
    for t in range(ROUNDS + 1):
        new = {}
        for state in lists:
            over[state] = 2 * over[state] + laws[state][t]
            if len(state) == 1:
                need(over[state] == 2**t, f"{state}: the game is over, so the list must be empty")
                new[state] = 0
                continue
            values = [(largest, best[one] + best[two]) for largest, one, two in rounds[state]]
            low = min(v for _, v in values)
            need(all(v == low for largest, v in values if largest), f"{state}: the two largest do not attain the smallest mean of min(T, {t + 1})")
            new[state] = 2 ** (t + 1) + low
            need(new[state] - 2 * best[state] == 2 * (2**t - over[state]), f"{state}: the list gives another chance of T > {t}")
        best = new


def check(record: object) -> list[tuple[int, int]]:
    need(type(record) is list and len(record) > 0, "the record must be a list that is not empty")
    out: list[tuple[int, int]] = []
    for entry in record:
        need(type(entry) is dict and set(entry) == {"total", "differences"}, "wrong keys")
        total, rows = entry["total"], entry["differences"]
        need(whole(total) and 1 <= total <= MOST, f"total must be an integer from 1 to {MOST}")
        need(total not in [t for t, _ in out], f"total {total} is given twice")
        need(type(rows) is list, "differences must be a list")
        lists: dict[tuple[int, ...], tuple[int, ...]] = {}
        for row in rows:
            need(type(row) is list and len(row) == 2 and type(row[0]) is list and type(row[1]) is list, "a row must be [fortunes, differences]")
            need(all(whole(x) and x > 0 for x in row[0]), f"{row[0]}: positive integers are expected")
            need(len(row[1]) <= MOST**2 and all(whole(x) and 0 <= x <= MOST for x in row[1]), f"{row[0]}: integers from 0 to {MOST} are expected")
            need(tuple(row[0]) not in lists, f"{row[0]} is given twice")
            lists[tuple(row[0])] = tuple(sorted(row[1]))
        check_total(total, lists)
        out.append((total, len(lists)))
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rows = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
        need(path.resolve() != RECORDED.resolve() or len(rows) == MOST, f"not every total from 1 to {MOST} is there")
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for total, count in rows:
        print(f"ok: {total} units, {count} states")
    most = max(total for total, _ in rows)
    if len(rows) == most:  # the totals are different and lie from 1 to most, so all of them are there
        print(
            f"CLAIM: for all {sum(count for _, count in rows)} states with at most {most} units and all t from 0 to {ROUNDS + 1}, always playing the two "
            f"largest fortunes gives the smallest mean of min(T, t) over all strategies, and P(T <= t) is then, for t up to {ROUNDS}, that of the sum "
            f"of independent hitting times whose list is in {path.name}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
