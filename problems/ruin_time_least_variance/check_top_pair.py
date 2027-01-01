"""Test the numbered statements of PROOF_TOP_PAIR.md on small cases, from the definitions. Not a proof.

    uv run python problems/ruin_time_least_variance/check_top_pair.py               # some seconds
    uv run python problems/ruin_time_least_variance/check_top_pair.py --self-test   # wrong variants must be noticed

A power series in z is kept as the list of 2^t times its coefficients for t < TERMS; these are integers for all series here. r_h is taken from
the walk of tau_h, and Phi(x) is the generating function of T^ from the rules of the game (`law`), not the product. So every equation compares
two sides that are computed from the definitions. Memberships in P_1 and P_2 are tested for the coefficients that are kept.
"""

from __future__ import annotations

import sys
from collections import Counter
from collections.abc import Iterator
from functools import cache
from itertools import combinations
from math import acosh, cosh

import numpy as np

State = tuple[int, ...]
TERMS = 44  # all numbers stay below 2^63, as every series here has small total mass
ONE = np.array([1] + [0] * (TERMS - 1), dtype=np.int64)


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: object) -> None:
    if not ok:
        raise Wrong(str(where))


# ---- power series --------------------------------------------------------------------------------------------------------------------------


def times(*factors: np.ndarray) -> np.ndarray:
    out = ONE
    for f in factors:
        out = np.convolve(out, f)[:TERMS]
    return out


def over(f: np.ndarray, k: int) -> np.ndarray:
    """f/(1 - z)^k"""
    for _ in range(k):
        out, total = [], 0
        for v in f.tolist():
            total = 2 * total + v
            out.append(total)
        f = np.array(out)
    return f


def member(f: np.ndarray, k: int) -> bool:
    """f is in P_k, as far as the first coefficients show"""
    return bool((over(f, k) >= 0).all())


def same(f: np.ndarray, g: np.ndarray, where: object, upto: int = TERMS) -> None:
    need(bool((f[:upto] == g[:upto]).all()), where)


def z_times(f: np.ndarray) -> np.ndarray:
    return np.concatenate([[0], 2 * f[:-1]])


def twice_over_z(f: np.ndarray) -> np.ndarray:
    """2 f/z for a series without constant term; the last coefficient is not known and is put to 0"""
    need(f[0] == 0, "division by z")
    return np.concatenate([f[1:], [0]])


@cache
def r(h: int) -> np.ndarray:
    """The generating function of tau_h; r_(-1) = 1"""
    if h == -1:
        return ONE
    need(h >= 0, f"r_{h} is no power series here")
    paths, out = Counter({h: 1}), [0]
    for _ in range(1, TERMS):
        now: Counter[int] = Counter()
        for place, count in paths.items():
            now[place + 2] += count
            now[place - 2] += count
        out.append(now.pop(h + 2, 0) + now.pop(-h - 2, 0))
        paths = now
    return np.array(out, dtype=np.int64)


def delta(h: int) -> np.ndarray:
    return r(h - 1) - r(h)


# ---- the game ------------------------------------------------------------------------------------------------------------------------------


def states(total: int, most: int = 0) -> Iterator[State]:
    """The lists of positive fortunes in decreasing order"""
    if total == 0:
        yield ()
        return
    for first in range(min(total, most or total), 0, -1):
        for rest in states(total - first, first):
            yield (first, *rest)


def order(x: State) -> State:
    return tuple(sorted((v for v in x if v), reverse=True))


def play(x: State, winner: int, loser: int, units: int = 1) -> State:
    hands = list(x)
    hands[winner] += units
    hands[loser] -= units
    need(min(hands) >= 0, f"a fortune below 0: {x}, {winner}, {loser}")
    return tuple(hands)


def holds_top(x: State, u: int, v: int) -> bool:
    """u and v hold the two largest values of x"""
    return sorted((x[u], x[v]), reverse=True) == sorted(x, reverse=True)[:2]


@cache
def laws(total: int, smallest: bool = False) -> dict[State, np.ndarray]:
    """2^t P(T^ = t) for t < TERMS and all states with this many units, from the rules, for every top pair at once"""
    everything = list(states(total))
    moves = {}
    for x in everything:
        if len(x) > 1:
            pairs = [(u, v) for u, v in combinations(range(len(x)), 2) if (x[u], x[v]) == ((x[0], x[-1]) if smallest else x[:2])]
            moves[x] = {(order(play(x, u, v)), order(play(x, v, u))) for u, v in pairs}
    chance = {x: int(len(x) == 1) for x in everything}  # 2^t P(T^ = t)
    out = {x: [chance[x]] for x in everything}
    for _ in range(1, TERMS):
        new = dict.fromkeys(everything, 0)
        for x, options in moves.items():
            values = {chance[one] + chance[two] for one, two in options}
            need(len(values) == 1, f"the law of T^ depends on the tie, {x}")
            new[x] = values.pop()
        chance = new
        for x in everything:
            out[x].append(chance[x])
    return {x: np.array(v, dtype=np.int64) for x, v in out.items()}


def phi(x: State) -> np.ndarray:
    return laws(sum(x))[order(x)]


def loss(x: State, i: int, j: int) -> np.ndarray:
    """G_p(x) for p = (i, j), as D_c Phi(x) - D_p Phi(x) with a top pair c"""
    u, v = sorted(range(len(x)), key=lambda k: -x[k])[:2]
    return phi(play(x, u, v)) + phi(play(x, v, u)) - phi(play(x, i, j)) - phi(play(x, j, i))


def majorizes(x: State, y: State) -> bool:
    a, b = sorted(x, reverse=True), sorted(y, reverse=True)
    a, b = a + [0] * (len(b) - len(a)), b + [0] * (len(a) - len(b))
    return sum(a) == sum(b) and all(sum(a[:k]) >= sum(b[:k]) for k in range(len(a)))


def path(x: State, richest: int, steps: int) -> State:
    """Lemma 3: the marked player takes the highest unit of the others, this many times"""
    need(x[richest] == max(x), f"not the richest: {x}, {richest}")
    for _ in range(steps):
        x = play(x, richest, max((k for k in range(len(x)) if k != richest), key=lambda k: x[k]))
    return x


# ---- sections ------------------------------------------------------------------------------------------------------------------------------


def numbers(change: str = "") -> None:
    """(1), (2), (a), (b), r_h = C(h)/C(h + 2)"""
    for h in range(0, 24):
        # (1) times z r_h: 2 r_h = z + z r_h r_(h-2); for h = 0, z r_(-2) = 1
        right = z_times(ONE) + (r(0) if h == 0 else z_times(times(r(h), r(h - 2 + (change == "r_(h-1) in (1)")))))
        same(2 * r(h), right, f"(1), h = {h}")
        need(r(h)[0] == 0 and member(r(h), 0) and member(ONE - r(h), 1), f"(a), h = {h}")
        need(member(delta(h), 1), f"(b), h = {h}")
        same(delta(h + 1), times(r(h + 1), delta(h)), f"(2), h = {h}")
        for l in range(h, 24):
            need(member(r(h) - r(l), 1), f"(b), {h}, {l}")
    same(delta(0), ONE - z_times(ONE), "delta_0 = 1 - z")
    z = 0.25
    theta = acosh(1 / z) / 2
    for h in range(0, 8):
        value = sum(int(v) * (z / 2) ** t for t, v in enumerate(r(h)))
        need(abs(value - cosh(h * theta) / cosh((h + 2) * theta)) < 1e-12, f"r_h = C(h)/C(h + 2), h = {h}")


def product(change: str = "") -> None:
    """Lemma 1, (3), Theorem 2, the example, for all states with at most 15 units"""
    for total in range(1, 16):
        law = laws(total, smallest=change == "largest against smallest")
        for x in states(total):
            heights = sorted((m for fortune in x[1:] for m in range(1, fortune + 1)), reverse=change != "lowest units first")
            same(times(*(r(abs(x[0] + s - m)) for s, m in enumerate(heights))), law[x], f"Theorem 2, {x}")
            for u, v in combinations(range(len(x)), 2):
                if not holds_top(x, u, v):
                    continue
                h = x[u] - x[v]
                same(phi(x), times(r(h), phi(play(x, u, v))), f"Lemma 1, {x}")
                if h == 1:  # the same pair, written the other way round
                    same(phi(x), times(r(-1), phi(play(x, v, u))), f"Lemma 1, h = -1, {x}")
                same(2 * phi(x), z_times(phi(play(x, u, v)) + phi(play(x, v, u))), f"(3), {x}")
        if total > 1:
            odd, even = (total, total - 1) if total % 2 else (total - 1, total)
            one, two = [times(*(r(h) for h in range(start, end, 2))) for start, end in ((1, odd), (0, even))]
            same(phi((1,) * total), times(one, two), f"the example, K = {total}")


def paths_and_order(change: str = "") -> None:
    """Lemma 3 and Lemma 4"""
    for total in range(2, 12):
        everything = list(states(total))
        for x in everything:
            for y in everything:
                if majorizes(y, x):
                    gap = phi(y) - phi(x)
                    need(member(-gap if change == "Lemma 4 reversed" else gap, 1), f"Lemma 4, {y}, {x}")
            # Lemma 3: take n units from the others in every way
            spread = {x}
            for n in range(1, min(sum(x[1:]), 4) + 1):
                spread = {play(v, 0, k) for v in spread for k in range(1, len(v)) if v[k]}
                low = path(x, 0, n) if change != "lowest units taken" else play(x, 0, 1, 1) if n == 1 else min(spread, key=lambda v: sorted(v))
                need(all(majorizes(v, low) for v in spread) and majorizes(low, path(x, 0, n - 1)), f"Lemma 3, {x}, n = {n}")


def steps_of_lemma_4(change: str = "") -> None:
    """The cases of Step 1 and Step 3"""
    seen: Counter[str] = Counter()
    for total in range(2, 15):
        for x in states(total):
            g = x[0] - x[1] if len(x) > 1 else 0
            for i, j in combinations(range(len(x)), 2):
                if any(x[j] < v < x[i] for v in x):
                    continue
                y, where = play(x, i, j), f"Lemma 4, {x}, {i}, {j}"
                gap = phi(y) - phi(x)
                if holds_top(x, i, j):
                    seen["1"] += 1
                    same(gap, times(ONE - r(g), phi(y)), where)
                elif x[i] < x[1]:
                    seen["2"] += 1
                    one, two = play(y, 0, 1), play(x, 0, 1)
                    need(one == play(two, i, j) and not any(two[j] < v < two[i] for v in two), where)
                    same(gap, times(r(g), phi(one) - phi(two)), where)
                else:
                    seen["3"] += 1
                    need(x[i] == x[1], f"case 4 occurs: {where}")
                    first, second = (0, i) if i else (1, 0)
                    one, two = play(play(x, second, j), first, second), play(x, first, second)
                    same(gap, times(r(g - 1) - r(g), phi(one)) + times(r(g), phi(one) - phi(two)), where)
                    if x[j] == x[1]:
                        need(order(one) == order(two), where)
                    else:
                        need(one == play(two, second, j) and two[second] >= two[j] and not any(two[j] < v < two[second] for v in two), where)
        if total <= 9:
            for x in states(total):
                for y in states(total):
                    a, b = list(x) + [0] * (total - len(x)), list(y) + [0] * (total - len(y))
                    if a == b or not majorizes(y, x):
                        continue
                    k = next(k for k in range(total) if b[k] != a[k])
                    last = next(m for m in range(k + 1, total) if sum(b[: m + 1]) == sum(a[: m + 1]))
                    new = play(tuple(a), k, last)
                    need(list(new) == sorted(new, reverse=True) and majorizes(y, new) and a[last] >= 1, f"Lemma 4, step 3, {x}, {y}")
    need(len(seen) == 3, f"a case without a test: {seen}")


def horizon(change: str = "") -> None:
    """(5), by the recursion for f_t from the rules"""
    for total in range(2, 11):
        everything = list(states(total))
        f = {x: [0] for x in everything}  # 2^t f_t(x)
        for t in range(1, TERMS):
            for x in everything:
                ahead = f[order(play(x, 0, 1))][t - 1] + f[order(play(x, 1, 0))][t - 1] if len(x) > 1 else 0
                f[x].append(2**t + ahead if len(x) > 1 else 0)
        for x in everything:
            for i, j in combinations(range(len(x)), 2):
                one, two, three, four = (f[order(y)] for y in (play(x, i, j), play(x, j, i), play(x, 0, 1), play(x, 1, 0)))
                left = np.array([a + b - c - d for a, b, c, d in zip(one, two, three, four)])
                same(left, over(z_times(loss(x, i, j)), 1 if change == "one factor 1 - z" else 2), f"(5), {x}, {i}, {j}")


def lemma_5(x: State, i: int, j: int, seen: Counter[str], change: str = "") -> None:
    """Section 5 for a sorted state x and p = (i, j), i < j; asserts the formulas and memberships of the case"""
    where = f"Lemma 5, {x}, {i}, {j}"
    g, value = x[0] - x[1], loss(x, i, j)
    need(member(value, 2), where)
    if holds_top(x, i, j):
        seen["0"] += 1
        need(not value.any(), where)
        return
    if x[i] < x[1]:
        seen["1"] += 1
        y = play(x, 0, 1)
        same(value, times(r(g), loss(y, i, j)), where)
        return
    up, down = play(x, i, j), play(x, j, i)
    if x[i] == x[0] > x[1]:
        seen["2"] += 1
        need(i == 0 and j >= 2 and x[j] < x[1], where)
        y = play(x, 0, 1)
        high, low = play(y, 0, j), play(y, j, 0)
        same(phi(up), times(r(g + 1), phi(high)), where)
        same(phi(down), times(r(g - 1), phi(low)), where)
        bracket = times(r(g + 1), phi(high)) - phi(low)
        same(value, times(r(g), loss(y, 0, j)) + times(delta(g), bracket), f"(6), {where}")
        need(member(bracket, 1), f"the bracket in (6), {where}")
        h = low[0] - max(low[1:])
        need(high == play(low, 0, j, 2) and majorizes(high, path(low, 0, 2)), where)
        if h == g + 1:
            seen["2, h = g + 1"] += 1
            same(phi(low), times(r(g + 1), phi(path(low, 0, 1))), where)
        else:
            seen["2, h = g"] += 1
            one = path(low, 0, 1)
            second = one[0] - max(one[1:])
            need(h == g and second in (g + 1, g + 2), where)
            same(phi(low), times(r(g), r(second), phi(path(low, 0, 2))), where)
            need(member(r(g + 1) - times(r(g), r(second)), 1), where)
        return
    # Case 3: number the players so that i = 2
    first, second = (0, i) if i else (1, 0)
    need(x[second] == x[1] and x[first] == x[0], where)
    others = [k for k in range(len(x)) if k not in (first, second, j)]
    n = sum(x[k] == x[1] for k in others)
    if x[j] == x[1]:
        seen["3a"] += 1
        a = phi(play(x, first, second))
        need(order(up) == order(down), where)
        factor = ONE - r(g + 1) if change == "1 - r_(g+1) in (7)" else ONE - r(g)
        same(value, times(a, ONE - r(g - 1), factor), f"(7), {where}")
    elif x[j] == x[1] - 1:
        seen["3c"] += 1
        need(order(down) == order(x), where)
        s, k = g + n + 1, sum(x[o] == x[1] - 1 for o in others)
        low_units = sorted((m for o in range(len(x)) if o != first for m in range(1, min(x[o], x[1] - 2) + 1)), reverse=True)
        start = x[0] + 2 * n + 3 + k
        common = times(
            *(r(h) for h in range(g + 1, g + n + 1)), *(r(h) for h in range(s + 2, s + n + k + 3)), *(r(start + t - m) for t, m in enumerate(low_units))
        )
        same(phi(x), times(common, r(g), r(s + 1)), f"(9), {where}")
        same(phi(up), times(common, r(g - 1), r(s)), f"(9), {where}")
        extra = times(r(g - 1), delta(g + 1) - delta(s))
        bracket = times(ONE - r(g), ONE - r(g + 1)) + (0 * extra if change == "no second term in (10)" else extra)
        same(value, times(common, r(s + 1), bracket), f"(10), {where}")
        need(member(extra, 2), where)
        same(delta(g + 1) - delta(s), sum((times(delta(h), ONE - r(h + 1)) for h in range(g + 1, s)), 0 * ONE), where)
    elif n == 0:
        seen["3b"] += 1
        plus, minus = play(x, first, second), play(x, second, first)
        same(2 * value, z_times(loss(plus, second, j) + loss(minus, second, j)), f"(8), {where}")
        # the two ends of the walk along x + kc
        for step in (1, -1):
            here, last = x, x
            while here[first] >= here[second] and here[second] > max([x[j] + 1, *(x[k] for k in others)]):
                last, here = here, play(here, first, second) if step == 1 else play(here, second, first)
            if step == 1:
                need(here[first] >= here[second] == max([x[j] + 1, *(x[k] for k in others)]), f"end 1, {where}")
                need(holds_top(here, first, second), f"end 1, {where}")
            else:
                need(last[first] - last[second] in (0, 1) and here[first] - here[second] in (-1, -2), f"end 2, {where}")
                need(here[second] > max(here[k] for k in range(len(x)) if k != second), f"end 2, {where}")
                need(holds_top(here, first, second) and here[j] < here[first], f"end 2, {where}")
    else:
        seen["3d"] += 1
        e = g + n
        m = times(*(r(h) for h in range(g + 1, e)))
        v = list(x)
        v[first] += n + 1
        for k in [second, *(k for k in others if x[k] == x[1])]:
            v[k] -= 1
        v = tuple(v)
        high, low = play(v, first, j), play(v, j, first)
        same(phi(x), times(m, r(g), r(e), phi(v)), f"(11), {where}")
        same(phi(up), times(m, r(g - 1), r(e), r(e + 1), phi(high)), f"(11), {where}")
        same(phi(down), times(m, r(g), phi(low)), f"(11), {where}")
        end = path(low, first, 2)
        same(phi(low), times(r(e + 1), r(e + 2), phi(end)), where)
        need(high == play(low, first, j, 2) and majorizes(high, end), where)
        d = times(r(e + 1), r(e + 2), phi(high) - phi(end))
        need(member(d, 1) and v[first] > max(v[k] for k in range(len(v)) if k != first) and v[j] < x[1] - 1, where)
        inner = times(r(g), r(e), loss(v, first, j)) + times(r(g), ONE - r(e), d) + times(big_x(g, e, change), phi(high))
        same(value, times(m, inner), f"(12), {where}")


def big_x(g: int, e: int, change: str = "") -> np.ndarray:
    last = times(r(e), r(e + 1), delta(g + (change == "delta_(g+1) in X")))
    return times(r(g), r(e), ONE - r(e + 1)) - times(r(g), r(e + 1), r(e + 2), ONE - r(e)) - last


def main_lemma(change: str = "") -> None:
    """Lemma 5, every state with at most 13 units and every pair; some larger ones for the rare cases"""
    seen: Counter[str] = Counter()
    more = [(5, 5, 5, 2), (4, 4, 4, 4, 1), (6, 5, 5, 2), (4, 3, 3, 3, 2), (5, 3, 3, 3, 1), (4, 4, 4, 2, 1), (7, 4, 4, 1)]
    for x in [*(x for total in range(2, 14) for x in states(total)), *more]:
        for i, j in combinations(range(len(x)), 2):
            lemma_5(x, i, j, seen, change)
    need(len(seen) == 9 and min(seen.values()) >= 5, f"a case with few tests: {seen}")


def lemma_6(change: str = "") -> None:
    """(13) and the memberships in the proof of Lemma 6; the last coefficient is not known after a division by z"""
    short = TERMS - 1
    for g in range(0, 9):
        for e in range(g + 1, g + 9):
            where = f"Lemma 6, g = {g}, e = {e}"
            x = big_x(g, e, change)
            need(member(x, 2), where)
            over_z = twice_over_z(r(e))  # 2 r_e/z
            last = over_z if g == 0 else 2 * times(r(e), r(g - 2))  # 2 r_e r_(g-2)
            double_j = 2 * (r(e) - r(e + 2)) + 2 * over_z - 2 * r(e) - last
            same(double_j, 2 * ONE - 2 * r(e + 2) - last + 2 * times(r(e), r(e - 2)), f"J, {where}", short)
            need(member(double_j[:short], 1), f"J, {where}")
            total = 0 * ONE
            for h in range(g, e):
                # r_g delta_(h-1) (r_h - r_e); for h = 0 it is (1 - z)(r_0 - r_e)
                term = times(r(g), delta(h - 1), r(h) - r(e)) if h else times(ONE - z_times(ONE), r(0) - r(e))
                need(member(term, 2), where)
                total = total + term
            same(2 * x, times(r(e + 1), times(r(g), ONE - r(e), double_j) + 2 * times(r(e), total)), f"(13), {where}", short)
            if change == "three members of P_1":
                need(member(times(r(g) - r(e), ONE - r(e + 2), ONE - r(e)), 2), f"a product of three members of P_1 is not in P_2, {where}")


SECTIONS = {
    "(1), (2), (a), (b)": (numbers, ["r_(h-1) in (1)"]),
    "Lemma 1, (3), Theorem 2": (product, ["largest against smallest", "lowest units first"]),
    "Lemmas 3 and 4": (paths_and_order, ["Lemma 4 reversed", "lowest units taken"]),
    "the steps of Lemma 4": (steps_of_lemma_4, []),
    "(5)": (horizon, ["one factor 1 - z"]),
    "Lemma 5, (6) to (12)": (main_lemma, ["1 - r_(g+1) in (7)", "no second term in (10)", "delta_(g+1) in X"]),
    "Lemma 6, (13)": (lemma_6, ["three members of P_1"]),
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
