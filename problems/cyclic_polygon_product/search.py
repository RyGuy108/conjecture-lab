"""Find the margins for verify.py, and look for a counterexample to the theorem in floating point.

Run from the repo root: uv run python problems/cyclic_polygon_product/search.py [OUT]

The margins come from the functions (14) to (16) of PROOF.md in floating point, on a grid; verify.py then proves them.
"""

from __future__ import annotations

import json
import sys
from math import cos, exp, log, pi, sin, tan
from pathlib import Path

import numpy as np


def function_l(a: float, nu: float, q: float) -> float:
    return (a - 1) * (pi - q) - a * a / (nu * tan(q / 2)) - sin(q) * (1 + (nu - 4) / 2 * sin(q / 2) ** 2)


def function_m(n: int, q: float) -> float:
    k = n - 2
    y = (pi - q) / k
    return 2 * k * sin(y) - k / 2 * sin(2 * y) - 4 / (n * tan(q / 2)) - sin(q) * (1 + (n - 4) / 2 * sin(q / 2) ** 2)


def small_q(q: float) -> float:
    return 1.5 * (pi - q) - 6.25 / ((pi + q) * (0.5 + q * q / 24)) - (q - q**3 / 6 + q**5 / 120) - (pi - 3 * q) * q * q / 8


CASES = {
    "A": (lambda q: function_l(3, 5, q), 1, 4 / 3),
    "B": (lambda q: function_m(5, q), pi / 4, 1),
    "C": (lambda q: function_l(3, 6, q), 0.7, 1),
    "D": (lambda q: function_m(6, q), pi / 5, 0.7),
    "E": (lambda q: function_l(2.5, 7, q), pi / 6, 0.7),
    "F": (small_q, 0, pi / 6),
}


def least(name: str, steps: int = 2000) -> float:
    function, start, end = CASES[name]
    return min(function(start + (end - start) * i / steps) for i in range(steps + 1))


def ratio(angles: np.ndarray) -> float:
    """Right side of (1) divided by the area, for sides 2 sin(t_i) with t proportional to the given numbers and sum pi."""
    t = np.abs(angles) / np.abs(angles).sum() * pi
    n = len(t)
    sides = 2 * np.sin(t)
    b = sides.sum() / 2 - sides
    area = np.sin(2 * t).sum() / 2
    if area < 1e-12 or b.min() <= 0:
        return float("inf")
    return (n / (n - 2)) ** 2 / (n * tan(pi / n)) * exp(2 / n * sum(log(x) for x in b)) / area


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else Path(__file__).with_name("result.json")
    cases = []
    for name in CASES:
        value = least(name)
        cases.append({"case": name, "parts": 400, "margin": [int(value * 1000) // 2, 1000]})
        print(f"case {name}: least value {value:.4f}")
    out.write_text(json.dumps({"cases": cases}, indent=1) + "\n")
    rng = np.random.default_rng(1)
    for n in range(5, 13):
        best = min(ratio(rng.dirichlet(np.ones(n) * c)) for c in (0.2, 1, 5, 50, 1000) for _ in range(4000))
        print(f"n = {n}: least ratio at random polygons {best:.6f}, regular polygon {ratio(np.ones(n)):.6f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
