"""Test the numbered statements of PROOF_CONVEX.md on small cases. Not a proof.

    uv run python problems/ruin_time_least_variance/check_convex.py               # half a minute
    uv run python problems/ruin_time_least_variance/check_convex.py --self-test   # wrong variants must be noticed

States are lists of fortunes, player by player. The law of T* is computed from the rules of the game (`law`). Phi is kept as the list of the
exponents of r_0, r_1, ... in the product of Theorem 2, so equations between values of Phi are compared exactly. The formulas for E_p are
tested at random points modulo the prime 2^61 - 1, and power series by their first coefficients, multiplied by 2^t.
"""

from __future__ import annotations

import random
import sys
from collections import Counter
from collections.abc import Callable, Iterator
from functools import cache
from itertools import combinations

State = tuple[int, ...]
PRIME = 2**61 - 1
TERMS = 40  # coefficients of the power series


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: object) -> None:
    if not ok:
        raise Wrong(str(where))


# ---- the game -----------------------------------------------------------------------------------------------------------------------------


def states(players: int, total: int) -> Iterator[State]:
    def rest(k: int, n: int, most: int) -> Iterator[State]:
        if k == 1:
            if n <= most:
                yield (n,)
            return
        for first in range(min(n, most), -1, -1):
            if first * k < n:
                break
            for tail in rest(k - 1, n - first, first):
                yield (first, *tail)

    yield from rest(players, total, total)


def order(x: State) -> State:
    return tuple(sorted(x, reverse=True))


def least_gap(x: State) -> int:
    """m(x); a large number for a final state"""
    alive = sorted(v for v in x if v)
    return min((q - p for p, q in zip(alive, alive[1:])), default=10**9)


def play(x: State, winner: int, loser: int) -> State:
    hands = list(x)
    hands[winner] += 1
    hands[loser] -= 1
    return tuple(hands)


def closest(x: State) -> list[tuple[int, int]]:
    g, places = least_gap(x), range(len(x))
    return [(u, v) for u in places for v in places if u != v and x[v] and x[u] - x[v] == g and (g or u < v)]


@cache
def law(x: State) -> tuple[int, ...]:
    """2^t P(T* <= t) for t < TERMS, from the rules, for all states with the players and units of x at once; x sorted"""
    return laws(len(x), sum(x))[x]


@cache
def laws(players: int, total: int) -> dict[State, tuple[int, ...]]:
    everything = list(states(players, total))
    now = {x: [int(x[1] == 0)] for x in everything}
    for t in range(1, TERMS):
        for x in everything:
            if x[1] == 0:
                now[x].append(2**t)
                continue
            values = {now[order(play(x, u, v))][t - 1] + now[order(play(x, v, u))][t - 1] for u, v in closest(x)}
            need(len(values) == 1, f"the law of T* depends on the tie, {x}, t = {t}")
            now[x].append(values.pop())
    return {x: tuple(v) for x, v in now.items()}


def majorizes(x: State, y: State) -> bool:
    a, b = order(x), order(y)
    return sum(a) == sum(b) and all(sum(a[:k]) >= sum(b[:k]) for k in range(len(a)))


# ---- Phi, by exponents; and the numbers r_h at points modulo a prime ------------------------------------------------------------------------

Exponents = tuple[int, ...]


def with_factors(e: Exponents, *more: tuple[int, int]) -> dict[int, int]:
    """The product of r_h^m; r_(-1) = 1 is left out"""
    out = Counter({h: m for h, m in enumerate(e) if m})
    for h, m in more:
        if h >= 0:
            out[h] += m
    return {h: m for h, m in out.items() if m}


@cache
def phi_sorted(x: State) -> Exponents:
    if x[1] == 0:
        return ()
    u, v = closest(x)[0]
    g = x[u] - x[v]
    tail = phi_sorted(order(play(x, u, v)))
    out = list(tail) + [0] * (g + 1 - len(tail))
    out[g] += 1
    return tuple(out)


def phi(x: State) -> Exponents:
    return phi_sorted(order(x))


class Point:
    """C(1) is a random number modulo the prime; C(k) by the recursion C(k + 1) = 2 C(1) C(k) - C(k - 1)"""

    def __init__(self, seed: int) -> None:
        one = random.Random(seed).randrange(2, PRIME)
        self.c = [1, one]
        while len(self.c) < 200:
            self.c.append((2 * one * self.c[-1] - self.c[-2]) % PRIME)

    def cosh(self, k: int) -> int:
        return self.c[abs(k)]

    def r(self, h: int) -> int:
        return self.cosh(h) * pow(self.cosh(h + 2), PRIME - 2, PRIME) % PRIME

    def phi(self, x: State) -> int:
        out = 1
        for h, m in enumerate(phi(x)):
            out = out * pow(self.r(h), m, PRIME) % PRIME
        return out

    def loss(self, x: State, i: int, j: int) -> int:
        """E_p(x) for p = (i, j)"""
        return (self.phi(play(x, i, j)) + self.phi(play(x, j, i)) - 2 * self.cosh(2) * self.phi(x)) % PRIME


POINTS = [Point(seed) for seed in range(3)]


def same(left: Callable[[Point], int], right: Callable[[Point], int], where: object) -> None:
    need(all((left(at) - right(at)) % PRIME == 0 for at in POINTS), where)


# ---- sections -----------------------------------------------------------------------------------------------------------------------------


@cache
def walk(h: int, end: int) -> tuple[int, ...]:
    """2^t P(first time at +-end is t) for the walk with steps +-2 from h"""
    paths, out = Counter({h: 1}), [int(abs(h) == end)]
    if out[0]:
        return (1,) + (0,) * (TERMS - 1)
    for _ in range(1, TERMS):
        now: Counter[int] = Counter()
        for place, count in paths.items():
            now[place + 2] += count
            now[place - 2] += count
        out.append(now.pop(end, 0) + now.pop(-end, 0))
        paths = now
    return tuple(out)


def sums(a: tuple[int, ...]) -> tuple[int, ...]:
    """Divide by 1 - z, for coefficients that are multiplied by 2^t"""
    out, total = [], 0
    for v in a:
        total = 2 * total + v
        out.append(total)
    return tuple(out)


def numbers(change: str = "") -> None:
    """(1), (2), (3), the hitting times and the memberships (a) and (b)"""
    off = change == "r_h shifted"
    for at in POINTS:
        for h in range(-6, 40):
            need((2 * at.cosh(2) - pow(at.r(h), PRIME - 2, PRIME) - at.r(h - 2 + off)) % PRIME == 0, f"(1), h = {h}")
            half = pow(2, PRIME - 2, PRIME)
            top = (at.cosh(3) - at.cosh(1)) * half
            need((at.r(h - 1) - at.r(h)) * at.cosh(h + 1) % PRIME * at.cosh(h + 2) % PRIME == top % PRIME, f"(2), h = {h}")
            need((at.r(h) - at.r(h + 1) - at.r(h + 1) * (at.r(h - 1) - at.r(h))) % PRIME == 0, f"(3), h = {h}")
        need(at.r(-1) == 1 and at.r(0) * at.cosh(2) % PRIME == 1 and at.r(-2) == at.cosh(2), "r_(-1), r_0, r_(-2)")
    # C(A)/C(B) is the generating function G of the hitting time: C(B) G(z) = C(A). With z = 1/C(2) and G_t = walk/2^t this is an identity of
    # power series; it is tested through G = z (G_up + G_down)/2, the recursion that C(A)/C(B) satisfies, and G = 1 at A = B.
    for end in range(1, 14):
        for a in range(end % 2, end + 1, 2):
            g = walk(a, end)
            if a < end:
                up, down = walk(a + 2, end), walk(abs(a - 2), end)
                need(all(g[t] == up[t - 1] + down[t - 1] for t in range(1, TERMS)) and g[0] == 0, f"hitting time, {a}, {end}")
            else:
                need(g == (1,) + (0,) * (TERMS - 1), f"hitting time, {a}, {end}")
    for h in range(0, 14):
        first, second = sums(walk(h, h + 2)), sums(walk(h - 1, h + 1) if h else (1,) + (0,) * (TERMS - 1))
        need(all(p >= q for p, q in zip(second, first)), f"(b), h = {h}")


def formula(change: str = "") -> None:
    """Lemmas 1 and 2, (5), Theorem 2 against the law from the rules, and Lemma 4"""
    for players, most in ((2, 12), (3, 12), (4, 11), (5, 10), (6, 9), (7, 9)):
        for total in range(1, most + 1):
            for x in states(players, total):
                if x[1] == 0:
                    continue
                exact = (1,) + (0,) * (TERMS - 1)
                for h, m in enumerate(phi(x)):
                    for _ in range(m):
                        step = walk(h, h + 2 + 2 * (change == "tau_h to h + 4"))
                        exact = tuple(sum(exact[s] * step[t - s] for s in range(t + 1) if exact[s]) for t in range(TERMS))
                need(sums(exact) == law(x), f"Theorem 2, {x}")
                g = least_gap(x)
                for u, v in closest(x):
                    need(with_factors(phi(x)) == with_factors(phi(play(x, u, v)), (g, 1)), f"(4), {x}")
                    if g:
                        need(with_factors(phi(play(x, v, u))) == with_factors(phi(x), (g - 2, 1)), f"(5), {x}")
                    same(lambda at, u=u, v=v: at.loss(x, u, v), lambda at: 0, f"(5), {x}")
                for i, j in combinations(range(players), 2):
                    if x[j]:
                        more = law(order(play(x, i, j)))
                        if change == "Lemma 4 reversed":
                            need(all(p <= q for p, q in zip(more, law(x))), f"Lemma 4, {x}, {i}, {j}")
                        need(all(p >= q for p, q in zip(more, law(x))), f"Lemma 4, {x}, {i}, {j}")


def tight(x: State, u: int, v: int, h: int, side: int = 1) -> State:
    """(u, v) is h-tight at x, and Lemma 2 holds; the state after playing it. side = -1: the pair of the mirror image"""
    if side == -1:
        u, v = v, u
    need(x[u] - x[v] == h >= -1, f"the difference is not {h}: {x}, {u}, {v}")
    need(least_gap(x) >= h, f"not the least difference: {x}, {u}, {v}")
    need(h == -1 or x[v] > 0, f"not alive: {x}, {u}, {v}")
    new = play(x, u, v)
    need(with_factors(phi(x)) == with_factors(phi(new), (h, 1)), f"Lemma 2, {x}, {new}")
    return new


def lemma_4_steps(change: str = "") -> None:
    """The four cases of Step 1, and Step 3"""
    seen: Counter[str] = Counter()
    for players, most in ((3, 20), (4, 15), (5, 12), (6, 11)):
        for total in range(1, most + 1):
            everything = list(states(players, total))
            for x in everything:
                g = least_gap(x)
                for i, j in combinations(range(players), 2):
                    if not x[j] or any(x[j] < v < x[i] for v in x):
                        continue
                    up, others = play(x, i, j), [w for w in range(players) if w not in (i, j)]
                    above = [w for w in others if x[w] >= x[i] and x[w] - x[i] == g]
                    below = [w for w in others if x[w] and x[w] <= x[j] and x[j] - x[w] == g]
                    if x[i] - x[j] == g:
                        seen["1"] += 1
                        tight(x, i, j, g)
                        continue
                    if above:
                        seen["2"] += 1
                        new = tight(x, above[0], i, g)
                        tight(up, above[0], i, g - 1)
                    elif below:
                        seen["3"] += 1
                        new = tight(x, j, below[0], g)
                        tight(up, j, below[0], g - 1)
                    else:
                        seen["4"] += 1
                        a, b = closest(x)[0]
                        need(not {a, b} & {i, j}, f"Lemma 4, case 4, {x}")
                        new = tight(x, a, b, g)
                        tight(up, a, b, g)
                    need(new[i] >= new[j] > 0 and not any(new[j] < v < new[i] for v in new), f"Lemma 4, {x}, {i}, {j}")
            if total <= 11:
                for x in everything:
                    for y in everything:
                        if x == y or not majorizes(y, x):
                            continue
                        k = next(k for k in range(players) if y[k] != x[k])
                        last = next(m for m in range(k + 1, players) if sum(y[: m + 1]) == sum(x[: m + 1]))
                        new = play(x, k, last)
                        need(new == order(new) and majorizes(y, new) and x[last] >= 1, f"Lemma 4, step 3, {x}, {y}")
    need(len(seen) == 4, f"a case without a test: {seen}")


def mirrored(side: int, x: State, winner: int, loser: int) -> State:
    return play(x, winner, loser) if side == 1 else play(x, loser, winner)


def lemma_5(x: State, i: int, j: int, change: str = "") -> str:
    """Section 5 and 6 for the state x and p = (i, j), q > g. The name of the case."""
    g, q, alive = least_gap(x), x[i] - x[j], [w for w in range(len(x)) if x[w]]
    up, y = play(x, i, j), play(x, j, i)
    where = f"{x}, {i}, {j}"
    if g:
        for w in alive:
            if not x[j] < x[w] < x[i]:
                continue
            if x[i] - x[w] == g:
                c, smaller = (i, w), (w, j)
            elif x[w] - x[j] == g:
                c, smaller = (w, j), (i, w)
            else:
                continue
            plus, minus = play(x, *smaller), play(x, *smaller[::-1])
            need(order(tight(plus, *c, g - 1)) == order(up) and order(tight(y, *c, g - 1)) == order(minus), f"Case A, {where}")
            need(g <= x[smaller[0]] - x[smaller[1]] < q and majorizes(up, minus), f"Case A, {where}")
            same(
                lambda at: at.loss(x, i, j) - at.loss(x, *smaller),
                lambda at: (1 - at.r(g - 1)) * (at.phi(up) - at.phi(minus)),
                f"Case A, {where}",
            )
            return "A"

    def group(start: int, step: int) -> list[int]:
        if g == 0:
            return [w for w in alive if x[w] == x[start] and w != start]
        out, here = [], start
        while following := [w for w in alive if x[w] == x[here] + step * g]:
            here = following[0]
            out.append(here)
        return out

    r1, r2 = group(i, 1), group(j, -1)
    if q >= g + 2:
        need(least_gap(y) >= g, f"(8), {where}")
    else:
        need(order(tight(y, i, j, g - 1)) == order(x), f"(9), {where}")
    for a, b in closest(x):
        if {a, b} & {i, j, *r1, *r2}:
            continue
        one, two = up, play(up, a, b)
        for start, members, side in ((i, r1, 1), (j, r2, -1)):
            here = start
            for w in members:
                one, two, here = tight(one, w, here, g - 1, side), tight(two, w, here, g - 1, side), w
        need(least_gap(one) >= g and order(tight(one, a, b, g)) == order(two), f"Case B, {where}")
        new = tight(x, a, b, g)
        if q >= g + 2:
            tight(y, a, b, g)
        else:
            need(order(tight(play(y, a, b), i, j, g - 1)) == order(new), f"Case B, {where}")
        same(lambda at: at.loss(x, i, j), lambda at: at.r(g) * at.loss(new, i, j), f"Case B, {where}")
        return "B" if q >= g + 2 else "B, q = g + 1"

    need(bool(r1 or r2), f"no closest pair left, {where}")
    between = sorted((w for w in alive if x[j] < x[w] < x[i]), key=lambda w: -x[w])
    side = 1 if r1 else -1
    if q >= g + 2 and r1 and r2:
        if len(r1) == 1 and len(r2) >= 2:
            side = -1
        elif len(r1) == len(r2) == 1:
            ladder = [i, *between, j]
            top_gap, low_gap = y[ladder[0]] - y[ladder[1]], y[ladder[-2]] - y[ladder[-1]]
            side = -1 if low_gap == g and top_gap != g and change != "no choice of the side" else 1
    near, far, members = (i, j, r1) if side == 1 else (j, i, r2)
    chain, n = [near, *members], len(members)
    name = "" if side == 1 else ", mirror image"
    from_x, from_up = x, up
    for k in range(n):
        from_x = tight(from_x, chain[k + 1], chain[k], g if k == 0 else g - 1, side)
        from_up = tight(from_up, chain[k + 1], chain[k], g - 1, side)
    new = mirrored(side, x, chain[-1], near)
    plus, minus = play(new, i, j), play(new, j, i)
    need(order(from_x) == order(new) and order(from_up) == order(plus) and new[j] > 0, f"(10), {where}")
    if q == g + 1:
        need(not between and order(tight(new, i, j, g)) == order(plus), f"Case C, {where}")
        same(
            lambda at: at.loss(x, i, j),
            lambda at: pow(at.r(g - 1), n - 1, PRIME) * (at.r(g - 1) - at.r(g)) * (1 - at.r(g)) * at.phi(plus),
            f"Case C, {where}",
        )
        return "C" + name
    need(majorizes(plus, minus), f"A - B, {where}")
    if n >= 2:
        state = tight(y, chain[2], chain[1], g, side)
        for k in range(2, n):
            state = tight(state, chain[k + 1], chain[k], g - 1, side)
        need(order(tight(state, chain[1], near, g, side)) == order(minus), f"Case D, {where}")
        same(
            lambda at: at.loss(x, i, j),
            lambda at: (
                at.r(g) * pow(at.r(g - 1), n - 1, PRIME) * at.loss(new, i, j)
                + pow(at.r(g - 1), n - 2, PRIME) * (at.r(g - 1) - at.r(g)) * (at.r(g - 1) * at.phi(plus) - at.r(g) * at.phi(minus))
            ),
            f"Case D, {where}",
        )
        return "D" + name
    w, ladder = chain[1], [near, *(between if side == 1 else between[::-1]), far]
    m = len(ladder) - 1
    e = [0] + [side * (y[ladder[k - 1]] - y[ladder[k]]) for k in range(1, m + 1)]
    need(side * (y[w] - y[near]) == g + 1 and e[1] >= g and e[m] >= g and all(e[k] >= g + 1 for k in range(2, m)), f"Case E, {where}")

    def rest(top: Callable[[Point], int], label: str) -> str:
        """E_p(x) = r_g E_p(x') + (r_(g-1) - r_g) (A - ...)"""
        same(
            lambda at: at.loss(x, i, j),
            lambda at: at.r(g) * at.loss(new, i, j) + (at.r(g - 1) - at.r(g)) * (at.phi(plus) - top(at)),
            f"Case {label}, {where}",
        )
        return label + name

    if m >= 2 and e[1] == g:
        zeta = mirrored(side, y, w, ladder[1])
        need(order(tight(minus, near, ladder[1], g - 1, side)) == order(zeta) and majorizes(plus, zeta), f"Case E1, {where}")
        state = tight(y, near, ladder[1], g, side)
        if e[2] >= g + 1:
            need(order(tight(state, w, near, g, side)) == order(zeta), f"Case E1, {where}")
        else:
            need(m == 2 and order(tight(state, ladder[1], far, g - 1, side)) == order(x), f"Case E1, {where}")
            need(order(tight(zeta, ladder[1], far, g - 1, side)) == order(new), f"Case E1, {where}")
        return rest(lambda at: at.r(g) * at.phi(zeta), "E1" if e[2] >= g + 1 else "E1, e_2 = g")
    if e[m] == g and all(e[k] == g + 1 for k in range(1, m)):
        state, other = y, minus
        for k in range(m, 0, -1):
            state = tight(state, ladder[k - 1], ladder[k], g, side)
            other = tight(other, ladder[k - 1], ladder[k], g if k > 1 else g - 1, side)
        need(order(state) == order(x) and order(other) == order(new) and majorizes(plus, new), f"Case E2, {where}")
        return rest(lambda at: pow(at.r(g), m, PRIME) * at.phi(new), "E2" if m == 1 else "E2, m >= 2")
    state, other, k = y, minus, m
    if e[m] == g:
        need(not (r2 if side == 1 else r1), f"Case E3, {where}")
        while k == m or e[k] == g + 1:
            state, other = tight(state, ladder[k - 1], ladder[k], g, side), tight(other, ladder[k - 1], ladder[k], g, side)
            k -= 1
        need(k >= 1 and e[k] >= g + 2, f"Case E3, {where}")
    need(order(tight(state, w, near, g + 1, side)) == order(other), f"Case E3, {where}")
    return rest(lambda at: at.r(g + 1) * at.phi(minus), "E3" if k == m else "E3, s < m")


CASES = {"A", "B", "B, q = g + 1"} | {
    name + side
    for name in ("C", "D", "E1", "E1, e_2 = g", "E2", "E2, m >= 2", "E3", "E3, s < m")
    for side in ("", ", mirror image")
}


def losses(change: str = "") -> None:
    """Lemma 5 as it is written, for all small states and for random ones with differences near the least one"""
    seen: Counter[str] = Counter()

    def look(x: State) -> None:
        for i, j in combinations(range(len(x)), 2):
            if x[j] and x[i] - x[j] > least_gap(x):
                seen[lemma_5(x, i, j, change)] += 1

    for players, most in ((3, 20), (4, 16), (5, 13), (6, 12), (7, 11)):
        for total in range(1, most + 1):
            for x in states(players, total):
                if x[1]:
                    look(x)
    dice = random.Random(1)
    for _ in range(150):
        g = dice.choice((0, 0, 1, 1, 2, 3))
        x = [dice.choice((0, 1, 1, 2, g + 1))]
        for _ in range(dice.choice((4, 5, 6))):
            x.append(x[-1] + g + dice.choice((0, 0, 0, 1, 1, 1, 2, 3)))
        if x[-2]:
            look(tuple(x[::-1]))
    need(set(seen) == CASES, f"cases without a test: {CASES - set(seen)}")


def transfer(change: str = "") -> None:
    """(6) from the rules of the game, and (7): the coefficients of E_p/(1 - z)^2 are the differences in (6)"""
    for players, most in ((3, 13), (4, 11), (5, 10), (6, 9), (7, 9)):
        for total in range(2, most + 1):
            # 2^t f_t = sum of 2^t P(T* > s) over s < t
            f = {}
            for x in states(players, total):
                values, here = [0], 0
                for t in range(1, TERMS):
                    here = 2 * here + 2 * (2 ** (t - 1) - law(x)[t - 1])
                    values.append(here)
                f[x] = values
            for x in f:
                if x[1] == 0:
                    continue
                u, v = closest(x)[-1]
                for i, j in combinations(range(players), 2):
                    if not x[j]:
                        continue
                    best = (order(play(x, u, v)), order(play(x, v, u)))
                    if change == "two largest" and (i, j) != (0, 1):
                        best = (order(play(x, 0, 1)), order(play(x, 1, 0)))
                    pair = (order(play(x, i, j)), order(play(x, j, i)))
                    gain = [f[best[0]][t] + f[best[1]][t] - f[pair[0]][t] - f[pair[1]][t] for t in range(TERMS)]
                    need(min(gain) >= 0, f"(6), {x}, {i}, {j}")
                    if change:
                        continue
                    # P(T = t) = law(t) - law(t - 1); the series z E_p = z (Phi(x + p) + Phi(x - p)) - 2 Phi(x), divided by (1 - z)^2
                    point = {s: [law(s)[0]] + [law(s)[t] - 2 * law(s)[t - 1] for t in range(1, TERMS)] for s in (*pair, order(x))}
                    series = [-2 * point[order(x)][0]] + [
                        2 * (point[pair[0]][t - 1] + point[pair[1]][t - 1]) - 2 * point[order(x)][t] for t in range(1, TERMS)
                    ]
                    need(list(sums(sums(tuple(series)))) == gain, f"(7), {x}, {i}, {j}")


def exponents(change: str = "") -> None:
    """Corollary 6"""
    for players, most in ((2, 16), (3, 16), (4, 14), (5, 11), (6, 10)):
        for total in range(1, most + 1):
            everything = list(states(players, total))
            for x in everything:
                above = [y for y in everything if majorizes(y, x)]
                pairs = [(total**2 - sum(v * v for v in y), 2 * sum(k * v for k, v in enumerate(y))) for y in above]
                c = [max(a - m * b for a, b in pairs) for m in range(total + 3)]
                e = [*phi(x), *([0] * (total + 1 - len(phi(x))))]
                shift = change == "M off by one"
                need(all(2 * e[h] == c[h + shift] - 2 * c[h + 1] + c[h + 2 - shift] for h in range(total + 1)), f"Corollary 6, {x}")


SECTIONS = {
    "(1), (2), (3), hitting times": (numbers, ["r_h shifted"]),
    "Lemmas 1, 2, 4 and Theorem 2": (formula, ["tau_h to h + 4", "Lemma 4 reversed"]),
    "the steps of Lemma 4": (lemma_4_steps, []),
    "Lemma 5, case by case": (losses, ["no choice of the side"]),
    "(6), (7) and Theorem 1": (transfer, ["two largest"]),
    "Corollary 6": (exponents, ["M off by one"]),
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
