"""Reviewer's check of Theorems 1 and 2 of problems/ruin_time_least_variance/PROOF_CONVEX.md, from the rules of the game.

Run from the repo root:
    uv run python docs/review-d/ruin_time_least_variance_fable_convex_own.py

Nothing is imported from the problem folder and no file is read. All numbers are whole numbers or fractions.
A state is the sorted list of the positive fortunes. The program tests, for all states with at most N_MOST units:

  - the list g_1, ..., g_L of Theorem 2 does not depend on which closest pair is taken, and sum (g_i + 1) = (N^2 - sum x_i^2)/2;
  - with theta given by a rational w = e^theta, the product of cosh(g theta)/cosh((g + 2) theta) satisfies the equation of one round
    for every closest pair, exactly, and for every other pair the round can only make the mean of z^T larger;
  - the law of T, by going through the rounds under three different rules for ties, is the law of the sum of the hitting times;
  - the largest mean of min(T, t) over all strategies is attained by every closest pair, for all t up to T_MOST;
  - wrong variants: the two largest fortunes, the pair with the largest difference, and the product with g + 1 in place of g + 2.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from functools import cache

N_MOST = 11
T_MOST = 70
CHECKS = 0
FAILURES = 0


def report(what: str, good: bool) -> None:
    global CHECKS, FAILURES
    CHECKS += 1
    FAILURES += not good
    print(("ok   " if good else "FAIL ") + what)


def partitions(n: int, largest: int | None = None) -> list[tuple[int, ...]]:
    largest = n if largest is None else largest
    if n == 0:
        return [()]
    return [(k,) + rest for k in range(min(n, largest), 0, -1) for rest in partitions(n - k, k)]


def move(state: tuple[int, ...], winner: int, loser: int) -> tuple[int, ...]:
    hands = list(state)
    hands[winner] += 1
    hands[loser] -= 1
    return tuple(sorted((h for h in hands if h > 0), reverse=True))


def pairs(state: tuple[int, ...]) -> list[tuple[int, int]]:
    return [(i, j) for i in range(len(state)) for j in range(i + 1, len(state))]  # state[i] >= state[j]


def closest(state: tuple[int, ...]) -> list[tuple[int, int]]:
    least = min(state[i] - state[j] for i, j in pairs(state))
    return [(i, j) for i, j in pairs(state) if state[i] - state[j] == least]


@cache
def lists(state: tuple[int, ...]) -> frozenset[tuple[int, ...]]:
    """Every sorted list of differences that some choice of closest pairs gives, the richer player winning every round."""
    if len(state) == 1:
        return frozenset({()})
    out = set()
    for i, j in closest(state):
        for rest in lists(move(state, i, j)):
            out.add(tuple(sorted((state[i] - state[j],) + rest)))
    return frozenset(out)


STATES = [s for n in range(1, N_MOST + 1) for s in partitions(n)]


def the_list(state: tuple[int, ...]) -> tuple[int, ...]:
    return next(iter(lists(state)))


def check_lists() -> None:
    report(f"Theorem 2: the list of differences is the same for every choice of closest pairs, {len(STATES)} states with at most {N_MOST} units", all(len(lists(s)) == 1 for s in STATES))
    good = all(2 * sum(g + 1 for g in the_list(s)) == sum(s) ** 2 - sum(x * x for x in s) for s in STATES)
    report("the mean of the sum of the hitting times, sum of g + 1, is (N^2 - sum x_i^2)/2", good)


def check_product() -> None:
    for w in (Fraction(2), Fraction(3, 2), Fraction(9, 8)):

        def C(k: int, w: Fraction = w) -> Fraction:
            return (w**k + w**-k) / 2

        z = 1 / C(2)

        def product(state: tuple[int, ...], shift: int = 2, C=C) -> Fraction:
            out = Fraction(1)
            for g in the_list(state):
                out *= C(g) / C(g + shift)
            return out

        equal = larger = True
        strict = 0
        wrong = 0
        for s in STATES:
            if len(s) == 1:
                continue
            near = set(closest(s))
            for i, j in pairs(s):
                after = z / 2 * (product(move(s, i, j)) + product(move(s, j, i)))
                if (i, j) in near:
                    equal &= after == product(s)
                    wrong += z / 2 * (product(move(s, i, j), 1) + product(move(s, j, i), 1)) != product(s, 1)
                else:
                    larger &= after >= product(s)
                    strict += after > product(s)
        report(f"Theorem 2 with e^theta = {w}: the product satisfies the equation of one round for every closest pair, exactly", equal)
        report(f"Theorem 1 with e^theta = {w}: a round of another pair never makes the mean of z^T smaller ({strict} cases strictly larger)", larger and strict > 0)
        report(f"  wrong variant with e^theta = {w}: the product with g + 1 in place of g + 2 fails the equation ({wrong} cases)", wrong > 0)
        # (1), (2), (3) of section 1
        r = lambda h, C=C: C(h) / C(h + 2)  # noqa: E731
        S = lambda k, w=w: (w**k - w**-k) / 2  # noqa: E731
        good = all(2 * C(2) == 1 / r(h) + r(h - 2) and r(h - 1) - r(h) == S(1) * S(2) / (C(h + 1) * C(h + 2)) and r(h) - r(h + 1) == r(h + 1) * (r(h - 1) - r(h)) for h in range(-6, 14))
        report(f"section 1 with e^theta = {w}: (1), (2), (3) for h from -6 to 13, and r_(-1) = 1, r_0 = z, r_(-2) = 1/z", good and r(-1) == 1 and r(0) == z and r(-2) == 1 / z)


@cache
def hitting(g: int) -> tuple[int, ...]:
    """2^t P(tau_g = t) for t = 0, ..., T_MOST: the walk with steps +2 and -2 from g, stopped at g + 2 or -(g + 2)."""
    alive = {g: 1}
    out = [0]
    for _ in range(T_MOST):
        new: dict[int, int] = {}
        done = 0
        for place, count in alive.items():
            for to in (place + 2, place - 2):
                if to in (g + 2, -(g + 2)):
                    done += count
                else:
                    new[to] = new.get(to, 0) + count
        out.append(done)
        alive = new
    return tuple(out)


def law_of_list(gs: tuple[int, ...]) -> list[int]:
    law = [1] + [0] * T_MOST
    for g in gs:
        h = hitting(g)
        law = [sum(law[s] * h[t - s] for s in range(t + 1)) for t in range(T_MOST + 1)]
    return law


def law_by_rounds(start: tuple[int, ...], rule: int) -> list[int]:
    """2^t P(T = t) when a closest pair plays: the first, the last, or the one in the middle of the list of closest pairs."""
    now = {start: 1}
    out = []
    for _ in range(T_MOST + 1):
        out.append(now.pop(tuple([sum(start)]), 0))
        new: dict[tuple[int, ...], int] = {}
        for s, count in now.items():
            near = closest(s)
            i, j = near[(0, -1, len(near) // 2)[rule]]
            for to in (move(s, i, j), move(s, j, i)):
                new[to] = new.get(to, 0) + count
        now = new
    return out


def check_law() -> None:
    few = [s for s in STATES if sum(s) <= 9]
    good = True
    for s in few:
        want = law_of_list(the_list(s))
        for rule in range(3):
            got = law_by_rounds(s, rule)  # number of sequences of t flips that end at t, which is 2^t P(T = t)
            good &= got == want
    report(f"Theorem 2: the law of T up to t = {T_MOST}, by going through the rounds under three rules for ties, is that of the sum of the hitting times ({len(few)} states)", good)
    s = (3, 2, 1)
    wrong = law_of_list((1, 1, 1, 4))
    report("  wrong variant: for (3, 2, 1) the list 1, 1, 1, 4, with the same mean, gives another law", law_by_rounds(s, 0) != wrong and law_of_list(the_list(s)) != wrong)


def check_largest_mean() -> None:
    best = {s: 0 for s in STATES}  # 2^t F_t
    good = True
    two_largest_bad = farthest_bad = 0
    for t in range(T_MOST):
        new = {}
        for s in STATES:
            if len(s) == 1:
                new[s] = 0
                continue
            value = {(i, j): best[move(s, i, j)] + best[move(s, j, i)] for i, j in pairs(s)}
            top = max(value.values())
            good &= all(value[p] == top for p in closest(s))
            two_largest_bad += value[(0, 1)] < top
            far = max(pairs(s), key=lambda p: s[p[0]] - s[p[1]])
            farthest_bad += value[far] < top
            new[s] = 2 ** (t + 1) + top
        best = new
    report(f"Theorem 1: every closest pair attains the largest mean of min(T, t) over all strategies, t up to {T_MOST}, {len(STATES)} states", good)
    report(f"  wrong variants: the two largest fortunes fall short in {two_largest_bad} cases, the pair with the largest difference in {farthest_bad}", two_largest_bad > 0 and farthest_bad > 0)


def main() -> int:
    check_lists()
    check_product()
    check_law()
    check_largest_mean()
    print(f"checks: {CHECKS}, failures: {FAILURES}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
