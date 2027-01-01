"""Compute the best number of tosses, and the numbers around it, by the short rules of PROOF.md.

Run from the repo root:
    uv run python problems/lose_little_best_tosses/search.py             # writes result.json
    uv run python problems/lose_little_best_tosses/search.py PATH        # writes there
    uv run python problems/lose_little_best_tosses/search.py --sample    # how often the formulas of question 5 hold; writes nothing
    uv run python problems/lose_little_best_tosses/search.py --line 12   # last n on the line of section 7 for j = 1, ..., 12; writes nothing

Z_n is the chance that both have the same number of heads after n tosses each. f(n + 1) > f(n) exactly if Z_(n+1) < (1 - p + q) Z_n (PROOF.md,
Lemma 1), and Z_n obeys the three-term rule of the Legendre polynomials. This program uses floating-point numbers with 50 digits; verify.py
checks what it writes from the rules of the game with integers.
"""

from __future__ import annotations

import json
import random
import sys
from collections.abc import Iterator
from fractions import Fraction
from math import ceil
from pathlib import Path

from mpmath import mp, mpf, sqrt

HERE = Path(__file__).parent
CLOSE = {  # q, and the numbers m with p = q + 1/m
    Fraction(3, 20): (785, 800),
    Fraction(1, 5): (625, 640, 700),
    Fraction(1, 4): (534, 550, 600),
    Fraction(3, 10): (477, 500, 550),
    Fraction(7, 20): (440, 460, 500),
    Fraction(2, 5): (417, 430, 450),
    Fraction(9, 20): (405, 420, 500),
}


def ratios(q: mpf, p: mpf) -> Iterator[mpf]:
    """Z_(n+1)/Z_n for n = 0, 1, 2, ...: with A = 1 - p - q + 2pq and w = 1 - p - q, (n + 1) Z_(n+1) = (2n + 1) A Z_n - n w^2 Z_(n-1)"""
    a, w = 1 - p - q + 2 * p * q, 1 - p - q
    r = a
    yield r
    n = 1
    while True:
        r = ((2 * n + 1) * a - n * w * w / r) / (n + 1)
        yield r
        n += 1


def best(q: mpf, p: mpf) -> int:
    for n, r in enumerate(ratios(q, p)):
        if r >= 1 - p + q - mpf(10) ** -40:  # equality occurs in the grid, e.g. for q = 1/4, p = 3/4
            return n
    raise AssertionError


def last_rise(j: int, up_to: int) -> int:
    q, last = (1 - sqrt(mpf(j) / (j + 1))) / 2, 0
    for n in range(1, up_to + 1):
        d = mpf(1) / (2 * (n + j) - 1)
        for k, r in enumerate(ratios(q, q + d)):
            if k == n + 2 * j - 1:
                last = n if r <= 1 - d else last
                break
    return last


def pair(x: Fraction) -> list[int]:
    return [x.numerator, x.denominator]


def row(q: Fraction, p: Fraction) -> dict[str, object]:
    return {"q": pair(q), "p": pair(p), "tosses": best(mpf(q.numerator) / q.denominator, mpf(p.numerator) / p.denominator)}


def build() -> dict[str, object]:
    return {
        "grid": [row(Fraction(a, 20), Fraction(b, 20)) for a in range(1, 19) for b in range(a + 1, 20)],
        "close": [row(q, q + Fraction(1, m)) for q, ms in CLOSE.items() for m in ms],
        "limits": [
            {"n": n, "at_zero": pair(Fraction(2 * n * n + 5 * n + 2, 6 * (n + 1))), "at_end": pair(Fraction(4 * (2 * n + 1), n * (2 * n * n + n - 1)))}
            for n in range(1, 13)
        ],
        "line": [{"j": j, "last": last_rise(j, 3 * j * j + 10), "up_to": 3 * j * j + 10} for j in range(1, 9)],
    }


def sample(seed: int = 5) -> None:
    """Points of the rescaled domain X = p + q in (0, 1), Y = 1/(2(p - q)) - 1/2 with Y uniform in (M/2, M)"""
    random.seed(seed)
    for most, count in ((10, 2000), (30, 2000), (100, 2000), (300, 1000), (1000, 300)):
        tried = wrong_formula = wrong_root = 0
        while tried < count:
            x, y = mpf(random.random()), most * mpf(1 + random.random()) / 2
            d = 1 / (2 * y + 1)
            q, p = (x - d) / 2, (x + d) / 2
            if q <= 0:
                continue
            tried += 1
            n = best(q, p)
            b = p * p - 3 * p * q - p + q * q + 2 * q
            root = (-b + sqrt(b * b + 2 * d * (1 - p) * q * (1 - 3 * d))) / (2 * d * d)
            wrong_formula += n != ceil(1 / (2 * d) - mpf(3) / 2 + 1 / (4 * p * (1 - p)))
            wrong_root += n != ceil(root)
        print(f"Y from {most // 2} to {most}: {count} points, N differs from the formula of 5(b) in {wrong_formula} and from N^- in {wrong_root}")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    mp.dps = 50
    if args[:1] == ["--sample"]:
        sample()
        return 0
    if args[:1] == ["--line"]:
        for j in range(1, int(args[1]) + 1):
            print(f"j = {j}: last n = {last_rise(j, 6 * j * j + 20)} of all n up to {6 * j * j + 20}", flush=True)
        return 0
    path = Path(args[0]) if args else HERE / "result.json"
    lists = build()
    body = ",\n".join(f' "{key}": [\n' + ",\n".join("  " + json.dumps(r) for r in rows) + "\n ]" for key, rows in lists.items())
    path.write_text("{\n" + body + "\n}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
