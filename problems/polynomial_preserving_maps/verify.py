"""Independently re-check polynomials P and maps phi over small fields with P(x + c y) = P(phi(x) + c phi(y)) for all x, y, c, where phi is not linear.

Run from the repo root:
    uv run python problems/polynomial_preserving_maps/verify.py            # result.json
    uv run python problems/polynomial_preserving_maps/verify.py PATH       # another record, e.g. a control

An entry has a prime p, a monic polynomial "modulus" over the field with p elements (coefficients from the constant term on), the number n of
"variables", the "terms" [coefficient, powers] of P and the "map" phi as a table. An element of the field with q = p^e elements is a whole number below q
whose digits in the base p are the coefficients of a polynomial in t of degree below e. A vector (x_1, ..., x_n) is the number x_1 + x_2 q + ....
The script builds the tables of the field and checks that every element other than 0 has an inverse. It checks that P is homogeneous, and
the equation for all x, y and c. phi is not additive, so not linear, if phi(x + y) differs from phi(x) + phi(y) for some x, y.
It finds rad P, the set of u with P(a + c u) = P(a) for all a and c, and dim L_P, the rank of the gradients of P at all points of F^n.
In each entry at least one of deg P < q and dim L_P + dim rad P = n must fail. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Callable
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST = 4096


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object, low: int, high: int) -> bool:
    return type(x) is int and low <= x < high


def field(p: int, modulus: list[int]) -> tuple[list[list[int]], list[list[int]]]:
    """The tables of addition and multiplication."""
    e = len(modulus) - 1
    q = p**e
    digits = [[x // p**i % p for i in range(e)] for x in range(q)]
    add = [[sum((a + b) % p * p**i for i, (a, b) in enumerate(zip(x, y, strict=True))) for y in digits] for x in digits]
    times = [[0] * q for _ in range(q)]
    for x in range(q):
        for y in range(q):
            # Horner's scheme in t: multiply by t, replace t^e, add the next digit of x times y.
            now = [0] * e
            for digit in reversed(digits[x]):
                top = now[-1]
                now = [((now[i - 1] if i else 0) - top * modulus[i] + digit * digits[y][i]) % p for i in range(e)]
            times[x][y] = sum(a * p**i for i, a in enumerate(now))
    need(all(1 in row for row in times[1:]), "the modulus does not give a field")
    return add, times


def adder(y: int, p: int) -> Callable[[int], int]:
    """v -> v + y for vectors as numbers; for p = 2 this is the exclusive or."""
    if p == 2:
        return y.__xor__
    digits = []
    while y:
        y, digit = divmod(y, p)
        digits.append(digit)

    def plus(v: int) -> int:
        out, unit = v, 1
        for digit in digits:
            out += (digit - (p if v // unit % p + digit >= p else 0)) * unit
            unit *= p
        return out

    return plus


def check(record: object) -> list[str]:
    need(type(record) is list and 1 <= len(record) <= 20, "the record must be a non-empty list")
    out = []
    for at, entry in enumerate(record):
        need(type(entry) is dict and set(entry) == {"p", "modulus", "variables", "terms", "map"}, f"entry {at}: wrong keys")
        p, modulus, n, terms, table = (entry[key] for key in ("p", "modulus", "variables", "terms", "map"))
        need(whole(p, 2, 30) and all(p % d for d in range(2, p)), f"entry {at}: p is not a small prime")
        need(type(modulus) is list and 2 <= len(modulus) <= 5 and all(whole(x, 0, p) for x in modulus) and modulus[-1] == 1, f"entry {at}: bad modulus")
        q = p ** (len(modulus) - 1)
        need(whole(n, 1, 10) and q**n <= MOST, f"entry {at}: too many points")
        points = q**n
        need(type(terms) is list and len(terms) >= 1, f"entry {at}: no terms")
        for term in terms:
            need(type(term) is list and len(term) == 2 and whole(term[0], 1, q), f"entry {at}: bad term")
            need(type(term[1]) is list and len(term[1]) == n and all(whole(x, 0, 50) for x in term[1]), f"entry {at}: bad powers")
        need(len({tuple(powers) for _, powers in terms}) == len(terms), f"entry {at}: a term occurs twice")
        degrees = {sum(powers) for _, powers in terms}
        need(len(degrees) == 1, f"entry {at}: P is not homogeneous")
        degree = degrees.pop()
        need(type(table) is list and len(table) == points and all(whole(x, 0, points) for x in table), f"entry {at}: bad map")

        add, times = field(p, modulus)
        x = [tuple(i // q**j % q for j in range(n)) for i in range(points)]
        power = [[1] for _ in range(q)]
        for y in range(q):
            for _ in range(degree):
                power[y].append(times[power[y][-1]][y])

        def evaluate(some: list[tuple[int, list[int]]], x: list[tuple[int, ...]] = x, power: list[list[int]] = power, add: list[list[int]] = add, times: list[list[int]] = times) -> list[int]:
            total = [0] * len(x)
            for c, powers in some:
                for i, point in enumerate(x):
                    value = c
                    for y, k in zip(point, powers, strict=True):
                        value = times[value][power[y][k]]
                    total[i] = add[total[i]][value]
            return total

        value = evaluate(terms)
        multiple = [[sum(times[c][y] * q**j for j, y in enumerate(point)) for point in x] for c in range(q)]
        # If phi(c y) = c phi(y) for all c and y, the equation for c = 0 and c = 1 gives it for all c.
        commutes = all(table[multiple[c][y]] == multiple[c][table[y]] for c in range(q) for y in range(points))
        additive, radical = True, 0
        for y in range(points):
            for c in range(2) if commutes else range(q):
                plain = list(map(adder(multiple[c][y], p), range(points)))
                new = list(map(adder(multiple[c][table[y]], p), table))
                need(list(map(value.__getitem__, plain)) == list(map(value.__getitem__, new)), f"entry {at}: the equation fails")
                if c == 1 and additive:
                    additive = list(map(table.__getitem__, plain)) == new
            radical += all(all(value[plus(a)] == value[a] for a in range(points)) for plus in (adder(multiple[c][y], p) for c in range(1, q)))
        need(not additive, f"entry {at}: the map is additive")
        need(radical == 1, f"entry {at}: rad P is not 0")
        columns = []
        for j in range(n):
            derivative = [(times[c][powers[j] % p], [k - (i == j) for i, k in enumerate(powers)]) for c, powers in terms if powers[j] % p]
            columns.append(evaluate(derivative))
        rows = [list(row) for row in set(zip(*columns, strict=True))]
        rank = 0
        for j in range(n):
            pivot = next((row for row in rows if row[j]), None)
            if pivot is None:
                continue
            rank += 1
            inverse = times[pivot[j]].index(1)
            minus = [add[times[inverse][a]].index(0) for a in pivot]
            rows = [[add[a][times[row[j]][b]] for a, b in zip(row, minus, strict=True)] for row in rows]
        need(degree >= q or rank < n, f"entry {at}: both conditions hold")
        out.append(f"over the field with {q} elements there are a homogeneous polynomial P of degree {degree} in {n} variables with rad P = 0 and dim L_P = {rank}, and a map phi that is not linear, with P(x + c y) = P(phi(x) + c phi(y)) for all x, y and c")
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        lines = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for line in lines:
        print(f"CLAIM: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
