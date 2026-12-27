"""Test the numbered statements of PROOF.md on random polygons, computed from the definitions. Not a proof.

    uv run python problems/cyclic_polygon_product/check_lemmas.py               # some seconds
    uv run python problems/cyclic_polygon_product/check_lemmas.py --self-test   # wrong variants must be noticed

Floating point with a tolerance; identities between trigonometric expressions are also checked by computer algebra (sympy).
"""

from __future__ import annotations

import random
import sys
from math import asin, cos, isclose, log, pi, prod, sin, tan
from pathlib import Path

import sympy as sp

sys.path.insert(0, str(Path(__file__).parents[2]))
from problems.cyclic_polygon_product import search  # noqa: E402

EPS = 1e-9


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


def close(x: float, y: float) -> bool:
    return isclose(x, y, rel_tol=1e-9, abs_tol=1e-9)


def polygon(n: int, rng: random.Random, zeros: int = 0) -> list[float]:
    """Angles t_i >= 0 with sum pi, at least three of them positive, in random order."""
    spread = rng.choice([0.3, 1.0, 1.0, 4.0, 20.0])
    parts = [rng.gammavariate(spread, 1) + 1e-6 for _ in range(n - zeros)] + [0.0] * zeros
    rng.shuffle(parts)
    return [x * pi / sum(parts) for x in parts]


def area(t: list[float]) -> float:
    """Shoelace formula for the points on the unit circle with central angles 2 t_i."""
    points, turn = [], 0.0
    for x in t:
        points.append((cos(turn), sin(turn)))
        turn += 2 * x
    return sum(a[0] * b[1] - a[1] * b[0] for a, b in zip(points, points[1:] + points[:1])) / 2


def solve(sides: list[float]) -> tuple[float, list[float]]:
    """Radius and angles t_i of the cyclic polygon with these sides, by bisection."""
    big = max(sides)
    others = list(sides)
    others.remove(big)
    # centre inside: t_i = arcsin(a_i / 2R) for all i; outside: the largest angle is pi minus its arcsin
    inside = sum(asin(min(1.0, a / big)) for a in others) + pi / 2 >= pi
    low, high = 0.0, 1 / big  # x = 1 / (2R)
    for _ in range(200):
        x = (low + high) / 2
        total = sum(asin(a * x) for a in others)
        last = asin(min(1.0, big * x))
        above = total + last > pi if inside else total < last
        low, high = (low, x) if above else (x, high)
    x = (low + high) / 2
    angles = [asin(min(1.0, a * x)) for a in sides]
    if not inside:
        i = sides.index(big)
        angles[i] = pi - angles[i]
    return 1 / (2 * x), angles


def section_1(change: str = "") -> None:
    rng = random.Random(1)
    for k in range(600):
        n = 4 + k % 9
        t = polygon(n, rng, k % 2 if n > 4 else 0)
        sides = [2 * sin(x) for x in t]
        s = sum(sides) / 2
        b = [s - a for a in sides]
        need(min(b) > 0, "sides shorter than half the perimeter")
        t1, t2 = t[0], t[1]
        q, d = t1 + t2, (t1 - t2) / 2
        x = sum(sin(y) for y in t[2:])
        need(close(s, x + 2 * sin(q / 2) * cos(d)), "(3), s")
        need(close(b[0] * b[1], x * x - 4 * cos(q / 2) ** 2 * sin(d) ** 2), "(3), product")
        need(close(area(t), sum(sin(2 * y) for y in t[2:]) / 2 + sin(q) * (1 - 2 * sin(d) ** 2)), "(4)")
        if min(t) > 0.02 and abs(d) > 0.01:
            # Lemma 1 from the side lengths alone, by a central difference
            step, values = 1e-5, []
            for z in (step, -step):
                moved = [sides[0] - z, sides[1] + z, *sides[2:]]
                radius, angles = solve(moved)
                need(abs(sum(angles) - pi) < 1e-7, "solve")
                values.append((moved[0] * moved[1], radius**2 * area(angles)))
            slope = (values[0][1] - values[1][1]) / (values[0][0] - values[1][0])
            expected = tan(q / 2) / (4 if change == "lemma 1" else 2)
            need(abs(slope - expected) < 1e-3 * (1 + expected), f"Lemma 1: {slope} and {expected}")


def section_2(change: str = "") -> None:
    rng = random.Random(2)
    for k in range(3000):
        size = 1 + k % 6
        total = rng.uniform(0.05, pi - 0.05)
        parts = [rng.expovariate(1) for _ in range(size)]
        t = [x * total / sum(parts) for x in parts]
        left = sum(sin(x) for x in t) ** 2
        right = tan(total / 2) * (sum(sin(2 * x) for x in t) / 2 + (0.98 if change == "lemma 2" else 1) * sin(total))
        need(left <= right + EPS, f"Lemma 2, {t}")
        if size == 1:
            need(close(left, right), "Lemma 2, one angle")
        n = 4 + k % 8
        t = polygon(n, rng, k % 3 if n > 6 else 0)
        s = sum(sin(x) for x in t)
        b = [s - 2 * sin(x) for x in t]
        value = area(t)
        need(value >= b[0] * b[1] * tan((t[0] + t[1]) / 2) - EPS, "Lemma 3")
        need(2 * log(value) <= sum(log(x) for x in b) + (4 - n) * log(s) + EPS, "Lemma 4")
        if n == 4:
            need(close(value**2, prod(b)), "Brahmagupta")
    m, v, x, others = sp.symbols("m v x X0", positive=True)
    w, c = m + v, sp.cos(m)
    fall = 2 * sp.tan(w) * sp.sin(2 * m) * (x**2 - c**2) - 4 * sp.sin(m) * (x - c) * others - 4 * sp.sin(m) ** 2 * (x**2 - c**2)
    claimed = 4 * sp.sin(m) * (x - c) * ((x + c) * sp.sin(v) / sp.cos(w) - others)
    need(sp.simplify(sp.expand_trig(fall - claimed)) == 0, "(6)")


def deficit(n: float, t: list[float], sine: float | None = None) -> float:
    """O of (8); the square of sin d is replaced by `sine` if it is given"""
    q, d = t[0] + t[1], (t[0] - t[1]) / 2
    x = sum(sin(y) for y in t[2:])
    square = sin(d) ** 2 if sine is None else sine
    return n / 4 * tan(q / 2) * x * x - sum(sin(2 * y) for y in t[2:]) / 2 - sin(q) * (1 + (n - 4) / 2 * square)


def longest_first(t: list[float], rng: random.Random) -> list[float]:
    t = sorted(t, reverse=True)
    j = rng.randrange(1, len(t))
    return [t[0], t[j], *t[1:j], *t[j + 1 :]]


def section_4(change: str = "") -> None:
    rng = random.Random(4)
    merges = 0
    for k in range(3000):
        n = 5 + k % 8
        t = longest_first(polygon(n, rng, k % 3), rng)
        s = sum(sin(y) for y in t)
        b = [s - 2 * sin(y) for y in t]
        q, d = t[0] + t[1], (t[0] - t[1]) / 2
        need(close(deficit(n, t), n / 4 * b[0] * b[1] * tan(q / 2) - area(t)), "(8)")
        if d > 1e-3:
            need(deficit(n, t) > 0, f"Proposition 6, n = {n}, {t}")
        if q < 4 / 3:
            continue
        rest = sorted((y for y in t[2:] if y > 0), reverse=True)
        while len(rest) > 1:
            y, z, *more = rest
            m, x, c, v, sines = (y + z) / 2, cos((y - z) / 2), cos((y + z) / 2), sum(more) / 2, sum(sin(u) for u in more)
            w = m + v
            part = (n - (3 if change == "(9)" else 4)) / 4
            big = ((x + c) * (part * cos(w) * sin(m) - sin(v)) + n / 4 * sines * cos(w)) / sin(w)
            rest = sorted([y + z, *more], reverse=True)
            before, after = deficit(n, [t[0], t[1], y, z, *more]), deficit(n, [t[0], t[1], *rest])
            need(close(before - after, 4 * sin(m) * (x - c) * big), "(9)")
            need(big > 0, "Lemma 7")
            if v > 0:
                size, top = sin(m) / m, cos(w)
                need(big * sin(w) / v >= -(1 + c) + top * size * (6 + c) / 2 - EPS, "(10)")
                need(size >= (1 + c) / 2, "S in Lemma 7")
            merges += 1
        need(close(deficit(n, [t[0], t[1], *rest]), (n - 4) / 2 * sin(q) * (sin(q / 2) ** 2 - sin(d) ** 2)), "(11)")
    need(merges > 3000, "too few merges for a test")


def section_5(change: str = "") -> None:
    rng = random.Random(5)
    cases = {name: 0 for name in "ABCDEF"}
    for k in range(40000):
        n = rng.choice([5, 5, 5, 6, 6, 7, 8, 11, 20])
        t = longest_first(polygon(n, rng, rng.choice([0, 0, 0, 1])), rng)
        q = t[0] + t[1]
        if q > 4 / 3:
            continue
        need(n >= 1 + pi / q - EPS, "(12)")
        half = sin(q / 2) ** 2
        value = deficit(n, t, half)
        need(deficit(n, t) >= value - EPS, "sin d")
        need(deficit(n - 0.5, t, half) <= value + EPS, "O_n grows with n")
        x = sum(sin(y) for y in t[2:])
        need(x > sin(q), "X > sin q")
        used = []
        if q >= 1:
            used.append(("A", search.function_l(3, 5, q)))
        elif n == 5:
            used.append(("B", search.function_m(5, q)))
        elif q >= 0.7:
            used.append(("C", search.function_l(3, 6, q)))
        elif n == 6:
            used.append(("D", search.function_m(6, q)))
        elif q >= pi / 6:
            used.append(("E", search.function_l(2.5, 7, q)))
        else:
            used.append(("F", search.function_l(2.5, 1 + pi / q, q)))
            need(used[0][1] >= search.small_q(q) - EPS, "(16)")
        for name, bound in used:
            cases[name] += 1
            need(0 < bound + (0.5 if change == "table" else 0) <= value + EPS, f"case {name}, n = {n}, q = {q}")
        for a in (1.5, 2.0, 2.5, 3.0):
            g = sum(a * sin(y) - sin(2 * y) / 2 for y in t[2:])
            need(value >= g - a * a / (n * tan(q / 2)) - sin(q) * (1 + (n - 4) / 2 * half) - EPS, "(13)")
    need(all(cases.values()), f"a case without a test: {cases}")
    for i in range(1, 400):
        y = 4 / 3 * i / 400
        for a in (0.5, 1, 2, 2.5, 3):
            need(a * sin(y) - sin(2 * y) / 2 >= (a - 1) * y, "Lemma 8(i)")
        if y <= 1:
            need(-2 * sin(y) + 2 * sin(2 * y) >= 0, "Lemma 8(ii)")


def theorem() -> None:
    rng = random.Random(6)
    for k in range(20000):
        n = 5 + k % 10
        t = polygon(n, rng)
        s = sum(sin(y) for y in t)
        root = prod(s - 2 * sin(y) for y in t) ** (2 / n)
        need(area(t) <= (n / (n - 2)) ** 2 / (n * tan(pi / n)) * root * (1 + EPS), f"Theorem, n = {n}, {t}")
    for n in range(5, 30):
        t = [pi / n] * n
        s = n * sin(pi / n)
        need(close(area(t), (n / (n - 2)) ** 2 / (n * tan(pi / n)) * (s - 2 * sin(pi / n)) ** 2), "regular polygon")


SECTIONS = {
    "section 1": (section_1, ["lemma 1"]),
    "section 2": (section_2, ["lemma 2"]),
    "sections 3 and 4": (section_4, ["(9)"]),
    "section 5": (section_5, ["table"]),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {str(error)[:80]}")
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
    if not args:
        try:
            theorem()
        except Wrong as error:
            print(f"FAIL {error}")
            return 1
        print("ok: Theorem")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
