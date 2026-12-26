"""Every computed number of the paper, from problems/pframe_circle_ngon (verify.py and result.json), and tests of what the paper words differently.

    uv run python papers/pframe_polygon/check_numbers.py

It prints the tables and numbers and exits with 1 if a test fails. The proof itself rests on verify.py, not on this file.
"""

from __future__ import annotations

import cmath
import itertools
import json
import math
import random
import re
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

PAPER = Path(__file__).resolve().parent
FOLDER = PAPER.parents[1] / "problems" / "pframe_circle_ngon"
sys.path.insert(0, str(FOLDER))

import verify
from verify import ONE, Majorant

failed = 0


def test(ok: bool, name: str) -> None:
    global failed
    if not ok:
        failed += 1
        print("FAIL", name)


def coefficients(s: float, last: int) -> list[float]:
    """c_0, ..., c_last by the recurrence of the paper from c_0 = the mean of cos^{2s}."""
    c = [math.exp(math.lgamma(2 * s + 1) - 2 * math.lgamma(s + 1) - s * math.log(4))]
    for k in range(last):
        c.append(c[-1] * (s - k) / (s + k + 1))
    return c


def energy(z: list[complex], s: float) -> float:
    return sum(
        ((1 + (a / b).real) / 2) ** s
        for a, b in itertools.permutations(z, 2)
        if (a / b).real > -1
    )


def polygon(n: int) -> list[complex]:
    return [cmath.exp(2j * math.pi * j / n) for j in range(n)]


def recurrence() -> None:
    """Lemma 2.1: the coefficients by the midpoint rule, and the energy as a series."""
    for s in (1.3, 2.5, 3.9):
        c = coefficients(s, 2000)
        points = 1 << 13
        for k in range(8):
            mean = (
                sum(
                    abs(math.cos(math.pi * (i + 0.5) / points)) ** (2 * s)
                    * math.cos(2 * math.pi * k * (i + 0.5) / points)
                    for i in range(points)
                )
                / points
            )
            test(abs(mean - c[k]) < 1e-7, f"c_{k} for s = {s}")
        rng = random.Random(1)
        for n in (5, 6, 7):
            z = [cmath.exp(2j * math.pi * rng.random()) for _ in range(n)]
            series = n * n * c[0] + 2 * sum(
                c[k] * abs(sum(w**k for w in z)) ** 2 for k in range(1, 2001)
            )
            test(
                abs(series - n - energy(z, s)) < 1e-4,
                f"the series for N = {n}, s = {s}",
            )


def large() -> None:
    m = 40
    terms = [m / (m - i) / math.sqrt(comb(2 * m, i)) for i in (1, 2, 3)]
    rest = m * (1 + math.log(m)) / math.sqrt(comb(2 * m, 4))
    kappa = 1 + sum(terms) + rest
    sigma = 1.3 * math.sqrt(2 * m + 3) / m
    print(
        "Section 4, m = 40: i = 1, 2, 3:",
        *(f"{x:.4f}" for x in terms),
        f"rest {rest:.4f} kappa {kappa:.4f}",
    )
    print(
        f"  sigma' <= {sigma:.4f}, (e^x - 1)/x at 0.297: {math.expm1(0.297) / 0.297:.4f}"
    )
    first = 7.16**2 * (1 / (2 * m) + 6 / ((2 * m + 1) * 2 * m * (2 * m - 2)))
    second = (
        6.66**2
        / (4 * m * m)
        * 2
        * (2 * m - 1)
        * (2 * m - 2)
        * (2 * m - 3)
        / (2 * m - 4)
        / 2 ** (2 * m - 4)
    )
    print(f"  one turn {first:.4f}, more turns {second:.1e}")
    test(kappa < 1.3 and sigma < 0.297 and first < 0.643 and second < 1e-3, "Section 4")


def ratio(major: Majorant, q: int, cap: bool, against: int) -> float:
    return major.bad(major.roots(q), cap) / against


def seven(major: Majorant, start: int) -> int:
    """The number of boxes for N = 7, with the rule of verify.check_n."""
    w, count = major.w[1:], 0
    stack = [((0, 0, 0), tuple(major.roots(major.q_star)[1:]))]
    while stack:
        low, high = stack.pop()
        q_low = sum(c * (x * x // ONE) for c, x in zip(w, low, strict=True))
        if (
            q_low >= major.q_star
            or sum(c * verify.mul_up(x, x) for c, x in zip(w, high, strict=True))
            <= start
        ):
            continue
        count += 1
        if major.bad([0, *high], cap=True) <= q_low:
            continue
        i = max(range(3), key=lambda j: w[j] * (high[j] - low[j]) ** 2)
        mid = (low[i] + high[i]) // 2
        stack += [
            (low, (*high[:i], mid, *high[i + 1 :])),
            ((*low[:i], mid, *low[i + 1 :]), high),
        ]
    return count


def finite(record: dict) -> None:
    print("Section 5: N, Q*, number of cut points, q_0, R(q_0)/q_0")
    worst = 0.0
    for n in range(6, record["n_max"] + 1):
        major = Majorant(n)
        cuts = [Fraction(x) for x in record["cuts"][str(n)]]
        q = [verify.lo(x) for x in cuts]
        start = ratio(major, q[0], False, q[0])
        steps = [ratio(major, b, True, a) for a, b in itertools.pairwise(q)]
        worst = max(worst, start, *steps)
        test(max(start, *steps, 0) <= 1, f"N = {n}")
        if n <= 12 or n in (20, 40, 81):
            print(
                f"  {n:2d} {major.q_star / ONE:8.4f} {len(q):2d} {float(cuts[0]):8.4f} {start:.4f}"
            )
        if n == 7:
            count = seven(major, q[0])
            print("     boxes for N = 7:", count)
            test(count == 528, "boxes for N = 7")
        if len(q) == 1 and n != 7:
            test(q[0] >= major.q_star, f"one cut point for N = {n}")
    test(0.99998 < worst < 0.99999, "the largest quotient of all")
    several = [n for n in range(6, 82) if len(record["cuts"][str(n)]) > 1]
    single = max(
        ratio(
            Majorant(n),
            verify.lo(Fraction(record["cuts"][str(n)][-1])),
            False,
            verify.lo(Fraction(record["cuts"][str(n)][-1])),
        )
        for n in range(10, 82)
    )
    test(single < 0.391, "the largest quotient for N >= 10")
    print(
        "  several cut points:",
        several,
        f"; largest R(q_0)/q_0 for N >= 10: {single:.4f}; largest quotient of all: {worst:.6f}",
    )


def five(record: dict) -> None:
    last = 1000
    q_star = 25 * sum(
        1 / comb(k + 1, 3) for k in range(3, last) if (k % 2 and k % 5) or k % 10 == 0
    )
    print(
        f"Section 6: Q* = {q_star:.4f}; |e_1| < {math.sqrt(7.4 / 4):.4f}, |e_2| < {(7.4 / 4 + math.sqrt(7.4)) / 2:.4f}"
    )
    boxes_of: list[int] = []
    losses: list[float] = []
    for part in record["five"]:
        t1, t2, rho = (Fraction(part[x]) for x in ("from", "to", "rho"))
        boxes = verify.check_boxes(t1, t2, rho, part["terms"])
        loss = verify.tail_loss(part["terms"], t1, t2) / ONE
        boxes_of.append(boxes)
        losses.append(loss)
        print(
            f"  {part['from']:>5} {part['to']:>5} rho {part['rho']:>5} K {part['terms']} {part['near']:10} boxes {boxes:5d} L {loss:.4f}"
        )
    print("  boxes:", sum(boxes_of))
    test(sum(boxes_of) == 59246, "the sum of the boxes")
    test(0.0017 < min(losses) and max(losses) < 0.0294, "the range of L")
    test(q_star < 7.4 and 7.4 / 4 < 1.37**2, "Q* and |e_1| for N = 5")
    test((7.4 / 4 + math.sqrt(7.4)) / 2 < 2.3, "|e_2| for N = 5")
    table_five(record, boxes_of)


def number(cell: str) -> Fraction:
    """A cell of a table as an exact number: $6.205$, $\\frac1{50}$, $\\frac{13}{40}$, $3252$."""
    cell = cell.strip().strip("$").replace("{", " ").replace("}", " ")
    if "frac" in cell:
        digits = cell.replace("\\frac", " ").split()
        top, bottom = digits if len(digits) == 2 else (digits[0][0], digits[0][1:])
        return Fraction(int(top), int(bottom))
    return Fraction(cell)


def rows(name: str) -> list[list[str]]:
    """The rows of the only table of a file, as lists of cells."""
    text = (PAPER / name).read_text(encoding="utf-8")
    body = text.split("\\begin{tabular}")[1].split("\\end{tabular}")[0]
    lines = [
        x.split("\\\\")[0].replace("\\rule{0pt}{11pt}", "") for x in body.splitlines()
    ]
    return [x.split("&") for x in lines if re.match(r"\$(\\frac)?[0-9]", x)]


def up3(x: Fraction) -> Fraction:
    """x rounded up to three decimals."""
    return Fraction(math.ceil(1000 * x), 1000)


def table_finite(record: dict) -> None:
    """Table 1: Q* and the quotient rounded up to three decimals, the cut points exact."""
    table = rows("sec_finite.tex")
    test(len(table) == 10, "Table 1: number of rows")
    for cells in table:
        n = int(number(cells[0]))
        major = Majorant(n)
        cuts = [Fraction(x) for x in record["cuts"][str(n)]]
        q = verify.lo(cuts[0])
        quotient = Fraction(major.bad(major.roots(q), False), q)
        test(
            number(cells[1]) == up3(Fraction(major.q_star, ONE)),
            f"Table 1, N = {n}: Q*",
        )
        test(number(cells[2]) == cuts[0], f"Table 1, N = {n}: q_0")
        test(number(cells[3]) == up3(quotient), f"Table 1, N = {n}: the quotient")
        further = [number(x) for x in cells[4].split(",") if "$" in x]
        test(further == cuts[1:], f"Table 1, N = {n}: further cut points")


def table_five(record: dict, boxes: list[int]) -> None:
    """Table 2: every entry is exact."""
    table = rows("sec_five.tex")
    halves = [r[:6] for r in table] + [r[6:] for r in table]
    test(len(halves) == len(record["five"]), "Table 2: number of rows")
    for cells, part, count in zip(halves, record["five"], boxes, strict=True):
        name = f"Table 2, from {part['from']}"
        for cell, key in zip(cells[:3], ("from", "to", "rho"), strict=True):
            test(number(cell) == Fraction(part[key]), f"{name}: {key}")
        lemma = "lem:near1" if part["near"] == "curvature" else "lem:near2"
        test(lemma in cells[3], f"{name}: the lemma")
        test(int(number(cells[4])) == part["terms"], f"{name}: K")
        test(int(number(cells[5])) == count, f"{name}: boxes")


def lower_end() -> None:
    """Section 7: the energy difference F(s) of the configuration with e_m = u, at s just above and below m - 1."""
    for n in (5, 6, 7, 8, 9):
        m, u = n // 2, 0.3
        # the roots of x^N + (-1)^m u x^{N-m} + (-1)^{N-m} u x^m + (-1)^N (one term 2 u' for N = 2m) by bisection on the circle
        shift = 0 if n % 2 else math.pi / 2

        def g(theta: float) -> float:
            if n % 2:
                return math.sin(n * theta / 2) + (-1) ** m * u * math.sin(theta / 2)
            return 2 * math.cos(m * theta) + (-1) ** m * u

        z = []
        for j in range(n):
            a = (2 * math.pi * j - math.pi + 2 * shift) / n
            b = a + 2 * math.pi / n
            for _ in range(80):
                mid = (a + b) / 2
                if g(a) * g(mid) <= 0:
                    b = mid
                else:
                    a = mid
            z.append(cmath.exp(1j * a))
        sums = [abs(sum(w**k for w in z)) for k in range(1, m + 1)]
        test(
            max(sums[:-1]) < 1e-9 and abs(sums[-1] - m * u) < 1e-9,
            f"power sums, N = {n}",
        )
        above, at, below = (
            energy(z, m - 1 + t) - energy(polygon(n), m - 1 + t)
            for t in (0.01, 0.0, -0.01)
        )
        test(above > 1e-6 and abs(at) < 1e-9 and below < -1e-6, f"lower end, N = {n}")
        print(
            f"  N = {n}: difference at p = 2m - 1.98, 2m - 2, 2m - 2.02: {above:.2e} {at:.0e} {below:.2e}"
        )


def main() -> int:
    record = json.loads((FOLDER / "result.json").read_text(encoding="utf-8"))
    recurrence()
    large()
    finite(record)
    table_finite(record)
    five(record)
    print("Section 7, u = 0.3:")
    lower_end()
    print("failures:", failed)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
