"""Independently re-check the recorded numbers on the best number of tosses, from the rules of the game.

Run from the repo root:
    uv run python problems/lose_little_best_tosses/verify.py            # result.json
    uv run python problems/lose_little_best_tosses/verify.py PATH       # another record, e.g. a control

Alice's coin shows heads with probability q, Bob's with p > q. Each tosses n times, and Alice wins if she has strictly more heads.
f(n) is her chance, the sum over i > j of C(n,i) q^i (1-q)^(n-i) C(n,j) p^j (1-p)^(n-j). Every check starts from this double sum:

  grid    for each pair (q, p): `tosses` is the first n >= 0 with f(n + 1) <= f(n).
  close   the same, and p - q is at most q(1-q)/100, and `tosses` is the formula of PROOF.md, Theorem A, without its error term.
  limits  for each n: along the curve f(n + 1) = f(n) through (q, p) = (0, 1/(n+1)) and through (n/(2n+1), (n+1)/(2n+1)), p has the
          second derivatives `at_zero` and `at_end` as a function of q. The derivatives are the only ones for which
          f(n + 1) - f(n), expanded along the curve with exact fractions, vanishes to the order needed.
  line    for each j, with q = (1 - sqrt(j/(j+1)))/2 and p = q + 1/(2(n+j)-1): `last` is the last n <= up_to for which
          f(k + 1) >= f(k), where k = n + 2j - 1; it is 0 if there is none. Numbers a + b sqrt(j(j+1)) with integers a, b are used.

That f has no second rise after the first n with f(n + 1) <= f(n) is proved in PROOF.md, Lemma 1, and is not used here.
All arithmetic is with integers and fractions. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST_TOSSES = 600
MOST_N = 12
MOST_J = 8


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object) -> bool:
    return type(x) is int


def fraction(x: object) -> Fraction:
    need(type(x) is list and len(x) == 2 and all(whole(y) for y in x) and x[1] > 0, f"{x}: a fraction must be [integer, positive integer]")
    out = Fraction(x[0], x[1])
    need([out.numerator, out.denominator] == x, f"{x} is not in lowest terms")
    return out


def wins(n: int, q: Fraction, p: Fraction) -> int:
    """f(n) times (denominator of q)^n (denominator of p)^n"""
    a, b, c, d = q.numerator, q.denominator, p.numerator, p.denominator
    alice = powers(a, b - a, n)
    bob = powers(c, d - c, n)
    total = fewer = 0
    for i in range(n + 1):
        choose = comb(n, i)
        total += choose * alice[i] * fewer
        fewer += choose * bob[i]
    return total


def powers(yes: int, no: int, n: int) -> list[int]:
    """yes^i no^(n-i) for i = 0, ..., n"""
    left, right = [1], [1]
    for _ in range(n):
        left.append(left[-1] * yes)
        right.append(right[-1] * no)
    return [left[i] * right[n - i] for i in range(n + 1)]


def first_stop(q: Fraction, p: Fraction, most: int) -> int:
    scale = q.denominator * p.denominator
    now = wins(0, q, p)
    for n in range(most + 1):
        after = wins(n + 1, q, p)
        if after <= now * scale:
            return n
        now = after
    raise Refused(f"q = {q}, p = {p}: no stop up to {most}")


def ceiling(x: Fraction) -> int:
    return -(-x.numerator // x.denominator)


def formula(q: Fraction, p: Fraction) -> int:
    d, v = p - q, q * (1 - q)
    kappa = Fraction(1 - 2 * q, 4 * q * (1 - q) ** 2)
    mu = Fraction(1 - 6 * q + 14 * q**2 - 16 * q**3 + 12 * q**4, 16 * v**3)
    return ceiling(Fraction(1, 2 * d) - Fraction(3, 2) + Fraction(1, 4 * v) - kappa * d + mu * d**2)


def check_pairs(rows: object, close: bool) -> int:
    need(type(rows) is list and len(rows) > 0, "a list of pairs must not be empty")
    seen = set()
    for row in rows:
        need(type(row) is dict and set(row) == {"q", "p", "tosses"}, "a pair must have the keys q, p, tosses")
        q, p, n = fraction(row["q"]), fraction(row["p"]), row["tosses"]
        need(0 < q < p < 1, f"q = {q}, p = {p}: 0 < q < p < 1 is needed")
        need((q, p) not in seen, f"q = {q}, p = {p} is given twice")
        seen.add((q, p))
        need(whole(n) and 0 <= n <= MOST_TOSSES, f"tosses must be an integer from 0 to {MOST_TOSSES}")
        need(first_stop(q, p, n) == n, f"q = {q}, p = {p}: {n} is not the first n with f(n + 1) <= f(n)")
        if close:
            need(p + q < 1 and 100 * (p - q) <= q * (1 - q), f"q = {q}, p = {p}: not in the range of Theorem A")
            need(formula(q, p) == n, f"q = {q}, p = {p}: the formula does not give {n}")
    return len(seen)


# Truncated power series in s = q - (end of the curve), as lists of fractions


def times(a: list[Fraction], b: list[Fraction]) -> list[Fraction]:
    return [sum((a[i] * b[k - i] for i in range(k + 1)), Fraction(0)) for k in range(len(a))]


def chance(n: int, q: list[Fraction], p: list[Fraction]) -> list[Fraction]:
    zero = [Fraction(0)] * len(q)
    one = [Fraction(1), *zero[1:]]

    def law(x: list[Fraction]) -> list[list[Fraction]]:
        other = [u - v for u, v in zip(one, x)]
        up, down = [one], [one]
        for _ in range(n):
            up.append(times(up[-1], x))
            down.append(times(down[-1], other))
        return [[comb(n, i) * c for c in times(up[i], down[n - i])] for i in range(n + 1)]

    total, fewer = zero, zero
    for mine, his in zip(law(q), law(p)):
        total = [u + v for u, v in zip(total, times(mine, fewer))]
        fewer = [u + v for u, v in zip(fewer, his)]
    return total


def gain(n: int, q0: Fraction, slopes: list[Fraction]) -> list[Fraction]:
    """f(n + 1) - f(n) along q = q0 + s, p = slopes[0] + slopes[1] s + ..., up to the power s^(len(slopes) - 1)"""
    q = [q0, Fraction(1), *[Fraction(0)] * (len(slopes) - 2)]
    return [u - v for u, v in zip(chance(n + 1, q, slopes), chance(n, q, slopes))]


def check_end(n: int, q0: Fraction, p0: Fraction, second: Fraction, lost: int) -> None:
    """f(n+1) - f(n) has the factor q^lost at this end. Along p0 + b s + (c/2) s^2 its coefficients up to s^(2 + lost) must be 0 for one b and
    for c = second. The coefficient of s^(1 + lost) has the degree 1 in b, as the lower one is 0 and f is a polynomial."""
    pad = [Fraction(0)] * lost

    def coefficients(b: Fraction, c: Fraction) -> list[Fraction]:
        return gain(n, q0, [p0, b, c * Fraction(1, 2), *pad])[lost:]

    start, moved = coefficients(Fraction(0), Fraction(0)), coefficients(Fraction(1), Fraction(0))
    need(all(x == 0 for x in gain(n, q0, [p0, Fraction(0), Fraction(0), *pad])[: lost + 1]), f"n = {n}: the end is not on the curve")
    slope = moved[1] - start[1]
    need(slope != 0, f"n = {n}: the curve is not smooth at its end")
    b = -Fraction(start[1], slope)
    right, other = coefficients(b, second), coefficients(b, second + 1)
    need(right[:2] == [0, 0], f"n = {n}: the first derivative is not found")
    need(right[2] == 0 and other[2] != 0, f"n = {n}: the second derivative at q = {q0} is not {second}")


def check_limits(rows: object) -> int:
    need(type(rows) is list and len(rows) > 0, "limits must be a list that is not empty")
    for place, row in enumerate(rows, start=1):
        need(type(row) is dict and set(row) == {"n", "at_zero", "at_end"}, "a row of limits must have the keys n, at_zero, at_end")
        n = row["n"]
        need(whole(n) and n == place <= MOST_N, f"n must run through 1, 2, ..., at most {MOST_N}")
        at_zero, at_end = fraction(row["at_zero"]), fraction(row["at_end"])
        check_end(n, Fraction(0), Fraction(1, n + 1), at_zero, 1)
        check_end(n, Fraction(n, 2 * n + 1), Fraction(n + 1, 2 * n + 1), at_end, 0)
        need(at_zero == Fraction(2 * n * n + 5 * n + 2, 6 * (n + 1)), f"n = {n}: at_zero is not the value of question 4(a)")
        need(at_end == Fraction(4 * (2 * n + 1), n * (2 * n * n + n - 1)), f"n = {n}: at_end is not the value of question 4(b)")
    return len(rows)


# Numbers a + b sqrt(m), as pairs of integers


def root_times(x: tuple[int, int], y: tuple[int, int], m: int) -> tuple[int, int]:
    return x[0] * y[0] + m * x[1] * y[1], x[0] * y[1] + x[1] * y[0]


def not_negative(a: int, b: int, m: int) -> bool:
    """a + b sqrt(m) >= 0"""
    if a >= 0 and b >= 0:
        return True
    if a < 0 and b < 0:
        return False
    return a * a >= m * b * b if a >= 0 else m * b * b >= a * a


def root_wins(n: int, q: tuple[int, int], p: tuple[int, int], one: int, m: int) -> tuple[int, int]:
    """f(n) times one^(2n), for the probabilities q/one and p/one"""

    def law(x: tuple[int, int]) -> list[tuple[int, int]]:
        up, down = [(1, 0)], [(1, 0)]
        for _ in range(n):
            up.append(root_times(up[-1], x, m))
            down.append(root_times(down[-1], (one - x[0], -x[1]), m))
        return [(comb(n, i) * u, comb(n, i) * v) for i in range(n + 1) for u, v in [root_times(up[i], down[n - i], m)]]

    total, fewer = (0, 0), (0, 0)
    for mine, his in zip(law(q), law(p)):
        part = root_times(mine, fewer, m)
        total = (total[0] + part[0], total[1] + part[1])
        fewer = (fewer[0] + his[0], fewer[1] + his[1])
    return total


def does_not_fall(j: int, n: int) -> bool:
    """f(k + 1) >= f(k) for q = (1 - sqrt(j/(j+1)))/2, p = q + 1/(2(n+j)-1), k = n + 2j - 1"""
    m, step = j * (j + 1), 2 * (n + j) - 1
    one = 2 * (j + 1) * step
    q = ((j + 1) * step, -step)  # sqrt(j/(j+1)) = sqrt(m)/(j+1)
    p = (q[0] + 2 * (j + 1), q[1])
    need(not_negative(one - p[0] - 1, -p[1], m), f"j = {j}, n = {n}: p is not below 1")
    k = n + 2 * j - 1
    after, now = root_wins(k + 1, q, p, one, m), root_wins(k, q, p, one, m)
    return not_negative(after[0] - now[0] * one**2, after[1] - now[1] * one**2, m)


def check_line(rows: object) -> list[tuple[int, int, int]]:
    need(type(rows) is list and len(rows) > 0, "line must be a list that is not empty")
    for place, row in enumerate(rows, start=1):
        need(type(row) is dict and set(row) == {"j", "last", "up_to"}, "a row of line must have the keys j, last, up_to")
        j, last, up_to = row["j"], row["last"], row["up_to"]
        need(whole(j) and j == place <= MOST_J, f"j must run through 1, 2, ..., at most {MOST_J}")
        need(whole(last) and whole(up_to) and 0 <= last < up_to and 3 * j * j < up_to <= 6 * j * j + 20, f"j = {j}: wrong range")
        need(last == 0 or does_not_fall(j, last), f"j = {j}: f falls at n = {last}")
        for n in range(last + 1, up_to + 1):
            need(not does_not_fall(j, n), f"j = {j}: f does not fall at n = {n}")
    return [(row["j"], row["last"], row["up_to"]) for row in rows]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text(), object_pairs_hook=no_repeats)
        need(type(record) is dict and set(record) == {"grid", "close", "limits", "line"}, "wrong keys")
        grid = check_pairs(record["grid"], close=False)
        close = check_pairs(record["close"], close=True)
        limits = check_limits(record["limits"])
        line = check_line(record["line"])
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(
        f"CLAIM: for the {grid} pairs q < p of result.json listed under grid, and for the {close} pairs listed under close, the first n with "
        f"f(n + 1) <= f(n) is the number given there; for each of the {close} pairs p - q <= q(1 - q)/100 holds and the number is that of the "
        f"formula in PROOF.md, Theorem A, without its error term"
    )
    print(
        f"CLAIM: for n = 1 to {limits}, the curve f(n + 1) = f(n) has p'' = (2n^2 + 5n + 2)/(6(n + 1)) at q = 0 and "
        f"p'' = 4(2n + 1)/(n(2n^2 + n - 1)) at q = n/(2n + 1)"
    )
    print(
        "CLAIM: on the line p = q + 1/(2(n + j) - 1) with q = (1 - sqrt(j/(j + 1)))/2 and k = n + 2j - 1, the last n for which f(k + 1) >= f(k), "
        "as (j, last n, all n up to): " + ", ".join(f"({j}, {last}, {up_to})" for j, last, up_to in line)
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
