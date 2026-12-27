"""Test the steps of PROOF.md for the primes from 5 to 31.

Run from the repo root: uv run python problems/inverse_thue_morse_primes/check_lemmas.py [--self-test]

The operators are taken from (5), as computed by verify.py, and compared with the closed formula (6), as computed by search.py. This proves
nothing for larger primes; it looks for mistakes. --self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.inverse_thue_morse_primes import search, verify

PRIMES = (5, 7, 11, 13, 17, 19, 23, 29, 31)


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def field(x: Fraction | int, p: int) -> int:
    x = Fraction(x)
    return x.numerator * pow(x.denominator, -1, p) % p


def y_poly(machine: verify.Automaton, *coefficients: Fraction | int) -> bytes:
    """sum of coefficients[j] (1 - z)^j"""
    p = machine.p
    return machine.poly(*(sum(field(c, p) * comb(j, i) for j, c in enumerate(coefficients)) * (-1) ** i for i in range(len(coefficients))))


def section_1(change: str = "") -> None:
    """The equation (2), part (a) and the bound for runs, from the definition of the sequence."""
    for p in (5, 7, 11, 13):
        size = 340
        c = verify.inverse_from_definition(p, size)
        s = [0, 1, *(-x % p for x in c[1:-1])]
        power = [0] * size
        power[::p] = s[: len(power[::p])]
        left, square = verify.times(power, s, p, size), verify.times(s, s, p, size)
        sign = 1 if change == "sign in (2)" else -1
        need(all((left[i] - square[i] + sign * s[i] + (i == 1)) % p == 0 for i in range(size)), "(2)")
        first = (p - 1) // 2 if change == "one residue more" else (p + 1) // 2
        need(not any(c[m] for m in range(size) if first <= m % p <= p - 2), "part (a)")
        run = longest = 0
        for x in c:
            run = run + 1 if x else 0
            longest = max(longest, run)
        need(longest <= (p + 3) // 2, "runs")
        # (10) and (11), against the series: [g] = g(S)/R
        for i in range(p):
            g = (0, -1, 1) if i == 0 else search.apply(p, i - 1, (1, *[0] * (p - 1)))
            part = s[i::p]
            length = len(part)
            value, z = [0] * length, s[:length]
            for coefficient in reversed(g):
                value = verify.times(value, z, p, length)
                value += [0] * (length - len(value))
                value[0] = (value[0] + coefficient) % p
            root = [(2 * z[j] - (z[j // p] if j % p == 0 else 0) + (j == 0)) % p for j in range(length)]
            need(verify.times(part, root, p, length) == [x * pow(max(i, 1), -1, p) % p for x in value], "(10), (11)")


def section_2(change: str = "") -> None:
    """Formula (6), the degrees, and (7) to (9)."""
    rng = random.Random(1)
    for p in PRIMES:
        machine, n = verify.Automaton(p), (p - 1) // 2
        for r in range(p):
            for i in range(p):
                row = machine.image[r][i]
                need(tuple(row) == search.matrix(p, r)[i], "(6)")
                need(not any(row[p - r - (change == "degree") :]) or r == 0, "degree")
        for i in range(1, p):
            shifted = machine.poly(0, *(comb(i - 1, j) * (-1) ** (i - 1 - j) for j in range(i)))
            need(bytes(machine.image[0][i]) == shifted, "(8)")
        for u in range(n + 1):
            for i in range(p):
                want = [0] * max(i - 2 * u, 0) + [comb(n - u, i - 2 * u) if i >= 2 * u else 0]
                need(bytes(machine.image[n + u][i]) == y_poly(machine, *want[:p]), "(9)")
        for _ in range(20):
            g = bytes(rng.randrange(p) for _ in range(p))
            need(all(machine.step(machine.step(g, r), p - 1) == machine.zero for r in range(change == "all r" and -1 or 1, p)), "(7)")
            if change == "all r":
                need(machine.step(machine.step(g, 0), p - 1) == machine.zero, "(7)")


def section_3(change: str = "") -> None:
    """The two cycles."""
    for p in PRIMES:
        machine = verify.Automaton(p)
        cycle = machine.lifted[: p if change != "period" else p + 1]
        need(len(set(cycle)) == len(cycle), "h_k are different")
        need(machine.lifted[p] == machine.poly(1), "h_p = 1")


def section_4(change: str = "") -> None:
    """The steps (i), (ii) and (iii)."""
    rng = random.Random(2)
    half = Fraction(1, 2)
    for p in PRIMES:
        machine, n = verify.Automaton(p), (p - 1) // 2
        for _ in range(100):  # (i)
            size = rng.randint(1, p)
            g = machine.poly(*(rng.randrange(p) for _ in range(size - 1)), rng.randrange(1, p))
            degree = size - 1
            if degree % 2:
                g = machine.step(g, n + degree // 2)
                need(g[1] != 0 and not any(g[2:]), "(i), degree 1")
                if g[0] == 0:
                    g = machine.step(g, n)
                g = machine.step(machine.step(g, 0), p - 1)
            else:
                g = machine.step(g, n + degree // 2)
            need(g[0] != 0 and not any(g[1:]), "(i), constant")
        group, before = {1}, Fraction(1)
        for u in range(1, n + 1):  # (ii)
            constant = machine.step(machine.step(machine.poly(1), n - u), n + u)
            before *= Fraction(-(2 * u + (1 if change == "ratio" else -1)), 8 * u)
            need(constant == machine.poly(field(before, p)), "(ii), e_u")
            while any(a * constant[0] % p not in group for a in group):
                group |= {a * constant[0] % p for a in group}
        need(len(group) == p - 1, "(ii), group")
        if p >= 7:  # (iii)
            a = [machine.step(y_poly(machine, *[0] * j, 1), n) for j in range(3)]
            b = [machine.minus(machine.step(machine.step(y_poly(machine, *[0] * j, 1), n - 1), n + 1), 8) for j in range(3)]
            need(a == [y_poly(machine, *x) for x in ([1], [1, half], [1, 1, Fraction(3, 8)])], "(iii), A")
            last = Fraction(75 if change != "entry of N" else 76, 128)
            need(b == [y_poly(machine, *x) for x in ([1], [half * 5, Fraction(3, 4)], [Fraction(47, 8), Fraction(27, 8), last])], "(iii), N")
            start = machine.step(machine.poly(1), n - 1)
            seen, stack = set(), [start]
            while stack:
                g = stack.pop()
                g = machine.minus(g, -pow(g[2], -1, p))
                if g not in seen:
                    seen.add(g)
                    stack += [machine.step(g, n), machine.step(machine.step(g, n - 1), n + 1)]
            need((len(seen) == p * p) == (p != 11), "(iii), all quadratics except for p = 11")


SECTIONS = {
    "section 1": (section_1, ["sign in (2)", "one residue more"]),
    "section 2": (section_2, ["degree", "all r"]),
    "section 3": (section_3, ["period"]),
    "section 4": (section_4, ["ratio", "entry of N"]),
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
