"""Test the finite statements and the formulas of PROOF_BROWNIAN.md. Not a proof, and partly in floating point.

    uv run python problems/ruin_time_least_variance/check_brownian.py               # some seconds
    uv run python problems/ruin_time_least_variance/check_brownian.py --self-test   # wrong variants must be noticed

The laws mu_x and nu_x are computed from their definitions (2) and (3) by quadrature. C_M(x) is found from its definition as follows. With
z_i = y_i + M(i - 1) the sum of the squares of the z_i is to be made small, while the partial sums of z stay above given numbers and the last one
is fixed. The best one is the least concave curve above these numbers. This is done for each possible number of positive entries of y.
"""

from __future__ import annotations

import random
import sys
from collections import Counter
from collections.abc import Callable
from functools import cache
from itertools import combinations
from math import comb, cosh, exp, log, sqrt, tanh

Vector = tuple[float, ...]
State = tuple[int, ...]


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: object) -> None:
    if not ok:
        raise Wrong(str(where))


def near(a: float, b: float, where: object, by: float = 1e-9) -> None:
    need(abs(a - b) <= by, f"{where}: {a} and {b}")


def log_cosh(a: float) -> float:
    return abs(a) - log(2) + log(1 + exp(-2 * abs(a)))


# ---- the game with units -------------------------------------------------------------------------------------------------------------------


@cache
def partitions(total: int, players: int, most: int) -> tuple[State, ...]:
    if players == 0:
        return ((),) if total == 0 else ()
    return tuple((first, *rest) for first in range(min(total, most), -1, -1) if first * players >= total for rest in partitions(total - first, players - 1, first))


def majorizes(y: Vector, x: Vector) -> bool:
    return all(sum(y[:k]) >= sum(x[:k]) - 1e-9 for k in range(len(x) + 1))


def worth(y: Vector, m: float) -> float:
    return sum(y) ** 2 - sum(v * v for v in y) - 2 * m * sum(i * v for i, v in enumerate(y))


@cache
def whole_maximum(x: State, m: int) -> int:
    return int(max(worth(y, m) for y in partitions(sum(x), len(x), sum(x)) if majorizes(y, x)))


def differences(x: State, rule: str) -> Counter[int]:
    """The differences that are played when the richer player of the pair of the rule wins every round"""
    hands, out = sorted((v for v in x if v), reverse=True), Counter()
    while len(hands) > 1:
        k = 0 if rule == "largest" else min(range(len(hands) - 1), key=lambda i: hands[i] - hands[i + 1])
        out[hands[k] - hands[k + 1]] += 1
        hands[k] += 1
        hands[k + 1] -= 1
        if not hands[k + 1]:
            del hands[k + 1]
        hands.sort(reverse=True)
    return out


def exponent_units(x: State, rule: str, lam: float) -> float:
    """-log E exp(-lam T/N^2) for the game with units, from the product over the differences that are played"""
    z = exp(-lam / sum(x) ** 2)
    theta = log(1 / z + sqrt(1 / z**2 - 1)) / 2
    return sum(n * (log_cosh(theta * (h + 2)) - log_cosh(theta * h)) for h, n in differences(x, rule).items())


# ---- the two laws --------------------------------------------------------------------------------------------------------------------------


def real_maximum(x: Vector, m: float) -> tuple[float, Vector]:
    """C_M(x) and a maximizer; x in decreasing order"""
    total, best = sum(x), (0.0, (sum(x), *(0.0,) * (len(x) - 1)))
    for j in range(2, len(x) + 1):
        low = [sum(x[:k]) + m * k * (k - 1) / 2 for k in range(j)] + [total + m * j * (j - 1) / 2]
        corners = [0]
        for k in range(1, j + 1):  # the least concave curve above the points (k, low[k])
            while len(corners) > 1 and (low[corners[-1]] - low[corners[-2]]) * (k - corners[-2]) <= (low[k] - low[corners[-2]]) * (corners[-1] - corners[-2]):
                corners.pop()
            corners.append(k)
        y = []
        for a, b in zip(corners, corners[1:]):
            y += [(low[b] - low[a]) / (b - a) - m * i for i in range(a, b)]
        if min(y) >= -1e-12:
            y = tuple([*y, *(0.0,) * (len(x) - j)])
            best = max(best, (worth(y, m), y))
    return best


def simpson(f: Callable[[float], float], a: float, b: float, n: int) -> float:
    step = (b - a) / (2 * n)
    return step / 3 * sum(f(a + k * step) * (1 if k in (0, 2 * n) else 4 if k % 2 else 2) for k in range(2 * n + 1))


def exponent_mu(x: Vector, lam: float, n: int = 300) -> float:
    """(2); for total N the variable M goes from 0 to N"""
    u, total = sqrt(lam / 2), sum(x)
    x = tuple(sorted(x, reverse=True))

    def second(m: float) -> float:  # l''(M) for l(a) = u tanh(ua)
        return -2 * u**3 * tanh(u * m) / cosh(u * m) ** 2

    return lam / 2 * (total**2 - sum(v * v for v in x)) + simpson(lambda m: real_maximum(x, m)[0] * second(m), 0, total, n)


def exponent_nu(x: Vector, lam: float, change: str = "") -> float:
    """(3); on each piece where the same k players are above the level m, s is linear in m and the integral has a closed form"""
    u, total = sqrt(lam / 2), sum(x)
    first, *rest = sorted(x, reverse=True)
    out, s, level = 0.0, first, rest[0]
    for k, below in enumerate([*rest[1:], 0.0], 1):
        # level goes down from rest[k - 1] to below; s grows by k (level - below), s - level by (k + 1)(level - below)
        drop = level - below
        out += 2 * k / (k + 1) * (log_cosh(u * (s - level + (k + 1) * drop)) - log_cosh(u * (s - level)))
        s, level = s + k * drop, below
    near(s, total, "the end of (3)")
    return out if change != "without the factor 2" else out / 2


# ---- sections ------------------------------------------------------------------------------------------------------------------------------


def by_parts(change: str = "") -> None:
    """Corollary 6 of PROOF_CONVEX.md and (4), exactly; the difference of the whole and the real maximum"""
    rng = random.Random(1)
    for total in range(2, 13):
        for players in range(2, min(total, 6) + 1):
            for x in partitions(total, players, total):
                c = [whole_maximum(x, m) for m in range(total + 3)]
                need(c[0] == total**2 - sum(v * v for v in x) and min(c) >= 0 and not any(c[total:]), f"C_M, {x}")
                n = differences(x, "closest")
                need(all(2 * n[h] == c[h] - 2 * c[h + 1] + c[h + 2] for h in range(total + 1)), f"the numbers n_h, {x}")
                a = {h: rng.randrange(1000) for h in range(total + 1)}
                a[-1], a[-2] = 0, a[0] if change == "a_(-2) = a_0" else -a[0]
                right = c[0] * a[0] + sum(c[h] * (a[h] - 2 * a[h - 1] + a[h - 2]) for h in range(total + 1))
                need(2 * sum(n[h] * a[h] for h in n) == right, f"(4), {x}")
                for m in range(total + 1):
                    real, y = real_maximum(x, m)
                    need(majorizes(y, x) and sorted(y, reverse=True) == list(y) and min(y) >= 0, f"the maximizer, {x}, M = {m}")
                    need(c[m] <= real + 1e-9 and real - c[m] <= 2 * players * total + players**2, f"whole and real maximum, {x}, M = {m}")
    for x in ((3, 2, 1), (5, 1, 1), (4, 3, 2, 1)):  # the whole maximum for many units is close to the real one
        for m in (0.5, 1.0, 2.0, 3.0):
            units = 12
            near(whole_maximum(tuple(units * v for v in x), int(units * m)) / units**2, real_maximum(x, m)[0], f"C_M, {x}, {m}", 0.05)


def taylor(change: str = "") -> None:
    """a_h = 2 theta tanh(theta h) + O(theta^2), and its second difference is 2 theta^3 L'''(theta h) + O(theta^4)"""

    def third(a: float) -> float:
        return -2 * tanh(a) / cosh(a) ** 2

    for theta in (0.04, 0.02, 0.01):
        for h in range(0, int(5 / theta)):
            a = [log_cosh(theta * (k + 2)) - log_cosh(theta * k) for k in (h - 2, h - 1, h)]
            need(abs(a[2] - 2 * theta * tanh(theta * h)) <= 2 * theta**2 + 1e-12, f"a_h, theta = {theta}, h = {h}")
            factor = 1 if change == "theta^3 in place of 2 theta^3" else 2
            need(abs(a[2] - 2 * a[1] + a[0] - factor * theta**3 * third(theta * h)) <= 6 * theta**4 + 1e-13, f"second difference, theta = {theta}, h = {h}")


STARTS = ((3, 2, 1), (5, 1, 1), (4, 3, 2, 1), (2, 2, 2, 2), (6, 3, 3))


def limits(change: str = "") -> None:
    """Proposition 3, for five starts"""
    for x in STARTS:
        total = sum(x)
        scaled = tuple(v / total for v in x)
        for lam in (0.5, 4.0, 20.0):
            for rule, value in (("closest", exponent_mu(scaled, lam)), ("largest", exponent_nu(scaled, lam, change))):
                errors = [abs(exponent_units(tuple(v * (units // total) for v in x), rule, lam) - value) for units in (120, 480, 1440)]
                need(errors[-1] < 0.004 * max(1, value) and errors[-1] < errors[0], f"Proposition 3, {rule}, {x}, lambda = {lam}: {errors}")


def closed_forms(change: str = "") -> None:
    """(9) and Theorem 2; K = 2; the variances"""
    for players in range(2, 8):
        equal = (1 / players,) * players
        for lam in (0.5, 4.0, 20.0):
            u = sqrt(lam / 2)
            power = 2 if change == "power 2 in Theorem 2" else 2 - 2 / players
            near(exponent_nu(equal, lam), power * log_cosh(u), f"Theorem 2, nu, K = {players}")
            near(exponent_mu(equal, lam), sum(comb(k, 2) * log_cosh(u / comb(k, 2)) for k in range(2, players + 1)), f"Theorem 2, mu, K = {players}", 1e-4)
        g = {k: 1 / comb(k, 2) for k in range(2, players + 1)} | {players + 1: 0.0}
        for k in range(2, players + 1):
            for part in (0.0, 0.3, 0.8, 1.0):
                m = g[k + 1] + part * (g[k] - g[k + 1])
                near(real_maximum(equal, m)[0], 1 - (1 + m * comb(k, 2)) ** 2 / k + m * m * k * (k - 1) * (2 * k - 1) / 6, f"(9), K = {players}, k = {k}")
            need(6 * comb(k + 1, 3) == -12 * comb(k, 2) ** 2 // k + 2 * k * (k - 1) * (2 * k - 1), f"C_M'', k = {k}")
            need(comb(k + 1, 3) - comb(k, 3) == comb(k, 2), f"C(k + 1, 3) - C(k, 3), k = {k}")
        # the exponent is (mean) lam - (variance) lam^2/2 + ...
        for lam in (0.02,):
            for name, value, variance in (
                ("nu", exponent_nu(equal, lam), (1 - 1 / players) / 12),
                ("mu", exponent_mu(equal, lam), sum(comb(k, 2) ** -3 for k in range(2, players + 1)) / 24),
            ):
                near((lam * (1 - 1 / players) / 2 - value) * 2 / lam**2, variance, f"the variance, {name}, K = {players}", 4e-3)
    for a in (0.5, 0.6, 0.75, 0.9):
        for lam in (0.5, 4.0, 20.0):
            u = sqrt(lam / 2)
            want = log_cosh(u) - log_cosh(u * (2 * a - 1))
            near(exponent_nu((a, 1 - a), lam), want, f"K = 2, nu, {a}")
            near(exponent_mu((a, 1 - a), lam), want, f"K = 2, mu, {a}", 1e-4)


def one_pair(change: str = "") -> None:
    """(1/2) d_p^2 H - lambda H >= 0 for the transform H of mu, and <= 0 for nu, by second differences"""
    rng = random.Random(2)
    step = 0.01
    strict: Counter[str] = Counter()
    for players, count in ((3, 40), (4, 25)):
        for _ in range(count):
            x = [rng.random() + 0.15 for _ in range(players)]
            x = [v / sum(x) for v in x]
            lam = rng.choice((1.0, 6.0, 25.0))
            for name, exponent in (("mu", lambda y: exponent_mu(tuple(y), lam, 150)), ("nu", lambda y: exponent_nu(tuple(y), lam))):
                here = exp(-exponent(x))
                for i, j in combinations(range(players), 2):
                    ends = []
                    for sign in (1, -1):
                        y = list(x)
                        y[i] += sign * step
                        y[j] -= sign * step
                        ends.append(exp(-exponent(y)))
                    rate = (sum(ends) - 2 * here) / (2 * step * step) - lam * here
                    sign = 1 if name == "mu" else -1
                    if change == "the two laws exchanged":
                        sign = -sign
                    need(sign * rate >= -0.01 * lam * here, f"Lemma 5, {name}, {x}, {i}, {j}, lambda = {lam}: {rate / (lam * here)}")
                    strict[name] += sign * rate > 0.02 * lam * here
    need(min(strict["mu"], strict["nu"]) >= 50, f"few strict cases: {strict}")


SECTIONS = {
    "(4) and the maxima": (by_parts, ["a_(-2) = a_0"]),
    "the error terms": (taylor, ["theta^3 in place of 2 theta^3"]),
    "Proposition 3": (limits, ["without the factor 2"]),
    "(9), Theorem 2, two players, variances": (closed_forms, ["power 2 in Theorem 2"]),
    "one pair": (one_pair, ["the two laws exchanged"]),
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
