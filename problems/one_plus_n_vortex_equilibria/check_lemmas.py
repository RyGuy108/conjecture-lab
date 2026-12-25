"""Test the statements and displayed formulas of PROOF.md on small cases, in floating point. Not a proof.

    python3 check_lemmas.py

Prints one line per statement with the number of cases. Every statement marked c is run a second time with one coefficient
of the printed formula changed, and this must fail. The exit code is 1 if a statement fails or a changed formula passes.

One side of every comparison comes from the definitions: the potentials are evaluated from the points, their
derivatives are numerical derivatives of the potentials, and critical points and relative equilibria are found by
Newton's method on these derivatives (or on the equations of motion) from random starts, never from the
eigenvalue problem of section 3. The matrix T(a) is a definition, (1.1). The other side is the printed formula. It is a
function of x: x = 1 is the formula as printed, any other x is the deliberate error of the second run.
"""

from __future__ import annotations

import os
from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import comb, factorial, log, pi, sqrt

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # small matrices: more threads only cost time

import numpy as np  # noqa: E402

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


# ---- definitions (section 1) -------------------------------------------------------------------------------
# The potentials act on the last axis and are analytic in theta, so that a complex step gives exact derivatives.


def pairs(n: int) -> tuple[np.ndarray, np.ndarray]:
    return np.triu_indices(n, 1)


def log_gas(theta):
    """L = - sum log|z_i - z_j|"""
    i, j = pairs(theta.shape[-1])
    x, y = np.cos(theta), np.sin(theta)
    return -np.sum(0.5 * np.log((x[..., i] - x[..., j]) ** 2 + (y[..., i] - y[..., j]) ** 2), axis=-1)


def V(theta):
    i, j = pairs(theta.shape[-1])
    t = theta[..., i] - theta[..., j]
    return -np.sum(np.cos(t) + 0.5 * np.log(2 - 2 * np.cos(t)), axis=-1)


def half_square(theta):
    """|S|^2 / 2"""
    return (np.cos(theta).sum(-1) ** 2 + np.sin(theta).sum(-1) ** 2) / 2


def V_kappa(theta, kappa):
    return log_gas(theta) - kappa * half_square(theta)


def E(theta, a):
    return log_gas(theta) - a * np.cos(theta).sum(-1)


def grad(f, x: np.ndarray) -> np.ndarray:
    return np.imag(f(x[..., None, :] + 1e-30j * np.eye(x.shape[-1]))) / 1e-30


def jacobian(g, x: np.ndarray, h: float = 1e-3) -> np.ndarray:
    """Derivative of the vector function g at x, by the 5-point rule; column j is the derivative in x_j."""
    e = h * np.eye(len(x))
    return ((8 * (g(x + e) - g(x - e)) - (g(x + 2 * e) - g(x - 2 * e))) / (12 * h)).T


def hess(f, x: np.ndarray) -> np.ndarray:
    m = jacobian(lambda y: grad(f, y), x)
    return (m + m.T) / 2


def slope(f, a: float, h: float) -> float:
    return (8 * (f(a + h) - f(a - h)) - (f(a + 2 * h) - f(a - 2 * h))) / (12 * h)


def T(n: int, a: float) -> np.ndarray:
    """(1.1)"""
    m = np.zeros((n + 1, n + 1))
    for k in range(n + 1):
        m[k, k] = -k * (n - k)
        if k > 0:
            m[k, k - 1] = -a * (n - k + 1)
        if k < n:
            m[k, k + 1] = -a * (k + 1)
    return m


def random_points(rng: np.random.Generator, n: int, gap: float = 0.2) -> np.ndarray:
    while True:
        theta = np.sort(rng.random(n) * 2 * pi)
        if np.min(gaps(theta)) > gap:
            return theta


def gaps(theta: np.ndarray) -> np.ndarray:
    theta = np.sort(np.mod(theta, 2 * pi))
    return np.diff(np.append(theta, theta[0] + 2 * pi))


def same(g: np.ndarray, h: np.ndarray) -> bool:
    """The cyclic sequences of gaps agree: the configurations are in one class."""
    return any(np.max(np.abs(np.roll(g, k) - h)) < 1e-6 for k in range(len(g)))


def newton(theta: np.ndarray, a: float | None = None, kappa: float = 0.0) -> np.ndarray:
    """Newton's method on grad E_a, or on grad V_kappa if a is None, for each row of theta; the rows that converge.

    Only the gradient, a derivative of the potential, decides what is accepted. The matrix of the iteration is a
    closed formula for speed; an error in it could lose solutions but not add any."""
    theta = np.atleast_2d(theta).astype(float)
    n = theta.shape[1]

    def f(u):
        return V_kappa(u, kappa) if a is None else E(u, a)

    out = []
    for _ in range(120):
        g = grad(f, theta)
        done = np.max(np.abs(g), axis=1) < 1e-11
        out.extend(theta[done])
        theta, g = theta[~done], g[~done]
        if not len(theta):
            break
        t = theta[:, :, None] - theta[:, None, :]
        m = -0.25 / np.sin(t / 2 + 9 * np.eye(n)) ** 2 * (1 - np.eye(n))
        diagonal = -m.sum(2)
        if a is None:
            m = m - kappa * np.cos(t) + 1  # the 1 acts on the rotation (1,...,1) only
            diagonal = diagonal + kappa * np.cos(t).sum(2)
        else:
            diagonal = diagonal + a * np.cos(theta)
        m[:, range(n), range(n)] += diagonal
        step = np.linalg.solve(m, g[:, :, None])[:, :, 0]
        nearest = np.min([gaps(u) for u in theta], axis=1)
        theta = theta - step * np.minimum(1.0, 0.3 * nearest / np.max(np.abs(step), axis=1))[:, None]
    return np.array(out)


def follow(theta: np.ndarray, a: float) -> np.ndarray:
    """The critical point of E_a next to theta."""
    return newton(theta, a)[0]


@lru_cache(None)
def critical_E(n: int, a: float, starts: int = 150) -> tuple[np.ndarray, ...]:
    """All critical configurations of E_a met by Newton's method from random starts, lowest value first."""
    rng, found = np.random.default_rng(n), []
    for theta in newton(np.array([random_points(rng, n, 0.05) for _ in range(starts)]), a):
        p = coefficients(theta)
        if not any(np.max(np.abs(p - coefficients(t))) < 1e-6 for t in found):
            found.append(np.sort(np.angle(np.exp(1j * theta))))
    return tuple(sorted(found, key=lambda t: E(t, a)))


@lru_cache(None)
def critical_V(n: int, kappa: float, starts: int = 150) -> tuple[np.ndarray, ...]:
    """The classes of critical points of V_kappa met from random starts, largest |S| first, rotated to S >= 0."""
    rng, found = np.random.default_rng(100 + n), []
    for theta in newton(np.array([random_points(rng, n, 0.05) for _ in range(starts)]), None, kappa):
        if not any(same(gaps(theta), gaps(t)) for t in found):
            s = np.exp(1j * theta).sum()
            found.append(np.angle(np.exp(1j * theta) * (np.conj(s) / abs(s) if abs(s) > 1e-8 else 1)))
    return tuple(sorted(found, key=lambda t: -half_square(t)))


def total(theta: np.ndarray) -> complex:
    return np.exp(1j * theta).sum()


def coefficients(theta: np.ndarray) -> np.ndarray:
    """p_0, ..., p_N of P = prod (z - z_j)"""
    return np.poly(np.exp(1j * theta))[::-1]


def der(p: np.ndarray) -> np.ndarray:
    return p[1:] * np.arange(1, len(p))


def at(p: np.ndarray, z):
    return np.polyval(p[::-1], z)


def R(q: np.ndarray, n: int, a: float) -> np.ndarray:
    """Coefficients (n + 2 of them) of R_a(Q) = z^2 Q'' + (a z^2 - (N-1) z - a) Q'"""
    out = np.zeros(n + 2, complex)
    for k, c in enumerate(q):
        out[k] += k * (k - 1) * c - (n - 1) * k * c
        out[k + 1] += a * k * c
        if k:
            out[k - 1] -= a * k * c
    return out


def lift(n: int, s: int) -> np.ndarray:
    """Coordinates p_0..p_r of the sector p_{N-k} = s p_k -> all of p."""
    kernel = [[1.0 if i in (k, n - k) else 0.0 for i in range(n + 1)] for k in range(n // 2 + 1)]
    m = np.array(kernel).T
    for i in range(n + 1):
        if n - i < i:
            m[i] *= s
    return m[:, : n // 2] if n % 2 == 0 and s == -1 else m


def folded(n: int, s: int, a: float) -> np.ndarray:
    up = lift(n, s)
    return (T(n, a) @ up)[: up.shape[1]]


def levels(n: int, s: int, a: float) -> list[tuple[float, np.ndarray]]:
    """Eigenvalues of T(a) in the sector, largest first, with p normalised by p_N = 1."""
    m = folded(n, s, a)
    values, vectors = np.linalg.eig(m)
    out = []
    for i in np.argsort(-values.real):
        p = lift(n, s) @ vectors[:, i].real
        out.append((float(values[i].real), p / p[-1]))
    return out


def top(n: int, s: int, a: float) -> float:
    return float(np.max(np.linalg.eigvals(folded(n, s, a)).real))


@lru_cache(None)
def crossings(n: int, s: int, kappa: float) -> tuple[float, ...]:
    """All a on a grid of (0, kappa N + 1) refined by bisection, where c(a) - a^2/kappa changes sign."""

    def f(a: float) -> float:
        return a * a - kappa * top(n, s, a)

    grid = np.concatenate([np.geomspace(1e-3, 0.3, 40), np.linspace(0.31, kappa * n + 1, 150)])
    signs = [f(a) < 0 for a in grid]
    out = []
    for i in range(len(grid) - 1):
        if signs[i] != signs[i + 1]:
            lo, hi = grid[i], grid[i + 1]
            for _ in range(60):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if (f(mid) < 0) == signs[i] else (lo, mid)
            out.append((lo + hi) / 2)
    return tuple(out)


def fields(n: int) -> tuple[float, ...]:
    return (0.25 * n, 0.6 * n, 1.5 * n)


def kappas(n: int) -> tuple[float, ...]:
    return ((n - 1) / n + 0.02, 1.0, 2.5)


# ---- section 2 ---------------------------------------------------------------------------------------------


def potential() -> None:
    rng = np.random.default_rng(1)
    for n in range(3, 8):
        for _ in range(5):
            theta, a, kappa = random_points(rng, n), 3 * rng.random() + 0.1, 2 * rng.random() + 0.7
            z, S = np.exp(1j * theta), total(theta)
            t = theta[:, None] - theta[None, :]
            off = ~np.eye(n, dtype=bool)
            i, j = pairs(n)
            eq(
                "1 (1/2) log(2 - 2 cos t) = log|1 - e^it|",
                np.log(np.abs(1 - np.exp(1j * t[i, j]))),
                lambda x: 0.5 * x * np.log(2 - 2 * np.cos(t[i, j])),
            )
            eq("1 2 sum cos t_ij = |S|^2 - N", 2 * np.cos(t[i, j]).sum(), lambda x: abs(S) ** 2 - x * n)
            eq("(1.2) V = V_1 + N/2", V(theta), lambda x: V_kappa(theta, 1.0) + x * n / 2)
            other = random_points(rng, n)
            action = [
                -2 * a * np.cos(u).sum() - np.log(np.prod(np.sin((u[i] - u[j]) / 2) ** 2)) for u in (theta, other)
            ]
            eq(
                "1 2 E_a = matrix model action + const",
                action[0] - action[1],
                lambda x: 2 * x * (E(theta, a) - E(other, a)),
            )
            eq("2 |z_i - z_j| = 2 |sin(t/2)|", np.abs(z[i] - z[j]), lambda x: 2 * x * np.abs(np.sin(t[i, j] / 2)))
            cot = np.where(off, 1 / np.tan(np.where(off, t, 1) / 2), 0).sum(1)
            eq("(2.1) dL/dtheta", grad(log_gas, theta), lambda x: -x * cot / 2)
            eq("2 d(|S|^2/2) = -sum sin t = -Im(z conj S)", grad(half_square, theta), lambda x: -x * np.sin(t).sum(1))
            eq(
                "2 d(|S|^2/2) = -sum sin t = -Im(z conj S)",
                grad(half_square, theta),
                lambda x: -x * np.imag(z * np.conj(S)),
            )
            eq(
                "(2.2) dV_kappa/dtheta",
                grad(lambda u: V_kappa(u, kappa), theta),
                lambda x: -cot / 2 + x * kappa * np.imag(z * np.conj(S)),
            )
            eq("(2.2) dE_a/dtheta", grad(lambda u: E(u, a), theta), lambda x: -cot / 2 + x * a * np.sin(theta))
            turned = theta - np.angle(S)
            eq(
                "2 for S > 0: grad V_kappa = grad E_a, a = kappa S",
                grad(lambda u: V_kappa(u, kappa), turned),
                lambda x: grad(lambda u: E(u, x * kappa * abs(S)), turned),
            )
    for n in range(3, 7):
        for kappa in kappas(n):
            for theta in critical_V(n, kappa):
                if abs(total(theta)) > 1e-6:
                    others = [coefficients(t) for t in critical_E(n, kappa * abs(total(theta)))]
                    holds(
                        "(2.3) critical for V_kappa = critical for E_a with a = kappa S",
                        min(np.max(np.abs(coefficients(theta) - p)) for p in others) < 1e-6,
                    )


# ---- section 3 ---------------------------------------------------------------------------------------------


def polynomial_equation() -> None:
    rng = np.random.default_rng(2)
    for n in range(3, 8):
        for _ in range(4):
            theta, a = random_points(rng, n), 3 * rng.random()
            z, p = np.exp(1j * theta), coefficients(theta)
            dE = grad(lambda u: E(u, a), theta)
            d1, d2 = at(der(p), z), at(der(der(p)), z)
            eq("Lemma 1 (3.1)", at(R(p, n, a), z), lambda x: 2j * x * z * d1 * dE)
            t = theta[:, None] - theta[None, :] + np.eye(n)
            inverse = np.where(np.eye(n) > 0, 0, 1 / (z[:, None] - z[None, :] + np.eye(n)))
            cot = np.where(np.eye(n) > 0, 0, 1 / np.tan(t / 2))
            eq("Lemma 1 P''/P' = 2 sum 1/(z_i - z_j)", d2 / d1, lambda x: 2 * x * inverse.sum(1))
            off = np.eye(n) == 0
            eq(
                "Lemma 1 z_i/(z_i - z_j) = 1/2 - (i/2) cot(t/2)",
                (z[:, None] * inverse)[off],
                lambda x: (0.5 - 0.5j * x * cot)[off],
            )
            eq(
                "Lemma 1 z_i/(z_i - z_j) = e^(it/2)/(2i sin(t/2))",
                (z[:, None] * inverse)[off],
                lambda x: (np.exp(0.5j * t) / (2j * x * np.sin(t / 2)))[off],
            )
            eq("Lemma 1 z P''/P' = (N-1) - i sum cot", z * d2 / d1, lambda x: x * (n - 1) - 1j * cot.sum(1))
            eq("Lemma 1 a z - a/z = 2ia sin theta", a * z - a / z, lambda x: 2j * x * a * np.sin(theta))
            eq(
                "Lemma 1 last display",
                at(R(p, n, a), z),
                lambda x: z * d1 * (-1j * cot.sum(1) + 2j * x * a * np.sin(theta)),
            )
            q = np.append(rng.normal(size=n) + 1j * rng.normal(size=n), 1)
            shifted = R(q, n, a) - a * n * np.append(0, q)
            eq("Lemma 2 coefficient of z^(N+1) in R_a(P) is aN", R(q, n, a)[-1], lambda x: x * a * n)
            pad = np.concatenate([[0], q, [0]])
            k = np.arange(n + 1)
            eq(
                "Lemma 2 coefficients of R_a(P) - aNzP",
                shifted[:-1],
                lambda x: -k * (n - k) * q - a * (n - k + 1) * pad[k] - x * a * (k + 1) * pad[k + 2],
            )
            eq("Lemma 2 coefficients of R_a(P) - aNzP", shifted[:-1], T(n, a) @ q)
            eq("Lemma 2 coefficients of R_a(P) - aNzP", shifted[-1], 0)
            c = np.vdot(p, T(n, a) @ p) / np.vdot(p, p)
            holds(
                "Lemma 2 not critical: no c", np.max(np.abs(T(n, a) @ p - c * p)) > 1e-4 and np.max(np.abs(dE)) > 1e-4
            )
        ngon = coefficients(2 * pi * np.arange(n) / n + 0.3)
        eq("3 case a = 0: the N-gon has c = 0 and S = 0", np.append(R(ngon, n, 0.0), ngon[1:-1]), 0)
        values = np.linalg.eigvals(T(n, 0.0)).real
        eq(
            "3 case a = 0: eigenvalues -k(N-k)",
            np.sort(values),
            lambda x: np.sort([-x * k * (n - k) for k in range(n + 1)]),
        )
        for a in fields(n):
            root = np.array([sqrt(comb(n, k)) for k in range(n + 1)])
            J = T(n, a) * root[None, :] / root[:, None]
            k = np.arange(n)
            for side in (np.diag(J, 1), np.diag(J, -1)):
                eq("3 off-diagonal entries of J(a)", side, lambda x: -x * a * np.sqrt((k + 1) * (n - k)))
                eq("3 off-diagonal entries of J(a)", side, lambda x: -x * a * (k + 1) * root[1:] / root[:-1])
                eq("3 off-diagonal entries of J(a)", side, lambda x: -x * a * (n - k) * root[:-1] / root[1:])
            c = np.linalg.eigvals(T(n, a))
            holds(
                "3 spectrum of T(a) real and simple",
                np.max(np.abs(c.imag)) < 1e-9 and np.min(np.diff(np.sort(c.real))) > 1e-6,
            )
            eq("3 T(a) commutes with the reversal", T(n, a)[::-1, ::-1], T(n, a))
            for value_, p in zip(*(lambda w, v: (w.real, v.T.real))(*np.linalg.eig(T(n, a)))):
                p = p / np.max(np.abs(p))
                ends = min(np.max(np.abs(p[::-1] - s * p)) for s in (1, -1))
                holds("3 every eigenvector is in one sector, p_N != 0", ends < 1e-7 and abs(p[-1]) > 1e-9)
            for theta in critical_E(n, a):
                p = coefficients(theta)
                c = at(R(p, n, a), 0) / p[0]
                eq(
                    "Lemma 2 (3.2) at critical points of E_a",
                    R(p, n, a),
                    lambda x: x * a * n * np.append(0, p) + np.append(c * p, 0),
                )
                eq("Lemma 2 (3.2) at critical points of E_a", T(n, a) @ p, lambda x: x * c * p)
                eq("3 p real, points symmetric, c real", np.append(p.imag, np.imag(c)), 0)
                eq("(3.3) sum z_j = c/a", total(theta), lambda x: x * c / a)
                eq("(3.3) sum z_j = c/a", total(theta), lambda x: -x * p[n - 1])
            for s in (1, -1):
                theta = np.angle(np.roots(levels(n, s, a)[0][1][::-1]))
                eq("Lemma 2 converse: the zeros are critical for E_a", grad(lambda u: E(u, a), theta), 0, 1e-6)


# ---- section 4 ---------------------------------------------------------------------------------------------


def zeros_inside(u) -> int:
    t = np.linspace(0, pi, 6001)[1:-1]
    signs = np.sign(u(t))
    return int(np.sum(signs[1:] != signs[:-1]))


def oscillation() -> None:
    t = np.linspace(0.05, 6.2, 23)
    for n in range(3, 10):
        k = np.arange(n + 1)
        reversal = np.eye(n + 1)[::-1]
        for s in (1, -1):
            forced = {(0, 1): [], (0, -1): [1, -1], (1, 1): [-1], (1, -1): [1]}[n % 2, s]
            size = n // 2 + (1 if s == 1 else 0) if n % 2 == 0 else (n + 1) // 2
            eq("4 D(s)", np.sum(np.abs(np.linalg.eigvalsh(reversal) - s) < 1e-9), lambda x: size + (x != 1))
            bound = {(0, 1): n / 2, (0, -1): n / 2 - 1, (1, 1): (n - 1) / 2, (1, -1): (n - 1) / 2}[n % 2, s]
            eq("4 table: bound = D(s) - 1", bound, size - 1)
            for a in fields(n):
                for rank, (c, p) in enumerate(levels(n, s, a)):

                    def u(y, d=0):  # d-th derivative of e^(-iNt/2) P(e^(it))
                        phase = np.exp(1j * np.outer(np.atleast_1d(y), k - n / 2))
                        return (phase * (1j * (k - n / 2)) ** d) @ p

                    z, e = np.exp(1j * t), np.exp(0.5j * n * t)
                    u0, u1, u2 = u(t), u(t, 1), u(t, 2)
                    DP, D2P = at(p * k, z), at(p * k * k, z)
                    norm = np.max(np.abs(p))
                    eq("4 DP, D^2 P in terms of u", DP / norm, lambda x: e * (x * n * u0 / 2 - 1j * u1) / norm)
                    eq(
                        "4 DP, D^2 P in terms of u",
                        D2P / norm,
                        lambda x: e * (n * n * u0 / 4 - 1j * x * n * u1 - u2) / norm,
                    )
                    eq("4 z^2 P'' = D^2 P - DP", z**2 * at(der(der(p)), z) / norm, lambda x: (D2P - x * DP) / norm)
                    eq(
                        "4 D^2 P + (az - a/z - N) DP = (aNz + c) P",
                        (D2P + (a * z - a / z - n) * DP) / norm,
                        lambda x: (x * a * n * z + c) * at(p, z) / norm,
                    )
                    eq(
                        "4 before cancelling",
                        (-u2 - 1j * n * u1 + n * n / 4 * u0 + (2j * a * np.sin(t) - n) * (n * u0 / 2 - 1j * u1)) / norm,
                        lambda x: (a * n * np.cos(t) + 1j * x * a * n * np.sin(t) + c) * u0 / norm,
                    )
                    eq(
                        "4 -u'' + 2a sin t u' = (N^2/4 + aN cos t + c) u",
                        (-u2 + 2 * a * np.sin(t) * u1) / norm,
                        lambda x: (x * n * n / 4 + a * n * np.cos(t) + c) * u0 / norm,
                    )
                    w, dw = np.exp(2 * a * np.cos(t)), slope(lambda y: np.exp(2 * a * np.cos(y)), t, 1e-3)
                    big = norm * np.max(w)
                    eq(
                        "(4.1) Sturm-Liouville form",
                        (-(dw * u1 + w * u2) - (n * n / 4 + a * n * np.cos(t)) * w * u0) / big,
                        lambda x: x * c * w * u0 / big,
                    )
                    real = u0.real if s == 1 else u0.imag
                    eq("4 u real or i real; the cos and sin sums", (u0 - (real if s == 1 else 1j * real)) / norm, 0)
                    eq(
                        "4 u real or i real; the cos and sin sums",
                        real / norm,
                        lambda x: (np.cos if s == 1 else np.sin)(x * np.outer(t, k - n / 2)) @ p / norm,
                    )
                    eq("4 u(-t) = s u(t), u(2 pi - t) = s (-1)^N u(t)", u(-t) / norm, lambda x: x * s * u0 / norm)
                    eq(
                        "4 u(-t) = s u(t), u(2 pi - t) = s (-1)^N u(t)",
                        u(2 * pi - t) / norm,
                        lambda x: x * s * (-1) ** n * u0 / norm,
                    )
                    ends = [u(0, 1 if s == 1 else 0)[0], u(pi, 1 if s * (-1) ** n == 1 else 0)[0]]
                    eq("(4.2) boundary conditions", np.array(ends) / norm, 0)
                    free = [u(0, 0 if s == 1 else 1)[0], u(pi, 0 if s * (-1) ** n == 1 else 1)[0]]
                    holds("4 u and u' have no common zero at the ends", min(abs(v) for v in free) > 1e-9)
                    inside = zeros_inside(lambda y: u(y).real if s == 1 else u(y).imag)
                    on_circle = 2 * inside + len(forced)
                    eq("4 the level of rank j has j zeros in (0, pi)", inside, lambda x: size - 1 - rank + (x != 1))
                    less("(4.3) number of zeros on the circle", on_circle, lambda x: n + 1 if x == 1 else n)
                    eq("4 table: forced zeros", [0] + [at(p, y) / norm for y in forced], 0)
                    roots = np.roots(p[::-1])
                    distance = np.sort(np.abs(np.abs(roots) - 1))
                    apart = min(abs(x - y) for x, y in combinations(roots, 2))
                    if rank == 0:
                        holds(
                            "Lemma 3 largest level: N simple zeros on the circle",
                            lambda x: distance[-1] < 1e-6 and apart > 1e-3 and on_circle == n + (x != 1),
                        )
                    else:
                        holds(
                            "Lemma 3 other levels: fewer than N zeros on the circle",
                            on_circle < n and distance[-1] > 1e-6,
                        )
        for a in fields(n):
            sign = (-1) ** n
            (c1, p1), (c2, p2) = levels(n, sign, a)[0], levels(n, -sign, a)[0]
            holds("Lemma 4 c_1 is in the sector (-1)^N", lambda x: (c1 > c2) == (x == 1))
            alternating = (-1.0) ** k * p1
            holds("Lemma 4 (-1)^k p_k has one sign", np.all(alternating > 0) or np.all(alternating < 0))
            big1, big2 = np.max(np.abs(p1)), np.max(np.abs(p2))
            holds(
                "Lemma 4 zeros at 1 and -1",
                lambda x: (
                    abs(at(p1, -1)) > 1e-6
                    and (abs(at(p1, 1)) < 1e-9 * big1) == (n % 2 == (x == 1))
                    and abs(at(p2, -1)) < 1e-9 * big2
                    and (abs(at(p2, 1)) < 1e-9 * big2) == (n % 2 == 0)
                ),
            )


# ---- section 5 ---------------------------------------------------------------------------------------------


def chain(n: int, s: int):
    """d_m, beta_m, b_m (index m = 1..r), sigma and r, as defined in the proof."""
    r = lift(n, s).shape[1] - 1
    d = [m * (n - m) for m in range(r + 1)]
    beta = [n - m + 1 for m in range(r + 1)]
    if n % 2 == 0 and s == 1:
        beta[r] = 2 * (n - r + 1)
    return r, d, beta, [m * x for m, x in enumerate(beta)], (0 if n % 2 == 0 else s * (r + 1))


def descend(n: int, s: int, c: float, a: float) -> list[float]:
    """The functions g_m(c, a) defined by (5.2) and (5.3); entry 0 is unused."""
    r, d, _, b, sigma = chain(n, s)
    g = [0.0] * (r + 1)
    g[r] = c + d[r] + sigma * a
    for m in range(r - 1, 0, -1):
        g[m] = c + d[m] - a * a * b[m + 1] / g[m + 1]
    return g


def one_crossing() -> None:
    for n in range(3, 10):
        for s in (1, -1):
            r, d, beta, b, sigma = chain(n, s)
            for a in fields(n):
                m = folded(n, s, a)
                row = np.zeros(r + 1)
                if n % 2 == 0 and s == 1:
                    row[r - 1], row[r] = -2 * a * (n - r + 1), -r * (n - r)
                elif n % 2 == 0:
                    row[r - 1], row[r] = -a * (n - r + 1), -r * (n - r)
                else:
                    row[r - 1], row[r] = -a * (n - r + 1), -(r * (n - r) + s * a * (r + 1))
                eq(
                    "5 table: row r of the folded chain",
                    m[r],
                    lambda x: row * (1 + (x - 1) * (np.arange(r + 1) == r - 1)),
                )
                eq("5 rows k < r are those of (1.1)", m[:r], T(n, a)[:r, : r + 1])
                holds(
                    "5 r >= 1 and off-diagonal entries negative",
                    r >= 1 and np.all(np.diag(m, 1) < 0) and np.all(np.diag(m, -1) < 0),
                )
                c, p = levels(n, s, a)[0]
                q = (-1.0) ** np.arange(r + 1) * p[: r + 1]
                q = q * np.sign(q[0])
                holds("5 q_k = (-1)^k p_k > 0", np.all(q > 0))
                g = [0.0] + [a * beta[i] * q[i - 1] / q[i] for i in range(1, r + 1)]
                eq("(5.2) row r", g[r], lambda x: c + x * d[r] + sigma * a)
                for i in range(1, r):
                    eq("(5.3) row m", g[i], lambda x: c + d[i] - x * a * a * b[i + 1] / g[i + 1])
                    eq(
                        "5 -a(m+1) p_(m+1)/p_m = a^2 (m+1) beta/g",
                        -a * (i + 1) * p[i + 1] / p[i],
                        lambda x: x * a * a * (i + 1) * beta[i + 1] / g[i + 1],
                    )
                eq("(5.4) row 0", c, lambda x: x * a * a * n / g[1])
                F = lambda c_, a_: c_ - a_ * a_ * n / descend(n, s, c_, a_)[1]  # noqa: E731
                Fc, Fa = slope(lambda y: F(y, a), c, 1e-4), slope(lambda y: F(c, y), a, 1e-4)
                dc = slope(lambda y: top(n, s, y), a, 1e-3)
                rates = [Fc] + [slope(lambda y: descend(n, s, y, a)[i], c, 1e-4) for i in range(1, r + 1)]
                less("5 F_c >= 1 and dg_m/dc >= 1", 1 - 1e-7, rates)
                for i in range(1, r):
                    eq(
                        "5 dg_m/dc = 1 + a^2 b/g^2 dg_(m+1)/dc",
                        slope(lambda y: descend(n, s, y, a)[i], c, 1e-4),
                        lambda x: (
                            1
                            + x
                            * a
                            * a
                            * b[i + 1]
                            / g[i + 1] ** 2
                            * slope(lambda y: descend(n, s, y, a)[i + 1], c, 1e-4)
                        ),
                        1e-6,
                    )
                eq(
                    "5 F_c = 1 + a^2 N/g_1^2 dg_1/dc",
                    Fc,
                    lambda x: 1 + x * a * a * n / g[1] ** 2 * slope(lambda y: descend(n, s, y, a)[1], c, 1e-4),
                    1e-6,
                )
                eq("(5.5) c' = -F_a/F_c", dc, lambda x: -x * Fa / Fc, 1e-6)
                less("5 Gershgorin: c(a) <= aN", c, lambda x: a * n * x, wrong=0.5)
                eq(
                    "5 off-diagonal column sums are aN",
                    np.sum(np.abs(T(n, a) - np.diag(np.diag(T(n, a)))), axis=0),
                    lambda x: x * a * n,
                )
            small = 1e-3
            c, p = levels(n, s, small)[0]
            eq("5 a -> 0: g_1 -> N-1, c/a^2 -> N/(N-1)", c / small**2, lambda x: x * n / (n - 1), 3e-3, 1.05)
            eq("5 a -> 0: g_1 -> N-1, c/a^2 -> N/(N-1)", small * n * -p[0] / p[1], lambda x: x * (n - 1), 3e-3, 1.05)
            for kappa in kappas(n):
                solutions = crossings(n, s, kappa)
                eq("Lemma 5 exactly one a_0 in the sector", len(solutions), lambda x: 1 if x == 1 else 2)
                a = solutions[0]
                less("Lemma 5 a_0 <= kappa N", a, lambda x: x * kappa * n, wrong=0.9)
                holds(
                    "Lemma 5 sign of a^2 - kappa c(a)",
                    all((y * y < kappa * top(n, s, y)) == (y < a) for y in (0.5 * a, 0.99 * a, 1.01 * a, 2 * a)),
                )
                dc = slope(lambda y: top(n, s, y), a, 1e-3)
                less("(5.1) kappa c'(a_0) < 2 a_0", kappa * dc, lambda x: 2 * a * x, wrong=0.95)

                def G(y: float) -> list[float]:
                    return descend(n, s, y * y / kappa, y)

                p = levels(n, s, a)[0][1]
                g = [0.0] + [-a * beta[i] * p[i - 1] / p[i] for i in range(1, r + 1)]  # at a_0, from the eigenvector
                eq("(5.6) G_m", g[r], lambda x: d[r] + x * a * a / kappa + sigma * a, 1e-6)
                for i in range(1, r):
                    eq("(5.6) G_m", g[i], lambda x: d[i] + a * a / kappa * (1 - x * kappa * b[i + 1] / g[i + 1]), 1e-6)
                eq("5 G_1(a_0) = kappa N", g[1], lambda x: x * kappa * n, 1e-6)
                for i in range(1, r + 1):
                    less("5 (i) kappa b_m > d_m", d[i], lambda x: x * kappa * b[i], 0.7)
                    less(
                        "5 (ii) G_m >= kappa b_m, strict for m >= 2",
                        kappa * b[i],
                        lambda x: g[i] * x,
                        0.9,
                        1e-6 if i == 1 else 0.0,
                    )
                    less("5 (iii) G_m'(a_0) > 0", 0, lambda x: x * slope(lambda y: G(y)[i], a, 1e-4), -1)
                    if i < r:
                        eq(
                            "5 (iii) formula for G_m'",
                            slope(lambda y: G(y)[i], a, 1e-4),
                            lambda x: (
                                2 * a / kappa * (1 - kappa * b[i + 1] / g[i + 1])
                                + x * a * a * b[i + 1] * slope(lambda y: G(y)[i + 1], a, 1e-4) / g[i + 1] ** 2
                            ),
                            1e-6,
                        )
                if n % 2:
                    less(
                        "5 (iii) N odd: G_r' > a_0/kappa",
                        a / kappa,
                        lambda x: slope(lambda y: G(y)[r], a, 1e-4) * x,
                        0.1,
                    )
                Psi = lambda y: y * y * (1 / kappa - n / G(y)[1])  # noqa: E731
                eq("5 (iv) Psi(a_0) = 0, Psi' = a_0^2 N G_1'/G_1^2 > 0", Psi(a), 0, 1e-7)
                first = slope(lambda y: G(y)[1], a, 1e-4)
                eq(
                    "5 (iv) Psi(a_0) = 0, Psi' = a_0^2 N G_1'/G_1^2 > 0",
                    slope(Psi, a, 1e-4),
                    lambda x: x * a * a * n * first / g[1] ** 2,
                    1e-6,
                )
                Fc = slope(lambda y: y - a * a * n / descend(n, s, y, a)[1], a * a / kappa, 1e-4)
                eq(
                    "5 (iv) Psi' = F_c (2 a_0/kappa - c')",
                    slope(Psi, a, 1e-4),
                    lambda x: Fc * (2 * x * a / kappa - dc),
                    1e-6,
                )
        for kappa in kappas(n):
            sign = (-1) ** n
            less(
                "5 a_2 < a_1 < kappa N", crossings(n, -sign, kappa)[0], lambda x: crossings(n, sign, kappa)[0] * x, 0.7
            )
            less("5 a_2 < a_1 < kappa N", crossings(n, sign, kappa)[0], lambda x: x * kappa * n, 0.9)


# ---- sections 6 and 7 --------------------------------------------------------------------------------------


def field_hessian() -> None:
    rng = np.random.default_rng(3)
    for n in range(3, 8):
        for a in fields(n):
            found = critical_E(n, a)
            eq("Proposition 3: two critical points of E_a", len(found), lambda x: 2 if x == 1 else 3)
            for index, theta in enumerate(found):
                K = hess(lambda u: E(u, a), theta)
                values = np.linalg.eigvalsh(K)
                holds("Lemma 6 K invertible", np.min(np.abs(values)) > 1e-4)
                eq(
                    "Lemma 7 index 0 at the zeros of P_1, 1 at those of P_2",
                    np.sum(values < 0),
                    lambda x: index + (x != 1),
                )
                c, p = levels(n, (-1) ** n * (1 - 2 * index), a)[0]
                eq("Lemma 7 index 0 at the zeros of P_1, 1 at those of P_2", coefficients(theta), p)

                def B(q: np.ndarray) -> np.ndarray:
                    q = np.append(q, np.zeros(n + 1 - len(q)))
                    return R(q, n, a) - a * n * np.append(0, q) - c * np.append(q, 0)

                phi = random_points(rng, n)
                y, pp = np.exp(1j * phi), coefficients(phi)
                eq("(6.1)", at(B(pp), y), lambda x: 2j * x * y * at(der(pp), y) * grad(lambda u: E(u, a), phi))
                omega, z = rng.normal(size=n), np.exp(1j * theta)
                h = 1e-4
                q = (
                    8 * (coefficients(theta + h * omega) - coefficients(theta - h * omega))
                    - coefficients(theta + 2 * h * omega)
                    + coefficients(theta - 2 * h * omega)
                ) / (12 * h)
                formula = -sum(1j * omega[j] * z[j] * np.append(np.poly(np.delete(z, j))[::-1], 0) for j in range(n))
                eq("6 q = -sum zdot_j prod (z - z_l)", q, lambda x: x * formula)
                eq(
                    "6 derivative of (6.1): B(q)(z_i) = 2i z_i P'(z_i) (K omega)_i",
                    at(B(q), z),
                    lambda x: 2j * x * z * at(der(p), z) * (K @ omega),
                    1e-6,
                )
                eq("6 q(z_j) = -zdot_j P'(z_j)", at(q, z), lambda x: -1j * x * omega * z * at(der(p), z))
                binom = np.array([comb(n, i) for i in range(n + 1)])
                v = rng.normal(size=n + 1)
                eq(
                    "6 l^T (T - c) = 0, l^T p = sum p_k^2/binom",
                    (p / binom) @ (T(n, a) @ v - c * v) / np.max(np.abs(p)),
                    0,
                )
                eq(
                    "6 l^T (T - c) = 0, l^T p = sum p_k^2/binom",
                    lambda x: (p / binom**x) @ (T(n, a) @ v - c * v) / np.max(np.abs(p)),
                    0,
                )
            for _ in range(20):
                theta = random_points(rng, n, 0.01)
                less("7 lower bound of E_a", -(n * (n - 1) / 2) * log(2) - a * n, E(theta, a))

            def e(i: int, y: float) -> tuple[float, float, float]:
                """E at the critical point i for the field y near a, followed by Newton's method; c_i; sum cos"""
                theta = follow(found[i], y)
                return E(theta, y), top(n, (-1) ** n * (1 - 2 * i), y), np.cos(theta).sum()

            for i in range(len(found)):
                de = slope(lambda y: e(i, y)[0], a, 1e-3)
                eq("7 e_i'(a) = -sum cos theta_j = -c_i/a", de, lambda x: -x * e(i, a)[2], 1e-6)
                eq("7 e_i'(a) = -sum cos theta_j = -c_i/a", de, lambda x: -x * e(i, a)[1] / a, 1e-6)
            nodes, weights = np.polynomial.legendre.leggauss(40)
            nodes, weights = a * (nodes + 1) / 2, a * weights / 2
            sign = (-1) ** n
            integral = sum(w * (top(n, sign, y) - top(n, -sign, y)) / y for y, w in zip(nodes, weights))
            eq("7 e_1 - e_2 = -integral (c_1 - c_2)/b < 0", E(found[0], a) - E(found[1], a), lambda x: -x * integral)
            less("7 e_1 - e_2 = -integral (c_1 - c_2)/b < 0", E(found[0], a), E(found[1], a))
        ngon = log_gas(2 * pi * np.arange(n) / n)
        for s in (1, -1):
            small = 1e-3
            theta = np.angle(np.roots(levels(n, s, small)[0][1][::-1]))
            eq("7 e_i(a) -> L(N-gon) as a -> 0", E(theta, small), lambda x: ngon * x, 1e-4)


# ---- section 8 ---------------------------------------------------------------------------------------------


def on(m: np.ndarray, basis: np.ndarray) -> np.ndarray:
    return basis.T @ m @ basis


def full_hessian() -> None:
    rng = np.random.default_rng(4)
    for n in range(3, 9):
        ngon = 2 * pi * np.arange(n) / n
        H = hess(log_gas, ngon)
        t = ngon[:, None] - ngon[None, :] + np.eye(n)
        off = np.eye(n) == 0
        eq(
            "8 N-gon: (Hess L)_ij = -1/(4 sin^2(t/2)), rows sum to 0",
            H[off],
            lambda x: (-x / (4 * np.sin(t / 2) ** 2))[off],
        )
        eq("8 N-gon: (Hess L)_ij = -1/(4 sin^2(t/2)), rows sum to 0", H.sum(1), 0)
        c, s = np.cos(ngon), np.sin(ngon)
        eq("8 N-gon: s, c orthogonal with square norm N/2", [c @ c, s @ s, c @ s], lambda x: [x * n / 2, n / 2, 0])
        for j in range(n):
            mode = np.exp(1j * j * ngon)
            eq("8 N-gon: eigenvalue j(N-j)/2 of Hess L", H @ mode, lambda x: x * j * (n - j) / 2 * mode)
            l = np.arange(1, n)  # noqa: E741
            eq(
                "8 N-gon: the trigonometric sum",
                np.sum((1 - np.cos(2 * pi * j * l / n)) / (4 * np.sin(pi * l / n) ** 2)),
                lambda x: x * j * (n - j) / 2,
            )
            ratio = np.sin(pi * j * l / n) ** 2 / np.sin(pi * l / n) ** 2
            square = np.abs(sum(np.exp(2j * pi * m * l / n) for m in range(j)) + 0 * l) ** 2
            eq("8 N-gon: sin^2/sin^2 = |sum e|^2, sum over l is Nj - j^2", ratio, square)
            eq("8 N-gon: sin^2/sin^2 = |sum e|^2, sum over l is Nj - j^2", ratio.sum(), lambda x: x * n * j - j * j)
    for n in range(3, 8):
        for kappa in kappas(n):
            ngon = 2 * pi * np.arange(n) / n
            full = hess(lambda u: V_kappa(u, kappa), ngon)
            expected = lambda x: sorted(
                [0] + [x * (n - 1) / 2 - kappa * n / 2] * 2 + [j * (n - j) / 2 for j in range(2, n - 1)]
            )  # noqa: E731
            eq("8 N-gon: spectrum of Hess V_kappa", np.linalg.eigvalsh(full), expected)
            theta = random_points(rng, n)
            theta = theta - np.angle(total(theta))
            z, S = np.exp(1j * theta), abs(total(theta))
            c, s = np.cos(theta), np.sin(theta)
            eq(
                "8 second derivatives of |S|^2/2",
                hess(half_square, theta),
                lambda x: np.real(np.outer(z, np.conj(z))) - x * np.diag(np.real(z * S)),
            )
            eq(
                "(8.1) Hess V_kappa",
                hess(lambda u: V_kappa(u, kappa), theta),
                lambda x: hess(log_gas, theta) - x * kappa * (np.outer(s, s) + np.outer(c, c)) + kappa * S * np.diag(c),
                1e-6,
            )
            eq("8 Hess L 1 = 0", hess(log_gas, theta).sum(1), 0, 1e-6)

            found = critical_V(n, kappa)
            eq("Theorem 1, 1': exactly three classes", len(found), lambda x: 3 if x == 1 else 2)
            for index, theta in enumerate(found):
                values = np.linalg.eigvalsh(hess(lambda u: V_kappa(u, kappa), theta))
                small = np.abs(values) < 1e-7
                eq(
                    "Theorem 1, 1': nondegenerate, index 0, 1, 2",
                    [small.sum(), np.sum(values[~small] < 0)],
                    lambda x: [1, index + (x != 1)],
                )
                holds("Theorem 1, 1': each class is its own mirror image", same(gaps(theta), gaps(theta)[::-1]))
            A, B, C = found
            eq("Theorem 1, 1': |S| of the N-gon class", total(C), 0)
            eq("Theorem 1, 1': the third class is the N-gon", gaps(C), lambda x: 2 * pi * x / n)
            sign = (-1) ** n
            for theta, side in ((A, sign), (B, -sign)):
                eq(
                    "Theorem 1, 1': |S| = a_i/kappa",
                    abs(total(theta)),
                    lambda x: x * crossings(n, side, kappa)[0] / kappa,
                )
                p = levels(n, side, crossings(n, side, kappa)[0])[0][1]
                eq("Theorem 1, 1': the points are the zeros of the eigenpolynomial", coefficients(theta), p, 1e-6)
            near = lambda theta, w: bool(np.min(np.abs(np.exp(1j * theta) - w)) < 1e-6)  # noqa: E731
            holds(
                "Theorem 1, 1': points at S/|S| and -S/|S|",
                lambda x: (
                    not near(A, -1) and near(B, -1) and near(A, 1) == (n % 2 == (x == 1)) and near(B, 1) == (n % 2 == 0)
                ),
            )
            low = V_kappa(A, kappa)
            sample = min(V_kappa(random_points(rng, n, 0.05), kappa) for _ in range(150))
            less("Theorem 1, 1': A is the global minimum", low, min(sample, V_kappa(B, kappa), V_kappa(C, kappa)))
            if kappa == 1.0:
                eq(
                    "Theorem 1, 1': V has the same critical points",
                    np.append(grad(V, A), np.append(grad(V, B), grad(V, C))),
                    0,
                )
            shifts = [
                sum(not np.allclose(np.roll(gaps(u), k), gaps(u), atol=1e-6) for k in range(1, n)) + 1 for u in found
            ]
            eq("8 consistency: 1 + N - N = 1", shifts, lambda x: [n + (x != 1), n, 1])
            if n == 3:
                eq("1 N = 3: labelled count 14 = 2 + 6 + 6", [m * factorial(n - 1) for m in shifts], [6, 6, 2])

            for index, theta in enumerate((A, B)):
                S = total(theta).real
                a = kappa * S
                c, s, one = np.cos(theta), np.sin(theta), np.ones(n)
                K, full = hess(lambda u: E(u, a), theta), hess(lambda u: V_kappa(u, kappa), theta)
                eq(
                    "(8.2) Hess V_kappa = K - kappa (s s^T + c c^T)",
                    full,
                    lambda x: K - x * kappa * (np.outer(s, s) + np.outer(c, c)),
                    1e-6,
                )
                mirror = [int(np.argmin(np.abs(np.exp(1j * theta) - np.exp(-1j * u)))) for u in theta]
                Pi = np.eye(n)[mirror]
                eq("8 K commutes with Pi; c even, s odd", K @ Pi, Pi @ K, 1e-6)
                eq("8 K commutes with Pi; c even, s odd", np.append(Pi @ c - c, Pi @ s + s), 0, 1e-6)
                parts = [np.linalg.svd(np.eye(n) + sgn * Pi) for sgn in (1, -1)]
                even, odd = [u[:, d > 1e-6] for u, d, _ in parts]
                eq("8 K 1 = a c, c^T K^-1 c = 1/kappa", K @ one, lambda x: x * a * c, 1e-6)
                eq("8 K 1 = a c, c^T K^-1 c = 1/kappa", c @ np.linalg.solve(K, c), lambda x: x / kappa, 1e-6)
                solve = s @ np.linalg.solve(K, s)
                side = (-1) ** n * (1 - 2 * index)
                dc = slope(lambda y: top(n, side, y), a, 1e-3)
                M = lambda y: np.cos(follow(theta, y)).sum()  # noqa: E731
                eq("8 M(a) = c(a)/a", M(a), lambda x: x * top(n, side, a) / a)
                move = (follow(theta, a + 1e-4) - follow(theta, a - 1e-4)) / 2e-4
                eq("8 K theta'(a) = -s", K @ move, lambda x: -x * s, 1e-6)
                eq(
                    "8 M' = -s^T theta' = s^T K^-1 s = c'/a_0 - 1/kappa",
                    slope(M, a, 1e-3),
                    lambda x: -x * s @ move,
                    1e-6,
                )
                eq("8 M' = -s^T theta' = s^T K^-1 s = c'/a_0 - 1/kappa", slope(M, a, 1e-3), lambda x: x * solve, 1e-6)
                eq("8 M' = -s^T theta' = s^T K^-1 s = c'/a_0 - 1/kappa", solve, lambda x: dc / a - x / kappa, 1e-6)
                less("8 s^T K^-1 s < 1/kappa", solve, lambda x: x / kappa, 0.95)
                for tau in (0.3, 0.8, 1.0):
                    scale = abs(np.linalg.det(on(K, even)))
                    eq(
                        "8 even part: det = (1 - tau) det K",
                        np.linalg.det(on(K - tau * kappa * np.outer(c, c), even)) / scale,
                        lambda x: (1 - x * tau) * np.linalg.det(on(K, even)) / scale,
                        1e-6,
                    )
                    scale = abs(np.linalg.det(on(K, odd)))
                    eq(
                        "8 odd part: det = det K (1 - tau kappa M')",
                        np.linalg.det(on(K - tau * kappa * np.outer(s, s), odd)) / scale,
                        lambda x: np.linalg.det(on(K, odd)) * (1 - x * tau * kappa * solve) / scale,
                        1e-6,
                    )
                count = lambda m: int(np.sum(np.linalg.eigvalsh(m) < -1e-6))  # noqa: E731
                holds(
                    "8 even and odd part: same index as K",
                    count(on(full, even)) == count(on(K, even)) and count(on(full, odd)) == count(on(K, odd)),
                )
                holds(
                    "8 kernel of the even part is span(1), odd part invertible",
                    np.sum(np.abs(np.linalg.eigvalsh(on(full, even))) < 1e-6) == 1
                    and np.min(np.abs(np.linalg.eigvalsh(on(full, odd)))) > 1e-5,
                )


# ---- section 9 ---------------------------------------------------------------------------------------------
# A planar configuration is the real vector (x_0..x_N, y_0..y_N); the strong vortex is number 0.


def velocity(x: np.ndarray, gamma: np.ndarray) -> np.ndarray:
    """Right side of (9.1): sum over l != j of Gamma_l/conj(q_j - q_l) = Gamma_l (q_j - q_l)/|q_j - q_l|^2; acts on the last axis."""
    m = len(gamma)
    u, v = x[..., :m], x[..., m:]
    du, dv = u[..., :, None] - u[..., None, :], v[..., :, None] - v[..., None, :]
    square = du**2 + dv**2 + np.eye(m)
    return np.concatenate([(gamma * du / square).sum(-1), (gamma * dv / square).sum(-1)], axis=-1)


def derivative(g, x: np.ndarray) -> np.ndarray:
    return np.imag(g(x + 1e-30j * np.eye(len(x)))).T / 1e-30


def circulations(n: int, eps: float) -> np.ndarray:
    return np.append(1.0, np.full(n, eps))


def equilibrium(start: np.ndarray, eps: float, omega: float) -> np.ndarray | None:
    """Newton's method on (9.1) from q_0 = 0 and the weak vortices at `start`; returns q."""
    n = len(start)
    gamma = circulations(n, eps)
    x = np.concatenate([[0], start.real, [0], start.imag])

    def g(y: np.ndarray) -> np.ndarray:
        return omega * y - velocity(y, gamma)

    for _ in range(60):
        r = g(x)
        q = x[: n + 1] + 1j * x[n + 1 :]
        if np.max(np.abs(r)) < 1e-12:
            return q
        step = np.linalg.lstsq(derivative(g, x), r, rcond=1e-10)[0]
        nearest = np.min(np.abs(q[:, None] - q[None, :]) + 9 * np.eye(n + 1))
        x = x - step * min(1.0, 0.3 * nearest / np.max(np.abs(step)))
    return None


def separation(z: np.ndarray) -> float:
    return float(np.min(np.abs(z[:, None] - z[None, :]) + 9 * np.eye(len(z))))


def shape(z: np.ndarray) -> np.ndarray:
    return np.sort(np.abs(z[:, None] - z[None, :]).ravel())


def W(x: np.ndarray, eps: float):
    """(9.5), a function of (Re Z, Im Z)"""
    n = x.shape[-1] // 2
    i, j = pairs(n)
    u, v = x[..., :n], x[..., n:]
    square = u**2 + v**2
    U = -0.5 * np.log((u[..., i] - u[..., j]) ** 2 + (v[..., i] - v[..., j]) ** 2).sum(-1) - (
        u.sum(-1) ** 2 + v.sum(-1) ** 2
    ) / (2 * (1 + n * eps))
    return (square / 2 - 0.5 * np.log(square)).sum(-1) + eps * U


def W_polar(r: np.ndarray, theta: np.ndarray, eps: float):
    return W(np.concatenate(np.broadcast_arrays(r * np.cos(theta), r * np.sin(theta)), axis=-1), eps)


def radii(theta: np.ndarray, eps: float) -> np.ndarray:
    """rho(theta, eps): the critical point of r -> W_eps near (1, ..., 1)"""
    r = np.ones(len(theta))
    for _ in range(12):
        g = grad(lambda y: W_polar(y, theta, eps), r)
        r = r - np.linalg.solve(hess(lambda y: W_polar(y, theta, eps), r), g)
    return r


def small_circulations() -> None:
    rng = np.random.default_rng(5)
    for n in range(3, 7):
        for _ in range(6):
            Z = np.sqrt(rng.random(n) + 0.3) * np.exp(1j * random_points(rng, n))
            eps, m, big = 0.02 * (2 * rng.random() - 1) / n, separation(Z), np.max(np.abs(Z))
            gamma = circulations(n, eps)
            q0 = -eps / (1 + n * eps) * Z.sum()
            q = np.append(q0, Z + q0)
            eq("9 q_0 = -(eps/(1 + N eps)) sum Z_l puts the centre at 0", gamma @ q, 0)
            eq("9 q_0 = -(eps/(1 + N eps)) sum Z_l puts the centre at 0", q0, lambda x: -x * eps * q[1:].sum(), 1e-9)
            x = np.concatenate([q.real, q.imag])
            speed = velocity(x, gamma)
            speed = speed[: n + 1] + 1j * speed[n + 1 :]
            eq("9 sum Gamma_j qdot_j = 0", gamma @ speed, 0)
            eq(
                "9 sum Gamma_j conj(q_j) (9.1)_j = sum Gamma_j Gamma_l = N eps (1 + (N-1) eps/2)",
                gamma @ (np.conj(q) * speed) / eps,
                lambda y: n * (1 + y * (n - 1) * eps / 2),
                1e-9,
            )
            inverse = np.where(np.eye(n) > 0, 0, 1 / np.conj(Z[:, None] - Z[None, :] + np.eye(n)))
            eq("(9.2) right side", speed[1:], lambda y: 1 / np.conj(Z) + y * eps * inverse.sum(1), 1e-9)
            eq("9 the sum of (9.2) over j gives (9.1) for j = 0", speed[0], lambda y: -y * eps * speed[1:].sum(), 1e-9)
            eq("9 the sum of (9.2) over j gives (9.1) for j = 0", speed[1:].sum(), np.sum(1 / np.conj(Z)))
            less("9 |q_0| <= 2N |eps| R", abs(q0), lambda y: 2 * n * abs(eps) * big * y, 0.01)
            for omega in (1, -1):
                right = lambda y: y * abs(eps) * ((n - 1) * big / m + 2 * n * big**2)  # noqa: E731
                less(
                    "(9.3) the terms with eps in conj(Z_j) (9.2)",
                    np.abs(np.conj(Z) * (eps * inverse.sum(1) - omega * q0)),
                    right,
                    0.01,
                )
            y = np.concatenate([Z.real, Z.imag])
            join = lambda g: g[:n] + 1j * g[n:]  # noqa: E731
            sq = lambda u: u[..., :n] ** 2 + u[..., n:] ** 2  # noqa: E731
            i, j = pairs(n)
            eq(
                "9 grad of |Z|^2/2, log|Z|, log|Z_i - Z_j|, |sum Z|^2/2",
                join(grad(lambda u: sq(u).sum(-1) / 2, y)),
                lambda x: x * Z,
            )
            eq(
                "9 grad of |Z|^2/2, log|Z|, log|Z_i - Z_j|, |sum Z|^2/2",
                join(grad(lambda u: 0.5 * np.log(sq(u)).sum(-1), y)),
                1 / np.conj(Z),
            )
            eq(
                "9 grad of |Z|^2/2, log|Z|, log|Z_i - Z_j|, |sum Z|^2/2",
                join(
                    grad(
                        lambda u: (
                            0.5 * np.log((u[..., i] - u[..., j]) ** 2 + (u[..., n + i] - u[..., n + j]) ** 2).sum(-1)
                        ),
                        y,
                    )
                ),
                inverse.sum(1),
            )
            eq(
                "9 grad of |Z|^2/2, log|Z|, log|Z_i - Z_j|, |sum Z|^2/2",
                join(grad(lambda u: (u[..., :n].sum(-1) ** 2 + u[..., n:].sum(-1) ** 2) / 2, y)),
                Z.sum(),
            )
            eq(
                "(9.5) grad W_eps = Z + q_0 - right side of (9.2)",
                join(grad(lambda u: W(u, eps), y)),
                lambda x: x * (Z + q0) - speed[1:],
                1e-9,
            )
            theta, m = np.angle(Z), 2 * separation(np.exp(1j * np.angle(Z)))
            delta = min(0.5, m / 8)
            r = 1 + delta * rng.choice([-1, 1], size=n)
            less("9 |Z_i - Z_j| >= m/5 in the box", m / 5, lambda x: separation(r * np.exp(1j * theta)) * x, 0.1)
            eps = 1e-3
            rho = radii(theta, eps)
            box = [
                grad(lambda u: W_polar(u, theta, eps), r) * (r - 1) > 0,
                np.linalg.eigvalsh(hess(lambda u: W_polar(u, theta, eps), r)) > 0,
            ]
            holds(
                "9 W_eps convex in r, gradient outward on the box",
                np.all(box[0]) and np.all(box[1]) and np.max(np.abs(rho - 1)) < delta,
            )
            eq(
                "9 rho(theta, 0) = (1, ..., 1), w(theta, 0) = N/2",
                np.append(radii(theta, 0.0), W_polar(radii(theta, 0.0), theta, 0.0)),
                lambda x: np.append(np.ones(n), x * n / 2),
            )
            eq(
                "9 dw/dtheta = (dW/dtheta)(rho, theta)",
                np.array(
                    [
                        slope(lambda t: W_polar(radii(theta + t * e, eps), theta + t * e, eps), 0.0, 1e-3)
                        for e in np.eye(n)
                    ]
                )
                / eps,
                lambda x: x * grad(lambda u: W_polar(rho, u, eps), theta) / eps,
                1e-6,
            )
            rest = [((W_polar(radii(theta, e), theta, e) - n / 2) / e, e) for e in (1e-3, -1e-3)]
            eq(
                "(9.6) w = N/2 + eps (V - N/2 + O(eps))",
                (rest[0][0] + rest[1][0]) / 2,
                lambda x: V(theta) - x * n / 2,
                1e-4,
            )
        h = lambda r: r * r / 2 - np.log(r)  # noqa: E731
        for delta in np.linspace(0.01, 0.5, 9):
            less(
                "9 h' > delta at 1 + delta, h' < -delta at 1 - delta, h'' > 1",
                delta,
                lambda x: x * slope(h, 1 + delta, 1e-3),
                0.5,
            )
            less("9 h' > delta at 1 + delta, h' < -delta at 1 - delta, h'' > 1", slope(h, 1 - delta, 1e-3), -delta)

    for n in range(3, 7):
        classes = critical_V(n, 1.0)
        d = min(separation(np.exp(1j * t)) for t in classes)
        m = d / 2
        for eps in (1e-3, -1e-3):
            gamma = circulations(n, eps)
            found = [equilibrium(np.exp(1j * t), eps, 1.0) for t in classes]
            holds(
                "Corollary 2: an equilibrium near A, B, C with distances >= m",
                all(
                    q is not None and separation(q[1:]) > m and np.max(np.abs(q[1:] - q[0] - np.exp(1j * t))) < 0.05
                    for q, t in zip(found, classes)
                ),
            )
            C = 2 * (n - 1) / m + 5 * n
            for index, q in enumerate(found):
                Z = q[1:] - q[0]
                eq("9 every solution of (9.1) has its centre at 0", gamma @ q, 0)
                eq(
                    "9 omega sum Gamma |q|^2 = N eps (1 + (N-1) eps/2)",
                    gamma @ np.abs(q) ** 2 / eps,
                    lambda x: n * (1 + x * (n - 1) * eps / 2),
                    1e-9,
                )
                less(
                    "(9.4) | |Z_j|^2 - 1 | <= C |eps|, |q_0| <= 4N |eps|",
                    np.abs(np.abs(Z) ** 2 - 1),
                    lambda x: x * C * abs(eps),
                    1e-3,
                )
                less("(9.4) | |Z_j|^2 - 1 | <= C |eps|, |q_0| <= 4N |eps|", abs(q[0]), 4 * n * abs(eps))
                less("9 a priori: R^2 <= 5/2", np.abs(Z) ** 2, lambda x: x * 5 / 2, 0.3)
                x = np.concatenate([q.real, q.imag])
                turn = np.block([[np.zeros((n + 1, n + 1)), -np.eye(n + 1)], [np.eye(n + 1), np.zeros((n + 1, n + 1))]])
                linear = turn @ (derivative(lambda y: velocity(y, gamma), x) - np.eye(2 * n + 2))  # rotating frame
                stable = np.max(np.linalg.eigvals(linear).real) < 1e-4
                says = index == 0 if eps > 0 else n == 3 and index == 2
                holds("Corollary 2: linear stability", lambda x: stable == (says == (x == 1)))
            if n <= 5:
                rng, met = np.random.default_rng(n), []
                for trial in range(100):
                    start = np.exp(2j * pi * rng.random(n) * (1 if trial % 2 else 0.8))
                    q = equilibrium(start, eps, 1.0)
                    if (
                        q is not None
                        and separation(q[1:]) >= m
                        and not any(np.max(np.abs(shape(q) - shape(o))) < 1e-6 for o in met)
                    ):
                        met.append(q)
                known = [any(np.max(np.abs(shape(q) - shape(o))) < 1e-6 for o in found) for q in met]
                eq(
                    "Corollary 2: random starts meet no fourth class",
                    [len(met), sum(known)],
                    lambda x: [3, 3 + (x != 1)],
                )
                other = [
                    equilibrium(np.sqrt(rng.random(n) + 0.5) * np.exp(2j * pi * rng.random(n)), eps, -1.0)
                    for _ in range(25)
                ]
                holds(
                    "Corollary 2: none with angular velocity -1", all(q is None or separation(q[1:]) < m for q in other)
                )
        for eps in (1e-2, 1e-3):
            gamma = circulations(n, eps)
            i, j = pairs(n + 1)
            f = lambda x: (-gamma[i] * gamma[j] * np.log(x[..., j] - x[..., i])).sum(-1) + 0.5 * (gamma * x**2).sum(-1)  # noqa: E731
            x = np.append(0.0, 1 + 0.2 * (np.arange(n) - (n - 1) / 2))
            for _ in range(80):
                g, H = grad(f, x), hess(f, x)
                step = np.linalg.solve(H, g)
                x = x - step * min(1.0, 0.3 * np.min(np.diff(x)) / np.max(np.abs(step)))
            whole = np.append(x, 0 * x)
            holds("9 collinear function: convex", np.min(np.linalg.eigvalsh(hess(f, x))) > 0)
            eq("9 collinear critical point solves (9.1), omega = 1", velocity(whole, gamma), lambda y: y * whole, 1e-6)
            if eps < 5e-3:
                less("9 collinear: two weak vortices closer than m", np.min(np.diff(x[1:])), lambda y: m * y, 0.01)


# ---- section 10 --------------------------------------------------------------------------------------------


def lower_levels() -> None:
    """How often any eigenvalue of T(a) in the sector meets a^2, a > 0."""
    for n in (4, 9, 20, 41, 77, 78):
        for s in (1, -1):
            up = lift(n, s)
            root = np.array([sqrt(comb(n, k)) for k in range(up.shape[1])])
            grid = np.linspace(0.02, n, 60 * n)
            stack = np.array([folded(n, s, a) for a in (0.0, 1.0)])
            m = stack[0] + grid[:, None, None] * (stack[1] - stack[0])
            m = m * root[None, None, :] / root[None, :, None]
            if n % 2 == 0 and s == 1:  # the doubled entry of the last row
                m[:, -1, :] /= sqrt(2)
                m[:, :, -1] *= sqrt(2)
            above = np.sum(np.linalg.eigvalsh((m + m.transpose(0, 2, 1)) / 2) > grid[:, None] ** 2, axis=1)
            met = int(np.sum(np.abs(np.diff(above))) + above[-1])
            eq(
                "10 zeros of det(a^2 - T(a)): one per sector to N = 77, three for N = 78, s = +1",
                met,
                lambda x: 3 if (n, s) == (78, 1) and x == 1 else 1,
            )


SECTIONS = (
    potential,
    polynomial_equation,
    oscillation,
    one_crossing,
    field_hessian,
    full_hessian,
    small_circulations,
    lower_levels,
)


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
