"""Test the numbered statements and the displayed formulas of PROOF.md, parts 1 and 2, and of PROOF_LOWFIELD.md, part 3, on
actual states. Not a proof. The tests of part 3 are in check_lowfield.py and run from here.

Run from the repo root:
    uv run python problems/icosahedron_spin_jump/check_lemmas.py             # all statements, 30 to 40 s
    uv run python problems/icosahedron_spin_jump/check_lemmas.py --controls  # each printed formula changed in turn, about 60 s

What is on the two sides. PRINTED holds the formulas and numbers of PROOF.md, copied by hand; they appear only as the
claimed side of a comparison. The other side is computed from the definitions in STATEMENT.md: the graph from twelve
points of the regular icosahedron, energies and magnetizations by summing over edges and vertices of explicit
states, ground states by minimizing the energy from random starts, cyclic orders and automorphisms by search in
the graph. The two sum-of-squares identities are evaluated at random states from the matrices in the records.

One line is printed for each statement, with the number of cases. The exit code is 1 if any case fails. With --controls each entry of
PRINTED is replaced by a wrong one (CONTROLS), and the exit code is 1 if one of them is not noticed. Floating point with the
tolerances given at each test (1e-9 if none is given); PROOF.md lists the statements that are not tested here.
"""

from __future__ import annotations

import gzip
import json
import os
import sys
from collections import Counter
from collections.abc import Callable
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from pathlib import Path

import networkx as nx

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")  # small matrices: more threads only cost time
import numpy as np  # noqa: E402

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))  # check_lowfield.py is found as a script and under pytest
import check_lowfield  # noqa: E402

R5 = 5**0.5
UP = np.array([0.0, 0.0, 1.0])

# The formulas of PROOF.md --------------------------------------------------------------------------------------------

PRINTED: dict = {
    # part 1, setting and theorem
    "h0": Fraction(2938069, 1000000),
    "a": Fraction(47228, 10000),
    "b": Fraction(50992, 10000),
    "c": Fraction(59, 5000),
    "m": Fraction(4911, 1000),
    "g": Fraction(-10033831, 500000),
    "F": Fraction(-20068083, 1000000),
    "h* above": Fraction(293806, 100000),
    "h* below": Fraction(293808, 100000),
    "b - a": Fraction(3764, 10000),
    # part 1, proofs
    "square form": lambda q, a, b: a @ q @ a + b @ q @ b,
    "M(A)": "4.71461491",
    "H_h0(A)": "-20.06808027947",
    "M(B)": "5.10783815",
    "H_h0(B)": "-20.06808028047",
    "(4) left": "-20.068079947032",
    "(4) margin": 3.3e-7,
    "(5) left": 7.0739e-6,
    "(5) right": 9e-6,
    "(6) left": 7.0630e-6,
    "(6) right": 11e-6,
    "field change": lambda h, h0, mt, ms: (h - h0) * (mt - ms),
    "Prop 5 low": lambda F, h, h0, a: F - (h - h0) * a,
    "Prop 5 high": lambda F, h, h0, b: F + (h0 - h) * b,
    # units of the 2005 paper
    "B_c": (5.87612, 5.87616),
    "B_c/B_sat": (0.40602, 0.40604),
    "h_sat": 5 + R5,
    "h_sat decimals": "7.2360679",
    # part 2, setting
    "e": lambda m: -5 * R5 + (m - 2) + (4 + R5) * (m - 2) ** 2 / 20,
    "mu": lambda h: 2 + 10 * (h - 1) / (4 + R5),
    "E_u": lambda h: -5 * R5 - 2 * h - 5 * (h - 1) ** 2 / (4 + R5),
    "decagon M": lambda t: 2 + 10 * t,
    "decagon step": 108,
    "decagon t": lambda h: (h - 1) / (4 + R5),
    "all-up energy": lambda h: 30 - 12 * h,
    "mu(h*)": (5.10782, 5.10786),
    "jump": Fraction(3850, 10000),
    "f at M = 4.9": -0.006,
    # part 2, Lemma 7
    "R1": lambda z, a, b, c, d: (z[a] - z[b]) * (z[c] - z[d]),
    "R2": lambda y, a, b: 5 * (y[a] ** 2 - y[b] ** 2) - (y[a] - y[b]) * y.sum(0),
    "R3": lambda y: 5 * (y**2).sum(0) - y.sum(0) ** 2,
    # part 2, Lemma 8
    "ring edges": 20,
    "orders of one axis": 20,
    "ring steps": (1, 2),
    "ring eigenvalues": lambda j: 2 * np.cos(np.radians(36 * j)) + 2 * np.cos(np.radians(72 * j)),
    "ring eigenvalue values": (4, R5, -1, -R5, -1, 0),
    "ring minimum": -5 * R5,
    "modulus": lambda al, be, w6: abs(al) ** 2 + abs(be) ** 2 + 2 * (al * np.conj(be) * w6).real,
    # part 2, Proposition 9
    "H_0 two up": lambda t, cos: 10 * t + 20 * t**2 + (1 - t**2) * cos,
    "e decagon 1": lambda t: -5 * R5 + 10 * t + 5 * (4 + R5) * t**2,
    "e decagon 2": lambda t: 10 * t + 20 * t**2 - 5 * R5 * (1 - t**2),
    "(*)": lambda t, cos: (1 - t**2) * (cos + 5 * R5),
    "R2 with one axis": lambda y, z: 4 * y * (y - z),
    "R3 all equal": lambda y: (30 * y**2, 36 * y**2),
    # part 2, Theorem 10 and Corollary 11
    "(7) square": lambda m, mu: (4 + R5) * (m - mu) ** 2 / 20,
    "t above": 0.31,
    "derivative of E": lambda h: -2 - 10 * (h - 1) / (4 + R5),
    "mu in B": lambda b: 2 + 10 * (b / 2 - 1) / (4 + R5),
}

# One wrong version of every entry: a changed sign, factor or index, or a number moved by a little. --controls runs the
# section of the entry with it, and at least one statement must then fail.
CONTROLS: dict = {
    "h0": Fraction(293808, 100000),
    "a": Fraction(47140, 10000),
    "b": Fraction(51080, 10000),
    "c": Fraction(59, 10000),
    "m": Fraction(4711, 1000),
    "g": Fraction(-10033831, 500000) + Fraction(1, 10**5),
    "F": Fraction(-20068083, 1000000) + Fraction(1, 10**5),
    "h* above": Fraction(293807, 100000),
    "h* below": Fraction(293806, 100000),
    "b - a": Fraction(3765, 10000),
    "square form": lambda q, a, b: a @ q @ a - b @ q @ b,
    "M(A)": "4.71461492",
    "H_h0(A)": "-20.06808027948",
    "M(B)": "5.10783816",
    "H_h0(B)": "-20.06808028048",
    "(4) left": "-20.068079947033",
    "(4) margin": 3.4e-7,
    "(5) left": 7.0749e-6,
    "(5) right": 8e-6,
    "(6) left": 7.0730e-6,
    "(6) right": 9e-6,
    "field change": lambda h, h0, mt, ms: (h - h0) * (ms - mt),
    "Prop 5 low": lambda F, h, h0, a: F + (h - h0) * a,
    "Prop 5 high": lambda F, h, h0, b: F + 2 * (h0 - h) * b,
    "B_c": (2.93806, 2.93808),
    "B_c/B_sat": (0.40604, 0.40606),
    "h_sat": 5 + R5 - 0.01,
    "h_sat decimals": "7.2360680",
    "e": lambda m: -5 * R5 + (m - 2) + (4 + R5) * (m - 2) ** 2 / 10,
    "mu": lambda h: 2 + 10 * (h - 1) / (4 - R5),
    "E_u": lambda h: -5 * R5 - 2 * h - 10 * (h - 1) ** 2 / (4 + R5),
    "decagon M": lambda t: 10 * t,
    "decagon step": 144,
    "decagon t": lambda h: h / (4 + R5),
    "all-up energy": lambda h: 30 - 10 * h,
    "mu(h*)": (5.10784, 5.10786),
    "jump": Fraction(3851, 10000),
    "f at M = 4.9": -0.008,
    "R1": lambda z, a, b, c, d: (z[a] - z[b]) * (z[a] - z[d]),
    "R2": lambda y, a, b: 6 * (y[a] ** 2 - y[b] ** 2) - (y[a] - y[b]) * y.sum(0),
    "R3": lambda y: 6 * (y**2).sum(0) - y.sum(0) ** 2,
    "ring edges": 25,
    "orders of one axis": 10,
    "ring steps": (1, 3),
    "ring eigenvalues": lambda j: 2 * np.cos(np.radians(36 * j)) + 2 * np.cos(np.radians(108 * j)),
    "ring eigenvalue values": (4, R5, -1, -R5, 1, 0),
    "ring minimum": -4.99 * R5,
    "modulus": lambda al, be, w6: abs(al) ** 2 + abs(be) ** 2 + (al * np.conj(be) * w6).real,
    "H_0 two up": lambda t, cos: 10 * t + 10 * t**2 + (1 - t**2) * cos,
    "e decagon 1": lambda t: -5 * R5 + 10 * t + (4 + R5) * t**2,
    "e decagon 2": lambda t: 10 * t + 20 * t**2 - 5 * R5 * (1 + t**2),
    "(*)": lambda t, cos: (1 - t**2) * (cos - 5 * R5),
    "R2 with one axis": lambda y, z: 4 * z * (y - z),
    "R3 all equal": lambda y: (30 * y**2, 30 * y**2),
    "(7) square": lambda m, mu: (4 + R5) * (m - mu) ** 2 / 10,
    "t above": 0.32,
    "derivative of E": lambda h: -2 - 5 * (h - 1) / (4 + R5),
    "mu in B": lambda b: 2 + 10 * (b - 1) / (4 + R5),
}


class Book:
    """Counts the cases and the failures of each statement."""

    def __init__(self, loud: bool = True) -> None:
        self.cases: Counter = Counter()
        self.failures: Counter = Counter()
        self.loud = loud

    def holds(self, name: str, ok: object, note: object = "") -> None:
        ok = np.atleast_1d(np.asarray(ok, dtype=bool))
        self.cases[name] += ok.size
        bad = int(ok.size - ok.sum())
        if bad and self.loud and self.failures[name] < 3:
            print("FAIL", name, note)
        self.failures[name] += bad

    def equal(self, name: str, left: object, right: object, tol: float = 1e-9) -> None:
        left, right = np.broadcast_arrays(np.asarray(left, dtype=complex), np.asarray(right, dtype=complex))
        gap = abs(left - right)
        self.holds(name, gap <= tol, f"largest difference {gap.max() if gap.size else 0:.3e}")

    def at_least(self, name: str, left: object, right: object, tol: float = 1e-9) -> None:
        """left >= right, up to the tolerance."""
        gap = np.asarray(left, dtype=float) - np.asarray(right, dtype=float)
        self.holds(name, gap >= -tol, f"left minus right down to {gap.min() if gap.size else 0:.3e}")

    def above(self, name: str, left: object, right: object) -> None:
        """left > right, for numbers that are not close or are exact."""
        self.holds(name, np.asarray(left) > np.asarray(right), f"{left} is not above {right}"[:200])


def cut(x: Fraction, printed: str) -> bool:
    """Whether the printed decimals are the first digits of x (the text writes ... after them)."""
    digits = len(printed.split(".")[1])
    whole = int(abs(x) * 10**digits)
    return whole == int(printed.replace(".", "").lstrip("-")) and (x < 0) == printed.startswith("-")


# Objects from the definitions ------------------------------------------------------------------------------------------


@cache
def record() -> dict:
    return json.loads((HERE / "result.json").read_text())


@cache
def branch() -> dict:
    return json.loads(gzip.decompress((HERE / "branch.json.gz").read_bytes()))


@cache
def graph() -> nx.Graph:
    """The labels of the record; that it is the icosahedron graph is tested in `setting`."""
    return nx.Graph([tuple(e) for e in record()["edges"]])


@cache
def solid() -> nx.Graph:
    """Vertices and nearest pairs of the regular icosahedron, from coordinates."""
    phi = (1 + R5) / 2
    points = [np.roll([0, e, d * phi], k) for k in range(3) for e in (1, -1) for d in (1, -1)]
    g = nx.Graph()
    g.add_edges_from((i, j) for i, j in combinations(range(12), 2) if abs(np.linalg.norm(points[i] - points[j]) - 2) < 1e-9)
    return g


@cache
def adjacency() -> np.ndarray:
    return nx.to_numpy_array(graph(), nodelist=range(12))


@cache
def automorphisms() -> list[tuple[int, ...]]:
    matcher = nx.isomorphism.GraphMatcher(graph(), graph())
    return [tuple(g[v] for v in range(12)) for g in matcher.isomorphisms_iter()]


@cache
def antipode() -> list[int]:
    far = dict(nx.all_pairs_shortest_path_length(graph()))
    return [next(w for w in range(12) if far[v][w] == 3) for v in range(12)]


@cache
def axes() -> list[tuple[int, int]]:
    return [(v, w) for v, w in enumerate(antipode()) if v < w]


@cache
def cyclic_orders(steps: tuple[int, ...]) -> dict[tuple[int, int], list[tuple[int, ...]]]:
    """For each axis all v_0, ..., v_9 in which neighbours are exactly the vertices at these cyclic steps."""
    model = nx.circulant_graph(10, list(steps))
    out = {}
    for axis in axes():
        ring = graph().subgraph(set(range(12)) - set(axis))
        found = nx.isomorphism.GraphMatcher(model, ring).isomorphisms_iter()
        out[axis] = [tuple(g[k] for k in range(10)) for g in found]
    return out


def mag(s: np.ndarray) -> np.ndarray:
    return s[..., 2].sum(-1)


def exchange(s: np.ndarray) -> np.ndarray:
    """H_0: the sum of s_i.s_j over the edges."""
    return sum((s[..., i, :] * s[..., j, :]).sum(-1) for i, j in graph().edges)


def energy(s: np.ndarray, h: object) -> np.ndarray:
    return exchange(s) - h * mag(s)


def unit(x: np.ndarray) -> np.ndarray:
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


@cache
def random_states(count: int = 400, seed: int = 1) -> np.ndarray:
    """Spins in random directions, drawn towards the field by different amounts, so that M covers (-5, 12)."""
    rng = np.random.default_rng(seed)
    return unit(rng.normal(size=(count, 12, 3)) + np.linspace(-0.5, 4, count)[:, None, None] * UP)


MINIMA: dict[tuple, np.ndarray] = {}  # results of minimize, kept for --controls


def minimize(h: object, c: object = 0.0, m: object = 0.0, starts: int = 40, sweeps: int = 3000, seed: int = 2,
             first: np.ndarray | None = None) -> np.ndarray:
    """States of low H_h + c (M - m)^2, one row of random starts for each h (arrays h, c, m of equal length).
    Each step puts one spin opposite to its field; for c > 0 the square is replaced by a linear upper bound."""
    h, c, m = np.broadcast_arrays(*(np.atleast_1d(np.asarray(x, dtype=float)) for x in (h, c, m)))
    key = (h.tobytes(), c.tobytes(), m.tobytes(), starts, sweeps, seed, None if first is None else first.tobytes())
    if key in MINIMA:
        return MINIMA[key]
    h, c, m = (x[:, None] for x in (h, c, m))
    rng = np.random.default_rng(seed)
    s = unit(rng.normal(size=(h.shape[0], starts, 12, 3)) + rng.uniform(-0.5, 2.5, size=(h.shape[0], starts, 1, 1)) * UP)
    if first is not None:
        s[:, : len(first)] = first
    near = [sorted(graph()[i]) for i in range(12)]
    total = mag(s)
    for _ in range(sweeps):
        for i in range(12):
            field = -s[:, :, near[i]].sum(2)
            field[..., 2] += h - 2 * c * (total - m)
            field += 2 * c[..., None] * s[:, :, i]
            total = total - s[:, :, i, 2]
            s[:, :, i] = unit(field)
            total = total + s[:, :, i, 2]
    MINIMA[key] = s
    return s


FIELDS = (-4.0, 0.3, 1.0, 1.7, 2.3, 2.8, 2.937, 2.93806, 2.93808, 2.939, 3.0, 3.4, 4.0, 5.0, 6.0, 7.0, 5 + R5 + 0.05, 9.0)


@cache
def ground_states() -> dict[float, np.ndarray]:
    """For each field the states of lowest energy found, all within 1e-9 of the lowest."""
    found = minimize(FIELDS, starts=60, first=test_states())
    out = {}
    for h, s in zip(FIELDS, found, strict=True):
        e = energy(s, h)
        out[h] = s[e < e.min() + 1e-9]
    return out


@cache
def exact_test_states() -> list[list[list[Fraction]]]:
    return [[[Fraction(x) for x in v] for v in record()[k]] for k in ("low_state", "high_state")]


@cache
def test_states() -> np.ndarray:
    return np.array(exact_test_states(), dtype=float)


def exact(s: list[list[Fraction]], h: Fraction) -> tuple[Fraction, Fraction]:
    m = sum((v[2] for v in s), Fraction(0))
    return m, sum((x * y for i, j in graph().edges for x, y in zip(s[i], s[j], strict=True)), Fraction(0)) - h * m


@cache
def window_states() -> np.ndarray:
    """States of low energy with M at 13 places of the window [a, b] and around it."""
    places = np.linspace(4.7228, 5.0992, 13)
    return minimize(2.938, 2.0, places, starts=20, sweeps=2000).reshape(-1, 12, 3)


@cache
def tight_states() -> np.ndarray:
    """States with small H_h0 + c (M - m)^2 for the constants of Lemma 1, where (1) is almost an equality."""
    return minimize(2.938069, [0.0, 0.0118], 4.911, starts=40, sweeps=5000, first=test_states()).reshape(-1, 12, 3)


@cache
def branch_states() -> np.ndarray:
    """States of low energy at 20 values of M between 5 and 12, and some with smaller M."""
    places = np.concatenate([[4.9, 5.0], np.linspace(5.01, 11.95, 20)])
    slope = 1 + (4 + R5) * (places - 2) / 10
    s = minimize(slope, 3.0, places, starts=20, sweeps=4000)
    return s


def decagon(axis: tuple[int, int], order: tuple[int, ...], t: float, start: float, step: float) -> np.ndarray:
    s = np.zeros((12, 3))
    s[list(axis)] = UP
    for k, v in enumerate(order):
        angle = start + np.radians(step) * k
        s[v] = [(1 - t * t) ** 0.5 * np.cos(angle), (1 - t * t) ** 0.5 * np.sin(angle), t]
    return s


def decagon_states(P: dict) -> list[tuple[float, np.ndarray]]:
    rng = np.random.default_rng(3)
    out = []
    for axis, orders in cyclic_orders((1, 2)).items():
        for t in (-0.9, -0.3, 0.0, 0.31, 0.5, 0.77, 0.99):
            for sign in (1, -1):
                out.append((t, decagon(axis, orders[rng.integers(20)], t, rng.uniform(0, 7), sign * P["decagon step"])))
    return out


@cache
def ring_minima(matrix: bytes, start: bytes) -> np.ndarray:
    """Phases on the ten vertices of a ring that minimize the sum of cosines over its edges, one spin at a time."""
    b, psi = np.frombuffer(matrix).reshape(10, 10), np.frombuffer(start, dtype=complex).reshape(-1, 10).copy()
    for _ in range(4000):
        for k in range(10):
            field = psi @ b[k]
            psi[:, k] = -field / abs(field)
    return psi


def is_decagon(s: np.ndarray, t: float, step: float, tol: float) -> bool:
    """Whether s is a decagon state with parameter t, from the definition."""
    for axis, orders in cyclic_orders((1, 2)).items():
        if abs(s[list(axis)] - UP).max() < tol and abs(s[list(orders[0]), 2] - t).max() < tol:
            psi = (s[list(orders[0]), 0] + 1j * s[list(orders[0]), 1]) / (1 - t * t) ** 0.5
            turn = np.roll(psi, -1) * np.conj(psi)
            return any(abs(turn - np.exp(1j * np.radians(x))).max() < tol for x in (step, -step))
    return False


# The two certificates, evaluated at states -----------------------------------------------------------------------------


def monomials(names: list, s: np.ndarray) -> np.ndarray:
    """The values of monomials [[site, k, q], ...] at a state: products of z^k u^q, or z^k conj(u)^(-q) for q < 0."""
    u = s[:, 0] + 1j * s[:, 1]
    factor = {}
    for v, k, q in {tuple(part) for name in names for part in name}:
        factor[v, k, q] = s[v, 2] ** k * (u[v] ** q if q >= 0 else np.conj(u[v]) ** -q)
    out = []
    for name in names:
        x = 1 + 0j
        for v, k, q in name:
            x *= factor[v, k, q]
        out.append(x)
    return np.array(out)


@cache
def jump_matrices() -> list[tuple[list, np.ndarray, np.ndarray]]:
    """For each block the monomials and the matrices Q of (1) and of (2), filled by orbits of the automorphisms."""
    data = record()
    units = [data[k]["denominator"] for k in ("window_certificate", "energy_certificate")]
    out = []
    for block in data["blocks"]:
        index: dict[tuple, int] = {}
        places = []
        for p, q, *values in block:
            values = [float(Fraction(x, d)) for x, d in zip(values, units, strict=True)]
            for g in automorphisms():
                pair = [index.setdefault(tuple(sorted((g[v], k, c) for v, k, c in x)), len(index)) for x in (p, q)]
                places.append((*pair, *values))
        full = np.zeros((2, len(index), len(index)))
        for i, j, x, y in places:
            full[:, i, j] = full[:, j, i] = x, y
        out.append((list(index), full[0], full[1]))
    return out


@cache
def branch_blocks() -> list[tuple[str, int, np.ndarray, list[tuple[np.ndarray, np.ndarray]]]]:
    """Factor, charge, monomials, and for each block the matrix of the forms w_i and the matrix Z, as floats."""
    data = branch()
    scale = data["denominator"]
    out = []
    for sector in data["sectors"]:
        blocks = []
        for block in sector["blocks"]:
            n = len(block["matrix"])
            forms = np.zeros((n, len(sector["monomials"])))
            z = np.zeros((n, n))
            for i, (form, row) in enumerate(zip(block["forms"], block["matrix"], strict=True)):
                for k, x, y in form:
                    forms[i, k] = x + y * R5
                for j, (x, y) in enumerate(row):
                    z[i, j] = z[j, i] = float(Fraction(x, scale)) + float(Fraction(y, scale)) * R5
            blocks.append((forms, z))
        out.append((sector["factor"], sector["charge"], sector["monomials"], blocks))
    return out


def certificate_value(s: np.ndarray) -> tuple[float, list[float], list[float]]:
    """p(s), the values P_B(s) of all blocks, and the absolute values of the forms with the factor M - 5."""
    total, parts, forms_at_s = 0.0, [], []
    for factor, _, names, blocks in branch_blocks():
        values = monomials(names, s)
        for forms, z in blocks:
            w = forms @ values
            part = (np.conj(w) @ z @ w).real
            parts.append(part)
            total += part * (mag(s) - 5 if factor == "M-5" else 1)
            if factor == "M-5":
                forms_at_s += list(abs(w))
    return total, parts, forms_at_s


# The sections of the proof -----------------------------------------------------------------------------------------------


def part_1(P: dict, book: Book) -> None:
    h0, a, b = (float(P[k]) for k in ("h0", "a", "b"))
    book.holds("1 Setting: icosahedron graph, 12 vertices, 30 edges",
               [nx.is_isomorphic(graph(), solid()), len(graph()) == 12, graph().number_of_edges() == 30])
    ground = ground_states()

    # Lemma 1
    pool = np.concatenate([random_states(), tight_states(), window_states(), *ground.values()])
    low = energy(pool, h0)
    book.at_least("1 Lemma 1 (1)", low, float(P["g"]) - float(P["c"]) * (mag(pool) - float(P["m"])) ** 2)
    book.at_least("1 Lemma 1 (2)", low, float(P["F"]))
    some = random_states()[::40]
    for s in some:
        left = [energy(s, h0) + float(P["c"]) * (mag(s) - float(P["m"])) ** 2 - float(P["g"]), energy(s, h0) - float(P["F"])]
        right = [0.0, 0.0]
        for names, *matrices in jump_matrices():
            p = monomials(names, s)
            for n, q in enumerate(matrices):
                inner = np.conj(p) @ q @ p
                right[n] += inner
                book.equal("1 Lemma 1: P^* Q P = A^T Q A + B^T Q B >= 0", inner, P["square form"](q, p.real, p.imag), 1e-8)
                book.at_least("1 Lemma 1: P^* Q P = A^T Q A + B^T Q B >= 0", inner.real, 0)
        book.equal("1 Lemma 1: the two identities, at random states", left, right, 1e-8)
    for _, *matrices in jump_matrices():
        for q in matrices:
            book.above("1 Lemma 1: the matrices are positive definite", np.linalg.eigvalsh(q)[0], 1e-12)
    book.holds("1 Lemma 1: matrix sizes 555, 468, 270, 92", [len(x[0]) == n for x, n in zip(jump_matrices(), (555, 468, 270, 92))])

    # Lemma 2 and the inequalities (3) to (6), in fractions
    A, B = exact_test_states()
    book.holds("1 Lemma 2: unit vectors", [sum(x * x for x in v) == 1 for v in (*A, *B)])
    (ma, ea), (mb, eb) = exact(A, P["h0"]), exact(B, P["h0"])
    for name, value in (("M(A)", ma), ("H_h0(A)", ea), ("M(B)", mb), ("H_h0(B)", eb)):
        book.holds("1 Lemma 2: the printed values", cut(value, P[name]), (name, float(value)))
    book.holds("1 (3) M(A) < a < b < M(B)", [ma < P["a"], P["a"] < P["b"], P["b"] < mb])
    left4 = P["g"] - P["c"] * max((P["a"] - P["m"]) ** 2, (P["b"] - P["m"]) ** 2)
    margin = left4 - max(ea, eb)
    book.holds("1 (4)", [margin > 0, cut(left4, P["(4) left"]), P["(4) margin"] <= margin < P["(4) margin"] + 1e-8], float(margin))
    d_a, d_b = (ea - P["F"]) / (P["b"] - ma), (eb - P["F"]) / (mb - P["a"])
    for name, d, room in (("(5)", d_a, P["h0"] - P["h* above"]), ("(6)", d_b, P["h* below"] - P["h0"])):
        book.holds(f"1 {name}", [d < room, abs(d - P[f"{name} left"]) < 1e-10, abs(room - P[f"{name} right"]) < 1e-15],
                   (float(d), float(room)))
    book.holds("1 F <= E(h0) <= H_h0(B)", [P["F"] <= low.min() + 1e-9, low.min() <= eb + 1e-9])

    # Lemma 3 and part (a)
    rng = np.random.default_rng(5)
    s, t = random_states(seed=6), random_states(seed=7)
    h = rng.uniform(-9, 9, len(s))
    book.equal("1 Lemma 3: difference of two states at h and at h0", energy(s, h) - energy(t, h),
               energy(s, h0) - energy(t, h0) + P["field change"](h, h0, mag(t), mag(s)))
    inside = pool[(mag(pool) >= a) & (mag(pool) <= b)]
    book.at_least("1 (a): H_h0 >= w on the window", energy(inside, h0), float(left4))
    for h in np.linspace(-9, 9, 37).tolist() + [2.93806, h0, 2.93808]:
        rival = energy(test_states()[1 if h >= h0 else 0], h)
        book.above("1 Lemma 3: no ground state in the window", energy(inside, h), rival)
    for h, s in ground.items():
        book.holds("1 Theorem (a): M of the ground states", (mag(s) < a) | (mag(s) > b), h)

    # Lemma 4, Proposition 5, parts (b) and (c)
    order = sorted(ground)
    for h1, h2 in combinations(order, 2):
        book.at_least("1 Lemma 4", mag(ground[h2]).min(), mag(ground[h1]).max(), 1e-3)
        s1, s2 = ground[h1][0], ground[h2][0]
        gain = energy(s1, h2) - energy(s2, h2) + energy(s2, h1) - energy(s1, h1)
        book.equal("1 Lemma 4: the exchange terms cancel", gain, (h2 - h1) * (mag(s2) - mag(s1)))
        book.at_least("1 Lemma 4: the exchange terms cancel", gain, 0)
    for h, s in ground.items():
        if h <= P["h* above"]:
            book.above("1 Proposition 5 and Theorem (b): M < a below", a, mag(s))
        if h >= P["h* below"]:
            book.above("1 Proposition 5 and Theorem (b): M > b above", mag(s), b)
    for h in (2.0, 2.9, 2.93807, 2.9381, 3.0, 4.0):
        if h > h0:
            rest = pool[mag(pool) < a]
            book.above("1 Proposition 5: H_h(s) > F - (h - h0) a", energy(rest, h), P["Prop 5 low"](float(P["F"]), h, h0, a))
        else:
            rest = pool[mag(pool) > b]
            book.above("1 Proposition 5: H_h(s) > F + (h0 - h) b", energy(rest, h), P["Prop 5 high"](float(P["F"]), h, h0, b))
    minus, plus, h_star = both_sides()
    book.equal("1 Theorem (c): both kinds of ground states at h*", energy(minus, h_star), energy(plus, h_star), 1e-10)
    book.holds("1 Theorem (c): both kinds of ground states at h*",
               [mag(minus) < a, mag(plus) > b, P["h* above"] < h_star < P["h* below"]], h_star)
    book.holds("1 Theorem (c): the jump exceeds b - a",
               [P["b"] - P["a"] == P["b - a"], mag(plus) - mag(minus) > P["b - a"]])
    d = 1e-3
    after, before = (energy(minimize(h_star + x, starts=2, first=np.array([minus, plus]))[0], h_star + x).min() for x in (d, -d))
    here = energy(plus, h_star)
    right, left = (after - here) / d, (here - before) / d
    book.at_least("1 (c): one-sided derivatives of E at h*", [-mag(plus), left], [right, -mag(minus)], 1e-6)
    book.above("1 (c): one-sided derivatives of E at h*", left - right, float(P["b - a"]))
    level = {h: float(energy(s, h).min()) for h, s in ground.items()}
    for h1, h2, h3 in combinations(order, 3):
        between = ((h3 - h2) * level[h1] + (h2 - h1) * level[h3]) / (h3 - h1)
        book.at_least("1 (c): E is concave", level[h2], between, 1e-8)
    for h in order:
        for s in (minus, plus):
            book.at_least("1 (c): E(h) <= E(h*) - (h - h*) M(s)", here - (h - h_star) * mag(s), level[h], 1e-8)

    # units of the 2005 paper
    j = adjacency()
    for s in random_states()[::20]:
        for field in (0.0, 1.0, 5.87614):
            theirs = sum(j[x, y] * (s[x] @ s[y]) for x in range(12) for y in range(12)) - field * s[:, 2].sum()
            book.equal("1 Units: their energy is 2 H_(B/2)", theirs, 2 * energy(s, field / 2))
    low_c, high_c = (2 * float(P[k]) for k in ("h* above", "h* below"))
    book.equal("1 Units: B_c and B_c/B_sat", P["B_c"], (low_c, high_c), 1e-12)
    sat = 2 * saturation()
    book.holds("1 Units: B_c and B_c/B_sat",
               [P["B_c/B_sat"][0] < low_c / sat, high_c / sat < P["B_c/B_sat"][1], P["B_c"][0] < 2 * h_star < P["B_c"][1],
                abs(5.87614 / sat - 0.40603) < 5e-6, abs(2 * h_star - 5.87614) < 1e-5])
    book.holds("1 Units: M_1, M_2 and the jump of the paper",
               [abs(mag(minus) - 4.71461) < 1e-5, abs(mag(plus) - 5.10784) < 1e-5, abs(mag(plus) - mag(minus) - 0.39323) < 1e-5])
    book.equal("1 Units: the saturation field", saturation(), P["h_sat"], 1e-9)
    book.holds("1 Units: the saturation field", cut(Fraction(saturation()), P["h_sat decimals"]))


@cache
def saturation() -> float:
    """The field above which the all-up state is a local minimum: there the second variation is
    sum over edges of x_i.x_j + (h - 5)/2 sum |x_i|^2 for transverse x, so h = 5 - (smallest adjacency eigenvalue)."""
    return 5 - float(np.linalg.eigvalsh(adjacency())[0])


@cache
def both_sides() -> tuple[np.ndarray, np.ndarray, float]:
    """The lowest states of the two kinds at the field where their energies agree, and that field."""
    h = 2.938069
    for _ in range(3):
        s = [minimize(h, starts=1, first=x[None])[0, 0] for x in test_states()]
        h += (energy(s[1], h) - energy(s[0], h)) / (mag(s[1]) - mag(s[0]))
    return s[0], s[1], float(h)


def part_2_states(P: dict, book: Book) -> None:
    """The setting, Proposition 6, Lemma 7."""
    f = lambda s: exchange(s) - P["e"](mag(s))  # noqa: E731
    for t, s in decagon_states(P):
        book.equal("2 Decagon states: M = 2 + 10 t", mag(s), P["decagon M"](t))
        book.equal("2 Decagon states: f = 0", f(s), 0)
    up = np.tile(UP, (12, 1))
    book.equal("2 The all-up state: M = 12, f = 0", [mag(up), f(up)], [12, 0])

    low = branch_states()
    pool = np.concatenate([random_states(), random_states(seed=8), low[1:].reshape(-1, 12, 3)])
    pool = pool[mag(pool) >= 5]
    book.at_least("2 Proposition 6: f >= 0 for M >= 5", f(pool), 0)
    s = low[0]
    slack = f(s) + (4 + R5) * (mag(s) - 4.9) ** 2  # the penalty lets M move a little off 4.9
    book.equal("2 Proposition 6: the minimum of f near M = 4.9", slack.min(), P["f at M = 4.9"], 1e-3)
    for s in random_states()[[30, 200, 390]]:
        images = [certificate_value(s[list(g)]) for g in automorphisms()]
        book.equal("2 Proposition 6: the average of p over 120 images is f", np.mean([x[0] for x in images]), f(s), 1e-8)
        book.at_least("2 Proposition 6: P_B >= 0", [x for y in images for x in y[1]], 0)
        book.holds("2 Proposition 6: p itself is not invariant", np.ptp([x[0] for x in images]) > 1e-3)
        book.equal("2 Proposition 6: M(gs) = M(s)", [mag(s[list(g)]) for g in automorphisms()], mag(s))
    for *_, blocks in branch_blocks():
        for _, z in blocks:
            d = np.diag(z) ** -0.5
            book.above("2 Proposition 6: the 77 matrices are positive definite", np.linalg.eigvalsh(z * d[:, None] * d)[0], 1e-10)

    # Lemma 7, at the states with f = 0 found by minimizing from random starts
    first = [v for v, _ in axes()]
    flat = low[2:].reshape(-1, 12, 3)
    zeros = flat[(f(flat) < 1e-10) & (mag(flat) > 5)]
    book.holds("2 Lemma 7: states with f = 0 were found", [len(zeros) > 100, np.ptp(mag(zeros)) > 5], len(zeros))
    states = [*zeros, *(s for t, s in decagon_states(P) if t > 0.3), up]
    z = np.array([s[first, 2] for s in states]).T
    y = 1 - z
    book.equal("2 Lemma 7: z_v = z_v'", [s[:, 2] - s[antipode(), 2] for s in states], 0, 1e-4)
    triples = [(a, b, c, d) for a, b in combinations(range(6), 2) for c, d in combinations(range(6), 2)
               if a < c and len({a, b, c, d}) == 4]
    book.holds("2 Lemma 7: 45 relations (R1), 15 relations (R2)", [len(triples) == 45, len(list(combinations(range(6), 2))) == 15])
    for four in triples:
        book.equal("2 Lemma 7 (R1)", P["R1"](z, *four), 0, 1e-4)
    for pair in combinations(range(6), 2):
        book.equal("2 Lemma 7 (R2)", P["R2"](y, *pair), 0, 1e-4)
    book.equal("2 Lemma 7 (R3)", P["R3"](y), 0, 1e-4)
    for s in states[-20:]:
        g = automorphisms()[int(1000 * abs(s[0, 0])) % 120]
        book.equal("2 Lemma 7: forms with the factor M - 5 vanish", certificate_value(s[list(g)])[2], 0, 1e-6)

    # the five recorded combinations of forms, at random states: which relations are they?
    blocks = next(x for x in branch_blocks() if x[:2] == ("M-5", 0))
    combos = [[(b, i, g, (x + y * R5) / r["denominator"]) for b, i, g, x, y in r["terms"]] for r in branch()["relations"]]

    def value(combo: list, s: np.ndarray) -> complex:
        cache_: dict = {}
        total = 0j
        for b, i, g, x in combo:
            key = tuple(g)
            if key not in cache_:
                cache_[key] = monomials(blocks[2], s[g])
            total += x * (blocks[3][b][0][i] @ cache_[key])
        return total

    s = random_states()[111]
    shown = [value(combos[0], s[list(g)]) for g in automorphisms()]
    book.equal("2 Lemma 7: the first combination gives z_v = z_v'",
               [min(abs(x - w) for x in shown) for w in s[:, 2] - s[antipode(), 2]], 0)
    s = s.copy()
    for v, w in axes():  # a state with z_v = z_v' and different transverse parts
        s[w, 2] = s[v, 2]
        s[w, :2] *= ((1 - s[w, 2] ** 2) / (s[w, 0] ** 2 + s[w, 1] ** 2)) ** 0.5
    shown = [value(combo, s[list(g)]) for combo in combos[1:] for g in automorphisms()]
    z = s[first, 2]
    wanted = [P["R1"](z, *four) for four in triples] + [P["R2"](1 - z, *pair) for pair in combinations(range(6), 2)]
    wanted.append(P["R3"](1 - z))
    book.equal("2 Lemma 7: the other four give (R1), (R2), (R3)", [min(min(abs(x - w), abs(x + w)) for x in shown) for w in wanted], 0)


def part_2_ring(P: dict, book: Book) -> None:
    """Lemma 8 and Proposition 9."""
    orders = cyclic_orders(P["ring steps"])
    for (p, q), found in orders.items():
        rest = set(range(12)) - {p, q}
        book.holds("2 Lemma 8 (a)", [not graph().has_edge(p, q), len(rest & set(graph()[p])) == len(rest & set(graph()[q])) == 5,
                                     graph().subgraph(rest).number_of_edges() == P["ring edges"]])
        book.holds("2 Lemma 8 (b)", [len(found) == P["orders of one axis"], bool(found)])
        if found:
            same = {tuple(found[0][(j + d * k) % 10] for k in range(10)) for j in range(10) for d in (1, -1)}
            book.holds("2 Lemma 8 (b)", same == set(found))
    everything = {x for found in orders.values() for x in found}
    if everything:
        one = min(everything)
        book.holds("2 Lemma 8 (b)", [len(everything) == 120, {tuple(g[v] for v in one) for g in automorphisms()} == everything])

    order = cyclic_orders((1, 2))[axes()[0]][0]
    b = adjacency()[np.ix_(order, order)]
    for j in range(10):
        vector = np.exp(2j * np.pi * j * np.arange(10) / 10)
        book.equal("2 Lemma 8 (c): eigenvalues of the ring", b @ vector, P["ring eigenvalues"](j) * vector)
        book.equal("2 Lemma 8 (c): eigenvalues of the ring", b @ vector, P["ring eigenvalue values"][min(j, 10 - j)] * vector)
    rng = np.random.default_rng(9)
    edges = [(i, j) for i, j in combinations(range(10), 2) if b[i, j]]
    phi = rng.uniform(0, 2 * np.pi, (300, 10))
    psi = np.exp(1j * phi)

    def cosines(psi: np.ndarray) -> np.ndarray:
        return sum((psi[:, i] * np.conj(psi[:, j])).real for i, j in edges)

    quadratic = ((psi.real @ b) * psi.real).sum(1) / 2 + ((psi.imag @ b) * psi.imag).sum(1) / 2
    book.equal("2 Lemma 8 (c): the sum is (c^T B c + d^T B d)/2", cosines(psi), quadratic)
    book.at_least("2 Lemma 8 (c): the sum of cosines is at least -5 r", cosines(psi), P["ring minimum"])
    psi = ring_minima(b.tobytes(), psi.tobytes())
    lowest = cosines(psi)
    book.at_least("2 Lemma 8 (c): the sum of cosines is at least -5 r", lowest, P["ring minimum"])
    equal = psi[lowest < -5 * R5 + 1e-10]
    turn = np.roll(equal, -1, axis=1) * np.conj(equal)
    distance = np.minimum(*(abs(turn - np.exp(1j * np.radians(x))).max(1) for x in (P["decagon step"], -P["decagon step"])))
    book.holds("2 Lemma 8 (c): equality only for steps of 108 degrees", [len(equal) > 20])
    book.equal("2 Lemma 8 (c): equality only for steps of 108 degrees", distance, 0, 1e-4)
    for sign in (1, -1):
        states = np.exp(1j * (rng.uniform(0, 7, (5, 1)) + sign * np.radians(P["decagon step"]) * np.arange(10)))
        book.equal("2 Lemma 8 (c): these steps give equality", cosines(states), -5 * R5)
    w = np.exp(2j * np.pi / 10)
    for al, be in rng.normal(size=(20, 2, 2)) @ np.array([1, 1j]):
        for k in range(10):
            book.equal("2 Lemma 8 (c): |psi_k|^2", abs(al * w ** (3 * k) + be * w ** (-3 * k)) ** 2, P["modulus"](al, be, w ** (6 * k)))
    six = [w ** (6 * k) for k in range(10)]
    fifth = [np.exp(2j * np.pi * k / 5) for k in range(5)]
    book.holds("2 Lemma 8 (c): w^(6k) are the fifth roots of unity, twice", [sum(abs(x - y) < 1e-9 for x in six) == 2 for y in fifth])
    book.equal("2 Lemma 8 (c): w^(6k) are the fifth roots of unity, twice", sum(six), 0)

    # Proposition 9
    for (p, q), found in cyclic_orders((1, 2)).items():
        ring = graph().subgraph(set(range(12)) - {p, q})
        for t in rng.uniform(-1, 1, 20):
            s = decagon((p, q), found[0], t, 0, 0)
            angle = rng.uniform(0, 7, 12)
            s[list(ring), 0], s[list(ring), 1] = ((1 - t * t) ** 0.5 * g(angle[list(ring)]) for g in (np.cos, np.sin))
            cos = sum(np.cos(angle[i] - angle[j]) for i, j in ring.edges)
            book.equal("2 Proposition 9: M and H_0 with two spins up", [mag(s), exchange(s)], [P["decagon M"](t), P["H_0 two up"](t, cos)])
            book.equal("2 Proposition 9 (*)", exchange(s) - P["e"](mag(s)), P["(*)"](t, cos))
            book.equal("2 Proposition 9: e(2 + 10 t)", P["e"](mag(s)), [P["e decagon 1"](t), P["e decagon 2"](t)])
    # the converse: all six-tuples z_a from a grid that satisfy the relations and have M > 5, in quarters
    z = np.array(list(product(range(-4, 5), repeat=6))).T
    first = np.ones(z.shape[1], dtype=bool)
    for a, b in combinations(range(6), 2):
        for c, d in combinations(range(6), 2):
            if a < c and len({a, b, c, d}) == 4:
                first &= P["R1"](z, a, b, c, d) == 0
    z = z[:, first]
    most = np.array([(z == v).sum(0) for v in range(-4, 5)]).max(0)
    book.holds("2 Proposition 9: (R1) leaves five equal values", most >= 5)
    y = 4 - z
    keep = P["R3"](y) == 0
    for pair in combinations(range(6), 2):
        keep &= P["R2"](y, *pair) == 0
    keep &= 2 * z.sum(0) > 20
    for x in z[:, keep].T:
        rest = sorted(x)[:-1]
        book.holds("2 Proposition 9: solutions are (1, t, t, t, t, t)", max(x) == 4 and min(rest) == max(rest), x)
    book.holds("2 Proposition 9: solutions are (1, t, t, t, t, t)", keep.sum() == 6 * 2 + 1, keep.sum())  # t = 1/2, 3/4 and all-up
    for y1, y2 in rng.uniform(0, 2, (50, 2)):
        y = np.array([y1, *[y2] * 5])
        book.equal("2 Proposition 9: (R2) with five equal values", 5 * (y1**2 - y2**2) - (y1 - y2) * y.sum(), P["R2 with one axis"](y1, y2))
        same = np.full(6, y1)
        book.equal("2 Proposition 9: (R3) with six equal values", [5 * (same**2).sum(), same.sum() ** 2], P["R3 all equal"](y1))


def part_2_ground(P: dict, book: Book) -> None:
    """Theorem 10, Corollary 11 and the remarks."""
    ground = ground_states()
    h_sat = saturation()
    minus, plus, h_star = both_sides()
    rng = np.random.default_rng(11)
    book.equal("2 h_sat = 5 + r", h_sat, P["h_sat"])

    h, m = rng.uniform(-9, 9, (2, 200))
    book.equal("2 (7)", P["e"](m) - h * m, P["E_u"](h) + P["(7) square"](m, P["mu"](h)))
    pool = np.concatenate([random_states(), random_states(seed=8), branch_states()[1:].reshape(-1, 12, 3)])
    pool = pool[mag(pool) >= 5]
    for h in FIELDS:
        value = energy(pool, h)
        book.at_least("2 (8): H_h >= E_u(h) for M >= 5", value, P["E_u"](h))
        rest = exchange(pool) - P["e"](mag(pool)) + P["(7) square"](mag(pool), P["mu"](h))
        book.equal("2 (8): the difference is f + (4 + r)(M - mu)^2/20", value - P["E_u"](h), rest)

    for h, s in ground.items():
        level = energy(s, h)
        if h_star < h < h_sat:
            t = P["decagon t"](h)
            book.equal("2 Theorem 10 (a): E = E_u", level, P["E_u"](h), 1e-8)
            book.equal("2 Theorem 10 (a): M = mu", mag(s), P["mu"](h), 1e-3)
            book.holds("2 Theorem 10 (a): ground states are decagon states", [is_decagon(x, t, P["decagon step"], 1e-2) for x in s], h)
            exact_state = decagon(axes()[1], cyclic_orders((1, 2))[axes()[1]][0], (h - 1) / (4 + R5), 1.0, 108)
            book.equal("2 Theorem 10 (a): a decagon state reaches E", energy(exact_state, h), level.min(), 1e-8)
            book.holds("2 Theorem 10 (a): 0.31 < t < 1", P["t above"] < exact_state[:, 2].min() < 1)
            polar = np.arccos(exact_state[:, 2].min())
            book.equal("2 The polar angle of arXiv:1410.3444", polar, np.arccos(min(P["decagon t"](h), 1.0)))
        if h >= h_sat:
            book.equal("2 Theorem 10 (b): E = 30 - 12 h, all spins up", level, P["all-up energy"](h), 1e-8)
            book.equal("2 Theorem 10 (b): E = 30 - 12 h, all spins up", abs(s - UP).max((1, 2)), 0, 1e-4)
            inside = np.linspace(5, 12, 50)
            values = P["e"](inside) - h * inside
            book.above("2 Theorem 10 (b): e(M) - h M decreases up to M = 12", values[:-1], values[1:])
            book.equal("2 Theorem 10 (b): e(12) - 12 h = 30 - 12 h", values[-1], P["all-up energy"](h))
    lower = min(h for h in ground if h > h_star)
    for h in (lower, 2.93806):
        t = float((h - 1) / (4 + R5))
        book.above("2 Theorem 10 (a): 0.31 < t < 1", t, P["t above"])
    book.equal("2 Theorem 10 (c): E(h*) = E_u(h*)", [energy(plus, h_star), energy(minus, h_star)], P["E_u"](h_star), 1e-9)
    book.equal("2 Theorem 10 (c): M = mu(h*) above", mag(plus), P["mu"](h_star), 1e-5)
    book.holds("2 Theorem 10 (c): decagon state above, M < a below",
               [is_decagon(plus, P["decagon t"](h_star), P["decagon step"], 1e-5), mag(minus) < 4.7228])

    for h, s in ground.items():
        if h > h_star:
            book.equal("2 Corollary 11 (a): M = min(mu, 12)", mag(s), min(P["mu"](h), 12), 1e-3)
    book.equal("2 Corollary 11 (a): mu(h_sat) = 12", P["mu"](h_sat), 12)
    for h in (2.95, 3.5, 5.0, 6.5, 7.1):
        d = 1e-3
        near = ground[min((x for x in ground if h_star < x < h_sat), key=lambda x: abs(x - h))]
        around = [energy(minimize(x, starts=10, sweeps=3000, first=near[:1])[0], x).min() for x in (h - d, h + d)]
        book.equal("2 Corollary 11 (a): the derivative of E", (around[1] - around[0]) / (2 * d), P["derivative of E"](h), 1e-6)
        book.equal("2 Corollary 11 (a): the derivative of E", P["derivative of E"](h), -P["mu"](h))
    book.holds("2 Corollary 11 (b): bounds for mu(h*)", [P["mu(h*)"][0] < mag(plus) < P["mu(h*)"][1]])
    ends = [mag(minimize(h, starts=1, sweeps=5000, first=test_states()[1:])[0, 0]) for h in (2.93806, 2.93808)]
    book.equal("2 Corollary 11 (b): bounds for mu(h*)", ends, [P["mu"](2.93806), P["mu"](2.93808)], 1e-7)
    book.holds("2 Corollary 11 (b): bounds for mu(h*)", [P["mu(h*)"][0] < ends[0], ends[1] < P["mu(h*)"][1]], ends)
    book.holds("2 Corollary 11 (c): the jump", [mag(plus) - mag(minus) > P["jump"], ends[0] - 4.7228 > P["jump"]])

    low = branch_states()[2:]
    for s in low:
        gap = exchange(s) - P["e"](mag(s))
        book.equal("2 Remark 1: the minimum of H_0 at fixed M is e(M)", gap.min(), 0, 5e-6)
    s = random_states()
    mirrored = s * np.array([1, 1, -1])
    book.equal("2 Remark 3: reflection", [energy(mirrored, -1.3), mag(mirrored)], [energy(s, 1.3), -mag(s)])
    book.equal("2 Remark 3: reflection", mag(ground[-4.0]), -P["mu"](4.0), 1e-3)
    book.equal("2 Remark 4: mu in the units of the 2005 paper", P["mu in B"](5.87614), mag(plus), 1e-4)
    book.equal("2 Remark 4: mu in the units of the 2005 paper", P["mu in B"](2 * h_star), 5.10784, 5e-6)


@cache
def low_ground_states() -> dict[float, np.ndarray]:
    """The states of lowest energy found below h*, with the vertices named as in check_lowfield.py."""
    model = nx.Graph(list(check_lowfield.edges()))
    names = next(nx.isomorphism.GraphMatcher(model, graph()).isomorphisms_iter())
    out = {}
    for h, s in ground_states().items():
        if 0 < h < 2.93806:
            out[h] = s[:, [names[v] for v in range(12)]]
    return out


def part_3_conclusion(P: dict, book: Book) -> None:
    check_lowfield.conclusion(P, book, low_ground_states())


PRINTED |= check_lowfield.PRINTED
CONTROLS |= check_lowfield.CONTROLS
SECTIONS: tuple[Callable[[dict, Book], None], ...] = (
    part_1, part_2_states, part_2_ring, part_2_ground, *check_lowfield.SECTIONS, part_3_conclusion)


def undetected() -> list[str]:
    """The entries of PRINTED whose wrong version no statement notices. Should be empty."""

    class Reader(dict):
        """Notes which entries are used."""

        def __getitem__(self, key: str) -> object:
            used.add(key)
            return super().__getitem__(key)

    missed = set(CONTROLS)
    for section in SECTIONS:
        used: set[str] = set()
        section(Reader(PRINTED), Book(loud=False))
        for name in sorted(missed & used):
            book = Book(loud=False)
            section({**PRINTED, name: CONTROLS[name]}, book)
            if any(book.failures.values()):
                missed.remove(name)
    return sorted(missed)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["--controls"]:
        missed = undetected()
        print(f"{len(CONTROLS)} changed formulas, {len(missed)} not noticed: {missed}")
        return 1 if missed or set(CONTROLS) != set(PRINTED) else 0
    book = Book()
    for section in SECTIONS:
        section(PRINTED, book)
    for name, count in book.cases.items():
        print(f"{count:7d} {name}" + (f"   FAILED {book.failures[name]}" if book.failures[name] else ""))
    failures = sum(book.failures.values())
    print(f"{len(book.cases)} statements, {sum(book.cases.values())} cases, {failures} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
