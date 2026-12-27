"""Test the numbered statements of PROOF.md on small cases, from the definitions. Not a proof.

    uv run python problems/ruin_time_least_variance/check_lemmas.py               # some seconds
    uv run python problems/ruin_time_least_variance/check_lemmas.py --self-test   # wrong variants must be noticed

States are played as lists of hands and then sorted; the maximum of H is taken over the whole box X(b), monotone or not.
"""

from __future__ import annotations

import sys
from collections.abc import Iterator
from fractions import Fraction
from functools import cache
from itertools import combinations, pairwise, product

Seq = tuple[int, ...]
BOXES = ((2, 12), (3, 15), (4, 8), (5, 7))  # players and the largest N; (7, 6, 1) with M = 4 is the first case with J empty


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


@cache
def states(players: int, total: int) -> list[Seq]:
    return [x for x in product(range(total, -1, -1), repeat=players) if sum(x) == total and list(x) == sorted(x, reverse=True)]


def cases() -> Iterator[tuple[int, int, Seq]]:
    for players, most in BOXES:
        for total in range(1, most + 1):
            for a in states(players, total):
                yield players, total, a


def heights(a: Seq) -> Seq:
    return tuple(sum(a[:k]) for k in range(len(a) + 1))


def pairs(a: Seq) -> list[tuple[int, int]]:
    return [(i, j) for i, j in combinations(range(len(a)), 2) if a[i] and a[j]]


def play(a: Seq, winner: int, loser: int) -> Seq:
    hands = list(a)
    hands[winner] += 1
    hands[loser] -= 1
    return tuple(sorted(hands, reverse=True))


def s(m: int, d: int) -> int:
    return (d >= m) + (d >= m + 1)


def value(m: int, steps: Seq) -> int:
    """The expression in C_M, for any integer steps with sum N"""
    n = sum(steps)
    return n * n - sum(p * p for p in steps) - 2 * m * sum(i * p for i, p in enumerate(steps))


def steps(x: Seq) -> Seq:
    return tuple(q - p for p, q in pairwise(x))


def bend(x: Seq, k: int) -> int:
    return 2 * x[k] - x[k - 1] - x[k + 1]


def box(b: Seq) -> list[Seq]:
    return [(0, *x, b[-1]) for x in product(*(range(low, b[-1] + 1) for low in b[1:-1]))]


@cache
def best(m: int, b: Seq) -> tuple[int, list[Seq]]:
    values = [(value(m, steps(x)), x) for x in box(b)]
    top = max(v for v, _ in values)
    return top, [x for v, x in values if v == top]


def shift(x: Seq, places: set[int], by: int) -> Seq:
    return tuple(v + by * (k in places) for k, v in enumerate(x))


def runs(places: set[int]) -> int:
    return sum(k - 1 not in places for k in places)


def formulas(change: str = "") -> None:
    """(2), (3), (4) and the expression for H, on all sequences of the boxes, monotone or not"""
    for players, total in ((2, 5), (3, 4), (4, 3), (5, 2)):
        everything = [(0, *x, total) for x in product(range(-1, total + 2), repeat=players - 1)]
        subsets = [set(c) for r in range(1, players) for c in combinations(range(1, players), r)]
        for m in (1, 2, 3):
            for x in everything:
                here = value(m, steps(x))
                h_x = total**2 - 2 * m * sum(total - v for v in x[1:-1]) - sum(p * p for p in steps(x))
                need(here == h_x, f"H, {x}")
                for places in subsets:
                    r = 1 if change == "one run" else runs(places)
                    line = 2 * m * len(places) - 2 * sum(bend(x, k) for k in places)
                    need(value(m, steps(shift(x, places, 1))) - here == line - 2 * r, f"(2), {x}, {places}")
                    need(value(m, steps(shift(x, places, -1))) - here == -line - 2 * r, f"(3), {x}, {places}")
                for h in product(range(3), repeat=players - 1):
                    h = (0, *h, 0)
                    right = 2 * sum(h[k] * (m - bend(x, k)) for k in range(1, players)) - sum(p * p for p in steps(h))
                    need(value(m, steps(tuple(p + q for p, q in zip(x, h)))) - here == right, f"(4), {x}, {h}")


def maximizers(change: str = "") -> None:
    """Lemma 1"""
    for players, total, a in cases():
        b = heights(a)
        for m in range(1, total + 2):
            top, where = best(m, b)
            for x in where:
                for k in range(1, players):
                    low = m if change == "bend at least M" else m - 1
                    need(bend(x, k) >= (low if x[k] < total else 0), f"Lemma 1 (i), M = {m}, {a}, {x}")
                    need(x[k] != b[k] or bend(x, k) <= bend(b, k), f"Lemma 1 (iii), M = {m}, {a}, {x}")
                need(min(steps(x)) >= 0, f"Lemma 1 (ii), {a}, {x}")
            above = [x for x in states(players, total) if all(p >= q for p, q in zip(heights(x), b))]
            need(top == max(value(m, x) for x in above), f"Lemma 1 (ii), M = {m}, {a}")
            need(all(best(m, heights(x))[0] <= top for x in above), f"Lemma 1 (iv), M = {m}, {a}")


def every_pair(change: str = "") -> None:
    """Section 3 and Lemma 2, with the sets of its proof (places are 1, ..., K here)"""
    seen = {name: 0 for name in ("no contact", "contact", "J empty", "contact at i", "contact at j", "plain")}
    for _, total, a in cases():
        b = heights(a)
        for i, j in pairs(a):
            d = a[i] - a[j]
            up, down = heights(play(a, i, j)), heights(play(a, j, i))
            first_i, last_j = a.index(a[i]) + 1, len(a) - a[::-1].index(a[j])
            last_i, first_j = len(a) - a[::-1].index(a[i]), a.index(a[j]) + 1
            wide, narrow = set(range(first_i, last_j)), set(range(last_i, first_j))
            need(up == shift(b, wide, 1), f"b^+, {a}")
            need(down == (up if d == 0 else b if d == 1 else shift(b, narrow, -1)), f"b^-, {a}")
            need(sum(bend(b, k) for k in wide) == d and all(b[k] < total for k in wide), f"I, {a}")
            for m in range(1, total + 1):
                top, where = best(m, b)
                extra = 2 * (d >= m + 1) if change == "s_M" else s(m, d)
                need(2 * top <= best(m, up)[0] + best(m, down)[0] + 2 * extra, f"Lemma 2, M = {m}, {a}, {a[i]} against {a[j]}")
                for x in where:
                    touch = {k for k in wide if x[k] == b[k]}
                    if d <= m:
                        seen["contact" if touch else "no contact"] += 1
                        new = shift(x, touch, 1)
                        need(new in box(up) and value(m, steps(new)) >= top - 2 * s(m, d), f"Lemma 2 (a), M = {m}, {a}, {x}")
                        continue
                    big = {k for k in wide if x[k] < total}
                    if not big:
                        seen["J empty"] += 1
                        need(x in box(up) and x in box(down), f"Lemma 2 (b), J empty, M = {m}, {a}, {x}")
                        continue
                    q = max(big) + 1
                    need(big == set(range(first_i, q)), f"J, M = {m}, {a}, {x}")
                    left = any(k in touch for k in range(first_i, last_i)) and change != "no care at i"
                    right = any(k in touch for k in range(first_j, last_j))
                    seen["contact at i"] += left
                    seen["contact at j"] += right
                    seen["plain"] += not left and not right
                    if left:
                        need(m == 1 and x[first_i - 1 : last_i + 1] == b[first_i - 1 : last_i + 1] and q > last_i, f"i, {a}, {x}")
                    if right:
                        need(m == 1 and x[first_j - 1 : last_j + 1] == b[first_j - 1 : last_j + 1] and q == last_j, f"j, {a}, {x}")
                    small = set(range(last_i if left else first_i, first_j if right else q))
                    need(bool(small) and small <= big, f"J', M = {m}, {a}, {x}")
                    one, two = shift(x, big, 1), shift(x, small, -1)
                    need(one in box(up) and two in box(down), f"Lemma 2 (b), the boxes, M = {m}, {a}, {x}")
                    change_h = value(m, steps(one)) + value(m, steps(two)) - 2 * top
                    need(change_h == 2 * m * (len(big) - len(small)) - 4, f"Lemma 2 (b), M = {m}, {a}, {x}")
    need(change != "" or all(seen.values()), f"a case without a test: {seen}")


def closest_pair(change: str = "") -> None:
    """Lemma 3 and the values in its proof"""
    seen = {name: 0 for name in ("rounding", "g > M", "g = M > 1", "g = M = 1")}
    for _, total, a in cases():
        if len(pairs(a)) == 0:
            continue
        b = heights(a)
        g = min(a[i] - a[j] for i, j in pairs(a))
        for i, j in pairs(a):
            if a[i] - a[j] != g and change != "any pair":
                continue
            up, down = heights(play(a, i, j)), heights(play(a, j, i))
            for m in range(1, total + 1):
                (top, _), (high, ys), (low, zs) = best(m, b), best(m, up), best(m, down)
                need(2 * top == high + low + 2 * s(m, a[i] - a[j]), f"Lemma 3, M = {m}, {a}, {a[i]} against {a[j]}")
                h_b = value(m, a)
                if 2 <= g < m:
                    seen["rounding"] += 1
                    y, y1 = ys[0], zs[0]
                    z, w = tuple((p + q + 1) // 2 for p, q in zip(y, y1)), tuple((p + q) // 2 for p, q in zip(y, y1))
                    need(z in box(b) and w in box(b), f"Lemma 3 (a), {a}")
                    need(all(abs(p - q) <= 1 for p, q in zip(steps(z), steps(w))), f"Lemma 3 (a), {a}")
                    need(high + low <= value(m, steps(z)) + value(m, steps(w)), f"Lemma 3 (a), {a}")
                if g >= m:
                    need(top == h_b and high == value(m, steps(up)) == h_b + 2 * m - 2 * g - 2, f"Lemma 3 (b), M = {m}, {a}")
                    if g > m:
                        seen["g > M"] += 1
                        need(low == value(m, steps(down)) == h_b - 2 * m + 2 * g - 2, f"Lemma 3 (b), M = {m}, {a}")
                    elif m > 1:
                        seen["g = M > 1"] += 1
                        need(low <= value(m, steps(down)) + 2 == h_b, f"Lemma 3 (b), M = {m}, {a}")
                    else:
                        seen["g = M = 1"] += 1
                        need(down == b, f"Lemma 3 (b), M = 1, {a}")
    need(change != "" or all(seen.values()), f"a case without a test: {seen}")


def solve(rows: list[list[Fraction]]) -> list[list[Fraction]]:
    """Gauss elimination; each row is one equation, followed by its right sides"""
    n = len(rows)
    for c in range(n):
        pivot = next(r for r in range(c, n) if rows[r][c])
        rows[c], rows[pivot] = rows[pivot], rows[c]
        rows[c] = [v / rows[c][c] for v in rows[c]]
        for r in range(n):
            if r != c and rows[r][c]:
                rows[r] = [v - rows[r][c] * w for v, w in zip(rows[r], rows[c])]
    return [row[n:] for row in rows]


def moments(choice: dict[Seq, tuple[int, int]], total: int) -> dict[Seq, tuple[Fraction, Fraction, list[Fraction]]]:
    """Mean and variance of T, and the mean of the sum of s_M(d) for M = 1, ..., N, for the strategy that plays choice[state]"""
    live = list(choice)
    place = {a: r for r, a in enumerate(live)}

    def system(right: dict[Seq, list[Fraction]]) -> list[list[Fraction]]:
        rows = []
        for a, (i, j) in choice.items():
            row = [Fraction(0)] * len(live)
            row[place[a]] += 1
            for y in (play(a, i, j), play(a, j, i)):
                if y in place:
                    row[place[y]] -= Fraction(1, 2)
            rows.append(row + right[a])
        return solve(rows)

    difference = {a: a[i] - a[j] for a, (i, j) in choice.items()}
    first = system({a: [Fraction(1), *(Fraction(s(m, difference[a])) for m in range(1, total + 1))] for a in live})
    mean = {a: first[place[a]][0] for a in live}
    # T = 1 + T', so the mean of T^2 is that of 1 + 2T' + T'^2
    ahead = {a: sum(mean.get(y, Fraction(0)) for y in (play(a, i, j), play(a, j, i))) / 2 for a, (i, j) in choice.items()}
    second = system({a: [1 + 2 * ahead[a]] for a in live})
    return {a: (mean[a], second[place[a]][0] - mean[a] ** 2, first[place[a]][1:]) for a in live}


def theorems(change: str = "") -> None:
    """(1), d^2 = sum M s_M(d), and Theorems 1 and 2 for every stationary strategy with N <= 6, by linear equations for T"""
    for d in range(60):
        need(d * d == sum(m * s(m, d) for m in range(1, d + 2)), f"d^2, d = {d}")
    count = 0
    for total in range(2, 7):
        live = [a for a in states(total, total) if len(pairs(a))]
        c = {a: [best_partition(m, a) for m in range(1, total + 1)] for a in live}
        # pairs with the same fortunes lead to the same states
        options = [list({(a[i], a[j]): (i, j) for i, j in pairs(a)}.values()) for a in live]
        for chosen in product(*options):
            count += 1
            choice = dict(zip(live, chosen))
            gap = {a: min(a[i] - a[j] for i, j in pairs(a)) for a in live}
            wanted = choice == {a: smallest(a) for a in live} if change == "two smallest" else all(a[i] - a[j] == gap[a] for a, (i, j) in choice.items())
            for a, (mean, variance, sums) in moments(choice, total).items():
                need(2 * mean == total**2 - sum(p * p for p in a), f"the mean, {a}")
                need(variance == sum(m * v for m, v in enumerate(sums, 1)), f"(1), {a}")
                need(all(v >= w for v, w in zip(sums, c[a])), f"Theorem 2, {a}")
                least = sum(m * w for m, w in enumerate(c[a], 1))
                need(variance >= least, f"Theorem 1, {a}")
                if wanted:
                    need(sums == c[a] and variance == least, f"the value for the strategy, {a}")
    need(count == 1 + 1 + 2 + 8 + 72, f"{count} strategies")
    for p in range(1, 12):  # the variance for two players, (5) in the source
        for q in range(1, p + 1):
            need(3 * sum(m * best_partition(m, (p, q)) for m in range(1, p + q)) == p * q * (p * p + q * q - 2), f"two players, {p}, {q}")


def smallest(a: Seq) -> tuple[int, int]:
    j = max(k for k, p in enumerate(a) if p)
    # the same representative as in the options of theorems()
    return {(a[x], a[y]): (x, y) for x, y in pairs(a)}[(a[j - 1], a[j])]


def best_partition(m: int, a: Seq) -> int:
    return max(value(m, x) for x in states(len(a), sum(a)) if all(p >= q for p, q in zip(heights(x), heights(a))))


SECTIONS = {
    "(2), (3), (4)": (formulas, ["one run"]),
    "Lemma 1": (maximizers, ["bend at least M"]),
    "Lemma 2": (every_pair, ["s_M", "no care at i"]),
    "Lemma 3": (closest_pair, ["any pair"]),
    "(1) and the theorems": (theorems, ["two smallest"]),
}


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
