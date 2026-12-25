"""Test the numbered statements and displayed formulas of PROOF.md and PROOF_POTTS.md on small tori. Not a proof.

Run from the repo root:
    uv run python problems/four_colour_torus_decay/check_lemmas.py             # all statements, 25 to 30 s
    uv run python problems/four_colour_torus_decay/check_lemmas.py --controls  # each printed formula changed in turn

What is on the two sides. PRINTED holds the formulas and numbers of the two proofs, copied by hand; they appear only as the
claimed side of a comparison. The other side comes from the definitions in STATEMENT.md: a colouring s of a finite graph has the weight
w^(number of edges with equal ends), and partition functions and expectations are sums over listed colourings, or, where these are
too many, sums over rows with the matrix T_W of STATEMENT.md; the two ways are compared on small tori first. Proper colourings are the case
w = 0. Spectra are those of T_W itself.

The lemmas on doubling (PROOF.md 2 to 6, PROOF_POTTS.md 2 to 7) hold for every q and w that satisfy their hypotheses, so they are tested with q = 2 to 5 and
several w at sizes N = 2 and 4, where the hypotheses can be met on small tori.

One line is printed for each statement: A for PROOF.md, P for PROOF_POTTS.md, AP where the statement is the same in both. The exit code is 1 if
a case fails. With --controls each entry of PRINTED is replaced by a wrong one (CONTROLS), and the exit code is 1 if one of them is not noticed.
Floating point, with relative tolerance 1e-9 unless another is given. Each proof file lists what is not tested here.
"""

from __future__ import annotations

import sys
from collections import Counter
from collections.abc import Callable, Iterable
from functools import cache
from itertools import combinations, product
from math import ceil, comb, exp, log

import numpy as np

W3 = 61 / 256
PRIMES = (2**31 - 1, 2**31 - 19)
Model = tuple[int, float]  # the number of colours and the weight w

# The formulas of the two proofs ---------------------------------------------------------------------------------------

PRINTED: dict = {
    "f": lambda u: u**2 / (2 * (1 - u) ** 2),
    "power sums": lambda total, a, b: total ** (b / a),
    # PROOF.md: numbers
    "Z(8,8)": 424518796977565508499204,
    "Z(8,16)": 161485832045949677571622409088047299983902219364,
    "N_5": 16093427036586048393372508629924,
    "N_7": 9957281160574025947553252961665493116682036,
    "q_8, p_8": (0.17649, 0.10394),
    "A table q": (0.176490, 0.129652, 0.056090, 0.007733, 0.00012290),
    "A table p": (0.103933, 0.022966, 0.011096, 0.001766, 0.00003037),
    "fixed point": 0.2061,
    "A ratios even": (0.9199, 0.9054, 0.9253, 0.9325, 0.9351),
    "A ratios (2.2)": (0.9537, 0.9238),
    "A ratios any": (0.9574, 0.9472, 0.9423),
    "A rho": 0.96,
    "A rho even": 0.94,
    "A y": lambda q128: 2.1 * q128,
    "A trace bound": lambda k: 100 * exp(-k / 100),
    "A C(r)": lambda r: 2 * exp(max(20, r / 50)),
    # both: Lemmas 2 to 7
    "S after one purity": lambda u: u / (1 - u),
    "ratio after one purity": lambda u, n: (u / (1 - u)) ** (1 / n),
    "doubling p": lambda q, f: f(q),
    "doubling q": lambda q, f: f(1 - (1 - f(q)) * (1 - q) ** 2),
    "doubling factors": lambda z, n: (z(4 * n, 2 * n) / z(2 * n, 2 * n) ** 2) * (z(2 * n, 2 * n) / z(n, 4 * n)) ** 2,
    "even widths": lambda q, p: (1 - q) * (1 - p) ** 2,
    "all widths": lambda q, p, x: ((1 - q) * (1 - p)) ** x * (1 - 2 * q) / (1 - q) * (1 - p) ** 2,
    "(2.1) A": lambda q, p: (1 - q) * (1 - p),
    "(2.2)": lambda x, s, t, k: x**k * (1 - s**k) / (1 + t**k) ** 2,
    "P 7(b)": lambda x, s, p: x * (1 - s) * (1 - p) ** 2,
    "P 7(b) s": lambda x: (1 / x - 1) / 2,
    "P 7(b) x": lambda q, p2: (1 - q) * (1 - p2),
    "tail f": 0.51,
    "tail q": 2.1,
    "tail p": 0.12,
    "tail even": 0.72,
    "tail any": 1.91,
    # PROOF_POTTS.md: numbers
    "T_W": lambda es, et, same, w: np.power(w, (es + et) / 2) * np.power(w, same),
    "eigenvalues of B": lambda q, w: (q - 1 + w, w - 1),
    "P seeds": {4: (0.1765, 0.104), 5: (0.067, 0.037), 3: (0.193, 0.116)},
    "P shorter seeds": {4: (0.17, 0.098), 3: (0.185, 0.108)},
    "P rho": {4: 0.96, 5: 0.77, 3: 0.973},
    "P rho even": {4: 0.94, 5: 0.74, 3: 0.97},
    "P shorter rho": {4: (0.91, 0.94), 3: (0.94, 0.96)},
    "P K": {4: 128, 5: 24, 3: 256},
    "P a": {4: 1 / 100, 5: 1 / 100, 3: 1 / 125},
    "P table q": {4: (0.1765, 0.1297, 0.0562, 0.00775, 0.000124), 5: (0.067, 0.0116, 0.000277),
                  3: (0.193, 0.169, 0.114, 0.0404, 0.00377, 0.0000288)},
    "P table p": {4: (0.104, 0.0230, 0.0111, 0.00177, 0.0000305), 5: (0.037, 0.00258, 0.0000679),
                  3: (0.116, 0.0286, 0.0206, 0.00826, 0.000883, 0.00000714)},
    "P trace bound": lambda a, k: exp(-a * k),
    "P C(r)": lambda a, r: 2 * exp(max(20, 2 * a * r)),
    # sections 3 and 4
    "torus steps": lambda n, a, b, s1: n - (a - 1) - (b - 1) - s1,
    "E[A] power": lambda n, a: n - a + 1,
    "covariance": lambda e0, e1, e2, e3: 4 * (2 * e1 + e0 + e2 + 2 * e3),
    "short arcs": lambda e: 2 * e / (1 - e),
    "A case 1": 1700,
    "A case 2": (2400, 4100),
    "P case 1": 40,
    "P case 2": (24, 64),
    "A sum": 215000,
    "A limit": (2.2e5, 10),
    "P sum": lambda a: 32 / a,
    "distance": max,
    # section 5
    "ring length": lambda size: 4 * (size - 1),
    "(5.3) A": lambda F, size: F * size**2 - 6 * F * size,
    "(5.3) P": lambda q, F, size: F * size**2 - (6 * log(q) if q > 3 else 2 * log(3) + 4 * log(1 / W3)) * size,
    "windows in a cell": lambda half, r: (half - r + 1) ** 2,
    "row states A": lambda length: 4 * 3**length,
    "row states P": lambda q, length: q ** (length + 1),
    "(5.4) A": lambda length: 16 * 9**length,
    "(5.4) P": lambda q, length: q ** (2 * length + 1),
    "Y mean": lambda n, r: 4 * n * r,
    "Hoeffding": lambda t, n: t**2 * n**4 / 2,
    "delta": lambda p, pairs: p / (1 - p) + sum(-log((1 - q) * (1 - p)) / 2 / 4**i for i, (q, p) in enumerate(pairs)),
    "uncounted windows": lambda n, size, length, r: 2 * n * size + 4 * length**2 * r / n,
    "sites outside": lambda n, size: 2 * n * size,
    "bracket": lambda eps, n: -(eps**2) / (16 * n**2),
    "window share": lambda size, r: ((size - r + 1) / size) ** 2,
    "entropy split": lambda pi, inside, total: log(2) + pi * log(inside) + (1 - pi) * log(total),
    "average split": lambda mean, eps, pi: mean + eps + 2 * pi,
    "equal pairs": lambda size: size * (size - 1),
    # Corollary E
    "phi'": lambda same: -2 * same,
    "edges at distance": lambda d: 100 * (d + 1),
}

# One wrong version of every entry. --controls runs the section of the entry with it, and at least one statement must then fail.
CONTROLS: dict = {
    "f": lambda u: u**2 / (2 * (1 - u)),
    "power sums": lambda total, a, b: total ** (a / b),
    "Z(8,8)": 424518796977565608499204,
    "Z(8,16)": 161485832045949677571622409088047299983902219364 * 2,
    "N_5": 16093427036586058393372508629924,
    "N_7": 9957281160574025847553252961665493116682036,
    "q_8, p_8": (0.17648, 0.10394),
    "A table q": (0.176490, 0.129652, 0.056089, 0.007733, 0.00012290),
    "A table p": (0.103933, 0.022966, 0.011096, 0.001765, 0.00003037),
    "fixed point": 0.2071,
    "A ratios even": (0.9199, 0.9054, 0.9253, 0.9325, 0.9350),
    "A ratios (2.2)": (0.9537, 0.9237),
    "A ratios any": (0.9574, 0.9473, 0.9423),
    "A rho": 0.955,
    "A rho even": 0.935,
    "A y": lambda q128: 5 * q128,
    "A trace bound": lambda k: 7 * exp(-k / 25),
    "A C(r)": lambda r: 2 * exp(max(8, r / 50)),
    "S after one purity": lambda u: u / 2,
    "ratio after one purity": lambda u, n: (u / (1 - u)) ** (2 / n),
    "doubling p": lambda q, f: f(q) / 2,
    "doubling q": lambda q, f: f(q) ** 2,
    "doubling factors": lambda z, n: (z(4 * n, 2 * n) / z(2 * n, 2 * n) ** 2) * (z(2 * n, 2 * n) / z(n, 4 * n)),
    "even widths": lambda q, p: (1 - q) * (1 + p) ** 2,
    "all widths": lambda q, p, x: ((1 - q) * (1 - p)) ** x / (1 - q) * (1 + p) ** 2,
    "(2.1) A": lambda q, p: (1 - q) * (1 + p),
    "(2.2)": lambda x, s, t, k: x**k * (1 + s**k) / (1 - t**k) ** 2,
    "P 7(b)": lambda x, s, p: x * (1 + s) * (1 + p) ** 2,
    "P 7(b) s": lambda x: (1 / x - 1) / 4,
    "P 7(b) x": lambda q, p2: (1 - q) * (1 + p2),
    "tail f": 0.5,
    "tail q": 2.0,
    "tail p": 0.11,
    "tail even": 0.71,
    "tail any": 1.8,
    "T_W": lambda es, et, same, w: np.power(w, es + et) * np.power(w, same),
    "eigenvalues of B": lambda q, w: (q + w, w - 1),
    "P seeds": {4: (0.1764, 0.104), 5: (0.067, 0.037), 3: (0.193, 0.116)},
    "P shorter seeds": {4: (0.17, 0.098), 3: (0.18, 0.108)},
    "P rho": {4: 0.96, 5: 0.77, 3: 0.971},
    "P rho even": {4: 0.94, 5: 0.73, 3: 0.97},
    "P shorter rho": {4: (0.90, 0.94), 3: (0.94, 0.96)},
    "P K": {4: 64, 5: 24, 3: 256},
    "P a": {4: 1 / 100, 5: 1 / 100, 3: 1 / 50},
    "P table q": {4: (0.1765, 0.1297, 0.0562, 0.00775, 0.000124), 5: (0.067, 0.0115, 0.000277),
                  3: (0.193, 0.169, 0.114, 0.0404, 0.00377, 0.0000288)},
    "P table p": {4: (0.104, 0.0230, 0.0111, 0.00177, 0.0000305), 5: (0.037, 0.00258, 0.0000679),
                  3: (0.116, 0.0286, 0.0206, 0.00826, 0.000884, 0.00000714)},
    "P trace bound": lambda a, k: exp(-2 * a * k),
    "P C(r)": lambda a, r: 2 * exp(max(4, 2 * a * r)),
    "torus steps": lambda n, a, b, s1: n - a - b - s1,
    "E[A] power": lambda n, a: n - a,
    "covariance": lambda e0, e1, e2, e3: (e1 + e0 + e2 + e3) / 2,
    "short arcs": lambda e: e / 2,
    "A case 1": 1600,
    "A case 2": (2400, 4000),
    "P case 1": 39,
    "P case 2": (24, 60),
    "A sum": 214000,
    "A limit": (2.2e5, 9.9),
    "P sum": lambda a: 20 / a,
    "distance": min,
    "ring length": lambda size: 4 * size,
    "(5.3) A": lambda F, size: F * (size + 1) ** 2,
    "(5.3) P": lambda q, F, size: F * (size + 1) ** 2,
    "windows in a cell": lambda half, r: (half + 2 - r) ** 2,
    "row states A": lambda length: 3**length,
    "row states P": lambda q, length: q**length,
    "(5.4) A": lambda length: 1.2**length,
    "(5.4) P": lambda q, length: 1.2**length,
    "Y mean": lambda n, r: n * (r - 1),
    "Hoeffding": lambda t, n: 0,
    "delta": lambda p, pairs: 0.0,
    "uncounted windows": lambda n, size, length, r: n * size,
    "sites outside": lambda n, size: n * size,
    "bracket": lambda eps, n: -(eps**2) / (8 * n**2),
    "window share": lambda size, r: ((size - r) / size) ** 2,
    "entropy split": lambda pi, inside, total: pi * log(inside) + (1 - pi) * log(total),
    "average split": lambda mean, eps, pi: mean + eps + pi / 2,
    "equal pairs": lambda size: size**2,
    "phi'": lambda same: -same,
    "edges at distance": lambda d: 10 * (d + 1),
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
        """Equal up to tol, relative to the larger side where that exceeds 1."""
        left, right = np.broadcast_arrays(np.asarray(left, dtype=float), np.asarray(right, dtype=float))
        self.holds(name, abs(left - right) <= tol * np.maximum(1, np.maximum(abs(left), abs(right))), (left, right))

    def same(self, name: str, left: np.ndarray, right: np.ndarray) -> None:
        """Two equal matrices; one case."""
        self.equal(name, abs(left - right).max() / abs(right).max(), 0)

    def most(self, name: str, left: object, right: object, tol: float = 1e-9) -> None:
        """left <= right, up to the same tolerance."""
        left, right = np.broadcast_arrays(np.asarray(left, dtype=float), np.asarray(right, dtype=float))
        self.holds(name, left <= right + tol * np.maximum(1, abs(right)), (left, right))


# Objects from the definitions ------------------------------------------------------------------------------------------


def lattice(n: int, m: int, periodic: tuple[bool, bool] = (True, True), simple: bool = False) -> tuple[list, list]:
    """Sites and edges of an n x m box; a periodic side of length 2 has double edges unless `simple`."""
    sites = list(product(range(n), range(m)))
    edges = []
    for i, j in sites:
        if i + 1 < n or periodic[0]:
            edges.append(((i, j), ((i + 1) % n, j)))
        if j + 1 < m or periodic[1]:
            edges.append(((i, j), (i, (j + 1) % m)))
    if simple:
        edges = [tuple(e) for e in {tuple(sorted(e)) for e in edges}]
    return sites, edges


@cache
def colourings(n: int, m: int, q: int, proper: bool, periodic: tuple[bool, bool] = (True, True),
               simple: bool = False) -> tuple[np.ndarray, np.ndarray]:
    """All colourings of the box or torus (only those without equal pairs if `proper`), site by site, as an array
    with one column per site, and the numbers of equal pairs."""
    sites, edges = lattice(n, m, periodic, simple)
    index = {x: k for k, x in enumerate(sites)}
    states, pairs = np.zeros((1, 0), dtype=np.int8), np.zeros(1, dtype=int)
    for k in range(len(sites)):
        states = np.hstack([np.repeat(states, q, 0), np.tile(np.arange(q, dtype=np.int8), len(states))[:, None]])
        pairs = np.repeat(pairs, q)
        for a, b in edges:
            if max(index[a], index[b]) == k:
                pairs = pairs + (states[:, index[a]] == states[:, index[b]])
        if proper:
            states, pairs = states[pairs == 0], pairs[pairs == 0]
    return states, pairs


def weights(pairs: np.ndarray, w: float) -> np.ndarray:
    return np.power(float(w), pairs)  # 0^0 = 1


@cache
def words(q: int, length: int) -> np.ndarray:
    return np.array(list(product(range(q), repeat=length)), dtype=np.int8)


def row_pairs(s: np.ndarray, cyclic: bool) -> np.ndarray:
    """Equal pairs inside each word, on the cycle (length 2: a double edge) or on the path."""
    inner = (s[:, 1:] == s[:, :-1]).sum(1)
    return inner + (s[:, 0] == s[:, -1]) if cyclic else inner


def row_matrix(q: int, w: float, length: int, cyclic: bool = True) -> np.ndarray:
    """T_W of STATEMENT.md on the words with positive weight: entries w^(e(s)/2 + #{s_i = t_i} + e(t)/2)."""
    s = words(q, length)
    e = row_pairs(s, cyclic)
    if w == 0:
        s, e = s[e == 0], e[e == 0]
    same = sum((s[:, None, i] == s[None, :, i]).astype(int) for i in range(length))
    half = np.power(w, e / 2)
    return half[:, None] * np.power(float(w), same) * half[None, :]


@cache
def spectrum(q: int, w: float, length: int) -> np.ndarray:
    """Eigenvalues of T_W, the largest first."""
    return np.linalg.eigvalsh(row_matrix(q, w, length))[::-1]


def ratios(q: int, w: float, length: int) -> np.ndarray:
    values = spectrum(q, w, length)
    return abs(values[1:]) / values[0]


def S(q: int, w: float, length: int, k: float) -> float:
    return float((ratios(q, w, length) ** k).sum())


@cache
def starts(q: int, length: int, cyclic: bool) -> tuple[np.ndarray, np.ndarray]:
    """One word from each class under colour permutations and rotations and reflections (or the reversal), and the class sizes."""
    s = words(q, length)
    best = None
    turns = range(length) if cyclic else (0,)
    for image in (np.roll(s[:, ::d], k, 1) for k in turns for d in (1, -1)):
        # rename the colours in the order in which they appear
        name = np.full((len(s), q), -1, dtype=np.int8)
        used = np.zeros(len(s), dtype=np.int8)
        code = np.zeros(len(s), dtype=np.int64)
        for i in range(length):
            old = name[np.arange(len(s)), image[:, i]]
            new = np.where(old < 0, used, old)
            used = used + (old < 0)
            name[np.arange(len(s)), image[:, i]] = new
            code = code * q + new
        best = code if best is None else np.minimum(best, code)
    _, first, size = np.unique(best, return_index=True, return_counts=True)
    return first, size


@cache
def long_traces(q: int, w: float, length: int, cyclic: bool, top: int) -> dict[int, float]:
    """tr T^(2k) for k <= top, as the sum over starting words s of |T^k e_s|^2, for rows too long for a dense matrix.
    T is applied one site at a time. One word per symmetry class is enough (Lemma 1 of both proofs, tested below)."""
    first, size = starts(q, length, cyclic)
    half = np.power(w, row_pairs(words(q, length), cyclic) / 2)
    first, size = first[half[first] > 0], size[half[first] > 0]
    out = dict.fromkeys(range(2, 2 * top + 1, 2), 0.0)
    for part in range(0, len(first), 64):
        x = np.zeros((len(first[part : part + 64]), len(half)))
        x[np.arange(len(x)), first[part : part + 64]] = 1
        for k in range(1, top + 1):
            x = (x * half).reshape(len(x), *[q] * length)
            for axis in range(1, length + 1):
                x = x.sum(axis, keepdims=True) + (w - 1) * x
            x = x.reshape(len(x), -1) * half
            out[2 * k] += float((size[part : part + 64] * (x * x).sum(1)).sum())
    return out


@cache
def trace_residue(q: int, length: int, cyclic: bool, power: int, prime: int) -> int:
    """tr T^power modulo a prime below 2^31 for proper colourings (w = 0), as in long_traces, in integers."""
    first, size = starts(q, length, cyclic)
    alive = (row_pairs(words(q, length), cyclic) == 0).astype(np.int64)
    first, size = first[alive[first] > 0], size[alive[first] > 0]
    x = np.zeros((len(first), len(alive)), dtype=np.int64)
    x[np.arange(len(x)), first] = 1
    for _ in range(power // 2):
        x = x.reshape(len(x), *[q] * length)
        for axis in range(1, length + 1):
            x = x.sum(axis, keepdims=True) - x
            if axis % 8 == 0:
                x %= prime
        x = x.reshape(len(x), -1) * alive % prime
    return int(sum(int(n) * int((row * row % prime).sum()) for n, row in zip(size, x, strict=True)) % prime)


def dense(q: int, w: float, length: int) -> bool:
    return q**length <= 1100 or (w == 0 and q * (q - 1) ** (length - 1) <= 1100)


def Z(q: int, w: float, n: int, m: int) -> float:
    """The partition function of the n x m torus, read along the longer rows that a dense matrix allows."""
    for a, b in sorted([(n, m), (m, n)], key=lambda x: x[1]):
        if dense(q, w, b):
            return float((spectrum(q, w, b) ** a).sum())
    n, m = max(n, m), min(n, m)
    if n % 2:
        n, m = m, n
    return long_traces(q, w, m, True, 8)[n]


def strip(q: int, w: float, around: int, height: int) -> float:
    """The partition function N_h of C_around x P_h, h = height."""
    return long_traces(q, w, height, False, around // 2)[around]


def closed(P: dict) -> Callable:
    """The recursion of the proofs for upper bounds of (q_N, p_N) from those at the first N."""

    def chain(q: float, p: float, steps: int) -> list[tuple[float, float]]:
        out = [(q, p)]
        for _ in range(steps):
            q = out[-1][0]
            out.append((P["doubling q"](q, P["f"]), P["doubling p"](q, P["f"])))
        return out

    return chain


# Small models for the lemmas on doubling: q, w, and whether the widths 6 to 8 are cheap.
MODELS: tuple[Model, ...] = ((4, 0.0), (3, W3), (3, 0.6), (3, 0.9), (2, 0.4), (2, 0.6), (2, 0.8), (4, 0.25), (4, 0.7), (5, 0.0), (5, 0.4))
WIDE: tuple[Model, ...] = MODELS[:8]


def widths(model: Model) -> list[int]:
    return [length for length in range(2, 9) if dense(*model, length)]


# Sections of the proofs --------------------------------------------------------------------------------------------------


def traces(P: dict, book: Book) -> None:
    """PROOF.md 0 and 1, PROOF_POTTS.md 0 and 1."""
    for n, m in ((2, 2), (2, 3), (3, 2), (2, 5), (4, 2), (3, 3), (4, 3), (3, 4), (5, 3)):
        count = len(colourings(n, m, 4, True, simple=True)[0])
        book.equal("A (0.1) Z(n,W) = tr T_W^n", count, (spectrum(4, 0, m) ** n).sum())
    for q, w, n, m in ((4, 0.3, 2, 2), (4, 0.3, 3, 2), (3, W3, 2, 3), (3, W3, 3, 3), (3, 0.0, 3, 2), (3, 0.5, 5, 2), (5, 0.2, 2, 3),
                       (2, 0.6, 4, 4), (2, 0.6, 5, 3), (2, 0.6, 2, 7), (4, 1.0, 2, 3)):
        states, pairs = colourings(n, m, q, False)
        s = words(q, m)
        same = sum((s[:, None, i] == s[None, :, i]).astype(int) for i in range(m))
        e = row_pairs(s, True)
        matrix = P["T_W"](e[:, None], e[None, :], same, w)
        book.equal("P (1.1) Z(n,W) = tr T_W^n, double edges for n = 2 or W = 2", weights(pairs, w).sum(),
                   np.trace(np.linalg.matrix_power(matrix, n)))
        poly = np.bincount(pairs)
        grid = [(poly * x ** np.arange(len(poly))).sum() for x in np.linspace(0, 1, 11)]
        book.most("P: Z(n,m;w) does not decrease in w", grid[:-1], grid[1:])
        letters = np.ones((q, q)) + (w - 1) * np.eye(q)
        big, small = P["eigenvalues of B"](q, w)
        found = np.linalg.eigvalsh(np.power(float(w), same))
        wanted = np.sort(np.concatenate([[big ** (m - k) * small**k] * (comb(m, k) * (q - 1) ** k) for k in range(m + 1)]))
        book.equal("P: eigenvalues of B", found, wanted, 1e-7)
        book.equal("P: eigenvalues of B", np.linalg.eigvalsh(letters), [small] * (q - 1) + [big])
    for q, w in MODELS:
        for n, m in combinations(widths((q, w))[:4], 2):
            book.equal("AP Z(n,m) = Z(m,n)", (spectrum(q, w, n) ** m).sum(), (spectrum(q, w, m) ** n).sum())

    rng = np.random.default_rng(1)
    for a, b in ((1, 2), (2, 2), (2, 5), (1.5, 1.7), (8, 9)):
        x = rng.exponential(size=(40, 6)) ** 3
        x[:5, 1:] = 0
        book.most("AP (0.2), (1.2) power sums", (x**b).sum(1), P["power sums"]((x**a).sum(1), a, b))
    for q, w in MODELS:
        for length in widths((q, w)):
            values, vectors = np.linalg.eigh(row_matrix(q, w, length)) if length < 5 else (spectrum(q, w, length)[::-1], None)
            top = values[-1]
            book.holds("AP L_W is the spectral radius, positive and simple", [top > 0, top >= abs(values).max(), top > values[-2] + 1e-9])
            if vectors is not None:
                v = vectors[:, -1]
                book.holds("AP L_W has a nonnegative eigenvector", (v > -1e-9).all() or (v < 1e-9).all())
            powers = [S(q, w, length, k) for k in (0.5, 1, 1.5, 2, 5, 9)]
            book.most("AP S_W(k) does not increase in k", powers[1:], powers[:-1])

    # Lemma 1, all words against one per class
    for q, w, length, cyclic in ((4, 0.0, 3, True), (4, 0.0, 4, False), (3, W3, 4, True), (3, 0.5, 5, False), (2, 0.6, 6, True), (5, 0.4, 3, True)):
        full = row_matrix(q, w, length, cyclic)
        for k in (1, 2, 5):
            book.equal("AP Lemma 1", np.trace(np.linalg.matrix_power(full, 2 * k)), long_traces(q, w, length, cyclic, 8)[2 * k])
        if w > 0:
            s = words(q, length)
            D = np.diag(np.power(w, row_pairs(s, cyclic)))
            B = np.power(w, sum((s[:, None, i] == s[None, :, i]).astype(int) for i in range(length)))
            for k in (1, 3):
                y = B @ np.linalg.matrix_power(D @ B, k - 1) @ D**0.5
                book.equal("P Lemma 1: |T^k e_s|^2 = sum of D(t) y(t)^2", (np.linalg.matrix_power(full, k) ** 2).sum(0), np.diag(D) @ y**2)
                G = B @ np.linalg.matrix_power(D @ B, k - 1)
                book.equal("P Lemma 1: tr T^(2k) = sum of D(s) D(t) G(s,t)^2", np.trace(np.linalg.matrix_power(full, 2 * k)),
                           np.diag(D) @ G**2 @ np.diag(D))

    # the strips C_n x P_h, read both ways and from the definition
    for q, w, n, h in ((4, 0.0, 4, 2), (4, 0.0, 4, 3), (3, 0.5, 4, 2), (2, 0.6, 4, 4), (2, 0.6, 6, 3), (4, 0.0, 6, 2)):
        states, pairs = colourings(n, h, q, w == 0, (True, False))
        total = weights(pairs, w).sum()
        half = np.power(w, row_pairs(words(q, n), True) / 2)
        half = half[half > 0]
        T = row_matrix(q, w, n)
        book.equal("AP (1.1), (2.1) N_h = tr M_h^n = <x, T^(h-1) x>", [strip(q, w, n, h), half @ np.linalg.matrix_power(T, h - 1) @ half], total)
    for q, w, n in ((4, 0.0, 4), (4, 0.0, 6), (3, W3, 4), (3, W3, 6), (2, 0.5, 8), (5, 0.4, 4)):
        for h in (3, 5, 7):
            if q**h < 20000:
                quotient = strip(q, w, n, h) / strip(q, w, n, h - 2)
                book.most("AP the seed: N_h/N_(h-2) <= L^2, L^(2N) <= Z(2N,2N)", quotient, spectrum(q, w, n)[0] ** 2)
                book.most("AP the seed: N_h/N_(h-2) <= L^2, L^(2N) <= Z(2N,2N)", quotient ** (n // 2), Z(q, w, n, n))

    for name, value in (("Z(8,8)", Z(4, 0, 8, 8)), ("Z(8,16)", Z(4, 0, 16, 8)), ("N_5", strip(4, 0, 16, 5)), ("N_7", strip(4, 0, 16, 7))):
        book.equal("A 1. the four large counts (first 12 digits, and two residues)", value / P[name], 1, 1e-12)
        length, cyclic, power = {"Z(8,8)": (8, True, 8), "Z(8,16)": (8, True, 16), "N_5": (5, False, 16), "N_7": (7, False, 16)}[name]
        book.holds("A 1. the four large counts (first 12 digits, and two residues)", [trace_residue(4, length, cyclic, power, x) == P[name] % x for x in PRIMES])


def doubling(P: dict, book: Book) -> None:
    """PROOF.md 2, Lemmas 2 to 6, and PROOF_POTTS.md 2, Lemmas 2 to 7."""
    f = P["f"]
    rng = np.random.default_rng(2)
    for size in (2, 3, 10):
        x = rng.exponential(size=(300, size)) ** 4
        x /= x.sum(1, keepdims=True)
        x = np.concatenate([x, np.array([[k / 20, 1 - k / 20, *[0] * (size - 2)] for k in range(1, 20)])])
        two, four = (x**2).sum(1), (x**4).sum(1)
        book.most("AP Lemma 2", 1 - four / two**2, f(1 - two))
        cross = sum(x[:, i] * x[:, j] for i, j in combinations(range(size), 2))
        book.equal("AP Lemma 2: the two identities", cross, (1 - two) / 2)
        book.equal("AP Lemma 2: the two identities", two**2 - four, 2 * sum((x[:, i] * x[:, j]) ** 2 for i, j in combinations(range(size), 2)))
    grid = np.linspace(0, 0.9, 50)
    book.most("AP f increases", f(grid[:-1]), f(grid[1:]))

    for q, w in MODELS:
        for length in widths((q, w)):
            for n in (2, 4, 6, 8, 12):
                u = 1 - Z(q, w, 2 * n, length) / Z(q, w, n, length) ** 2
                if 1e-10 < u < 0.5:  # below that u is only rounding
                    book.most("AP Lemma 3", S(q, w, length, n), P["S after one purity"](u))
                    book.most("AP Lemma 3", ratios(q, w, length).max(), P["ratio after one purity"](u, n), 1e-7)

    used = Counter()
    for model in MODELS:
        q, w = model

        def z(n: int, m: int, model: Model = model) -> float:
            return Z(*model, n, m)

        sizes = (2, 4) if model in WIDE else (2,)
        for n in sizes:
            q_n = 1 - z(2 * n, 2 * n) / z(n, 2 * n) ** 2
            p_n = 1 - z(2 * n, n) / z(n, n) ** 2
            book.holds("AP q_N and p_N lie in [0,1)", [0 <= q_n < 1, 0 <= p_n < 1])
            p_2n = 1 - z(4 * n, 2 * n) / z(2 * n, 2 * n) ** 2
            book.most("AP Lemma 4: p_2N", p_2n, P["doubling p"](q_n, f))
            book.most("AP Lemma 4: Z(N,4N) <= Z(N,2N)^2", z(4 * n, n), z(n, 2 * n) ** 2)
            if n == 2 and model in WIDE:
                book.equal("AP Lemma 4: the factorization", z(2 * n, 4 * n) / z(n, 4 * n) ** 2, P["doubling factors"](z, n))
                if f(q_n) <= 1:
                    q_2n = 1 - z(8, 8) / z(4, 8) ** 2
                    book.most("AP Lemma 4: q_2N", q_2n, P["doubling q"](q_n, f))
                    used["doubling"] += 1
            top, low = (spectrum(q, w, x)[0] if dense(q, w, x) else None for x in (2 * n, n))
            for length in range(n, 9):
                if length % 2 == 0 and length <= 2 * n:
                    book.most("AP even widths (A Lemma 5, P Lemma 6)", P["even widths"](q_n, p_n), z(2 * n, length) / z(n, length) ** 2)
                if q_n < 0.5 and p_n < 0.5 and (dense(q, w, length) or dense(q, w, 2 * n)):
                    book.most("AP all widths (A Lemma 6, P Lemma 7(a))", P["all widths"](q_n, p_n, length / n), z(2 * n, length) / z(n, length) ** 2)
                    used["all widths"] += 1
            if top is None or low is None:
                continue
            if q_n < 0.5 and p_n < 0.5:
                book.most("AP (2.1): L_2N^N >= (1-q)(1-p) L_N^(2N)", P["(2.1) A"](q_n, p_n), top**n / low ** (2 * n))
                book.equal("AP Z(N,2N) = (1 - p_N) Z(N,N)^2 >= (1 - p_N) L_N^(2N)", z(n, 2 * n), (1 - p_n) * z(n, n) ** 2)
                book.most("AP Z(N,2N) = (1 - p_N) Z(N,N)^2 >= (1 - p_N) L_N^(2N)", (1 - p_n) * low ** (2 * n), z(n, 2 * n))
            # (2.2) and Lemma 7(b): the seed at N in place of 8, with the exact quotient of N_h
            if q**5 < 5000:
                g = strip(q, w, 2 * n, 5) / strip(q, w, 2 * n, 3)
                x = g**n / z(n, 2 * n) ** 2
                s, t = z(n, 2 * n) / g ** (n / 2) - 1, p_n / (1 - p_n)
                book.most("A S_2N(N) <= s, S_N(N) <= t", [S(q, w, 2 * n, n), S(q, w, n, n)], [s, t])
                if s < 1 and t < 1:
                    for k in (1, 2):
                        for length in range(n * k, min(2 * n * k, 8) + 1):
                            if dense(q, w, length):
                                book.most("A (2.2)", P["(2.2)"](x, s, t, k), z(2 * n, length) / z(n, length) ** 2)
                                used["(2.2)"] += 1
                seeds = [x]
            else:
                seeds = []
            seeds.append(P["P 7(b) x"](q_n, p_2n))
            seeds.append(min(1.0, top ** (2 * n) / z(n, 2 * n) ** 2))  # the largest x that the lemma allows
            for x in seeds:
                book.most("P Lemma 7(b): the choices of x", x, top ** (2 * n) / z(n, 2 * n) ** 2)
                s = P["P 7(b) s"](x)
                if s < 1 and p_n < 0.5:
                    book.most("P Lemma 7(b): S_2N(N) <= s", S(q, w, 2 * n, n), s)
                    for length in range(n, 2 * n + 1):
                        if dense(q, w, length):
                            book.most("P Lemma 7(b)", P["P 7(b)"](x, s, p_n), z(2 * n, length) / z(n, length) ** 2)
                            used["7(b)"] += 1
    book.holds("AP the hypotheses were met often enough", [used[k] >= 10 for k in ("(2.2)", "7(b)", "all widths")] + [used["doubling"] >= 4], used)


def numbers_a(P: dict, book: Book) -> None:
    """PROOF.md 2: the seed, the table, Lemma 7, the cases of Theorem A, Lemma 8."""
    chain = closed(P)
    y_of, rho, rho_e = P["A y"], P["A rho"], P["A rho even"]
    z88, z816 = Z(4, 0, 8, 8), Z(4, 0, 16, 8)
    g = strip(4, 0, 16, 7) / strip(4, 0, 16, 5)
    q8, p8 = 1 - g**8 / z816**2, 1 - z816 / z88**2
    book.holds("A the seed q_8 < 0.17649, p_8 < 0.10394", [q8 < P["q_8, p_8"][0], p8 < P["q_8, p_8"][1]], (q8, p8))
    rows = chain(q8, p8, 4)
    for (q, p), q_print, p_print, unit in zip(rows, P["A table q"], P["A table p"], (1e-6,) * 4 + (1e-8,), strict=True):
        book.holds("A the table of q_N and p_N, rounded up", [0 <= q_print - q < unit * 1.01, 0 <= p_print - p < unit * 1.01], (q, p))
    step = lambda q: P["doubling q"](q, P["f"])  # noqa: E731
    point = P["fixed point"]
    book.holds("A the fixed point near 0.2061", [abs(step(point) - point) < 2e-4, step(point - 0.001) < point - 0.001, step(point + 0.001) > point + 0.001])

    def up(x: float) -> float:
        return ceil(x * 1e4) / 1e4

    for q, p, n, shown in zip(*zip(*rows), (8, 16, 32, 64, 128), P["A ratios even"], strict=True):
        u = 1 - (1 - q) * (1 - p) ** 2
        r = (u / (1 - u)) ** (1 / n)
        book.holds("A Theorem A, case 2", [abs(up(r) - shown) < 1e-9, r <= rho_e, u < 0.5], r)
    s, t = z816 / g**4 - 1, p8 / (1 - p8)
    book.most("A S_8(8) <= t from the spectrum of the 8-ring", z88 / leading(4, 0.0, 8) ** 8 - 1, t)
    for k, shown in zip((1, 2), P["A ratios (2.2)"], strict=True):
        u = 1 - P["(2.2)"](1 - 0.17649, s, t, k)
        r = (u / (1 - u)) ** (1 / 8)
        book.holds("A Theorem A, case 3", [abs(up(r) - shown) < 1e-9, r <= rho, u < 0.5, s < 1, t < 1], r)
        for length in range(8 * k, 16 * k + 1):
            if length in (8, 9):  # the only widths of case 3 whose traces are in reach here
                book.most("A Theorem A, case 3: Z(16,W)/Z(8,W)^2 at W = 8, 9", 1 - u, Z(4, 0, 16, length) / Z(4, 0, 8, length) ** 2)
    for (q, p), n, shown in zip(rows[2:], (32, 64, 128), P["A ratios any"], strict=True):
        u = 1 - (1 - q) * (1 - 2 * q) * (1 - p) ** 4
        book.equal("A Theorem A, case 4: the bound of Lemma 6 at W = 2 N", 1 - u, P["all widths"](q, p, 2))
        r = (u / (1 - u)) ** (1 / n)
        book.holds("A Theorem A, case 4", [abs(up(r) - shown) < 1e-9, r <= rho, u < 0.5], r)
    for length in range(2, 9):
        u = 1 - Z(4, 0, 16, length) / Z(4, 0, 8, length) ** 2
        book.holds("A Theorem A, case 1", [u < 0.5, (u / (1 - u)) ** (1 / 8) <= (rho if length % 2 else rho_e)], u)
    for length in range(2, 8):
        r = ratios(4, 0, length).max() if length < 7 else second_ratio()
        book.holds("A Theorem A for W = 2 to 7, from the spectrum", r <= (rho if length % 2 else rho_e), r)

    # Lemma 7
    small = np.linspace(1e-6, 1e-3, 200)
    f = P["f"]
    book.holds("AP the tail for q <= 1/1000: f(q) <= 0.51 q^2 and so on", np.concatenate([
        f(small) <= P["tail f"] * small**2, (1 - small) ** 2 >= 0.5, 1 - (1 - f(small)) * (1 - small) ** 2 <= 2 * small,
        f(2 * small) <= P["tail q"] * small**2, P["doubling q"](small, f) <= f(2 * small) * (1 + 1e-12)]))
    y = y_of(P["A table q"][-1])
    book.holds("A Lemma 7: y < 2.6 * 10^-4", y < 2.6e-4, y)
    for j, (q, p) in enumerate(chain(P["A table q"][-1], P["A table p"][-1], 5)):
        book.holds("A Lemma 7", [q <= y ** (2**j) / P["tail q"] * (1 + 1e-9), p <= y ** (2**j), j == 0 or p <= P["tail p"] * y ** (2**j)], (j, q, p))
        if j:
            z = y ** (2**j)
            for low, share in ((1 - P["even widths"](q, p), P["tail even"]), (1 - P["all widths"](q, p, 2), P["tail any"])):
                book.most("A Theorem A, case 5: the bounds for u", low, share * z, 1e-15)
            book.holds("A Theorem A, case 5: the bounds for u",
                       [q + 2 * p <= P["tail even"] * z, 3 * q + 4 * p <= P["tail any"] * z,
                        P["tail even"] * z / (1 - P["tail even"] * y**2) <= z, P["tail any"] * z / (1 - P["tail any"] * z) <= 2 * z])
    # the constants 0.72 and 1.91 with q_N and p_N at their largest
    q, p = 1 / P["tail q"], P["tail p"]
    book.holds("AP the constants 0.72 and 1.91", [q + 2 * p <= P["tail even"], 3 * q + 4 * p <= P["tail any"], P["tail f"] / 4.41 <= p])
    book.holds("A Theorem A, case 5: y against powers of rho",
               [y <= rho_e**128, 2 * y**2 <= rho**256, y <= rho**128, *(2 * y**k <= rho ** (128 * k) for k in range(2, 9))])
    for length in (*range(2, 200), *range(200, 5000, 37)):
        n = 8 if length <= 32 else 8 * 2 ** int(np.floor(np.log2(length / 8)))
        book.holds("A Corollary after Theorem A: N'(W) <= max(8, W)", n <= max(8, length) and (length <= 32 or 2 * n > length))
    for length in range(2, 7):
        book.most("A Corollary after Theorem A: S_W(8) <= 1", S(4, 0, length, 8), 1)

    # Lemma 8
    bound = P["A trace bound"]
    for length in range(2, 7):
        for k in range(ceil(100 * log(length)), 1500, 7):
            book.most("A Lemma 8, from the spectrum", S(4, 0, length, k), bound(k), 1e-300)
    book.holds("A Lemma 8: numbers", [y <= exp(-7.68), y**25 * (11 / 4) ** 192 <= 1, exp(1.28) < 4, 6 * exp(-5.12) < 0.04, log(0.96) < -0.04,
                                      len(row_matrix(4, 0, 2)) <= 24, len(row_matrix(4, 0, 3)) == 24, 23 <= bound(128)])
    for k in (*range(128, 1200, 11), *range(1200, 20000, 531)):
        n = 128 * 2 ** int(np.floor(np.log2(k / 128)))
        e = exp(-0.06 * n)
        book.holds("A Lemma 8 (ii), (iii)", [k / 2 < n <= k, y ** (n / 128) <= e, rho ** (k / 2) <= exp(-0.02 * k) <= bound(k)])
        for length in {n, 3 * n // 2, *(int(exp(k / 100) * c) for c in (0.3, 1) if k < 5000)}:
            if n <= length <= exp(k / 100):
                x = length / n
                u = 1 - P["all widths"](e, e, x)
                book.holds("A Lemma 8 (ii), (iii)", [u <= 6 * x * e + 1e-15, 6 * x * e <= 6 * exp(-0.04 * n), u < 0.04,
                                                     6 * x * e / (1 - 6 * x * e) <= 7 * exp(-0.04 * n), 7 * exp(-0.02 * k) <= bound(k)], (k, length))
    book.holds("A Remarks: decay length below 17", [1 / abs(log(0.94)) < 17])


@cache
def leading(q: int, w: float, length: int) -> float:
    """L_W by the power method, with T_W applied one site at a time. The Rayleigh quotient is a lower bound."""
    half = np.power(w, row_pairs(words(q, length), True) / 2)
    x = half / np.linalg.norm(half)
    value = 0.0
    for _ in range(200):
        y = (x * half).reshape([q] * length)
        for axis in range(length):
            y = y.sum(axis, keepdims=True) + (w - 1) * y
        y = y.ravel() * half
        value = float(x @ y)
        x = y / np.linalg.norm(y)
    return value


@cache
def second_ratio() -> float:
    """The largest |lambda|/L_7 for 4-colourings, from the full spectrum of the 2184 x 2184 matrix T_7."""
    values = np.linalg.eigvalsh(row_matrix(4, 0.0, 7))
    return float(max(values[-2], -values[0]) / values[-1])


def numbers_p(P: dict, book: Book) -> None:
    """PROOF_POTTS.md 2: Lemma 5 at single weights, the tables, Lemma 8, Theorem A, Lemma 9."""
    chain = closed(P)
    first = {4: 8, 5: 6, 3: 8}
    ranges = {4: 0.0, 5: 0.0, 3: W3}
    cases = [(q, first[q], P["P seeds"][q], (P["P rho even"][q], P["P rho"][q]), P["P K"][q], w) for q, w in
             ((4, 0.0), (4, 0.25), (5, 0.0), (5, 0.4), (3, W3), (3, 0.6))]
    cases += [(q, 6, P["P shorter seeds"][q], P["P shorter rho"][q], 96, w) for q, w in ((4, 3 / 32), (4, 0.4), (3, 19 / 64), (3, 0.6))]
    for q, n, (q_seed, p_seed), (rho_e, rho), top, w in cases:
        name = "P Lemma 5, at single w" if n == first[q] else "P the two shorter ranges, at single w"
        z = Z(q, w, 2 * n, n)
        book.most(name, 1 - z / Z(q, w, n, n) ** 2, p_seed, 0)
        h = {4: 7, 5: 5, 3: 9}[q] if n == first[q] else 5
        if h < 9:  # C_16 x P_9 is too slow here
            quotient = strip(q, w, 2 * n, h) / strip(q, w, 2 * n, h - 2)
            book.most(name, (1 - q_seed) * z**2, quotient**n, 1e-12)
        for length in range(2, n):
            g = rho if length % 2 else rho_e
            book.most(name + ": W < N_0", Z(q, w, n, length) ** 2, Z(q, w, 2 * n, length) * (1 + g**n))

        # Theorem A for all widths, from the seeds
        rows = chain(q_seed, p_seed, 1 + int(np.log2(top // n)))
        for i, (a, b) in enumerate(rows[:-1]):
            size = n * 2**i
            x = (1 - q_seed) if i == 0 else P["P 7(b) x"](a, rows[i + 1][1])
            even = 1 - P["even widths"](a, b)
            every = 1 - P["P 7(b)"](x, P["P 7(b) s"](x), b)
            book.holds("P Theorem A, case 2", [even < 0.5, even / (1 - even) <= rho_e**size, every < 0.5, every / (1 - every) <= rho**size],
                       (q, size, even, every))
        book.holds("P the level K is the first with q_K <= 1/1000", [rows[-2][0] <= 1e-3, all(a > 1e-3 for a, _ in rows[:-2])])
        y = P["tail q"] * rows[-2][0]
        book.holds("P Lemma 8 and Theorem A, case 3", [rows[-2][1] <= y, y <= rho_e**top, 2 * y**2 <= rho ** (2 * top), y <= rho**top, y**2 < 1e-5])
        for j, (a, b) in enumerate(chain(*rows[-2], 4)):
            zj = y ** (2**j)
            book.holds("P Lemma 8 and Theorem A, case 3", [a <= zj / P["tail q"] * (1 + 1e-9), b <= zj, j == 0 or b <= P["tail p"] * zj])
            if j:
                book.holds("P Lemma 8 and Theorem A, case 3", [a + 2 * b <= P["tail even"] * zj, 1 - (1 - a) * (1 - 2 * a) * (1 - b) ** 4 <= P["tail any"] * zj + 1e-15,
                                                               P["tail even"] * zj / (1 - P["tail even"] * zj) <= zj, P["tail any"] * zj / (1 - P["tail any"] * zj) <= 2 * zj])
        if n != first[q]:
            continue
        for shown, column in ((P["P table q"][q], 0), (P["P table p"][q], 1)):
            for i, value in enumerate(shown):
                unit = 10.0 ** (np.floor(np.log10(value)) - 2)
                book.holds("P the tables, rounded up", -1e-12 <= value - rows[i][column] <= unit * 1.01, (q, i, value, rows[i][column]))

        # Lemma 9
        a = P["P a"][q]
        bound = P["P trace bound"]
        book.holds("P Lemma 9: numbers", [y <= (11 / 4) ** (-4 * a * top), rho <= (11 / 4) ** (-2 * a), log(2) / a > 69,
                                          q == 5 or exp(a * top) < 8, q != 5 or top < 69])
        for length in widths((q, w)):
            if length < 7:
                for k in range(ceil(log(length) / a), 900, 7):
                    book.most("P Lemma 9, from the spectrum", S(q, w, length, k), bound(a, k), 1e-300)
        for k in (*range(70, 1200, 11), *range(1200, 20000, 531)):
            if k < top:
                book.holds("P Lemma 9 (i), (ii)", rho ** (k - 8) <= exp(-2 * a * (k - 8)) <= bound(a, k))
                continue
            size = top * 2 ** int(np.floor(np.log2(k / top)))
            e = exp(-4 * a * size)
            book.holds("P Lemma 9 (i), (ii)", [y ** (size / top) <= e, rho ** (k / 2) <= bound(a, k)])
            for length in {size, 3 * size // 2, *(int(exp(a * k) * c) for c in (0.3, 1) if a * k < 50)}:
                if size <= length <= exp(a * k):
                    u = 1 - P["all widths"](e, e, length / size)
                    cap = 6 / size * length * e
                    book.holds("P Lemma 9 (i), (ii)", [u <= cap + 1e-15, cap <= 6 / size * exp(-2 * a * size), cap <= 0.25,
                                                       cap / (1 - cap) <= 8 / size * exp(-2 * a * size), 8 / size * exp(-2 * a * size) <= bound(a, k)], (q, k, length))
    spectra = [(q, rho, P["P rho even"][q], (ranges[q], 0.4, 0.7, 1.0)) for q, rho in P["P rho"].items()]
    spectra += [(q, rho, rho_e, (low, 0.35, 0.7, 1.0)) for (q, (rho_e, rho)), low in zip(P["P shorter rho"].items(), (3 / 32, 19 / 64), strict=True)]
    for q, rho, rho_e, values in spectra:
        for w in values:
            for length in widths((q, w)):
                r = ratios(q, w, length).max()
                book.holds("P Theorem A, from the spectrum", r <= (rho if length % 2 else rho_e), (q, w, length, r))
    book.holds("P Remark 3: the ratio is near 0.61 at q = 4, w = 0", abs(ratios(4, 0.0, 6).max() - 0.61) < 0.02, ratios(4, 0.0, 6).max())


def operator(A: np.ndarray, t: np.ndarray) -> np.ndarray:
    """A^ of section 3: the sum over the rows between the first and the last, A an array with one axis per row."""
    if A.ndim == 1:
        return np.diag(A)
    if A.ndim == 2:
        return A * t
    return np.einsum("ijk,ij,jk->ik", A, t, t)


def tori(P: dict, book: Book) -> None:
    """PROOF.md 3 and 4, PROOF_POTTS.md 3 and 4."""
    rng = np.random.default_rng(3)
    for q, w, n, m in ((4, 0.0, 5, 2), (4, 0.0, 4, 3), (4, 0.0, 6, 2), (3, W3, 5, 2), (3, 0.5, 4, 2), (2, 0.5, 5, 3), (5, 0.0, 4, 2), (5, 0.4, 4, 2)):
        states, pairs = colourings(n, m, q, w == 0)
        prob = weights(pairs, w)
        prob /= prob.sum()
        code = (words(q, m) * q ** np.arange(m)[::-1]).sum(1)
        alive = code[row_pairs(words(q, m), True) == 0] if w == 0 else code
        position = np.full(q**m, -1)
        position[alive] = np.arange(len(alive))
        rows = position[(states.reshape(-1, n, m) * q ** np.arange(m)[::-1]).sum(2)]
        T = row_matrix(q, w, m)
        values, vectors = np.linalg.eigh(T)
        t, v = T / values[-1], abs(vectors[:, -1])
        R = t - np.outer(v, v)
        d = len(t)
        power = lambda k: np.linalg.matrix_power(t, k)  # noqa: E731, B023
        for s in (1, 2, 5):
            rest = np.linalg.matrix_power(R, s)
            singular = np.linalg.svd(rest, compute_uv=False)
            book.same("AP 3. t^s = |v><v| + R^s, norms of R^s", power(s), np.outer(v, v) + rest)
            book.equal("AP 3. t^s = |v><v| + R^s, norms of R^s", [singular[0], singular.sum()], [ratios(q, w, m).max() ** s, S(q, w, m, s)])
        for a in (1, 2, 3):
            for sign in (False, True):
                A = rng.uniform(-1, 1, (d,) * a)
                A = np.sign(A) if sign else A
                hat = operator(A, t)
                book.most("AP (3.1)", np.linalg.norm(hat, 2), abs(A).max())
                book.holds("AP (3.1) entry by entry", (abs(hat) <= abs(A).max() * power(a - 1) + 1e-12).all())
        for a, b, s1 in product((1, 2), (1, 2), (1, 2)):
            s2 = P["torus steps"](n, a, b, s1)
            if n - (a - 1) - (b - 1) - s1 < 1:
                continue
            A, B = rng.uniform(-1, 1, (d,) * a), rng.uniform(-1, 1, (d,) * b)
            at = a - 1 + s1
            fa, fb = A[tuple(rows[:, i] for i in range(a))], B[tuple(rows[:, at + i] for i in range(b))]
            ha, hb, whole = operator(A, t), operator(B, t), np.trace(power(n))
            s2 = max(s2, 0)
            book.equal("AP (3.2)", [prob @ (fa * fb), prob @ fa, prob @ fb],
                       [np.trace(ha @ power(s1) @ hb @ power(s2)) / whole, *(np.trace(x @ power(max(P["E[A] power"](n, c), 0))) / whole for x, c in ((ha, a), (hb, b)))])
            alpha, beta = v @ ha @ v, v @ hb @ v
            r1, r2 = (np.linalg.matrix_power(R, x) for x in (s1, max(s2, 1)))
            if s2 >= 1:
                four = alpha * beta + v @ ha @ r1 @ hb @ v + v @ hb @ r2 @ ha @ v + np.trace(ha @ r1 @ hb @ r2)
                book.equal("AP Theorem B, case 1: the four terms", np.trace(ha @ power(s1) @ hb @ power(s2)), four)
                rate = ratios(q, w, m).max()
                size = abs(A).max() * abs(B).max()
                book.most("AP Theorem B, case 1: the error e_1", abs(four - alpha * beta),
                          (rate**s1 + rate**s2 + rate**s1 * S(q, w, m, s2)) * size)
            # Lemma 9 / 10 with the actual sums S in place of their bounds
            for f_values, hat, c in ((A, ha, a), (B, hb, b)):
                for k in (n, n + 3, n + 8):
                    e = max(S(q, w, m, k - c + 1), S(q, w, m, k))
                    if e < 0.5:
                        mean = np.trace(hat @ power(k - c + 1)) / np.trace(power(k))
                        book.most("AP short arcs (A Lemma 9, P Lemma 10): |E - <v,f^ v>| <= 2e/(1-e)", abs(mean - v @ hat @ v),
                                  P["short arcs"](e) * abs(f_values).max())
        # Section 4: the Gibbs property on the torus, K = one site and K = two neighbours
        for inside in ([0], [0, 1]):
            outside = [i for i in range(n * m) if i not in inside]
            key = (states[:, outside].astype(np.int64) @ q ** np.arange(len(outside), dtype=np.int64)) if outside else np.zeros(len(states))
            _, block = np.unique(key, return_inverse=True)
            f_values = rng.uniform(-1, 1, len(states))
            mass = np.bincount(block, prob)
            local = np.array([sum(states[:, x] == states[:, y] for x, y in touching(n, m, inside))]).ravel()
            kernel = weights(local, w)
            kernel_mean = np.bincount(block, kernel * f_values) / np.bincount(block, kernel)
            book.equal("AP 4. E[f] = E[gamma_K(f | .)] on tori", prob @ f_values, mass @ kernel_mean)

    # the functions of one row with values +-1 for which the difference in Lemmas 9 and 10 is largest
    for q, w, m in ((4, 0.0, 3), (4, 0.0, 4), (3, W3, 4), (2, 0.8, 4), (2, 0.6, 6), (5, 0.4, 3)):
        values, vectors = np.linalg.eigh(row_matrix(q, w, m))
        t, v = row_matrix(q, w, m) / values[-1], abs(vectors[:, -1])
        for k in (3, 5, 7, 8, 9):
            e = S(q, w, m, k)
            back = np.diag(np.linalg.matrix_power(t, k))
            worst = np.sign(back - v**2 * back.sum())
            if e < 0.5:
                book.most("AP short arcs (A Lemma 9, P Lemma 10): |E - <v,f^ v>| <= 2e/(1-e)", abs(worst @ (back / back.sum() - v**2)), P["short arcs"](e))

    # Theorem C(c): the chain on Z x Z_W
    for q, w, m in ((4, 0.0, 2), (4, 0.0, 4), (3, W3, 2), (3, W3, 4), (5, 0.0, 2), (5, 0.4, 2), (4, 0.25, 4)):
        T = row_matrix(q, w, m)
        values, vectors = np.linalg.eigh(T)
        t, v = T / values[-1], abs(vectors[:, -1])
        chain = t * v[None, :] / v[:, None]
        book.equal("AP Theorem C(c): the rows form a stationary Markov chain", chain.sum(1), 1)
        book.equal("AP Theorem C(c): the rows form a stationary Markov chain", v**2 @ chain, v**2)
        second = np.argsort(-abs(values))[1]
        slow = vectors[:, second] / v
        rate_e = P["P rho even"][q]
        for trial in range(6):
            A, B = (rng.uniform(-1, 1, (len(v), len(v))) for _ in range(2)) if trial else (np.outer(np.ones(len(v)), slow), np.outer(slow, np.ones(len(v))))
            law = v[:, None] * t * v[None, :]  # two neighbouring rows
            A, B = A - (law * A).sum(), B - (law * B).sum()
            g, h = (law * A).sum(0) / v**2, (law * B).sum(1) / v**2
            for d in (0, 1, 2, 5):
                joint = v @ (A * t) @ np.linalg.matrix_power(t, d) @ (B * t) @ v
                book.equal("AP Theorem C(c): E[AB] = <gv, t^d hv>", joint, (g * v) @ np.linalg.matrix_power(t, d) @ (h * v))
                size = ((law * A**2).sum() * (law * B**2).sum()) ** 0.5
                book.most("P Theorem C(c): the bound rho_e^d", abs(joint), rate_e**d * size)
                if (q, w) == (4, 0.0):
                    book.most("A Theorem C(c): the bound 0.94^d", abs(joint), P["A rho even"] ** d * size)

    # distances of boxes: the larger of the two arc distances
    for n, m in ((5, 7), (6, 6), (8, 5)):
        for _ in range(60):
            arcs = [[(rng.integers(x) + i) % x for i in range(rng.integers(1, 4))] for x in (n, n, m, m)]
            arcs = [sorted({(a[0] + i) % x for i in range(len(a))}) for a, x in zip(arcs, (n, n, m, m), strict=True)]
            gap = lambda x, y, size: min(abs(x - y), size - abs(x - y))  # noqa: E731
            true = min(max(gap(a, b, n), gap(c, d, m)) for a in arcs[0] for b in arcs[1] for c in arcs[2] for d in arcs[3])
            split = [min(gap(a, b, size) for a in one for b in two) for one, two, size in ((arcs[0], arcs[1], n), (arcs[2], arcs[3], m))]
            book.equal("AP Theorem B: distance of two boxes", true, P["distance"](split))
    small = 10.0 ** rng.uniform(-14, -9, (500, 4))
    small[:, 1] = rng.uniform(0, 3, 500) * 10.0 ** rng.uniform(-6, 0, 500)
    signs = rng.choice([-1, 1], (500, 6))
    e0, e1, e2, e3 = (small * signs[:, :4]).T
    alpha, beta = signs[:, 4] * rng.choice([1, 0.3], 500), signs[:, 5]
    left = abs((alpha * beta + e1) * (1 + e0) - (alpha + e2) * (beta + e3)) / (1 + e0) ** 2
    book.most("AP Theorem B: |Cov| <= 4(2|e_1| + |e_0| + |e_2| + 2|e_3|)", left, P["covariance"](*abs(np.array([e0, e1, e2, e3]))), 1e-15)
    a_b = rng.uniform(-1, 1, (300, 4))
    e = 0.4 * a_b[:, 2:]
    left = abs((a_b[:, 0] * a_b[:, 1]) * (1 + e[:, 0]) - (a_b[:, 0] + e[:, 1]) * a_b[:, 1]) / (1 + e[:, 0]) ** 2
    book.most("AP Theorem B: |Cov| <= 4(2|e_1| + |e_0| + |e_2| + 2|e_3|)", left, P["covariance"](abs(e[:, 0]), 0, abs(e[:, 1]), 0))

    # the constants of Theorems B and C
    rates = [("A", 1 / 100, P["A C(r)"], P["A case 1"], P["A case 2"], 100, 0.96)]
    rates += [("P", a, lambda r, a=a: P["P C(r)"](a, r), P["P case 1"], P["P case 2"], 1, P["P rho"][q]) for q, a in P["P a"].items()]
    for tag, a, C, one, (two, both), front, rho in rates:
        for r in (1, 5, 1000, 1100, 5000):
            n0 = max(40 / a, 4 * r)
            book.most(f"{tag} Theorem B: C(r) covers n < n_0", 2 * exp(a * n0 / 2), C(r))
            for n in (n0, 1.3 * n0, 2 * n0, 7 * n0):
                book.holds(f"{tag} Theorem B: numbers for n >= n_0", [exp(a * n / 4) >= 2 * n, front * exp(-3 * a * n / 4) < 1e-10, front * exp(-a * n / 4) < 1, r <= n / 4])
                for d in (1, 5, 40, n / 8, n / 2):
                    e_1 = (2 + 1) * rho**d
                    e_0 = front * exp(-3 * a * n / 4)
                    e_0 = max(e_0, front * exp(-a * d) if tag == "A" else exp(-a * d))  # the text uses only this larger bound
                    book.most(f"{tag} Theorem B: the constants of cases 1 and 2", P["covariance"](e_0, 3 * exp(-(0.04 if tag == "A" else 2 * a) * d), e_0, e_0), one * exp(-a * d), 1e-300)
                    book.most(f"{tag} Theorem B: the constants of cases 1 and 2", e_1, 3 * exp(-(0.04 if tag == "A" else 2 * a) * d), 1e-300)
                    each = 2 * 4 * front * exp(-a * n)  # two tori, Lemma 9 or 10 on each
                    book.most(f"{tag} Theorem B: the constants of cases 1 and 2", 3 * each, two * exp(-2 * a * d), 1e-300)
                    book.most(f"{tag} Theorem B: the constants of cases 1 and 2", (one + two) * exp(-a * d), both * exp(-a * d), 1e-300)
                    book.most(f"{tag} Theorem B: the constants of cases 1 and 2", both * exp(-a * d), C(r) * exp(-a * d), 1e-300)
                exact_sum = 16 * front / (1 - exp(-3 * a / 4))
                total = P["A sum"] if tag == "A" else P["P sum"](a)
                book.most(f"{tag} Theorem C(a): the constants", exact_sum, total)
                if tag == "A":
                    cap, last = P["A limit"]
                    book.holds("A Theorem C(a): the constants", [total + 800 <= cap, cap * exp(-n / 400) <= last * (1 + 1e-12), last <= C(r), exp(10) > 22000])
                else:
                    book.holds("P Theorem C(a): the constants", [total + 8 <= 4008, (total + 8) * exp(-a * n / 4) <= 1, 1 - exp(-3 * a / 4) >= a / 2, 22000 > 80 / a])
        e = front * exp(-40)
        book.most(f"{tag} short arcs: 2e/(1-e) <= 4e", P["short arcs"](e), 4 * e, 0)
    book.holds("A (3.3): e^10 > 22000", [exp(10) > 22000, 4000 <= exp(40), exp(4000 / 400) >= 8000])


def touching(n: int, m: int, inside: list[int]) -> list[tuple[int, int]]:
    """The edges of the n x m torus with at least one end in `inside`, sites numbered row by row."""
    _, edges = lattice(n, m)
    number = [(a[0] * m + a[1], b[0] * m + b[1]) for a, b in edges]
    return [e for e in number if set(e) & set(inside)]


# Section 5.3: boxes cut into cells -----------------------------------------------------------------------------------------


def step(q: int, w: float, s: np.ndarray, exponents: np.ndarray) -> np.ndarray:
    """Weights of the edges between two rows: w^(sum over i of exponents[i] [s_i = s'_i])."""
    return np.power(float(w), sum(x * (s[:, None, i] == s[None, :, i]) for i, x in enumerate(exponents)))


def strip_matrix(q: int, w: float, half: int, cells: int, V: np.ndarray, t: float, *, cyclic: bool, turned: bool, mirror: bool) -> np.ndarray:
    """One strip of `cells` closed cells side by side: the sum over its inner rows, given the first and the last row. Rows are words on the path
    of half * cells + 1 sites, or on the cycle of half * cells sites. Each cell has the weight w^(1/2) for an equal pair on its boundary, w
    for the others, and exp(t phi). turned: every cell is reflected in the direction from row to row. mirror: the cells with odd
    number are reflected along the row."""
    r = 1 if V.ndim == 1 else 2
    length = half * cells + (not cyclic)
    s = words(q, length)
    s = s if w else s[row_pairs(s, cyclic) == 0]
    size = length if cyclic else length - 1

    def column(j: int, b: int) -> int:
        """The site of the row at the place b of cell j."""
        return (j * half + (half - b if mirror and j % 2 else b)) % (length if cyclic else length + 1)

    across = np.ones(length)
    if not cyclic:
        across[[0, -1]] = 0.5
    level = sum((s[:, i] == s[:, (i + 1) % length]).astype(int) for i in range(size))
    out = np.diag(np.power(float(w), level / 2))  # the first row; no equal pairs are left in the rows if w = 0
    for a in range(half):
        link = step(q, w, s, across)
        for j in range(cells):  # windows with rows a, a + 1 of the strip (r = 2) or row a (r = 1)
            for b in range(half - r + 1):
                here, there = (a + 1, a) if turned else (a, a + 1)
                local = half - here if turned else here  # the row of the window inside the cell before the reflection
                if local > half - r:
                    continue
                columns = [column(j, b + k) for k in range(r)]
                near = link.T if turned else link  # a view: the first index is the row `here`
                if r == 1:
                    near *= np.exp(t * V[s[:, columns[0]]])[:, None]
                else:
                    first = s[:, columns].astype(int) @ [q, 1]
                    near *= np.exp(t * V.reshape(q * q, q * q)[first][:, first])
        out = out @ link
        out = out * np.power(float(w), level * (0.5 if a == half - 1 else 1))[None, :]
    return out


def box_sum(q: int, w: float, size: int, V: np.ndarray, t: float, corners: Iterable[tuple[int, int]] | None = None,
            outside: dict | None = None) -> float:
    """The sum over the colourings of the box [0,size-1]^2 of w^(equal pairs) exp(t sum of V over the windows with these first corners);
    all windows in the box if `corners` is None. With `outside` the pairs between the box and its coloured neighbours count too."""
    r = 1 if V.ndim == 1 else 2
    corners = set(product(range(size - r + 1), repeat=2)) if corners is None else set(corners)
    s = words(q, size)
    s = s if w else s[row_pairs(s, False) == 0]
    inner = weights(row_pairs(s, False), w)
    link = step(q, w, s, np.ones(size)) if t and r == 2 else None
    x = np.ones(len(s))
    for i in range(size):
        x = x * inner
        if outside:
            near = [((i, -1), 0), ((i, size), size - 1)]
            near += [((-1, j), j) for j in range(size)] if i == 0 else []
            near += [((size, j), j) for j in range(size)] if i == size - 1 else []
            x = x * weights(sum((s[:, j] == outside[y]).astype(int) for y, j in near), w)
        if t and r == 1:
            x = x * np.exp(t * sum(V[s[:, j]] * ((i, j) in corners) for j in range(size)))
        if i == size - 1:
            return float(x.sum())
        if link is not None:
            tilt = np.zeros((len(s), len(s)))
            for j in range(size - 1):
                if (i, j) in corners:
                    pair = s[:, j : j + 2].astype(int) @ [q, 1]
                    tilt += V.reshape(q * q, q * q)[pair][:, pair]
            x = x @ (link * np.exp(t * tilt))
        else:
            full = np.zeros(q**size)
            index = s.astype(np.int64) @ q ** np.arange(size)[::-1]
            full[index] = x
            full = full.reshape([q] * size)
            for axis in range(size):
                full = full.sum(axis, keepdims=True) + (w - 1) * full
            x = full.ravel()[index]
    raise AssertionError


def torus_cells(q: int, w: float, half: int, V: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """All colourings of the torus with sides N = 2 half: weights, Y (the four cells reflected as in 5.3) and the average of V over all windows."""
    n, r = 2 * half, 1 if V.ndim == 1 else 2
    states, pairs = colourings(n, n, q, w == 0)
    c = states.reshape(-1, n, n)

    def value(places: list[tuple[int, int]]) -> np.ndarray:
        return V[tuple(c[:, x % n, y % n] for x, y in places)]

    total = np.zeros(len(c))
    for i, j in product(range(2), repeat=2):
        for x, y in product(range(half - r + 1), repeat=2):
            local = [(x + a, y + b) for a in range(r) for b in range(r)]
            total += value([(n - a if i else a, n - b if j else b) for a, b in local])
    average = sum(value([(x + a, y + b) for a in range(r) for b in range(r)]) for x in range(n) for y in range(n)) / n**2
    return weights(pairs, w), total, average


def growth(q: int, w: float) -> float:
    """An upper bound for the free energy F: the least (log L_W)/W over the even widths at hand (5.1)."""
    return min(log(spectrum(q, w, m)[0]) / m for m in widths((q, w)) if m % 2 == 0)


def reflections(P: dict, book: Book) -> None:
    """5.3 of both proofs."""
    rng = np.random.default_rng(4)
    for half in range(1, 9):
        for r in range(1, half + 1):
            for cells in (2, 4):
                found = [(i, j, x, y) for i, j in product(range(cells), repeat=2) for x in range(i * half, (i + 1) * half) for y in range(j * half, (j + 1) * half)
                         if x + r <= (i + 1) * half and y + r <= (j + 1) * half]
                book.equal("AP 5.3: windows in the half-open cells", len(found), cells**2 * P["windows in a cell"](half, r))
                book.holds("AP 5.3: windows in the half-open cells", len({x[2:] for x in found}) == len(found))
            book.holds("AP 5.3: 4(N'^2 - (N'-r+1)^2) <= 8 N' r", [4 * (half**2 - (half - r + 1) ** 2) <= P["Y mean"](2 * half, r)])
    cases = [(4, 0.0, 1, 2, 1), (4, 0.0, 1, 4, 1), (4, 0.0, 2, 2, 1), (4, 0.0, 2, 2, 2), (3, W3, 1, 2, 1), (3, W3, 2, 2, 2), (3, 0.6, 2, 2, 1),
             (2, 0.5, 2, 2, 2), (2, 0.5, 2, 4, 2), (2, 0.8, 3, 2, 2), (2, 0.5, 3, 2, 1), (5, 0.3, 1, 2, 1), (5, 0.0, 1, 2, 1), (3, 0.0, 2, 2, 2)]
    for q, w, half, cells, r in cases:
        V = rng.uniform(-1, 1, (q,) * (r * r))
        V /= abs(V).max()
        length, n = half * cells, 2 * half
        flip = V if r == 1 else V.transpose(0, 2, 1, 3)
        for t in (0.0, 0.4, 1.0):
            key = (q, w, half, cells, t, V.tobytes())
            if key not in CELLS:
                corners = [(i * half + x, j * half + y) for i, j in product(range(cells), repeat=2) for x, y in product(range(half - r + 1), repeat=2)]
                free = box_sum(q, w, length + 1, V, t, corners)
                make = lambda *a, **k: strip_matrix(q, w, half, *a, t, **k)  # noqa: E731, B023
                G, turned = (make(cells, V, cyclic=False, turned=x, mirror=False) for x in (False, True))
                H, H_turned = (make(cells, flip, cyclic=True, turned=x, mirror=True) for x in (False, True))
                small, small_turned = (make(2, V, cyclic=True, turned=x, mirror=True) for x in (False, True))
                CELLS[key] = free, G, turned, H, H_turned, small, small_turned
            free, G, turned, H, H_turned, small, small_turned = CELLS[key]
            book.same("AP 5.3: the reflected strip has the transposed matrix", turned, G.T)
            book.same("AP 5.3: the reflected strip has the transposed matrix", H_turned, H.T)
            book.same("AP 5.3: the reflected strip has the transposed matrix", small_turned, small.T)

            def power_trace(x: np.ndarray, k: int) -> float:
                return float((np.linalg.svd(x, compute_uv=False) ** (2 * k)).sum())

            enlarged = np.linalg.matrix_power(G, cells).sum()
            if w == 0:
                book.equal("AP 5.3: W_free <= W' = <1, G^K 1>", free, enlarged)
            book.most("AP 5.3: W_free <= W' = <1, G^K 1>", free, enlarged)
            count = P["row states A"](length) if (q, w) == (4, 0.0) else P["row states P"](q, length)
            norm = np.linalg.norm(G, 2) ** cells
            rows_first = power_trace(G, cells // 2)
            book.most("AP 5.3 rows: W' <= (row states) |G|^K <= (row states) tr (G G^T)^(K/2)", [enlarged, norm], [count * norm, rows_first])
            book.holds("AP 5.3: the number of row states", len(G) <= count)
            # the same sum by columns: the two outer columns keep the weight w^(1/2)
            by_columns = np.linalg.matrix_power(H, cells).sum()
            book.equal("AP 5.3 columns: tr (G G^T)^(K/2) = <1, H^K 1>", rows_first, by_columns)
            count = P["row states A"](length) if (q, w) == (4, 0.0) else P["row states P"](q, length - 1)
            book.most("AP 5.3 columns: <1, H^K 1> <= (column states) tr (H H^T)^(K/2)", by_columns, count * power_trace(H, cells // 2))
            book.most("AP 5.3 columns: tr (H H^T)^(K/2) <= (tr H H^T)^(K/2)", power_trace(H, cells // 2), power_trace(H, 1) ** (cells // 2))
            book.holds("AP 5.3: the number of row states", len(H) <= count)
            book.equal("AP 5.3: tr H H^T = tr (G' G'^T)^(K/2)", power_trace(H, 1), power_trace(small, cells // 2))
            hat = power_trace(small, 1)
            book.most("AP 5.3: tr (G' G'^T)^(K/2) <= (tr G' G'^T)^(K/2)", power_trace(small, cells // 2), hat ** (cells // 2))
            if (q, w) == (4, 0.0):
                book.most("A (5.4)", free, P["(5.4) A"](length) * hat ** (length**2 / n**2))
            book.most("P (5.4)", free, P["(5.4) P"](q, length) * hat ** (length**2 / n**2))

            if q ** (n * n) <= 70000 or n == 2:
                weight, Y, average = torus_cells(q, w, half, V)
                z = weight.sum()
                book.equal("AP 5.3: tr G' G'^T is the torus sum Z^", hat, weight @ np.exp(t * Y))
                mean, mean_v = weight @ Y / z, weight @ average / z
                book.equal("AP 5.3: E Y = 4 (N'-r+1)^2 mu_N(V)", mean, 4 * P["windows in a cell"](half, r) * mean_v)
                book.most("AP 5.3: |E Y - N^2 mu_N(V)| <= 4 N r, |Y| <= N^2", [abs(mean - n**2 * mean_v), abs(Y).max()], [P["Y mean"](n, r), n**2])
                book.most("AP 5.3: Hoeffding", log(hat / z), t * mean + P["Hoeffding"](t, n))
                book.most("AP (5.5), with log Z(N,N) for F N^2 + delta_N", log(hat), log(z) + t * n**2 * mean_v + t * P["Y mean"](n, r) + P["Hoeffding"](t, n))
                if half == 1:  # the free box from the list of its colourings
                    states, pairs = colourings(length + 1, length + 1, q, w == 0, (False, False)) if length == 2 else (None, None)
                    if states is not None:
                        phi = V[states.reshape(-1, 3, 3)[:, :2, :2]].sum((1, 2))
                        book.equal("AP 5.3: W_free from the definition", free, weights(pairs, w) @ np.exp(t * phi))


CELLS: dict[tuple, tuple] = {}


def outer(size: int) -> list[tuple[int, int]]:
    span = range(size)
    return [(-1, i) for i in span] + [(size, i) for i in span] + [(i, -1) for i in span] + [(i, size) for i in span]


def boundary(q: int, size: int, proper: bool, rng: np.random.Generator) -> dict:
    """Colours outside the box: arbitrary, or cut out of a proper colouring of the larger box."""
    colours: dict = {}
    for x in product(range(-1, size + 1), repeat=2):
        taken = {colours.get((x[0] - 1, x[1])), colours.get((x[0], x[1] - 1))} if proper else set()
        colours[x] = int(rng.choice([c for c in range(q) if c not in taken]))
    return {x: colours[x] for x in outer(size)}


def boxes(P: dict, book: Book) -> None:
    """5.1, 5.2, 5.4 to 5.6 of both proofs, and Corollary E."""
    rng = np.random.default_rng(5)
    for q, w in MODELS:
        even = [m for m in widths((q, w)) if m % 2 == 0]
        F = growth(q, w)
        for m, n in product(even, repeat=2):
            z, count = Z(q, w, m, n), len(row_matrix(q, w, n)) if n < 6 else q**n
            book.most("AP 5.1: L_M^W <= Z(M,W) <= (row states) L_W^M", [spectrum(q, w, m)[0] ** n, z], [z, count * spectrum(q, w, n)[0] ** m])
        book.holds("AP 5.1: 0 <= F <= log q, L_W >= 1", [F <= log(q), min(spectrum(q, w, m)[0] for m in even) >= 1])
        for n in (2, 4):
            if 2 * n not in even:
                continue
            q_n, p_n = 1 - Z(q, w, 2 * n, 2 * n) / Z(q, w, n, 2 * n) ** 2, 1 - Z(q, w, 2 * n, n) / Z(q, w, n, n) ** 2
            if max(q_n, p_n) < 0.5:
                levels = [log(spectrum(q, w, x)[0]) / x for x in (n, 2 * n)]
                book.most("AP 5.1: (log L_N)/N - (log L_2N)/(2N)", levels[0] - levels[1], -log((1 - q_n) * (1 - p_n)) / (2 * n**2))
                book.equal("AP (5.2): Z(N,N) = L_N^N (1 + S_N(N))", Z(q, w, n, n), spectrum(q, w, n)[0] ** n * (1 + S(q, w, n, n)))
                chain = closed(P)(q_n, p_n, 5)
                if chain[-1][0] < 1e-3:
                    # F here is the upper bound from width 6 or 8, which makes this test weaker by its error, below 1e-3
                    book.most("AP (5.2): Z(N,N) <= exp(F N^2 + delta_N)", log(Z(q, w, n, n)), F * n**2 + P["delta"](p_n, chain))

    # 5.2: boundary conditions
    nothing = np.zeros(1)
    for q, w in ((4, 0.0), (4, 0.25), (5, 0.0), (5, 0.4), (3, W3), (3, 0.6)):
        F = growth(q, w)
        free = {size: box_sum(q, w, size, nothing, 0) for size in range(1, 7)}
        book.most("AP 5.2: c_l increases in l", [free[k] for k in range(1, 6)], [free[k] for k in range(2, 7)])
        for m in (2, 4, 6):
            if dense(q, w, m) or m == 4:
                book.most("AP 5.2: Z(M,M) <= c_M", Z(q, w, m, m), free[m])
        for size in (5, 6):
            for trial in range(8):
                xi = boundary(q, size, trial % 2 == 0, rng)
                if trial == 7:
                    xi = dict.fromkeys(xi, 0)
                z = box_sum(q, w, size, nothing, 0, outside=xi)
                if q > 3:
                    book.most("AP 5.2: Z_xi(l) >= c_(l-2)", free[size - 2], z)
                else:
                    book.most("P 5.2 at q = 3: Z_xi(l) >= w_0^(4l) c_l", W3 ** (4 * size) * free[size], z)
                    book.holds("P 5.2 at q = 3: Z_xi(l) >= w_0^(4l) c_l", len(xi) == 4 * size)
                if (q, w) == (4, 0.0) and trial % 2 == 0:
                    book.most("A (5.3)", P["(5.3) A"](F, size), log(z))
                book.most("P (5.3)", P["(5.3) P"](q, F, size), log(z))
    for size in range(5, 9):
        inner = set(product(range(1, size - 1), repeat=2))
        ring = set(product(range(size), repeat=2)) - inner
        beside = lambda x: [(x[0] + 1, x[1]), (x[0] - 1, x[1]), (x[0], x[1] + 1), (x[0], x[1] - 1)]  # noqa: E731
        book.equal("AP 5.2: the ring is a cycle of length 4(l-1)", len(ring), P["ring length"](size))
        book.holds("AP 5.2: the ring is a cycle of length 4(l-1)", [sum(y in ring for y in beside(x)) == 2 for x in ring])
        for x in ring:
            corner = x[0] in (0, size - 1) and x[1] in (0, size - 1)
            out, into = sum(y not in ring and y not in inner for y in beside(x)), sum(y in inner for y in beside(x))
            book.holds("AP 5.2: a site of the ring has two neighbours off the ring", (out, into) == ((2, 0) if corner else (1, 1)))
    pairs = list(combinations(range(4), 2))
    for length in (4, 6):
        chosen = product(pairs, repeat=length) if length == 4 else (tuple(pairs[k] for k in x) for x in rng.integers(0, 6, (400, length)))
        book.holds("AP 5.2: even cycles can be coloured from lists of two",
                   [any(all(c[i] != c[i - 1] for i in range(length)) for c in product(*lists)) for lists in chosen])

    # 5.4: counting windows and sites
    for n in (2, 4, 8, 16):
        half = n // 2
        for size in (*range(n + 1, 6 * n), 97, 200):
            if size < n + 1:
                continue
            cells = max(k for k in range(2, size + 1, 2) if k * half + 1 <= size)
            length = cells * half
            for r in {1, min(2, half), half}:
                missing = (size - r + 1) ** 2 - cells**2 * (half - r + 1) ** 2
                book.most("AP 5.4: windows not counted in Phi", missing, P["uncounted windows"](n, size, length, r))
            book.most("AP 5.4: sites outside the smaller box", size**2 - (length + 1) ** 2, P["sites outside"](n, size))
            book.most("AP 5.4: sites outside the smaller box", size**2 - length**2, P["sites outside"](n, size))
            book.holds("AP 5.4: sites outside the smaller box", 0 < size - length <= n)
    for q, w, half, r, size in ((4, 0.0, 2, 1, 5), (4, 0.0, 2, 2, 5), (3, W3, 2, 2, 5), (2, 0.5, 2, 2, 7), (2, 0.5, 1, 1, 6), (4, 0.0, 1, 1, 4)):
        n = 2 * half
        length = half * max(k for k in range(2, size + 1, 2) if k * half + 1 <= size)
        V = rng.uniform(-1, 1, (q,) * (r * r))
        corners = [(i + x, j + y) for i, j in product(range(0, length, half), repeat=2) for x, y in product(range(half - r + 1), repeat=2)]
        for t in (0.0, 0.5, 1.0):
            left, small = box_sum(q, w, size, V, t), box_sum(q, w, length + 1, V, t, corners)
            book.most("AP 5.4: from [1,l]^2 to the smaller box", log(left),
                      2 * n * size * log(q) + t * P["uncounted windows"](n, size, length, r) + log(small))
    for eps, n in product((0.1, 0.5, 1.0), (8, 16, 64)):
        t = eps / (2 * n**2)
        book.equal("AP 5.4: the bracket is -eps^2/(16 N^2)", (eps**2 / 16) / n**2 + t * eps / 2 + t**2 * n**2 / 2 - t * eps, P["bracket"](eps, n), 1e-15)
        for tN in (t, 0.3):  # Markov: the exponents of (5.6), (5.3) and t(mu + eps) l^2 combine to the displayed one
            F, d, mu_n, mu, r = 0.7, 0.01, 0.2, 0.15, 2
            combined = (F + d / n**2 + tN * mu_n + 8 * tN * r / n + tN**2 * n**2 / 2) - F - tN * (mu + eps)
            book.equal("AP 5.4: the exponents combine", combined, d / n**2 + tN * (mu_n - mu + 8 * r / n) + tN**2 * n**2 / 2 - tN * eps, 1e-14)
    for size, r in product((4, 5, 9), (1, 2, 3)):
        windows = sum(1 for x, y in product(range(size), repeat=2) if x + r <= size and y + r <= size)
        book.equal("AP 5.5: nu(A_l V) = ((l-r+1)/l)^2 nu(V)", windows / size**2, P["window share"](size, r))

    # 5.6: entropies
    for _ in range(200):
        size = int(rng.integers(3, 30))
        weight = rng.exponential(size=size)
        nu = rng.exponential(size=size) ** 3
        nu /= nu.sum()
        E = np.arange(size) < rng.integers(1, size)
        pi = nu[E].sum()
        entropy = -(nu * np.log(nu)).sum()
        book.most("P 5.6: Gibbs' inequality", entropy + nu @ np.log(weight), log(weight.sum()))
        book.most("AP 5.6: splitting over E_l", entropy + nu @ np.log(weight), P["entropy split"](pi, weight[E].sum(), weight.sum()))
        # nearly sharp: nu proportional to the weight on each part
        nu = np.where(E, 0.5 * weight / weight[E].sum(), 0.5 * weight / weight[~E].sum())
        book.most("AP 5.6: splitting over E_l", nu @ np.log(weight / nu), P["entropy split"](0.5, weight[E].sum(), weight.sum()))
        mean, eps = rng.uniform(-1, 1), rng.uniform(0, 1)
        values = np.where(E, 1.0, np.minimum(1.0, mean + eps))
        book.most("AP 5.6: nu(A_l V) <= mu(V) + eps + 2 pi", nu @ values, P["average split"](mean, eps, nu[E].sum()))
    for size in (2, 3, 5):
        across = sum(1 for (a, b) in lattice(size, size, (False, False))[1] if a[0] != b[0])
        book.equal("P 5.6: l(l-1) pairs in each direction", [across, len(lattice(size, size, (False, False))[1])], [P["equal pairs"](size), 2 * P["equal pairs"](size)])
    for q, w in ((3, W3), (4, 0.3), (5, 0.5), (2, 0.7)):
        states, inside = colourings(2, 3, q, False, (False, False))
        xi = {x: int(rng.integers(q)) for x in [(-1, 0), (-1, 1), (-1, 2), (2, 0), (2, 1), (2, 2), (0, -1), (1, -1), (0, 3), (1, 3)]}
        near = {x: ((min(max(x[0], 0), 1)) * 3 + min(max(x[1], 0), 2)) for x in xi}
        to_xi = sum((states[:, near[x]] == c).astype(int) for x, c in xi.items())
        weight = weights(inside + to_xi, w)
        prob = weight / weight.sum()
        entropy = -(prob * np.log(prob)).sum()
        book.equal("P 5.6: the entropy of P_xi", entropy, log(weight.sum()) - log(w) * (prob @ (inside + to_xi)))
        book.most("P 5.6: the entropy of P_xi", log(weight.sum()) - log(w) * (prob @ inside), entropy)

    # Corollary E
    for q, w, n in ((3, W3, 3), (3, 0.6, 3), (2, 0.5, 4), (4, 0.3, 2), (5, 0.4, 2), (2, 0.8, 3)):
        states, pairs = colourings(n, n, q, False)
        beta, d = -log(w), 1e-4
        phi = lambda x: log(weights(pairs, exp(-x)).sum()) / n**2  # noqa: E731, B023
        prob = weights(pairs, w) / weights(pairs, w).sum()
        mean = prob @ pairs
        same = prob @ (states[:, 0] == states[:, n])
        book.equal("P Corollary E: phi_N' = -E[M]/N^2 = -2 P(s_0 = s_(1,0))", [(phi(beta + d) - phi(beta - d)) / (2 * d), -mean / n**2], P["phi'"](same), 1e-6)
        book.equal("P Corollary E: phi_N'' = Var(M)/N^2", (phi(beta + d) + phi(beta - d) - 2 * phi(beta)) / d**2, prob @ (pairs - mean) ** 2 / n**2, 1e-5)
    reach = 7
    far = lambda e, g: min(max(abs(a[0] - b[0]), abs(a[1] - b[1])) for a in e for b in g)  # noqa: E731
    edges = [((x, y), z) for x, y in product(range(-reach - 1, reach + 2), repeat=2) for z in ((x + 1, y), (x, y + 1))]
    counts = Counter(far(((0, 0), (1, 0)), e) for e in edges)
    book.holds("P Corollary E: at most 100(d+1) edges at distance d", [counts[d] <= P["edges at distance"](d) for d in range(reach)], counts)
    for q, w in ((4, 0.0), (3, W3), (2, 0.5)):
        for size in (6, 4):
            z = Z(q, w, size, size)
            for _ in range(4):  # row 0 and column 0 without equal pairs, the rest a box with coloured neighbours
                while True:
                    row, column = ([0, *rng.integers(0, q, size - 1)] for _ in range(2))
                    if all(x[i] != x[(i + 1) % size] for x in (row, column) for i in range(size)):
                        break
                xi = {(-1, j): row[j + 1] for j in range(size - 1)} | {(size - 1, j): row[j + 1] for j in range(size - 1)}
                xi |= {(i, -1): column[i + 1] for i in range(size - 1)} | {(i, size - 1): column[i + 1] for i in range(size - 1)}
                book.most("P Corollary E: Z(l,l) >= Z_xi(l-1), Z(l,l) <= c_l", box_sum(q, w, size - 1, nothing, 0, outside=xi), z)
            book.most("P Corollary E: Z(l,l) >= Z_xi(l-1), Z(l,l) <= c_l", z, box_sum(q, w, size, nothing, 0))


SECTIONS: tuple[Callable[[dict, Book], None], ...] = (traces, doubling, numbers_a, numbers_p, tori, reflections, boxes)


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
