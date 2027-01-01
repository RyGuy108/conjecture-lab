"""Independently re-check the certificate for Kwong's constants t_n = 2 + s_n, n <= 14, and matrices that show t_n < t for some t just above.

Run from the repo root:
    uv run python problems/kwong_definite_solutions/verify.py            # result.json, orders 3 to 14
    uv run python problems/kwong_definite_solutions/verify.py PATH       # another record, e.g. a control

Part 1, "zeros": for each order n the script counts the alternating sign matrices by mu and d. It builds the upper half entry by entry (a state is
the set of columns with the sum 1 so far), gets the lower half from the same tables by turning the matrix by 180 degrees, and joins the halves. This
gives with whole numbers the polynomials e_(n,k)(s) of PROOF.md with E_n = sum of e_(n,k)(s) h^k. For the recorded number z and
r = z / 10^digits, l = r - 1 / 10^digits it checks that e_(n,0) > 0 on [0, l], e_(n,0)(r) <= 0, and e_(n,k) > 0 on [0, r] for all k >= 1, and that r
is smaller than l of the order before. Positive on an interval means: after the map of the interval to (0, infinity) all coefficients are positive,
if necessary after cutting the interval in two again and again.
Part 2, "failing": for the numbers a_1 < a_2 < ... and t the matrix [1/(a_i^2 + a_j^2 + t a_i a_j)] has a negative determinant. So for
A = diag(a_i) and B = the matrix of ones the solution X of A^2 X + X A^2 + t A X A = B is not positive semidefinite, and t_n < t.
The orders n >= 15 are in verify_chain.py. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import re
import sys
from fractions import Fraction
from itertools import accumulate
from math import comb, factorial, prod
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST = 14
DEPTH = 14

Table = dict[tuple[int, int], int]


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def upper_rows(n: int, rows: int, equal: int, minus: int) -> dict[int, int]:
    """For each set of columns (a bit mask) the number of ways to fill the first rows so that just these columns have the sum 1. The ways are
    counted by a whole number in which a zero with h = v has the weight 2^equal and an entry -1 the weight 2^minus."""
    tables = {0: 1}
    for _ in range(rows):
        states = {(0, columns): number for columns, number in tables.items()}
        for j in range(n):
            after: dict[tuple[int, int], int] = {}
            for (h, columns), number in states.items():
                v = columns >> j & 1
                after[h, columns] = after.get((h, columns), 0) + (number << equal if h == v else number)
                if h == v:  # an entry 1 if both sums are 0, and -1 if both are 1
                    other = 1 - h, columns ^ 1 << j
                    after[other] = after.get(other, 0) + (number << minus if h else number)
            states = after
        tables = {columns: number for (h, columns), number in states.items() if h}
    return tables


def count_matrices(n: int) -> Table:
    """The number of alternating sign matrices of order n with given (d, mu).

    Turning the lower rows by 180 degrees changes h and v into 1 - h and 1 - v for a zero, so zeros with h = v stay such zeros. The columns that
    the lower rows still need are those without the sum 1."""
    total = prod(factorial(3 * k + 1) for k in range(n)) // prod(factorial(n + k) for k in range(n))
    size = n * (n - 1)
    equal = total.bit_length()  # room for every count, as total is their sum (checked at the end)
    minus = equal * (size + 1)
    top = upper_rows(n, n // 2, equal, minus)
    bottom = top if n % 2 == 0 else upper_rows(n, n - n // 2, equal, minus)
    joined = 0
    for columns, number in top.items():
        needed = ((1 << n) - 1) ^ columns
        turned = sum(1 << (n - 1 - j) for j in range(n) if needed >> j & 1)
        if n % 2 or columns == turned:
            joined += number * bottom[turned]
        elif columns < turned:  # for even n the pair (turned, columns) gives the same product
            joined += number * bottom[turned] << 1
    out: Table = {}
    mu = 0
    while joined:
        part, joined = joined & ((1 << minus) - 1), joined >> minus
        zeros_equal = 0
        while part:
            number, part = part & ((1 << equal) - 1), part >> equal
            if number:
                out[zeros_equal - (size - 2 * mu) // 2, mu] = number
            zeros_equal += 1
        mu += 1
    need(sum(out.values()) == total, "the number of matrices is wrong")
    return out


def coefficients(table: Table, n: int) -> list[list[int]]:
    """e[k][i] is the coefficient of h^k s^i; cosh(d y) = sum of 2^k d/(d+k) C(d+k, 2k) h^k and 2 cosh y - t = 2h - s."""
    size = n * (n - 1) // 2
    out = [[0] * (size + 1) for _ in range(size + 1)]
    for (d, m), number in table.items():
        d = abs(d)
        cosh = [1] + [2**k * d * comb(d + k, 2 * k) // (d + k) for k in range(1, d + 1)]
        need(d + m <= size, "a term of too high degree")
        for i, x in enumerate(cosh):
            for j in range(m + 1):
                out[i + j][m - j] += number * x * comb(m, j) * 2**j * (-1) ** (m - j)
    return out


def positive(p: list[int], end: Fraction) -> bool:
    """p > 0 on [0, end], with whole numbers: q(x) = p(end x) times a constant on [0, 1] is positive if (1 + y)^d q(1 / (1 + y)) has only
    positive coefficients, because then it is positive for 0 <= y < infinity, and q(0) is the highest coefficient."""
    while p and p[-1] == 0:
        p = p[:-1]
    if not p:
        return False
    d, u, v = len(p) - 1, end.numerator, end.denominator
    todo = [([c * u**i * v ** (d - i) for i, c in enumerate(p)], 0)]
    while todo:
        q, depth = todo.pop()
        if min(shifted(q[::-1])) > 0:
            continue
        if q[0] <= 0 or sum(q) <= 0 or depth == DEPTH:
            return False
        left = [c << (d - i) for i, c in enumerate(q)]  # 2^d q(x / 2)
        todo += [(left, depth + 1), (shifted(left), depth + 1)]
    return True


def shifted(p: list[int]) -> list[int]:
    """The coefficients of p(x + 1)."""
    out = p[::-1]
    for end in range(len(p), 1, -1):
        out[:end] = accumulate(out[:end])
    return out[::-1]


def value(p: list[int], x: Fraction) -> Fraction:
    return sum((c * x**i for i, c in enumerate(p)), Fraction(0))


def determinant(m: list[list[Fraction]]) -> Fraction:
    n, det = len(m), Fraction(1)
    for k in range(n):
        at = next((i for i in range(k, n) if m[i][k] != 0), None)
        if at is None:
            return Fraction(0)
        if at != k:
            m[k], m[at], det = m[at], m[k], -det
        det *= m[k][k]
        for i in range(k + 1, n):
            factor = Fraction(m[i][k], m[k][k])
            m[i] = [x - factor * y for x, y in zip(m[i], m[k], strict=True)]
    return det


def check(record: object) -> list[str]:
    need(type(record) is dict and set(record) == {"digits", "zeros", "failing"}, "wrong keys")
    digits, zeros, failing = record["digits"], record["zeros"], record["failing"]
    need(type(digits) is int and 1 <= digits <= 20, "bad number of digits")
    need(type(zeros) is list and 1 <= len(zeros) <= MOST - 2, "zeros must be a non-empty list")
    unit = Fraction(1, 10**digits)
    before = None
    for n, entry in enumerate(zeros, start=3):
        need(type(entry) is list and len(entry) == 2 and all(type(x) is int for x in entry) and entry[0] == n and entry[1] > 1, f"order {n}: bad entry")
        high = entry[1] * unit
        low = high - unit
        e = coefficients(count_matrices(n), n)
        need(value(e[0], high) <= 0, f"order {n}: no zero up to this number")
        need(positive(e[0], low), f"order {n}: not shown that there is no smaller zero")
        need(all(positive(p, high) for p in e[1:]), f"order {n}: a coefficient is not shown to be positive")
        need(before is None or high < before, f"order {n}: the zero is not smaller than the one before")
        before = low
    need(type(failing) is list and 1 <= len(failing) <= 20, "failing must be a non-empty list")
    shown = []
    for entry in failing:
        need(type(entry) is dict and set(entry) == {"a", "t"}, "failing: wrong keys")
        a, t = entry["a"], entry["t"]
        need(type(a) is list and 3 <= len(a) <= MOST and all(type(x) is int and x > 0 for x in a), "failing: a must hold positive whole numbers")
        need(type(t) is str and re.fullmatch(r"[0-9]{1,6}\.[0-9]{1,12}", t) is not None, "failing: t must be a decimal number")
        number = Fraction(t)
        matrix = [[Fraction(1, x * x + y * y + number * x * y) for y in a] for x in a]
        need(determinant(matrix) < 0, f"failing: the determinant for the order {len(a)} is not negative")
        shown.append((len(a), t))
    need(shown == sorted(shown) and len({n for n, _ in shown}) == len(shown), "failing: the orders must grow")
    last = len(zeros) + 2
    return [
        f"for 3 <= n <= {last} the first positive zero of A_n(-s) is known to {digits} decimals and all other coefficients e_(n,k)(s) of E_n are positive from 0 to this zero",
        "t_n < t for (n, t) = " + ", ".join(f"({n}, {t})" for n, t in shown),
    ]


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
