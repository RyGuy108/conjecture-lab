"""Test the statements and displayed formulas of PROOF_LOWFIELD.md on actual states. Not a proof. Run by check_lemmas.py.

As there: PRINTED holds the formulas and numbers of the text, copied by hand, and they appear only as the claimed side of a comparison.
The other side is computed from the definitions: the graph and the group from the coordinates of the icosahedron, energies by
summing over edges, class minima by minimizing over explicit states from random starts, derivatives by difference quotients.
Critical points are found by Newton's method on a Lagrangian whose gradient is itself compared with difference quotients. CONTROLS
holds a wrong version of each entry. Nothing in single_jump/ is used, except the T records, read to pick points in the tube.
"""

from __future__ import annotations

import gzip
from collections.abc import Callable
from functools import cache
from itertools import combinations_with_replacement, permutations
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
R5 = 5**0.5
PHI = (1 + R5) / 2
Z = np.array([0.0, 0.0, 1.0])
LAYERS = 4

# The formulas of PROOF_LOWFIELD.md -----------------------------------------------------------------------------------------

J = np.array([[0, 1, 2, 2], [1, 2, 0, 2], [2, 0, 2, 1], [2, 2, 1, 0]], float)
K = np.array([[0, -1, -1, 1], [-1, -1, 0, -1], [-1, 0, -1, -1], [1, -1, -1, 0]], float)


def energy_of_angles(h: float, t: np.ndarray, factor: float = 1.5) -> float:
    c, s = np.cos(t), np.sin(t)
    return factor * (c @ J @ c + s @ K @ s) - 3 * h * c.sum()


def swapped(x: np.ndarray, i: int, j: int) -> np.ndarray:
    x = x.copy()
    x[i], x[j] = x[j].copy(), x[i].copy()
    return x


# name: (the formula or number as printed, a wrong version)
ENTRIES: dict = {
    # section 1
    "neighbour product": (-1 / R5, 1 / R5),
    "eigenvalue of N": (-R5, R5),
    "eigenvalues": ({5: 1, R5: 3, -1: 5, -R5: 3}, {5: 1, R5: 3, -1: 4, -R5: 4}),
    "third mirror": ((PHI**2, PHI, -1), (PHI, PHI**2, -1)),
    "chamber": (lambda u, w, t: (u >= 0) & (w >= 0) & (u * PHI**2 + w * PHI <= t),
                lambda u, w, t: (u >= 0) & (w >= 0) & (u * PHI + w * PHI**2 <= t)),
    "mirror cosines": ((0, -PHI / 2, -1 / 2), (0, -1 / 2, -PHI / 2)),
    "e3": ((PHI**-2, 0, 1), (PHI**-1, 0, 1)),
    "five-fold corner": (1 / PHI, 1 / PHI**2),
    "J": (J, swapped(J, 0, 1)),
    "K": (K, -K),
    "4-theta energy": (energy_of_angles, lambda h, t: energy_of_angles(h, t, 0.5)),
    "4-theta M": (lambda t: 3 * np.cos(t).sum(), lambda t: np.cos(t).sum()),
    "alpha bound": (9, 5),
    # Lemma L2
    "D_L": (lambda trace, least: -trace / 2 + least, lambda trace, least: -trace + least),
    "L2 difference": (lambda x, y, z: (x + y + z) / 2, lambda x, y, z: (x + y - z) / 2),
    # section 2
    "psi": (lambda yCy, qy, kappa, b, lin, trace, U: yCy / 2 + b / 4 * qy + kappa * b**2 / 32 - lin - trace / 2 - U,
            lambda yCy, qy, kappa, b, lin, trace, U: yCy / 2 + b / 4 * qy + kappa * b**2 / 16 - lin - trace / 2 - U),
    "tangent": (lambda b, bc: 2 * b * bc - bc**2, lambda b, bc: 2 * b * bc + bc**2),
    "p'": (lambda y, dmy, ms: y - dmy / 4 * ms, lambda y, dmy, ms: y - dmy / 2 * ms),
    "HX": (1485 / 512, 1495 / 512),
    "TOP": (24069 / 8192, 24060 / 8192),
    "U": (lambda F, M, h, hc: F - (h - hc) * M, lambda F, M, h, hc: F + (h - hc) * M),
    "L4 margin": (0.0036, 0.0034),
    "L4 value": (0.0034943, 0.0034843),
    "kappa'": (lambda b, bc, k1, k: k1 * (2 * b * bc - bc**2) - (k1 - k) * b**2,
               lambda b, bc, k1, k: k1 * (2 * b * bc - bc**2) + (k1 - k) * b**2),
    "V bounds": ((1.92, 15.8, 22, 70), (1.72, 15.8, 22, 70)),
    # section 3
    "gradient": (1, -1),  # the sign of the om terms in the first two equations of a zero
    "tau": (3 / 8, 0),
    "p.Cp": (lambda p1, C, m, x, y, tau: p1 @ (C + tau * (np.outer(m, m) + np.outer(x, x) + np.outer(y, y))) @ p1,
             lambda p1, C, m, x, y, tau: p1 @ (C + tau * (np.outer(m, m) + np.outer(x, x) + np.eye(12))) @ p1),
    "Phi'": (lambda n3: -n3, lambda n3: n3),
    "Phi''": (lambda entry: -entry, lambda entry: entry),
    "Cramer": (lambda minor, full: -minor / full, lambda minor, full: minor / full),
    "error of (c)": (lambda rho, tau: rho * (1 + tau * (48 + 24 * rho)), lambda rho, tau: rho * tau * (4 + 24 * rho)),
    # section 4
    "start of the family": (lambda c, e: c / np.linalg.norm(e), lambda c, e: c),
    "L8": (lambda dHd, cubic: -dHd / 2 - 2 * cubic, lambda dHd, cubic: -dHd / 2 - cubic),
    "E(0)": (-6 * R5, -6.01 * R5),
    "alpha_0(0,e)": (lambda e: 4 * np.linalg.norm(e), lambda e: 4 * np.linalg.norm(e) ** 2),
    "second variation": (lambda A, d: np.trace(d.T @ (A + R5 * np.eye(12)) @ d) / 2,
                         lambda A, d: np.trace(d.T @ (A + np.eye(12)) @ d) / 2),
    "dP": (lambda B: 4 * B.T, lambda B: 4 * B),
    "invariants": ((2, 6, 10), (2, 4, 10)),
    "power of h": (6, 4),
    "alpha_0 above": (2.7, 2.8),
    "dF/de": (lambda n1, n2, dx, dy: n1 * dx + n2 * dy, lambda n1, n2, dx, dy: n1 * dx - n2 * dy),
    # section 6
    "a_0": (lambda R: (R[0, 0] + R[1, 1]) / 2, lambda R: R[0, 0]),
    "k": (lambda R: 2 * (R[0, 2] - 1j * R[1, 2]), lambda R: 2 * (R[0, 2] + 1j * R[1, 2])),
    "l": (lambda R: (R[0, 0] - R[1, 1]) / 2 - 1j * R[0, 1], lambda R: (R[0, 0] - R[1, 1]) / 2 + 1j * R[0, 1]),
    # section 7
    "M_3'": ((1.524, 2.273), (1.534, 2.273)),
    "h*": ((2.93806899745, 2.93806899747), (2.93806899755, 2.93806899757)),
    "M_3(h*)": ((4.71461490, 4.71461491), (4.71461491, 4.71461492)),
    "mu(h*)": ((5.10783815, 5.10783816), (5.10783816, 5.10783817)),
    "size of the jump": ((0.39322324, 0.39322325), (0.39322325, 0.39322326)),
    "mu": (lambda h: 2 + 10 * (h - 1) / (4 + R5), lambda h: 2 + 10 * h / (4 + R5)),
    "E_u": (lambda h: -5 * R5 - 2 * h - 5 * (h - 1) ** 2 / (4 + R5), lambda h: -5 * R5 - 2 * h - 5 * h**2 / (4 + R5)),
}
PRINTED: dict = {f"L {name}": pair[0] for name, pair in ENTRIES.items()}
CONTROLS: dict = {f"L {name}": pair[1] for name, pair in ENTRIES.items()}


# Objects from the definitions ----------------------------------------------------------------------------------------------


@cache
def vertices() -> np.ndarray:
    """N: the cyclic shifts of (0, +-1, +-phi), as unit vectors."""
    return np.array([np.roll([0, a, b * PHI], k) for k in range(3) for a in (-1, 1) for b in (-1, 1)]) / (PHI**2 + 1) ** 0.5


@cache
def edges() -> tuple[tuple[int, int], ...]:
    """An icosahedron graph on these labels: v is joined to the five vertices nearest to its antipode -N_v."""
    N = vertices()
    far = {(u, v) for u in range(12) for v in np.argsort(N @ N[u])[1:6].tolist()}
    return tuple(sorted((u, v) for u, v in far if u < v))


@cache
def adjacency() -> np.ndarray:
    a = np.zeros((12, 12))
    for u, v in edges():
        a[u, v] = a[v, u] = 1
    return a


@cache
def group() -> np.ndarray:
    """The orthogonal 3 x 3 matrices that permute the N_v, found by trying the images of three independent vertices."""
    N = vertices()
    base = np.linalg.inv(N[[0, 1, 4]].T)
    out = []
    for images in permutations(range(12), 3):
        g = N[list(images)].T @ base
        if abs(g @ g.T - np.eye(3)).max() < 1e-9 and abs((N @ g.T) @ N.T - 1).min(1).max() < 1e-9:
            out.append(g)
    return np.array(out)


def moved(s: np.ndarray, g: np.ndarray) -> np.ndarray:
    """The state s' with s'_{pi v} = s_v, where N_{pi v} = g N_v."""
    N = vertices()
    to = np.argmax((N @ g.T) @ N.T, axis=1)
    out = np.empty_like(s)
    out[to] = s
    return out


def energy(s: np.ndarray, h: object) -> np.ndarray:
    return sum((s[..., u, :] * s[..., v, :]).sum(-1) for u, v in edges()) - h * s[..., 2].sum(-1)


def unit(x: np.ndarray) -> np.ndarray:
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def axis(u: float, w: float) -> np.ndarray:
    return np.array([u, w, 1.0])


@cache
def points_of_triangle(count: int = 12, seed: int = 1) -> list[np.ndarray]:
    """The three corners of D, and random points inside, from the corners themselves (2-, 3- and 5-fold axes)."""
    corners = np.array([[0, 0], [PHI**-2, 0], [0, 1 / PHI]])
    weights = np.random.default_rng(seed).dirichlet([1, 1, 1], count)
    return [axis(*p) for p in [*corners, *(weights @ corners)]]


def class_states(e: np.ndarray, count: int, alpha: float | None = None, seed: int = 2) -> np.ndarray:
    """Random states with m.x = m.y = 0, and with m.z = alpha if alpha is given, by alternating projection."""
    m = vertices() @ e
    n = 2 if alpha is None else 3
    aim = np.array([0, 0, alpha or 0.0])[:n]
    s = unit(np.random.default_rng(seed).normal(size=(count, 12, 3)))
    for _ in range(600):
        s[..., :n] -= m[:, None] * ((np.einsum("v,nvi->ni", m, s[..., :n]) - aim) / (m @ m))[:, None, :]
        s = unit(s)
    return s[abs(np.einsum("v,nvi->ni", m, s[..., :n]) - aim).max(1) < 1e-10]


@cache
def class_minimum(h: float, point: tuple[float, float], alpha: float | None, starts: int = 12, seed: int = 3) -> np.ndarray:
    """States of low energy in C(e), with m.z = alpha if alpha is given, from random starts: an augmented Lagrangian, one spin
    at a time. The constraints hold to about 1e-7. The best state comes first."""
    m = vertices() @ axis(*point)
    n = 2 if alpha is None else 3
    aim = np.array([0, 0, alpha or 0.0])[:n]
    s = unit(np.random.default_rng(seed).normal(size=(starts, 12, 3)))
    price = np.zeros((starts, n))
    near = [np.flatnonzero(adjacency()[v]) for v in range(12)]
    weight = 2.0
    for sweep in range(900):
        for v in range(12):
            force = -s[:, near[v]].sum(1)
            force[:, 2] += h
            rest = np.einsum("v,nvi->ni", m, s[..., :n]) - m[v] * s[:, v, :n] - aim
            force[:, :n] -= m[v] * (price + weight * rest)
            s[:, v] = unit(force)
        if sweep % 3 == 2:
            price += weight * (np.einsum("v,nvi->ni", m, s[..., :n]) - aim)
    miss = abs(np.einsum("v,nvi->ni", m, s[..., :n]) - aim).max(1)
    s = s[miss < 1e-6]
    return s[np.argsort(energy(s, h))]


# The Lagrangian of a class. X = (x, y, z, lam, n1, n2, n3, om); system 2 keeps n3 = 0 ------------------------------------------


def lagrangian(X: np.ndarray, h: float, m: np.ndarray, alpha: float, hat: np.ndarray) -> float:
    x, y, z, lam = X[:12], X[12:24], X[24:36], X[36:48]
    n1, n2, n3, om = X[48:]
    s = np.array([x, y, z]).T
    return (sum(s[u] @ s[v] for u, v in edges()) - h * z.sum() + (lam * ((s * s).sum(1) - 1)).sum() / 2
            + n1 * (m @ x) + n2 * (m @ y) + n3 * (m @ z - alpha) + om * (x @ hat[1] - y @ hat[0]))


def gradient(X: np.ndarray, h: float, m: np.ndarray, alpha: float, hat: np.ndarray, sign: float = 1) -> np.ndarray:
    A = adjacency()
    x, y, z, lam = X[:12], X[12:24], X[24:36], X[36:48]
    n1, n2, n3, om = X[48:]
    return np.concatenate([
        A @ x + lam * x + n1 * m + sign * om * hat[1], A @ y + lam * y + n2 * m - sign * om * hat[0], A @ z + lam * z + n3 * m - h,
        (x * x + y * y + z * z - 1) / 2, [m @ x, m @ y, m @ z - alpha, x @ hat[1] - y @ hat[0]]])


def hessian(X: np.ndarray, m: np.ndarray, hat: np.ndarray) -> np.ndarray:
    out = np.zeros((52, 52))
    for j in range(3):
        at = slice(12 * j, 12 * j + 12)
        out[at, at] = adjacency() + np.diag(X[36:48])
        out[at, 36:48] = out[36:48, at] = np.diag(X[at])
        out[at, 48 + j] = out[48 + j, at] = m
    out[:12, 51] = out[51, :12] = hat[1]
    out[12:24, 51] = out[51, 12:24] = -hat[0]
    return out


FREE = {2: [i for i in range(52) if i != 50], 3: list(range(52))}  # the unknowns of system 2 and of system 3


def newton(X: np.ndarray, system: int, h: float, e: np.ndarray, alpha: float = 0.0) -> np.ndarray:
    """The critical point near X; the gauge vectors are x and y of the start."""
    free, m, hat = FREE[system], vertices() @ e, X[:24].reshape(2, 12).copy()
    X = X.copy()
    X[51] = 0
    for _ in range(30):
        g = gradient(X, h, m, alpha, hat)[free]
        if abs(g).max() < 2e-14:
            break
        X[free] -= np.linalg.solve(hessian(X, m, hat)[np.ix_(free, free)], g)
    if abs(gradient(X, h, m, alpha, hat)[free]).max() > 1e-10:
        raise ArithmeticError("Newton's method did not converge")
    return X


@cache
def free_point(h: float, u: float, w: float) -> np.ndarray:
    """The zero of system 2 that continues s = NB, B^T e parallel to the field, from h = 0."""
    e = axis(u, w)
    third = unit(e)
    first = unit(np.cross([0.31, 1.0, 0.17], third))
    B = np.array([first, np.cross(third, first), third]).T
    X = np.concatenate([(vertices() @ B).T.ravel(), np.full(12, R5), np.zeros(4)])
    for field in np.linspace(0, h, int(h / 0.15) + 2):
        X = newton(X, 2, field, e)
    return X


def at_alpha(X: np.ndarray, h: float, e: np.ndarray, alpha: float) -> np.ndarray:
    """The zero of system 3 at this alpha, continued from X."""
    now = vertices() @ e @ X[24:36]
    for step in np.linspace(now, alpha, int(abs(alpha - now) / 0.1) + 2)[1:]:
        X = newton(X, 3, h, e, step)
    return X


def state(X: np.ndarray) -> np.ndarray:
    return X[:36].reshape(3, 12).T


@cache
def three_fold() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """For the axis (phi^-2, 0, 1): the values N_v.e3 / |e3| of the layers, the layer of each vertex, the azimuth vectors (complex)."""
    e = np.array([PHI**-2, 0, 1])
    height = vertices() @ e
    levels = np.unique(height.round(9))
    third = unit(e)
    first = unit(np.array([1.0, 0, 0]) - third[0] * third)  # in the mirror plane w = 0
    second = np.cross(third, first)
    azimuth = vertices() @ first + 1j * (vertices() @ second)
    return levels, np.argmin(abs(height[:, None] - levels), axis=1), azimuth / abs(azimuth)


def theta_state(t: np.ndarray) -> np.ndarray:
    _, layer, azimuth = three_fold()
    psi = np.sin(t)[layer] * azimuth
    return np.array([psi.real, psi.imag, np.cos(t)[layer]]).T


@cache
def family(h: float) -> np.ndarray:
    """The angles t_1..t_4 of s3(h): Newton's method for the energy of explicit 4-theta states, continued from h = 0."""
    levels, layer, _ = three_fold()
    t = np.arccos(levels / np.linalg.norm([PHI**-2, 0, 1]))
    A, unit_azimuth = adjacency(), three_fold()[2]
    member = np.array([layer == i for i in range(4)], float)
    cc = member @ A @ member.T / 2
    ss = np.array([[((member[i] * unit_azimuth) @ A @ (member[j] * unit_azimuth.conj())).real / 2 for j in range(4)] for i in range(4)])
    for field in np.linspace(0, h, int(h / 0.15) + 2):
        for _ in range(30):
            c, s = np.cos(t), np.sin(t)
            g = 2 * (-s * (cc @ c) + c * (ss @ s)) + 3 * field * s
            H = 2 * (np.outer(s, s) * cc + np.outer(c, c) * ss + np.diag(-c * (cc @ c) - s * (ss @ s))) + np.diag(3 * field * c)
            step = np.linalg.solve(H, g)
            t = t - step
            if abs(step).max() < 1e-15:
                break
    return t


def F3(h: float) -> float:
    return float(energy(theta_state(family(h)), h))


def M3(h: float) -> float:
    return float(theta_state(family(h))[:, 2].sum())


def F(h: float, e: np.ndarray) -> float:
    return float(energy(state(free_point(h, e[0], e[1])), h))


# The sections of the proof ---------------------------------------------------------------------------------------------------


def facts(P: dict, book) -> None:
    """Section 1 up to Lemma L1."""
    N, A = vertices(), adjacency()
    products = N @ N.T
    book.holds("3 (F1): neighbours are the pairs with N_u.N_v = -1/r", (abs(products - P["L neighbour product"]) < 1e-9) == (A == 1))
    others = products[(A == 0)]
    book.holds("3 (F1): the other products are 1, -1, 1/r", np.min([abs(others - x) for x in (1, -1, 1 / R5)], axis=0) < 1e-9)
    book.holds("3 (F1): 30 edges, degree 5", [len(edges()) == 30, *(A.sum(0) == 5)])
    book.equal("3 (F2): AN = -r N, N^T N = 4I, 1^T N = 0", A @ N, P["L eigenvalue of N"] * N)
    book.equal("3 (F2): AN = -r N, N^T N = 4I, 1^T N = 0", np.vstack([N.T @ N, N.sum(0)]), np.vstack([4 * np.eye(3), np.zeros(3)]))
    values = np.linalg.eigvalsh(A)
    book.holds("3 (F2): eigenvalues of A", [(abs(values - x) < 1e-9).sum() == k for x, k in P["L eigenvalues"].items()])
    squares = np.array([np.outer(n, n)[np.triu_indices(3)] for n in N])
    book.holds("3 (F3): N_v N_v^T span Sym(3)", np.linalg.svd(squares)[1][5] > 0.5)

    G = group()
    normals = [np.array(n, float) for n in ((-1, 0, 0), (0, -1, 0), P["L third mirror"])]
    book.holds("3 (F4): the group has order 120 and contains -1", [len(G) == 120, any(abs(g + np.eye(3)).max() < 1e-9 for g in G)])
    mirrors = [np.eye(3) - 2 * np.outer(n, n) / (n @ n) for n in normals]
    book.holds("3 (F4): the three reflections permute the N_v", [min(abs(g - x).max() for g in G) < 1e-9 for x in mirrors])
    cosines = [unit(normals[i]) @ unit(normals[j]) for i, j in ((0, 1), (0, 2), (1, 2))]
    book.equal("3 (F4): inner products of the outward normals", cosines, P["L mirror cosines"])
    book.equal("3 (F4): dihedral angles pi/2, pi/5, pi/3", np.pi - np.arccos(cosines), [np.pi / 2, np.pi / 5, np.pi / 3])
    made = [np.eye(3)]
    for x in made:  # grows while it is read: the closure under the three mirrors
        for y in mirrors:
            if len(made) <= 120 and min(abs(y @ x - z).max() for z in made) > 1e-6:
                made.append(y @ x)
    book.holds("3 (F4): they generate a group of order 120", len(made) == 120)
    e = np.random.default_rng(4).normal(size=(300, 3))
    images = np.einsum("gij,nj->gni", G, e)
    book.holds("3 (F4): the chamber is a fundamental domain", P["L chamber"](*np.moveaxis(images, -1, 0)).sum(0) == 1)
    for g in G:
        to = np.argmax((N @ g.T) @ N.T, axis=1)
        book.holds("3 (F4): the group acts by automorphisms", (A[np.ix_(to, to)] == A).all())

    levels, layer, azimuth = three_fold()
    height = N @ np.array(P["L e3"], float)
    ordered = np.sort(height).reshape(4, 3)
    book.holds("3 (F5): four values, each on three vertices", [np.ptp(ordered, axis=1).max() < 1e-9, ordered[2, 0] > 0.1])
    book.equal("3 (F5): c_4 = -c_1, c_3 = -c_2", ordered[:, 0], -ordered[::-1, 0])
    for v in range(12):
        for j in range(LAYERS):
            there = A[v] * (layer == j)
            book.holds("3 (F5): the matrix J", there.sum() == P["L J"][layer[v], j])
            book.equal("3 (F5): the matrix K", there @ azimuth, P["L K"][layer[v], j] * azimuth[v])
    for i in range(LAYERS):
        turn = azimuth[layer == i] / azimuth[layer == i][0]
        book.equal("3 (F5): azimuths 120 degrees apart, one of them 0 or 180", [turn.sum(), (turn**3).sum()], [0, 3])
        book.equal("3 (F5): azimuths 120 degrees apart, one of them 0 or 180", abs(azimuth[layer == i].real).max(), 1)

    # the triangle D
    corners = [axis(0, 0), np.array(P["L e3"], float), axis(0, P["L five-fold corner"])]
    order = [sum(np.linalg.det(g) > 0 and np.linalg.norm(g @ c - c) < 1e-9 for g in G) for c in corners]
    book.holds("3 D: the corners are 2-, 3- and 5-fold axes", [a == b for a, b in zip(order, (2, 3, 5), strict=True)], order)
    book.equal("3 D: two corners lie on the third side", [c @ normals[2] for c in corners[1:]], 0)
    for p in points_of_triangle():
        m = N @ p
        book.above("3 D: eight of the m_v are never 0", abs(m[:8]).min(), 0.1)

    # 4-theta states
    rng = np.random.default_rng(5)
    for t, h in zip(rng.uniform(0, np.pi, (40, 4)), rng.uniform(-3, 3, 40), strict=True):
        s = theta_state(t)
        book.equal("3 4-theta states: energy g_h(t)", energy(s, h), P["L 4-theta energy"](h, t))
        book.equal("3 4-theta states: M = 3 sum cos t_i", s[:, 2].sum(), P["L 4-theta M"](t))
        book.equal("3 4-theta states: they lie in C(e3)", height @ s[:, :2], 0)

    # Lemma L1
    for s in unit(rng.normal(size=(60, 12, 3))):
        e = np.linalg.svd(np.array([s[:, 0] @ N, s[:, 1] @ N]))[2][2]
        best = [g @ e * k for g in G for k in (1, -1) if P["L chamber"](*(g @ e * k))][:1]
        book.holds("3 Lemma L1: an image of e lies in the chamber", len(best) == 1)
        for c in best:
            g = next(g for g in G if min(np.linalg.norm(g @ e - c), np.linalg.norm(g @ e + c)) < 1e-9)
            image = moved(s, g)
            m = N @ (c / c[2])
            if m @ image[:, 2] < 0:
                image = moved(image, -np.eye(3))
            book.equal("3 Lemma L1: the image has the same energy", energy(image, 1.7), energy(s, 1.7))
            book.equal("3 Lemma L1: the image lies in C(e)", m @ image[:, :2], 0)
            book.holds("3 Lemma L1: 0 <= alpha <= sum |m_v| < 9", 0 <= m @ image[:, 2] <= abs(m).sum() < P["L alpha bound"])
    for p in ((0, 0), (49 / 128, 0), (0, 5 / 8)):
        book.above("3 Lemma L1: sum |m_v| < 9 at the corners", P["L alpha bound"], abs(N @ axis(*p)).sum())
    book.holds("3 Lemma L1: the larger triangle contains D", [49 / 128 > PHI**-2, 5 / 8 > 1 / PHI])


FEW = [(0.4, 1), (1.3, 5), (2.1, 8), (2.7, 2), (2.9, 11), (2.93, 6)]  # field, number of the point in points_of_triangle()


def bounds(P: dict, book) -> None:
    """Lemmas L2 to L4, and the forms of the second check of the boxes."""
    N, A, rng = vertices(), adjacency(), np.random.default_rng(6)

    def dual(C: np.ndarray, h: float, m: np.ndarray, alpha: float) -> float:
        """The least value of z.Cz/2 - h 1.z on m.z = alpha, from the linear equations for its critical point."""
        big = np.block([[C, m[:, None]], [m[None], np.zeros((1, 1))]])
        z = np.linalg.solve(big, [*np.full(12, h), alpha])[:12]
        return z @ C @ z / 2 - h * z.sum()

    for h, k in FEW:
        e = points_of_triangle()[k]
        m = N @ e
        for s in class_states(e, 12):
            x, y, z = s.T
            lam = rng.uniform(2.6, 5, 12)
            C = A + np.diag(lam)
            alpha = m @ z
            book.equal("3 Lemma L2: H_h in terms of C", energy(s, h), (x @ C @ x + y @ C @ y + z @ C @ z) / 2 - lam.sum() / 2 - h * z.sum())
            book.at_least("3 Lemma L2: H_h >= D_L", energy(s, h), P["L D_L"](lam.sum(), dual(C, h, m, alpha)))
        # attained at a critical point; then the difference formula
        X = at_alpha(free_point(h, e[0], e[1]), h, e, m @ free_point(h, e[0], e[1])[24:36] + 0.15)
        alpha, s, C = m @ X[24:36], state(X), A + np.diag(X[36:48])
        bound = P["L D_L"](X[36:48].sum(), dual(C + 0.4 * np.outer(m, m), h, m, alpha) - 0.2 * alpha**2)
        book.equal("3 Lemma L2, addition: D_L is attained", energy(s, h), bound, 1e-8)
        low = class_minimum(h, (e[0], e[1]), float(alpha))
        book.at_least("3 Lemma L2, addition: no state of the class is lower", energy(low, h), energy(s, h), 1e-5)
        for other in class_states(e, 6, float(alpha)):
            x, y, z = (other - np.array([0, 0, 1]) * s).T
            right = P["L L2 difference"](x @ C @ x, y @ C @ y, z @ C @ z)
            book.equal("3 Lemma L2, addition: the difference of two energies", energy(other, h) - energy(s, h), right)

    # Lemma L3: both signs of kappa
    ms = N @ Z
    book.equal("3 Section 2: |m*|^2 = 4, dm.m* = 0, 1.m* = 0", [ms @ ms, *(ms @ N[:, :2]), ms.sum()], [4, 0, 0, 0])
    Q = np.linalg.svd(ms[None])[2][1:].T
    lighter = np.repeat([-0.4, 0.3, 3.0], 4)  # small where |m*_v| is large: this gives kappa < 0
    signs = set()
    for trial in range(40):
        negative = trial % 2 == 1
        lam = R5 + lighter + rng.uniform(0, 0.1, 12) if negative else rng.uniform(2.6, 5, 12)
        C = A + np.diag(lam)
        kappa, q, trace = ms @ C @ ms, C @ ms, lam.sum()
        centre = np.array([rng.uniform(0.2, 2.9), *points_of_triangle()[3 + trial % 12][:2], rng.uniform(0, 5)])
        radius = np.array([0.02, 0.01, 0.01, 0.05]) * rng.uniform(0.2, 1)
        slope = rng.uniform(0, 5)

        def psi(p: np.ndarray, y: np.ndarray, level: float, square: Callable) -> np.ndarray:
            """2 psi or 2 psi_1 is a quadratic form; here its value at y, with U = level - slope h."""
            dm = N[:, :2] @ p[1:3]
            b, bc = p[3] - y @ dm, centre[3] - y @ (N[:, :2] @ centre[1:3])
            yCy = ((y @ C) * y).sum(-1)
            return P["L psi"](yCy, y @ q, kappa, square(b, bc), p[0] * y.sum(-1), trace, level - slope * p[0])

        real = lambda b, bc: b  # noqa: E731
        y = rng.normal(size=(30, 11)) @ Q.T * rng.uniform(0, 2, (30, 1))
        for p in centre + radius * rng.uniform(-1, 1, (5, 4)):
            m = ms + N[:, :2] @ p[1:3]
            b = p[3] - y @ (m - ms)
            z = b[:, None] / 4 * ms + y
            book.equal("3 Lemma L3: z = (b/4) m* + y has m.z = alpha", z @ m, p[3])
            direct = ((z @ C) * z).sum(1) / 2 - p[0] * z.sum(1) - trace / 2 - (1.0 - slope * p[0])
            book.equal("3 Lemma L3: psi is the energy of z minus U", psi(p, y, 1.0, real), direct, 1e-8)
            moved_y = P["L p'"](y, (y @ (m - ms))[:, None], ms)
            book.equal("3 Lemma L3: p' is orthogonal to m", moved_y @ m, 0)
            quadratic = (psi(p, y, 1.0, real) + psi(p, -y, 1.0, real)) / 2 - psi(p, 0 * y, 1.0, real)
            book.equal("3 Lemma L3: the quadratic part is p'.Cp'/2", quadratic, ((moved_y @ C) * moved_y).sum(1) / 2, 1e-8)
        # psi~: affine or concave in p, and below psi
        bend = [0.5 * (a + b) for a, b in rng.uniform(-1, 1, (4, 2, 4))]
        for _ in bend:
            p1, p2 = centre + radius * rng.uniform(-1, 1, (2, 4))
            bs = [p[3] - y @ (N[:, :2] @ p[1:3]) for p in (p1, p2, (p1 + p2) / 2)]
            bc = centre[3] - y @ (N[:, :2] @ centre[1:3])
            tilde = [kappa * (P["L tangent"](b, bc) if kappa > 0 else b**2) for b in bs]
            book.at_least("3 Lemma L3: psi~ is concave in p", tilde[2], (tilde[0] + tilde[1]) / 2, 1e-9)
            book.at_least("3 Lemma L3: psi~ <= psi", [kappa * b**2 for b in bs], tilde, 1e-9)

        # the lemma itself, with the largest constant U for which the 16 corners pass, found by bisection
        def least(p: np.ndarray) -> float:
            """The minimum over y of psi~(p, y) with U = - slope h, from its matrix."""
            dm, dc = Q.T @ N[:, :2] @ p[1:3], Q.T @ N[:, :2] @ centre[1:3]
            Cq, qq, one = Q.T @ C @ Q, Q.T @ q, Q.sum(0)
            if kappa > 0:
                square = np.outer(dm, dc) + np.outer(dc, dm) - np.outer(dc, dc)
                line, const = -p[3] * dc - centre[3] * dm + centre[3] * dc, 2 * p[3] * centre[3] - centre[3] ** 2
            else:
                square, line, const = np.outer(dm, dm), -p[3] * dm, p[3] ** 2
            matrix = Cq - (np.outer(dm, qq) + np.outer(qq, dm)) / 4 + kappa * square / 16
            vector = p[3] / 4 * qq + kappa * line / 16 - p[0] * one
            if np.linalg.eigvalsh(matrix)[0] < 1e-6:
                return -np.inf
            return -vector @ np.linalg.solve(matrix, vector) / 2 + kappa * const / 32 - trace / 2 + slope * p[0]

        corner = [centre + radius * np.array([1 - 2 * (k >> d & 1) for d in range(4)]) for k in range(16)]
        level = min(least(p) for p in corner)
        if np.isfinite(level):
            signs.add(kappa > 0)
            for p in centre + radius * rng.uniform(-1, 1, (6, 4)):
                m = ms + N[:, :2] @ p[1:3]
                basis = np.linalg.svd(m[None])[2][1:].T
                book.at_least("3 Lemma L3: C >= 0 on the vectors orthogonal to m", np.linalg.eigvalsh(basis.T @ C @ basis)[0], 0)
                value = P["L D_L"](trace, dual(C, p[0], m, p[3]))
                book.at_least("3 Lemma L3: the bound at the corners holds in the box", value, level - slope * p[0])
    book.holds("3 Lemma L3: boxes of both signs of kappa passed", signs == {True, False})

    # the second check of the boxes
    b, bc, k1, k = rng.uniform(-3, 3, (4, 50))
    book.equal("3 Second check: the identity with kappa'", k * b**2 - k1 * (b - bc) ** 2, P["L kappa'"](b, bc, k1, k))
    v0 = int(np.argmax(abs(ms)))
    rest = [v for v in range(12) if v != v0]
    basis = np.zeros((12, 11))
    basis[rest, range(11)] = 1
    basis[v0] = -ms[rest] / ms[v0]
    most = np.zeros(4)
    for u in (0, 49 / 128):
        for w in (0, 5 / 8):
            dm = N[:, :2] @ [u, w]
            V = np.hstack([basis - np.outer(ms, dm @ basis) / 4, 9 * ms[:, None] / 4])
            bound = [abs(V).max(), abs(V).sum(0).max(), 0, 2.95 * abs(V.sum(0)).max()]
            most = np.maximum(most, bound)
    most[2] = max(abs(F3(h)) for h in np.linspace(0, 2.94, 8)) + 0.1
    book.holds("3 Second check: bounds for V, U and h 1^T V", most <= np.array(P["L V bounds"]), most)

    # U and Lemma L4
    hx = P["L HX"]
    book.holds("3 Section 2: HX = 2.900390625 < 2.93806", [hx == 2.900390625, hx < 2.93806])
    for hc in (0.5, 1.5, 2.6):
        t = 2 * np.arctan(np.tan(family(hc) / 2).round(6))
        s = theta_state(t)
        for h in hc + np.array([-0.02, 0.01, 0.02]):
            line = P["L U"](energy(s, hc), s[:, 2].sum(), h, hc)
            book.equal("3 U(h) = H_h(s_c)", line, energy(s, h))
            book.at_least("3 U(h) >= E(h)", line, F3(float(h)))
    need = (2.93808 - hx) * (4.7228 - M3(float(hx - 2.0**-12)))  # the centre field of the boxes of the second cover
    book.above("3 Lemma L4: (2.93808 - HX)(a - M_c) <= 0.0036", P["L L4 margin"], need)
    book.equal("3 Lemma L4: the largest value is 0.0034943", need, P["L L4 value"], 5e-8)
    for h in (2.91, 2.925, 2.938):
        s, hc = theta_state(family(h)), float(hx - 2.0**-12)
        test = theta_state(family(hc))
        chain = [energy(s, hx), energy(s, h) + (h - hx) * s[:, 2].sum(), energy(test, h) + (h - hx) * 4.7228,
                 energy(test, hx) + (h - hx) * (4.7228 - test[:, 2].sum()), energy(test, hx) + P["L L4 margin"]]
        book.equal("3 Lemma L4: the chain of inequalities", [chain[0], chain[2]], [chain[1], chain[3]])
        book.at_least("3 Lemma L4: the chain of inequalities", chain[1:], chain[:-1])


@cache
def tube_points() -> list[tuple[float, np.ndarray, float, tuple[float, float]]]:
    """Points of T columns: h, e, alpha, and the interval of the column at this (h,e); 30 columns, two points each."""
    rng, out = np.random.default_rng(7), []
    for k in range(0, 57, 4):
        text = gzip.decompress((HERE / "single_jump" / "records" / "T" / f"{k}.txt.gz").read_bytes()).decode()
        columns = [np.array(line.split()[1:12], float) for line in text.split("\n") if line.startswith("C")]
        for c in rng.permutation(len(columns))[:2]:
            hc, hr, uc, ur, wc, wr, *slope, low, high = columns[c]
            for t in rng.uniform(-1, 1, (20, 3)):
                h, u, w = hc + hr * t[0], uc + ur * t[1], wc + wr * t[2]
                if u * PHI**2 + w * PHI <= 1:
                    shift = np.dot(slope, t)
                    out.append((h, axis(u, w), low + shift + (high - low) * rng.uniform(), (low + shift, high + shift)))
                    break
    return out


def tube(P: dict, book) -> None:
    """Section 3."""
    N, A, rng = vertices(), adjacency(), np.random.default_rng(8)
    # the equations of a zero are the gradient of Lag
    for h, k in FEW[:3]:
        X, m, hat = rng.normal(size=52), N @ points_of_triangle()[k], rng.normal(size=(2, 12))
        d = 1e-3
        slopes = []
        for i in range(52):
            a, b, c, e_ = (lagrangian(X + x * d * np.eye(52)[i], h, m, 1.2, hat) for x in (1, -1, 2, -2))
            slopes.append((8 * (a - b) - (c - e_)) / (12 * d))
        book.equal("3 System 3: the equations are grad Lag = 0", slopes, gradient(X, h, m, 1.2, hat, P["L gradient"]), 1e-8)
        d = rng.normal(size=52)
        G = lambda x: gradient(x, h, m, 1.2, hat)  # noqa: E731, B023
        half = (G(X + d) + G(X - d)) / 2 - G(X)  # the quadratic part
        book.equal("3 Lemma L5: G(X + d) = G(X) + DG(X) d + Q(d)", G(X + d), G(X) + hessian(X, m, hat) @ d + half, 1e-8)

    # Lemma L5, with numbers in place of power series
    for h, k in FEW:
        e = points_of_triangle()[k]
        for system in (2, 3):
            exact = free_point(h, e[0], e[1])
            if system == 3:
                exact = at_alpha(exact, h, e, N @ e @ exact[24:36] + 0.1)
            free, m, hat = FREE[system], N @ e, exact[:24].reshape(2, 12)
            alpha = m @ exact[24:36] if system == 3 else 0.0
            near = exact.copy()
            near[free] += 1e-4 * rng.uniform(-1, 1, len(free))
            H = hessian(near, m, hat)[np.ix_(free, free)]
            inverse = np.linalg.inv(H + 1e-3 * rng.normal(size=H.shape))
            quadratic = np.zeros(52)  # sum of the absolute coefficients of Q, for |d_i| <= 1
            quadratic[:36], quadratic[36:48] = 1, 1.5
            Y = abs(inverse @ gradient(near, h, m, alpha, hat)[free]).max()
            Z1 = abs(np.eye(len(free)) - inverse @ H).sum(1).max()
            Z2 = (abs(inverse) @ quadratic[free]).max()
            root = (1 - Z1) ** 2 - 4 * Z2 * Y
            book.above("3 Lemma L5: the condition can be met", root, 0)
            rho = 2 * Y / (1 - Z1 + max(root, 0) ** 0.5)
            book.at_least("3 Lemma L5: the zero lies within rho", rho * (1 + 1e-9), abs(exact - near)[free].max())
            H_exact = hessian(exact, m, hat)[np.ix_(free, free)]
            book.at_least("3 Lemma L5: |I - J DG(X*)| <= Z1 + 2 Z2 rho", Z1 + 2 * Z2 * rho, abs(np.eye(len(free)) - inverse @ H_exact).sum(1).max())

    # Lemma L6 at points of the T columns
    for n, (h, e, alpha, (low, high)) in enumerate(tube_points()):
        m = N @ e
        X = at_alpha(free_point(h, e[0], e[1]), h, e, alpha)
        s, C, hat = state(X), A + np.diag(X[36:48]), X[:24].reshape(2, 12)
        x, y, z = s.T
        n1, n2, n3, om = X[48:]
        book.equal("3 Lemma L6: om = 0", om, 0)
        book.equal("3 Lemma L6: Cx = -n1 m, Cy = -n2 m, Cz = h1 - n3 m", [C @ x + n1 * m, C @ y + n2 * m, C @ z + n3 * m - h], 0)
        tau = P["L tau"]
        full = C + tau * (np.outer(m, m) + np.outer(x, x) + np.outer(y, y))
        book.above("3 Lemma L6 (c): the matrix is positive definite", np.linalg.eigvalsh(full)[0], 1e-3)
        span = np.linalg.qr(np.array([x, y]).T)[0]
        for p in rng.normal(size=(3, 12)):
            p = p - m * (m @ p) / (m @ m)
            p1 = p - span @ (span.T @ p)
            book.equal("3 Lemma L6: p.Cp", p @ C @ p, P["L p.Cp"](p1, C, m, x, y, tau))
        basis = np.linalg.svd(m[None])[2][1:].T
        values = np.linalg.eigvalsh(basis.T @ C @ basis)
        book.holds("3 Lemma L6: C >= 0 orthogonal to m, with kernel span(x,y)", [abs(values[:2]).max() < 1e-9, values[2] > 0.05], values[:3])
        # derivatives of Phi
        d = 1e-3
        side = {k: at_alpha(X, h, e, alpha + k * d) for k in (-2, -1, 1, 2)}
        value = {k: energy(state(v), h) for k, v in side.items()} | {0: energy(s, h)}
        first = (8 * (value[1] - value[-1]) - (value[2] - value[-2])) / (12 * d)
        second = (8 * (side[1][50] - side[-1][50]) - (side[2][50] - side[-2][50])) / (12 * d)
        book.equal("3 Lemma L6: Phi' = -n3", first, P["L Phi'"](n3), 1e-8)
        H = hessian(X, m, hat)
        entry = np.linalg.inv(H)[50, 50]
        rest = [i for i in range(52) if i != 50]
        minor = np.linalg.slogdet(H[np.ix_(rest, rest)]), np.linalg.slogdet(H)
        book.equal("3 Lemma L6: Phi'' = -(DG^-1)_(n3,n3)", -second, P["L Phi''"](entry), 1e-6)
        book.equal("3 Lemma L6: Cramer's rule", -second, P["L Cramer"](minor[0][0] * np.exp(minor[0][1] - minor[1][1]), minor[1][0]), 1e-6)
        book.above("3 Lemma L6 and Proposition T: Phi'' > 0 on the column", -second, 0)
        if n % 4 == 0:
            lowest = class_minimum(float(h), (float(e[0]), float(e[1])), float(alpha), starts=8)
            book.at_least("3 Proposition T: Phi is the least energy in the class", energy(lowest, h), value[0], 1e-5)
            book.equal("3 Proposition T: Phi is the least energy in the class", energy(lowest, h)[0], value[0], 1e-4)
        for rho in (0.01, 0.1):
            for change in ([np.zeros(12)] * 2 + [np.ones(12)], rng.uniform(-1, 1, (3, 12))):
                x2, y2, lam2 = (a + rho * b for a, b in zip((x, y, X[36:48]), change, strict=True))
                other = A + np.diag(lam2) + tau * (np.outer(m, m) + np.outer(x2, x2) + np.outer(y2, y2))
                book.at_least("3 Lemma L6: the effect of an error rho on (c)", P["L error of (c)"](rho, tau), np.linalg.norm(other - full, 2))


def axes(P: dict, book) -> None:
    """Section 4 without small fields: Lemmas L7, L8, the family, Proposition P."""
    N, A, rng = vertices(), adjacency(), np.random.default_rng(9)
    for h, e, _, (low, high) in tube_points():
        m, X = N @ e, free_point(h, e[0], e[1])
        s = state(X)
        alpha = m @ s[:, 2]
        book.holds("3 Lemma L7: alpha_0 lies inside the interval of the column", low < alpha < high, (low, alpha, high))
        book.above("3 Proposition P: alpha_0 > 2.7", alpha, P["L alpha_0 above"])
        here = F(h, e)
        inside = [energy(state(at_alpha(X, h, e, a)), h) for a in (low + (high - low) * np.array([0.05, 0.3, 0.7, 0.95]))]
        book.at_least("3 Lemma L7: alpha_0 is the minimum point of Phi", inside, here)
        near = [energy(state(at_alpha(X, h, e, alpha + d)), h) for d in (-1e-3, 1e-3)]
        book.equal("3 Lemma L7: Phi' = 0 at alpha_0", (near[1] - near[0]) / 2e-3, 0, 1e-6)
        # the three functionals on the tangent space
        rows = []
        for j in range(3):
            row = np.zeros((12, 3))
            row[:, j] = m
            rows.append((row - s * (row * s).sum(1, keepdims=True)).ravel())
        book.above("3 Lemma L7: the three functionals are independent", np.linalg.svd(np.array(rows))[1][2], 1e-2)
        # derivative with respect to the axis
        n1, n2, d = X[48], X[49], 1e-4
        for j in range(2):
            shift = d * np.eye(3)[j]
            inside_, outside = e - shift, e + shift
            slope = (F(h, outside) - F(h, inside_)) / (2 * d)
            book.equal("3 Proposition P: dF/de = n1 (dm/de).x + n2 (dm/de).y", slope, P["L dF/de"](n1, n2, N[:, j] @ s[:, 0], N[:, j] @ s[:, 1]), 1e-7)
        # Lemma L8
        d8 = 1e-3 * rng.uniform(-1, 1, 52)
        d8[50] = 0
        hat = X[:24].reshape(2, 12)
        lag = lambda x: lagrangian(x, h, m, 0.0, hat)  # noqa: E731, B023
        cubic = (d8[36:48] * (d8[:36].reshape(3, 12) ** 2).sum(0)).sum() / 2
        H = hessian(X - d8, m, hat)
        left = lag(X) - lag(X - d8)
        book.equal("3 Lemma L8: Lag(X*) - Lag(X~)", left, P["L L8"](d8 @ H @ d8, cubic), 1e-13)
        book.at_least("3 Lemma L8: the bound", abs(d8) @ abs(H) @ abs(d8) / 2 + 2 * abs(cubic), abs(left))
        book.equal("3 Lag at a critical point is the energy", lag(X), here)

    for u in (0.05, 0.09, 0.13):  # alpha_0 is smallest near here, at the largest fields
        alpha = N @ axis(u, 0.005) @ free_point(2.938, u, 0.005)[24:36]
        book.above("3 Proposition P: alpha_0 > 2.7", alpha, P["L alpha_0 above"])

    # the family
    c, layer, azimuth = three_fold()
    e3 = np.array([PHI**-2, 0, 1])
    book.equal("3 The family: cos t_i = c_i/|e3| at h = 0", np.cos(family(0.0)), P["L start of the family"](c, e3))
    book.equal("3 The family: cos t_i = c_i/|e3| at h = 0", np.cos(family(1e-4)), P["L start of the family"](c, e3), 1e-3)
    fields = [0.2, 0.9, 1.6, 2.2, 2.7, 2.9, 2.938]
    for h in fields:
        t = family(h)
        s = theta_state(t)
        cos, sin = np.cos(t), np.sin(t)
        book.holds("3 The family: 0 < cos t_3 < cos t_4 and sin t_3, sin t_4 > 0", [0 < cos[2] < cos[3], sin[2] > 0, sin[3] > 0])
        book.equal("3 The family: F_3(h) = F(h,e3)", F3(h), F(h, e3))
        mu = -(A @ s[:, 2] - h) / s[:, 2]
        book.equal("3 The family: one multiplier for each layer", mu, mu[[int(np.flatnonzero(layer == i)[0]) for i in layer]])
        X = np.concatenate([s.T.ravel(), mu, np.zeros(4)])
        hat = np.array([azimuth.real, azimuth.imag]) * np.array([0.3, 0.7, 1.1, 0.9])[layer]
        book.equal("3 The family: s3(h) solves system 2 at e3", gradient(X, h, N @ e3, 0.0, hat)[FREE[2]], 0)
        book.equal("3 The family: M_3 = -F_3'", M3(h), (F3(h - 1e-4) - F3(h + 1e-4)) / 2e-4, 1e-7)

    # Proposition P, away from e3 and near it
    for h in fields:
        for e in points_of_triangle():
            if np.linalg.norm(e - e3) > 1e-9:
                gap = F(h, e) - F3(h)
                book.above("3 Proposition P: F(h,e) > F_3(h)", gap, 1e-12)
        if h > 0.5:
            d = 5e-4
            G = {(i, j): F(h, e3 + d * np.array([i, j, 0])) for i in (-1, 0, 1) for j in (-1, 0, 1)}
            book.equal("3 Proposition P: the gradient of F is 0 at e3", [G[1, 0] - G[-1, 0], G[0, 1] - G[0, -1]], 0, 4e-10)
            mixed = (G[1, 1] - G[1, -1] - G[-1, 1] + G[-1, -1]) / 4
            second = np.array([[G[1, 0] - 2 * G[0, 0] + G[-1, 0], mixed], [mixed, G[0, 1] - 2 * G[0, 0] + G[0, -1]]]) / d**2
            book.above("3 Proposition P: the Hessian of F is positive at e3", np.linalg.eigvalsh(second)[0], 1e-6)


@cache
def slice_point(b: tuple[float, float, float]) -> tuple[np.ndarray, float]:
    """sigma(b) and f(b): the critical point near N of H_0(s) - b.(sum s_v) on the states with a symmetric P(s) = s^T N."""
    N, A, pairs = vertices(), adjacency(), ((0, 1), (0, 2), (1, 2))
    X = np.concatenate([N.ravel(), np.full(12, R5), np.zeros(3)])
    twist = np.zeros((3, 36))  # the antisymmetric part of s^T N as linear functions of s
    for k, (i, j) in enumerate(pairs):
        row = np.zeros((12, 3))
        row[:, i], row[:, j] = N[:, j], -N[:, i]
        twist[k] = row.ravel()
    for _ in range(40):
        s, lam = X[:36].reshape(12, 3), X[36:48]
        g = np.concatenate([(A @ s + lam[:, None] * s - np.array(b)).ravel() + X[48:] @ twist, ((s * s).sum(1) - 1) / 2, twist @ X[:36]])
        if abs(g).max() < 1e-14:
            break
        H = np.zeros((51, 51))
        H[:36, :36] = np.kron(A + np.diag(lam), np.eye(3))
        for v in range(12):
            H[3 * v : 3 * v + 3, 36 + v] = H[36 + v, 3 * v : 3 * v + 3] = s[v]
        H[48:, :36], H[:36, 48:] = twist, twist.T
        X = X - np.linalg.solve(H, g)
    s = X[:36].reshape(12, 3)
    return s, float(energy(s, 0) - np.dot(b, s.sum(0)))


def small_fields(P: dict, book) -> None:
    """Lemma L9."""
    N, A, G, rng = vertices(), adjacency(), group(), np.random.default_rng(10)
    points = points_of_triangle()[:8]
    # (i)
    book.at_least("3 Lemma L9 (i): H_0 >= -6r", energy(unit(rng.normal(size=(300, 12, 3))), 0), P["L E(0)"])
    for e in points:
        X = free_point(0.0, e[0], e[1])
        s = state(X)
        B = N.T @ s / 4
        book.equal("3 Lemma L9 (i): F(0,e) = -6r, s = NB with B orthogonal", energy(s, 0), P["L E(0)"])
        book.equal("3 Lemma L9 (i): F(0,e) = -6r, s = NB with B orthogonal", [abs(s - N @ B).max(), abs(B @ B.T - np.eye(3)).max()], 0)
        book.equal("3 Lemma L9 (i): alpha_0(0,e) = 4|e|, B^T e = |e| z^", N @ e @ s[:, 2], P["L alpha_0(0,e)"](e))
        book.equal("3 Lemma L9 (i): alpha_0(0,e) = 4|e|, B^T e = |e| z^", B.T @ e, np.linalg.norm(e) * Z)
        book.equal("3 Remark in section 6: M = 0 at h = 0", s[:, 2].sum(), 0)
        for k in (-0.05, 0.05):
            low = class_minimum(0.0, (float(e[0]), float(e[1])), float(N @ e @ s[:, 2] * (1 + k)), starts=6)
            book.above("3 Lemma L9 (i): alpha_0(0,e) = 4|e| is the minimum point", energy(low, 0), P["L E(0)"] + 1e-6)
    # (ii)
    book.equal("3 Lemma L9 (ii): P(N) = 4I", N.T @ N, 4 * np.eye(3))
    for _ in range(20):
        d = rng.normal(size=(12, 3))
        d -= N * (d * N).sum(1, keepdims=True)
        curve = lambda x: energy(unit(N + x * d), 0)  # noqa: E731, B023
        x = 2e-3
        second = (16 * (curve(x) + curve(-x)) - (curve(2 * x) + curve(-2 * x)) - 30 * curve(0)) / (24 * x * x)
        book.equal("3 Lemma L9 (ii): the second variation at N", second, P["L second variation"](A, d), 1e-5)
        B = rng.normal(size=(3, 3))
        B -= B.T
        book.equal("3 Lemma L9 (ii): rotations are tangent and in the kernel", [((N @ B) * N).sum(1).max(), np.trace((N @ B).T @ (A + R5 * np.eye(12)) @ N @ B)], 0)
        book.equal("3 Lemma L9 (ii): dP = 4B'^T for ds = NB'", (N @ B).T @ N, P["L dP"](B))
    # (iii)
    for b in rng.normal(size=(3, 3)):
        b = 0.7 * unit(b)
        value = slice_point(tuple(b))[1]
        book.equal("3 Lemma L9 (iii): f(gb) = f(b)", [slice_point(tuple(g @ b))[1] for g in G[::7]], value, 1e-12)
    x = rng.normal(size=(400, 3))
    images = np.einsum("gij,nj->gni", G, x)
    for degree in range(11):
        monomials = list(combinations_with_replacement(range(3), degree))
        average = np.array([np.prod(images[:, :, list(k)], axis=2).mean(0) for k in monomials]).T
        size = np.linalg.svd(average / np.linalg.norm(x, axis=1, keepdims=True) ** degree, compute_uv=False)
        wanted = sum(1 for i in range(6) for j in range(3) for k in range(2) if np.dot((i, j, k), P["L invariants"]) == degree)
        book.holds("3 Lemma L9 (iii): invariants generated in degrees 2, 6, 10", (size > 1e-9 * max(size[0], 1e-3)).sum() == wanted, degree)
    # the order h^6: the spread of f over directions, and F - F_3
    order, directions = P["L power of h"], [unit(e) for e in points[:4]]
    fields = (0.25, 0.35, 0.5, 0.7, 0.9)
    spread = [np.ptp([slice_point(tuple(h * d))[1] for d in directions]) / h**order for h in fields]
    book.holds("3 Lemma L9 (iii): f(b) = c(|b|) + O(|b|^6)", max(spread) < 1.5 * min(spread), spread)
    for e in points[2:]:
        quotient = [(F(h, e) - F3(h)) / h**order for h in fields]
        book.holds("3 Lemma L9: F(h,e) - F_3(h) = O(h^6)", [min(quotient) > 0, max(quotient) < 1.5 * min(quotient)], quotient)
    # (iv) and (v)
    for e in points:
        for h in (0.1, 0.4, 0.8):
            s = state(free_point(h, e[0], e[1]))
            if np.linalg.det(s.T @ N) < 0:
                s = s * np.array([-1, 1, 1])
            left, _, right = np.linalg.svd(s.T @ N)
            R = (left @ right).T  # R P(s) is symmetric and positive
            t = s @ R.T
            book.equal("3 Lemma L9 (iv): t = Rs lies in the slice", t.T @ N, N.T @ t)
            b = h * R @ Z
            book.equal("3 Lemma L9 (iv): H_h(s) = H_0(t) - (h R z^).(sum t_v)", energy(s, h), energy(t, 0) - b @ t.sum(0))
            sigma, f = slice_point(tuple(b))
            book.at_least("3 Lemma L9 (iv): F(h,e) >= f(h R z^)", F(h, e), f, 1e-12)
            b = h * unit(e)
            for _ in range(60):
                sigma, f = slice_point(tuple(b))
                b = h * unit(sigma.T @ N @ e)
            back = np.linalg.svd(np.cross(np.eye(3), b / h))[0][:, :2]
            R = np.array([back[:, 0], np.cross(b / h, back[:, 0]), b / h])
            s2 = sigma @ R.T
            image = s2.T @ N @ e
            book.equal("3 Lemma L9 (v): s'' lies in C(e), alpha = |P(sigma(b'))e|", image, np.linalg.norm(sigma.T @ N @ e) * Z)
            book.equal("3 Lemma L9 (v): H_h(s'') = f(b')", energy(s2, h), f)
            book.at_least("3 Lemma L9 (v): F(h,e) <= f(b')", f, F(h, e), 1e-12)


def images_distance(s: np.ndarray, reference: np.ndarray) -> float:
    """How far s is from the nearest image of the reference under the automorphisms and O(2)."""
    psi, best = s[:, 0] + 1j * s[:, 1], np.inf
    for g in group():
        other = moved(reference, g)
        for flat in (other[:, 0] + 1j * other[:, 1], other[:, 0] - 1j * other[:, 1]):
            turn = psi @ flat.conj()
            gap = abs(psi - flat * np.exp(1j * np.angle(turn))).max()
            best = min(best, max(gap, abs(s[:, 2] - other[:, 2]).max()))
    return best


@cache
def descended(h: float, raw: bytes) -> np.ndarray:
    """More descent from given states, each step putting one spin along its field."""
    s, near = np.frombuffer(raw).reshape(-1, 12, 3).copy(), [np.flatnonzero(adjacency()[v]) for v in range(12)]
    for _ in range(5000):
        for v in range(12):
            s[:, v] = unit(h * Z - s[:, near[v]].sum(1))
    return s


@cache
def polished(h: float, raw: bytes) -> np.ndarray:
    """The critical point of H_h near a state, by Newton's method; least squares, because of the rotations about the field."""
    s, A = np.frombuffer(raw).reshape(12, 3).copy(), adjacency()
    lam = ((h * Z - A @ s) * s).sum(1)
    for _ in range(12):
        g = np.concatenate([(A @ s + lam[:, None] * s - h * Z).ravel(), ((s * s).sum(1) - 1) / 2])
        H = np.zeros((48, 48))
        H[:36, :36] = np.kron(A + np.diag(lam), np.eye(3))
        for v in range(12):
            H[3 * v : 3 * v + 3, 36 + v] = H[36 + v, 3 * v : 3 * v + 3] = s[v]
        step = np.linalg.lstsq(H, g, rcond=1e-9)[0]
        s, lam = s - step[:36].reshape(12, 3), lam - step[36:]
    return s


def conclusion(P: dict, book, ground: dict[float, np.ndarray]) -> None:
    """Sections 6 and 7. ground: for some fields the states of lowest energy from random starts, on the labels of N."""
    rng = np.random.default_rng(11)
    _, layer, azimuth = three_fold()
    for h, found in ground.items():
        book.at_least("3 Theorem L (i): no state found is below F_3", energy(found, h), F3(h))
        if h >= 1:  # at smaller fields the axes differ by less than 1e-5, and the search does not tell them apart
            sharp = np.array([polished(h, s.tobytes()) for s in descended(h, found[:4].tobytes())])
            book.equal("3 Theorem L (i): E = F_3", energy(sharp, h), F3(h))
            distances = [images_distance(s, theta_state(family(h))) for s in sharp]
            book.equal("3 Theorem L (ii): ground states are images of s3(h)", distances, 0, 1e-6)
            book.equal("3 Theorem L (ii): they have the magnetization M_3", sharp[..., 2].sum(-1), M3(h))
    for h in (0.05, 0.5, 1.0, 1.7, 2.3, 2.8, 2.938):
        t = family(h)
        s = theta_state(t)
        c, S, f = np.cos(t), np.sin(t), np.angle(azimuth)
        R = rng.normal(size=(3, 3))
        R += R.T
        value = np.einsum("vi,ij,vj->v", s, R, s)
        a0, b0, k, l_ = P["L a_0"](R), R[2, 2], P["L k"](R), P["L l"](R)
        turned = (k * c[layer] * S[layer] * np.exp(1j * f) + l_ * S[layer] ** 2 * np.exp(2j * f)).real
        book.equal("3 Section 6: s_v.R s_v in terms of a_0, b_0, k, l", value, a0 * S[layer] ** 2 + b0 * c[layer] ** 2 + turned)
        for i in range(LAYERS):
            book.equal("3 Section 6: the sum over a layer", value[layer == i].sum(), 3 * (a0 * S[i] ** 2 + b0 * c[i] ** 2))
            whole = k * c[i] * np.exp(1j * f[layer == i][0]) + np.conj(l_) * S[i] * np.exp(-2j * f[layer == i][0])
            zeta = np.exp(1j * (f[layer == i] - f[layer == i][0]))
            rest = (value[layer == i] - a0 * S[i] ** 2 - b0 * c[i] ** 2) / S[i]
            book.equal("3 Section 6: Re((k c e^(if) + l' S e^(-2if)) zeta)", rest, (whole * zeta).real)
            book.equal("3 Section 6: eps_i is 1 or -1", abs(np.exp(-3j * f[layer == i][0]).real), 1)
        book.holds("3 Section 6: 0 < c_3/S_3 < c_4/S_4", 0 < c[2] / S[2] < c[3] / S[3])
        square = np.array([[v[0] ** 2, v[1] ** 2, v[2] ** 2, 2 * v[0] * v[1], 2 * v[0] * v[2], 2 * v[1] * v[2]] for v in s])
        book.above("3 Section 6: s_v.R s_v = 0 for all v only for R = 0", np.linalg.svd(square)[1][5], 0.5)
        turn = rng.uniform(0, 7)
        flip = np.array([[np.cos(turn), np.sin(turn), 0], [np.sin(turn), -np.cos(turn), 0], [0, 0, 1]])
        image = moved(s @ flip, group()[rng.integers(120)])
        book.equal("3 Theorem L (ii): images have the same energy and M", [energy(image, h), image[:, 2].sum()], [energy(s, h), s[:, 2].sum()])

    # section 7
    top = P["L TOP"]
    grid = np.linspace(0, top, 60)
    slope = [(M3(min(h + 1e-4, top)) - M3(max(h - 1e-4, 0.0))) / (min(h + 1e-4, top) - max(h - 1e-4, 0.0)) for h in grid]
    book.holds("3 Corollary L10: bounds for M_3'", [P["L M_3'"][0] < min(slope), max(slope) < P["L M_3'"][1]], (min(slope), max(slope)))
    book.holds("3 Corollary L10: they are close to the least and largest value", [min(slope) < 1.54, max(slope) > 2.25], (min(slope), max(slope)))
    h = 2.938
    for _ in range(6):
        h = float(np.clip(h - (F3(h) - P["L E_u"](h)) / (P["L mu"](h) - M3(h)), 2.9, 2.95))
    book.equal("3 Section 7: (F_3 - E_u)' = mu - M_3", ((F3(h + 1e-4) - P["L E_u"](h + 1e-4)) - (F3(h - 1e-4) - P["L E_u"](h - 1e-4))) / 2e-4,
               P["L mu"](h) - M3(h), 1e-6)
    within = lambda name, x: P[name][0] - 1e-13 < x < P[name][1] + 1e-13  # noqa: E731
    book.holds("3 Corollary L10: h*", [within("L h*", h), P["L HX"] < h < top], h)
    book.holds("3 Corollary L10: M_3(h*), mu(h*), the jump", [within("L M_3(h*)", M3(h)), within("L mu(h*)", P["L mu"](h)),
                                                              within("L size of the jump", P["L mu"](h) - M3(h))], (M3(h), P["L mu"](h)))
    book.holds("3 Section 7: M_3 < 4.8 < mu near h*", [M3(2.93808) < 4.8 < P["L mu"](2.93806)])
    s = unit(rng.normal(size=(400, 12, 3)) + np.linspace(0, 3, 400)[:, None, None] * Z)
    M, level = s[..., 2].sum(-1), np.array([[F3(x), x] for x in np.linspace(0, h, 40)])
    book.at_least("3 Remark in section 7: H_0 >= phi_0(M)", energy(s, 0), (level[:, 0] + level[:, 1] * M[:, None]).max(1))
    for x in (0.5, 1.5, 2.5):
        values = level[:, 0] + level[:, 1] * M3(x)
        book.at_least("3 Remark in section 7: s3(h) attains phi_0", F3(x) + x * M3(x), values.max(), 1e-9)


SECTIONS = (facts, bounds, tube, axes, small_fields)
