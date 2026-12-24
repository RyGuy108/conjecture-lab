"""Numerical search for low-energy states of the classical Heisenberg icosahedron in a field.

Run from the repo root:
    uv run python problems/icosahedron_spin_jump/search.py                 # table near the jump
    uv run python problems/icosahedron_spin_jump/search.py 2.9 2.95 300    # two fields, 300 starts

For H_h = sum over edges s_i.s_j - h sum_i s_i^z, sweeps over the sites from random starts, turning each
spin to the direction opposite to its neighbours' sum minus the field; no sweep raises the energy. Prints
the lowest energies found and their magnetizations. Floating point: evidence only. It is what suggested the
two states and the window that verify.py treats exactly; builder/ makes the certificates in result.json.
"""

from __future__ import annotations

import sys

import numpy as np

# An apex, two rings of five, an apex.
EDGES = sorted(
    {
        tuple(sorted(e))
        for i in range(5)
        for e in (
            (0, 1 + i), (11, 6 + i), (1 + i, 1 + (i + 1) % 5), (6 + i, 6 + (i + 1) % 5),
            (1 + i, 6 + i), (1 + i, 6 + (i + 1) % 5),
        )
    }
)
NEAR = [[a + b - i for a, b in EDGES if i in (a, b)] for i in range(12)]


def energy(spins: np.ndarray, h: float) -> tuple[np.ndarray, np.ndarray]:
    """Energy and magnetization of a batch of states, shape (batch, 12, 3)."""
    magnetization = spins[:, :, 2].sum(axis=1)
    exchange = sum((spins[:, a] * spins[:, b]).sum(axis=1) for a, b in EDGES)
    return exchange - h * magnetization, magnetization


def minimize(h: float, starts: int = 200, sweeps: int = 4000, seed: int = 1) -> tuple[np.ndarray, np.ndarray]:
    spins = np.random.default_rng(seed).normal(size=(starts, 12, 3))
    spins /= np.linalg.norm(spins, axis=2, keepdims=True)
    for _ in range(sweeps):
        for i in range(12):
            field = np.array([0.0, 0.0, h]) - spins[:, NEAR[i]].sum(axis=1)
            spins[:, i] = field / np.linalg.norm(field, axis=1, keepdims=True)
    return energy(spins, h)


def decagon(h: float) -> tuple[float, float]:
    """Energy and magnetization of the high-field family: two spins up, ten at one angle."""
    r = 5**0.5
    return -5 * r - 2 * h - 5 * (h - 1) ** 2 / (4 + r), 2 + 10 * (h - 1) / (4 + r)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    fields = [float(x) for x in args[:2]] or [2.90, 2.93, 2.93806, 2.93808, 2.95, 3.0]
    starts = int(args[2]) if len(args) > 2 else 200
    for h in fields:
        e, m = minimize(h, starts)
        levels: dict[float, float] = {}
        for k in np.argsort(e):
            levels.setdefault(round(float(e[k]), 7), round(float(m[k]), 5))
        shown = ", ".join(f"{x:.7f} (M = {y:.5f})" for x, y in list(levels.items())[:3])
        print(f"h = {h}: lowest energies {shown}; decagon state {decagon(h)[0]:.7f} (M = {decagon(h)[1]:.5f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
