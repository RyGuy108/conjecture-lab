"""Test the statements and displayed formulas of PROOF.md on numerical vortices, in floating point. Not a proof.

    python3 check_lemmas.py

Prints one line per statement with the number of cases. Every statement marked c is run a second time with one coefficient
of the printed formula changed, and this must fail. The exit code is 1 if a statement fails or a changed formula passes.

One side of every comparison comes from the definitions of PROOF.md, section 1. The vortex is a critical point of the
radial part of the energy (1), found with piecewise polynomials; the radial equations (2), (3) are not used, they are
tested. The energy of perturbed fields and the form (5) are evaluated on a grid in the plane with Cartesian components. The block
of the angular mode m, and so every eigenvalue here, comes from (5) applied to the fields (10), not from the printed
matrices (11) and W_m. The other side is the printed formula. It is a function of x: x = 1 is the formula as printed, any
other x is the deliberate error of the second run.
"""

from __future__ import annotations

import os
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from math import pi, sqrt

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # small matrices: more threads only cost time

import numpy as np  # noqa: E402
from numpy.polynomial import Polynomial, chebyshev  # noqa: E402

tests: Counter = Counter()
failures: Counter = Counter()
controlled: set[str] = set()
wrong_run = False


def value(side, name: str, wrong: float):
    if callable(side):
        controlled.add(name)
        side = side(wrong if wrong_run else 1.0)
    return np.asarray(side)


def note(name: str, ok: bool, detail: str = "") -> None:
    tests[name] += 1
    if not ok:
        failures[name] += 1
        if failures[name] < 3 and not wrong_run:
            print("FAIL", name, detail)


def eq(name: str, left, right, tol: float = 1e-7, wrong: float = 1.01) -> None:
    """|left - right| <= tol max(1, |left|, |right|), entry by entry against the largest entry."""
    a, b = value(left, name, wrong), value(right, name, wrong)
    scale = max(1.0, np.max(np.abs(a)), np.max(np.abs(b)))
    error = np.max(np.abs(a - b)) / scale
    note(name, bool(error <= tol), f"error {error:.1e}")


def less(name: str, left, right, wrong: float = 1.01, slack: float = 0.0) -> None:
    """left < right + slack in every entry."""
    a, b = value(left, name, wrong), value(right, name, wrong)
    note(name, bool(np.all(a < b + slack)), f"largest left - right {np.max(a - b):.1e}")


def holds(name: str, ok, wrong: float = 1.01) -> None:
    note(name, bool(value(ok, name, wrong)))


# ---- piecewise polynomials in r and the vortex ------------------------------------------------------------

DEGREE = 14
COARSE = (0, 1, 2, 3, 4.5, 6, 8, 10, 12.5, 15, 18, 22)
FINE = (0, 0.1, 0.2, 0.3, 0.45, 0.7, 1.1, 1.7, 2.5, 3.5, 5, 6.5, 8.5, 11, 14, 18, 22)


def rows(cells: tuple[float, ...], r: np.ndarray, order: int) -> np.ndarray:
    """Matrix from nodal values (Chebyshev points of each cell, ends shared) to the derivative at the points r."""
    unit = np.cos(pi * np.arange(DEGREE, -1, -1) / DEGREE)
    to_series = np.linalg.inv(chebyshev.chebvander(unit, DEGREE))
    out = np.zeros((len(r), DEGREE * (len(cells) - 1) + 1))
    which = np.clip(np.searchsorted(cells, r, side="right") - 1, 0, len(cells) - 2)
    for i in set(which.tolist()):
        half = (cells[i + 1] - cells[i]) / 2
        series = chebyshev.chebder(to_series, order, axis=0) if order else to_series
        x = (r[which == i] - cells[i]) / half - 1
        out[which == i, DEGREE * i : DEGREE * (i + 1) + 1] = (
            chebyshev.chebvander(x, series.shape[0] - 1) @ series / half**order
        )
    return out


def gauss(ends, count: int = 18) -> tuple[np.ndarray, np.ndarray]:
    x, w = np.polynomial.legendre.leggauss(count)
    a, b = np.array(ends[:-1])[:, None], np.array(ends[1:])[:, None]
    return (a + (b - a) * (x + 1) / 2).ravel(), ((b - a) / 2 * w).ravel()


@lru_cache(None)
def mesh(cells: tuple[float, ...]):
    r, w = gauss(cells)
    return r, w, *(rows(cells, r, k) for k in range(4))


@dataclass(eq=False)
class Vortex:
    """(U, a), a = nV/r, with derivatives at the points r; w are the weights for dr."""

    n: int
    lam: float
    cells: tuple[float, ...]
    nodal: tuple[np.ndarray, np.ndarray]
    r: np.ndarray
    w: np.ndarray

    def __post_init__(self) -> None:
        m = mesh(self.cells)
        maps = m[2:] if self.r is m[0] else [rows(self.cells, self.r, k) for k in range(4)]
        r, n = self.r, self.n
        self.U, self.U1, self.U2, self.U3 = (x @ self.nodal[0] for x in maps)
        self.a, a1, a2, a3 = (x @ self.nodal[1] for x in maps)
        self.a1, self.a2 = a1, a2
        self.nV = r * self.a
        self.P, self.P1, self.P2 = n / r - self.a, -n / r**2 - a1, 2 * n / r**3 - a2  # P = n (1 - V)/r
        self.B = a1 + self.a / r  # B = n V'/r = (r a)'/r
        self.B1 = a2 + a1 / r - self.a / r**2
        self.B2 = a3 + a2 / r - 2 * a1 / r**2 + 2 * self.a / r**3

    def at(self, r: np.ndarray, w: np.ndarray | None = None) -> Vortex:
        return Vortex(self.n, self.lam, self.cells, self.nodal, r, np.ones_like(r) if w is None else w)

    @property
    def field_at_0(self) -> float:
        return float(2 * (rows(self.cells, np.array([0.0]), 1) @ self.nodal[1])[0])


def relax(n: int, lam: float, cells: tuple[float, ...], u: np.ndarray, a: np.ndarray):
    """Newton's method for the critical point of 1/2 int (U'^2 + P^2 U^2 + B^2 + (lam/4)(1 - U^2)^2) r dr."""
    r, w, m0, m1, *_ = mesh(cells)
    size, weight, curl = len(u), w * r, m1 + m0 / r[:, None]
    free = np.r_[1 : size - 1, size + 1 : 2 * size - 1]
    u, a = u.copy(), a.copy()
    u[0], a[0], u[-1], a[-1] = 0, 0, 1, n / cells[-1]
    for _ in range(100):
        U, U1, P, B = m0 @ u, m1 @ u, n / r - m0 @ a, curl @ a
        g = np.concatenate(
            [
                m1.T @ (weight * U1) + m0.T @ (weight * (P**2 * U - lam / 2 * (1 - U**2) * U)),
                curl.T @ (weight * B) - m0.T @ (weight * P * U**2),
            ]
        )
        uu = (m1.T * weight) @ m1 + (m0.T * (weight * (P**2 - lam / 2 * (1 - 3 * U**2)))) @ m0
        ua = -2 * (m0.T * (weight * P * U)) @ m0
        aa = (curl.T * weight) @ curl + (m0.T * (weight * U**2)) @ m0
        full = np.block([[uu, ua], [ua.T, aa]])
        step = np.zeros(2 * size)
        step[free] = np.linalg.solve(full[np.ix_(free, free)], g[free])
        scale = min(1.0, 0.3 / np.max(np.abs(step)))
        u, a = u - scale * step[:size], a - scale * step[size:]
        if np.max(np.abs(step)) < 1e-11:
            return u, a
    raise RuntimeError("no convergence")


def nodes(cells: tuple[float, ...]) -> np.ndarray:
    unit = (1 - np.cos(pi * np.arange(DEGREE + 1) / DEGREE)) / 2
    return np.append(0.0, np.concatenate([lo + (hi - lo) * unit[1:] for lo, hi in zip(cells, cells[1:])]))


@lru_cache(None)
def vortex(n: int, lam: float, fine: bool | None = None, width: float = 1.0) -> Vortex:
    fine = lam > 10 if fine is None else fine
    cells = FINE if fine else COARSE
    if lam > 5:
        u, a = vortex(n, lam / 4 if lam > 20 else 4.0, fine).nodal
    else:
        x = nodes(cells)
        u = (x**2 / (width + x**2)) ** (n / 2)
        a = n * x / (width * n + x**2)
    return Vortex(n, lam, cells, relax(n, lam, cells, u, a), *mesh(cells)[:2])


CASES = ((1, 1.0), (1, 4.0), (2, 1.0), (2, 1.3), (3, 1.0), (3, 1.3), (3, 4.0), (3, 15.0), (4, 4.0))


def near(v: Vortex, low: float = 0.1, high: float = 10.0) -> Vortex:
    """The same vortex at the points of [low, high], away from the singular point and from the end of the interval."""
    keep = (v.r > low) & (v.r < high)
    return v.at(v.r[keep], v.w[keep])


def lap(r, f1, f2):
    return f2 + f1 / r


# ---- fields in the plane ----------------------------------------------------------------------------------


@dataclass
class Plane:
    """Values and Cartesian derivatives of xi (complex) and c = C_1 + i C_2 at the points (r, theta)."""

    xi: np.ndarray
    dxi: tuple[np.ndarray, np.ndarray]
    c: np.ndarray
    dc: tuple[np.ndarray, np.ndarray]

    def __add__(self, o: Plane) -> Plane:
        return Plane(
            self.xi + o.xi,
            tuple(x + y for x, y in zip(self.dxi, o.dxi)),
            self.c + o.c,
            tuple(x + y for x, y in zip(self.dc, o.dc)),
        )

    def times(self, t: float) -> Plane:
        return Plane(t * self.xi, tuple(t * x for x in self.dxi), t * self.c, tuple(t * x for x in self.dc))

    @property
    def C(self):
        return self.c.real, self.c.imag

    @property
    def dC(self):
        """dC[i][j] = d_i C_j"""
        return tuple((x.real, x.imag) for x in self.dc)

    @property
    def curl(self):
        return self.dC[0][1] - self.dC[1][0]

    @property
    def div(self):
        return self.dC[0][0] + self.dC[1][1]


def angles(count: int = 64) -> np.ndarray:
    return 2 * pi * np.arange(count) / count


def modes(r: np.ndarray, th: np.ndarray, terms) -> tuple[np.ndarray, tuple[np.ndarray, np.ndarray]]:
    """sum f(r) e^(ik theta) over the terms (k, f, f') and its derivatives d_1, d_2."""
    val = dr = dth = np.zeros((len(r), len(th)), complex)
    for k, f, f1 in terms:
        e = np.exp(1j * k * th)
        val, dr, dth = val + np.outer(f, e), dr + np.outer(f1, e), dth + 1j * k * np.outer(f, e)
    c, s = np.cos(th), np.sin(th)
    return val, (c * dr - s * dth / r[:, None], s * dr + c * dth / r[:, None])


def plane(r, th, xi, c) -> Plane:
    return Plane(*modes(r, th, xi), *modes(r, th, c))


def background(v: Vortex, th: np.ndarray) -> Plane:
    """psi = U e^(in theta) and A = nV grad theta, so A_1 + i A_2 = i (nV/r) e^(i theta)"""
    return plane(v.r, th, [(v.n, v.U, v.U1)], [(1, 1j * v.a, 1j * v.a1)])


def covariant(xi: np.ndarray, dxi, A) -> tuple[np.ndarray, np.ndarray]:
    return dxi[0] - 1j * A[0] * xi, dxi[1] - 1j * A[1] * xi


def integral(v: Vortex, density: np.ndarray) -> float:
    return float(2 * pi * np.sum(v.w * v.r * density.mean(axis=1)))


def energy(v: Vortex, q: Plane) -> float:
    """(1)"""
    D = covariant(q.xi, q.dxi, q.C)
    return integral(v, abs(D[0]) ** 2 + abs(D[1]) ** 2 + q.curl**2 + v.lam / 4 * (1 - abs(q.xi) ** 2) ** 2) / 2


def expansion(f) -> np.ndarray:
    """Coefficients of the polynomial f(t) of degree 4."""
    t = np.array([-1, -0.5, 0, 0.5, 1])
    return np.linalg.solve(np.vander(t, 5, increasing=True), np.array([f(x) for x in t]))


def second_variation(v: Vortex, b: Plane, z: Plane) -> float:
    return 2 * expansion(lambda t: energy(v, b + z.times(t)))[2]


def gauge_adjoint(b: Plane, z: Plane) -> np.ndarray:
    return np.imag(np.conj(b.xi) * z.xi) - z.div


def pieces(v: Vortex, b: Plane, z: Plane) -> np.ndarray:
    """Real linear functions of z from which (5) is built: L[k][r, theta]."""
    D, Db = covariant(z.xi, z.dxi, b.C), covariant(b.xi, b.dxi, b.C)
    inner = np.conj(b.xi) * z.xi
    return np.array(
        [
            D[0].real,
            D[0].imag,
            D[1].real,
            D[1].imag,
            *z.dC[0],
            *z.dC[1],
            *z.C,
            z.xi.real,
            z.xi.imag,
            inner.real,
            inner.imag,
            *(np.imag(np.conj(x) * z.xi) for x in Db),
        ]
    )


def form5(v: Vortex, left: np.ndarray, right: np.ndarray, parts: str = "all") -> np.ndarray:
    """The bilinear form of (5) as a density, from pieces(...) of two fields."""
    weights = [np.ones_like(v.U)] * 8 + [v.U**2] * 2 + [v.lam / 2 * (v.U**2 - 1)] * 2 + [v.lam + 0 * v.U, 1 + 0 * v.U]
    first = 8 if parts == "potential" else 0
    out = sum(w[:, None] * left[k] * right[k] for k, w in enumerate(weights) if k >= first)
    return out + 2 * sum(left[8 + j] * right[14 + j] + left[14 + j] * right[8 + j] for j in range(2))


def Q5(v: Vortex, b: Plane, z: Plane) -> float:
    p = pieces(v, b, z)
    return integral(v, form5(v, p, p))


def bump(rng: np.random.Generator, r: np.ndarray, power: int = 4):
    """A random radial function that vanishes to a high order at 0, and its first two derivatives."""
    q = Polynomial([0] * power + list(rng.normal(size=3)))
    g = np.exp(-r * r / 3)
    p0, p1, p2 = q(r), q.deriv()(r), q.deriv(2)(r)
    return p0 * g, (p1 - 2 * r / 3 * p0) * g, (p2 - 4 * r / 3 * p1 + (4 * r * r / 9 - 2 / 3) * p0) * g


def random_field(rng: np.random.Generator, v: Vortex, th: np.ndarray) -> Plane:
    def terms(ks):
        out = []
        for k in ks:
            (f, f1, _), (g, g1, _) = bump(rng, v.r), bump(rng, v.r)
            out.append((k, f + 1j * g, f1 + 1j * g1))
        return out

    return plane(v.r, th, terms(range(-1, v.n + 3)), terms(range(-2, 4)))


# ---- the blocks of the angular modes, from (5) and (10) ----------------------------------------------------


def channels(n: int, m: int):
    """(10) for u = e_j and u = i e_j: which field, Fourier mode, coefficient. X_0 has the channels f, g."""
    out = []
    for alpha in (1, 1j):
        if m == 0:
            out += [("xi", n, alpha), ("c", 1, alpha)]
        else:
            back = np.conj(alpha)
            out += [("xi", n + m, alpha), ("xi", n - m, back), ("c", 1 - m, 1j * back), ("c", 1 + m, 1j * alpha)]
    return out


def block(v: Vortex, m: int, parts: str = "all", other: int | None = None) -> np.ndarray:
    """The angular mean of (5) as a matrix [i, j, r] on (u, u'), real parts of all components first."""
    th = angles(4 * (m + (other or 0)) + 12)
    b = background(v, th)
    one, zero = np.ones_like(v.r), np.zeros_like(v.r)

    def basis(mode: int) -> list[np.ndarray]:
        out = []
        for f, f1 in ((one, zero), (zero, one)):
            for kind, k, coefficient in channels(v.n, mode):
                term = [(k, coefficient * f, coefficient * f1)]
                z = plane(v.r, th, term if kind == "xi" else [], term if kind == "c" else [])
                out.append(np.array([gauge_adjoint(b, z)]) if parts == "gauge" else pieces(v, b, z))
        return out

    left = basis(m)
    right = left if other is None else basis(other)
    return np.array(
        [[((x[0] * y[0]) if parts == "gauge" else form5(v, x, y, parts)).mean(axis=1) for y in right] for x in left]
    )


def half(matrix: np.ndarray, size: int) -> np.ndarray:
    """The part of a block that acts on real u: rows (u, u') of the first `size` channels."""
    keep = np.r_[0:size, 2 * size : 3 * size]
    return matrix[np.ix_(keep, keep)]


def printed_potential(v: Vortex, x: float = 1.0) -> np.ndarray:
    """V_0 of Lemma 7"""
    al, be = (v.lam + x / 2) * v.U**2 - v.lam / 2, (v.lam - 1) * v.U**2 / 2
    p, q, u, o = v.U1 - v.P * v.U, -v.U1 - v.P * v.U, v.U**2, 0 * v.U
    return np.array([[al, be, p, q], [be, al, q, p], [p, q, u, o], [q, p, o, u]])


def printed_block(v: Vortex, m: int, x: float = 1.0) -> np.ndarray:
    """The zeroth-order matrix of (11)"""
    out = printed_potential(v, x)
    for j, entry in enumerate(((m + v.r * v.P) ** 2, (m - v.r * v.P) ** 2, (m - 1) ** 2, (m + 1) ** 2)):
        out[j, j] = out[j, j] + entry / v.r**2
    return out


ROTATION = np.array([[1, 1, 0, 0], [-1, 1, 0, 0], [0, 0, 1, 1], [0, 0, 1, -1]]) / sqrt(2)


def printed_W(v: Vortex, m: int, x: float = 1.0) -> np.ndarray:
    r, P, U, lam, o = v.r, v.P, v.U, v.lam, 0 * v.r
    out = np.array([[o] * 4] * 4)
    out[0, 0] = m * m / r**2 + P**2 + lam / 2 * (3 * U**2 - 1)
    out[1, 1] = m * m / r**2 + P**2 + lam / 2 * (U**2 - 1) + U**2
    out[2, 2] = out[3, 3] = (m * m + 1) / r**2 + U**2
    out[0, 1] = out[1, 0] = -2 * x * m * P / r
    out[0, 2] = out[2, 0] = -2 * P * U
    out[1, 3] = out[3, 1] = -2 * v.U1
    out[2, 3] = out[3, 2] = -2 * m / r**2
    return out


@lru_cache(None)
def spectrum(v: Vortex, m: int, which: str = "Q") -> tuple[np.ndarray, np.ndarray]:
    """Eigenvalues of the block of mode m on piecewise polynomials, with real multiplicity divided by 2 for m >= 1, and
    the eigenvectors (nodal values). which = "D2E": the form Q - |Theta* z|^2 in place of Q."""
    size = 4 if m else 2
    density = block(v, m)
    if which == "D2E":
        density = density - block(v, m, "gauge")
    density = half(density, size) if m else density
    ks = [k for _, k, _ in channels(v.n, m)][: size if m else 4]
    size = len(ks)
    _, _, m0, m1, *_ = mesh(v.cells)
    count, weight = m0.shape[1], v.w * v.r
    k = np.zeros((size * count,) * 2)
    maps = [m0] * size + [m1] * size
    for i in range(2 * size):
        for j in range(2 * size):
            if np.max(np.abs(density[i, j])) > 1e-12:
                at = np.s_[i % size * count : (i % size + 1) * count, j % size * count : (j % size + 1) * count]
                k[at] += (maps[i].T * (weight * density[i, j])) @ maps[j]
    mass = (m0.T * weight) @ m0
    free = [np.arange(0 if x == 0 else 1, count - 1) for x in ks]
    inverse = [np.linalg.inv(np.linalg.cholesky(mass[np.ix_(f, f)])) for f in free]
    keep = np.concatenate([i * count + f for i, f in enumerate(free)])
    root = np.zeros((len(keep),) * 2)
    start = 0
    for x in inverse:
        root[start : start + len(x), start : start + len(x)] = x
        start += len(x)
    values, vectors = np.linalg.eigh(root @ k[np.ix_(keep, keep)] @ root.T)
    whole = np.zeros((size * count, 6))
    whole[keep] = root.T @ vectors[:, :6]
    return values, whole


# ---- section 1 and Lemma 7: energy, equations, linearised operator ------------------------------------------


def setting() -> None:
    rng, th = np.random.default_rng(1), angles()
    for n, lam in CASES:
        v = vortex(n, lam)
        p, b = near(v), background(v, th)
        eq(
            "(2) radial equation of U",
            lap(p.r, p.U1, p.U2),
            lambda x: p.P**2 * p.U - x * lam / 2 * (1 - p.U**2) * p.U,
            1e-6,
        )
        eq("(3) radial equation of V", p.B1, lambda x: -x * p.U**2 * p.P, 1e-6)
        eq("1 P' = -B - P/r", p.P1, lambda x: -x * p.B - p.P / p.r)
        e = np.exp(1j * n * th)
        D = covariant(b.xi, b.dxi, b.C)
        frame = np.array([np.cos(th) * D[0] + np.sin(th) * D[1], np.cos(th) * D[1] - np.sin(th) * D[0]])
        eq(
            "(4) D_A psi in the frame, curl A = B, div A = 0",
            frame,
            lambda x: np.array([np.outer(v.U1, e), 1j * x * np.outer(v.P * v.U, e)]),
        )
        eq("(4) D_A psi in the frame, curl A = B, div A = 0", b.curl, lambda x: x * v.B[:, None] + 0 * th)
        eq("(4) D_A psi in the frame, curl A = B, div A = 0", b.div, 0)
        radial = np.sum(v.w * v.r * (v.U1**2 + v.P**2 * v.U**2 + v.B**2 + lam / 4 * (1 - v.U**2) ** 2)) / 2
        eq("3 radial energy: E = 2 pi E_r", energy(v, b), lambda x: 2 * pi * x * radial)
        for _ in range(2):
            z, y = random_field(rng, v, th), random_field(rng, v, th)
            size = sqrt(integral(v, abs(z.xi) ** 2 + abs(z.c) ** 2))
            z = z.times(1 / size)
            series = expansion(lambda t: energy(v, b + z.times(t)))
            eq("1 the vortex is a critical point of (1)", series[1], 0)
            gauge = integral(v, gauge_adjoint(b, z) ** 2)
            eq("(9) Q = D^2 E + |Theta* z|^2, Q from (5)", 2 * series[2], lambda x: Q5(v, b, z) - x * gauge)
            Dz, inner = covariant(z.xi, z.dxi, b.C), np.conj(b.xi) * z.xi
            t = 0.7
            moved = b + z.times(t)
            for j in range(2):
                eq(
                    "4 covariant derivative of psi + t xi",
                    covariant(moved.xi, moved.dxi, moved.C)[j],
                    lambda x: D[j] + t * (Dz[j] - 1j * z.C[j] * b.xi) - x * t * t * 1j * z.C[j] * z.xi,
                )
                grad_inner = np.imag(np.conj(b.dxi[j]) * z.xi + np.conj(b.xi) * z.dxi[j])
                eq(
                    "4 grad Im(conj(psi) xi)",
                    grad_inner,
                    lambda x: np.imag(np.conj(D[j]) * z.xi) + x * np.imag(np.conj(b.xi) * Dz[j]),
                )
            gradient = sum(x**2 for row in z.dC for x in row)
            eq(
                "5 C_r + i C_theta = c e^(-i theta), |grad C| = |grad c|",
                np.cos(th) * z.C[0] + np.sin(th) * z.C[1] + 1j * (np.cos(th) * z.C[1] - np.sin(th) * z.C[0]),
                lambda x: z.c * np.exp(-1j * x * th),
            )
            eq(
                "5 C_r + i C_theta = c e^(-i theta), |grad C| = |grad c|",
                gradient,
                abs(z.dc[0]) ** 2 + abs(z.dc[1]) ** 2,
            )
            h = z.xi * np.exp(-1j * n * th)
            coupled = [np.imag(np.conj(D[j]) * z.xi) for j in range(2)]
            eq(
                "Lemma 7 Im(conj(D_A psi) xi) = (U' Im h, -PU Re h)",
                np.cos(th) * coupled[0] + np.sin(th) * coupled[1],
                lambda x: x * v.U1[:, None] * h.imag,
            )
            eq(
                "Lemma 7 Im(conj(D_A psi) xi) = (U' Im h, -PU Re h)",
                np.cos(th) * coupled[1] - np.sin(th) * coupled[0],
                -(v.P * v.U)[:, None] * h.real,
            )
            for k, (f, f1, _) in ((k, bump(rng, v.r)) for k in (-2, 0, n + 1)):
                single = covariant(*modes(v.r, th, [(k, f, f1)]), b.C)
                eq(
                    "Lemma 7 |D_A(f e^(ik theta))|^2",
                    abs(single[0]) ** 2 + abs(single[1]) ** 2,
                    lambda x: (f1**2 + (k - x * v.nV) ** 2 * f**2 / v.r**2)[:, None] + 0 * th,
                )
            cross = [
                sum(z.C[j] * np.imag(np.conj(D[j]) * z.xi) for j in range(2)),
                sum(z.C[j] * np.imag(np.conj(Dz[j]) * b.xi) for j in range(2)),
            ]
            terms = (
                abs(Dz[0]) ** 2
                + abs(Dz[1]) ** 2
                + v.U[:, None] ** 2 * abs(z.c) ** 2
                + z.curl**2
                + lam / 2 * (v.U[:, None] ** 2 - 1) * abs(z.xi) ** 2
                + lam * inner.real**2
            )
            eq("4 display of D^2 E", 2 * series[2], lambda x: integral(v, terms + 2 * x * cross[0] + 2 * cross[1]))
            eq(
                "4 display of |Theta* z|^2",
                gauge,
                lambda x: integral(
                    v,
                    inner.imag**2
                    + z.div**2
                    + 2 * x * sum(z.C[j] * np.imag(np.conj(D[j]) * z.xi + np.conj(b.xi) * Dz[j]) for j in range(2)),
                ),
            )
            eq(
                "4 int curl^2 + div^2 = int |grad C|^2",
                integral(v, z.curl**2 + z.div**2),
                lambda x: x * integral(v, gradient),
            )
            # gauge transformations: gamma = Re(f e^(ik theta)), grad gamma = (d_1 + i d_2) gamma
            k = int(rng.integers(0, 4))
            f, f1, f2 = bump(rng, v.r)
            d1, d2 = f2 - k * f1 / v.r + k * f / v.r**2, f2 + k * f1 / v.r - k * f / v.r**2
            gamma = np.outer(f, np.cos(k * th))
            parts = modes(v.r, th, [(k, f / 2, f1 / 2), (-k, f / 2, f1 / 2)])[1]
            c, dc = modes(v.r, th, [(k + 1, (f1 - k * f / v.r) / 2, d1 / 2), (1 - k, (f1 + k * f / v.r) / 2, d2 / 2)])
            eq("4 grad gamma as a field c", c, parts[0].real + 1j * parts[1].real)
            theta = Plane(
                1j * gamma * b.xi, tuple(1j * (parts[j].real * b.xi + gamma * b.dxi[j]) for j in range(2)), c, dc
            )
            image = -np.outer(f2 + f1 / v.r - k * k * f / v.r**2, np.cos(k * th))
            eq(
                "Lemma 5 Theta* Theta = -Delta + U^2",
                gauge_adjoint(b, theta),
                lambda x: image + x * v.U[:, None] ** 2 * gamma,
            )
            y, theta = (q.times(1 / sqrt(integral(v, abs(q.xi) ** 2 + abs(q.c) ** 2))) for q in (y, theta))
            mixed = (second_variation(v, b, y + theta) - second_variation(v, b, y + theta.times(-1))) / 4
            eq("Lemma 5 D^2 E(Theta gamma, .) = 0", mixed, 0, 1e-6)
            left, right = pieces(v, b, y), pieces(v, b, theta)
            eq(
                "Lemma 5 Q(z, Theta gamma) = <Theta* z, Theta* Theta gamma>",
                integral(v, form5(v, left, right)),
                lambda x: x * integral(v, gauge_adjoint(b, y) * gauge_adjoint(b, theta)),
                1e-6,
            )
            size2 = abs(z.xi) ** 2 + abs(z.c) ** 2
            small = pieces(v, b, z)
            bound = 2 * (v.U1 + v.P * v.U)[:, None] * size2
            coupling = 4 * sum(small[8 + j] * small[14 + j] for j in range(2))
            less("Lemma 6 last term of (5) >= -2(U' + PU)|z|^2", -coupling, lambda x: x * bound, 0.2, 1e-9)
            kappa = (1 + lam / 2) * (1 - v.U**2) + 2 * (v.U1 + v.P * v.U)
            less(
                "Lemma 6 zeroth-order part of (5) >= (1 - kappa)|z|^2",
                (1 - kappa[:, None]) * size2,
                lambda x: x * form5(v, small, small, "potential") + (1 - x) * -bound,
                1.5,
                1e-9,
            )
            potential = lam / 2 * (v.U[:, None] ** 2 - 1) * abs(z.xi) ** 2 + lam * inner.real**2 + inner.imag**2
            less(
                "Lemma 6 terms in xi alone",
                (1 - (1 + lam / 2) * (1 - v.U[:, None] ** 2)) * abs(z.xi) ** 2,
                potential,
                slack=1e-9,
            )

        for m in range(1, n + 3):
            u = [bump(rng, v.r) for _ in range(8)]
            values = [u[j][0] + 1j * u[j + 4][0] for j in range(4)]
            field = plane(
                v.r,
                th,
                [(n + m, values[0], 0 * v.r), (n - m, np.conj(values[1]), 0 * v.r)],
                [(1 + m, 1j * values[3], 0 * v.r), (1 - m, 1j * np.conj(values[2]), 0 * v.r)],
            )
            norm = np.sum(v.w * v.r * sum(abs(x) ** 2 for x in values))
            eq(
                "(10) |J_m u|^2 = 2 pi |u|^2",
                integral(v, abs(field.xi) ** 2 + abs(field.c) ** 2),
                lambda x: 2 * pi * x * norm,
            )
            sample = v.at(np.array([0.13, 0.4, 0.9, 1.7, 2.6, 4.1, 7.0]))
            whole = block(sample, m)
            one = half(whole, 4)
            complex_linear = np.zeros_like(whole)
            for i, j in ((i, j) for i in range(2) for j in range(2)):
                for part in range(2):
                    complex_linear[8 * i + 4 * part : 8 * i + 4 * part + 4, 8 * j + 4 * part : 8 * j + 4 * part + 4] = (
                        one[4 * i : 4 * i + 4, 4 * j : 4 * j + 4]
                    )
            eq("Lemma 7 the block is Hermitian: the same on u and i u; (12)", whole, complex_linear)
            eq("(11) q_m, matrix of the zeroth-order terms", one[:4, :4], lambda x: printed_block(sample, m, x))
            eq("(11) q_m, matrix of the derivatives", one[4:, 4:], np.eye(4)[:, :, None] + 0 * sample.r)
            eq("(11) q_m, matrix of the derivatives", one[:4, 4:], 0)
            rotated = np.einsum("ij,jkr,lk->ilr", ROTATION, one[:4, :4], ROTATION)
            eq("Lemma 7 W_m in the variables y", rotated, lambda x: printed_W(sample, m, x))
            other = m % 3 + (2 if m % 3 + 1 == m else 1)
            eq("Lemma 7 different modes do not couple", block(sample, m, other=other), 0)
            eq("Lemma 7 different modes do not couple", block(sample, 0, other=m), 0)


# ---- section 2 ---------------------------------------------------------------------------------------------


def profile() -> None:
    for n, lam in CASES + ((3, 900.0), (4, 200.0)):
        v = vortex(n, lam)
        p = near(v, 0.05 if lam < 100 else 0.02)
        r, U, P, B, V = p.r, p.U, p.P, p.B, p.nV / n
        w, w1 = 1 - V, -r * B / n
        B0, beta = v.field_at_0, 1 / r + P
        U3 = p.U3 if lam < 100 else None  # third derivatives are too noisy on the fine cells
        holds(
            "Lemma 1 (a) 0 < V < 1, V' > 0, P > 0, B > 0, B' < 0",
            np.all((0 < V) & (V < 1) & (w1 < 0) & (P > 0) & (B > 0) & (p.B1 < 1e-6)),
        )
        holds("Lemma 1 (b) 0 < U < 1, U' > 0", np.all((0 < U) & (U < 1) & (p.U1 > 0)))
        w2 = -(B + r * p.B1) / n
        eq("Lemma 1 (w'/r)' = U^2 w/r", w2 / r - w1 / r**2, lambda x: x * U**2 * w / r, 1e-6)
        eq(
            "Lemma 1 (w w'/r)' = w'^2/r + U^2 w^2/r",
            w1**2 / r + w * (w2 / r - w1 / r**2),
            lambda x: w1**2 / r + x * U**2 * w**2 / r,
            1e-6,
        )
        phi = P**2 - lam / 2 * (1 - U**2)
        if lam < 100:
            slope_phi = 2 * P * p.P1 + lam * U * p.U1
            eq("Lemma 1 Delta U = phi U; phi' as in (I4)", lap(r, p.U1, p.U2), lambda x: x * phi * U, 1e-6)
            eq(
                "Lemma 1 Delta U = phi U; phi' as in (I4)",
                slope_phi,
                lambda x: -2 * x * P * B - 2 * P**2 / r + lam * U * p.U1,
            )
            u1 = p.U1 / r**n - n * U / r ** (n + 1)
            u2 = p.U2 / r**n - 2 * n * p.U1 / r ** (n + 1) + n * (n + 1) * U / r ** (n + 2)
            inside = r < 1
            q = n * n * (V**2 - 2 * V) / r**2 - lam / 2 * (1 - U**2)
            scale = r ** (2 * n)
            eq(
                "(6) (r^(2n+1) u')' = r^(n+1) q U",
                (scale * ((2 * n + 1) * u1 + r * u2) / r ** (2 * n + 1))[inside] / 10,
                lambda x: (x * r ** (n + 1) * q * U / r ** (2 * n + 1))[inside] / 10,
                1e-4,
            )
        if lam < 2 and n < 3:
            points = np.array([0.1, 0.2, 0.3])
            c = v.at(points)
            defect = (B0 * points**2 / 2 - c.nV) / points ** (2 * n + 2)
            less("Lemma 1 (c) nV = B(0) r^2/2 + O(r^(2n+2)), U = r^n u", abs(defect / defect[0] - 1), 0.25)
        c = v.at(np.array([0.02, 0.04, 0.08]) if lam < 100 else np.array([0.01, 0.015, 0.02]))
        ratio = c.U / c.r**n
        less("Lemma 1 (c) nV = B(0) r^2/2 + O(r^(2n+2)), U = r^n u", abs(ratio / ratio[0] - 1), 0.1)
        less("Lemma 1 (d) U' -> 0 at infinity", v.at(np.array([12.0])).U1, 1e-3)

        e, e1 = p.U1 - P * U, p.U2 - p.P1 * U - P * p.U1
        if lam == 1:
            eq("Lemma 2 (i) e = 0 at lambda = 1, e < 0 for lambda > 1", e, 0)
        else:
            less("Lemma 2 (i) e = 0 at lambda = 1, e < 0 for lambda > 1", e, 0)
        g = B - lam / 2 * (1 - U**2)
        eq("Lemma 2 (i) e' = -beta e + U g", e1, lambda x: -beta * e + x * U * g, 1e-6)
        eq("Lemma 2 (i) g' = U(lambda U' - PU)", p.B1 + lam * U * p.U1, lambda x: U * (x * lam * p.U1 - P * U), 1e-6)
        eq("Lemma 2 (i) beta' = -1/r^2 - B - P/r", -1 / r**2 + p.P1, lambda x: -1 / r**2 - x * B - P / r)
        eq(
            "Lemma 2 (i) lambda U' - PU = e + (lambda-1)U', U'/U - P = e/U",
            lam * p.U1 - P * U,
            lambda x: x * e + (lam - 1) * p.U1,
        )
        eq("Lemma 2 (i) lambda U' - PU = e + (lambda-1)U', U'/U - P = e/U", p.U1 / U - P, e / U)
        if U3 is not None:
            e2 = U3 - p.P2 * U - 2 * p.P1 * p.U1 - P * p.U2
            alpha = (1 + r * P) * (1 + r * p.U1 / U) / r**2 + U**2 + B
            eq("(I1) Delta e", lap(r, e1, e2), lambda x: x * alpha * e + e / U * e1 + (lam - 1) * U**2 * p.U1, 1e-5)
            eq(
                "Lemma 2 (i) Delta e before collecting",
                lap(r, e1, e2),
                lambda x: (
                    x * (1 / r**2 + B + P / r) * e
                    + (p.U1 / U - P) * e1
                    + p.U1 / U * beta * e
                    + U**2 * (lam * p.U1 - P * U)
                ),
                1e-5,
            )
            holds("(I1) alpha > 0", np.all(alpha > 0))
        H = (p.U1**2 - P**2 * U**2 + B**2) / 2 - lam / 8 * (1 - U**2) ** 2
        H1 = p.U1 * p.U2 - P * p.P1 * U**2 - P**2 * U * p.U1 + B * p.B1 + lam / 2 * (1 - U**2) * U * p.U1
        eq("(I2a) H' = (P^2 U^2 - U'^2)/r >= 0", H1, lambda x: (P**2 * U**2 - x * p.U1**2) / r, 1e-6)
        less("(I2a) H' = (P^2 U^2 - U'^2)/r >= 0", -H1, 0, slack=1e-6)
        less("Lemma 2 (ii) H <= 0, H -> 0 at infinity", H, 0, slack=1e-7)
        less("Lemma 2 (ii) H <= 0, H -> 0 at infinity", abs(H[-1]), 1e-5)
        start = v.at(np.array([1e-3]))
        H0 = (start.U1**2 - start.P**2 * start.U**2 + start.B**2) / 2 - lam / 8 * (1 - start.U**2) ** 2
        eq(
            "Lemma 2 (ii) H(0+) = B(0)^2/2 - lambda/8 <= 0",
            H0[0] / lam,
            lambda x: (B0**2 / 2 - x * lam / 8) / lam,
            1e-4,
        )
        less("Lemma 2 (ii) H(0+) = B(0)^2/2 - lambda/8 <= 0", H0[0], 0, slack=1e-5)
        less("Lemma 2 (ii) B(0) <= sqrt(lambda)/2, nV <= B(0) r^2/2", B0, lambda x: x * sqrt(lam) / 2, 0.99, 1e-7)
        less("Lemma 2 (ii) B(0) <= sqrt(lambda)/2, nV <= B(0) r^2/2", p.nV, lambda x: x * B0 * r**2 / 2, 0.99, 1e-9)
        less("Lemma 2 (iii) (1 - U^2)/2 <= B <= P", (1 - U**2) / 2, lambda x: x * B, 0.99, 1e-8)
        less("Lemma 2 (iii) (1 - U^2)/2 <= B <= P", B, lambda x: x * P, 0.5)
        eq("(I2b) (B - (1 - U^2)/2)' = U e", p.B1 + U * p.U1, lambda x: x * U * e, 1e-6)
        k = B / P
        eq(
            "Lemma 2 (iii) k' = -U^2 + k^2 + k/r",
            p.B1 / P - B * p.P1 / P**2,
            lambda x: -(U**2) + x * k**2 + k / r,
            1e-6,
        )
        eq("(I3) Delta P = (U^2 + 1/r^2) P", lap(r, p.P1, p.P2), lambda x: (U**2 + x / r**2) * P, 1e-6)
        less("Lemma 2 (iv) (1 - U^2) r^2/2 <= 2nV", (1 - U**2) * r**2 / 2, lambda x: 2 * x * p.nV, 0.9, 1e-8)
        R0 = sqrt(8 * n)
        far = near(v, R0, 14)
        zeta = n / R0 * np.exp(-(far.r - R0) / 2)
        less("Lemma 2 (iv) U^2 >= 1/2, P <= zeta, B <= 2 zeta", 0.5, lambda x: far.U**2 * x, 0.5)
        less("Lemma 2 (iv) U^2 >= 1/2, P <= zeta, B <= 2 zeta", far.P, zeta)
        less("Lemma 2 (iv) U^2 >= 1/2, P <= zeta, B <= 2 zeta", far.B, 2 * zeta)
        less("Lemma 2 (iv) U' <= PU <= P, 1 - U <= 1 - U^2 <= 2B", far.U1, lambda x: x * far.P * far.U, 0.9, 1e-9)
        less("Lemma 2 (iv) U' <= PU <= P, 1 - U <= 1 - U^2 <= 2B", 1 - far.U**2, lambda x: 2 * x * far.B, 0.9, 1e-9)
        eq(
            "Lemma 2 (iv) lap zeta <= zeta/4",
            zeta / 4 - zeta / (2 * far.r),
            lambda x: lap(far.r, -x * zeta / 2, zeta / 4),
        )
        x0 = 3.0
        tail = v.at(*gauss((x0, 4, 6, 8, 11, 14, 18, 22)))
        eq(
            "Lemma 2 (iv) B = int_r^oo U^2 P",
            v.at(np.array([x0])).B[0],
            lambda x: x * np.sum(tail.w * tail.U**2 * tail.P),
        )


# ---- section 3 ---------------------------------------------------------------------------------------------


def radial() -> None:
    rng = np.random.default_rng(3)
    for n, lam in CASES:
        v = vortex(n, lam)
        r, w, U, P, B = v.r, v.w * v.r, v.U, v.P, v.B

        def E_r(xi, xi1, eta, eta1) -> float:
            u, u1, a, a1 = U + xi, v.U1 + xi1, v.a + eta, v.a1 + eta1
            return float(
                np.sum(w * (u1**2 + (n / r - a) ** 2 * u**2 + (a1 + a / r) ** 2 + lam / 4 * (1 - u**2) ** 2)) / 2
            )

        def Q_r(xi, xi1, eta, eta1, x: float = 1.0) -> float:
            return float(
                np.sum(
                    w
                    * (
                        xi1**2
                        + (P**2 + lam / 2 * (3 * U**2 - 1)) * xi**2
                        + eta1**2
                        + (1 / r**2 + U**2) * eta**2
                        - 4 * x * P * U * xi * eta
                    )
                )
            )

        for _ in range(4):
            (xi, xi1, _), (eta, eta1, _) = bump(rng, r, n), bump(rng, r, 1)
            series = expansion(lambda t: E_r(t * xi, t * xi1, t * eta, t * eta1))
            eq("(8) second variation of E_r; first variation 0", series[1], 0)
            eq("(8) second variation of E_r; first variation 0", 2 * series[2], lambda x: Q_r(xi, xi1, eta, eta1, x))
            t = 0.3
            eq(
                "3 (P - t eta)(U + t xi) and int 2 eta eta' = 0",
                (n / r - v.a - t * eta) * (U + t * xi),
                lambda x: P * U + t * (P * xi - U * eta) - x * t * t * xi * eta,
            )
            eq("3 (P - t eta)(U + t xi) and int 2 eta eta' = 0", np.sum(v.w * 2 * eta * eta1), 0)
            for h, h1 in ((xi, xi1), (eta, eta1)):
                norm = sqrt(np.sum(w * (h1**2 + h**2 / r**2 + h**2)))
                size = lambda f: sqrt(np.sum(w * f**2))  # noqa: E731
                less("(7) sup |h| <= 2^(1/2) |h|_1", np.max(np.abs(h)), lambda x: x * sqrt(2) * norm, 0.2)
                less(
                    "(7) h^2 <= 2 int |h h'| <= 2 |h'| |h/r|",
                    np.max(h**2),
                    lambda x: x * 2 * np.sum(v.w * abs(h * h1)),
                    0.2,
                )
                less(
                    "(7) h^2 <= 2 int |h h'| <= 2 |h'| |h/r|",
                    np.sum(v.w * abs(h * h1)),
                    lambda x: x * size(h1) * size(h / r),
                    0.2,
                )
            norm = np.sum(w * (xi1**2 + n * n * xi**2 / r**2 + xi**2 + eta1**2 + eta**2 / r**2 + eta**2))
            less("Lemma 3 Q_r > 0 on H", 0.05 * norm, Q_r(xi, xi1, eta, eta1))
            q0 = np.sum(w * (xi1**2 + n * n * xi**2 / r**2 + eta1**2 + eta**2 / r**2 + lam * xi**2 + eta**2))
            less("Lemma 3 q_0 >= |k|_H^2", norm, lambda x: x * q0, 0.5, 1e-9)

            # xi = D_1 f, eta = D_2 g with f, g supported away from 0
            (f, f1, _), (g, g1, _) = bump(rng, r), bump(rng, r)
            D1, D2, D11, D21 = r * v.U1, r * B, v.U1 + r * v.U2, B + r * v.B1
            value_ = Q_r(D1 * f, D11 * f + D1 * f1, D2 * g, D21 * g + D2 * g1)
            density = D1**2 * f1**2 + D2**2 * g1**2 + lam * U * (1 - U**2) * D1 * f**2 + 2 * P * U**2 * D2 * g**2
            eq(
                "Lemma 3 Q_r[D_1 p, D_2 q]",
                value_,
                lambda x: np.sum(w * (density + 2 * x * P * U * D1 * D2 * (f - g) ** 2)),
                1e-6,
            )
            D12 = 2 * v.U2 + r * v.U3
            eq(
                "Lemma 3 int ((Dp)')^2 r dr",
                np.sum(w * (D11 * f + D1 * f1) ** 2),
                lambda x: np.sum(w * (D1**2 * f1**2 - x * D1 * lap(r, D11, D12) * f**2)),
                1e-6,
            )
        p = near(v)
        r, U, P, B = p.r, p.U, p.P, p.B
        D1, D2 = r * p.U1, r * B
        lap1, lap2 = lap(r, p.U1 + r * p.U2, 2 * p.U2 + r * p.U3), lap(r, B + r * p.B1, 2 * p.B1 + r * p.B2)
        eq(
            "(I4) M_0 D, entry 1",
            -lap1 + (P**2 + lam / 2 * (3 * U**2 - 1)) * D1 - 2 * P * U * D2,
            lambda x: x * lam * U * (1 - U**2),
            1e-5,
        )
        eq("(I4) M_0 D, entry 1", 2 * U * (P**2 - (P**2 - lam / 2 * (1 - U**2))), lam * U * (1 - U**2))
        eq("(I4) M_0 D, entry 2", -lap2 + (1 / r**2 + U**2) * D2 - 2 * P * U * D1, lambda x: 2 * x * P * U**2, 1e-5)
        eq("3 a'' + a'/r - a/r^2 = -U^2 P", p.a2 + p.a1 / r - p.a / r**2, lambda x: -x * U**2 * P, 1e-6)
        f_star, a_star = (r**2 / (1 + r**2)) ** (n / 2), n * r / (1 + r**2)
        eq("3 n/r - a_* = n/(r(1 + r^2)), 1 - f_* = O(r^-2)", n / r - a_star, lambda x: x * n / (r * (1 + r**2)))
        less("3 n/r - a_* = n/(r(1 + r^2)), 1 - f_* = O(r^-2)", 1 - f_star, lambda x: x * n / (2 * r**2), 0.9)
        less("Lemma 4 step 3: U' <= PU <= n/r, a <= sqrt(lambda) r/4", p.U1, lambda x: x * P * U, 0.9, 1e-9)
        less("Lemma 4 step 3: U' <= PU <= n/r, a <= sqrt(lambda) r/4", p.a, lambda x: x * sqrt(lam) * r / 4, 0.9, 1e-9)
        # r_0 from nV <= sqrt(lambda) r^2/4 alone
        grid = np.linspace(1e-3, 3, 3000)
        good = (n - sqrt(lam) * grid**2 / 4) ** 2 - lam * grid**2 / 2 >= n * n / 4
        r0 = grid[np.argmin(good) - 1]
        c = v.at(np.linspace(0.05, r0, 40))
        less("Lemma 4 step 3: near 0", n * n / (4 * c.r**2), lambda x: x * (c.P**2 - lam / 2 * (1 - c.U**2)), 0.5)
        less("Lemma 4 step 3: near 0", c.U, lambda x: x * (c.r / r0) ** (n / 2), 0.2, 1e-9)
        less("Lemma 4 step 3: near 0", c.U1, n * c.U / c.r)
        if lam == 1:
            eq("Lemma 4 step 1: H = 0, B = (1 - U^2)/2", B, lambda x: x * (1 - U**2) / 2)
            eq("Lemma 4 step 1: H = 0, B = (1 - U^2)/2", (p.U1**2 - P**2 * U**2 + B**2) / 2 - (1 - U**2) ** 2 / 8, 0)
            eq("Lemma 4 step 1: (log U)' = P, Delta log U = -B", p.U1 / U, lambda x: x * P)
            eq(
                "Lemma 4 step 1: (log U)' = P, Delta log U = -B",
                lap(r, p.U1 / U, p.U2 / U - (p.U1 / U) ** 2),
                lambda x: -x * B,
                1e-6,
            )
            eq("Lemma 4 step 1: (log U)' = P, Delta log U = -B", (P + r * p.P1) / r, -B)
        for width in (0.2, 6.0):
            again = vortex(n, lam, width=width).nodal
            eq("Lemma 4 one solution, from three starts", np.append(*again), np.append(*v.nodal))
        if lam < 5:
            close = Vortex(n, lam * 1.001, v.cells, relax(n, lam * 1.001, v.cells, *v.nodal), v.r, v.w)
            less("Lemma 4 continuity in lambda", np.max(np.abs(close.U - v.U)) + np.max(np.abs(close.a - v.a)), 1e-3)


# ---- section 6 ---------------------------------------------------------------------------------------------

BARRIER = Polynomial([346, -24.5, 0.8, -0.01]) * 1e-4


def large_coupling() -> None:
    for n, lam in ((3, 900.0), (4, 900.0), (5, 900.0), (3, 3600.0)):
        v, eps = vortex(n, lam), 1 / (2 * sqrt(lam))
        unit = sqrt(lam / 2)
        p = v.at(np.linspace(0.05, sqrt(30), 60) / unit)
        s = (p.r * unit) ** 2
        less("6 nV <= eps s", p.nV, lambda x: x * eps * s, 0.25, 1e-10)
        eq(
            "(13) Delta U in rho",
            2 / lam * lap(p.r, p.U1, p.U2),
            lambda x: ((n - p.nV) ** 2 / s - x + p.U**2) * p.U,
            1e-4,
        )
        g = s**1.5 * BARRIER(s)
        less("Lemma 9 U <= g", p.U, lambda x: x * g, 0.7)
        rho, whole = p.r * unit, Polynomial([0, 0, 0, 1]) * BARRIER(Polynomial([0, 0, 1]))
        shifts = (rho[:, None] + np.array([-2, -1, 1, 2]) * 1e-4).ravel()
        c = v.at(shifts / unit)
        flux = shifts * (whole(shifts) * c.U1 / unit - c.U * whole.deriv()(shifts))  # rho g^2 W' for W = U/g
        left = flux.reshape(-1, 4) @ np.array([1, -8, 8, -1]) / 12e-4
        lap_U, lap_g = 2 / lam * lap(p.r, p.U1, p.U2), lap(rho, whole.deriv()(rho), whole.deriv(2)(rho))
        eq(
            "Lemma 8 (rho g^2 W')' = rho (g Delta U - U Delta g) >= rho U g (U^2 - g^2)",
            left,
            lambda x: rho * (g * lap_U - x * p.U * lap_g),
            1e-4,
        )
        less(
            "Lemma 8 (rho g^2 W')' = rho (g Delta U - U Delta g) >= rho U g (U^2 - g^2)",
            rho * p.U * g * (p.U**2 - g**2),
            left,
            slack=1e-6,
        )
        less(
            "Lemma 9 (n - nV)^2/s >= (3 - eps s)^2/s >= 9/s - 6 eps >= 9/s - 1/10",
            (3 - eps * s) ** 2 / s,
            lambda x: x * (n - p.nV) ** 2 / s,
            0.7,
        )
        less(
            "Lemma 9 (n - nV)^2/s >= (3 - eps s)^2/s >= 9/s - 6 eps >= 9/s - 1/10",
            9 / s - 6 * eps,
            lambda x: x * (3 - eps * s) ** 2 / s,
            0.9,
            1e-12,
        )
        less(
            "Lemma 9 (n - nV)^2/s >= (3 - eps s)^2/s >= 9/s - 6 eps >= 9/s - 1/10",
            9 / s - 0.1,
            9 / s - 6 * eps,
            slack=1e-12,
        )
        points, w = gauss((0, *(sqrt(x) / unit for x in (3, 8, 15, 22, 30, 40))))
        c = v.at(points, w)
        rho = points * unit
        s = rho**2
        matrix = block(c, n + 1)
        f, f1 = rho * (1 - s / 40) ** 4, unit * ((1 - s / 40) ** 4 - 8 * s / 40 * (1 - s / 40) ** 3)
        q = np.sum(w * points * (matrix[1, 1] * f**2 + 2 * matrix[1, 9] * f * f1 + matrix[9, 9] * f1**2))
        potential = (lam + 0.5) * c.U**2 - lam / 2
        eq(
            "Lemma 10 q_(n+1)[u], first line",
            q,
            lambda x: np.sum(w * points * (f1**2 + (1 + x * c.nV) ** 2 * f**2 / points**2 + potential * f**2)),
        )
        eq(
            "Lemma 10 q_(n+1)[u], second line",
            q,
            lambda x: np.sum(
                w * unit * rho * ((f1 / unit) ** 2 + (1 + c.nV) ** 2 * f**2 / s + ((2 + x / lam) * c.U**2 - 1) * f**2)
            ),
            wrong=1.5,
        )
        bound = -111599628004169621 / 343266597273600000
        less("Lemma 10 2 q_(n+1)[u] <= J < 0", 2 * q, lambda x: x * bound, 9)
    s, w = gauss((0, 10, 20, 30, 40))
    q, q1 = (1 - s / 40) ** 4, -((1 - s / 40) ** 3) / 10
    core = s < 30
    J = np.sum(w * ((q + 2 * s * q1) ** 2 + (1 + s / 60) ** 2 * q**2 - s * q**2)) + 1801 / 900 * (
        np.sum((w * s**4 * BARRIER(s) ** 2 * q**2)[core]) + np.sum((w * s * q**2)[~core])
    )
    eq("Lemma 10 the value of J", J, lambda x: x * bound, 1e-10)
    eq("Lemma 10 the value of J", J, -0.325, 5e-4)
    rho = np.linspace(0.05, sqrt(30), 200)
    s, X = rho**2, Polynomial([0, 0, 1])
    g = Polynomial([0, 0, 0, 1]) * BARRIER(X)
    for eps in (1 / 60, 1 / 200):
        left = lap(rho, g.deriv()(rho), g.deriv(2)(rho)) - (9 / s - 6 * eps - 1 + g(rho) ** 2) * g(rho)
        d1, d2 = BARRIER.deriv(), BARRIER.deriv(2)
        eq(
            "(I7) Delta g - (9/s - 6 eps - 1 + g^2) g",
            left,
            lambda x: rho**3 * (4 * s * d2(s) + 16 * x * d1(s) + (1 + 6 * eps) * BARRIER(s) - s**3 * BARRIER(s) ** 3),
            1e-10,
        )
        less("Lemma 9 the bracket is negative, P_3 > 0", left, 0)
    eq("Lemma 9 g(R)^2 = 1.00467", g(sqrt(30)) ** 2, lambda x: 1.00467 * x, 1e-9)
    less("Lemma 9 the bracket is negative, P_3 > 0", 0, BARRIER(np.linspace(0, 30, 301)))


# ---- section 7 ---------------------------------------------------------------------------------------------


@lru_cache(None)
def decaying(n: int, lam: float, m: int) -> tuple[np.ndarray, np.ndarray]:
    """Nodal values of v = r^m chi, chi the solution of (14) that decays, v(0) = 1: collocation, C^1 at the joints."""
    b = vortex(n, lam)
    x = nodes(b.cells)
    size = len(x)
    inner = np.ones(size, bool)
    inner[::DEGREE] = False
    at = x[inner]
    d = [rows(b.cells, at, k) for k in range(3)]
    u = d[0] @ b.nodal[0]
    m0 = np.zeros((size, size))
    m0[inner] = d[2] + ((1 - 2 * m) / at)[:, None] * d[1] - (u**2)[:, None] * d[0]
    for j in range(DEGREE, size - 1, DEGREE):
        cell = j // DEGREE
        left = rows((b.cells[cell - 1], b.cells[cell]), x[[j]], 1)[0]
        m0[j, j - DEGREE : j + 1] += left
        m0[j] -= rows(b.cells, x[[j]], 1)[0]
    m0[0, 0] = m0[-1, -1] = 1
    right = np.zeros(size)
    right[0] = 1
    return x, np.linalg.solve(m0, right)


class Test:
    """chi_m, z, h and the test vector y of section 7 at the points of the vortex b, with derivatives."""

    def __init__(self, b: Vortex, m: int):
        nodal = decaying(b.n, b.lam, m)[1]
        r = b.r
        v, v1, v2, v3 = (rows(b.cells, r, k) @ nodal for k in range(4))
        self.v, self.v1 = v, v1
        down = r ** (-1.0 * m)
        self.chi = down * v
        self.chi1 = down * (v1 - m * v / r)
        self.chi2 = down * (v2 - 2 * m * v1 / r + m * (m + 1) * v / r**2)
        self.z, self.z1 = -(self.chi1 + m * self.chi / r), -down * (v2 - m * v1 / r)
        self.z2 = -down * (v3 - 2 * m * v2 / r + m * (m + 1) * v1 / r**2)
        P, P1, P2 = b.P, b.P1, b.P2
        self.h = self.chi / P
        self.h1 = (self.chi1 - self.h * P1) / P
        self.h2 = (self.chi2 - 2 * self.h1 * P1 - self.h * P2) / P
        h, h1, h2, U, U1, U2, U3, chi, chi1, chi2 = (
            self.h,
            self.h1,
            self.h2,
            b.U,
            b.U1,
            b.U2,
            b.U3,
            self.chi,
            self.chi1,
            self.chi2,
        )
        self.y = np.array([U1 * h, U * chi, self.z, self.z])
        self.y1 = np.array([U2 * h + U1 * h1, U1 * chi + U * chi1, self.z1, self.z1])
        self.y2 = np.array([U3 * h + 2 * U2 * h1 + U1 * h2, U2 * chi + 2 * U1 * chi1 + U * chi2, self.z2, self.z2])


def low_modes() -> None:
    for n, lam in CASES:
        whole = vortex(n, lam)
        b = near(whole)
        r, U, P, B = b.r, b.U, b.P, b.B
        F, e = b.U1**2 - P**2 * U**2, b.U1 - P * U
        F1 = 2 * b.U1 * b.U2 - 2 * P * b.P1 * U**2 - 2 * P**2 * U * b.U1
        eq("Lemma 11 F = e(U' + PU)", F, lambda x: e * (x * b.U1 + P * U))
        for m in range(1, n + 1):
            t = Test(b, m)
            size = np.max(np.abs(t.y))
            eq("(14) chi_m", lap(r, t.chi1, t.chi2) / size, lambda x: (x * m * m / r**2 + U**2) * t.chi / size, 1e-6)
            holds("7 (i) chi_m > 0, decreasing", np.all(t.chi > 0) and np.all(t.chi1 < 0))
            far = r > 5
            fall = np.log(np.abs(np.append(t.chi[far], t.chi1[far]))) + np.tile(r[far] / 2, 2)
            less("7 (i) chi_m, chi_m' = O(e^(-r/2))", fall[-1], fall[0])
            close = Test(whole.at(np.array([0.02, 0.05, 0.1])), m)
            less("7 (ii) chi_m = r^-m v, v(0) = 1, v' = O(r)", np.abs(close.v - 1), 0.05)
            less("7 (ii) chi_m = r^-m v, v(0) = 1, v' = O(r)", np.abs(close.v1), 2 * np.array([0.02, 0.05, 0.1]))
            if m == 1:
                eq("7 P is a multiple of chi_1", t.chi / t.chi[0], lambda x: (P / P[0]) ** x)
            # chi, z and y hold the computed v = r^m chi, 0 < v <= 1, times r^-m, and that factor also multiplies the
            # rounding error of v', v'', v''', which depends on the processor. So both sides are compared times r^m.
            up = r**m
            eq("(I5a) z' = (m-1) z/r - U^2 chi", up * t.z1, lambda x: up * ((m - 1) * t.z / r - x * U**2 * t.chi))
            shift = r ** (1.0 - m)  # the factor in the formula; up / shift takes it off both sides again
            eq(
                "7 (iii) (r^(1-m) z)' = -r^(1-m) U^2 chi",
                up / shift * (shift * (t.z1 + (1 - m) * t.z / r)),
                lambda x: up / shift * (-x * shift * U**2 * t.chi),
            )
            eq(
                "7 (iii) Delta z",
                up * lap(r, t.z1, t.z2),
                lambda x: up * (((m - 1) ** 2 / r**2 + U**2) * t.z - 2 * x * U * b.U1 * t.chi),
                1e-5,
            )
            h, h1, h2 = t.h, t.h1, t.h2
            u = np.array([(t.y[0] - t.y[1]), (t.y[0] + t.y[1]), 2 * t.z, 0 * r]) / sqrt(2)
            eq("7 y and u are related by the rotation of Lemma 7", ROTATION @ u / size, t.y / size)
            eq(
                "7 u_1 = h e/sqrt 2, u_2 = (U' + PU) h/sqrt 2 = sqrt 2 U chi + u_1",
                u[0] / size,
                lambda x: x * h * e / sqrt(2) / size,
            )
            eq(
                "7 u_1 = h e/sqrt 2, u_2 = (U' + PU) h/sqrt 2 = sqrt 2 U chi + u_1",
                u[1] / size,
                lambda x: (x * b.U1 + P * U) * h / sqrt(2) / size,
            )
            eq(
                "7 u_1 = h e/sqrt 2, u_2 = (U' + PU) h/sqrt 2 = sqrt 2 U chi + u_1",
                u[1] / size,
                (sqrt(2) * U * t.chi + u[0]) / size,
            )
            points = np.array([0.05, 0.1])
            c, ct = whole.at(points), Test(whole.at(points), m)
            orders = [(ct.z, m - 1), (ct.y[0] + ct.y[1], n - m)] + (
                [(ct.y[0] - ct.y[1], n - m + 2), (c.U1 - c.P * c.U, n + 1)] if lam > 1 else []
            )
            orders += [(ct.z1, m - 2)] if m >= 2 else []
            for values, order in orders:
                less(
                    "7 orders at 0 of z, z', e, u_1, u_2",
                    abs(values[1] / values[0]),
                    lambda x: x * 1.1 * 2.0**order,
                    0.7,
                )
            less("7 |y_1| <= chi", t.y[0], lambda x: x * t.chi, 0.9, 1e-9 * size)
            eq("7 P'/P = -B/P - 1/r, (U'/P)' = U' + (e/P)'", b.P1 / P, lambda x: -x * B / P - 1 / r)
            e1 = b.U2 - b.P1 * U - P * b.U1
            eq(
                "7 P'/P = -B/P - 1/r, (U'/P)' = U' + (e/P)'",
                (b.U2 * P - b.U1 * b.P1) / P**2,
                lambda x: x * b.U1 + (e1 * P - e * b.P1) / P**2,
                1e-6,
            )
            eq("7 e'/P", e1 / P, lambda x: -(1 / r + P) * e / P + x * U * (B - lam / 2 * (1 - U**2)) / P, 1e-6)

            matrix = np.einsum("ij,jkr,lk->ilr", ROTATION, half(block(b, m), 4)[:4, :4], ROTATION)
            image = -(t.y2 + t.y1 / r) + np.einsum("ijr,jr->ir", matrix, t.y)
            eq("(I5b) entries 2, 3, 4 of L_m y vanish", up * image[1:], 0, 1e-5)
            printed = -(t.y2 + t.y1 / r) + np.einsum("ijr,jr->ir", printed_W(b, m), t.y)
            eq(
                "(I5b) entries 2, 3, 4 of L_m y vanish",
                lambda x: up * (-(t.y2 + x * t.y1 / r) + np.einsum("ijr,jr->ir", printed_W(b, m), t.y))[1:],
                0,
                1e-5,
            )
            eq("7 L_m y = -Delta y + W_m y", printed / size, image / size)
            weight = size**2
            flux = F * h * h1 + r * F1 * h * h1 + r * F * h1**2 + r * F * h * h2
            eq(
                "(I6) r y_1 (L_m y)_1",
                r * t.y[0] * image[0] / weight,
                lambda x: (r * F * (h1**2 + x * (m * m - 1) * h**2 / r**2) - flux) / weight,
                1e-4,
            )
            by_hand = -b.U1 * lap(r, h1, h2) - 2 * h1 * (b.U2 - P**2 * U)
            eq(
                "7 (L_m y)_1 by hand",
                image[0] / size,
                lambda x: (by_hand + x * (m * m - 1) * b.U1 * h / r**2) / size,
                1e-4,
            )
            eq(
                "7 -Delta U' + (P^2 + (lambda/2)(3U^2 - 1)) U'",
                -lap(r, b.U2, b.U3) + (P**2 + lam / 2 * (3 * U**2 - 1)) * b.U1,
                lambda x: -b.U1 / r**2 + 2 * x * P * U * (B + P / r),
                1e-5,
            )
            eq(
                "7 F' - 2U'(U'' - P^2 U) = -2PP' U^2",
                F1 - 2 * b.U1 * (b.U2 - P**2 * U),
                lambda x: -2 * x * P * b.P1 * U**2,
            )
            eq(
                "7 -Delta h - 2(P'/P) h' + (m^2 - 1) h/r^2 = 0",
                -lap(r, h1, h2) / size,
                lambda x: (2 * x * b.P1 / P * h1 - (m * m - 1) * h / r**2) / size,
                1e-6,
            )
            eq("7 chi' = -(B + P/r) h + P h'", t.chi1 / size, lambda x: (-x * (B + P / r) * h + P * h1) / size)

            # Lemma 11 (b): q_m[y] from the block of (5)
            def form(x: Vortex, tx: Test) -> float:
                y = np.concatenate([ROTATION.T @ tx.y, ROTATION.T @ tx.y1])
                return np.sum(x.w * x.r * np.einsum("ir,ijr,jr->r", y, half(block(x, m), 4), y))

            c, ends = whole.at(*gauss((0.5, 1, 1.7, 3, 4.5, 6, 8))), whole.at(np.array([0.5, 8.0]))
            ct, et = Test(c, m), Test(ends, m)
            Ly = -(ct.y2 + ct.y1 / c.r) + np.einsum("ijr,jr->ir", printed_W(c, m), ct.y)
            jump = np.sum(ends.r * np.sum(et.y * et.y1, axis=0) * [-1, 1])
            eq(
                "Lemma 11 (b) int_delta^R of the form = int y.L_m y + [r y.y']",
                form(c, ct),
                lambda x: np.sum(c.w * c.r * np.sum(ct.y * Ly, axis=0)) + x * jump,
                1e-6,
            )
            c = near(whole, 0.02, 12.0)
            ct = Test(c, m)
            q = form(c, ct)
            norm = np.sum(c.w * c.r * np.sum(ct.y**2, axis=0))
            Fc = c.U1**2 - c.P**2 * c.U**2
            formula = lambda x: np.sum(c.w * c.r * Fc * (ct.h1**2 + x * (m * m - 1) * ct.h**2 / c.r**2))  # noqa: E731
            if lam == 1 or m == 1:
                eq("Lemma 11 (b) q_m[y] = int F [h'^2 + (m^2-1) h^2/r^2] r dr", q / norm, 0, 2e-3)
            else:
                eq(
                    "Lemma 11 (b) q_m[y] = int F [h'^2 + (m^2-1) h^2/r^2] r dr",
                    q / norm,
                    lambda x: formula(x) / norm,
                    2e-3,
                    1.1,
                )
                less("Lemma 11 (b) q_m[y] < 0, L_m has a negative eigenvalue", q, 0)
                less(
                    "Lemma 11 (b) q_m[y] < 0, L_m has a negative eigenvalue", spectrum(whole, m)[0][0], q / norm + 1e-9
                )

        th = angles()
        plane_b = background(whole, th)
        D = covariant(plane_b.xi, plane_b.dxi, plane_b.C)
        t1, t2 = (D[0], 1j * whole.B[:, None]), (D[1], -whole.B[:, None])  # B e_2 and -B e_1
        rate = [whole.U2, whole.P1 * whole.U + whole.P * whole.U1, whole.B1]
        for alpha, target, sign in ((1, t1, 1), (1j, t2, 1)):
            u1, u2, u3 = [
                (whole.U1 - whole.P * whole.U, rate[0] - rate[1]),
                (whole.U1 + whole.P * whole.U, rate[0] + rate[1]),
                (2 * whole.B, 2 * rate[2]),
            ]
            xi = [
                (n + 1, alpha * u1[0] / sqrt(2), alpha * u1[1] / sqrt(2)),
                (n - 1, np.conj(alpha) * u2[0] / sqrt(2), np.conj(alpha) * u2[1] / sqrt(2)),
            ]
            z = plane(
                whole.r, th, xi, [(0, 1j * np.conj(alpha) * u3[0] / sqrt(2), 1j * np.conj(alpha) * u3[1] / sqrt(2))]
            )
            if alpha == 1:
                eq(
                    "Lemma 11 (a) J_1 y = sqrt 2 T_1, J_1(iy) a multiple of T_2",
                    z.xi,
                    lambda x: sqrt(2) * x * target[0],
                )
                eq("Lemma 11 (a) J_1 y = sqrt 2 T_1, J_1(iy) a multiple of T_2", z.c, sqrt(2) * target[1] + 0 * th)
            else:
                ratio = np.vdot(target[0], z.xi).real / np.vdot(target[0], target[0]).real
                eq("Lemma 11 (a) J_1 y = sqrt 2 T_1, J_1(iy) a multiple of T_2", z.xi, ratio * target[0])
                eq("Lemma 11 (a) J_1 y = sqrt 2 T_1, J_1(iy) a multiple of T_2", z.c, ratio * target[1] + 0 * th)
            rng = np.random.default_rng(7)
            y = random_field(rng, whole, th)
            size = sqrt(integral(whole, abs(y.xi) ** 2 + abs(y.c) ** 2))
            eq(
                "Lemma 11 (a) Q(T_j, .) = 0",
                integral(whole, form5(whole, pieces(whole, plane_b, z), pieces(whole, plane_b, y))) / size,
                0,
                1e-6,
            )


# ---- section 8 ---------------------------------------------------------------------------------------------


def self_dual() -> None:
    rng, th = np.random.default_rng(8), angles()
    for n in (1, 2, 3, 4):
        v = vortex(n, 1.0)
        b = background(v, th)
        D = covariant(b.xi, b.dxi, b.C)
        plus = D[0] + 1j * D[1]
        eq("Lemma 12 D_+ psi = 0, curl A = (1 - U^2)/2", plus, 0)
        eq("Lemma 12 D_+ psi = 0, curl A = (1 - U^2)/2", b.curl, lambda x: x * (1 - abs(b.xi) ** 2) / 2)
        other = vortex(n, 4.0)
        bo = background(other, th)
        Do = covariant(bo.xi, bo.dxi, bo.C)
        eq(
            "Lemma 12 D_+ psi = e^(i(n+1) theta)(U' - PU)",
            Do[0] + 1j * Do[1],
            lambda x: np.outer(other.U1 - x * other.P * other.U, np.exp(1j * (n + 1) * th)),
        )

        def squares(q: Plane, x: float = 1.0) -> tuple[float, float]:
            d = covariant(q.xi, q.dxi, q.C)
            whole = integral(v, abs(d[0] + 1j * d[1]) ** 2)
            return whole - integral(v, abs(d[0]) ** 2 + abs(d[1]) ** 2 - x * q.curl * abs(q.xi) ** 2), energy(v, q) - (
                whole + integral(v, (q.curl - x * (1 - abs(q.xi) ** 2) / 2) ** 2)
            ) / 2

        for _ in range(3):
            z = random_field(rng, v, th)
            z = z.times(1 / sqrt(integral(v, abs(z.xi) ** 2 + abs(z.c) ** 2)))
            at = lambda t, i, x: squares(b + z.times(t), x)[i]  # noqa: E731
            eq(
                "Lemma 12 int |D_+ psi|^2 = int |D_A psi|^2 - curl A |psi|^2 + const",
                at(1.0, 0, 1),
                lambda x: at(0, 0, 1) + at(1, 0, 1) - at(1, 0, x),
            )
            eq(
                "Lemma 12 E = const + (1/2) int squares",
                at(1.0, 1, 1),
                lambda x: at(0, 1, 1) + at(1, 1, 1) - at(1, 1, x),
            )
            Dz, inner = covariant(z.xi, z.dxi, b.C), np.conj(b.xi) * z.xi
            eq(
                "(15) Q as a sum of three squares",
                Q5(v, b, z),
                lambda x: integral(
                    v,
                    abs(Dz[0] + 1j * Dz[1] - 1j * x * z.c * b.xi) ** 2
                    + (z.curl + inner.real) ** 2
                    + (z.div - inner.imag) ** 2,
                ),
            )
        zero = 0
        p = v.at(v.r[(v.r > 0.1) & (v.r < 12)], v.w[(v.r > 0.1) & (v.r < 12)])
        bp = background(p, th)
        for m in range(0, 2 * n + 2):
            values = spectrum(v, m)[0]
            holds("Lemma 12 L >= 0 at lambda = 1", values[0] > -1e-7)
            zero += int(np.sum(values < 1e-6)) * (2 if m else 1)
            if m > n:
                less("Lemma 12 inf sigma(L_m) > 0 for m > n", 0.1, values[0])
        eq("Lemma 12 dim ker L = 2n", zero, lambda x: 2 * n + (x != 1))
        for j in range(1, n + 1):
            t, w = Test(p, j), complex(rng.normal(), rng.normal())
            h, dh = modes(p.r, th, [(-j, w * t.chi, w * t.chi1)])
            c = -1j * (dh[0] + 1j * dh[1])
            eq(
                "Lemma 12 c = i w z_j e^(i(1-j) theta)",
                c,
                lambda x: 1j * x * w * np.outer(t.z, np.exp(1j * (1 - j) * th)),
            )
            z = plane(
                p.r,
                th,
                [(n - j, w * p.U * t.chi, w * (p.U1 * t.chi + p.U * t.chi1))],
                [(1 - j, 1j * w * t.z, 1j * w * t.z1)],
            )
            eq("Lemma 12 xi = psi h", z.xi, bp.xi * h)
            big = np.max(np.abs(z.xi)) + np.max(np.abs(z.c))
            eq(
                "(16) (d_1 + i d_2) h = ic, (d_1 - i d_2) c = div C + i curl C = -i U^2 h",
                (z.dc[0] - 1j * z.dc[1]) / big,
                (z.div + 1j * z.curl) / big,
            )
            eq(
                "(16) (d_1 + i d_2) h = ic, (d_1 - i d_2) c = div C + i curl C = -i U^2 h",
                (z.dc[0] - 1j * z.dc[1]) / big,
                lambda x: -1j * x * p.U[:, None] ** 2 * h / big,
                1e-6,
            )
            Dz, inner = covariant(z.xi, z.dxi, bp.C), np.conj(bp.xi) * z.xi
            for square in (Dz[0] + 1j * Dz[1] - 1j * z.c * bp.xi, z.curl + inner.real, z.div - inner.imag):
                eq("Lemma 12 the three squares of (15) vanish on the 2n fields", square / big, 0, 1e-6)
            u = [ROTATION.T @ t.y, ROTATION.T @ t.y1]
            factor = np.conj(w) / sqrt(2)
            again = plane(
                p.r,
                th,
                [
                    (n + j, factor * u[0][0], factor * u[1][0]),
                    (n - j, np.conj(factor * u[0][1]), np.conj(factor * u[1][1])),
                ],
                [
                    (1 + j, 1j * factor * u[0][3], 0 * p.r),
                    (1 - j, 1j * np.conj(factor * u[0][2]), 1j * np.conj(factor * u[1][2])),
                ],
            )
            eq(
                "Lemma 12 the field is J_j y times conj(w)/sqrt 2",
                np.append(again.xi, again.c) / big,
                lambda x: x * np.append(z.xi, z.c) / big,
            )
        for k in range(-2, 3):
            f, f1, _ = bump(rng, p.r)
            _, dh = modes(p.r, th, [(k, f, f1)])
            eq(
                "Lemma 12 mode k of c is -i(h_k' - k h_k/r)",
                -1j * (dh[0] + 1j * dh[1]),
                lambda x: -1j * np.outer(f1 - x * k * f / p.r, np.exp(1j * (k + 1) * th)),
            )


# ---- section 9 ---------------------------------------------------------------------------------------------


def index(v: Vortex, top: int, which: str = "Q") -> tuple[int, int]:
    """Real numbers of negative and of zero eigenvalues in the modes 0 to top"""
    negative = zero = 0
    for m in range(top + 1):
        values, copies = spectrum(v, m, which)[0], 2 if m else 1
        negative += copies * int(np.sum(values < -1e-6))
        zero += copies * int(np.sum(np.abs(values) <= 1e-6))
    return negative, zero


@lru_cache(None)
def lowest(lam: float) -> float:
    """Lowest eigenvalue of mode 4 of the 3-vortex"""
    return spectrum(Vortex(3, lam, FINE, relax(3, lam, FINE, *vortex(3, 80.0).nodal), *mesh(FINE)[:2]), 4)[0][0]


def theorems() -> None:
    rng, th = np.random.default_rng(9), angles()
    for n, lam in ((3, 900.0), (4, 900.0)):
        less(
            "Theorem 1 (a) ind L >= 2n for lambda >= 900", 2 * n - 1, lambda x: index(vortex(n, lam), n + 1)[0] * x, 0.5
        )
    for n in (3, 4):
        eq(
            "Theorem 1 (c) near lambda = 1: index 2(n-1), kernel of dimension 2",
            index(vortex(n, 1.02), n + 3),
            lambda x: [2 * (n - 1) + (x != 1), 2],
        )

    v = vortex(3, 900.0)
    for m in (2, 3, 4):
        less(
            "Lemma 5 the index of D^2 E is that of Q",
            abs(np.sum(spectrum(v, m, "D2E")[0] < -1e-3) - np.sum(spectrum(v, m)[0] < -1e-3)),
            0.5,
        )
        value_, vector = spectrum(v, m)[0][0], spectrum(v, m)[1][:, 0].reshape(4, -1)
        m0, m1 = mesh(v.cells)[2:4]
        z = np.concatenate([vector @ m0.T, vector @ m1.T])
        gauge = np.sum(v.w * v.r * np.einsum("ir,ijr,jr->r", z, half(block(v, m, "gauge"), 4), z))
        less("Lemma 5 Theta* z = 0 for eigenvalues <= 0", gauge, 1e-6 * abs(value_))

    # Theorem 1 (b): the lowest eigenvalue of mode n + 1 changes sign, and there the kernel is larger
    lo, hi = 40.0, 120.0
    holds("Theorem 1 (b) degenerate at some lambda in (1, 900), mode n + 1", lowest(lo) > 0 > lowest(hi))
    for _ in range(12):
        new = hi - lowest(hi) * (hi - lo) / (lowest(hi) - lowest(lo))  # secant method
        lo, hi = hi, new
        if abs(lowest(hi)) < 1e-7:
            break
    less("Theorem 1 (b) degenerate at some lambda in (1, 900), mode n + 1", abs(lowest(hi)), 1e-6)
    less("Theorem 1 (b) degenerate at some lambda in (1, 900), mode n + 1", abs(hi - 450.5), 449.5)

    for lam in (1.3, 4.0):
        v, v0 = vortex(3, lam * 1.05), vortex(3, lam)
        b, b0 = background(v, th), background(v0, th)
        u, a = v.U - v0.U, v.a - v0.a
        D, D0 = covariant(b.xi, b.dxi, b.C), covariant(b0.xi, b0.dxi, b0.C)
        frame = [
            np.cos(th) * (D[0] - D0[0]) + np.sin(th) * (D[1] - D0[1]),
            np.cos(th) * (D[1] - D0[1]) - np.sin(th) * (D[0] - D0[0]),
        ]
        e = np.exp(3j * th)
        eq("Lemma 13 change of D_A psi", frame[0], np.outer(v.U1 - v0.U1, e))
        eq("Lemma 13 change of D_A psi", frame[1], lambda x: 1j * np.outer(v.P * u - x * a * v0.U, e))
        z = random_field(rng, v, th)
        change = [x - y for x, y in zip(covariant(z.xi, z.dxi, b.C), covariant(z.xi, z.dxi, b0.C))]
        eq(
            "Lemma 13 change of D_A xi is -ia xi e_theta",
            np.array(change),
            lambda x: np.array([1j * x * a[:, None] * z.xi * np.sin(th), -1j * a[:, None] * z.xi * np.cos(th)]),
        )
        for m in (2, 3, 4):
            steps = [abs(spectrum(vortex(3, lam * (1 + t)), m)[0][0] - spectrum(v0, m)[0][0]) for t in (0.05, 0.01)]
            less("Lemma 13 lowest eigenvalues are continuous", steps[1], lambda x: x * 0.4 * steps[0], 0.1)

    # Theorem 2, the steps for one vortex: n = 6, lambda = M n^2
    n = 6
    for M in (4.0, 25.0):
        lam = M * n * n
        v, eps, unit = vortex(n, lam), 1 / (2 * sqrt(lam)), sqrt(lam / 2)
        eq("Theorem 2 eps n = 1/(2 sqrt M)", eps * n, lambda x: x / (2 * sqrt(M)))
        for theta, outer in ((0.3, 0.5), (0.6, 0.7)):
            c = sqrt((1 - 1 / (2 * sqrt(M))) ** 2 - outer**2)
            rho = np.linspace(0.3, outer * n, 40)
            p, s = v.at(rho / unit), rho**2
            less(
                "Theorem 2 step 1: (n - nV)^2 - s >= c^2 n^2",
                c * c * n * n,
                lambda x: x * (n - p.nV) ** 2 - s,
                0.8,
                1e-9,
            )
            power = c * n
            g = (rho / (outer * n)) ** power
            eq(
                "Theorem 2 step 1: Delta g = c^2 n^2 g/s",
                (power * (power - 1) + power) * (rho / (outer * n)) ** (power - 2) / (outer * n) ** 2,
                lambda x: x * c * c * n * n * g / s,
            )
            less("Theorem 2 step 1: U <= g", p.U, lambda x: x * g, 0.1)
            kappa = (theta / outer) ** power
            points, w = gauss(tuple(np.linspace(0, theta * n, 7)))
            c0 = v.at(points / unit, w / unit)
            less("Theorem 2 step 1: U <= kappa_n in the smaller disk", c0.U, lambda x: x * kappa, 0.1)
            less(
                "Theorem 2 |A| = nV/rho <= eps rho <= 1/(2 sqrt M)",
                c0.nV / points,
                lambda x: x * eps * points,
                0.5,
                1e-10,
            )
            less("Theorem 2 |A| = nV/rho <= eps rho <= 1/(2 sqrt M)", eps * points, 1 / (2 * sqrt(M)))
            b = background(c0, th)
            for k in (0, 1, 4, 9):
                cut, cut1 = (
                    (1 - (points / (theta * n)) ** 2) ** 2,
                    -4 * points / (theta * n) ** 2 * (1 - (points / (theta * n)) ** 2),
                )
                f = points**k * cut
                f1 = (k * points ** max(k - 1, 0) * (k > 0) * cut + points**k * cut1) * unit
                z = plane(c0.r, th, [(k, f, f1)], [])
                full = Q5(c0, b, z)
                gradient = integral(c0, abs(z.dxi[0]) ** 2 + abs(z.dxi[1]) ** 2)
                mass = integral(c0, abs(z.xi) ** 2) * lam / 2
                D = covariant(z.xi, z.dxi, b.C)
                zeroth = full - integral(c0, abs(D[0]) ** 2 + abs(D[1]) ** 2)
                less(
                    "Theorem 2 step 2: zeroth-order terms",
                    zeroth,
                    lambda x: lam / 2 * integral(c0, (3 * c0.U[:, None] ** 2 - x) * abs(z.xi) ** 2),
                    1.5,
                )
                for eta in (0.1, 0.5, 2.0):
                    less(
                        "(17)",
                        full,
                        lambda x: (1 + eta) * gradient - x * (1 - 3 * kappa**2 - (1 + 1 / eta) / (4 * M)) * mass,
                        9 if k else 60,
                    )
            R, width = theta * n, sqrt(theta * n)
            if width < R:
                points, w = gauss(tuple(np.linspace(R - width, R, 5)))
                c0 = v.at(points / unit, w / unit)
                f, f1 = (
                    np.sin(pi * (points - R + width) / width),
                    pi / width * np.cos(pi * (points - R + width) / width),
                )
                size = np.sum(w * points * f**2)
                less(
                    "Theorem 2 (b) int f_rho^2 rho",
                    np.sum(w * points * f1**2),
                    lambda x: x * pi**2 / width**2 * R / (R - width) * size,
                    0.2,
                )
                for l in (1, 3, 5):  # noqa: E741
                    matrix = block(c0, n + l)
                    q = np.sum(w / unit * c0.r * (matrix[1, 1] * f**2 + matrix[9, 9] * (f1 * unit) ** 2))
                    s = points**2
                    eq("Theorem 2 (b) m - rP = l + nV", (n + l) - c0.r * c0.P, lambda x: l + x * c0.nV)
                    for eta in (0.1, 1.0):
                        less(
                            "Theorem 2 (b) (l + nV)^2 <= (1 + eta) l^2 + (1 + 1/eta) eps^2 s^2",
                            (l + c0.nV) ** 2,
                            lambda x: x * ((1 + eta) * l * l + (1 + 1 / eta) * eps**2 * s**2),
                            0.9,
                            1e-9,
                        )
                        less(
                            "Theorem 2 (b) bound of q_m[u]",
                            q,
                            lambda x: np.sum(
                                w
                                * points
                                * (
                                    f1**2
                                    + (1 + eta) * l * l * f**2 / s
                                    - x * (1 - 3 * kappa**2 - (1 + 1 / eta) / (4 * M)) * f**2
                                )
                            ),
                            9,
                        )
    for t in np.linspace(sqrt(2), 30, 60):
        count = sum(1 for i in range(1, 31) for j in range(1, 31) if i * i + j * j < t * t)
        less(
            "Theorem 2 (a) number of p, q >= 1 with p^2 + q^2 < t^2",
            lambda x: x * pi * (t - sqrt(2)) ** 2 / 4,
            count,
            1.2,
            1e-9,
        )


SECTIONS = (setting, profile, radial, large_coupling, low_modes, self_dual, theorems)


def run(wrong: bool) -> tuple[Counter, Counter]:
    """All sections; returns the numbers of cases and of failures by statement."""
    global wrong_run
    wrong_run = wrong
    tests.clear()
    failures.clear()
    for section in SECTIONS:
        section()
    return Counter(tests), Counter(failures)


def main() -> int:
    count, failed = run(wrong=False)
    changed = run(wrong=True)[1]
    missed = sorted(name for name in controlled if not changed[name])
    for name in count:
        print(
            f"{count[name]:6d} {'c' if name in controlled else ' '} {name}"
            + (f"   FAILED {failed[name]}" if failed[name] else "")
            + ("   CHANGED FORMULA NOT NOTICED" if name in missed else "")
        )
    print(f"{len(count)} statements, {sum(count.values())} cases, {sum(failed.values())} failures")
    print(
        f"{len(controlled)} statements (marked c) were run again with a changed coefficient, {len(missed)} of them not noticed"
    )
    return 1 if failed or missed else 0


if __name__ == "__main__":
    raise SystemExit(main())
