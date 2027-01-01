"""Test the lemmas and displayed formulas of PROOF.md on examples, from the definitions.

Run from the repo root: uv run python problems/curve_to_ellipse_steps/check_lemmas.py [--self-test]

The closed form (3), the bound (4) and the sum behind (5) are checked with whole numbers and fractions; the rest uses floating-point numbers
and is evidence only. --self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from fractions import Fraction
from math import comb, e, exp, factorial, floor, log, sqrt

import mpmath as mp
import numpy as np

RHO = (1 + sqrt(2)) ** 2


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def close(x: complex, y: complex, error: float = 1e-9) -> bool:
    return abs(x - y) <= error * max(1, abs(x), abs(y))


def integral(f: Callable[[float], float], ends: list[float], parts: int = 400) -> float:
    """Gauss quadrature on parts of each interval; the parts get smaller towards both ends."""
    x, w = np.polynomial.legendre.leggauss(12)
    total = 0.0
    for a, b in zip(ends, ends[1:]):
        u = np.linspace(0, 1, parts + 1)
        cut = a + (b - a) * u**3 * (10 - 15 * u + 6 * u * u)
        mid, half = (cut[1:] + cut[:-1]) / 2, (cut[1:] - cut[:-1]) / 2
        total += float(np.sum(half[:, None] * w * f(mid[:, None] + half[:, None] * x)))
    return total


def log_c(l: int, steps: list[int]) -> float:
    return float(np.sum(np.log(np.abs(1 - (l / np.array(steps, dtype=float)) ** 2)))) if steps else 0.0


def boxes(widths: list[float], y: np.ndarray) -> np.ndarray:
    """The Fourier transform of the convolution of uniform densities on [-r/(2 pi), r/(2 pi)], from a closed form for each of them."""
    out = np.ones_like(y)
    for r in widths:
        half = r / (2 * np.pi)
        out = out * np.sin(2 * np.pi * y * half) / (2 * np.pi * y * half)
    return out


def section_steps(change: str = "") -> None:
    """Section 0 and Theorem 1: the action of P_k on curves, and the locality (2)."""
    # P_k on a sum of e_l, with D^2 taken as a second difference of the curve itself
    rng = np.random.default_rng(1)
    for _ in range(20):
        coefficient = rng.normal(size=7) + 1j * rng.normal(size=7)
        k, t, step = int(rng.integers(2, 6)), float(rng.random()), 1e-4
        z = [sum(a * np.exp(2j * np.pi * l * (t + i * step)) for l, a in zip(range(-3, 4), coefficient)) for i in (-1, 0, 1)]
        left = z[1] + (z[0] - 2 * z[1] + z[2]) / step**2 / (2 * np.pi * k) ** 2
        right = sum(a * (1 - l * l / k**2) * np.exp(2j * np.pi * l * t) for l, a in zip(range(-3, 4), coefficient))
        need(close(left, right, 1e-5), "P_k e_l")
    # g: the convolution of 14 uniform densities, mean 1, support in (-1/8, 1/8)
    widths = [0.05] * 14
    need(sum(widths) / (2 * np.pi) < 1 / 8, "support of g")
    l = np.arange(1, 6001, dtype=float)
    hat = boxes(widths, l)
    shift = 0.3 if change != "point on the arc" else 0.05
    for m in (1, 2, 3, 4, 5):
        factor = np.ones_like(l)
        for k in range(2, m + 1):
            factor *= 1 - l**2 / k**2
        for t in (shift, 0.45, 0.6):
            value = 1 + 2 * float(np.sum(hat * factor * np.cos(2 * np.pi * l * t)))
            need(abs(value) < 1e-4, f"(2): T_{m} g is not 0 at {t}")
            need(abs(1 + hat[0] * np.cos(2 * np.pi * t)) > 1e-3, "Eg is 0")
    # a closed curve with a straight piece, and one that is strictly convex
    s = np.linspace(0, 1, 40001)
    bump = np.where((4 * s) % 1 < 0.5, np.sin(2 * np.pi * ((4 * s) % 1)) ** 4, 0)
    speed = np.exp(1j * np.pi / 2 * np.concatenate([[0], np.cumsum((bump[1:] + bump[:-1]) / 2)]) / (np.sum(bump) / 4))
    need(abs(np.sum(speed[:-1]) / 40000) < 1e-3, "the curve with straight pieces does not close")
    t = np.linspace(0, 1, 2001)
    size = 1000.0 if change != "small circle" else 0.5
    first = 2j * np.pi * size * np.exp(2j * np.pi * t) - 4 * np.pi * sum(j * h * np.sin(2 * np.pi * j * t) for j, h in zip(range(1, 400), hat))
    second = -4 * np.pi**2 * size * np.exp(2j * np.pi * t) - 8 * np.pi**2 * sum(j * j * h * np.cos(2 * np.pi * j * t) for j, h in zip(range(1, 400), hat))
    need(float(np.min((np.conj(first) * second).imag)) > 0, "the curve A e_1 + g is not convex")


def section_natural(change: str = "") -> None:
    """(3), (4), (5) and the lower bound (6)."""
    last = 90
    a, b = 1, 0  # rho^l = a + b sqrt 2
    for l in range(1, last + 1):
        a, b = 3 * a + 4 * b, 2 * a + 3 * b
        product, best = Fraction(1), Fraction(0)
        for m in range(1, l):
            if m >= 2:
                product *= abs(1 - Fraction(l * l, m * m))
            t = Fraction(factorial(l + m), factorial(l - m) * factorial(m) ** 2)
            closed = t * Fraction(l - m + (change == "l - m + 1"), l * (l * l - 1))
            need(product == closed, "(3)")
            # product (l^2 - 1) <= a + b sqrt 2, or with the smaller base 2 (1 + sqrt 2)
            excess = product * (l * l - 1) - a
            need(excess <= 0 or excess**2 <= 2 * b * b, "(4)")
            if change == "smaller base":
                need(product * (l * l - 1) <= Fraction(5) ** l, "(4) with 5")
            best = max(best, product)
        total = sum(comb(l, m) * comb(l + m, m) for m in range(l + 1))
        need(total == sum(Fraction(factorial(l + m), factorial(l - m) * factorial(m) ** 2) for m in range(l + 1)), "t_m")
        power = float(a + Fraction(b) * Fraction(14142135623731, 10**13))
        need(float(total) >= 3 / (4 * np.pi) * l**-0.5 * power, "(5)")
        if l <= 25:
            need(close(float(total), float(mp.legendre(l, 3))), "P_l(3)")
            angle = (np.arange(200) + 0.5) * np.pi / 200
            need(close(float(total), float(np.mean((3 + 2 * sqrt(2) * np.cos(angle)) ** l))), "Laplace's integral")
        if l >= 5:
            need(float(best) >= 0.01 * l**-4.5 * power, "(6)")
    need(abs(log(RHO) / (2 * np.pi) - log(1 + sqrt(2)) / np.pi) < 1e-15, "sigma_0")


def arc_length(phi: complex, b: float) -> complex:
    """S(phi): along the real line, then straight up or down, with the root of positive real part (section 3)."""
    x, w = np.polynomial.legendre.leggauss(60)

    def path(start: complex, end: complex) -> complex:
        cut = [start + (end - start) * i / 40 for i in range(41)]
        out = 0j
        for p, q in zip(cut, cut[1:]):
            at = (p + q) / 2 + (q - p) / 2 * x
            out += (q - p) / 2 * np.sum(w * np.sqrt(np.sin(at) ** 2 + b * b * np.cos(at) ** 2 + 0j))
        return complex(out)

    return path(0, complex(phi.real)) + path(complex(phi.real), phi)


def section_ellipse(change: str = "") -> None:
    """(7), (8), b*, the boundary values of S, and the size of the coefficients of ellipses."""
    K, E = (lambda m: float(mp.ellipk(m))), (lambda m: float(mp.ellipe(m)))
    sigma = log(1 + sqrt(2)) / np.pi

    def ratio(b: float) -> float:
        return (K(b * b) - E(b * b)) / (4 * E(1 - b * b))

    for b in (0.2, 0.5, 0.8, 0.95):
        # y = artanh(b) (1 - u^2) takes away the root singularity at the end
        top = float(np.arctanh(b))
        h = integral(lambda u: np.sqrt(np.maximum(0, (b * np.cosh(top * (1 - u * u))) ** 2 - np.sinh(top * (1 - u * u)) ** 2)) * 2 * u * top, [0, 1])
        need(close(h, K(b * b) - E(b * b) * (1 if change != "K only" else 0), 1e-8), "(7)")
        length = integral(lambda p: np.sqrt(np.sin(p) ** 2 + b * b * np.cos(p) ** 2), [0, 2 * np.pi])
        need(close(length, 4 * E(1 - b * b)), "L = 4 E(b')")
        slope = (ratio(b + 1e-5) - ratio(b - 1e-5)) / 2e-5
        need(close(slope, np.pi * b / (8 * (1 - b * b) * E(1 - b * b) ** 2), 1e-6), "(8)")
        # boundary values of S on the left side of Q, just beside it
        for y in (0.3 * top, 0.9 * top, 1.3 * top, 2 * top):
            value = arc_length(complex(1e-7, y), b)
            if y < top:
                need(abs(value.real) < 1e-3 and 0 < value.imag < h, "S(iy) for y < y_0")
            else:
                need(value.real < 0 and abs(value.imag - h) < 1e-2, "S(iy) for y > y_0")
            need(arc_length(complex(np.pi - 1e-7, y), b).real > length / 2 - 1e-3, "S on the right side")
    low, high = 0.5, 0.9999
    for _ in range(60):
        mid = (low + high) / 2
        low, high = (mid, high) if ratio(mid) < sigma else (low, mid)
    need(abs(low - 0.968622846) < 1e-8, "b*")
    # coefficients of z(s): bounded by C exp(-2 pi l h/L), and large after m steps exactly below b*
    mp.mp.dps = 50
    for b, grows in (("0.9", True), ("0.985", False)):
        q, n = mp.mpf(b), 500
        m = 1 - q * q
        half = mp.ellipe(m)
        points = []
        for j in range(n):
            phi = 2 * mp.pi * j / n
            s = mp.ellipe(phi + mp.pi / 2, m) - half
            points.append((mp.cos(phi), q * mp.sin(phi), 2 * mp.pi * s / (4 * half), mp.sqrt(mp.sin(phi) ** 2 + q * q * mp.cos(phi) ** 2)))
        peaks = []
        height = (mp.ellipk(q * q) - mp.ellipe(q * q)) / (4 * half)
        for l in (15, 25, 35):
            size = mp.mpf(0)
            for sign in (1, -1):
                real = mp.fsum(x * w * mp.cos(l * t) + sign * y * w * mp.sin(l * t) for x, y, t, w in points)
                size = max(size, abs(real) * 2 * mp.pi / n / (4 * half))
            need(size <= 2 * mp.exp(-2 * mp.pi * l * height), "the bound for a_l")
            peak = max(log_c(l, list(range(2, k + 1))) for k in range(2, l))
            peaks.append(float(mp.log(size)) + peak)
        if change == "no threshold":
            grows = not grows
        need((peaks[0] < peaks[1] < peaks[2]) if grows else (peaks[0] > peaks[1] > peaks[2]), f"growth for b = {b}: {peaks}")


def section_vanishing(change: str = "") -> None:
    """(b) => (c): the function with coefficients below exp(-omega(y) - sqrt y), for omega(t) = sqrt t."""

    def eps(t: float) -> float:
        return 2 / sqrt(t)

    first = 4
    while e * (2 * 2 / sqrt(first - 1)) >= 1 / 4 or eps(first) > 1:  # the sum from `first` on of 2 e n^(-3/2) is at most 4 e/sqrt(first - 1)
        first += 1
    n = np.arange(first, 400000, dtype=float)
    widths = e * 2 / np.sqrt(n) / n * (1 if change != "narrow densities" else 0.01)
    need(float(np.sum(widths)) < 1 / 4, "sum of r_n")
    for y in (first, 2 * first, 10 * first, 30 * first):
        u = widths * y
        value = float(np.sum(np.log(np.maximum(np.abs(np.sin(u) / u), 1e-300))))
        count = int(np.sum(n <= y * eps(y)))
        need(count >= y * eps(y) - first and bool(np.all(u[: max(count, 0)] >= e - 1e-9)), "r_n y >= e")
        need(value <= first - 2 * sqrt(y), "the bound for ghat")
    # a case where the count matters: the factors for y eps(y) much larger than n_0, without the condition on the sum
    n = np.arange(4, 400000, dtype=float)
    for y in (1e4, 1e5):
        u = e * eps(1) / np.sqrt(n) / n * y * (1 if change != "narrow densities" else 0.01)
        value = float(np.sum(np.log(np.maximum(np.abs(np.sin(u) / u), 1e-300))))
        need(value <= 4 - 2 * sqrt(y), "the bound for ghat, n_0 = 4")


def big_g(x: float) -> float:
    return (1 + x) * log(1 + x) - ((1 - x) * log(abs(1 - x)) if x != 1 else 0) - 2 * x * log(x)


def tail_g(x: float) -> float:
    """(11), and for large x the sum of its parts in another form, without cancellation."""
    return big_g(x) if x < 1000 else 1 / x + 1 / (6 * x**3)


def pieces(l: int, heights: list[tuple[float, float]]) -> float:
    """I(l) for a step function F: value v up to t, for the pairs (t, v) in turn; from G at the ends."""
    out, start = 0.0, 1.0
    for end, value in heights:
        out += value * l * (big_g(end / l) - big_g(start / l))
        start = end
    return out


def chosen(heights: list[tuple[float, float]]) -> list[int]:
    """The set S of section 4, step 2."""

    def area(t: float) -> float:
        out, start = 0.0, 1.0
        for end, value in heights:
            out += value * max(0.0, min(end, t) - start)
            start = end
        return out

    return [k for k in range(2, int(heights[-1][0]) + 2) if floor(area(k) + 1e-9) > floor(area(k - 1) + 1e-9)]


def section_density(change: str = "") -> None:
    """(11), (12), (13) for omega(t) = a t and omega(t) = t/(2 + log t)."""
    for x in (0.1, 0.5, 0.9, 1.0, 1.1, 2.0, 7.5):
        inside = [1.0] if x > 1 else []
        need(close(integral(lambda s: np.log(np.abs(1 / s**2 - 1)), [0, *inside, x], 3000), big_g(x), 1e-6), "(11)")
    for i in range(1, 4000):
        x = i / 400
        value = big_g(x)
        need(value >= 0 and value <= (2 * x * (1 + log(1 / x)) if x <= 1 else (2 if change != "G <= 1/x" else 1) / x) + 1e-12, "(12)")
    share = 1 / 16 if change != "nu four times as large" else 1 / 4
    # omega(t) = a t: phi = phi' = a e^x, so nu is a multiple of dx on an interval of length 1/(share a)
    for a in (2.0, 4.0):
        for start in (2, 9):
            length = 1 / (share * a)
            at = log(start) + (np.arange(4000) + 0.5) * length / 4000
            for l in (2, 3, 5, 9, 17, 60, 400, 3000, 10**5):
                value = float(np.mean([l * (tail_g(exp(x) / l) - big_g(1 / l)) for x in at]))
                need(value <= a * l / 2, f"(13) for {a} t at {l}")
                # the integral over t itself, from the definition, for the density F that belongs to nu
                if l <= 17 and start == 2 and a == 4.0:
                    top = start * exp(length)
                    direct = integral(lambda t: np.clip(1 - np.log(np.maximum(t, start) / start) / length, 0, 1) * np.log(np.abs(l**2 / t**2 - 1)), sorted({1.0, float(start), float(l), top}), 3000)
                    need(close(direct, value, 1e-4), "I(l) by Fubini")
    # omega(t) = t/(2 + log t): all of (1/16) e^(-x) dphi' from log 2 on, which has more mass than nu
    for X in (1.0, 3.0, 8.0, 20.0, 50.0):

        def part(x: np.ndarray) -> np.ndarray:
            u = 2 + x
            return share * (u * u - 2 * u + 2) / u**3 * np.array([tail_g(exp(float(y) - X)) for y in x.ravel()]).reshape(x.shape)

        need(integral(part, [log(2), X, X + 30], 150) <= 1 / (2 + X) / 2, "(13) for t/(2 + log t)")


def section_sets(change: str = "") -> None:
    """(14) for step functions F that are not monotone, and (16)."""
    rng = np.random.default_rng(4)
    for trial in range(12):
        ends = np.cumsum(rng.uniform(5, 60, size=6)) + 1
        heights = [(float(t), float(v)) for t, v in zip(ends, rng.uniform(0, 1, size=6) if trial else np.ones(6))]
        steps = chosen(heights)
        inside = set(steps)
        for l in range(2, 700):
            if l not in inside:
                value, bound = log_c(l, steps), pieces(l, heights)
                need(value <= bound + 17 * log(l) + 2, "(14)")
                if change == "without the power of l":
                    need(value <= bound, "(14) without l^17")
    for trial in range(30):
        small = set(rng.choice(np.arange(2, 30), size=8, replace=False).tolist())
        large = small | set(rng.choice(np.arange(2, 90), size=35, replace=False).tolist())
        now = set(small)
        for x in sorted(large - small, reverse=change != "increasing order"):
            now.add(x)
            for l in range(2, 180):
                if l in now:
                    continue
                value = log_c(l, sorted(now))
                ends_ = [log_c(l, sorted(s)) for s in (small, large) if l not in s]
                need(bool(ends_) and value <= max(ends_) + 1e-9, "(16)")


def section_corollary(change: str = "") -> None:
    """Corollary 5 and remark 2: omega(t) = t/(2 + log t)."""

    def phi(x: float) -> float:
        return exp(x) / (2 + x)

    for i in range(1, 60):
        x = i / 4
        u, d = 2 + x, 1e-3
        first = (phi(x + d) - phi(x - d)) / (2 * d)
        second = (phi(x + d) - 2 * phi(x) + phi(x - d)) / d**2
        need(close(first, exp(x) * (u - 1) / u**2, 1e-5), "phi'")
        need(close(second, exp(x) * (u * u - (2 if change != "phi'' with u for 2u" else 1) * u + 2) / u**3, 1e-5), "phi''")
        need(0 < second * exp(-x) < 1 / u and first <= phi(x), "the density of remark 2")
    need((2 * e**8 - 2) / log(10) > 2000, "the number of digits in remark 2")


SECTIONS = {
    "steps": (section_steps, ["point on the arc", "small circle"]),
    "natural order": (section_natural, ["l - m + 1", "smaller base"]),
    "ellipse": (section_ellipse, ["K only", "no threshold"]),
    "vanishing": (section_vanishing, ["narrow densities"]),
    "density": (section_density, ["G <= 1/x", "nu four times as large"]),
    "sets": (section_sets, ["without the power of l", "increasing order"]),
    "corollary": (section_corollary, ["phi'' with u for 2u"]),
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
                print(f"FAIL {name}: {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
