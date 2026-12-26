"""Look for a better configuration than the N-gon, and write the parameters that verify.py uses.

Run from the repo root:
    uv run python problems/pframe_circle_ngon/search.py              # minimise the energy directly, N = 5 to 9 (about 20 s)
    uv run python problems/pframe_circle_ngon/search.py --write      # also write result.json

The minimisation uses only the definition of the energy: gradient descent with numpy from random starting points. It knows
nothing of the proof. It is evidence in floating point, not proof. The second part chooses the cut points of the range of Q
for each N; verify.py decides whether they are good enough.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
N_MAX = 81
# from, to, rho, exact terms of the series
SLICES = [
    ("0", "1/50", "4/25", 40),
    ("1/50", "1/20", "4/25", 40),
    ("1/20", "3/40", "4/25", 40),
    ("3/40", "1/10", "4/25", 40),
    ("1/10", "1/8", "3/25", 40),
    ("1/8", "3/20", "3/25", 40),
    ("3/20", "1/5", "1/10", 40),
    ("1/5", "1/4", "1/10", 40),
    ("1/4", "13/40", "1/10", 40),
    ("13/40", "2/5", "2/25", 40),
    ("2/5", "9/20", "1/10", 30),
    ("9/20", "1/2", "1/10", 30),
    ("1/2", "7/10", "1/10", 20),
    ("7/10", "1", "1/10", 20),
]


def energy(angles: np.ndarray, p: float) -> tuple[np.ndarray, np.ndarray]:
    """Sum over i != j of |cos(a_i - a_j)|^p for each row of angles, and its gradient."""
    gap = angles[:, :, None] - angles[:, None, :]
    c = np.cos(gap)
    size = np.abs(c)
    n = angles.shape[1]
    value = (size**p).sum(axis=(1, 2)) - n
    slope = -2 * p * (size ** (p - 1) * np.sign(c) * np.sin(gap)).sum(axis=2)
    return value, slope


def best_found(
    n: int, p: float, starts: int = 200, steps: int = 1500, seed: int = 1
) -> tuple[float, np.ndarray]:
    """Lowest energy from many random starts: gradient steps, longer after a gain and shorter after a loss."""
    rng = np.random.default_rng(seed)
    x = rng.uniform(0, np.pi, (starts, n))
    rate = np.full(starts, 0.01)
    value, slope = energy(x, p)
    for _ in range(steps):
        trial = x - rate[:, None] * slope
        new, new_slope = energy(trial, p)
        good = new <= value
        x[good], value[good], slope[good] = trial[good], new[good], new_slope[good]
        rate = np.where(good, rate * 1.2, rate * 0.4)
    i = int(value.argmin())
    return float(value[i]), np.sort(x[i] % np.pi)


def equally_spaced(n: int, p: float) -> float:
    return float(energy(np.arange(n)[None, :] * np.pi / n, p)[0][0])


def minimise() -> list[tuple[int, float, float]]:
    """(N, p, lowest energy found minus energy of the equally spaced lines). The last column should not be negative inside the
    range, and is negative at p = 2 floor(N/2) - 2.2, below it."""
    rows = []
    for n in range(5, 10):
        base = 2 * (n // 2) - 2
        for shift in (-0.2, 0.02, 0.2, 0.6, 1.0, 1.4, 1.8, 1.98):
            p = base + shift
            rows.append((n, p, best_found(n, p)[0] - equally_spaced(n, p)))
    return rows


def cut_points(n: int) -> list[str]:
    from problems.pframe_circle_ngon import verify

    major = verify.Majorant(n)

    def ceiling(q: int) -> Fraction:
        return Fraction(-((-q * 1000) // verify.ONE), 1000)

    if n == 7:
        return ["1/10"]
    cuts = [ceiling(major.q_star)]
    while True:
        q = verify.lo(cuts[-1])
        if major.bad(major.roots(q), cap=False) <= q:
            return [str(c) for c in reversed(cuts)]
        lower = ceiling(major.bad(major.roots(q), cap=True) + 1)
        if lower >= cuts[-1]:
            raise RuntimeError(f"no cut points found for N = {n}")
        cuts.append(lower)


def record() -> dict[str, object]:
    return {
        "n_max": N_MAX,
        "cuts": {str(n): cut_points(n) for n in range(6, N_MAX + 1)},
        "five": [
            {
                "from": a,
                "to": b,
                "rho": rho,
                "terms": k,
                "near": "curvature" if Fraction(b) <= Fraction(2, 5) else "power sums",
            }
            for a, b, rho, k in SLICES
        ],
    }


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for n, p, gain in minimise():
        print(f"N = {n}  p = {p:.2f}  lowest found minus equally spaced: {gain:+.3e}")
    if "--write" in args:
        (HERE / "result.json").write_text(
            json.dumps(record(), indent=1) + "\n", encoding="utf-8"
        )
        print("wrote result.json")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parents[1]))
    raise SystemExit(main())
