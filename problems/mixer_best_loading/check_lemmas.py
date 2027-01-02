"""Test the steps of PROOF.md on small mixers, from the definitions.

Run from the repo root: uv run python problems/mixer_best_loading/check_lemmas.py [--self-test]

This proves nothing; it looks for mistakes. Particles are moved cell by cell, with fractions; only eigenvectors and the lengths of projections
on them are floating-point numbers. --self-test puts wrong statements in and expects each to be noticed.
"""

from __future__ import annotations

import math
import random
import sys
from fractions import Fraction
from itertools import combinations, product

PROBABILITIES = [Fraction(1, 20), Fraction(1, 8), Fraction(1, 4), Fraction(3, 10), Fraction(1, 3), Fraction(7, 20), Fraction(2, 5), Fraction(1, 2)]
TINY = 1e-9


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def step(x: list, q, loop: bool = False) -> list:
    """One step of the chain: each cell sends the share q to the left and to the right; at an end of the row this share stays."""
    n, out = len(x), [0] * len(x)
    for i, v in enumerate(x):
        out[i] += (1 - 2 * q) * v
        for j in (i - 1, i + 1):
            out[j % n if loop else min(max(j, 0), n - 1)] += q * v
    return out


def distances(x: list, q, steps: int, loop: bool = False) -> list:
    """V_1, ..., V_steps, the squared distances from the uniform mixture."""
    out, mean = [], Fraction(sum(x), len(x))
    for _ in range(steps):
        x = step(x, q, loop)
        out.append(sum((v - mean) ** 2 for v in x))
    return out


def loads(n: int, ones: int) -> list[tuple[int, ...]]:
    return [tuple(int(i in c) for i in range(n)) for c in combinations(range(n), ones)]


def turned(x: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(1 - v for v in x)


def pattern(n: int) -> tuple[int, ...]:
    return ((1, 0, 0, 1) * n)[:n]


def lengths(y: list) -> list[float]:
    """e_0, ..., e_(n-1): the squared lengths of the projections of y on the eigenvectors u_k."""
    n, out = len(y), []
    for k in range(n):
        u = [math.cos(math.pi * k * (2 * i + 1) / (2 * n)) for i in range(n)]
        out.append(sum(float(a) * b for a, b in zip(y, u, strict=True)) ** 2 / sum(b * b for b in u))
    return out


def section_1(change: str = "") -> None:
    rng = random.Random(1)
    for n in range(2, 12):
        for q in (0.07, 0.25, 0.4, 0.5):
            for k in range(n):
                angle = math.pi * k / (n + 1 if change == "eigenvalue" else n)
                u = [math.cos(math.pi * k * (2 * i + 1) / (2 * n)) for i in range(n)]
                need(all(abs(a - (1 - 2 * q + 2 * q * math.cos(angle)) * b) < TINY for a, b in zip(step(u, q), u, strict=True)), "eigenvector")
        for _ in range(20):
            x, q = [rng.randint(0, 1) for _ in range(n)], rng.choice(PROBABILITIES)
            e, v = lengths(x), distances(x, q, 6)
            need(abs(sum(e) - sum(x)) < TINY, "the eigenvectors are a basis")
            for steps in range(1, 7):
                mix = sum(e[k] * (1 - 2 * q + 2 * q * math.cos(math.pi * k / n)) ** (2 * steps) for k in range(1, n))
                need(abs(mix - v[steps - 1]) < TINY, "(1)")
            total = Fraction(sum(x)) - Fraction(sum(x) ** 2, n)
            if total:
                for m in range(1, 7):
                    for steps in range(m, 7):
                        # both sides to the power m
                        left, right = (v[steps - 1] / total) ** m, (v[m - 1] / total) ** steps
                        need(left <= right if change == "Lemma 5 turned round" else left >= right, "Lemma 5")
        if n % 2 == 0:
            x = pattern(n)
            need(2 * sum(x) == n and pattern(n)[1] == 0, "the pattern is a half load")
            for q in PROBABILITIES:
                need([4 * v for v in distances(list(x), q, 5)] == [n * (1 - 2 * q) ** (2 * s) for s in range(1, 6)], "(2)")


def section_2(change: str = "") -> None:
    for n in range(2, 12):
        excluded = [] if n % 2 else [tuple(2 * v - 1 for v in x) for x in (pattern(n), turned(pattern(n)))]
        for y in product((1, -1), repeat=n):
            circle = [*y, *reversed(y)]
            size = 2 * n
            x = [sum(circle[(j + i) % size] for i in range(4)) for j in range(size)]
            r = [sum(x[j] * x[(j + h) % size] for j in range(size)) for h in range(3)]
            e = lengths(list(y))
            c = [math.cos(math.pi * k / n) for k in range(n)]
            power = 2 if change == "c_k squared" else 3
            mixed = sum(a * b**power * (1 + b) ** 2 for a, b in zip(e, c, strict=True))
            need(abs(r[0] + 2 * r[1] + r[2] - 32 * mixed) < 1e-7, "(4)")
            pairs = [x[j] + x[(j + 2) % size] for j in range(size)]
            need(2 * (r[0] + r[2]) == sum(z * z for z in pairs), "(5)")
            need(r[1] >= 0 and all(pairs[j] == pairs[(-6 - j) % size] and pairs[j] % 2 == 0 for j in range(size)), "R_1 and the reflection")
            for j in range(size):
                need((2 * j + 6) % size != 0 or pairs[j] % 4 == 0, "a window fixed by the reflection")
            if y not in excluded or change == "no exception":
                need(r[0] + r[2] >= 4 and mixed >= 1 / 8 - TINY, "Lemma 6")
                if not sum(y):
                    need(any(e[k] > TINY for k in range(1, n) if 2 * k < n), "Theorem 1")
            else:
                need(not any(x) and all(e[k] < TINY for k in range(n) if 2 * k != n), "the patterns")


def section_3(change: str = "") -> None:
    for n in (2, 4, 6, 8, 10):
        half, own = loads(n, n // 2), {pattern(n), turned(pattern(n))}
        zigzag = {((1, 0) * n)[:n], ((0, 1) * n)[:n]}
        for q in PROBABILITIES:
            bound = 1 + (3 * n) ** (1 / 3) * float((1 - 2 * q) / q)
            steps = math.ceil(bound) + 1 if q >= Fraction(1, 8) and n <= 8 else 4
            table = {x: distances(list(x), q, steps) for x in half}
            for y in half:
                signs = [2 * v - 1 for v in y]
                moved = step(signs, q)
                need(all(v * v in ((1 - 4 * q) ** 2, (1 - 2 * q) ** 2, 1) for v in moved), "(6)")
            was_only_best = False
            for s in range(1, steps + 1):
                least = min(v[s - 1] for v in table.values())
                best = {x for x, v in table.items() if v[s - 1] == least}
                need(not was_only_best or best == own, "Theorem 2 (d)")
                was_only_best = best == own
                third = Fraction(3, 10) if change == "(a) from 3/10" else Fraction(1, 3)
                if q >= third:
                    need(own <= best and (best == own or (q == third and s == 1)), "Theorem 2 (a)")
                if q < Fraction(1, 3) and n >= 4 and s == 1:
                    need(best == zigzag, "Theorem 2 (b)")
                if q < Fraction(1, 3) and s >= (1 if change == "(c) from the start" else bound):
                    need(best == own, "Theorem 2 (c)")
                for x, v in table.items():
                    if x not in own and q < Fraction(1, 2):
                        a = 2 * q / (1 - 2 * q)
                        need(4 * v[s - 1] >= (1 - 2 * q) ** (2 * s) * math.comb(2 * s, 3) * a**3 / 32, "(7)")


def section_4(change: str = "") -> None:
    for n in (3, 6, 9):
        for q in PROBABILITIES:
            table = {x: distances(list(x), q, 4) for x in loads(n, n // 3)}
            for s in range(1, 5):
                least = min(v[s - 1] for v in table.values())
                best = {x for x, v in table.items() if v[s - 1] == least}
                need(least == Fraction(2 * n, 9) * (1 - 3 * q) ** (2 * s), "Theorem 3, value")
                need((0, 1, 0) * (n // 3) in best, "Theorem 3")
                if q < Fraction(1, 2) or change == "unique for q = 1/2":
                    need(len(best) == 1, "Theorem 3, only one")
            if n <= 6:
                other = {x: distances(list(x), q, 2) for x in loads(n, 2 * n // 3)}
                need(all(other[turned(x)] == v[:2] for x, v in table.items()), "complement")


def section_5(change: str = "") -> None:
    border = Fraction(2, 5) if change == "border at 2/5" else Fraction(1, 3)
    for n in (4, 6, 8):
        for q in PROBABILITIES:
            table = {x: distances(list(x), q, 4, loop=True) for x in loads(n, n // 2)}
            for s in range(1, 5):
                least = min(v[s - 1] for v in table.values())
                if q <= border:
                    need(table[((0, 1) * n)[:n]][s - 1] == least == Fraction(n, 4) * (1 - 4 * q) ** (2 * s), "Theorem 4, q <= 1/3")
                if q >= border and n % 4 == 0:
                    need(table[((0, 0, 1, 1) * n)[:n]][s - 1] == least == Fraction(n, 4) * (1 - 2 * q) ** (2 * s), "Theorem 4, q >= 1/3")


SECTIONS = {
    "section 1": (section_1, ["eigenvalue", "Lemma 5 turned round"]),
    "section 2": (section_2, ["c_k squared", "no exception"]),
    "section 3": (section_3, ["(a) from 3/10", "(c) from the start"]),
    "section 4": (section_4, ["unique for q = 1/2"]),
    "section 5": (section_5, ["border at 2/5"]),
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
