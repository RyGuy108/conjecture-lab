"""Test statements of PROOF.md with floating-point numbers: (1), the case p < 2, isolated maxima, and the bound of part (c).

Run from the repo root: uv run python problems/norm_attaining_points/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import sys

import numpy as np

EXPONENTS = (1.3, 1.7, 2.5, 3.0, 3.1416, 4.0, 6.7)


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def power(x: np.ndarray, p: float) -> np.ndarray:
    """The vector y of section 1."""
    return np.sign(x) * np.abs(x) ** (p - 1)


def climb(s: np.ndarray, p: float, z: np.ndarray) -> np.ndarray:
    """A local maximum of |Sz|_p on the unit sphere: z becomes the direction of the gradient again and again. For convex functions the value never falls."""
    for _ in range(20000):
        new = s.T @ power(s @ z, p)
        new /= np.linalg.norm(new)
        if np.linalg.norm(new - z) < 1e-14:
            break
        z = new
    return z


def maxima(s: np.ndarray, p: float, rng: np.random.Generator, starts: int) -> tuple[float, list[np.ndarray]]:
    found = [climb(s, p, z / np.linalg.norm(z)) for z in rng.normal(size=(starts, len(s)))]
    values = [float(np.linalg.norm(s @ z, p)) for z in found]
    best, points = max(values), []
    for z, value in zip(found, values, strict=True):
        if value > best * (1 - 1e-11) and all(np.linalg.norm(z - other) > 1e-3 for other in points):
            points.append(z)
    return best, points


def section_equations(change: str = "") -> None:
    """(1) at the maxima, and x_I = (L G_I)^-1 y_I."""
    rng = np.random.default_rng(1)
    for n in (2, 3, 4):
        for p in EXPONENTS:
            for _ in range(4):
                s = rng.normal(size=(n, n))
                best, points = maxima(s, p, rng, 6)
                x = s @ points[0]
                y, g = power(x, p), np.linalg.inv(s @ s.T if change != "other order" else s.T @ s)
                size = best**p
                need(np.abs(y - size * g @ x).max() < 1e-4 * np.abs(y).max(), "(1)")
                support = np.abs(x) > 1e-6
                part = np.linalg.solve(size * g[np.ix_(support, support)], y[support])
                need(np.abs(part - x[support]).max() < 1e-3 * np.abs(x).max(), "the case p < 2")


def section_number(change: str = "") -> None:
    """Symmetric matrices, whose maxima are many: they are isolated, and for p = 4 fewer than 3^n are found."""
    rng = np.random.default_rng(2)
    seen = 0
    for n in (2, 3):
        for c in (0.0, 0.2, -0.2, 0.5):
            s = np.eye(n) + c * np.ones((n, n))
            for p in (4.0, 6.0, 1.5):
                _, points = maxima(s, p, rng, 80)
                seen = max(seen, len(points))
                need(len(points) < (3**n if change != "less than 4" else 4), "the number of maxima")
                gap = min((np.linalg.norm(a - b) for i, a in enumerate(points) for b in points[:i]), default=2.0)
                need(gap > 0.05, "the maxima are isolated")
    need(seen >= 6, "examples with six maxima occur")


SECTIONS = {"equations": (section_equations, ["other order"]), "number": (section_number, ["less than 4"])}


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
