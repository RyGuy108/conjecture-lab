"""Test the steps of PROOF.md on examples, from the definitions, in floating point.

Run from the repo root: uv run python problems/normal_matrix_distance/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed. Numbers of formulas and sections are those of PROOF.md.
PROOF.md takes the powers of L as scales. The examples here are small, so they use the numbers o L^m with an offset o; no step of the proof depends on it.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

Array = np.ndarray
GAMMA, KAPPA_1, K_0, K_1 = 225.0, 1 / 4000, (np.pi / 2) ** 0.5, 3.5
RATIO = 2 * GAMMA  # the number L
KAPPA = KAPPA_1 / (24 * K_1)
EXPONENTS = (4 / 3, 2.0, 4.0, 8.0)
H_4 = 1 + 2**0.5
H_BOUND = {2.0: 1.0, 4.0: H_4, 8.0: H_4 + (1 + H_4**2) ** 0.5}
C_BOUND = {p: 1 + 2 * h for p, h in H_BOUND.items()} | {4 / 3: 1 + 2 * H_4}
TINY = 1e-9


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def close(a: object, b: object, message: str, tolerance: float = 1e-9) -> None:
    need(np.linalg.norm(np.asarray(a) - np.asarray(b)) <= tolerance * (1 + np.linalg.norm(np.asarray(b))), message)


def at_most(a: float, b: float, message: str) -> None:
    need(a <= b * (1 + 1e-7) + TINY, f"{message}: {a} > {b}")


def singular(x: Array) -> Array:
    return np.linalg.svd(x, compute_uv=False)


def norm(x: Array, p: float) -> float:
    return float((singular(x) ** p).sum() ** (1 / p))


def inner(x: Array, y: Array) -> float:
    return float(np.vdot(y, x).real)


def adjoint(x: Array) -> Array:
    return x.conj().T


def bracket(x: Array, y: Array) -> Array:
    return x @ y - y @ x


def gauss(rng: np.random.Generator, *shape: int) -> Array:
    return rng.normal(size=shape) + 1j * rng.normal(size=shape)


def random_unitary(rng: np.random.Generator, n: int) -> Array:
    return np.linalg.qr(gauss(rng, n, n))[0]


def exponential(z: Array) -> Array:
    """exp of a skew-Hermitian matrix."""
    values, vectors = np.linalg.eigh(-1j * z)
    return (vectors * np.exp(1j * values)) @ adjoint(vectors)


def tau(x: Array) -> Array:
    return np.maximum(1 - abs(x), 0)


def g(z: Array) -> Array:
    return tau(z.real) * tau(z.imag)


def gamma(z: Array) -> Array:
    return np.exp(-(abs(z) ** 2) / 2)


def k(z: Array) -> Array:
    return np.where(z == 0, 0, (1 - gamma(z)) / np.where(z == 0, 1, z))


def section_multipliers(change: str = "") -> None:
    """1.1 and 1.2."""
    rng = np.random.default_rng(1)
    for _ in range(20):
        a, u = gauss(rng, 6, 6), random_unitary(rng, 6)
        m = np.diag(gauss(rng, 6))
        best = np.diag(np.diag(adjoint(u) @ a @ u))
        close(norm(a - u @ best @ adjoint(u), 2) ** 2, norm(a, 2) ** 2 - norm(best, 2) ** 2, "(1.1), the best diagonal")
        at_most(norm(a - u @ best @ adjoint(u), 2), norm(a - u @ m @ adjoint(u), 2), "(1.1), another diagonal")
    # The density of k, in polar coordinates xi = r exp(i angle), integrated by Gauss's rule for r from 0 to 12.
    r, weight = np.polynomial.legendre.leggauss(200)
    r, weight = 6 * (r + 1), 6 * weight
    angle = np.arange(400) * 2 * np.pi / 400
    for z in gauss(rng, 6) * np.array([0.1, 0.5, 1, 1, 2, 3]):
        wave = np.exp(1j * np.outer(r, (np.exp(-1j * angle) * z).real))
        density = -1j * np.exp(-1j * angle) / (2 * np.pi)
        value = (weight * np.exp(-(r**2) / 2)) @ wave @ density * 2 * np.pi / 400
        close(value, k(np.array(z)) * (0.99 if change == "density of k" else 1), "1.2 (b), the density of k", 1e-7)
    close((weight * np.exp(-(r**2) / 2)).sum(), K_0, "1.2 (b), the total variation", 1e-7)
    # (c): the norm of f on the line, by a discrete Fourier transform, and the two integrals behind it.
    x = (np.arange(2**15) - 2**14) * (60 / 2**15)
    dx, e = x[1] - x[0], np.exp(-(x**2) / 2)
    close((x**2 * e**2).sum() * dx, np.pi**0.5 / 2, "1.2 (c), first integral", 1e-7)
    close(((1 + x**2) ** 2 * e**2).sum() * dx, 11 / 4 * np.pi**0.5, "1.2 (c), second integral", 1e-7)
    for small in (1, 0.5, 0.2, 0.05, 1 / 84):
        f = np.minimum(small * abs(x), 1) * e
        total = abs(np.fft.fft(f)).sum() / len(x)
        at_most(2 * total, (13 / 2 * np.pi**0.5) ** 0.5 * small, "1.2 (c), the norm of f")
        z = gauss(rng, 200) * 2
        left = (1 - g(small * z)) * gamma(z)
        fz, gz = (np.minimum(small * abs(t), 1) * np.exp(-(t**2) / 2) for t in (z.real, z.imag))
        close(left, fz * np.exp(-(z.imag**2) / 2) + tau(small * z.real) * np.exp(-(z.real**2) / 2) * gz, "1.2 (c), the splitting")
    at_most((13 / 2 * np.pi**0.5) ** 0.5, 3.4, "1.2 (c), the number K_1")
    # (1.2) for matrices.
    for case in range(60):
        n = int(rng.integers(2, 14))
        d = gauss(rng, n) * 10 ** rng.uniform(-1, 1)
        z, w = d[:, None] - d[None], (np.outer(gauss(rng, n), gauss(rng, n)) if case % 2 else gauss(rng, n, n))
        for p in EXPONENTS:
            size = norm(w, p)
            at_most(norm(gamma(z) * w, p), size, "(1.2) for gamma")
            at_most(norm(k(z) * w, p), (0.3 if change == "K_0" else K_0) * size, "(1.2) for k")
            at_most(norm(g(z) * w, p), size, "(1.2) for g")
            for small in (1, 0.3, 1 / 84):
                at_most(norm((1 - g(small * z)) * gamma(z) * w, p), K_1 * small * size, "(1.2) with (1.3)")


def section_truncation(change: str = "") -> None:
    """1.3 and 1.4."""
    rng = np.random.default_rng(2)

    def turn(x: Array) -> Array:
        return 1j * (np.triu(x, 1) - np.tril(x, -1))

    angles = (np.arange(20000) + 0.5) * 2 * np.pi / 20000
    for z in gauss(rng, 5):
        value = (np.exp(1j * angles) * np.sign((np.exp(-1j * angles) * z).real)).mean() * 2 * np.pi
        close(value, (3 if change == "3 for 4" else 4) * z / abs(z), "1.4, the integral for z/|z|", 1e-3)
    for case in range(60):
        n = int(rng.integers(2, 30))
        index = np.arange(n)
        x = gauss(rng, n, n)
        if case % 3 == 1:  # the matrix 1/(i - j), for which triangular truncation is bad
            x = 1j / np.where(index[:, None] == index, 1, index[:, None] - index)
        hermitian = x + adjoint(x)
        hermitian -= np.diag(np.diag(hermitian))
        y = turn(hermitian)
        both = hermitian @ y + y @ hermitian
        close(np.diag(both), 0 * index, "1.3, zero diagonal")
        close(y @ y, hermitian @ hermitian + (-1 if change == "sign in (1.5)" else 1) * turn(both), "(1.5)")
        d = [gauss(rng, n), index + 0j, rng.integers(0, 3, n) + 1j * rng.integers(0, 2, n)][case % 3 if case % 2 else 0]
        big = np.diag(d)
        for p in EXPONENTS:
            if p >= 2:
                at_most(norm(y, p), H_BOUND[p] * norm(hermitian, p), "1.3, the bound h_p")
            at_most(norm(np.triu(x, 1), p), C_BOUND[p] * norm(x, p), "(1.4)")
            at_most(norm(bracket(adjoint(big), x), p), np.pi**2 * C_BOUND[p] ** 2 * norm(bracket(big, x), p), "(1.6)")


class Scales:
    """Section 2 for a matrix with the singular value decomposition a diag(s) b, sum of s^2 equal to 1."""

    def __init__(self, a: Array, s: Array, b: Array, offset: float, ratio: float = RATIO, everything: bool = False) -> None:
        self.s, self.ratio = s, ratio
        first = int(np.floor(np.log(s.min() / offset) / np.log(ratio))) - 1
        last = int(np.ceil(np.log(s.max() / offset) / np.log(ratio))) + 1
        self.good: list[float] = []
        self.count: dict[float, int] = {}
        self.mu_h: dict[float, float] = {}
        self.y: dict[float, Array] = {}
        for m in range(first, last + 1):
            h = offset * ratio**m
            inside = (s >= h) & (s < ratio * h)
            if self.tail(h) > 0 and (everything or self.tail(h) >= ratio / 2 * self.tail(ratio * h)):
                self.good.append(h)
                self.count[h] = int(inside.sum())
                self.mu_h[h] = h * float(s[inside].sum())
                self.y[h] = h * (a[:, inside] @ b[inside]) if a.size else a
        self.mu = sum(self.mu_h.values())

    def tail(self, h: float) -> float:
        return float(self.s[self.s >= h].sum())


def section_scales(change: str = "") -> None:
    """(2.1) to (2.3), Lemma 1, Lemma 2 and section 3."""
    rng = np.random.default_rng(3)
    none = np.zeros((0, 0))
    for case in range(4000):
        size = int(rng.integers(1, 60))
        s = [10 ** rng.uniform(-9, 0, size), 10 ** (-24 * rng.random(size) ** 2), np.concatenate([np.full(int(4**j), 2.0**-j) for j in range(size % 6 + 1)])][case % 3]
        s = s / np.linalg.norm(s)
        scales = Scales(none, s, none, RATIO ** rng.random(), everything=change == "all scales good")
        for h in scales.good:
            t_h, inside = scales.mu_h[h] / h, s[(s >= h) & (s < RATIO * h)]
            at_most(scales.tail(h), 2 * t_h, "(2.1)")
            at_most(scales.tail(RATIO * h), t_h / (GAMMA - 1), "(2.1)")
            at_most(h * h * len(inside), scales.mu_h[h], "(2.2)")
            at_most(scales.mu_h[h], float((inside**2).sum()), "(2.2)")
            at_most(float((inside**2).sum()), RATIO * scales.mu_h[h], "(2.2)")
        at_most(scales.mu, 1, "(2.2), the sum")
        at_most(1 / (3 * RATIO) * (6 if change == "Lemma 1" else 1), scales.mu, "Lemma 1")
    cases = {"N": 0, "F": 0}
    for case in range(60):
        n = 24
        t = np.triu(gauss(rng, n, n), 1) * 10 ** rng.uniform(-6, 0, n)
        t /= np.linalg.norm(t)
        a, s, b = np.linalg.svd(t)
        keep = s > 1e-13
        a, s, b = a[:, keep], s[keep], b[keep]
        scales = Scales(a, s, b, RATIO ** rng.random())
        d = gauss(rng, n) * 10 ** rng.uniform(-9, 1) + rng.integers(0, 2, n) * (case % 3 == 0)
        z = d[:, None] - d[None]
        near = far = 0.0
        for h in scales.good:
            y, m = scales.y[h], scales.mu_h[h]
            close(inner(y, t), m, "(2.3)")
            for p in EXPONENTS:
                close(norm(y, p), h * scales.count[h] ** (1 / p), "(2.3)")
            x = gauss(rng, n, n) if case % 2 else y
            v, w = random_unitary(rng, n), random_unitary(rng, n)
            at_most(abs(inner(v @ t @ w, x)), 2 * singular(x)[0] * m / h + h * norm(x, 1), "Lemma 2")
            g_h, gamma_h = g(z / (KAPPA_1 * h)), gamma(z / (KAPPA * h))
            f_h = (1 - g_h) * (1 - gamma_h)
            at_most(abs(inner(y, (1 - g_h) * gamma_h * t)), m / 8, "section 3, the middle term")
            close(inner(y, g_h * t), inner(g_h * y, t), "1.2, real multipliers")
            near += inner(y, g_h * t)
            far += inner(y, f_h * t)
        cases["N"] += near >= 0.75 * scales.mu
        cases["F"] += far >= scales.mu / 8
        need(near >= 0.75 * scales.mu or far >= scales.mu / 8, "section 3, (N) or (F)")
    need(min(cases.values()) > 0, "both cases must occur among the examples")


def two_scale_matrix(rng: np.random.Generator, spread: float) -> tuple[Array, Array, float]:
    """(d, T, offset): T strictly upper triangular with two good scales for the constants of the text, d mostly in one small cluster."""
    half = 236
    s = np.concatenate([[1.0], np.full(231, 0.9985), np.full(4, 1e-5)])
    block = (random_unitary(rng, half) * s) @ random_unitary(rng, half)
    t = np.zeros((2 * half, 2 * half), dtype=complex)
    t[:half, half:] = block
    size = float(np.linalg.norm(t))
    offset = (1 - 1e-9) / size  # the largest singular value is one scale, the 231 others lie just below it, in the next one
    d = KAPPA_1 * offset / RATIO * spread * (rng.random(2 * half) + 1j * rng.random(2 * half))
    far = rng.random(2 * half) < 0.04
    return d + far * (3 + 2j), t / size, offset


def section_near(change: str = "") -> None:
    """Section 4: the construction, literally, with the constants of the text."""
    rng = np.random.default_rng(4)
    for spread in (0.3, 0.02):
        d, t, offset = two_scale_matrix(rng, spread)
        n, big = len(d), np.diag(d)
        a, s, b = np.linalg.svd(t)
        keep = s > 1e-13
        scales = Scales(a[:, keep], s[keep], b[keep], offset)
        need(len(scales.good) >= 2, "the example must have two good scales")
        mu, one = scales.mu, np.eye(n)
        z = d[:, None] - d[None]
        near = sum(inner(scales.y[h], g(z / (KAPPA_1 * h)) * t) for h in scales.good)
        need(near >= 0.75 * mu, "the example must be in case (N)")
        taken: list[int] = []
        rotations: list[tuple[float, Array]] = []
        u_all, earlier, v_sum, products = one + 0j, 0, 0.0, 0.0
        for h in sorted(scales.good, reverse=True):
            y, m, n_h, side = scales.y[h], scales.mu_h[h], scales.count[h], KAPPA_1 * h
            v_h, mean, same, cell = -np.inf, inner(y, g(z / side) * t), None, None
            for _ in range(50):
                shift = rng.random(2)
                name = np.floor(d.real / side + shift[0]) + 1j * np.floor(d.imag / side + shift[1])
                equal = name[:, None] == name[None]
                if inner(y, equal * t) > v_h:
                    v_h, same, cell = inner(y, equal * t), equal, name
                if v_h >= mean:
                    break
            at_most(mean, v_h, "4.1, a shift at least as good as the mean")
            if v_h < m / 2:
                continue
            free = np.ones(n)
            free[taken] = 0
            x = u_all * free
            t_j = adjoint(x) @ t @ x
            above = scales.tail(RATIO * h)
            at_most(earlier * RATIO * h, above, "4.2, N L h <= t(Lh)")
            at_most(np.linalg.matrix_rank(x - one, tol=1e-9), 6 * earlier, "4.2, the rank of X - 1")
            at_most(singular(t_j - t).sum(), (0.5 if change == "smaller perturbation" else 28) * above, "4.2, T_j is close to T")
            q = same * t_j
            at_most(0.75 * v_h, inner(y, q), "4.2, (3/4) v_h")
            at_most(9 / 32 * v_h, float((singular(q)[:n_h] ** 2).sum()), "4.2, (9/32) v_h")
            triples = []
            for c in np.unique(cell):
                index = np.flatnonzero(cell == c)
                left, values, right = np.linalg.svd(q[np.ix_(index, index)])
                triples += [(values[i], c, left[:, i], right[i].conj()) for i in range(len(index)) if values[i] > 1e-12]
            triples = sorted(triples, key=lambda item: -item[0])[:n_h]
            u_j, chosen, diagonal = one + 0j, [], 0.0
            for c in np.unique(cell):
                vectors = [w for _, c2, left, right in triples if c2 == c for w in (left, right)]
                if not vectors:
                    continue
                index = np.flatnonzero(cell == c)
                part = q[np.ix_(index, index)]
                span, weights, _ = np.linalg.svd(np.array(vectors).T, full_matrices=False)
                span = span[:, weights > 1e-8]
                small = adjoint(span) @ part @ span
                turned = np.exp(-0.5j * np.angle(np.trace(small @ small))) * small
                hermitian = (turned + adjoint(turned)) / 2
                at_most(norm(small, 2) ** 2 / 2, norm(hermitian, 2) ** 2, "4.2, the Hermitian part")
                basis = span @ np.linalg.eigh(hermitian)[1]
                open_places = [i for i, place in enumerate(index) if place not in set(taken)]
                need(len(open_places) >= basis.shape[1], "4.2, enough free coordinates")
                places = open_places[: basis.shape[1]]
                unit = np.eye(len(index))[:, places]
                # The unitary map of E + E^0 with unit -> basis, by orthonormal bases of the complements of both spaces in E + E^0.
                total, weights, _ = np.linalg.svd(np.hstack([basis, unit]), full_matrices=False)
                total = total[:, weights > 1e-8]
                new, old = (np.linalg.svd(adjoint(total) @ w)[0][:, w.shape[1] :] for w in (basis, unit))
                inside = adjoint(total) @ basis @ adjoint(adjoint(total) @ unit) + new @ adjoint(old)
                u_j[np.ix_(index, index)] += total @ (inside - np.eye(len(inside))) @ adjoint(total)
                chosen += [int(index[i]) for i in places]
                diagonal += sum(abs(np.vdot(w, part @ w)) ** 2 for w in basis.T)
            at_most(9 / 64 * v_h, diagonal, "(4.1)")
            close(u_j @ adjoint(u_j), one, "4.2, U_j is unitary", 1e-8)
            at_most(len(chosen), 2 * n_h, "4.2 (i)")
            at_most(np.linalg.matrix_rank(u_j - one, tol=1e-8), 2 * len(chosen), "4.2 (i)")
            close(u_j * same, u_j, "4.2 (ii)")
            close(u_j[:, taken], one[:, taken], "4.2 (iii)", 1e-8)
            for moved in (adjoint(u_j) @ big @ u_j - big, u_j @ big @ adjoint(u_j) - big):
                values = singular(moved)
                at_most(values[0], (0.03 if change == "smaller cells" else 3) * side, "(4.3)")
                at_most(values.sum(), 12 * side * n_h, "(4.3)")
            rotations.append((h, u_j))
            u_all = u_all @ u_j
            taken += chosen
            earlier += n_h
            v_sum += v_h
            products += diagonal
        need(len(rotations) == 2, "both scales must be used")
        need(len(set(taken)) == len(taken), "4.2, disjoint sets of coordinates")
        turned = np.eye(n) if change == "no rotation" else u_all
        big_g, moved = np.diag(adjoint(turned) @ t @ turned), adjoint(turned) @ big @ turned - big
        if change != "no rotation":
            close((abs(big_g[taken]) ** 2).sum(), products, "4.3, the entries of G", 1e-7)
        at_most(9 / 64 * v_sum, float((abs(big_g) ** 2).sum()), "(4.2)")
        at_most(mu / 4, v_sum, "4.1, the sum over G'")
        at_most(abs(inner(t, turned @ big @ adjoint(turned) - big)), 18 * KAPPA_1 * mu, "(4.4)")
        at_most(float(np.linalg.norm(moved) ** 2), 37 * KAPPA_1**2 * mu, "(4.5)")
        close(2 * inner(big, np.diag(np.diag(moved))), -(np.linalg.norm(moved) ** 2), "4.5, D and C")
        gain = float((abs(np.diag(adjoint(turned) @ (big + t) @ turned)) ** 2 - abs(d) ** 2).sum())
        at_most(mu / 60, gain, "4.5, the gain")
    kappa_1 = Fraction(1, 4000)
    rest = Fraction(3, 4) * Fraction(9, 256) - 5 * 37 * kappa_1**2 - 36 * kappa_1
    need(rest == Fraction(27, 1024) - Fraction(185, 16000000) - Fraction(9, 1000) >= Fraction(1, 60), "4.5, the numbers")
    need(36 + Fraction(72, 449) <= 37 and Fraction(28, 224) == Fraction(1, 8), "(4.5) and 4.2, the numbers")


def section_far(change: str = "") -> None:
    """Section 5, for smaller Gamma and larger kappa, so that small matrices have several good scales. Bounds use the constants of 1.2 to 1.4."""
    rng = np.random.default_rng(5)
    most = 0
    for case in range(18):
        n, ratio, beta = 62, 3.0, float(rng.choice([0.02, 0.2]))
        side, soft = 0.05, float(rng.choice([0.05, 0.5]))
        steps = np.concatenate([[1.0], np.full(5, 0.32), np.full(24, 0.1), [0.001]])
        if case % 3 == 0:
            t = np.triu(gauss(rng, n, n), 1) * np.arange(1, n + 1) ** -0.5
        elif case % 3 == 1:
            t = np.zeros((n, n), dtype=complex)
            t[: n // 2, n // 2 :] = (random_unitary(rng, n // 2) * steps) @ random_unitary(rng, n // 2)
        else:
            t = np.diag(np.append(rng.permutation(np.concatenate([steps, 0 * steps]))[1:], 0)[: n - 1], 1) + 0j
        t /= np.linalg.norm(t)
        a, s, b = np.linalg.svd(t)
        keep = s > 1e-13
        scales = Scales(a[:, keep], s[keep], b[keep], ratio ** rng.random(), ratio)
        most = max(most, len(scales.good))
        d = gauss(rng, n) * 10 ** rng.uniform(-2, 0)
        big, z, one = np.diag(d), d[:, None] - d[None], np.eye(n)
        shapes = [(h, scales.count[h]) for h in scales.good]
        z_h, u_h, c_h, linear = [], [], [], []
        for h, n_h in shapes:
            y = scales.y[h]
            g_h, gamma_h = g(z / (side * h)), gamma(z / (soft * h))
            f_h = (1 - g_h) * (1 - gamma_h)
            k_h = np.where(z == 0, 0, (1 - gamma_h) / np.where(z == 0, 1, z))
            close(k_h, k(z / (soft * h)) / (soft * h), "5.1, k_h")
            whole = k_h * (1 - g_h) * y
            r = whole if change == "no truncation" else np.triu(whole, 1)
            close(bracket(big, np.triu(whole, 1)), np.triu(f_h * y, 1), "5.1, [D,R_h]")
            close(bracket(big, adjoint(r)), -adjoint(bracket(adjoint(big), r)), "5.1, [D,R_h*]")
            z_h.append(beta * (r - adjoint(r)))
            u_h.append(exponential(z_h[-1]))
            c_h.append(adjoint(u_h[-1]) @ big @ u_h[-1] - big)
            linear.append(inner(t, bracket(big, z_h[-1])))
            close(linear[-1], beta * inner(f_h * t, y), "(5.3)")
            for p in EXPONENTS:
                size = n_h ** (1 / p)
                at_most(norm(r, p), 2 * C_BOUND[p] * K_0 / soft * size, "(5.1)")
                at_most(norm(bracket(big, r), p), 4 * C_BOUND[p] * h * size, "(5.1)")
                at_most(norm(bracket(big, adjoint(r)), p), 4 * np.pi**2 * C_BOUND[p] ** 3 * h * size, "(5.1)")
                at_most(norm(u_h[-1] - one, p), norm(z_h[-1], p), "(5.2)")
                at_most(norm(c_h[-1], p), norm(bracket(big, z_h[-1]), p), "(5.2)")
        u = one + 0j
        for step in u_h:
            u = u @ step
        moved = adjoint(u) @ big @ u - big
        total, sum_c = 0 * big, 0.0
        for i in range(len(shapes)):
            w = one + 0j
            for step in u_h[:i] if change == "order" else u_h[i + 1 :]:
                w = w @ step
            total = total + adjoint(w) @ c_h[i] @ w
        close(moved, total, "(5.4)")
        # Lemma 3, steps 1 and 2: the sum of all bounds from Hoelder's inequality is at least the error.
        levels = np.floor(np.log2(s[keep])).astype(int)
        pieces = {int(m): (a[:, keep][:, levels == m] * s[keep][levels == m]) @ b[keep][levels == m] for m in set(levels)}
        masses = {m: float(np.linalg.norm(piece) ** 2) for m, piece in pieces.items()}
        for m, piece in pieces.items():
            for p in EXPONENTS:
                at_most(norm(piece, p), 2 * 2.0**m * (masses[m] * 4.0**-m) ** (1 / p), "5.3, step 2, the norm of T_l")
        bound = 0.0
        for i, (h, n_h) in enumerate(shapes):
            sum_c += norm(c_h[i], 2) ** 2
            for j in range(i, len(shapes)):
                h2, n_2 = shapes[j]
                m_1, m_2 = h * h * n_h, h2 * h2 * n_2
                if j > i:
                    second = norm(c_h[i], 4) * norm(c_h[j], 4 / 3)
                    sum_c += 2 * second
                    close(h * n_h**0.25 * h2 * n_2**0.75, (h / h2) ** 0.5 * m_1**0.25 * m_2**0.75, "5.3, step 4")
                for m, piece in pieces.items():
                    low = 2.0**m <= h2
                    p, r = (8, 4 / 3) if low else (4 / 3, 8)
                    first = bracket(big, z_h[i]) if j == i else c_h[i]
                    last = z_h[j] if j == i else u_h[j] - one
                    bound += (1 if j == i else 2) * norm(piece, p) * norm(first, 8) * norm(last, r)
                    powers = 2.0**m * (masses[m] * 4.0**-m) ** (1 / p) * h * n_h ** (1 / 8) * n_2 ** (1 / r)
                    if low:
                        shown = (2.0**m / h2) ** 0.75 * (h / h2) ** 0.75 * masses[m] ** (1 / 8) * m_1 ** (1 / 8) * m_2**0.75
                    else:
                        shown = (h / 2.0**m) ** 0.5 * (h / h2) ** 0.25 * masses[m] ** 0.75 * m_1 ** (1 / 8) * m_2 ** (1 / 8)
                    close(powers, shown, "(5.5) and (5.6)")
        at_most(abs(inner(t, moved) - sum(linear)), bound, "5.3, steps 1 and 2")
        at_most(float(np.linalg.norm(moved) ** 2), sum_c, "5.3, step 4")
        close(np.linalg.norm(big + t - adjoint(u) @ big @ u) ** 2, 1 - 2 * inner(t, moved) + np.linalg.norm(moved) ** 2, "5.4")
    need(most >= 3, "an example must have three good scales")
    # Step 3: the sums of the weights over two of l, h, h', for the powers of L in the text and for closer ones.
    for ratio in (RATIO, 6.0):
        low_l = 1 if change == "no sum over l" else 1 / (1 - 2**-0.75)
        by_h, root_2, root_h = 1 / (1 - ratio**-0.75), 1 / (1 - 2**-0.5), 1 / (1 - ratio**-0.5)
        level = 2.0 ** np.arange(-60, 61)
        scale = ratio ** np.arange(-int(18 / np.log10(ratio)), int(18 / np.log10(ratio)) + 1.0)
        l_, h_, h2_ = level[:, None, None], scale[None, :, None], scale[None, None, :]
        one_ = np.where((h_ <= h2_) & (l_ <= h2_), (l_ / h2_) ** 0.75 * (h_ / h2_) ** 0.75, 0)
        two_ = np.where((h_ <= h2_) & (l_ > h2_), (h_ / l_) ** 0.5 * (h_ / h2_) ** 0.25, 0)
        for weight, caps in ((one_, (by_h**2, low_l * by_h, low_l * by_h)), (two_, (by_h * root_h, by_h * root_2, by_h * root_2))):
            for axis, cap in enumerate(caps):
                rest = tuple(i for i in range(3) if i != axis)
                at_most(float(weight.sum(axis=rest).max()), cap, "5.3, step 3")
    for mu in (Fraction(1, 1350), Fraction(1)):
        for c in (1, 7):
            beta_ = mu / (24 * c)
            need(-beta_ * mu / 4 + 3 * c * beta_**2 == -(mu**2) / (192 * c), "(5.7)")


def best_diagonal(a: Array, u: Array, sweeps: int = 200) -> float:
    """A large value of the sum of |(U*AU)_ii|^2, by rotations in two coordinates, each the best one of a fine search."""
    b, n = adjoint(u) @ a @ u, len(a)
    value = float((abs(np.diag(b)) ** 2).sum())
    for _ in range(sweeps):
        for i in range(n - 1):
            for j in range(i + 1, n):
                block = b[np.ix_([i, j], [i, j])]
                turn = np.eye(n) + 0j
                turn[np.ix_([i, j], [i, j])] = best_pair(block)
                b = adjoint(turn) @ b @ turn
        new = float((abs(np.diag(b)) ** 2).sum())
        if new < value + 1e-10:
            break
        value = new
    return value


def best_pair(a: Array) -> Array:
    """The unitary 2 x 2 matrix with the largest diagonal part of U*AU, by a grid search that is refined."""
    theta, phi, width = np.pi / 4, 0.0, np.pi / 4
    for _ in range(12):
        th, ph = np.meshgrid(theta + width * np.linspace(-1, 1, 25), phi + 4 * width * np.linspace(-1, 1, 25), indexing="ij")
        u0, u1 = np.cos(th), np.sin(th) * np.exp(1j * ph)
        first = abs(u0) ** 2 * a[0, 0] + abs(u1) ** 2 * a[1, 1] + u0 * u1 * a[0, 1] + u0 * u1.conj() * a[1, 0]
        value = abs(first) ** 2 + abs(np.trace(a) - first) ** 2
        at = np.unravel_index(int(np.argmax(value)), value.shape)
        theta, phi, width = float(th[at]), float(ph[at]), width / 4
    c, s = np.cos(theta), np.sin(theta) * np.exp(1j * phi)
    return np.array([[c, -np.conj(s)], [s, c]])


def departure(a: Array) -> float:
    return float(np.linalg.norm(a) ** 2 - (abs(np.linalg.eigvals(a)) ** 2).sum())


def section_bounds(change: str = "") -> None:
    """Section 7."""
    rng = np.random.default_rng(7)
    for _ in range(40):
        a = gauss(rng, 2, 2) * 10 ** rng.uniform(-1, 1, (2, 2))
        u = best_pair(a)
        distance = np.linalg.norm(a) ** 2 - (abs(np.diag(adjoint(u) @ a @ u)) ** 2).sum()
        close(distance, departure(a) * (0.49 if change == "0.49 for n = 2" else 0.5), "Proposition 2 (a)", 1e-5)
    record = json.loads(Path(__file__).with_name("result.json").read_text())
    w = np.array(record["weights"], dtype=float)
    y = np.array(record["y"]) / record["scale"]
    if change == "smaller y":
        y = 0.97 * y
    n = len(w)
    a = np.zeros((n, n), dtype=complex)
    a[np.arange(n), (np.arange(n) + 1) % n] = w
    close(departure(a), (w**2).sum() - n * np.prod(w**2) ** (1 / n), "7.2, the departure", 1e-6)
    x = abs(rng.normal(size=(200000, n))) * 10 ** rng.uniform(-1, 0, (200000, n))
    x[0] = np.eye(n)[0] + np.eye(n)[n - 1]
    left = ((x * np.roll(x, -1, axis=1)) @ w) ** 2
    need(bool((left <= (x**2 @ y) * (x**2).sum(axis=1) * (1 + 1e-9)).all()), "(7.1)")
    best = max(best_diagonal(a, random_unitary(rng, n), 40) for _ in range(4))
    at_most(best, float(y.sum()), "(7.2)")
    p, q = record["bound"]
    at_most((1 - p / q) * departure(a), float((w**2).sum() - y.sum()), "7.2, the bound")


SECTIONS = {
    "1.1, 1.2": (section_multipliers, ["density of k", "K_0"]),
    "1.3, 1.4": (section_truncation, ["3 for 4", "sign in (1.5)"]),
    "2, 3": (section_scales, ["all scales good", "Lemma 1"]),
    "4": (section_near, ["smaller perturbation", "smaller cells", "no rotation"]),
    "5": (section_far, ["no truncation", "order", "no sum over l"]),
    "7": (section_bounds, ["0.49 for n = 2", "smaller y"]),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: section {name}, {change}: {error}", flush=True)
                else:
                    print(f"FAIL: the wrong variant {change!r} of section {name} was not noticed")
                    return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"FAIL {error}")
                return 1
            print(f"ok: section {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
