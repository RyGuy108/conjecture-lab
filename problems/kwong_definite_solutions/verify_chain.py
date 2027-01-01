"""Independently re-check the certificate for the orders n >= 15 in PROOF.md, sections 11 and 12.

Run from the repo root:
    uv run python problems/kwong_definite_solutions/verify_chain.py            # chain.json
    uv run python problems/kwong_definite_solutions/verify_chain.py PATH       # another record, e.g. a control

Part 1, "radii": for each order n from 15 on the record has a number R = z / 10^digits. The script takes a rational c with c <= cosh(pi / R) and
finds a polynomial P of degree less than n with L(P^2) < 0, where L is the functional w^(2m) -> (-1)^m f^(2m)(0), f = 1/(cosh x + c). How P is found
does not matter: its coefficients are whole numbers, and L(P^2) is computed exactly. So the matrix M_n(2c) is not positive semidefinite, and
r > R for every t = 2 cosh(pi / r) with 2 < t <= 2 + s_n. Then the script runs the recursion of section 11 from the stage M = n + 10 down to the
stage 1 for this R, and checks that all its conditions hold and that the lower bounds for al_0, ..., al_n at the stage 1 are positive.
Part 2, "uniform": for N = "from" and eta = "ratio" it runs the recursion of section 12, whose numbers hold for all n >= N at once.

Arithmetic: whole numbers; a real number x >= 0 is held as a whole number near x * 2^120, rounded up where an upper bound is needed and down where
a lower bound is needed. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import comb, factorial, isqrt
from pathlib import Path

RECORDED = Path(__file__).with_name("chain.json")
FIRST = 15
EXTRA = 10  # the recursion for one order starts at the stage n + EXTRA
PASSES = 8
ONE = 1 << 120
# pi = 3.14159265358979323846264338327950288...
PI_LOW = Fraction(31415926535897932384626433832795, 10**31)
PI_HIGH = PI_LOW + Fraction(1, 10**31)


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def up(x: Fraction) -> int:
    return -(-x.numerator * ONE // x.denominator)


def down(x: Fraction) -> int:
    return x.numerator * ONE // x.denominator


def times_up(x: int, y: int) -> int:
    return -(-x * y // ONE)


def times_down(x: int, y: int) -> int:
    return x * y // ONE


def over_up(x: int, y: int) -> int:
    need(y > 0, "a denominator is not positive")
    return -(-x * ONE // y)


def over_down(x: int, y: int) -> int:
    need(y > 0, "a denominator is not positive")
    return x * ONE // y


def exp_up(x: int) -> int:
    """An upper bound of e^x for x >= 0: once k >= 2x the rest of the series is at most its last term."""
    term = total = ONE
    k = 0
    while k * ONE < 2 * x or term > 4:
        k += 1
        term = -(-term * x // (k * ONE))
        total += term
    return total + term


def bound_b(beta: int, gamma: int) -> int:
    """An upper bound of beta (1 - y) e^(gamma y) for 0 <= y <= 1."""
    return beta if gamma <= ONE else over_up(times_up(beta, exp_up(gamma - ONE)), gamma)


# ---------- part 1


def below_cosh(radius: Fraction) -> tuple[int, int]:
    """A rational number c = p / q with c <= cosh(pi / radius), from the start of the series of cosh."""
    x, q = PI_LOW * Fraction(radius.denominator, radius.numerator), 10**12
    partial = sum((x ** (2 * k) * Fraction(1, factorial(2 * k)) for k in range(8)), Fraction(0))
    return partial.numerator * q // partial.denominator, q


def moments(p: int, q: int, number: int) -> list[int]:
    """(-1)^m f^(2m)(0) (p + q)^(m + 1) for f = 1/(cosh x + p/q): from (cosh x + p/q) f = 1, derivative by derivative."""
    out = [q]
    for m in range(1, number):
        out.append(q * sum((-1) ** (j + 1) * comb(2 * m, 2 * j) * (p + q) ** (j - 1) * out[m - j] for j in range(1, m + 1)))
    return out


def form_is_negative(p: int, q: int, n: int) -> bool:
    """Look for P of degree k < n with L(P^2) < 0 among rounded orthogonal polynomials, and test it exactly."""
    exact = moments(p, q, n)
    digits = 10 ** (60 + 5 * n)
    values = [x * digits // (p + q) ** (m + 1) for m, x in enumerate(exact)]

    def moment(i: int) -> int:
        return values[i // 2] if i % 2 == 0 else 0

    old, now, size_old = [0], [digits], 1
    for k in range(n):
        size = sum(c * moment(i + k) for i, c in enumerate(now)) // digits
        if size <= 0:
            total = 0
            for s in range(2 * k + 1):
                if s % 2 == 0:
                    square = sum(now[i] * now[s - i] for i in range(max(0, s - k), min(k, s) + 1))
                    total += square * exact[s // 2] * (p + q) ** (k - s // 2)
            return total < 0
        later = [0, *now]
        if k:
            for i, c in enumerate(old):
                later[i] -= c * size // size_old
        old, now, size_old = now, later, size
    return False


def chain(n: int, radius: Fraction) -> int:
    """The recursion of section 11 for r >= radius; a lower bound (times ONE) for al_k / ((k + 1) T), k <= n, at the stage 1."""
    start, square = n + EXTRA, radius * radius
    top = 2 * start
    last = n + start - 1
    half_a = up(PI_HIGH * Fraction(radius.denominator, 2 * radius.numerator))
    eps = [0]
    for k in range(1, top + 1):
        eps.append(over_up(up(Fraction(k * (k + 1), 4 * start * start) * Fraction(square.denominator, square.numerator)), ONE - eps[-1]))
    need(2 * max(eps) < ONE, f"order {n}: eps is too large at the start")
    tail = up(Fraction(2 * start * start, 2 * start + 1))
    high = [times_up(up(Fraction(k + 2, 2)), ONE + half_a) for k in range(top + 1)]
    for _ in range(PASSES):
        tau = [high[0]]
        for k in range(1, top + 1):
            tau.append(over_up(high[k] * (k + 1) + times_up(eps[k], tau[-1]), ONE - eps[k]))
        g = [0] + [times_up(eps[k], tau[k - 1] + tau[k]) for k in range(1, top + 1)]
        top -= 1
        away = [-(-times_up(tail, g[k] + g[k + 1]) // (k + 1)) for k in range(top + 1)]
        high = [min(high[k], ONE + away[k]) for k in range(top + 1)]
    need(top >= last, f"order {n}: too few indices")
    low, high = [ONE - away[k] for k in range(last + 1)], high[: last + 1]
    beta = [ONE] + [exp_up(times_up(tail, over_up(eps[k - 1], ONE - eps[k - 1]))) for k in range(1, last + 1)]
    gamma = []
    for k in range(last + 1):
        slope = over_up(tau[k], down(radius))
        gamma.append(-(-2 * times_up(slope, slope) // (2 * start + 1)))
    for stage in range(start, 1, -1):
        last = n + stage - 1
        need(min(low) >= 0, f"order {n}: a lower bound is negative at the stage {stage}")
        rho = radius * stage
        rho_square = rho * rho
        eps, tau = [0], [high[0]]
        for k in range(1, last + 1):
            b = ONE if k <= 2 * stage + 2 else bound_b(beta[k], gamma[k])
            part = up(Fraction(k * (k + 1) * rho_square.denominator, 4 * rho_square.numerator))
            eps.append(over_up(times_up(b, part), ONE - eps[-1]))
            need(2 * eps[k] < ONE, f"order {n}: eps is too large at the stage {stage}")
            tau.append(over_up(high[k] * (k + 1) + times_up(eps[k], tau[-1]), ONE - eps[k]))
        new_low, new_high, new_beta, new_gamma = [], [], [ONE], [0]
        for k in range(last):
            new_low.append(times_down(low[k], ONE - eps[k + 1]) - -(-times_up(eps[k + 1], tau[k + 1]) // (k + 1)))
            new_high.append(-(-tau[k] // (k + 1)))
            if k:
                above, below = over_up(tau[k], down(rho)), over_down(low[k - 1] * k, up(rho))
                new_gamma.append(gamma[k] + max(0, times_up(above, above) - times_down(below, below)))
                new_beta.append(over_up(beta[k], ONE - eps[k - 1]))
        low, high, beta, gamma = new_low, new_high, new_beta, new_gamma
    need(len(low) == n + 1, f"order {n}: wrong number of indices at the end")
    return min(low)


# ---------- part 2


def smaller_root(x: int) -> int:
    """An upper bound of the smaller root of e (1 - e) = x."""
    need(0 <= 4 * x < ONE, "the equation e (1 - e) = x has no root")
    return (ONE - isqrt((ONE - 4 * x) * ONE) + 2) // 2


def uniform(first: int, eta: Fraction) -> None:
    """The recursion of section 12 for all n >= first and r >= eta n."""
    inverse = Fraction(eta.denominator, eta.numerator)
    start = first + 6
    half = Fraction(2, 2 * start + 1)  # 1 / (M + 1/2)
    # The start, at the stage M = n + 6.
    size = (Fraction(start, first) * inverse) ** 2 * (1 + Fraction(1, 2 * start))
    e0 = smaller_root(up(size * Fraction(1, start * start)))
    c0 = over_up(up(size), ONE - e0)
    kappa = over_up(4 * c0, ONE - 2 * e0)
    step = times_up(kappa, up(half))
    a = ONE + times_up(times_up(step, (start + 1) * ONE), ONE + up(PI_HIGH * inverse * Fraction(1, 2 * first)))
    for _ in range(2):
        a = ONE + times_up(step, a)
    away = times_up(step, a)
    low, high = ONE - away, ONE + away
    beta = exp_up(times_up(over_up(c0, ONE - e0), up(half)))
    slope = over_up(times_up(a, up(Fraction(2 * first + 6, first) * inverse)), ONE - 2 * e0)
    gamma = times_up(times_up(slope, slope), up(half))
    least, most = ONE - times_up(c0, up(half)), beta
    # From the stage n + 6 down to the stage N + 6, for n > N.
    need(Fraction(2 * 10000, 27182) + Fraction(1, 4) < Fraction(986, 1000) and Fraction(10000, 27182) < Fraction(368, 1000), "2/e + 1/4 and 1/e")
    sum_q = up((half + Fraction(986, 1000 * first)) * inverse**2)
    sum_s = up((half + Fraction(368, 1000 * first)) * inverse**2 * Fraction(1, first))
    q = up(((Fraction(1, first + 7) + Fraction(1, first)) * inverse) ** 2)
    cap, gap = up(Fraction(6, 5)), up(Fraction(1, 10))
    e = smaller_root(times_up(cap, q) // 4 + 1)
    sum_e = over_up(times_up(cap, sum_q), 4 * (ONE - e))
    high = times_up(high, exp_up(over_up(2 * sum_e, ONE - 2 * e)))
    low -= times_up(sum_e, low + over_up(high, ONE - 2 * e))
    beta = times_up(beta, exp_up(over_up(sum_e, ONE - e)))
    ratio = over_up(high, ONE - 2 * e)
    gamma += times_up(times_up(ratio, ratio), sum_q)
    square = times_down(ONE - e, ONE - e)
    g = over_up(times_up(cap, q), 4 * square)
    factor = over_up(ONE, times_down(square, ONE - g))
    share = times_up(gap, sum_q) // 4 + 1
    most = times_up(most, exp_up(times_up(factor, share)))
    least -= times_up(factor, times_up(most, sum_s) + share)
    need(beta <= cap and gamma <= ONE and most <= cap and most - least <= gap, "uniform: the bounds used above the stage N + 6 do not hold")
    # From the stage N + 6 down to the stage 1.
    for stage in range(start, 1, -1):
        need(low >= 0, f"uniform: a lower bound is negative at the stage {stage}")
        root = (Fraction(1, stage) + Fraction(1, first)) * inverse
        q, s = up(root * root), up(root * inverse * Fraction(1, stage * first))
        e = smaller_root(times_up(bound_b(beta, gamma), q) // 4 + 1)
        ratio = over_up(high, ONE - 2 * e)
        low, high, beta, gamma = times_down(low, ONE - e) - times_up(e, ratio), ratio, over_up(beta, ONE - e), gamma + times_up(times_up(ratio, ratio), q)
        e = smaller_root(times_up(most, q) // 4 + 1)
        square = times_down(ONE - e, ONE - e)
        g = over_up(times_up(most, q), 4 * square)
        need(g < ONE, "uniform: g is too large")
        factor = over_up(ONE, times_down(square, ONE - g))
        share = times_up(most - least, q) // 4 + 1
        least, most = least - times_up(least, times_up(factor, times_up(least, s) + share)), most + times_up(most, times_up(factor, share))
    need(low > 0, "uniform: the lower bound at the stage 1 is not positive")
    # The last 9 rows of J; cos^2(pi/10) = (5 + 5^(1/2)) / 8 and 5^(1/2) > 2.236.
    need(2236**2 < 5 * 1000**2, "5^(1/2) > 2.236")
    eigenvalue_square = times_down(least, down(Fraction(first - 7, first) ** 2 * Fraction(5000 + 2236, 8000)))
    need(eigenvalue_square > up(eta * eta), "uniform: the largest eigenvalue is not shown to be above eta n")


def check(record: object) -> list[str]:
    need(type(record) is dict and set(record) == {"digits", "radii", "uniform"}, "wrong keys")
    digits, radii, rest = record["digits"], record["radii"], record["uniform"]
    need(type(digits) is int and 1 <= digits <= 12, "bad number of digits")
    need(type(radii) is list and len(radii) <= 300, "radii must be a list")
    need(type(rest) is dict and set(rest) == {"from", "ratio"}, "uniform: wrong keys")
    first, ratio = rest["from"], rest["ratio"]
    need(type(first) is int and FIRST < first <= 1000, "uniform: bad first order")
    need(type(ratio) is list and len(ratio) == 2 and all(type(x) is int for x in ratio) and 0 < ratio[0] < ratio[1] <= 1000, "uniform: bad ratio")
    need(len(radii) == first - FIRST, "the two parts do not cover all orders")
    uniform(first, Fraction(ratio[0], ratio[1]))
    for n, entry in enumerate(radii, start=FIRST):
        need(type(entry) is list and len(entry) == 2 and all(type(x) is int for x in entry) and entry[0] == n and entry[1] > 0, f"order {n}: bad entry")
        radius = Fraction(entry[1], 10**digits)
        need(3 < radius < n, f"order {n}: the radius is out of range")
        need(form_is_negative(*below_cosh(radius), n), f"order {n}: no polynomial P with L(P^2) < 0")
        need(chain(n, radius) > 0, f"order {n}: the lower bound at the stage 1 is not positive")
    return [
        f"for {FIRST} <= n <= {first - 1} the recursion of PROOF.md, section 11, started at a number that is shown to be below r_n, ends with positive lower bounds, as the hypothesis (H) needs",
        f"for all n >= {first} the recursion of PROOF.md, section 12, started at r = {ratio[0]} n / {ratio[1]}, ends with positive lower bounds, as the hypothesis (H) needs, and shows r_n > {ratio[0]} n / {ratio[1]}",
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
