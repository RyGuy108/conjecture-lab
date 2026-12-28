"""Write polynomials and maps that preserve them and are not linear, over small fields, by the formulas of PROOF.md.

Run from the repo root: uv run python problems/polynomial_preserving_maps/search.py [OUT]

An element of the field with p^e elements is a whole number below p^e; its digits in the base p are the coefficients of a polynomial in t of degree
below e, and multiplication is modulo the recorded polynomial "modulus" (coefficients from the constant term on). A vector (x_1, ..., x_n) is
the number x_1 + x_2 q + x_3 q^2 + ....
"""

from __future__ import annotations

import json
import sys
from itertools import product
from pathlib import Path

MODULI = {2: [0, 1], 3: [0, 1], 4: [1, 1, 1], 5: [0, 1]}

Terms = dict[tuple[int, ...], int]


class Field:
    def __init__(self, p: int, modulus: list[int]) -> None:
        self.p, self.e, self.q, self.modulus = p, len(modulus) - 1, p ** (len(modulus) - 1), modulus

    def digits(self, x: int) -> list[int]:
        return [x // self.p**i % self.p for i in range(self.e)]

    def add(self, x: int, y: int) -> int:
        return sum((a + b) % self.p * self.p**i for i, (a, b) in enumerate(zip(self.digits(x), self.digits(y), strict=True)))

    def times(self, x: int, y: int) -> int:
        long = [0] * (2 * self.e)
        for i, a in enumerate(self.digits(x)):
            for j, b in enumerate(self.digits(y)):
                long[i + j] += a * b
        for i in range(2 * self.e - 1, self.e - 1, -1):
            for j in range(self.e + 1):
                long[i - self.e + j] -= long[i] * self.modulus[j] if j < self.e else 0
            long[i] = 0
        return sum(a % self.p * self.p**i for i, a in enumerate(long[: self.e]))

    def power(self, x: int, n: int) -> int:
        out = 1
        for _ in range(n):
            out = self.times(out, x)
        return out

    def minus(self, x: int) -> int:
        return next(y for y in range(self.q) if self.add(x, y) == 0)

    def root(self, x: int) -> int:
        return next(y for y in range(self.q) if self.power(y, self.p) == x)


def multiply(f: Field, one: Terms, two: Terms) -> Terms:
    out: Terms = {}
    for (a, x), (b, y) in product(one.items(), two.items()):
        key = tuple(i + j for i, j in zip(a, b, strict=True))
        out[key] = f.add(out.get(key, 0), f.times(x, y))
    return {key: x for key, x in out.items() if x}


def first(f: Field) -> tuple[Terms, int]:
    """The polynomial of section 2 and its number of variables."""
    p = f.p
    n, minus = 2 * p + 2, f.minus(1)
    a, b = [0, *range(3, 3 + p - 1)], list(range(3 + p - 1, n))

    def term(powers: dict[int, int]) -> tuple[int, ...]:
        return tuple(powers.get(i, 0) for i in range(n))

    out = {term({0: p - 1, 1: p - 1, 2: 1}): 1}
    for j in range(1, p):
        out[term({2: 1, 0: p - 1 - j, 1: j - 1, a[j]: p})] = 1
    for j in range(p):
        out[term({0: p - 1 - j, 1: j, b[j]: p})] = minus
    return out, n


def first_map(f: Field, k: int, x: tuple[int, ...]) -> tuple[int, ...]:
    """Section 3."""
    p, inverse = f.p, f.power(k, f.q - 2)
    v = [f.root(y) for y in x[:3]]
    rest = f.add(1, f.minus(k))
    out = [x[0], x[1], f.times(f.power(inverse, p), x[2])]
    for j in range(1, p):
        out.append(f.add(f.times(k, x[2 + j]), f.times(rest, f.times(f.power(v[0], j), f.power(v[1], p - j)))))
    for j in range(p):
        s = f.times(f.times(f.power(v[0], j), f.power(v[1], p - 1 - j)), v[2])
        out.append(f.times(inverse, f.add(f.times(k, x[2 + p + j]), f.times(rest, s))))
    return tuple(out)


def second(f: Field) -> tuple[Terms, int, dict[tuple[int, ...], tuple[int, ...]]]:
    """Section 1."""
    if f.q == 2:
        same = {x: x for x in product(range(2), repeat=3)}
        return {(1, 1, 1): 1}, 3, same | {(1, 0, 0): (0, 1, 1), (0, 1, 1): (1, 0, 0)}
    for r, s in product(range(f.q), repeat=2):
        form = {key: x for key, x in {(2, 0): 1, (1, 1): r, (0, 2): s}.items() if x}
        if all(value(f, form, x) for x in product(range(f.q), repeat=2) if any(x)):
            break
    out: Terms = {(0, 0): 1}
    for _ in range(f.q - 1):
        out = multiply(f, out, form)
    return out, 2, {x: (f.times(2, x[0]), 0) if x[1] == 0 else x for x in product(range(f.q), repeat=2)}


def value(f: Field, terms: Terms, x: tuple[int, ...]) -> int:
    out = 0
    for powers, c in terms.items():
        for y, n in zip(x, powers, strict=True):
            c = f.times(c, f.power(y, n))
        out = f.add(out, c)
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    lines = []
    for q, kind in ((4, 1), (2, 2), (3, 2), (4, 2), (5, 2)):
        f = Field(2 if q == 4 else q, MODULI[q])
        if kind == 1:
            terms, n = first(f)
            image = {x: first_map(f, 2, x) for x in product(range(q), repeat=n)}
        else:
            terms, n, image = second(f)
        table = [0] * q**n
        for x, y in image.items():
            table[sum(c * q**i for i, c in enumerate(x))] = sum(c * q**i for i, c in enumerate(y))
        entry = {"p": f.p, "modulus": f.modulus, "variables": n, "terms": [[c, list(powers)] for powers, c in terms.items()], "map": table}
        lines.append("  " + json.dumps(entry))
    out.write_text("[\n" + ",\n".join(lines) + "\n]\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
