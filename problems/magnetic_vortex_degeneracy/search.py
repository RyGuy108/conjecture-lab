"""Build the exact certificate of PROOF.md, and look at the spectrum in floating point.

Run from the repo root:
    uv run python problems/magnetic_vortex_degeneracy/search.py OUT.json     # rebuild result.json
    OPENBLAS_NUM_THREADS=1 uv run python problems/magnetic_vortex_degeneracy/search.py --numerics   # evidence only, 1 to 2 minutes

The cubic P was found by hand from a fit to the profile and rounded; this file only recomputes the
exact numbers that go with it, with sympy (verify.py uses its own code). The numerics solve the
vortex equations by Newton's method on a Chebyshev grid and find the lowest eigenvalue of the
block of mode m with linear finite elements for its quadratic form. They are a sanity check of the
formulas in PROOF.md. No claim rests on them.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import sympy as sp

LAMBDA0, S_END, SUPPORT, POWER, N_MIN = 900, 30, 40, 4, 3
P_COEFFS = (sp.Rational(346, 10**4), sp.Rational(-245, 10**5), sp.Rational(8, 10**5), sp.Rational(-1, 10**6))


def build_record() -> dict:
    s, rho = sp.symbols("s rho", positive=True)
    eps = sp.Rational(1, 60)
    p = sum(c * s**i for i, c in enumerate(P_COEFFS))
    g = rho**N_MIN * p.subs(s, rho**2)
    lap = sp.diff(g, rho, 2) + sp.diff(g, rho) / rho
    res = sp.expand(sp.expand(lap - (N_MIN**2 / rho**2 - 2 * N_MIN * eps - 1 + g**2) * g) / rho**N_MIN)
    res = sp.Poly(res.subs(rho, sp.sqrt(s)), s)
    q = (1 - s / SUPPORT) ** POWER
    whole = (q + 2 * s * sp.diff(q, s)) ** 2 + (1 + eps * s) ** 2 * q**2 - s * q**2
    core = sp.integrate(sp.expand(s ** (N_MIN + 1) * p**2 * q**2), (s, 0, S_END))
    tail = sp.integrate(sp.expand(s * q**2), (s, S_END, SUPPORT))
    j = sp.integrate(sp.expand(whole), (s, 0, SUPPORT)) + (2 + sp.Rational(1, LAMBDA0)) * (core + tail)

    def pair(x: sp.Rational) -> list[int]:
        return [int(x.p), int(x.q)]

    return {
        "n_min": N_MIN,
        "lambda0": LAMBDA0,
        "eps": pair(eps),
        "mode_offset": 1,
        "barrier": {"P": [pair(c) for c in P_COEFFS], "s_end": S_END},
        "test_function": {"support": SUPPORT, "power": POWER},
        "residual": [pair(c) for c in reversed(res.all_coeffs())],
        "J": pair(j),
    }


def chebyshev(size: int, radius: float) -> tuple[np.ndarray, np.ndarray]:
    k = np.arange(size + 1)
    x = np.cos(np.pi * k / size)
    w = np.ones(size + 1)
    w[0] = w[-1] = 2
    w *= (-1.0) ** k
    d = np.outer(w, 1 / w) / (np.subtract.outer(x, x) + np.eye(size + 1))
    d -= np.diag(d.sum(1))
    return (radius / 2) * (x + 1)[::-1], d[::-1, ::-1] * 2 / radius


def profile(n: int, lam: float, r: np.ndarray, d: np.ndarray, start: np.ndarray) -> np.ndarray:
    """Newton for (U, a), a = nV/r, stacked; Dirichlet data at both ends."""
    size, d2, y = len(r), d @ d, start.copy()
    inner = np.arange(1, size - 1)
    for _ in range(300):
        u, a = y[:size], y[size:]
        f, jac = np.zeros(2 * size), np.zeros((2 * size, 2 * size))
        s = r[inner]
        p = n / s - a[inner]
        lap = d2[inner] + d[inner] / s[:, None]
        ui = u[inner]
        f[inner] = lap @ u - p**2 * ui + lam / 2 * (1 - ui**2) * ui
        jac[inner, :size] = lap
        jac[inner, inner] += -(p**2) + lam / 2 * (1 - 3 * ui**2)
        jac[inner, size + inner] += 2 * p * ui
        f[size + inner] = lap @ a - a[inner] / s**2 + ui**2 * p
        jac[size + inner, size:] = lap
        jac[size + inner, size + inner] += -1 / s**2 - ui**2
        jac[size + inner, inner] += 2 * ui * p
        for row, value in ((0, u[0]), (size - 1, u[-1] - 1), (size, a[0]), (2 * size - 1, a[-1] - n / r[-1])):
            f[row] = value
            jac[row, row] = 1
        step = np.linalg.solve(jac, f)
        y -= min(1.0, 0.3 / np.abs(step).max()) * step
        if np.abs(step).max() < 1e-9:
            return y
    raise RuntimeError("Newton did not converge")


def lowest(n: int, m: int, lam: float, r: np.ndarray, y: np.ndarray, d: np.ndarray, cells: int = 260) -> np.ndarray:
    """Three lowest eigenvalues of the block of mode m: linear elements, 2-point Gauss rule."""
    size = len(r)
    deg = np.arange(size)
    x = 2 * r / r[-1] - 1
    vander = np.linalg.inv(np.cos(np.outer(np.arccos(np.clip(x, -1, 1)), deg)))
    grid = r[-1] * np.sinh(4 * np.linspace(0, 1, cells + 1)) / np.sinh(4)
    ells = (m + n, m - n, m - 1, m + 1)
    k, mass = np.zeros((4 * (cells + 1),) * 2), np.zeros((4 * (cells + 1),) * 2)
    fields = np.stack([y[:size], y[size:], d @ y[:size]])
    for i in range(cells):
        a, h = grid[i], grid[i + 1] - grid[i]
        for t in (0.5 - 0.5 / np.sqrt(3), 0.5 + 0.5 / np.sqrt(3)):
            s = a + t * h
            u, av, up = fields @ (np.cos(np.arccos(2 * s / r[-1] - 1) * deg) @ vander)
            p = n / s - av
            al, be = (lam + 0.5) * u * u - lam / 2, (lam - 1) / 2 * u * u
            pm, mm = up - p * u, -up - p * u
            v = np.array([[al, be, pm, mm], [be, al, mm, pm], [pm, mm, u * u, 0], [mm, pm, 0, u * u]])
            v += np.diag([(m / s + p) ** 2, (m / s - p) ** 2, ((m - 1) / s) ** 2, ((m + 1) / s) ** 2])
            shape, slope = np.array([1 - t, t]), np.array([-1 / h, 1 / h])
            idx = np.ix_(range(4 * i, 4 * i + 8), range(4 * i, 4 * i + 8))
            weight = s * h / 2
            k[idx] += weight * (np.kron(np.outer(slope, slope), np.eye(4)) + np.kron(np.outer(shape, shape), v))
            mass[idx] += weight * np.kron(np.outer(shape, shape), np.eye(4))
    keep = [4 * i + c for i in range(cells) for c in range(4) if i > 0 or ells[c] == 0]
    k, mass = k[np.ix_(keep, keep)], mass[np.ix_(keep, keep)]
    half = np.linalg.inv(np.linalg.cholesky(mass))
    return np.linalg.eigvalsh(half @ k @ half.T)[:3]


def numerics() -> None:
    r, d = chebyshev(110, 14.0)
    for n in (3, 4):
        b = r**2 / (r**2 + 4 * n)
        y = np.concatenate([(r**2 / (r**2 + 3 * n)) ** (n / 2), np.where(r > 0, n * b / np.maximum(r, 1e-9), 0)])
        y[len(r) - 1], y[-1] = 1, n / r[-1]
        for lam in (1.0, 1.1, 4.0, 12.0, 40.0, 120.0, 300.0, 900.0):
            y = profile(n, lam, r, d, y)
            u, a = y[: len(r)], y[len(r):]
            s, ui = r[1:-1], u[1:-1]
            p = n / s - a[1:-1]
            field = (d @ a)[1:-1] + a[1:-1] / s
            near = s <= 8  # the box condition V(14) = 1 spoils B <= P close to r = 14
            worst = max(np.max(q[near]) for q in ((d @ u)[1:-1] - p * ui, (1 - ui**2) / 2 - field, field - p,
                                                 s * a[1:-1] - lam**0.5 * s**2 / 4))
            low = {m: np.round(lowest(n, m, lam, r, y, d), 4).tolist() for m in (1, 2, n, n + 1)}
            print(f"n={n} lambda={lam}: worst excess in the bounds of Lemma 2 {worst:.1e}; lowest eigenvalues by mode {low}", flush=True)
            if lam == 900:
                x = lam * s**2 / 2
                mask = x <= 30
                g = x**1.5 * sum(float(c) * x**i for i, c in enumerate(P_COEFFS))
                print(f"   max U/g on [0, 30]: {np.max(ui[mask] / g[mask]):.4f}", flush=True)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["--numerics"]:
        numerics()
        return 0
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    Path(args[0]).write_text(json.dumps(build_record(), indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
