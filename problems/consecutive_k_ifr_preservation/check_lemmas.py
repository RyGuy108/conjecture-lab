"""Test the numbered statements of PROOF.md on small cases, from the definitions. Not a proof.

    uv run python problems/consecutive_k_ifr_preservation/check_lemmas.py               # some seconds
    uv run python problems/consecutive_k_ifr_preservation/check_lemmas.py --self-test   # wrong variants must be noticed

Small systems are taken apart set by set: every set of failed parts is tested against the definition, and critical parts are found by letting
them fail. For larger numbers the compositions are counted part by part, and the pairs of neighbouring parts by their sum. All numbers are exact.
"""

from __future__ import annotations

import sys
from collections.abc import Callable, Iterator
from fractions import Fraction
from functools import cache
from itertools import pairwise, product

from sympy import Poly, symbols

Q = Fraction
KINDS = [(system, shape) for system in ("consecutive", "within") for shape in ("line", "circle")]


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


def times(factors: Iterator[Q] | Iterator[int] | list[Q] | list[int] | range) -> Q:
    out = Q(1)
    for x in factors:
        out *= x
    return out


# --- systems, set by set ---------------------------------------------------------------------------------------------------------------


def works(system: str, shape: str, k: int, failed: tuple[int, ...]) -> bool:
    n = len(failed)
    starts = range(n - k + 1) if shape == "line" else range(n)
    most = k - 1 if system == "consecutive" else 1
    return all(sum(failed[(a + j) % n] for j in range(k)) <= most for a in starts)


@cache
def by_sets(system: str, shape: str, k: int, n: int) -> tuple[list[int], list[Q]]:
    """N_0, ..., N_d, and the mean number b_i of working parts whose failure stops the system"""
    states, critical = [0] * (n + 1), [0] * (n + 1)
    for failed in product((0, 1), repeat=n):
        if works(system, shape, k, failed):
            i = sum(failed)
            states[i] += 1
            critical[i] += sum(not works(system, shape, k, (*failed[:j], 1, *failed[j + 1 :])) for j in range(n) if not failed[j])
    d = max(i for i in range(n + 1) if states[i])
    return states[: d + 1], [Q(c, m) for c, m in zip(critical, states[: d + 1])]


def small_systems() -> Iterator[tuple[str, str, int, int]]:
    for system, shape in KINDS:
        for k in range(2, 7):
            for n in range(k, 11 if k < 5 else 12):
                yield system, shape, k, n


def multiply(a: list[Q], b: list[Q]) -> list[Q]:
    out = [Q(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def at(poly: list[Q], x: Q) -> Q:
    return sum((c * x**i for i, c in enumerate(poly)), Q(0))


def slope(poly: list[Q]) -> list[Q]:
    return [i * c for i, c in enumerate(poly)][1:] or [Q(0)]


def turning(states: list[int], b: list[Q]) -> list[Q]:
    """C'M - CM' for M = sum N_i z^i and C = sum b_i N_i z^i"""
    m, c = [Q(x) for x in states], [x * y for x, y in zip(b, states)]
    one, two = multiply(slope(c), m), multiply(c, slope(m))
    return [x - y for x, y in zip(one, two)]


def listed(system: str, shape: str, n: int, k: int, change: str = "") -> bool:
    """Theorems 2 and 3 as they are printed"""
    if system == "within":
        if shape == "line":
            d, rest = divmod(n + k - 1, k)
            return times(range(rest + 1, rest + k + 1)) >= times(range(rest + d + 1, rest + d + k))
        d, rest = divmod(n, k)
        first = rest + d + 1 if change == "one step too far" else rest + d
        return d == 1 or times(range(rest + 1, rest + k + 1)) >= times(range(first, first + k - 1))
    if shape == "line":
        q, r = divmod(n, k)
        x = k - 1 - r
        if (n, k) == (8, 2) and change != "without (8, 2)":
            return True
        return (q == 1 and 2 * r <= k - 1) or (q == 2 and g_of(2, x, k) <= x + 9 * k + 3) or (q == 3 and g_of(3, x, k) <= x + 16 * k + 4)
    if n == k or (n, k) == (11, 2) or (n == 4 * k + 1 and k <= 12):
        return True
    q = (n - 1) // k
    x = (q + 1) * k - n
    return (q == 1 and x * x - (4 * k - 3) * x + (k - 1) * (k - 2) <= 0) or (q in (2, 3) and g_of(q, x, k) <= {2: 12, 3: 20}[q] * k)


def g_of(q: int, x: Q | int, k: int) -> Q:
    return times([Q(x + k + j) for j in range(1, q + 2)]) / times([Q(x + j) for j in range(1, q + 1)])


def reduction(change: str = "") -> None:
    """Sections 2 and 3: (1), (2), (3), Lemma 1, and Theorems 1, 2, 3 for small systems from the definition of IFR"""
    for system, shape, k, n in small_systems():
        name = f"{system}, {shape}, k = {k}, n = {n}"
        states, b = by_sets(system, shape, k, n)
        d = len(states) - 1
        need(1 <= d < n, f"d, {name}")
        factor = 0 if change == "i for i + 1" else 1
        need(all(b[i] == n - i - Q((i + factor) * states[i + 1], states[i]) for i in range(d)) and b[d] == n - d, f"(1), {name}")
        # h(p) as a polynomial in p, from the sets alone
        h = [Q(0)] * (n + 1)
        for i, count in enumerate(states):
            term = [Q(count)]
            for _ in range(i):
                term = multiply(term, [Q(1), Q(-1)])
            for j, c in enumerate(term):
                h[n - i + j] += c
        for p in (Q(1, 7), Q(2, 5), Q(5, 6)):
            z = (1 - p) / p
            right = sum((b[i] * states[i] * p ** (n - i) * (1 - p) ** i for i in range(d + 1)), Q(0))
            need(p * at(slope(h), p) == right, f"(2), {name}")
            eta = at([x * y for x, y in zip(b, states)], z) / at([Q(x) for x in states], z)
            need(p * at(slope(h), p) / at(h, p) == eta, f"eta, {name}")
        turn = turning(states, b)
        double = [Q(0)] * len(turn)
        for j in range(d + 1):
            for i in range(j):
                double[i + j - 1] += (j - i) * (b[j] - b[i]) * states[i] * states[j]
        need(turn == double, f"(3), {name}")
        rises = all(x <= y for x, y in pairwise(b))
        last = b[d - 1] <= b[d]
        need(not rises or min(turn) >= 0, f"Lemma 1 (a), {name}")
        need(last or [x for x in turn if x][-1] < 0, f"Lemma 1 (b), {name}")
        need(last == (states[d - 1] <= d * states[d]), f"Lemma 1 (c), {name}")
        need(rises == last == listed(system, shape, n, k, change), f"Theorems 1, 2 and 3, {name}")
        # the definition itself: lives on a time grid whose -log is a convex sequence R; the survival function of the system must be log-concave
        for base in (Q(1, 2), Q(9, 10)):
            for r in ([0, 1, 2, 3, 4], [0, 0, 1, 3, 7], [0, 2, 4, 7, 11]):
                values = [at(h, base**e) for e in r]
                if rises:
                    need(all(values[t] ** 2 >= values[t - 1] * values[t + 1] for t in range(1, 4)), f"IFR on a grid, {name}")
        if not rises:
            z = 1
            while at(turn, Q(z)) >= 0:
                z *= 2
            p, step = Q(1, 1 + z), Q(1, 2)
            while at(h, p) ** 2 >= at(h, p * (1 + step)) * at(h, p / (1 + step)):
                step /= 2
                need(step > Q(1, 10**6), f"no exponential example, {name}")


# --- compositions ----------------------------------------------------------------------------------------------------------------------


@cache
def rows(k: int, most_parts: int, most: int) -> list[list[int]]:
    """rows[M][v]: compositions of v into M parts from 1, ..., k, by the value of the last part"""
    out = [[1] + [0] * most]
    for _ in range(most_parts):
        old, new, window = out[-1], [0] * (most + 1), 0
        for v in range(1, most + 1):
            window += old[v - 1] - (old[v - 1 - k] if v - 1 - k >= 0 else 0)
            new[v] = window
        out.append(new)
    return out


class Parts:
    """a_M(v) and pi_m(v) for one k"""

    def __init__(self, k: int, most: int, most_parts: int | None = None) -> None:
        self.k, self.most = k, most
        self.table = rows(k, most if most_parts is None else most_parts, most)

    def a(self, parts: int, v: int) -> int:
        return self.table[parts][v] if v >= 0 else 0

    def pairs(self, m: int, v: int, critical: bool) -> int:
        """Compositions of v into m + 1 parts, by the sum of the first two (at least k + 1 or not)"""
        k = self.k
        sums = range(k + 1, 2 * k + 1) if critical else range(2, k + 1)
        return sum((min(k, t - 1) - max(1, t - k) + 1) * self.a(m - 1, v - t) for t in sums)

    def pi(self, m: int, v: int) -> Q:
        need(m >= 1 and self.a(m + 1, v) > 0, f"pi_{m}({v}) is not defined for k = {self.k}")
        return Q(self.pairs(m, v, True), self.a(m + 1, v))


def split(v: int, k: int) -> tuple[int, int]:
    """v = qk + s with 1 <= s <= k"""
    q = (v - 1) // k
    return q, v - q * k


def good(parts: Parts, v: int, c: int) -> bool:
    q, _ = split(v, parts.k)
    return (q + 1 + c) * parts.pi(q + 1, v) <= q + c


def compositions(change: str = "") -> None:
    """Section 4, Lemma 2, with the compositions listed one by one"""
    for shape, c in (("line", 0), ("circle", 1)):
        for k in range(2, 6):
            for n in range(k + c, 11):
                states, b = by_sets("consecutive", shape, k, n)
                v = n + 1 - c
                parts = Parts(k, v)
                need([n - i - c for i in range(len(b))] == [m for m in range(v - 1, 0, -1) if parts.a(m + 1, v)], f"the range of m, {shape}, {k}, {n}")
                need(len(b) - 1 == n - split(v, k)[0] - c, f"d, {shape}, {k}, {n}")
                for i, value in enumerate(b):
                    m = n - i - c
                    line = k if change == "critical from k" else k + 1
                    every = [f for f in product(range(1, k + 1), repeat=m + 1) if sum(f) == v] if (m + 1) * k < 40 and k ** (m + 1) < 5000 else None
                    if every is not None:
                        need(len(every) == parts.a(m + 1, v), f"a, {shape}, {k}, {n}")
                        need(value == (m + c) * Q(sum(f[0] + f[1] >= line for f in every), len(every)), f"Lemma 2, {shape}, k = {k}, n = {n}, i = {i}")
                    need(value == (m + c) * parts.pi(m, v), f"Lemma 2, {shape}, k = {k}, n = {n}, i = {i}")


def weight(k: int, m: int, v: int) -> tuple[int, int, Q]:
    a, b = v - m, m * (k + 1) + k - v
    return a, b, Q((a - 1) * b, (a - k) * (b + k + 1))


def recursion(change: str = "") -> None:
    """Section 5: (4), (5), (6), (7) and what is said about signs"""
    for k in range(2, 9):
        parts = Parts(k, 7 * k)
        for v in range(1, 7 * k):
            q, _ = split(v, k)
            need(v <= k or parts.pi(q, v) == 1, f"pi_q, {k}, {v}")
            for m in range(max(q, 1), v):
                need(m * parts.pairs(m, v, False) == (v - m) * parts.a(m, v), f"(4), k = {k}, v = {v}, m = {m}")
                need(m * parts.pairs(m, v, True) == (m * (k + 1) + k - v) * parts.a(m, v - k), f"(5), k = {k}, v = {v}, m = {m}")
                if m > v - k:
                    need(parts.pi(m, v) == 0, f"pi = 0, k = {k}, v = {v}, m = {m}")
                if m <= v - k - 1:
                    a, b, kay = weight(k, m, v)
                    if change == "A for A - 1":
                        kay = kay * a / (a - 1)
                    need(b >= m and a > k and parts.a(m, v - k) > 0 and parts.a(m + 1, v - k) > 0 and parts.pi(m, v) > 0, f"signs, {k}, {v}, {m}")
                    f = kay * (1 - parts.pi(m, v - k))
                    need(parts.pi(m + 1, v) == parts.pi(m, v) / (parts.pi(m, v) + f), f"(6), k = {k}, v = {v}, m = {m}")
                    for c in (0, 1):
                        falls = (m + 1 + c) * parts.pi(m + 1, v) <= (m + c) * parts.pi(m, v)
                        need(falls == (parts.pi(m, v) + f >= 1 + Q(1, m + c)), f"(7), k = {k}, v = {v}, m = {m}")


def weights(change: str = "") -> None:
    """Section 6, Lemma 3"""
    for k in range(2, 13):
        for v in range(k + 1, 8 * k):
            q, _ = split(v, k)
            need(q == 1 or q <= v - k - 1, f"the range, {k}, {v}")
            for m in range(q, v - k):
                kay = weight(k, m, v)[2]
                need(m + 1 > v - k - 1 or weight(k, m + 1, v)[2] >= kay, f"Lemma 3 (a), k = {k}, v = {v}, m = {m}")
                bound = (k + 1) * (m + 1) + k - (0 if change == "(8) with k" else 1)
                need((kay >= 1) == (2 * v <= bound), f"Lemma 3 (b), k = {k}, v = {v}, m = {m}")
            if (q >= 2 or change == "q = 1 too") and q <= v - k - 1:
                need(weight(k, q, v)[2] <= 1, f"Lemma 3 (c), k = {k}, v = {v}")


def steps(change: str = "") -> None:
    """Section 7, Lemmas 4 and 5, with the inequalities of the proofs, for every v, not only for good ones"""
    used = {"i": 0, "ii": 0, "down": 0}
    for k in range(2, 12):
        parts = Parts(k, 7 * k)
        for v, c in product(range(k + 1, 7 * k), (0, 1)):
            q, _ = split(v, k)
            for m in range(q, v - k - 1):
                e = m + c
                pi, below, below1 = parts.pi(m, v), parts.pi(m, v - k), parts.pi(m + 1, v - k)
                kay, kay1 = weight(k, m, v)[2], weight(k, m + 1, v)[2]
                f, f1 = kay * (1 - below), kay1 * (1 - below1)
                if pi + f < 1 + Q(1, e) and change != "without (7)":
                    continue
                if (e + 1) * below1 > e * below:
                    continue
                first, second = kay1 >= 1, m == q and kay1 * (1 + 1 / kay) >= 2
                if not first and not second:
                    continue
                used["i"] += first
                used["ii"] += second and not first
                where = f"Lemma 4, k = {k}, v = {v}, c = {c}, m = {m}"
                rest = e * (1 - below)
                need(e * f == kay * rest and (e + 1) * f1 >= kay1 * (1 + rest) >= 1 + e * f, f"{where}, the claim")
                need(parts.pi(m + 1, v) >= 1 - e * f / (e + 1), f"{where}, pi_(m+1)")
                need(parts.pi(m + 1, v) + f1 >= 1 + Q(1, e + 1), where)
            if q >= 2:
                if change == "upwards":
                    need(good(parts, v, c) or not good(parts, v - k, c), f"Lemma 5 upwards, k = {k}, v = {v}, c = {c}")
                if good(parts, v, c):
                    used["down"] += 1
                    need(good(parts, v - k, c), f"Lemma 5, k = {k}, v = {v}, c = {c}")
    need(change != "" or all(used.values()), f"a case without a test: {used}")


def on_list(q: int, x: int, k: int, c: int, change: str = "") -> bool:
    """(9) and (10)"""
    if c == 0:
        return g_of(q, x, k) <= x + (q + 1) ** 2 * k + (q if change == "(9) with q" else q + 1)
    return g_of(q, x, k) <= (q + 1) * (q + 2) * k


def explicit(change: str = "") -> None:
    """Section 8, Lemma 6 and the list"""
    for k in range(2, 21):
        parts = Parts(k, 9 * k, 11)
        for v in range(k + 1, 9 * k + 1):
            q, s = split(v, k)
            x = k - s
            choose = times([Q(x + j, j) for j in range(1, q + 1)])
            need(parts.a(q + 1, v) == choose, f"a_(q+1)(v), {k}, {v}")
            need(parts.a(q + 1, v - k) == times([Q(x + k + j, j) for j in range(1, q + 1)]) - (q + 1) * choose, f"a_(q+1)(v - k), {k}, {v}")
            for c in (0, 1):
                here = good(parts, v, c)
                need(here == on_list(q, x, k, c, change), f"(9), (10), k = {k}, v = {v}, c = {c}")
                if v - c + 1 > k:  # n >= k
                    need(here == listed("consecutive", "circle" if c else "line", v - 1 + c, k), f"Theorem 2, k = {k}, v = {v}, c = {c}")
            need(x == 0 or g_of(q, x, k) < g_of(q, x - 1, k), f"G_{q} falls, k = {k}, x = {x}")
            need(good(parts, v, 1) or not good(parts, v, 0), f"good in a line, not in a circle, {k}, {v}")
    for k in range(2, 60):  # the displayed values
        end = k - 1
        need(g_of(1, end, k) == 2 * (2 * k + 1) <= 5 * k + 1 and g_of(2, end, k) == 4 * (2 * k + 1) <= 10 * k + 2, f"G_1, G_2, {k}")
        need(g_of(3, end, k) == 16 * k + Q(12, k + 2) <= 17 * k + 3, f"G_3, {k}")
        g4, g5 = g_of(4, end, k), g_of(5, end, k)
        need(g4 == Q(8 * (2 * k + 1) * (2 * k + 3), k + 3) and g5 == g4 * Q(2 * k + 5, k + 4), f"G_4, G_5, {k}")
        need((26 * k + 4 - g4) * (k + 3) == -6 * (k - 1) * (k - 2) and (30 * k - g4) * (k + 3) == -2 * (k - 1) * (k - 12), f"q = 4, s = 1, {k}")
        need((g_of(4, k - 2, k) - 30 * k) * (k - 1) * (k + 2) == 2 * k**3 + 18 * k**2 + 52 * k - 12 > 0, f"q = 4, s = 2, {k}")
        need((g5 - 42 * k) * (k + 3) * (k + 4) == (k - 1) * (k - 2) * (22 * k + 60), f"q = 5, {k}")
        need((g_of(3, k - 2, k) <= 17 * k + 2) == (k * k - 15 * k + 2 >= 0) == (k >= 15), f"q = 3, s = 2, {k}")
    need(g_of(5, 1, 2) == 84 > 79 and g_of(6, 1, 2) == 120 > 112, "q = 5 and 6, k = 2")


def induction(change: str = "") -> None:
    """Section 9: the case distinction, and that good means nonincreasing"""
    for k in range(4, 60):
        x = Q(k - 3, 2)
        need(g_of(2, x, k) == Q(3 * (9 * k * k - 1), 2 * (k - 1)) > Q(27 * (k + 1), 2) > 12 * k, f"q = 2, {k}")
    # times the denominators, both sides of (11) have degree at most 4 in u and in w, so equality on this grid proves the identity
    for u, w in list(product(range(8), repeat=2))[1:]:
        s, k = 1 + u, 1 + u + w
        three, four = weight(k, 3, 3 * k + s)[2], weight(k, 4, 3 * k + s)[2]
        top = 12 * u**4 + 33 * u**3 * w + 38 * u**2 * w**2 + 23 * u * w**3 + 6 * w**4 + 21 * u**3 + 68 * u**2 * w + 80 * u * w**2 + 31 * w**3
        top += 42 * u**2 + 102 * u * w + (55 if change == "55 w^2" else 56) * w**2 + 33 * u + 31 * w
        bottom = (3 * u + 2 * w) * (u + 2 * w + 5) * (2 * u + 3 * w + 7) * (3 * u + 2 * w - 1)
        need(four * (1 + three) - 2 * three == Q(top, bottom) > 0, f"(11), u = {u}, w = {w}")
    for k in range(2, 40):
        four, five = weight(k, 4, 4 * k + 1)[2], weight(k, 5, 4 * k + 1)[2]
        need(four == Q(2 * (k + 3), 3 * (k + 2)) and five == Q((4 * k - 5) * (2 * k + 4), (3 * k - 4) * (3 * k + 5)), f"K_4, K_5, {k}")
        need(five * (1 + 1 / four) - 2 == Q(2 * k**3 + 3 * k**2 + 8 * k, (3 * k - 4) * (3 * k + 5) * (k + 3)), f"q = 4, {k}")
    for k in range(2, 15):
        parts = Parts(k, 6 * k + 2)
        for v, c in product(range(k + 1, 6 * k + 3), (0, 1)):
            q, s = split(v, k)
            values = [(m + c) * parts.pi(m, v) for m in range(q, v)]
            here = good(parts, v, c)
            need(here == all(x >= y for x, y in pairwise(values)), f"Proposition, k = {k}, v = {v}, c = {c}")
            if here and q <= v - k - 1:
                need(q not in (2, 3) or 2 * s <= k + 3, f"s <= (k + 3)/2, {k}, {v}")
                for m in range(q, v - k - 1):  # which case of Lemma 4 is used
                    first = weight(k, m + 1, v)[2] >= 1
                    need(first or (m == q and q in (3, 4)), f"the cases, k = {k}, v = {v}, m = {m}")


def largest(change: str = "") -> None:
    """Corollary 1"""
    for k in [*range(2, 41), 100, 1000]:
        parts = Parts(k, 6 * k + 2, 8) if k <= 100 else Parts(k, 4 * k + 2, 6)
        for c in (0, 1):
            top = max(v for v in range(3 * k + 1 if k > 2 else k + 1, parts.most + 1) if good(parts, v, c)) - 1 + c
            if c == 0:
                wanted = 8 if k == 2 else 3 * k + max(r for r in range(k) if g_of(3, k - 1 - r, k) <= 17 * k + 3 - r)
                need(not 3 <= k <= (15 if change == "3k up to 15" else 14) or wanted == 3 * k, f"3k, {k}")
            else:
                wanted = 11 if k == 2 else 4 * k + 1 if k <= 12 else 3 * k + max(s for s in range(1, k + 1) if g_of(3, k - s, k) <= 20 * k)
            need(top == wanted, f"Corollary 1, k = {k}, c = {c}: {top}")
            if k == 100:
                need(top == (319 if c else 305), "k = 100")
            if k == 1000:
                need(top == (3184 if c else 3054), "k = 1000")
    # the two roots, to four places: 3.0543 and 3.1835
    ends: list[tuple[Callable[[Q], Q], Q]] = [(lambda t: 12 * t**3 - 6 * t**2 - 4 * t - 1, Q(9457, 10000)), (lambda t: 20 * t**3 - (1 + t) ** 4, Q(8165, 10000))]
    for poly, root in ends:
        need(poly(root - Q(1, 10000)) < 0 < poly(root + Q(1, 10000)), f"the root {root}")


# --- the five conjectures of 1995 ------------------------------------------------------------------------------------------------------


def working_sets(shape: str, k: int, most: int) -> Iterator[tuple[int, list[int]]]:
    """n and N_0, ..., N_d of the consecutive-k-out-of-n:F system, for n = k, ..., most, from the definition: the parts are read one by one.

    The numbers for 0, 1, 2, ... failed parts are packed into one integer, most + 1 bits for each of them."""
    bits = most + 1
    # reading[m][s]: m parts behind a working part or behind the start, no k failed ones in a row, the last s of them failed
    reading = [[1] + [0] * (k - 1)]
    for _ in range(most):
        old = reading[-1]
        reading.append([sum(old)] + [x << bits for x in old[:-1]])
    for n in range(k, most + 1):
        if shape == "line":
            packed = sum(reading[n])
        else:  # `before` failed parts, a working part, the other parts; the run at the end goes on in the run at the start
            packed = sum(sum(reading[n - 1 - before][: k - before]) << (bits * before) for before in range(k))
        out = []
        while packed:
            out.append(packed & ((1 << bits) - 1))
            packed >>= bits
        yield n, out


def keeps(states: list[int], n: int) -> bool:
    """Does the system preserve IFR? By (2) and (3), without the rule that is to be tested."""
    after = [*states[1:], 0]
    c = [(n - i) * x - (i + 1) * y for i, (x, y) in enumerate(zip(states, after))]
    if all(c[i + 1] * states[i] >= c[i] * states[i + 1] for i in range(len(c) - 1)):
        return True
    for e in range(40):  # a point z = 2^e at which C/M falls
        m0 = sum(x << (e * i) for i, x in enumerate(states))
        m1 = sum(i * x << (e * i) for i, x in enumerate(states))
        c0 = sum(x << (e * i) for i, x in enumerate(c))
        c1 = sum(i * x << (e * i) for i, x in enumerate(c))
        if c1 * m0 < c0 * m1:
            return False
    raise Wrong(f"not decided: n = {n}, N = {states}")


def place(shape: str, n: int, k: int) -> tuple[int, int]:
    """q and r as in the paper of 1995: n = kq + r in a line, n = kq - r in a circle"""
    q = n // k if shape == "line" else -(-n // k)
    return q, abs(n - k * q)


def old_conjectures(change: str = "") -> None:
    """Corollary 3, and the lists for k = 4 and 5 that the paper of 1995 proves"""
    printed = {
        (4, "line"): [4, 5, 8, 12],
        (4, "circle"): [4, 5, 6, 7, 9, 10, 13, 17],
        (5, "line"): [5, 6, 7, 10, 11, 15],
        (5, "circle"): [5, 6, 7, 8, 9, 11, 12, 13, 16, 17, 21],
    }
    for k, shape in product(range(2, 17), ("line", "circle")):
        line = shape == "line"
        kept: dict[tuple[int, int], bool] = {}
        for n, states in working_sets(shape, k, 7 * k + (k - 1 if line else 0)):
            name = f"{shape}, k = {k}, n = {n}"
            need(n > 9 or states == by_sets("consecutive", shape, k, n)[0], f"the two counts, {name}")
            q, r = place(shape, n, k)
            need(0 <= r < k and len(states) - 1 == n - q, f"q is the least number of working parts, {name}")
            kept[q, r] = keeps(states, n)
            delta = states[n - q - 1] - (n - q) * states[n - q]
            need(kept[q, r] == (delta < 0 if change == "5 with Delta >= 0" else delta <= 0), f"conjecture 5, {name}")
            need(kept[q, r] == listed("consecutive", shape, n, k), f"Theorem 2, {name}")
        sizes = [k * q + r if line else k * q - r for (q, r), yes in kept.items() if yes]
        need(sorted(sizes) == printed.get((k, shape), sorted(sizes)), f"the list of 1995, {shape}, k = {k}")
        # 3 and 4: from a system that preserves IFR to every one with a smaller or equal q and, in a line, a smaller, in a circle, a larger r
        smaller = line or change == "4 like 3"
        for (q, r), (q0, r0) in product(kept, [pair for pair, yes in kept.items() if yes]):
            if q <= q0 and (r <= r0 if smaller else r >= r0):
                need(kept[q, r], f"conjectures 3 and 4, {shape}, k = {k}: ({q0}, {r0}) but not ({q}, {r})")
        least = [max((q + 1 for (q, s), yes in kept.items() if yes and s == r), default=1) for r in range(k)]
        if line:
            need(k == 2 and change != "1 for k = 2 too" or max(least) == least[0] == 4, f"conjecture 1, k = {k}: {least}")
        elif k > 2:
            last = 4 if change == "2 as printed" else 5
            need(max(least) <= 6 if k < 13 else max(least) <= last, f"conjecture 2, k = {k}: {least}")
            need([r for r in range(k) if least[r] == 6] == ([k - 1] if k < 13 else []), f"q(k, r) = 6, k = {k}")
        need(k > 2 or least == ([5, 1] if line else [3, 7]), f"k = 2, {shape}: {least}")
    for k in range(13, 31):  # circle, q = 4 and 5: where the second half of conjecture 2 fails
        end = g_of(3, k - 1, k)
        need(end == Q(4 * (2 * k + 1) * (2 * k + 3), k + 2) <= 20 * k, f"G_3(k - 1), k = {k}")
        for n, states in working_sets("circle", k, 5 * k):
            q, r = place("circle", n, k)
            if q >= 4:
                need(keeps(states, n) == (q == 4 and g_of(3, r, k) <= 20 * k), f"C({n}, {k})")
                need(n != 3 * k + 1 or keeps(states, n), f"C(3k + 1, k), k = {k}")


# --- the sister system -----------------------------------------------------------------------------------------------------------------


def spread(shape: str, k: int, n: int) -> list[int]:
    """N_0, ..., N_d for "within": place the failed parts one after another, neighbours at a distance of at least k"""
    # ways[m]: ways to put the last of i failed parts on the place m, the first one being on place 0
    out = [1, n]
    ways = [1] + [0] * (n - 1)
    free = [1] * n  # line: the last of i parts on place m, the first anywhere
    while True:
        ways = [sum(ways[: m - k + 1]) if m >= k else 0 for m in range(n)]
        free = [sum(free[: m - k + 1]) if m >= k else 0 for m in range(n)]
        # circle: n places for a marked failed part, the last one at least k before it; each set is counted once for every failed part
        count = sum(free) if shape == "line" else Q(n * sum(ways[: n - k + 1]), len(out))
        if count == 0:
            return out
        need(count == int(count), "a count that is not whole")
        out.append(int(count))


def jet(numbers: list[tuple[Q, int]], under: list[tuple[Q, int]]) -> list[Q]:
    """Taylor coefficients up to order 2 of the product of (x + slope t) over numbers, divided by the one over under"""
    out = [Q(1), Q(0), Q(0)]
    for x, by in numbers:
        out = [out[0] * x, out[1] * x + out[0] * by, out[2] * x + out[1] * by]
    for x, by in under:
        one = out[0] / x
        two = (out[1] - one * by) / x
        out = [one, two, (out[2] - two * by) / x]
    return out


def sister(change: str = "") -> None:
    """Section 11: Lemmas 7 and 8, Theorem 3"""
    for shape in ("line", "circle"):
        for k in range(2, 7):
            for n in range(k, 11):
                need(spread(shape, k, n) == by_sets("within", shape, k, n)[0], f"N, {shape}, k = {k}, n = {n}")
        for k in range(2, 13):
            for n in range(k, 9 * k + 5):
                name = f"{shape}, k = {k}, n = {n}"
                states = spread(shape, k, n)
                d, rest = divmod(n + k - 1 if shape == "line" else n, k)
                need(d == len(states) - 1, f"d, {name}")
                g = [Q((i + 1) * states[i + 1], states[i]) for i in range(d)] + [Q(0)]
                first = 0 if shape == "line" else 1
                for i in range(first, d + 1):
                    z = (n + k - 1 if shape == "line" else n) - k * i
                    y = z + i
                    need((z < k) == (i == d), f"z, {name}")
                    if z >= k:
                        under = [y - j for j in range(k - 1)] if shape == "line" else [y - j for j in range(1, k)]
                        need(g[i] == times([z - j for j in range(k)]) / times(under), f"(12), (13), {name}, i = {i}")
                need(shape == "line" or g[0] == n, f"g_0, {name}")
                b = [n - i - g[i] for i in range(d + 1)]
                jumps = [y - x for x, y in pairwise(b)]
                need(all(x >= y for x, y in pairwise(jumps[first:])) and jumps[0] >= 0, f"Lemma 8, {name}")
                rises = min(jumps) >= 0
                need(rises == (jumps[-1] >= 0) == (states[d - 1] <= d * states[d]) == listed("within", shape, n, k, change), f"Theorem 3, {name}")
                if d >= 2:
                    y = rest + k + d - 1
                    under = [y - j for j in range(k - 1)] if shape == "line" else [y - j for j in range(1, k)]
                    need(g[d - 1] == times([rest + j for j in range(1, k + 1)]) / times(under), f"g_(d-1), {name}")
                if k < 6 and n <= 5 * k and d >= 2:
                    turn = turning(states, b)
                    poly = Poly([int(x) for x in reversed([t * times(states) for t in turn])], symbols("z"))
                    turns = len([r for r, times_ in poly.real_roots(multiple=False) if r > 0 and times_ % 2])
                    need(turns == (0 if rises else 1), f"one turn of the failure rate, {name}")


def convex(change: str = "") -> None:
    """Lemma 7 at points that need not be whole: the derivatives of g from its Taylor coefficients"""
    for shape in ("line", "circle"):
        for k in range(2, 9):
            for i in (Q(0), Q(1, 3), Q(1), Q(5, 2), Q(4), Q(11)):
                if shape == "circle" and i < 1:
                    continue
                for more in (Q(1, 9), Q(1), Q(7, 2), Q(20)):
                    z = k - 1 + more
                    y = z + i
                    under = [y - j for j in range(k - 1)] if shape == "line" else [y - j for j in range(1, k)]
                    g = jet([(z - j, -k) for j in range(k)], [(x, -(k - 1)) for x in under])
                    s, t = [1 / (z - j) for j in range(k)], [1 / x for x in under]
                    s1, s2, t1, t2 = sum(s), sum(x * x for x in s), sum(t), sum(x * x for x in t)
                    name = f"{shape}, k = {k}, i = {i}, z = {z}"
                    c = k - 1
                    need(all(0 < x <= w for x, w in zip(t, s)), f"t <= s, {name}")
                    need(g[1] / g[0] == -k * s1 + c * t1 < 0, f"(14), {name}")
                    square = c if change == "c for c^2" else c * c
                    e = (k * s1 - c * t1) ** 2 - k * k * s2 + square * t2
                    need(2 * g[2] / g[0] == e, f"(15), {name}")
                    need(all(k * s1 - c * t1 - c * x >= t1 + s[-1] > 0 for x in t), f"E falls in t, {name}")
                    u1, u2 = sum(s[:-1]), sum(x * x for x in s[:-1])
                    low = u1**2 + 2 * k * s[-1] * u1 - (2 * k - 1) * u2
                    need((k * s1 - c * u1) ** 2 - k * k * s2 + c * c * u2 == low, f"E at t = s, {name}")
                    need(e >= low >= u1**2 + s[-1] * u1 > 0, f"E > 0, {name}")


def largest_sister(change: str = "") -> None:
    """Corollary 2"""
    for k in [*range(2, 41), 100]:
        d = 1
        while times(range(k + d + 1, 2 * k + d)) <= times(range(k, 2 * k)):
            d += 1
        line = max(n for n in range(k, 14 * k) if listed("within", "line", n, k))
        circle = max(n for n in range(k, 14 * k) if listed("within", "circle", n, k))
        need(line == k * d and circle == k * (d + (1 if change == "D + 1" else 2)) - 1, f"Corollary 2, k = {k}")
        if k in (2, 3, 10, 100):
            need((line, circle) == {2: (8, 11), 3: (12, 17), 10: (50, 69), 100: (700, 899)}[k], f"the values, k = {k}")


SECTIONS: dict[str, tuple[Callable[[str], None], list[str]]] = {
    "(1), (2), (3), Lemma 1 and the theorems for small n": (reduction, ["i for i + 1", "without (8, 2)", "one step too far"]),
    "Lemma 2": (compositions, ["critical from k"]),
    "(4) to (7)": (recursion, ["A for A - 1"]),
    "Lemma 3": (weights, ["(8) with k", "q = 1 too"]),
    "Lemmas 4 and 5": (steps, ["without (7)", "upwards"]),
    "Lemma 6 and the list": (explicit, ["(9) with q"]),
    "(11) and the induction": (induction, ["55 w^2"]),
    "Corollary 1": (largest, ["3k up to 15"]),
    "Corollary 3": (old_conjectures, ["1 for k = 2 too", "2 as printed", "4 like 3", "5 with Delta >= 0"]),
    "Lemma 7": (convex, ["c for c^2"]),
    "(12), (13), Lemma 8 and Theorem 3": (sister, ["one step too far"]),
    "Corollary 2": (largest_sister, ["D + 1"]),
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
                section("")
            except Wrong as error:
                print(f"FAIL {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
