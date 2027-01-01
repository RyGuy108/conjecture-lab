"""Test the steps of PROOF.md on examples, with floating-point numbers, and compute its constants.

Run from the repo root: uv run python problems/gcd_matrix_eigenvalue/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from math import e, floor, gcd, log, pi, sqrt

LAST = 20000
Z = pi**2 / 6
GAMMA = 0.5772156649015329


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def series(term: Callable[[float], float], rest: Callable[[float], float], last: int = 200000) -> tuple[float, float]:
    """Bounds for the sum of a term that falls from `last` on; rest(x) is its integral from x to infinity."""
    head = sum(term(k) for k in range(1, last + 1))
    return head + rest(last + 1) - 1e-9, head + rest(last) + 1e-9


def section_constants(change: str = "") -> None:
    """Section 5, and the numbers used in section 4."""
    low, high = series(lambda k: 1 / k**1.5, lambda x: 2 / sqrt(x))
    need(2.612 < low and high < 2.613, "zeta(3/2)")
    low, high = series(lambda k: log(k) / k**2, lambda x: (log(x) + 1) / x)
    need(0.9375 < low and high < 0.9376, "zeta'(2)")
    harmonic = sum(1 / k for k in range(1, 10**5 + 1)) - log(10**5)
    need(harmonic - 1e-5 < GAMMA < harmonic, "gamma")
    c = 2 * GAMMA - 1 / 2 - Z / 2
    need(-0.1681 < c < -0.168, "c")
    kappa = (c + low / Z) / Z
    need(0.2443 < kappa < 0.2444, "kappa")
    bound = 0.224 if change != "smaller bound" else 0.2
    n = 2000
    need(8.71 / sqrt(n) + (5 + log(n)) * (1 + log(n)) / (2 * n) + 2 / n < bound < 0.244 and 10 / 3 * 2.613 <= 8.7100001, "(6)")
    need(abs(c) + 1 + 1 / (2 * e) < 2, "section 4, terms with m > n")


def section_sums(change: str = "") -> None:
    """(1) to (4) at whole numbers, just before them and halfway between them."""
    tau, sigma = [0] * (LAST + 2), [0] * (LAST + 2)
    for d in range(1, LAST + 1):
        for m in range(d, LAST + 1, d):
            tau[m] += 1
            sigma[m] += d
    first = second = third = 0
    c = 2 * GAMMA - 1 / 2 - Z / 2
    share = 0.25 if change == "smaller error" else 1.0
    for n in range(1, LAST):
        first, second, third = first + tau[n], second + n * tau[n], third + sigma[n]
        for x in (float(n), n + 0.5, n + 1 - 1e-9):
            need(abs(first - x * log(x) - (2 * GAMMA - 1) * x) <= share * sqrt(x) + 1 / 4, "(1)")
            need(abs(second - x * x * log(x) / 2 - (GAMMA - 1 / 4) * x * x) <= 5 / 3 * x**1.5 + x / 2, "(2)")
            need(abs(third - Z / 2 * x * x) <= x / 2 * (3 + log(x)), "(3)")
            need(abs(2 * second - third - x * x * (log(x) + c)) <= 10 / 3 * x**1.5 + x / 2 * (5 + log(x)), "(4)")
        if n <= 200:
            need(2 * second - third == sum(k * (n // k) ** 2 for k in range(1, n + 1)), "section 3, g")


def section_identity(change: str = "") -> None:
    """(5) with whole numbers, and (6) for n from 2000 to 20000 in steps."""
    mu = [0, 1] + [0] * (LAST - 1)
    for d in range(1, LAST + 1):
        for m in range(2 * d, LAST + 1, d):
            mu[m] -= mu[d]
    for n in range(1, 121):
        s = sum(gcd(i, j) for i in range(1, n + 1) for j in range(1, n + 1))
        right = sum(mu[m] * sum(k * floor(n / m / k + 1e-12) ** 2 for k in range(1, n // m + 1)) for m in range(1, n + 1 - (change == "one term less")))
        need(s == right, "(5)")
    phi = list(range(LAST + 1))
    for d in range(1, LAST + 1):
        for m in range(2 * d, LAST + 1, d):
            phi[m] -= phi[d]
    for n in range(2000, LAST + 1, 1500):
        s = sum(phi[d] * (n // d) ** 2 for d in range(1, n + 1))
        need(s - n * n * log(n) / Z > n * n * (0.244 - 8.71 / sqrt(n) - (5 + log(n)) * (1 + log(n)) / (2 * n) - 2 / n) > 0, "(6)")


SECTIONS = {"constants": (section_constants, ["smaller bound"]), "sums": (section_sums, ["smaller error"]), "identity": (section_identity, ["one term less"])}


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
