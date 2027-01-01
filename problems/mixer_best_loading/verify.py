"""Independently re-check the best half loads of a small one-dimensional mixer, with integers only.

Run from the repo root:
    uv run python problems/mixer_best_loading/verify.py            # result.json
    uv run python problems/mixer_best_loading/verify.py PATH       # another record, e.g. a control

A mixer has n cells in a row. In one step a particle moves to the left or to the right neighbour cell with probability q each and stays with
probability 1 - 2q; a move over an end of the row leaves it in its cell. A half load is a 0/1 vector x with n/2 ones. After N steps its
distance from the uniform mixture is |x P^N - (1/2, ..., 1/2)|. The pattern is the load 1001 1001 ..., cut after n cells.
  1. For every even n from 2 to "order_up_to": the only half loads that are orthogonal to the eigenvectors u_k(i) = cos((2i+1) k pi/(2n)) for
     k = 1, ..., n/2 - 1 are the pattern and its complement. This is computed with polynomials modulo the cyclotomic polynomial of order 4n.
  2. For every row [n, a, b, s] of "first": with q = a/b, after s steps the pattern and its complement are strictly closer to the uniform
     mixture than all other half loads, and after s - 1 steps they are not.
That the pattern stays the only best load after more than s steps is PROOF.md, Theorem 2 (d). Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from itertools import product
from math import comb, gcd
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST_CELLS = 16
MOST_STEPS = 60


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def half_loads(n: int) -> list[tuple[int, ...]]:
    """All half loads with a 1 in the first cell; the others are their complements."""
    loads = [(1, *rest) for rest in product((0, 1), repeat=n - 1) if sum(rest) == n // 2 - 1]
    need(len(loads) == comb(n, n // 2) // 2, "number of half loads")
    return loads


def pattern(n: int) -> tuple[int, ...]:
    return ((1, 0, 0, 1) * n)[:n]


def divide(f: list[int], g: list[int]) -> tuple[list[int], list[int]]:
    """Quotient and remainder; g has leading coefficient 1, coefficients start with the constant term."""
    f, degree = f[:], len(g) - 1
    quotient = [0] * max(len(f) - degree, 1)
    for i in range(len(f) - 1, degree - 1, -1):
        lead = quotient[i - degree] = f[i]
        for j, x in enumerate(g):
            f[i - degree + j] -= lead * x
    return quotient, (f + [0] * degree)[:degree]


def cyclotomic(order: int, known: dict[int, list[int]]) -> list[int]:
    if order not in known:
        f = [-1, *[0] * (order - 1), 1]
        for d in range(1, order):
            if order % d == 0:
                f, rest = divide(f, cyclotomic(d, known))
                need(not any(rest), "cyclotomic polynomials")
        while not f[-1]:
            f.pop()
        known[order] = f
    return known[order]


def only_the_pattern_is_orthogonal(n: int, known: dict[int, list[int]]) -> bool:
    order = 4 * n
    phi = cyclotomic(order, known)
    power = [divide([0] * e + [1], phi)[1] for e in range(order)]  # powers of a primitive root of unity
    left = half_loads(n)
    for k in range(1, n // 2):
        # twice u_k(i), as a polynomial in the root of unity
        column = [[a + b for a, b in zip(power[k * (2 * i + 1) % order], power[-k * (2 * i + 1) % order], strict=True)] for i in range(n)]
        left = [x for x in left if not any(sum(c[j] for c, one in zip(column, x, strict=True) if one) for j in range(len(phi) - 1))]
    return left == [pattern(n)]


def only_best(loads: list[tuple[int, ...]], n: int, a: int, b: int, steps: int) -> bool:
    """Whether the pattern alone (up to the complement) is best after this number of steps; everything is multiplied by 2 b^steps."""
    distance = {}
    for load in loads:
        y = [2 * x - 1 for x in load]
        for _ in range(steps):
            moved = [(b - 2 * a) * v for v in y]
            for i, v in enumerate(y):
                moved[i - 1 if i else 0] += a * v
                moved[i + 1 if i < n - 1 else i] += a * v
            y = moved
        distance[load] = sum(v * v for v in y)
    own = distance.pop(pattern(n))
    return all(own < other for other in distance.values())


def check(record: object) -> list[str]:
    need(type(record) is dict and set(record) == {"order_up_to", "first"}, "wrong keys")
    up_to, rows = record["order_up_to"], record["first"]
    need(type(up_to) is int and 2 <= up_to <= MOST_CELLS and up_to % 2 == 0, f"order_up_to must be even, from 2 to {MOST_CELLS}")
    need(type(rows) is list and rows, "first must be a non-empty list")
    texts, seen = [], set()
    for row in rows:
        need(type(row) is list and len(row) == 4 and all(type(x) is int for x in row), "a row must be four integers")
        n, a, b, s = row
        need(4 <= n <= MOST_CELLS and n % 2 == 0, f"{row}: n must be even, from 4 to {MOST_CELLS}")
        need(0 < 2 * a <= b <= 1000 and gcd(a, b) == 1, f"{row}: q must be in lowest terms, with 0 < q <= 1/2")
        need(1 <= s <= MOST_STEPS and (n, a, b) not in seen, f"{row}: steps out of range, or given twice")
        seen.add((n, a, b))
        loads = half_loads(n)
        need(only_best(loads, n, a, b, s), f"{row}: the pattern is not the only best load after {s} steps")
        need(not only_best(loads, n, a, b, s - 1), f"{row}: the pattern is the only best load before")
        texts.append(f"({n}, {a}/{b}): {s}")
    known: dict[int, list[int]] = {}
    for n in range(2, up_to + 1, 2):
        need(only_the_pattern_is_orthogonal(n, known), f"n = {n}: another half load is orthogonal to all these eigenvectors")
    return [
        f"for every even n from 2 to {up_to} the only half loads orthogonal to u_1, ..., u_(n/2-1) are 1001 1001 ... and its complement",
        "the first step at which 1001 1001 ... and its complement are the only best half loads is, for (n, q): " + ", ".join(texts),
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        claims = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for claim in claims:
        print(f"CLAIM: {claim}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
