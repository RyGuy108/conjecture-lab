"""Test the statements of PROOF.md: fractions in sections 1 to 6, numbers with many digits in sections 7 to 12.

Run from the repo root: uv run python problems/kwong_definite_solutions/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import json
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb, factorial, prod
from pathlib import Path

import mpmath as mp

RECORDED = Path(__file__).with_name("result.json")
CHAIN = Path(__file__).with_name("chain.json")


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def counts(n: int) -> dict[tuple[int, int], int]:
    """The number of alternating sign matrices with given d and mu, row by row; a state is the set of columns with the sum 1."""
    states: dict[int, dict[tuple[int, int], int]] = {0: {(0, 0): 1}}
    for _ in range(n):
        after: dict[int, dict[tuple[int, int], int]] = {}
        for columns, table in states.items():
            rows = [(0, columns, 0, 0)]
            for j in range(n):
                grown = []
                for left, now, d, mu in rows:
                    above = columns >> j & 1
                    grown.append((left, now, d + (1 if left == above else -1), mu))
                    if left == above:
                        grown.append((1 - left, now ^ 1 << j, d, mu + left))
                rows = grown
            for left, now, d, mu in rows:
                if left:
                    into = after.setdefault(now, defaultdict(int))
                    for (d0, mu0), number in table.items():
                        into[d0 + d, mu0 + mu] += number
        states = after
    return {(d // 2, mu): number for (d, mu), number in states[2**n - 1].items()}


def chebyshev(top: int) -> list[list[int]]:
    """cosh(d y) as a polynomial in h = cosh y - 1."""
    out = [[1], [1, 1]]
    for _ in range(top - 1):
        last, before = out[-1], out[-2]
        step = [2 * x for x in last] + [0]
        for i, x in enumerate(last):
            step[i + 1] += 2 * x
        for i, x in enumerate(before):
            step[i] -= x
        out.append(step)
    return out


def expansion(n: int) -> list[list[int]]:
    """e[k][i] is the coefficient of h^k s^i in E_n."""
    table = counts(n)
    cosh = chebyshev(max(abs(d) for d, _ in table))
    size = n * (n - 1) // 2
    out = [[0] * (size + 1) for _ in range(2 * size + 1)]
    for (d, mu), number in table.items():
        for i, x in enumerate(cosh[abs(d)]):
            for j in range(mu + 1):
                out[i + j][mu - j] += number * x * comb(mu, j) * 2**j * (-1) ** (mu - j)
    while not any(out[-1]):
        out.pop()
    return out


def at(p: list[int], x: Fraction) -> Fraction:
    value = Fraction(0)
    for c in reversed(p):
        value = value * x + c
    return value


def determinant(m: list[list[Fraction]]) -> Fraction:
    n, det, m = len(m), Fraction(1), [list(row) for row in m]
    for k in range(n):
        if m[k][k] == 0:
            return Fraction(0)
        det *= m[k][k]
        for i in range(k + 1, n):
            factor = m[i][k] / m[k][k]
            m[i] = [x - factor * y for x, y in zip(m[i], m[k], strict=True)]
    return det


def matrices(n: int) -> list[tuple[tuple[int, ...], ...]]:
    """All alternating sign matrices, straight from the definition."""

    def alternating(line: tuple[int, ...]) -> bool:
        signs = [x for x in line if x]
        return sum(line) == 1 and all(x == (-1) ** i for i, x in enumerate(signs))

    rows = [row for row in product((-1, 0, 1), repeat=n) if alternating(row)]
    return [m for m in product(rows, repeat=n) if all(alternating(column) for column in zip(*m, strict=True))]


def section_counts(change: str = "") -> None:
    """d, mu and the counts from the definition, for n <= 4, and the symmetry of d."""
    for n, total in ((1, 1), (2, 2), (3, 7), (4, 42)):
        table: Counter[tuple[int, int]] = Counter()
        every = matrices(n)
        need(len(every) == total, "number of matrices")
        for m in every:
            twice = 0
            for i in range(n):
                for j in range(n):
                    if m[i][j] == 0:
                        h, v = sum(m[i][:j]), sum(m[r][j] for r in range(i))
                        need({h, v} <= {0, 1}, "h and v are 0 or 1")
                        twice += 1 if h == v or change == "all equal" else -1
            need(twice % 2 == 0, "d is whole")
            table[twice // 2, sum(row.count(-1) for row in m)] += 1
        need(dict(table) == counts(n), "the counts")
        need(all(table[-d, mu] == number for (d, mu), number in list(table.items())), "symmetry of d")


def derivatives(cosh: Fraction, c: Fraction, number: int) -> list[Fraction]:
    """f^(k)(x) divided by sinh(x) for odd k, where f = 1/(cosh x + c)."""
    square = cosh * cosh - 1
    u = [(cosh + (c if k == 0 else 0)) / factorial(k) if k % 2 == 0 else Fraction(1, factorial(k)) for k in range(number)]
    out = [1 / u[0]]
    for k in range(1, number):
        total = sum((u[i] * out[k - i] * (square if i % 2 and (k - i) % 2 else 1) for i in range(1, k + 1)), Fraction(0))
        out.append(-total / u[0])
    return [x * factorial(k) for k, x in enumerate(out)]


def section_determinant(change: str = "") -> None:
    """(2) at random rational points, for n <= 8."""
    rng = random.Random(7)
    for n in range(1, 9):
        e = expansion(n) if n > 1 else [[1]]
        for _ in range(3):
            cosh, c = 1 + Fraction(rng.randint(0, 40), rng.randint(1, 9)), Fraction(rng.randint(-8, 60), 10)
            f, square = derivatives(cosh, c, 2 * n), cosh * cosh - 1
            # The odd rows and the odd columns are multiplied by sinh x.
            m = [[f[i + j] * (square if i % 2 or j % 2 else 1) for j in range(n)] for i in range(n)]
            left = (-1) ** (n * (n - 1) // 2) * determinant(m)
            h = (c * cosh + 1) / (cosh + c) - 1
            right = sum((at(p, 2 * c - 2) * h**k for k, p in enumerate(e)), Fraction(0)) * prod(factorial(k) ** 2 for k in range(n))
            right /= 2 ** (n * (n - 1) // 2) * (cosh + c) ** (n * (n + 1) // 2 + (change == "other power"))
            need(square == 0 or left == right * square ** (n // 2), "(2)")


def section_kernel(change: str = "") -> None:
    """The theorem for numbers a_i far apart and nearly equal: positive definite just below 2 + s_n; section 2; the polynomials quoted."""
    rng = random.Random(8)
    zeros = {n: Fraction(z, 10**8) for n, z in json.loads(RECORDED.read_text())["zeros"]}
    need(expansion(3)[0][:2] == [6, -1] and expansion(4)[0][:3] == [24, -16, 2], "A_3 and A_4")
    need(expansion(5)[0][:5] == [120, -200, 94, -14, 1] and not any(expansion(5)[0][5:]), "A_5")
    for n in range(3, 8):
        t = 2 + zeros[n] - Fraction(1, 10**6) + (Fraction(1, 10) if change == "larger t" else 0)
        for _ in range(60):
            base, spread = rng.choice([(1, 3), (10, 5), (100, 20), (1, 1000)])
            a = sorted(rng.sample(range(base, base + n * spread), n))
            if change == "larger t":
                a = list(range(1000, 1000 + n))
            m = [[1 / (x * x + y * y + t * x * y) for y in a] for x in a]
            need(all(determinant([row[:k] for row in m[:k]]) > 0 for k in range(1, n + 1)), "the theorem, just below 2 + s_n")


# ---------- sections 7 to 12: f_l and its derivatives from the definition (7.1)


def star_derivatives(y: mp.mpf, number: int) -> list[mp.mpf]:
    """The derivatives of f_* = 1/(1 + cosh y): (1 - T^2) q(T) with T = tanh(y/2), and dT/dy = (1 - T^2)/2."""
    t = mp.tanh(y / 2)
    return [(1 - t * t) * mp.polyval(q[::-1], t) for q in star_polynomials(number)]


STAR: list[list[mp.mpf]] = []


def star_polynomials(number: int) -> list[list[mp.mpf]]:
    if not STAR:
        STAR.append([mp.mpf(1) / 2])
    while len(STAR) < number:
        q = STAR[-1]
        out = [mp.mpf(0)] * (len(q) + 1)
        for i, x in enumerate(q):
            out[i + 1] -= x * (1 + mp.mpf(i) / 2)
            if i:
                out[i - 1] += x * i / 2
        STAR.append(out)
    return STAR[:number]


NODES: list[tuple[mp.mpf, mp.mpf]] = []


def gauss(number: int = 60) -> list[tuple[mp.mpf, mp.mpf]]:
    """Nodes and weights of Gauss and Legendre on [-pi, pi]."""
    if not NODES:
        for i in range(number):
            x = mp.cos(mp.pi * (i + mp.mpf(3) / 4) / (number + mp.mpf(1) / 2))
            for _ in range(12):
                p0, p1 = mp.mpf(1), x
                for k in range(2, number + 1):
                    p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
                slope = number * (x * p1 - p0) / (x * x - 1)
                x -= p1 / slope
            NODES.append((mp.pi * x, 2 * mp.pi / ((1 - x * x) * slope**2)))
    return NODES


def derivatives_at(stage: int, r: mp.mpf, x: mp.mpf, number: int) -> list[mp.mpf]:
    """f_l^(m)(x) for m < number."""
    weights = [(th, w * mp.cos(th / 2) ** (2 * stage)) for th, w in gauss()]
    total = mp.fsum(w for _, w in weights)
    rows = [[w / total * d for d in star_derivatives(x + th / r, number)] for th, w in weights]
    return [mp.fsum(column) for column in zip(*rows, strict=True)]


def quantities(f: list[mp.mpf], top: int) -> dict[str, list[mp.mpf]]:
    """W_k, S_k, al_k, b_k from determinants of derivatives of f, straight from the definitions; k <= top."""

    def w(k: int, shift: int = 0) -> mp.mpf:
        # With shift the last row is differentiated once: the derivative of the determinant.
        if k == 0:
            return mp.mpf(1 - shift)
        return (-1) ** (k * (k - 1) // 2) * mp.det(mp.matrix([[f[i + j + (shift if i == k - 1 else 0)] for j in range(k)] for i in range(k)]))

    big = [w(k) for k in range(top + 3)]
    s = [-w(k, 1) / big[k] for k in range(top + 2)]
    b = [mp.mpf(0)] + [big[k + 1] * big[k - 1] / big[k] ** 2 for k in range(1, top + 2)]
    return {"W": big, "S": s, "al": [s[k + 1] - s[k] for k in range(top + 1)], "b": b}


def factor_step(q: dict[str, list[mp.mpf]], rho: mp.mpf, top: int) -> dict[str, list[mp.mpf]]:
    r = [rho - 1j * q["al"][0]]
    for k in range(1, top + 1):
        r.append(rho - 1j * q["al"][k] - q["b"][k] / r[-1])
    real = [z.real for z in r]
    return {"r": r, "R": real, "tau": [-z.imag / z.real for z in r], "e": [rho - x for x in real]}


def close(x: mp.mpf, y: mp.mpf) -> bool:
    return abs(x - y) <= mp.mpf(10) ** -25 * (1 + abs(x) + abs(y))


def section_factors(change: str = "") -> None:
    """Section 7: the chain of functions, Lemma 1 and the equation (8.1) at random points, with n from 4 to 6."""
    rng = random.Random(11)
    for _ in range(3):
        top, r, x = rng.choice([4, 5]), mp.mpf(rng.randint(35, 60)) / 10, mp.mpf(rng.randint(1, 40)) / 10
        number = 2 * top + 8
        a = mp.pi / r
        f = {stage: derivatives_at(stage, r, x, number) for stage in range(4)}
        need(close(f[0][0], mp.sinh(a) / a / (mp.cosh(x) + mp.cosh(a))), "f_0 is a multiple of f_t")
        for stage in range(3, 0, -1):
            rho = stage * r
            for m in range(number - 2):
                need(close(f[stage - 1][m], f[stage][m] + f[stage][m + 2] / rho**2), "(7.2)")
            old, after = quantities(f[stage], top), quantities(f[stage - 1], top)
            need(close(old["al"][2], sum(old["S"][k] * c for k, c in ((3, 1), (2, -1)))), "al")
            z = factor_step(old, rho, top)
            p = [mp.mpc(1)]
            for y in z["r"]:
                p.append(p[-1] * y)
            tau, e, real = z["tau"], z["e"], z["R"]
            for k in range(top + 1):
                need(close(after["W"][k], rho ** (-2 * k - 1) * old["W"][k] * abs(p[k]) ** 2 * real[k]), "Lemma 1, W")
                need(close(after["S"][k], old["S"][k] - (e[k] * (tau[k - 1] + tau[k]) if k else 0)), "Lemma 1 (a)")
                if k:
                    need(close(e[k], old["b"][k] / (real[k - 1] * (1 + tau[k - 1] ** 2))), "Lemma 1, e_k")
                    need(close(real[k] * tau[k], old["al"][k] + e[k] * tau[k - 1]), "Lemma 1, tau_k")
                if k < top:
                    need(close(after["al"][k], real[k + 1] * tau[k] - e[k + 1] * (tau[k + 1] if change != "tau of k" else tau[k])), "Lemma 1 (b)")
                if 0 < k < top:
                    need(close(after["b"][k], old["b"][k] * real[k + 1] * (1 + tau[k] ** 2) / (real[k - 1] * (1 + tau[k - 1] ** 2))), "Lemma 1 (c)")
            h = mp.mpf(10) ** -16
            one, two = (factor_step(quantities(derivatives_at(stage, r, y, number), top), rho, top)["r"] for y in (x - h, x + h))
            for k in range(top + 1):
                slope = ((two[k] - one[k]) / (2 * h)).real
                al, y = old["al"][k], z["r"][k]
                right = (al + (1 if change == "one I" else 2) * y.imag) * y.real - rho * y.imag
                need(abs(slope - right) < mp.mpf(10) ** -18 * (1 + abs(y) ** 2), "(8.1)")


def pivoted(m: list[list[mp.mpf]]) -> mp.mpf:
    """The determinant; it may be 0."""
    det = mp.mpf(1)
    for k in range(len(m)):
        at = max(range(k, len(m)), key=lambda i: abs(m[i][k]))
        if m[at][k] == 0:
            return mp.mpf(0)
        if at != k:
            m[k], m[at], det = m[at], m[k], -det
        det *= m[k][k]
        for i in range(k + 1, len(m)):
            factor = m[i][k] / m[k][k]
            m[i] = [x - factor * y for x, y in zip(m[i], m[k], strict=True)]
    return det


def section_free_facts(change: str = "") -> None:
    """Section 9: Lemma 3, and the order in Schoenberg's theorem by random minors of cos^(2l)."""
    rng = random.Random(12)
    for stage in (1, 2, 3):
        for _ in range(3):
            r, x = mp.mpf(rng.randint(20, 60)) / 10, mp.mpf(rng.randint(1, 60)) / 10
            a, t = mp.pi / r, mp.tanh(x / 2)
            top = 2 * stage + 1
            q = quantities(derivatives_at(stage, r, x, 2 * top + 6), top)
            for k in range(1, 2 * stage + 3):
                need(q["W"][k] > 0, "Lemma 3, W_k > 0")
                least = mp.sech(max(x - a, 0) / 2) ** 2 if change != "sech without a" else mp.sech(x / 2) ** 2 / 2
                need(q["b"][k] <= k * (k + 1) * least / 4, "Lemma 3, b_k")
                if k < len(q["S"]):
                    need(q["S"][k] <= (1 + a / 2) * k * (k + 1) * t / 2 and (k > 2 * stage + 1 or q["S"][k] >= 0), "Lemma 3, S_k")
    for stage in (1, 2):
        for order in (2 * stage + 2, 2 * stage + 3):
            negative = 0
            for _ in range(600):
                width = rng.choice([3, 5, 7])
                u, v = (sorted(mp.mpf(rng.randint(0, 10**6)) * width / 10**6 for _ in range(order)) for _ in range(2))
                m = [[mp.cos((y - z) / 2) ** (2 * stage) if abs(y - z) < mp.pi else mp.mpf(0) for z in v] for y in u]
                negative += pivoted(m) < -mp.mpf(10) ** -40
            need((negative > 0) == (order == 2 * stage + 3), "the order of total positivity of cos^(2l)")


def recursion(n: int, r: mp.mpf, last: int, extra: int = 10, passes: int = 8) -> dict[str, list[mp.mpf]]:
    """The recursion of section 11 down to the stage `last`, with rounded numbers."""
    start = n + extra
    top = 2 * start
    eps = [mp.mpf(0)]
    for k in range(1, top + 1):
        eps.append(mp.mpf(k * (k + 1)) / (4 * start**2 * r**2) / (1 - eps[-1]))
    c = mp.mpf(start**2) / (start + mp.mpf(1) / 2)
    high = [(1 + mp.pi / (2 * r)) * (k + 2) / 2 for k in range(top + 1)]
    for _ in range(passes):
        tau = [high[0]]
        for k in range(1, top + 1):
            tau.append((high[k] * (k + 1) + eps[k] * tau[-1]) / (1 - eps[k]))
        g = [mp.mpf(0)] + [eps[k] * (tau[k - 1] + tau[k]) for k in range(1, top + 1)]
        top -= 1
        away = [c * (g[k] + g[k + 1]) / (k + 1) for k in range(top + 1)]
        high = [min(high[k], 1 + away[k]) for k in range(top + 1)]
    size = n + start
    low, high = [1 - y for y in away[:size]], high[:size]
    beta = [mp.mpf(1)] + [mp.exp(c * eps[k - 1] / (1 - eps[k - 1])) for k in range(1, size)]
    gamma = [(tau[k] / r) ** 2 / (start + mp.mpf(1) / 2) for k in range(size)]
    for stage in range(start, last, -1):
        rho = stage * r
        eps, tau = [mp.mpf(0)], [high[0]]
        for k in range(1, n + stage):
            b = 1 if k <= 2 * stage + 2 else beta[k] * (mp.exp(gamma[k] - 1) / gamma[k] if gamma[k] > 1 else 1)
            eps.append(b * k * (k + 1) / (4 * rho**2) / (1 - eps[-1]))
            tau.append((high[k] * (k + 1) + eps[k] * tau[-1]) / (1 - eps[k]))
        size = n + stage - 1
        gamma = [mp.mpf(0)] + [gamma[k] + max(0, (tau[k] / rho) ** 2 - (low[k - 1] * k / rho) ** 2) for k in range(1, size)]
        beta = [mp.mpf(1)] + [beta[k] / (1 - eps[k - 1]) for k in range(1, size)]
        low = [low[k] * (1 - eps[k + 1]) - eps[k + 1] * tau[k + 1] / (k + 1) for k in range(size)]
        high = [tau[k] / (k + 1) for k in range(size)]
    return {"low": low, "high": high, "beta": beta, "gamma": gamma}


def section_recursion(change: str = "") -> None:
    """Section 11: the bounds for n = 15 against the true al_k and b_k at the stages 3 and 1, and the record of verify_chain.py."""
    record = json.loads(CHAIN.read_text())
    n, r = 15, mp.mpf(record["radii"][0][1]) / 10 ** record["digits"]
    for stage in (3, 1):
        top = n + stage - 1
        bound = recursion(n, r, stage)
        need(min(bound["low"]) > 0, "the lower bounds are positive")
        for x in (mp.mpf(1) / 5, mp.mpf(1), mp.mpf(3)):
            q = quantities(derivatives_at(stage, r, x, 2 * top + 6), top)
            t = mp.tanh(x / 2)
            need(min(q["W"][: top + 2]) > 0, "W_k > 0")
            for k in range(top + 1):
                true = q["al"][k] / ((k + 1) * t)
                need(bound["low"][k] <= true <= (bound["high"][k] if change != "no error" else 1 - t / 10), "the bounds for al_k")
                if k:
                    need(q["b"][k] <= k * (k + 1) * (1 - t * t) * bound["beta"][k] * mp.exp(bound["gamma"][k] * t * t) / 4, "the bounds for b_k")
    smaller = recursion(n, r * 3 / 4, 1)
    need(min(smaller["low"]) < 0, "the recursion fails when r is too small")


def uniform_bounds(first: int, eta: mp.mpf) -> dict[str, mp.mpf]:
    """The recursion of section 12 from the stage N + 6 to the stage 1, for n = N = first, with rounded numbers."""

    def root(y: mp.mpf) -> mp.mpf:
        return (1 - mp.sqrt(1 - 4 * y)) / 2

    start, half = first + 6, 1 / (first + mp.mpf(13) / 2)
    size = (start / (first * eta)) ** 2 * (1 + mp.mpf(1) / (2 * start))
    e = root(size / start**2)
    c0 = size / (1 - e)
    kappa = 4 * c0 / (1 - 2 * e)
    a = 1 + kappa * half * (start + 1) * (1 + mp.pi / (2 * eta * first))
    for _ in range(2):
        a = 1 + kappa * half * a
    low, high = 1 - kappa * half * a, 1 + kappa * half * a
    beta, gamma = mp.exp(c0 * half / (1 - e)), half * (a * (2 * first + 6) / (eta * first * (1 - 2 * e))) ** 2
    least, most = 1 - c0 * half, beta
    for stage in range(start, 1, -1):
        root_q = (mp.mpf(1) / stage + mp.mpf(1) / first) / eta
        q, s = root_q**2, root_q / (eta * stage * first)
        e = root(beta * (mp.exp(gamma - 1) / gamma if gamma > 1 else 1) * q / 4)
        low, high, beta, gamma = low * (1 - e) - e * high / (1 - 2 * e), high / (1 - 2 * e), beta / (1 - e), gamma + high**2 * q / (1 - 2 * e) ** 2
        e = root(most * q / 4)
        g = most * q / (4 * (1 - e) ** 2)
        k = 1 / ((1 - e) ** 2 * (1 - g))
        least, most = least - least * k * (least * s + (most - least) * q / 4), most + most * k * (most - least) * q / 4
    return {"low": low, "high": high, "least": least, "most": most}


def section_uniform(change: str = "") -> None:
    """Section 12 for n = 100 and r = 84: against the recursion of section 11, and at x = 0 against the true b_k at the stage 1."""
    n, r = 100, mp.mpf(84)
    bound = uniform_bounds(n, r / n)
    single = recursion(n, r, 1, extra=6, passes=4)
    need(0 < bound["low"] <= min(single["low"]) and bound["high"] >= max(single["high"]), "the uniform bounds are the weaker ones")
    with mp.workdps(700):
        # f_1^(2m)(0) from the Taylor series of f_* at 0 and the moments of (1 + cos th)/(2 pi) on [-pi, pi]; derivatives of f_* by (cosh + 1) f_* = 1.
        more = 120
        star = [mp.mpf(1) / 2]
        for m in range(1, n + 2 + more):
            star.append(-mp.fsum(comb(2 * m, 2 * j) * star[m - j] for j in range(1, m + 1)) / 2)
        radius = mp.pi / r
        powers = []
        for j in range(more):  # the mean of (th/r)^(2j); the integral of th^(2j) cos th by parts from the top is not stable, so as a series
            cosine = mp.fsum((-1) ** i * mp.pi ** (2 * i) / (mp.factorial(2 * i) * (2 * j + 2 * i + 1)) for i in range(220))
            powers.append(radius ** (2 * j) * (mp.mpf(1) / (2 * j + 1) + cosine))
        moment = [(-1) ** m * mp.fsum(star[m + j] * powers[j] / mp.factorial(2 * j) for j in range(more)) for m in range(n + 2)]
        old, now, before, b = [], [mp.mpf(1)], mp.mpf(1), [mp.mpf(0)]
        for k in range(n + 2):
            size = mp.fsum(y * moment[k - i] for i, y in enumerate(now))
            need(size > 0, "W_k(0) > 0 at the stage 1")
            if k:
                b.append(size / before)
            later = now + [mp.mpf(0)] * (k % 2)
            for i, y in enumerate(old):
                later[i + 1] -= y * b[k]
            old, now, before = now, later, size
        b = [+y for y in b]
    allowed = bound["most"] if change != "no upper error" else bound["least"] + mp.mpf(1) / 1000
    need(all(bound["least"] <= 4 * b[k] / (k * (k + 1)) <= allowed for k in range(1, n + 1)), "the bounds for b_k at x = 0")
    need(mp.sqrt(bound["least"]) * (n - 7) * mp.cos(mp.pi / 10) > r, "the largest eigenvalue")
    minors, last, now = [], mp.mpf(1), r
    for k in range(1, n + 1):
        last, now = now, r * now - b[k] * last
        minors.append(now)
    need(min(minors) < 0, "r - J is not positive definite")


def section_endpoint(change: str = "") -> None:
    """Sections 6, 8 and 13 with fractions at t_3 = 8 and t_4 = 4: the signs of W_k, total positivity, and the criterion for X > 0."""
    rng = random.Random(13)
    for n, t in ((3, 8), (4, 4)):
        t = Fraction(t) + (Fraction(1, 50) if change == "larger t" else 0)
        for cosh in (Fraction(1), Fraction(1001, 1000), Fraction(3, 2), Fraction(40)):
            f, square = derivatives(cosh, t / 2, 2 * n), cosh * cosh - 1
            for k in range(1, n + 1):
                # At x = 0 the odd derivatives are 0. For other x the odd rows and the odd columns are multiplied by sinh x.
                m = [[f[i + j] * ((i + j) % 2 == 0 if square == 0 else square if i % 2 or j % 2 else 1) for j in range(k)] for i in range(k)]
                value = (-1) ** (k * (k - 1) // 2) * determinant(m)
                need(value > 0 or (value == 0 and k == n and cosh == 1), "W_k(x) at t = t_n")
        for trial in range(40):
            low, high = (1000, 1000 + 2 * n) if trial % 2 else (1, 60)
            a, b = (sorted(rng.sample(range(low, high + 1), n)) for _ in range(2))
            if trial == 1:
                a = b = list(range(1000, 1000 + n))
            m = [[1 / (x * x + y * y + t * x * y) for y in b] for x in a]
            for k in range(1, n + 1):
                for rows in combinations(range(n), k):
                    for columns in combinations(range(n), k):
                        need(determinant([[m[i][j] for j in columns] for i in rows]) > 0, "total positivity at t = t_n")
        # B = v v^T with v = (1, ..., 1): A with different eigenvalues, and A with a double one, where (1, -1, 0, ...) is in the null space of B.
        for a, positive in ((list(range(2, 2 + n)), True), ([2, 2, *range(3, 1 + n)], False)):
            x = [[1 / (p * p + q * q + t * p * q) for q in a] for p in a]
            need((determinant(x) > 0) == positive, "the criterion for X > 0")


def section_shared(change: str = "") -> None:
    """The remark in section 4: the odd part of order 4 divides A_8 and A_9, and it is (2.16) of Kwong and Dever."""
    source = [4096, -6352, 4002, -1320, 243, -24, 1 if change != "other factor" else 2]
    factor = [0] * 7  # with t = 2 + s, lowest power of s first
    for i, c in enumerate(source):
        for j in range(i + 1):
            factor[j] += c * comb(i, j) * 2 ** (i - j)
    for n in (8, 9):
        p = [Fraction(c) for c in expansion(n)[0]]
        while len(p) >= len(factor):
            lead = p[-1] / factor[-1]
            for i, c in enumerate(factor):
                p[len(p) - len(factor) + i] -= lead * c
            p.pop()
        need(not any(p), "(2.16) divides A_8 and A_9")


SECTIONS = {
    "counts": (section_counts, ["all equal"]),
    "determinant": (section_determinant, ["other power"]),
    "kernel": (section_kernel, ["larger t"]),
    "shared factor": (section_shared, ["other factor"]),
    "endpoint": (section_endpoint, ["larger t"]),
    "one factor": (section_factors, ["tau of k", "one I"]),
    "free facts": (section_free_facts, ["sech without a"]),
    "recursion": (section_recursion, ["no error"]),
    "uniform": (section_uniform, ["no upper error"]),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    mp.mp.dps = 80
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
