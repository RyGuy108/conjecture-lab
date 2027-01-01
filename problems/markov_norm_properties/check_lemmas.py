"""Test the statements of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/markov_norm_properties/check_lemmas.py [--self-test]

Section 1 uses exact arithmetic. Sections 2 to 4 use floating point numbers on fine grids; they are evidence, not proof.
--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import math
import random
import sys
from collections.abc import Callable
from fractions import Fraction

import numpy as np

Poly = list  # coefficients, lowest degree first


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def differentiate(p: Poly, times: int = 1) -> Poly:
    for _ in range(times):
        p = [k * a for k, a in enumerate(p)][1:] or [0]
    return p


def shift(p: Poly, z: object) -> Poly:
    """The coefficients of p(x + z), by Horner's rule."""
    out: Poly = [0]
    for a in reversed(p):
        new = [0] * (len(out) + 1)
        for i, c in enumerate(out):
            new[i + 1] += c
            new[i] += c * z
        new[0] += a
        out = new
    return out[: len(p)]


def multiply(p: Poly, q: Poly) -> Poly:
    out = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


def largest_power(n: int) -> int:
    """The largest j with 4^j <= n, for n >= 1."""
    j = 0
    while 4 ** (j + 1) <= n:
        j += 1
    return j


GROWTH: dict[str, Callable[[int], int]] = {
    "logarithm": lambda n: 1 + largest_power(n),
    "square root": lambda n: math.isqrt(n) + 1,
    "linear": lambda n: n,
}


def weights(w: Callable[[int], int], last: int) -> list[int]:
    b = [1] * (last + 1)
    j = 1
    while 4**j <= last:
        for k in range(4**j, min(2 * 4**j, last) + 1):
            b[k] = w(4**j) ** (2 * 4**j - k)
        j += 1
    return b


def section_1(change: str = "") -> None:
    """Theorem 1, exactly."""
    rng = random.Random(1)
    for name, w in GROWTH.items():
        b = weights(w, 256)

        def norm(p: Poly, b: list[int] = b) -> Fraction:
            return sum((b[k] * abs(Fraction(a)) for k, a in enumerate(p)), Fraction(0))

        factor = (lambda n: 1) if change == "no factor" else w
        for _ in range(150):
            n = rng.randint(1, 40)
            p = [rng.choice((0, 0, rng.randint(-9, 9))) * rng.randint(1, 9) ** rng.randint(0, 9) for _ in range(n + 1)]
            need(norm(differentiate(p)) <= n * factor(n) * norm(p), f"(a), {name}")
            monic = p[:-1] + [1]
            need(norm(monic) >= norm([0] * n + [1]) >= 1, f"(b), {name}")
        for n in range(1, 257):
            z = [0] * n + [1]
            need(norm(differentiate(z)) <= n * factor(n) * norm(z), f"(a), {name}, powers")

        def largest(n: int, k: int, b: list[int] = b) -> Fraction:
            """M_n(q, k): the unit ball is the convex hull of the points c z^i / b_i, |c| = 1, so powers are enough."""
            return max(Fraction(math.perm(i, k) * b[i - k], b[i]) for i in range(k, n + 1))

        quotients = []
        for j in (1, 2, 3):
            half, n = 4**j, 2 * 4**j
            z = [0] * n + [1]
            top = norm(differentiate(z, half)) / math.factorial(half)
            need(norm(z) == 1 and top == math.comb(n, half) * w(half) ** half, f"(c), {name}")
            r = Fraction(1, 7)
            need(norm(shift(z, r)) >= r**half * w(half) ** half, f"(d), {name}")
            need(largest(n, n) == math.factorial(n) and largest(n, 1) <= n * w(n), f"(e), {name}, first and last")
            need(largest(n, half) >= half**half * w(half) ** half, f"(e), {name}, middle")
            a = math.log(half) / math.log(n)
            logs = [math.log(x.numerator) - math.log(x.denominator) for x in (largest(n, half), largest(n, 1), largest(n, n))]
            quotients.append(math.exp(logs[0] / half - (1 - a) * logs[1] - a * logs[2] / n) / w(half))
        # (e): divided by w(4^j), the least constant C for the pair (n, half) stays away from 0.
        need(min(quotients) > (3 if change == "too large a constant" else 0.2), f"(e), {name}, constant")
        for k in (1, 2, 3):
            n = 255
            z = [0] * n + [1]
            need(norm(differentiate(z, k)) == math.perm(n, k) * norm(z), f"(f), {name}")


def on(points: np.ndarray, p: Poly) -> float:
    return float(np.abs(np.polyval(np.array(p[::-1], dtype=complex), points)).max())


CIRCLE = np.exp(2j * np.pi * np.arange(720) / 720)
SETS = {
    "disc": CIRCLE,  # the maximum over the disc is taken on the circle
    "disc and point": np.append(CIRCLE, 2),
    "three points": np.array([0, 1, 1j]),
    "interval": np.cos(np.pi * np.arange(721) / 720),
}


def q_norm(points: np.ndarray, p: Poly, m: float) -> float:
    """The sum of (k!)^(-m) ||P^(k)||; the k-th derivative is kept divided by k! so that no number gets too large."""
    total = 0.0
    for k in range(len(p)):
        total += on(points, p) * math.exp((1 - m) * math.lgamma(k + 1))
        p = [a / (k + 1) for a in differentiate(p)]
    return total


def section_2(change: str = "") -> None:
    """Theorem 2 and Remark 3, with floating point numbers."""
    rng = random.Random(2)
    for name, points in SETS.items():
        for m in (0.5, 1, 1.5, 3):
            for _ in range(12):
                n = rng.randint(1, 9)
                p = [complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(n + 1)]
                exponent = max(m, 1) if change != "exponent below m" else m / 2
                need(q_norm(points, differentiate(p), m) <= n**exponent * q_norm(points, p, m) * (1 + 1e-9), f"(a), {name}, m = {m}")
        p = [0.3, -0.5, 0.2j, 0.4]
        roots, power = [], [1.0]
        for s in range(1, 41):
            power = multiply(power, p)
            if s in (10, 20, 40):
                roots.append(q_norm(points, power, 1 if change == "m = 1" else 2.5) ** (1 / s) / on(points, p))
        need(roots[0] > roots[1] > roots[2] >= 1 - 1e-9 and roots[2] < 1.35, f"(b), {name}: {roots}")
    r = 0.3
    for _ in range(40):  # (c) for the disc, where phi(D, r) = 1 + r by Bernstein's inequality
        n = rng.randint(1, 8)
        p = [complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(n + 1)]
        zeta = r * np.exp(2j * np.pi * rng.random())
        need(q_norm(CIRCLE, shift(p, zeta), 2) <= (1 + r) ** n * q_norm(CIRCLE, p, 2) * (1 + 1e-9), "(c), disc")
    # The set D and 2: lower bounds for log phi(q, 1/10) from P = (z - 2)^i z^(n - i) rise with n (m = 3). The norm q is bounded above by sums of
    # moduli of coefficients on the disc, and at the point 2 the derivatives are exact.
    bounds = []
    for n in (50, 100, 200, 400):
        best = -math.inf
        for i in range(n // 25, n // 5, n // 50):
            c = [math.comb(i, u) * 2 ** (i - u) for u in range(i + 1)]
            total = Fraction(0)
            for k in range(n + 1):
                disc = sum(c[u] * math.perm(n - i + u, k) for u in range(i + 1) if n - i + u >= k)
                at_two = math.factorial(k) * math.comb(n - i, k - i) * 2 ** (n - k) if k >= i else 0
                total += Fraction(max(disc, at_two), math.factorial(k) ** 3)
            low = Fraction(1, 10) ** i * Fraction(21, 10) ** (n - i)
            best = max(best, (math.log(low.numerator) - math.log(low.denominator) - math.log(total.numerator) + math.log(total.denominator)) / n)
        bounds.append(best)
    need(all(x < y for x, y in zip(bounds, bounds[1:], strict=False)) and 0.2 < bounds[-1] < math.log(2.1), f"D and 2: {bounds}")
    for n in range(1, 30):  # the two inequalities of (d)
        for k in range(1, n + 1):
            need(n**k * math.factorial(k) <= n**k * k**k and math.factorial(k) <= n**k, "(d), factorials")
    for _ in range(200):
        x, s = [rng.random() * 3 for _ in range(6)], 1 + 3 * rng.random()
        need(sum(t**s for t in x) <= sum(x) ** (s if change != "wrong power" else 1), "(d), powers")


def section_3(change: str = "") -> None:
    """Theorem 3."""
    s = [Fraction(1)]
    for n in range(1, 12):
        t = [0] * (n - 1) + [-n, 1]
        s.append(-sum((t[i] * s[i] for i in range(n)), Fraction(0)))  # the integral of T_n is 0
    need(s == [math.factorial(n) for n in range(12)], "(a), moments")
    x = np.linspace(0, 1, 2001) ** 3
    grid = np.linspace(0.6, 0.8, 2001)
    a = float(grid[int(np.argmin([np.max(np.cbrt(x) * np.abs(x - c)) for c in grid]))])
    need(abs(0.75 * a * (a / 4) ** (1 / 3) - (1 - a)) < 1e-3, f"(b), the equation for a: {a}")
    angle = (np.arange(200000) + 0.5) / 200000 * np.pi
    law = (1 - np.cos(angle)) / 2  # the arcsine law is the image of the uniform law
    wanted = float(np.mean(law ** (5 / 3)) / np.mean(law ** (2 / 3)))
    need(abs(wanted - 0.7) < 1e-6, f"(b), the arcsine law: {wanted}")
    need(abs(a - wanted) > (1e-3 if change != "equal" else 1e-1), "(b), the two values of a")
    need(27 * 7**4 * 1000 != 27 * 256 * 10**4, "(b), exact")
    points = np.concatenate([np.linspace(0, 1, 301) * np.exp(2j * np.pi * i / 3) for i in range(3)])
    for n in range(1, 8):  # T_n = z^r Q(z^3): the numerical minimiser has no other coefficients
        c, _ = near_best(np.array([points**i for i in range(n)]), points**n)
        need(max((abs(v) for i, v in enumerate(c) if (n - i) % 3), default=0) < 1e-6, f"(b), T_{n}")


def near_best(basis: np.ndarray, target: np.ndarray, steps: int = 400) -> tuple[np.ndarray, float]:
    """Coefficients c for which the maximum of |target + sum c_i basis_i| is nearly least (Lawson's reweighted least squares)."""
    weight = np.ones(len(target)) / len(target)
    best, value = np.zeros(len(basis), dtype=complex), float(np.abs(target).max())
    for _ in range(steps):
        root = np.sqrt(weight)
        c = np.linalg.lstsq((basis * root).T, -target * root, rcond=None)[0]
        rest = np.abs(target + c @ basis)
        if rest.max() < value:
            best, value = c, float(rest.max())
        weight = weight * rest + 1e-300
        weight /= weight.sum()
    return best, value


def section_4(change: str = "") -> None:
    """Theorem 4: homogeneous polynomials on the two unit balls."""
    s = np.exp(2j * np.pi * (np.arange(2**16) + 0.5) / 2**16)
    mean = float(np.mean(np.log(np.maximum(np.abs(1 + s), np.abs(1 - s)))))
    catalan = sum((-1) ** i / (2 * i + 1) ** 2 for i in range(200000))
    need(abs(mean - 2 * catalan / np.pi) < 1e-8, f"the mean J: {mean}")
    bound = math.exp(-mean) if change != "bound too large" else 0.66
    rng = np.random.default_rng(3)
    for name, norm in (("E", lambda x, y: np.maximum(np.abs(x + y), np.abs(x - y))), ("B", lambda x, y: np.sqrt(np.abs(x) ** 2 + np.abs(y) ** 2))):
        x, y = np.exp(2j * np.pi * rng.random((2, 200000))) * np.sort(rng.random((2, 200000)), axis=0)
        x, y = x / np.maximum(np.abs(x), np.abs(y)), y / np.maximum(np.abs(x), np.abs(y))
        top = float(norm(x, y).max())
        limit = 2 if name == "E" else math.sqrt(2)
        need(limit * 0.99 < top <= limit + 1e-9 and abs(norm(1, 1) - limit) < 1e-12, f"{name}: the largest value of H")
    # On E the maximum is taken for |z_1 + z_2| = |z_1 - z_2| = 1; a common factor does not matter, so z_1 - z_2 = 1.
    u = np.exp(2j * np.pi * np.arange(256) / 256)
    x, y = (u + 1) / 2, (u - 1) / 2
    least = []
    for n in (2, 4, 6, 8):
        for b in range(n + 1):
            later = [x ** (n - c) * y**c for c in range(b + 1, n + 1)]
            value = near_best(np.array(later), x ** (n - b) * y**b)[1] if later else float(np.abs(y**n).max())
            need(value ** (1 / n) >= bound, f"E, degree {n}, power {b}: {value ** (1 / n)}")
            least.append(value ** (1 / n))
            if b in (0, n):
                need(value >= 1 - 1e-6 and float(np.abs((x if b == 0 else y) ** n).max()) <= 1 + 1e-9, "t*, E")
    need(min(least) < 0.7, f"E: the polynomials found are not close to best: {min(least)}")
    t = np.linspace(0, 1, 100001)
    for n in (1, 2, 5):
        need(abs(float(np.max((t * (1 - t)) ** (n / 2))) - 2.0**-n) < 1e-9, "B, the maximum of z_1^n z_2^n")


SECTIONS = {
    "Theorem 1": (section_1, ["no factor", "too large a constant"]),
    "Theorem 2": (section_2, ["exponent below m", "m = 1", "wrong power"]),
    "Theorem 3": (section_3, ["equal"]),
    "Theorem 4": (section_4, ["bound too large"]),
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
