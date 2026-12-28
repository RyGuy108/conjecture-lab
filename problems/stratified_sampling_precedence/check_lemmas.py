"""Test the steps of PROOF.md on examples, from the definitions.

Run from the repo root: uv run python problems/stratified_sampling_precedence/check_lemmas.py [--self-test]

This proves nothing; it looks for mistakes. Laws of sums are computed by adding one trial after the other, with fractions. Only sections 4
and the number Delta_r in section 5 use floating-point numbers. --self-test puts wrong statements in and expects each to be noticed.
"""

from __future__ import annotations

import cmath
import math
import random
import sys
from fractions import Fraction

Law = list[Fraction]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def law_of(rates: list[Fraction]) -> Law:
    law = [Fraction(1)]
    for x in rates:
        law = [(law[j] if j < len(law) else 0) * (1 - x) + (law[j - 1] if j else 0) * x for j in range(len(law) + 1)]
    return law


def at(law: Law, j: int) -> Fraction:
    return law[j] if 0 <= j < len(law) else Fraction(0)


def advantage(x: Law, y: Law) -> Fraction:
    """P(X > Y) - P(X < Y) for independent X and Y."""
    return sum((p * q * ((i > j) - (i < j)) for i, p in enumerate(x) for j, q in enumerate(y)), Fraction(0))


def against_mean(rates: list[Fraction]) -> Fraction:
    m = sum(rates) / len(rates)
    return advantage(law_of(rates), law_of([m] * len(rates)))


def some_rate(rng: random.Random, top: Fraction = Fraction(1)) -> Fraction:
    d = rng.choice([4, 7, 12, 30])
    return top * Fraction(rng.randint(0, d), d)


def section_1(change: str = "") -> None:
    rng = random.Random(1)
    for _ in range(700):
        n = rng.randint(1, 9)
        rates = [some_rate(rng) for _ in range(n)]
        p, mean = law_of(rates), sum(rates)
        for j in range(1, n):
            extra = Fraction(1, 4) if change == "stronger Newton" else 0
            need(p[j] ** 2 >= (1 + Fraction(1, j) + extra) * (1 + Fraction(1, n - j)) * p[j - 1] * p[j + 1], "(N)")
        shift = 1 if change == "Darroch one lower" else 0
        for r in range(-1, n + 2):
            need(mean < r - shift or at(p, r) >= at(p, r - 1), "(D), mean >= r")
            need(mean > r + shift or at(p, r) >= at(p, r + 1), "(D), mean <= r")
        # (M): raise the first rate
        w, higher = law_of(rates[1:]), rates[0] + (1 - rates[0]) * Fraction(rng.randint(1, 5), 5)
        q = law_of([higher, *rates[1:]])
        for k in range(1, n + 1):
            if at(p, k - 1) and at(q, k - 1):
                before, after = at(p, k + 1) / at(p, k - 1), at(q, k + 1) / at(q, k - 1)
                strict = higher > rates[0] and at(w, k - 1) and at(w, k)
                need(after > before if strict else after >= before, "(M)")


def lemma_4_case(k: int, big: int, u: int, c: Fraction, y: Fraction, change: str) -> str:
    """All steps of the proof of Lemma 4 for a sum with mean k; returns the case."""
    rates = [c] * big + [y] * u
    p, n = law_of(rates), big + u
    need(sum(rates) == k and k < n <= 2 * k and 0 < c < 1 and 0 <= y <= c, "Lemma 4: example")
    need(p[k + 1] >= p[k - 1], "Lemma 4")
    e = 2 * k - n
    a, b = c / (1 - c), y / (1 - y)
    w, s = a * b, a + b
    for j in range(n + 1):
        factor = n - j if change == "coefficient in (1)" else n + 1 - j
        need((j + 1) * at(p, j + 1) == (big * a + u * b - s * j) * p[j] + w * factor * at(p, j - 1), "(1)")
    cap = big * a + u * b - s * k
    need(cap == k * (1 - w) + (0 if change == "e in (2)" else e * w), "(2)")
    r = p[k] / p[k - 1]
    need(r >= 1, "R >= 1")
    need((p[k + 1] >= p[k - 1]) == (cap * (r - 1) >= 1 - w), "(3)")
    need((k + 1) * (p[k + 1] / p[k - 1] - 1) == cap * (r - 1) - (1 - w), "(3), exact form")
    without = [law_of(rates[:i] + rates[i + 1 :])[k - 1] for i in range(n)]
    need(k * p[k] == sum(x * q for x, q in zip(rates, without, strict=True)), "successes")
    need((n - k + 1) * p[k - 1] == sum((1 - x) * q for x, q in zip(rates, without, strict=True)), "failures")
    left = k * ((n - k) * p[k] - (n - k + 1) * p[k - 1])
    need(left == sum((n * x - k) * q for x, q in zip(rates, without, strict=True)), "(4)")
    if u:
        rest = law_of(rates[1:-1])
        need(left == big * (n * c - k) * (without[0] - without[-1]), "(4), two values")
        need(without[0] - without[-1] == (c - y) * (at(rest, k - 1) - at(rest, k - 2)), "P_c - P_y")
    need((w < 1) == (c + y < 1), "w < 1 means c + y < 1")
    if w >= 1 and cap >= 0:
        return "w >= 1, K >= 0"
    if w < 1:
        need(r >= 1 + Fraction(1, n - k) >= 1 + Fraction(1, k), "case w < 1")
        return "w < 1"
    z = -cap
    need(e >= 1 and 0 < z <= e * b and k * (w - 1) == z + e * w, "(5) and Z <= eb")
    if k >= 2:
        need(p[k - 2] / p[k - 1] <= Fraction((k - 1) * (n - k + 1), k * (n - k + 2)) / r, "use of (N)")
    need(k * r == cap + s + w * (n + 2 - k) * at(p, k - 2) / p[k - 1], "(1) for j = k - 1")

    def q_of(x: Fraction) -> Fraction:
        return k * x**2 - (cap + s) * x - w * (k - 1) * (k + 1 - e) / k

    star = 1 + (w - 1) / z
    need(q_of(r) <= 0 and q_of(Fraction(0)) <= 0 < q_of(star) and r < star, "Q")
    need(w * (k - e) == k + z and Fraction((k - 1) * (k + 1 - e), k) == k - e + Fraction(e - 1, k), "before (6)")
    first = 2 * e * w - z * (s - 2)
    second = (w - 1) * (1 + e * w / z - s)
    third = z * (w - 1) * (z + w) / (z + e * w)
    need(z * q_of(star) == first + second + third, "(6)")
    ell = z / (e * b)
    need(0 < ell <= 1 and s * s >= 4 * w and first >= 2 * e * a * b - e * b * (a + b - 2) == e * b * (a - b + 2) > 0, "first bracket")
    need(third == (w - 1) * ell * b * (ell * e + a) / (ell + a) >= (w - 1) * ell * b, "last term")
    need(e * w / z == a / ell and second + third >= (w - 1) * (1 + (1 - ell) * (a / ell - b)) > 0, "last two terms")
    return "w > 1, K < 0"


def section_2(change: str = "") -> None:
    rng = random.Random(2)
    seen: dict[str, int] = {}
    for k in range(1, 9):
        for big in range(k, 2 * k + 1):
            for u in range(2 * k - big + 1):
                if big + u <= k:
                    continue
                low, high = Fraction(k, big + u), min(Fraction(k, big), Fraction(1))
                for step in range(6):
                    c = low + (high - low) * Fraction(step, 5)
                    if c < 1 and (u or c * big == k):
                        case = lemma_4_case(k, big, u, c, (k - big * c) / u if u else Fraction(0), change)
                        seen[case] = seen.get(case, 0) + 1
    need(len(seen) == 3 and min(seen.values()) >= 20, f"all three cases must occur: {seen}")
    # Lemma 5; the last example has a rate above c, and a mean above k = 2
    for _ in range(1500):
        k, c = rng.randint(1, 6), some_rate(rng)
        rates = [c] * (k + 1) + [some_rate(rng, c) for _ in range(k - 1)]
        if sum(rates) >= k:
            p = law_of(rates)
            need(p[k + 1] > p[k - 1] if c < 1 and sum(rates) > k else p[k + 1] >= p[k - 1], "Lemma 5")
    p = law_of([Fraction(34, 100)] * 3 + [Fraction(1)])
    if change == "Lemma 5 without the cap c":
        need(p[3] >= p[1], "Lemma 5")
    need(p[3] < p[1], "the cap c is needed in Lemma 5")


def rates_with_condition(rng: random.Random, top: Fraction) -> list[Fraction]:
    """Rates with max + mean <= top, not all equal."""
    while True:
        rates = [some_rate(rng, top) for _ in range(rng.randint(2, 7))]
        if len(set(rates)) > 1 and max(rates) + sum(rates) / len(rates) <= top:
            return rates


def section_3(change: str = "") -> None:
    rng = random.Random(3)
    for _ in range(300):
        # (7): g with a fixed law of Y is a polynomial in the first two rates
        rest = [some_rate(rng) for _ in range(rng.randint(0, 5))]
        n = len(rest) + 2
        y = law_of([some_rate(rng)] * n)
        value = {(i, j): advantage(law_of([Fraction(i), Fraction(j), *rest]), y) for i in (0, 1) for j in (0, 1)}
        second = value[1, 1] - value[1, 0] - value[0, 1] + value[0, 0]
        w = law_of(rest)
        gap = 1 if change == "(7)" else 2
        need(second == sum(w[j] * (at(y, j + gap) - at(y, j)) for j in range(n - 1)), "(7)")
        t1, t2 = some_rate(rng), some_rate(rng)
        need(advantage(law_of([t1, t2, *rest]), y) == value[0, 0] + (value[1, 0] - value[0, 0]) * (t1 + t2) + second * t1 * t2, "Lemma 6")
    for _ in range(500):
        rates = sorted(rates_with_condition(rng, Fraction(11, 10) if change == "max + mean <= 11/10" else Fraction(1)))
        n, m, g = len(rates), sum(rates) / len(rates), against_mean(rates)
        need(g > 0, "Theorem 1")
        need(against_mean([1 - x for x in rates]) == -g, "Theorem 1, second part")
        k, s = n - 1, law_of([1 - m] * n + rates[1:-1])
        need(sum([1 - m] * n + rates[1:-1]) == n - rates[0] - rates[-1] > k, "mean of S")
        need(at(s, k - 1) < at(s, k + 1), "C < 0")
        # one step of averaging
        mid = (rates[0] + rates[-1]) / 2
        after = [mid, mid, *rates[1:-1]]
        need(against_mean(after) < g and max(after) <= rates[-1], "averaging")
        drop = sum((x - m) ** 2 for x in rates) - sum((x - m) ** 2 for x in after)
        need(drop == (rates[-1] - rates[0]) ** 2 / 2 and drop * 2 * n >= sum((x - m) ** 2 for x in rates), "size of a step")


def section_4(change: str = "") -> None:
    def cumulant(p: Fraction) -> Fraction:
        return sum((q * (j - p) ** 3 for j, q in enumerate(law_of([p]))), Fraction(0))

    rng = random.Random(4)
    for _ in range(200):
        c, t = some_rate(rng), some_rate(rng)
        need(cumulant(t) == t * (1 - t) * (1 - 2 * t), "third cumulant")
        # the derivative of a cubic polynomial from central differences
        slope = (8 * (cumulant(t + 1) - cumulant(t - 1)) - (cumulant(t + 2) - cumulant(t - 2))) / 12
        need(cumulant(c) - cumulant(t) - (c - t) * slope == (c - t) ** 2 * (2 * c + 4 * t - 3), "(9)")
    # (8) by the midpoint rule, which is exact enough for trigonometric polynomials of small degree
    for rates in ([0.9, 0.35, 0.35], [1.0, 0.3, 0.3, 0.3, 0.3], [0.2, 0.7]):
        n, m = len(rates), sum(rates) / len(rates)
        g = float(advantage(law_of([Fraction(x) for x in rates]), law_of([Fraction(m)] * n)))
        points, total = 4000, 0.0
        for i in range(points):
            v = math.pi * (i + 0.5) / points
            f = math.prod(1 - x + x * cmath.exp(1j * v) for x in rates) * (1 - m + m * cmath.exp(-1j * v)) ** n
            total += f.imag / math.tan(v / 2) / points
        need(abs(total - g) < 1e-5, "(8)")
    # (10) on the vectors c, t, ..., t; the integral is sqrt(pi)/4 (t(1-t))^(-3/2)
    for c, t in ((Fraction(1), Fraction(3, 10)), (Fraction(9, 10), Fraction(35, 100)), (Fraction(3, 5), Fraction(1, 2))):
        need(c + 2 * t > Fraction(3, 2), "Theorem 2: example")
        size = float((c - t) ** 2 * (2 * c + 4 * t - 3))
        wrong = 2 if change == "(10)" else 1
        limit = -wrong * size / (3 * math.pi) * math.sqrt(math.pi) / 4 * float(t * (1 - t)) ** -1.5
        errors = []
        for n in (100, 400, 1600):
            m = float(t + (c - t) / n)
            y = [math.exp(math.lgamma(n + 1) - math.lgamma(j + 1) - math.lgamma(n - j + 1) + j * math.log(m) + (n - j) * math.log(1 - m)) for j in range(n + 1)]
            tt = float(t)
            one = [math.exp(math.lgamma(n) - math.lgamma(j + 1) - math.lgamma(n - j) + j * math.log(tt) + (n - 1 - j) * math.log(1 - tt)) for j in range(n)]
            x = [(one[j] if j < n else 0) * (1 - float(c)) + (one[j - 1] if j else 0) * float(c) for j in range(n + 1)]
            below, g = 0.0, 0.0
            for j in range(n + 1):
                g += x[j] * (2 * below + y[j] - 1)
                below += y[j]
            errors.append(abs(g * n**1.5 / limit - 1))
        need(errors[2] < 0.02 and errors[2] < errors[1] < errors[0], f"(10): {errors}")


def kleiner_delta(r: int) -> float:
    """The least E F - r over the sums F = l + Bin(m, q) with P(F = r) = P(F = r+2), directly from the binomial law; at most 1."""
    best = 1.0
    for shift in range(r + 1):
        s = r - shift
        for m in range(s + 2, s + 40):
            odds = math.sqrt(math.comb(m, s) / math.comb(m, s + 2))
            best = min(best, shift + m * odds / (1 + odds) - r)
    return best


def section_5(change: str = "") -> None:
    rng = random.Random(5)
    top = Fraction(7, 10) if change == "Proposition 3 with 7/10" else Fraction(1, 2)
    for _ in range(400):
        rates = sorted(rates_with_condition(rng, top))
        n, m = len(rates), sum(rates) / len(rates)
        k = n - 1
        f = law_of([m] * n + [1 - x for x in rates[1:-1]])  # failures in the 2k trials
        mean = sum(j * q for j, q in enumerate(f))
        need(mean == k - 1 + rates[0] + rates[-1], "mean of F")
        coin = law_of([Fraction(1, 2), m, *[m] * k, *[1 - x for x in rates[1:-1]]])
        need(at(coin, k + 1) - at(coin, k) == (at(f, k + 1) - at(f, k - 1)) / 2, "(11)")
        need(mean + Fraction(1, 2) <= k and at(f, k + 1) <= at(f, k - 1), "C <= 0")
        need(against_mean(rates) >= 0, "Proposition 3")
    deltas = [kleiner_delta(r) for r in range(8)]
    need(abs(deltas[0] - 1) < 1e-9 and all(d > 0.5 for d in deltas) and abs(kleiner_delta(400) - 0.5 - 1 / math.sqrt(800) + 1 / 1600) < 1e-3, "Delta_r")
    for _ in range(300):
        rates = rates_with_condition(rng, Fraction(1))
        if float(max(rates) + sum(rates) / len(rates)) <= deltas[len(rates) - 2]:
            need(against_mean(rates) >= 0, "Kleiner's theorem with averaging")
    # k = 2: a reversal with 1 + Delta_1 < E F < 2
    f = law_of([Fraction(66, 100)] * 3 + [Fraction(0)])
    need(f[3] > f[1] and 1 + deltas[1] < float(Fraction(198, 100)) < 2, "a reversal below k")
    # min + max is not kept by averaging
    start = [Fraction(0), *[Fraction(1, 2)] * 3]
    after = sorted([(start[0] + start[-1]) / 2] * 2 + start[1:-1])
    need(start[0] + start[-1] == Fraction(1, 2) and after[0] + after[-1] == Fraction(3, 4), "the example 0, 1/2, 1/2, 1/2")


SECTIONS = {
    "section 1": (section_1, ["stronger Newton", "Darroch one lower"]),
    "section 2": (section_2, ["coefficient in (1)", "e in (2)", "Lemma 5 without the cap c"]),
    "section 3": (section_3, ["(7)", "max + mean <= 11/10"]),
    "section 4": (section_4, ["(10)"]),
    "section 5": (section_5, ["Proposition 3 with 7/10"]),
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
