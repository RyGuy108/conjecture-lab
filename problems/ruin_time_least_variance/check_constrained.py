"""Test the numbered statements of PROOF_CONSTRAINED.md on small cases, from the definitions. Not a proof. Exact arithmetic.

    uv run python problems/ruin_time_least_variance/check_constrained.py               # some seconds
    uv run python problems/ruin_time_least_variance/check_constrained.py --self-test   # wrong variants must be noticed
"""

from __future__ import annotations

import random
import sys
from collections import Counter
from collections.abc import Callable
from fractions import Fraction
from itertools import combinations

State = tuple[int, ...]


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: object) -> None:
    if not ok:
        raise Wrong(str(where))


def cost(a: int, b: int) -> int:
    return a * b * (a - b) ** 2


def variance(a: int, b: int) -> Fraction:
    return Fraction(a * b * (a * a + b * b - 2), 3)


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


def moments(start: object, moves: Callable[[object], list[tuple[Fraction, object]]]) -> tuple[Fraction, Fraction]:
    """Mean and variance of the number of steps of a Markov chain up to the end; moves(state) is empty at the end"""
    found, todo = {start: 0}, [start]
    ahead = {}
    while todo:
        here = todo.pop()
        ahead[here] = moves(here)
        for _, new in ahead[here]:
            if new not in found:
                found[new] = len(found)
                todo.append(new)
    live = [x for x in found if ahead[x]]
    place = {x: k for k, x in enumerate(live)}

    def system(right: dict[object, Fraction]) -> dict[object, Fraction]:
        rows = []
        for x in live:
            row = [Fraction(0)] * len(live)
            row[place[x]] += 1
            for chance, new in ahead[x]:
                if new in place:
                    row[place[new]] -= chance
            rows.append([*row, right[x]])
        answer = solve(rows)
        return {x: answer[place[x]][0] for x in live}

    mean = system({x: Fraction(1) for x in live})
    second = system({x: 1 + 2 * sum(chance * mean.get(new, Fraction(0)) for chance, new in ahead[x]) for x in live})
    return (mean[start], second[start] - mean[start] ** 2) if live else (Fraction(0), Fraction(0))


def trees(x: State) -> dict[State, set[Fraction]]:
    """All values of the sum of the variances of the duels over the merging trees"""
    if len(x) == 1:
        return {Fraction(0)}
    out = set()
    for i, j in combinations(range(len(x)), 2):
        rest = tuple(sorted([x[i] + x[j], *(v for k, v in enumerate(x) if k not in (i, j))]))
        out |= {variance(x[i], x[j]) + v for v in trees(rest)}
    return out


# ---- sections ------------------------------------------------------------------------------------------------------------------------------


def one_duel(change: str = "") -> None:
    """(1), from the walk of one duel"""
    half = Fraction(1, 2)
    for n in range(2, 13):
        for a in range(1, n):
            mean, var = moments(a, lambda x, n=n: [(half, x + 1), (half, x - 1)] if 0 < x < n else [])
            need(mean == a * (n - a), f"(1), the mean, {a}, {n - a}")
            want = variance(a, n - a) + (Fraction(1, 3) if change == "the constant in U" else 0)
            need(var == want, f"(1), the variance, {a}, {n - a}")


def whole_game(change: str = "") -> None:
    """Lemma 1: the game round by round, with random strategies that may look at the winner and at the parity of the length of the last duel"""
    rng = random.Random(3)
    half = Fraction(1, 2)
    for start in ((1, 2, 2), (1, 1, 1, 2), (3, 1, 2), (1, 1, 2, 2), (4, 1, 1), (1, 1, 1, 1, 1)):
        values = trees(tuple(sorted(start)))
        reached = set()
        for _ in range(6):
            choice: dict[object, tuple[int, int]] = {}

            # state: fortunes by player, the pair that plays (or None), and the parity of the number of rounds of this duel
            def moves(state: object) -> list[tuple[Fraction, object]]:
                hands, pair, parity = state
                if pair is None or not (hands[pair[0]] and hands[pair[1]]):
                    alive = [k for k, v in enumerate(hands) if v]
                    if len(alive) == 1:
                        return []
                    if (hands, pair, parity) not in choice:
                        choice[hands, pair, parity] = tuple(rng.sample(alive, 2))
                    pair, parity = choice[hands, pair, parity], 0
                out = []
                for winner, loser in (pair, pair[::-1]):
                    new = list(hands)
                    new[winner] += 1
                    new[loser] -= 1
                    stay = change == "a new pair after each round"
                    out.append((half, (tuple(new), None if stay else pair, 1 - parity)))
                return out

            mean, var = moments((start, None, 0), moves)
            need(2 * mean == sum(start) ** 2 - sum(v * v for v in start), f"Lemma 1, the mean, {start}")
            need(min(values) <= var <= max(values), f"Lemma 1, {start}: {var} is not between {min(values)} and {max(values)}")
            reached.add(var)
        need(len(values) == 1 or len(reached) > 1, f"no two strategies with different variances, {start}")


def random_tree(x: State, rng: random.Random) -> list[tuple[int, int]]:
    hands, out = list(x), []
    while len(hands) > 1:
        rng.shuffle(hands)
        a, b = hands.pop(), hands.pop()
        out.append((a, b))
        hands.append(a + b)
    return out


def identity(change: str = "") -> None:
    """(2), (3), (4)"""
    rng = random.Random(4)
    for a in range(1, 40):
        for b in range(1, 40):
            e = (a + b) ** 4 - a**4 - b**4
            need(3 * cost(a, b) == 7 * a * b * (a * a + b * b) - e, f"(3), {a}, {b}")
            need(4 * cost(a, b) <= e, f"(4), {a}, {b}")
    for _ in range(2000):
        x = tuple(rng.randint(1, 30) for _ in range(rng.randint(2, 8)))
        duels, n = random_tree(x, rng), sum(x)
        c = Fraction(n**4 - sum(v**4 for v in x), 21) - Fraction(n**2 - sum(v**2 for v in x), 3)
        part = Fraction(1, 6) if change == "1/6 in (2)" else Fraction(1, 7)
        need(sum(variance(a, b) for a, b in duels) == c + part * sum(cost(a, b) for a, b in duels), f"(2), {x}")
        need(4 * sum(cost(a, b) for a, b in duels) <= n**4, f"D <= B^4/4, {x}")


class Part:
    """A node of a merging tree: the number of big fortunes, the small sum, and, for one big fortune, the amounts that joined it, in order"""

    def __init__(self, h: int, small: int, joins: list[int]) -> None:
        self.h, self.small, self.joins = h, small, joins


def one_tree(m: int, numbers: State, rng: random.Random, friendly: float) -> tuple[str, int]:
    """A random merging tree of m big fortunes and the numbers. Returns the case of section 4 and D; tests the formulas of the case"""
    total, big = sum(numbers), 10 * sum(numbers) ** 4
    b0, q = total // m, m.bit_length() - 1
    joins: list[list[int]] = [[] for _ in range(m)]
    parts = [Part(1, 0, v) for v in joins] + [Part(0, v, []) for v in numbers]
    big_duels, d, case, joined = [], 0, "c", 0
    lower = 0  # the right side of (7), times 3
    while len(parts) > 1:
        one, two = rng.sample(parts, 2)
        if rng.random() < friendly:  # often choose what the proof calls case (c)
            if any(p.h == 0 for p in parts):
                one = rng.choice([p for p in parts if p.h == 0])
                near = [p for p in parts if p is not one and p.h <= 1]
                two = rng.choice(near) if near else two
            else:
                least = min(p.h for p in parts)
                level = [p for p in parts if p.h == least]
                one, two = rng.sample(level, 2) if len(level) > 1 else (one, two)
        if one is two:
            continue
        if one.h < two.h:
            one, two = two, one
        price = cost(one.h * big + one.small, two.h * big + two.small)
        d += price
        if two.h:
            if one.h != two.h:
                case = "a"
                need(price >= 2 * big**2 * (big - total) ** 2, "case (a)")
            need(price >= two.h**2 * big**2 * (one.small - two.small) ** 2, "a duel of two parts with big fortunes")
            big_duels.append((one.h, one.small, two.small))
        elif one.h:
            b, a = two.small, one.small
            joined += b
            need(price >= one.h * big * b * (one.h * big - total) ** 2, "case (b), one join")
            if one.h > 1:
                case = "b" if case == "c" else case
            else:
                one.joins.append(b)
                lower += 3 * big**3 * b + 3 * big**2 * (3 * a * b - 2 * b * b) - big * b**3
                exact = big**3 * b + big**2 * (3 * a * b - 2 * b * b) + big * b * (a - b) * (3 * a - b) + b * a * (a - b) ** 2
                need(price == exact and 3 * b * (a - b) * (3 * a - b) >= -(b**3), "(6)")
        parts = [p for p in parts if p is not one and p is not two] + [Part(one.h + two.h, one.small + two.small, one.joins)]
    need(joined == total, "the amounts that join parts with big fortunes add up to S")
    if case == "c":
        cross = sum(x * y for v in joins for x, y in combinations(v, 2))
        singles = [sum(v) for v in joins]
        need(sum(singles) == total, "the sums s_j")
        r = sum(-2 * s * s for s in singles) + 7 * cross + sum(h * h * (a - b) ** 2 for h, a, b in big_duels)
        levels = {i: sum(a * a + b * b for h, a, b in big_duels if h == 2**i) for i in range(q)}
        need(levels[0] == sum(s * s for s in singles), "L_0")
        need(r == 7 * cross + sum(7 * 4 ** (i - 1) * levels[i] for i in range(1, q)) - 4 ** (q - 1) * total**2, "(8)")
        r0 = -2 * m * b0 * b0
        need(Fraction(r0) == sum(Fraction(7 * 4 ** (i - 1) * total**2, 2 ** (q - i)) for i in range(1, q)) - 4 ** (q - 1) * total**2, "(9)")
        need(r >= r0, f"R >= R_0, {numbers}")
        need(3 * d >= 3 * big**3 * total + 3 * big**2 * r - big * total**3, "(7)")
        lower += sum(3 * big**2 * h * h * (a - b) ** 2 for h, a, b in big_duels)
        need(3 * d >= lower, "(7), before the cubes are added")
    return case, d


def can_be_split(numbers: State, m: int) -> bool:
    b = sum(numbers) // m
    found = {(0,) * m}
    for v in numbers:
        found = {tuple(sorted(x + v * (k == here) for k, x in enumerate(s))) for s in found for here in range(m)}
    return (b,) * m in found


def reduction(change: str = "") -> None:
    """Section 4: (5) to (9) and the three cases, for random merging trees"""
    rng = random.Random(5)
    seen: Counter[str] = Counter()
    for _ in range(4000):
        m = rng.choice((2, 4, 8))
        while True:
            numbers = tuple(rng.randint(1, 5) for _ in range(rng.randint(2, 8)))
            if sum(numbers) % m == 0:
                break
        case, d = one_tree(m, numbers, rng, rng.choice((0.7, 0.9, 1.0, 1.0)))
        total, b = sum(numbers), sum(numbers) // m
        big = 10 * total**4
        bound = 4 * m * big * b * (big - b) ** 2 + m * b**4
        if change == "a smaller bound":
            bound -= 30 * big**2
        need(bound <= 4 * total * big**3 + total**4, "(5)")
        split = can_be_split(numbers, m)
        seen[case] += 1
        seen["split" if split else "no split"] += 1
        if case != "c" or not split:
            need(4 * d > bound or change == "a smaller bound", f"case ({case}), {numbers}, m = {m}")
        if split:  # the tree of the proof
            seen["built"] += 1
            need(4 * cheap_tree(numbers, m, big) <= bound, f"D <= Theta for an equal split, {numbers}, m = {m}")
    need(min(seen[c] for c in ("a", "b", "c", "split", "no split")) >= 100, f"a case with few tests: {seen}")


def cheap_tree(numbers: State, m: int, big: int) -> int:
    """D of the tree in the first part of the proof, for one equal split"""
    b = sum(numbers) // m

    def find(rest: State, sets: list[list[int]]) -> list[list[int]] | None:
        if not rest:
            return sets
        for k in range(m):
            if sum(sets[k]) + rest[0] <= b:
                done = find(rest[1:], [[*s, rest[0]] if i == k else s for i, s in enumerate(sets)])
                if done:
                    return done
        return None

    d, sets = 0, find(tuple(sorted(numbers, reverse=True)), [[] for _ in range(m)])
    amounts = []
    for s in sets or []:
        while len(s) > 1:
            one, two = s.pop(), s.pop()
            d += cost(one, two)
            s.append(one + two)
        d += cost(big, s[0])
        amounts.append(big + s[0])
    while len(amounts) > 1:
        one, two = amounts.pop(0), amounts.pop(0)
        d += cost(one, two)
        amounts.append(one + two)
    return d


def pairs(change: str = "") -> None:
    """(10), and the two comparisons with Theta at the end of section 4"""
    for b in range(1, 12):
        for d in range(0, b + 1):
            for big in (1, 7, 50, 10 * (2 * b) ** 4):
                left = cost(big, b + d) + cost(big, b - d) + cost(big + b + d, big + b - d)
                twice = 12 if change == "12 in (10)" else 14
                need(left == 2 * cost(big, b) + twice * big * b * d * d + 4 * d * d * (b * b - d * d), f"(10), B = {b}, d = {d}, H = {big}")
    for m in (2, 4, 8, 16):
        for b in range(1, 30):
            total = m * b
            big = 10 * total**4
            need(12 * big**2 > 4 * big * total**3 + 12 * m * b**3 * big + 3 * m * b**4, f"R > R_0, m = {m}, B = {b}")
            need(56 * big * b > m * b**4, f"R = R_0, m = {m}, B = {b}")
            need(4 * 2 * big**2 * (big - total) ** 2 > 4 * total * big**3 + total**4, f"case (a), S = {total}")
            low = (total - 1) * big * (big - total) ** 2 + 2 * big * (2 * big - total) ** 2
            need(low >= (total + 7) * big**3 - 2 * (total - 1) * total * big**2 - 8 * total * big**2, f"case (b), S = {total}")
            need(4 * low > 4 * total * big**3 + total**4, f"case (b), S = {total}")
            theta = Fraction(4 * m * cost(big, b) + m * b**4, 4)
            need(theta == big**3 * total - 2 * m * b * b * big**2 + m * b**3 * big + Fraction(m * b**4, 4), f"Theta, m = {m}, B = {b}")


SECTIONS = {
    "(1)": (one_duel, ["the constant in U"]),
    "Lemma 1": (whole_game, ["a new pair after each round"]),
    "(2), (3), (4)": (identity, ["1/6 in (2)"]),
    "(5) to (9), random trees": (reduction, ["a smaller bound"]),
    "(10) and the comparisons with Theta": (pairs, ["12 in (10)"]),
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
