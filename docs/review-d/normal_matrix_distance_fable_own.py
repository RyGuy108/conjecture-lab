"""Reviewer's check of problems/normal_matrix_distance/PROOF.md, written from the text of the proof.

Run from the repo root:
    uv run python docs/review-d/normal_matrix_distance_fable_own.py

Nothing is imported from the problem folder and no file is read. The arithmetic of the constants is done with fractions; everything
else is floating point (numpy), so it is evidence for the displayed formulas on examples and no proof. The constants are those of
the text: Gamma = 225, L = 450, kappa_1 = 1/4000, lambda = 1/84, K_1 = 7/2.

Sections of the proof that are followed here: 1.2 (the three functions and (1.3)), 1.3 (Cotlar's identity and the constants),
1.4 (the integral and (1.6)), section 2 (good scales, Lemmas 1 and 2), section 3, section 4 carried out for a matrix with one
good scale, the identities and the sums of section 5, and section 7. Two good scales with the constants of the text need a matrix
of an order above 50000 and are not tried here.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from math import pi, sqrt

import numpy as np

CHECKS = 0
FAILURES = 0
GAMMA, L = 225, 450
KAPPA_1, LAMBDA, K_1 = 1 / 4000, 1 / 84, 3.5
KAPPA = LAMBDA * KAPPA_1
K_0 = sqrt(pi / 2)
H = {2.0: 1.0, 4.0: 1 + sqrt(2)}
H[8.0] = H[4.0] + sqrt(1 + H[4.0] ** 2)
C = {p: 1 + 2 * h for p, h in H.items()}
C[4 / 3] = C[4.0]
PS = (4 / 3, 2.0, 4.0, 8.0)


def report(what: str, good: bool) -> None:
    global CHECKS, FAILURES
    CHECKS += 1
    FAILURES += not good
    print(("ok   " if good else "FAIL ") + what)


def norm(x: np.ndarray, p: float) -> float:
    s = np.linalg.svd(x, compute_uv=False)
    return float(s.max()) if p == np.inf else float((s**p).sum() ** (1 / p))


def inner(x: np.ndarray, y: np.ndarray) -> float:
    """<X, Y> = Re tr(Y* X)."""
    return float(np.real(np.vdot(y, x)))


def upper(x: np.ndarray) -> np.ndarray:
    return np.triu(x, 1)


def differences(d: np.ndarray) -> np.ndarray:
    return d[:, None] - d[None, :]


def tau(x: np.ndarray) -> np.ndarray:
    return np.maximum(1 - np.abs(x), 0)


def gamma(z: np.ndarray) -> np.ndarray:
    return np.exp(-np.abs(z) ** 2 / 2)


def g(z: np.ndarray) -> np.ndarray:
    return tau(z.real) * tau(z.imag)


def k(z: np.ndarray) -> np.ndarray:
    safe = np.where(z == 0, 1, z)
    return np.where(z == 0, 0, (1 - gamma(z)) / safe)


def random_complex(rng: np.random.Generator, *shape: int) -> np.ndarray:
    return rng.standard_normal(shape) + 1j * rng.standard_normal(shape)


def hilbert_like(n: int) -> np.ndarray:
    """The entries 1/(i - j) off the diagonal: the classical matrix on which triangular truncation is large."""
    i = np.arange(n)
    diff = i[:, None] - i[None, :]
    return np.where(diff == 0, 0, 1 / np.where(diff == 0, 1, diff))


# ---------------------------------------------------------------- section 1


def section_1(rng: np.random.Generator) -> None:
    # 1.2 (b): k is the integral of exp(i Re(conj(xi) z)) against the density -i conj(xi) exp(-|xi|^2/2)/(2 pi |xi|^2)
    rho = (np.arange(4000) + 0.5) * (12 / 4000)
    phi = np.arange(720) * (2 * pi / 720)
    worst = 0.0
    for z in (0.3 + 0j, 1 + 2j, -2 + 0.5j, 4j):
        wave = np.exp(1j * rho[:, None] * np.real(np.exp(-1j * phi)[None, :] * z))
        value = (wave * (-1j * np.exp(-1j * phi))[None, :] * np.exp(-rho**2 / 2)[:, None]).sum() * (12 / 4000) * (2 * pi / 720) / (2 * pi)
        worst = max(worst, abs(value - k(np.array([z]))[0]))
    report(f"1.2 (b): k(z) is the integral against the printed density, at four points (largest error {worst:.1e})", worst < 1e-6)
    total = (np.exp(-rho**2 / 2)).sum() * (12 / 4000)
    report("1.2 (b): the total variation of that density is (pi/2)^(1/2)", abs(total - K_0) < 1e-6)

    # (1.3): the two integrals of the proof, and the norm itself from the Fourier transform of f
    x = (np.arange(60000) + 0.5) * (12 / 60000)
    step = 12 / 60000
    good_integrals, good_norm, worst_ratio = True, True, 0.0
    for lam in (1.0, 0.5, 0.1, LAMBDA):
        f = np.minimum(lam * x, 1) * np.exp(-(x**2) / 2)
        derivative = np.where(lam * x < 1, lam * (1 - x**2), -x) * np.exp(-(x**2) / 2)
        n_f, n_d = 2 * (f**2).sum() * step, 2 * (derivative**2).sum() * step
        good_integrals &= n_f <= lam**2 * sqrt(pi) / 2 + 1e-9 and n_d <= 2.75 * lam**2 * sqrt(pi) + 1e-9
        good_integrals &= np.all(np.abs(derivative) <= lam * (1 + x**2) * np.exp(-(x**2) / 2) + 1e-12)
        good_norm &= 2 * sqrt((n_f + n_d) / 2) <= 3.4 * lam
        if lam >= 0.1:
            # ||f||_A = int |F|, F(xi) = (1/pi) int_0^oo f(x) cos(xi x) dx; beyond 300 use |F| <= Var(f')/(2 pi xi^2)
            xs = (np.arange(6000) + 0.5) * (12 / 6000)
            fs = np.minimum(lam * xs, 1) * np.exp(-(xs**2) / 2)
            xi = (np.arange(6000) + 0.5) * (300 / 6000)
            transform = np.array([(fs * np.cos(v * xs)).sum() for v in xi]) * (12 / 6000) / pi
            variation = 2 * lam + 2 * np.abs(np.diff(derivative)).sum() + 2 * (1 / lam) * np.exp(-1 / (2 * lam * lam)) * 2
            a_norm = 2 * np.abs(transform).sum() * (300 / 6000) + variation / (pi * 300)
            worst_ratio = max(worst_ratio, 2 * a_norm / lam)
    report("(1.3): |f'| <= lambda (1 + x^2) e, ||f||^2 <= lambda^2 pi^(1/2)/2 and ||f'||^2 <= (11/4) lambda^2 pi^(1/2), for four lambda", bool(good_integrals))
    report("(1.3): 2 ((||f||^2 + ||f'||^2)/2)^(1/2) <= 3.4 lambda", good_norm)
    report(f"(1.3) itself, from the Fourier transform of f: 2 ||f||_A <= {worst_ratio:.2f} lambda for lambda = 1, 1/2, 1/10", worst_ratio <= 3.5)

    # (1.2) for the functions that are used, on random and on structured matrices
    good = True
    for n in (12, 40):
        d = random_complex(rng, n) * rng.choice([0.2, 1.0, 5.0])
        d[: n // 4] = d[0]
        z = differences(d)
        for x_matrix in (random_complex(rng, n, n), np.ones((n, n)) + 0j, hilbert_like(n) + 0j):
            for symbol, bound in ((gamma(z), 1.0), (k(z), K_0), (g(z), 1.0), ((1 - g(LAMBDA * z)) * gamma(z), K_1 * LAMBDA), ((1 - g(0.5 * z)) * gamma(z), K_1 * 0.5)):
                for p in (1.0, 4 / 3, 2.0, 4.0, 8.0, np.inf):
                    good &= norm(symbol * x_matrix, p) <= bound * norm(x_matrix, p) * (1 + 1e-9)
    report("(1.2) with the norms 1, K_0, 1 and K_1 lambda for gamma, k, g and (1 - g(lambda z)) gamma, six Schatten norms", good)

    # 1.3: Cotlar's identity and the constants
    good, ratio = True, {4.0: 0.0, 8.0: 0.0}
    grows = []
    for n in (20, 100, 400):
        tests = [hilbert_like(n) * 1j]
        if n <= 100:
            for _ in range(4):
                m = random_complex(rng, n, n)
                m = m + m.conj().T
                np.fill_diagonal(m, 0)
                tests.append(m)
        for x_matrix in tests:
            w = upper(x_matrix)
            y = 1j * (w - w.conj().T)
            mixed = x_matrix @ y + y @ x_matrix
            h_mixed = 1j * (upper(mixed) - np.tril(mixed, -1))
            good &= np.abs(y @ y - x_matrix @ x_matrix - h_mixed).max() < 1e-8 * max(1.0, np.abs(x_matrix).max() ** 2 * n)
            for p in (4.0, 8.0):
                ratio[p] = max(ratio[p], norm(y, p) / norm(x_matrix, p))
        grows.append(norm(upper(hilbert_like(n)), np.inf) / norm(hilbert_like(n), np.inf))
    report("(1.5): Y^2 = X^2 + H(XY + YX) for Hermitian X with zero diagonal", bool(good))
    report(f"1.3: ||H(X)||_p / ||X||_p is at most {ratio[4.0]:.2f} (p = 4) and {ratio[8.0]:.2f} (p = 8) on the examples; h_4 <= 2.42, h_8 < 5.1", ratio[4.0] <= H[4.0] and ratio[8.0] <= H[8.0] < 5.1)
    report(f"  the operator norm is rightly left out: for the entries 1/(i - j) the ratio grows, {grows[0]:.2f}, {grows[1]:.2f}, {grows[2]:.2f} for n = 20, 100, 400", grows[0] + 0.3 < grows[1] and grows[1] + 0.3 < grows[2])
    good = True
    for n in (30, 200):
        for x_matrix in (random_complex(rng, n, n), hilbert_like(n) + 0j, np.ones((n, n)) + 0j):
            for p in PS:
                good &= norm(upper(x_matrix), p) <= C[p] * norm(x_matrix, p)
    report("(1.4) with C_p = 1 + 2 h_p for p = 4/3, 2, 4, 8", good)

    # 1.4: the integral, the multiplier with the signs, and (1.6)
    theta = (np.arange(200000) + 0.5) * (2 * pi / 200000)
    worst = max(abs((np.exp(1j * theta) * np.sign(np.real(np.exp(-1j * theta) * z))).sum() * (2 * pi / 200000) - 4 * z / abs(z)) for z in (1 + 0j, -0.3 + 2j, 5 - 1j))
    report("1.4: the integral of exp(i theta) sgn(Re(exp(-i theta) z)) is 4 z/|z|", worst < 1e-3)
    good_sign = good_phase = good_16 = True
    for n, d in ((40, random_complex(rng, 40)), (40, np.exp(2j * pi * np.arange(40) / 40)), (60, np.repeat(random_complex(rng, 20), 3))):
        z = differences(d)
        far = z != 0
        phase = np.where(far, z / np.where(far, np.abs(z), 1), 0)
        for x_matrix in (random_complex(rng, n, n), np.where(far, 1 / np.where(far, z, 1), 0)):
            commutator = z * x_matrix
            for p in PS:
                angle = 0.7
                signs = np.sign(np.real(np.exp(-1j * angle) * d)[:, None] - np.real(np.exp(-1j * angle) * d)[None, :])
                good_sign &= norm(signs * commutator, p) <= 2 * C[p] * norm(commutator, p)
                good_phase &= norm(phase * commutator, p) <= pi * C[p] * norm(commutator, p)
                good_16 &= norm(np.conj(z) * x_matrix, p) <= pi**2 * C[p] ** 2 * norm(commutator, p)
    report("1.4: the matrix of the signs sgn(a_i - a_j) has norm at most 2 C_p, the phases (d_i - d_j)/|d_i - d_j| at most pi C_p", good_sign and good_phase)
    report("(1.6): ||[D*, X]||_p <= pi^2 C_p^2 ||[D, X]||_p", good_16)


# ---------------------------------------------------------------- section 2


def scales_of(s: np.ndarray) -> list[dict]:
    """All scales h = L^m that carry a singular value, with the numbers of section 2."""
    out = []
    m = 0
    while L**m > s.min() / L:
        h = float(L) ** m
        if h <= s.max():
            inside = (s >= h) & (s < L * h)
            t_h, t_above = float(s[s >= h].sum()), float(s[s >= L * h].sum())
            out.append({"h": h, "J": inside, "n": int(inside.sum()), "t": t_h, "t_above": t_above, "t_h": t_h - t_above, "mu": h * (t_h - t_above), "good": t_h > 0 and t_h >= GAMMA * t_above})
        m -= 1
    return out


def section_2(rng: np.random.Generator) -> None:
    good, least, count = True, 1.0, 0
    lists = []
    for _ in range(600):
        number = int(rng.integers(1, 200))
        lists.append(10 ** rng.uniform(-rng.uniform(0.5, 14), 0, number))
    for ratio in (2.0, 21.0, 30.0, 224.0, 225.0, 226.0, 449.0, 450.0, 2000.0):  # many small values against few large ones
        for levels in (2, 3, 4):
            counts = [max(1, int(ratio**j)) for j in range(levels)]
            if sum(counts) <= 200000:
                lists.append(np.concatenate([np.full(c, 0.9 * float(L) ** (-j)) for j, c in enumerate(counts)]))
    for s in lists:
        s = s / sqrt((s**2).sum())
        s = s[s > 0]
        table = scales_of(s)
        mu = 0.0
        covered = 0
        for row in table:
            covered += row["n"]
            squares = float((s[row["J"]] ** 2).sum())
            good &= row["h"] ** 2 * row["n"] <= row["mu"] * (1 + 1e-9) and row["mu"] <= squares * (1 + 1e-9) and squares <= L * row["mu"] * (1 + 1e-9)
            if row["good"]:
                mu += row["mu"]
                good &= row["t"] <= 2 * row["t_h"] and row["t_above"] <= row["t_h"] / (GAMMA - 1) * (1 + 1e-9)
        good &= covered == len(s) and mu <= 1 + 1e-9
        least, count = min(least, mu), count + 1
    report(f"(2.1), (2.2) and the sum of the mu_h <= 1 for {count} lists of singular values", good)
    report(f"Lemma 1: mu >= 1/1350 = 0.00074 (the least mu met is {least:.5f})", least >= 1 / 1350)
    good = True
    for _ in range(40):
        n = 30
        t = upper(random_complex(rng, n, n)) * np.exp(rng.uniform(-6, 0, (n, 1)))
        t /= norm(t, 2.0)
        u, s, vh = np.linalg.svd(t)
        for row in scales_of(s[s > 1e-300]):
            if row["good"]:
                x_matrix = random_complex(rng, n, n)
                q1, q2 = np.linalg.qr(random_complex(rng, n, n))[0], np.linalg.qr(random_complex(rng, n, n))[0]
                good &= abs(inner(q1 @ t @ q2, x_matrix)) <= 2 * norm(x_matrix, np.inf) * row["mu"] / row["h"] + row["h"] * norm(x_matrix, 1.0) + 1e-12
    report("Lemma 2 on random matrices", good)


# ---------------------------------------------------------------- the constants


def constants() -> None:
    good = Fraction(3) * Fraction(7, 2) * Fraction(1, 84) == Fraction(1, 8) and Fraction(28, GAMMA - 1) == Fraction(1, 8)
    good &= Fraction(3, 4) * Fraction(9, 256) - 5 * 37 * Fraction(1, 4000) ** 2 - 36 * Fraction(1, 4000) == Fraction(27, 1024) - Fraction(185, 16000000) - Fraction(9, 1000) >= Fraction(1, 60)
    good &= 4 / sqrt(2) <= 3 and 16 / sqrt(2) <= 12 and 36 + Fraction(72, L - 1) <= 37 and Fraction(3, 4) - Fraction(1, 2) == Fraction(1, 4)
    good &= Fraction(1, 3 * L) == Fraction(1, 1350) and Fraction(GAMMA, L) == Fraction(1, 2) and sqrt(6.5 * sqrt(pi)) < 3.4
    mu, c_0 = Fraction(1, 1350), Fraction(977, 3)
    beta = mu / (24 * c_0)
    good &= 1 - beta * mu / 4 + 3 * c_0 * beta**2 == 1 - mu**2 / (192 * c_0) and 1 - 2 * (beta * mu / 8 - c_0 * beta**2) + c_0 * beta**2 == 1 - beta * mu / 4 + 3 * c_0 * beta**2
    report("the arithmetic of the constants in sections 2 to 6, with fractions", bool(good))


# ---------------------------------------------------------------- sections 3 and 4, one good scale


def clustered_example(rng: np.random.Generator, clusters: int, size: int, cross: float, spread: float):
    """D + T with ||T||_2 = 1: the eigenvalues in clusters far apart, T mostly between eigenvalues of the same cluster."""
    n = clusters * size
    side = KAPPA_1 / L
    centres = (rng.permutation(clusters) + 1j * rng.permutation(clusters)) * 40 * side
    d = np.repeat(centres, size) + spread * side * random_complex(rng, n)
    order = rng.permutation(n)
    d = d[order]
    same = np.repeat(np.arange(clusters), size)[order]
    t = upper(random_complex(rng, n, n)) * np.where(same[:, None] == same[None, :], 1.0, cross)
    return d, t / norm(t, 2.0)


def one_scale(d: np.ndarray, t: np.ndarray):
    u, s, vh = np.linalg.svd(t)
    keep = s > 1e-13
    table = [row for row in scales_of(s[keep]) if row["good"]]
    if len(table) != 1:
        return None
    row = table[0]
    index = np.flatnonzero(keep)[row["J"]]
    y = row["h"] * (u[:, index] @ vh[index, :])
    return row, y


def section_3_and_4(rng: np.random.Generator) -> None:
    three = four_structure = four_bounds = gain = True
    cases_n = cases_f = runs = 0
    for trial in range(8):
        cross, spread = ((1e-3, 0.05), (0.3, 0.05), (1.0, 0.05), (1e-3, 2.0))[trial % 4]
        d, t = clustered_example(rng, 6, 7, cross, spread)
        n = len(d)
        found = one_scale(d, t)
        if found is None:
            continue
        row, y = found
        h, mu, n_h = row["h"], row["mu"], row["n"]
        z = differences(d)
        g_h, gamma_h = g(z / (KAPPA_1 * h)), gamma(z / (KAPPA * h))
        near, middle, far = inner(y, g_h * t), inner(y, (1 - g_h) * gamma_h * t), inner(y, (1 - g_h) * (1 - gamma_h) * t)
        three &= abs(near + middle + far - mu) < 1e-10 and abs(inner(y, t) - mu) < 1e-10 and abs(middle) <= mu / 8
        three &= near >= 0.75 * mu or far >= mu / 8
        cases_f += far >= mu / 8
        if near < 0.75 * mu:
            continue
        cases_n += 1
        # 4.1: a shift of the grid for which <Y_h, Pi(T)> is at least the mean
        side = KAPPA_1 * h
        best = None
        for _ in range(60):
            shift = rng.uniform(0, side, 2)
            cell = np.floor((d.real - shift[0]) / side) * 100003 + np.floor((d.imag - shift[1]) / side)
            value = inner(y, np.where(cell[:, None] == cell[None, :], t, 0))
            if best is None or value > best[0]:
                best = (value, cell)
        v_h, cell = best
        if v_h < near - 1e-12 or v_h < mu / 2:
            continue
        runs += 1
        # 4.2 for j = 1 (K is empty and T_1 = T)
        q = np.where(cell[:, None] == cell[None, :], t, 0)
        four_bounds &= h * np.linalg.svd(q, compute_uv=False)[:n_h].sum() >= inner(y, q) - 1e-12
        triples = []
        for a in np.unique(cell):
            members = np.flatnonzero(cell == a)
            ua, sa, vha = np.linalg.svd(q[np.ix_(members, members)])
            triples += [(sa[i], a, ua[:, i], vha[i, :].conj()) for i in range(len(sa)) if sa[i] > 1e-13]
        triples.sort(key=lambda item: -item[0])
        chosen = triples[:n_h]
        four_bounds &= sum(item[0] ** 2 for item in chosen) >= 9 / 32 * v_h
        unitary = np.eye(n, dtype=complex)
        picked: list[int] = []
        basis_vectors = []
        total_dimension = 0
        for a in {item[1] for item in chosen}:
            members = np.flatnonzero(cell == a)
            vectors = np.array([v for item in chosen if item[1] == a for v in (item[2], item[3])]).T
            left, values, _ = np.linalg.svd(vectors, full_matrices=False)
            e_a = left[:, values > 1e-10]  # an orthonormal basis of E_a, in the coordinates of the cell
            r = e_a.shape[1]
            total_dimension += r
            q_a = e_a.conj().T @ q[np.ix_(members, members)] @ e_a
            trace = np.trace(q_a @ q_a)
            w = np.exp(-0.5j * np.angle(trace)) if abs(trace) > 0 else 1.0
            _, eigenvectors = np.linalg.eigh((w * q_a + (w * q_a).conj().T) / 2)
            new = e_a @ eigenvectors  # the basis of (4.1)
            old = np.eye(len(members), dtype=complex)[:, :r]  # the first r coordinates of the cell
            frame = np.linalg.svd(np.hstack([old, new]), full_matrices=False)
            f_a = frame[0][:, frame[1] > 1e-10]  # an orthonormal basis of E_a + E^0_a
            from_, to = f_a.conj().T @ old, f_a.conj().T @ new
            full_from = np.linalg.svd(from_, full_matrices=True)[0]
            full_to = np.linalg.svd(to, full_matrices=True)[0]
            rest_from, rest_to = full_from[:, r:], full_to[:, r:]
            rotation = to @ from_.conj().T + rest_to @ rest_from.conj().T
            block = np.eye(len(members), dtype=complex) + f_a @ (rotation - np.eye(f_a.shape[1])) @ f_a.conj().T
            unitary[np.ix_(members, members)] = block
            picked += list(members[:r])
            for column in range(r):
                vector = np.zeros(n, dtype=complex)
                vector[members] = new[:, column]
                basis_vectors.append(vector)
        four_structure &= np.abs(unitary.conj().T @ unitary - np.eye(n)).max() < 1e-10 and total_dimension <= 2 * n_h
        four_structure &= np.linalg.matrix_rank(unitary - np.eye(n), tol=1e-9) <= 2 * len(picked) <= 4 * n_h
        four_structure &= all(np.abs(unitary[:, i] - vector).max() < 1e-9 for i, vector in zip(picked, basis_vectors))
        four_structure &= np.abs(np.where(cell[:, None] == cell[None, :], 0, unitary)).max() == 0
        diagonal = np.array([np.vdot(vector, t @ vector) for vector in basis_vectors])
        four_bounds &= (np.abs(diagonal) ** 2).sum() >= 9 / 64 * v_h
        moved = unitary.conj().T @ t @ unitary
        g_diag = np.diag(moved)
        four_bounds &= np.abs(g_diag[picked] - diagonal).max() < 1e-10 and (np.abs(g_diag) ** 2).sum() >= 9 / 64 * v_h
        dm = np.diag(d)
        c_matrix, c_dash = unitary.conj().T @ dm @ unitary - dm, unitary @ dm @ unitary.conj().T - dm
        for matrix in (c_matrix, c_dash):
            four_bounds &= norm(matrix, np.inf) <= 3 * KAPPA_1 * h and norm(matrix, 1.0) <= 12 * KAPPA_1 * h * n_h
        four_bounds &= abs(inner(t, c_dash)) <= 18 * KAPPA_1 * mu and norm(c_matrix, 2.0) ** 2 <= 37 * KAPPA_1**2 * mu
        new_diagonal = np.diag(unitary.conj().T @ (dm + t) @ unitary)
        difference = (np.abs(new_diagonal) ** 2).sum() - (np.abs(d) ** 2).sum()
        lower = 0.75 * (np.abs(g_diag) ** 2).sum() - 5 * norm(c_matrix, 2.0) ** 2 - 36 * KAPPA_1 * mu
        gain &= difference >= lower - 1e-12 and (v_h < mu / 4 or difference >= mu / 60)
    report(f"section 3: the three parts add up to mu_h, the middle one is at most mu_h/8, and (N) or (F) holds (8 matrices, (F) in {cases_f})", three and cases_f > 0)
    report(f"4.2 for one good scale, {runs} matrices in case (N): U_1 is unitary, keeps the cells, maps the chosen e_i to the basis, and (i) holds", four_structure and runs >= 2)
    report("4.2 to 4.4: the sums of singular values, (4.1), (4.2), (4.3), (4.4), (4.5)", bool(four_bounds))
    report("4.5: the gain ||diag(U*AU)||^2 - ||D||^2 >= (3/4)||G||^2 - 5||C||^2 - 36 kappa_1 mu, and >= mu/60", bool(gain))


# ---------------------------------------------------------------- section 5


def exponential(z: np.ndarray) -> np.ndarray:
    values, vectors = np.linalg.eigh(-1j * z)
    return (vectors * np.exp(1j * values)) @ vectors.conj().T


def section_5(rng: np.random.Generator) -> None:
    identity_r = bounds = main = True
    for trial in range(4):
        d, t = clustered_example(rng, 6, 6, 1.0, (0.05, 2.0)[trial % 2])
        found = one_scale(d, t)
        if found is None:
            continue
        row, y = found
        h, n_h = row["h"], row["n"]
        z = differences(d)
        g_h, gamma_h = g(z / (KAPPA_1 * h)), gamma(z / (KAPPA * h))
        k_h = k(z / (KAPPA * h)) / (KAPPA * h)
        f_h = (1 - g_h) * (1 - gamma_h)
        r = upper(k_h * (1 - g_h) * y)
        identity_r &= np.abs(z * r - upper(f_h * y)).max() < 1e-12
        beta = 1e-3
        z_h = beta * (r - r.conj().T)
        u_h = exponential(z_h)
        dm = np.diag(d)
        c_h, commutator = u_h.conj().T @ dm @ u_h - dm, dm @ z_h - z_h @ dm
        for p in PS:
            bounds &= norm(r, p) <= C[p] * (K_0 / KAPPA) * 2 * n_h ** (1 / p) and norm(z * r, p) <= 4 * C[p] * h * n_h ** (1 / p)
            bounds &= abs(norm(z * r.conj().T, p) - norm(np.conj(z) * r, p)) < 1e-9 * h and norm(np.conj(z) * r, p) <= pi**2 * C[p] ** 2 * norm(z * r, p)
            bounds &= norm(u_h - np.eye(len(d)), p) <= norm(z_h, p) * (1 + 1e-9) and norm(c_h, p) <= norm(commutator, p) * (1 + 1e-9)
        main &= abs(inner(t, commutator) - beta * inner(f_h * t, y)) < 1e-12 and abs(inner(t, dm @ r.conj().T - r.conj().T @ dm)) < 1e-14
    report("5.1: [D, R_h] = Delta(f_h o Y_h)", bool(identity_r))
    report("(5.1) and (5.2) with the constants of section 1, for p = 4/3, 2, 4, 8", bool(bounds))
    report("(5.3): <T, [D, Z_h]> = beta <f_h o T, Y_h>", bool(main))

    # (5.4), the step U'* B U' - B = U'* [B, U' - 1], and the formula for C_h - [D, Z_h], for small matrices
    n = 7
    dm = np.diag(random_complex(rng, n))
    zs = []
    for _ in range(3):
        m = 0.3 * random_complex(rng, n, n)
        zs.append(m - m.conj().T)
    us = [exponential(m) for m in zs]
    cs = [u.conj().T @ dm @ u - dm for u in us]
    product = us[0] @ us[1] @ us[2]
    w = [us[1] @ us[2], us[2], np.eye(n)]
    order = np.abs(product.conj().T @ dm @ product - dm - sum(w[i].conj().T @ cs[i] @ w[i] for i in range(3))).max() < 1e-12
    b = w[2] @ cs[0]
    order &= np.abs(us[1].conj().T @ b @ us[1] - b - us[1].conj().T @ (b @ (us[1] - np.eye(n)) - (us[1] - np.eye(n)) @ b)).max() < 1e-12
    report("(5.4) for three factors, and U'* B U' - B = U'* [B, U' - 1]", bool(order))
    commutator = dm @ zs[0] - zs[0] @ dm
    double = commutator @ zs[0] - zs[0] @ commutator
    steps = 60
    total = np.zeros((n, n), dtype=complex)
    for a in range(steps):
        s_value = (a + 0.5) / steps
        for c in range(steps):
            r_value = (c + 0.5) / steps * s_value
            e = exponential(r_value * zs[0])
            total += e.conj().T @ double @ e * (s_value / steps) / steps
    report("step 1 of Lemma 3: C_h - [D, Z_h] is the double integral of exp(-rZ) [[D, Z], Z] exp(rZ)", np.abs(cs[0] - commutator - total).max() < 1e-3 * np.abs(double).max())

    # steps 2 and 3: the powers in (5.5) and (5.6), and the sums of the weights
    powers = True
    for _ in range(200):
        two_l, h, h_dash, m_l, big_h, big_dash = np.exp(rng.uniform(-8, 0, 6))
        n_h, n_dash, count = big_h / h**2, big_dash / h_dash**2, m_l / two_l**2
        first = (2 * two_l * count ** (1 / 8)) * (h * n_h ** (1 / 8)) * n_dash ** (3 / 4)
        second = (2 * two_l * count ** (3 / 4)) * (h * n_h ** (1 / 8)) * n_dash ** (1 / 8)
        powers &= abs(first / (2 * (two_l / h_dash) ** 0.75 * (h / h_dash) ** 0.75 * m_l ** (1 / 8) * big_h ** (1 / 8) * big_dash ** 0.75) - 1) < 1e-9
        powers &= abs(second / (2 * (h / two_l) ** 0.5 * (h / h_dash) ** 0.25 * m_l ** 0.75 * big_h ** (1 / 8) * big_dash ** (1 / 8)) - 1) < 1e-9
    report("step 2: the three norms multiply to the weights of (5.5) and (5.6)", bool(powers))
    exponents = np.arange(-14, 1)  # the scales L^m
    logs = np.arange(-130, 1)  # the numbers 2^l
    scale = float(L) ** exponents
    two = 2.0**logs
    first = np.zeros((len(logs), len(scale), len(scale)))
    second = np.zeros_like(first)
    for a, x in enumerate(two):
        for b, h in enumerate(scale):
            for c, h_dash in enumerate(scale):
                if h <= h_dash and x <= h_dash:
                    first[a, b, c] = (x / h_dash) ** 0.75 * (h / h_dash) ** 0.75
                if h <= h_dash < x:
                    second[a, b, c] = (h / x) ** 0.5 * (h / h_dash) ** 0.25
    largest = max(float(weights.sum(axis=axes).max()) for weights in (first, second) for axes in ((1, 2), (0, 2), (0, 1)))
    report(f"step 3: for each fixed l, h or h' the sum of each weight over the other two is at most {largest:.2f}", largest < 10)
    root = max(sum((h / h_dash) ** 0.5 for h in scale if h < h_dash) for h_dash in scale)
    report("step 4 and (4.5): the sums of (h/h')^(1/2) and of h/h' over the smaller scale are at most 1/(L^(1/2) - 1) and 1/(L - 1)", root <= (1 + 1e-12) / (sqrt(L) - 1) and max(sum(h / h_dash for h in scale if h < h_dash) for h_dash in scale) <= (1 + 1e-12) / (L - 1))


# ---------------------------------------------------------------- section 7


def best_diagonal(a: np.ndarray, rng: np.random.Generator, starts: int, steps: int) -> float:
    """A lower bound for the maximum of ||diag(U*AU)||_2^2 over unitary U, by ascent from random starts."""
    n = len(a)
    best = 0.0
    for _ in range(starts):
        u = np.linalg.qr(random_complex(rng, n, n))[0]
        size = 0.5
        value = (np.abs(np.diag(u.conj().T @ a @ u)) ** 2).sum()
        for _ in range(steps):
            b = u.conj().T @ a @ u
            lam = np.diag(np.diag(b))
            m = lam.conj() @ b - b @ lam.conj()
            direction = (m.conj().T - m) / 2
            while size > 1e-12:
                trial = u @ exponential(size * direction)
                new = (np.abs(np.diag(trial.conj().T @ a @ trial)) ** 2).sum()
                if new > value:
                    u, value, size = trial, new, size * 1.5
                    break
                size /= 2
            else:
                break
        best = max(best, float(value))
    return best


def section_7(rng: np.random.Generator) -> None:
    pauli = [np.array([[0, 1], [1, 0]], dtype=complex), np.array([[0, -1j], [1j, 0]]), np.array([[1, 0], [0, -1]], dtype=complex)]
    formula = searched = True
    for trial in range(60):
        a = random_complex(rng, 2, 2)
        if trial % 5 == 0:
            a = np.triu(a)
        eigenvalues = np.linalg.eigvals(a)
        dep = norm(a, 2.0) ** 2 - (np.abs(eigenvalues) ** 2).sum()
        centred = a - np.trace(a) / 2 * np.eye(2)
        x = np.array([np.trace(centred @ s) / 2 for s in pauli])
        p, q = sorted(np.linalg.eigvalsh(np.outer(x.real, x.real) + np.outer(x.imag, x.imag)))[::-1][:2]
        formula &= abs(2 * q - dep / 2) < 1e-9 and abs(abs(x @ x) - (p - q)) < 1e-9 and abs(norm(centred, 2.0) ** 2 - 2 * (p + q)) < 1e-9
        if trial < 12:
            searched &= abs(norm(a, 2.0) ** 2 - best_diagonal(a, rng, 6, 300) - dep / 2) < 1e-6
    report("7.1: dist(A)^2 = 2q = dep(A)^2/2 by the formulas, for 60 matrices of order 2", bool(formula))
    report("7.1: the same against a search for the best basis, 12 matrices", bool(searched))
    w = np.array([1, 1, 1, 1, 4.0])
    a = np.zeros((5, 5), dtype=complex)
    for i in range(5):
        a[i, (i + 1) % 5] = w[i]
    eigenvalues = np.linalg.eigvals(a)
    dep = 20 - 5 * 16**0.2
    good = np.abs(np.abs(eigenvalues) ** 2 - 16**0.2).max() < 1e-9 and np.abs(np.linalg.matrix_power(a, 5) - 4 * np.eye(5)).max() < 1e-9 and abs(dep - 11.2945) < 1e-4
    report("7.2: A^5 = 4, |lambda|^2 = 16^(1/5) and dep(A)^2 = 11.29...", bool(good))
    found = best_diagonal(a, rng, 40, 2000)
    report(f"7.2: the best basis found has the sum {found:.4f}; it is below Y = 12.9012, so dist(A)^2/dep(A)^2 lies between 0.625 and {(20 - found) / dep:.4f}", 12.5 < found <= 12.9012 and (20 - 12.9012) / dep >= 0.625)
    good = True
    for _ in range(200):
        u = np.linalg.qr(random_complex(rng, 5, 5))[0]
        for column in range(5):
            good &= abs(np.vdot(u[:, column], a @ u[:, column])) <= (w * np.abs(u[:, column]) * np.abs(np.roll(u[:, column], -1))).sum() + 1e-12
    report("7.2: |<Au, u>| <= sum w_i |u_i| |u_(i+1)|", good)


def main() -> int:
    rng = np.random.default_rng(20261228)
    section_1(rng)
    section_2(rng)
    constants()
    section_3_and_4(rng)
    section_5(rng)
    section_7(rng)
    print(f"checks: {CHECKS}, failures: {FAILURES}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
