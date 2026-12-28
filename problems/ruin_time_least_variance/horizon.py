"""Do the closest pair and the two largest fortunes maximize and minimize the mean of min(T, t) for every t?

    uv run python problems/ruin_time_least_variance/horizon.py            # some seconds
    uv run python problems/ruin_time_least_variance/horizon.py --small    # a second

For the closest pair PROOF_CONVEX.md has a proof. For the two largest fortunes this is an observation without a proof. The script goes back from
the horizon over all states: U_t(state) = 1 + the largest mean of U_(t-1) over the pairs that may play, in integers scaled by 2^t, and the
same with the least mean. No claim of this folder rests on it.
"""

from __future__ import annotations

import sys
from itertools import combinations, product

RANGES = ((3, 30, 200), (4, 20, 120), (5, 16, 80), (6, 13, 60))  # players, largest N, largest t
SMALL = ((3, 8, 20), (4, 7, 15))


def play(a: tuple[int, ...], winner: int, loser: int) -> tuple[int, ...]:
    hands = list(a)
    hands[winner] += 1
    hands[loser] -= 1
    return tuple(sorted(hands, reverse=True))


def failures(players: int, total: int, last: int) -> tuple[int, int]:
    states = [a for a in product(range(total, -1, -1), repeat=players) if sum(a) == total and list(a) == sorted(a, reverse=True)]
    moves = {a: {(a[i], a[j]): (play(a, i, j), play(a, j, i)) for i, j in combinations(range(players), 2) if a[j]} for a in states}
    most, least = dict.fromkeys(states, 0), dict.fromkeys(states, 0)
    bad_closest = bad_largest = 0
    for t in range(1, last + 1):
        new_most, new_least = {}, {}
        for a in states:
            if not moves[a]:
                new_most[a] = new_least[a] = 0
                continue
            high = {pair: most[x] + most[y] for pair, (x, y) in moves[a].items()}
            low = {pair: least[x] + least[y] for pair, (x, y) in moves[a].items()}
            gap = min(p - q for p, q in high)
            bad_closest += any(v != max(high.values()) for (p, q), v in high.items() if p - q == gap)
            bad_largest += low[a[0], a[1]] != min(low.values())
            new_most[a], new_least[a] = 2**t + max(high.values()), 2**t + min(low.values())
        most, least = new_most, new_least
    return bad_closest, bad_largest


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    code = 0
    for players, most, last in SMALL if args == ["--small"] else RANGES:
        found = [failures(players, total, last) for total in range(2, most + 1)]
        closest, largest = sum(x for x, _ in found), sum(y for _, y in found)
        print(f"{players} players, N <= {most}, t <= {last}: closest pair fails {closest} times, two largest {largest} times", flush=True)
        code |= bool(closest or largest)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
