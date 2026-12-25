"""Exact check of the magnetization jump of the classical Heisenberg icosahedron in a field.

Run from the repo root:
    uv run python problems/icosahedron_spin_jump/verify.py            # the recorded result
    uv run python problems/icosahedron_spin_jump/verify.py PATH       # another input, e.g. a control

Standard library, integers and Fractions only. Exit 0 only if every step below holds.

Notation. E is the edge list, s_0, ..., s_11 are unit vectors in R^3, M = sum_i z_i, and
H_h = sum_{ij in E} s_i.s_j - h M. The record holds one test field h0, two test states, two
certificates, a window [a, b], two fields and a number called jump. Steps:

1. E is the edge list of the icosahedron graph: an isomorphism with the regular icosahedron, whose
   coordinates are integers in Z[phi], is found, and with it all 120 automorphisms.
2. The test states consist of rational unit vectors; their M and H_h0 are computed.
3. The deduction of PROOF.md (Lemma 3, Propositions 4 and 5), in Fractions, with the constants of the
   certificates taken as given.
4. Each certificate is an identity
       H_h0 + c (M - m)^2 - g = sum over blocks, sum_{p,q in block} Q[p,q] conj(p) q
   modulo x_i^2 + y_i^2 + z_i^2 = 1, where p, q run over monomials in z_i, u_i = x_i + i y_i and
   conj(u_i). It is checked coefficient by coefficient (class by class, see `class_sums`).
5. Each matrix Q is positive definite, by an integer Cholesky factorization with exact remainder.
Steps 4 and 5 give H_h0 >= g - c (M - m)^2 for all spin states, which is what step 3 assumed.
"""

from __future__ import annotations

import gzip
import json
import re
import sys
from fractions import Fraction
from math import comb, isqrt
from operator import mul
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
SITES = 12
CERTIFICATES = ("window_certificate", "energy_certificate")
RATIONAL = re.compile(r"-?[0-9]{1,60}(?:/[1-9][0-9]{0,59})?")


class Rejected(Exception):
    """The input does not show the claim."""


def need(condition: object, message: str) -> None:
    if not condition:
        raise Rejected(message)


# Reading the record ---------------------------------------------------------------------


def no_float(text: str) -> None:
    raise Rejected(f"the record holds the inexact number {text}")


def whole(value: object, low: int, high: int, what: str) -> int:
    need(type(value) is int and low <= value <= high, f"{what}: not an integer in range")
    return value


def rational(value: object, what: str) -> Fraction:
    need(isinstance(value, str) and RATIONAL.fullmatch(value), f"{what}: not a rational number p/q")
    return Fraction(value)


def table(value: object, keys: set[str], what: str) -> dict:
    need(isinstance(value, dict) and set(value) == keys, f"{what}: wrong keys")
    return value


def rows(value: object, length: int | None, what: str) -> list:
    need(isinstance(value, list) and value, f"{what}: not a non-empty list")
    need(length is None or len(value) == length, f"{what}: not {length} entries")
    return value


# Step 1: the graph ----------------------------------------------------------------------


def regular_icosahedron() -> list[list[bool]]:
    """Adjacency of the 12 points (0, e, d phi) and cyclic shifts, e, d = +-1. A coordinate
    a + b phi is the pair (a, b), and phi^2 = phi + 1. The squared length is 2 + phi, and the inner
    products of distinct points are phi (nearest), -phi and -(2 + phi)."""
    points = []
    for shift in range(3):
        for e in (1, -1):
            for d in (1, -1):
                p = [(0, 0), (e, 0), (0, d)]
                points.append(p[shift:] + p[:shift])

    def dot(p: list, q: list) -> tuple[int, int]:
        one = sum(a * c + b * d for (a, b), (c, d) in zip(p, q))
        phi = sum(a * d + b * c + b * d for (a, b), (c, d) in zip(p, q))
        return one, phi

    return [[dot(p, q) == (0, 1) for q in points] for p in points]


def automorphisms(edges: list[tuple[int, int]]) -> list[tuple[int, ...]]:
    """All automorphisms of the graph; rejects a graph that is not the icosahedron graph."""
    near = [[False] * SITES for _ in range(SITES)]
    for a, b in edges:
        near[a][b] = near[b][a] = True
    solid = regular_icosahedron()
    found: list[tuple[int, ...]] = []

    def extend(image: list[int]) -> None:
        k = len(image)
        if k == SITES:
            found.append(tuple(image))
            return
        for w in range(SITES):
            if w not in image and all(near[w][image[j]] == solid[k][j] for j in range(k)):
                extend([*image, w])

    extend([])
    need(len(found) == 120, "the edge list is not that of the icosahedron graph")
    first = found[0]
    back = [first.index(v) for v in range(SITES)]
    group = [tuple(g[back[v]] for v in range(SITES)) for g in found]
    need(all(near[g[a]][g[b]] for g in group for a, b in edges), "internal: not an automorphism")
    return group


# Step 2: the test states ----------------------------------------------------------------


def test_state(value: object, edges: list[tuple[int, int]], h0: Fraction, what: str) -> tuple[Fraction, Fraction]:
    """(M, H_h0) of a state given by 12 rational unit vectors."""
    spins = [[rational(x, what) for x in rows(v, 3, what)] for v in rows(value, SITES, what)]
    need(all(x * x + y * y + z * z == 1 for x, y, z in spins), f"{what}: a spin is not a unit vector")
    magnetization = sum((s[2] for s in spins), Fraction(0))
    exchange = sum((sum(map(mul, spins[i], spins[j])) for i, j in edges), Fraction(0))
    return magnetization, exchange - h0 * magnetization


# Step 4: the identities -----------------------------------------------------------------
# On one site the functions z^k u^q (q >= 0) and z^k conj(u)^(-q) (q < 0) form a basis of the
# polynomials in x, y, z modulo x^2 + y^2 + z^2 = 1. A monomial is a sorted tuple of (site, k, q) with
# (k, q) != (0, 0); a polynomial is a dictionary from monomials to coefficients.

Monomial = tuple[tuple[int, int, int], ...]


def times_on_site(k: int, q: int, l: int, r: int) -> list[tuple[int, int, int]]:
    """z^k [q] times z^l [r] as a list of (power of z, charge, coefficient). For q and r of opposite
    sign, t = min(|q|, |r|) factors u conj(u) = 1 - z^2 appear."""
    t = min(abs(q), abs(r)) if q * r < 0 else 0
    return [(k + l + 2 * j, q + r, comb(t, j) * (-1) ** j) for j in range(t + 1)]


def conj_times(p: Monomial, q: Monomial) -> dict[Monomial, int]:
    """conj(p) q in the basis."""
    left = {s: (k, -c) for s, k, c in p}
    right = {s: (k, c) for s, k, c in q}
    product: list[tuple[tuple, int]] = [((), 1)]
    for s in sorted(left.keys() | right.keys()):
        factor = times_on_site(*left.get(s, (0, 0)), *right.get(s, (0, 0)))
        product = [
            (mono + (((s, k, c),) if k or c else ()), x * y) for mono, x in product for k, c, y in factor
        ]
    out: dict[Monomial, int] = {}
    for mono, x in product:
        out[mono] = out.get(mono, 0) + x
    return out


class Classes:
    """Classes of monomials under the 120 automorphisms and complex conjugation."""

    def __init__(self, group: list[tuple[int, ...]]) -> None:
        self.group = group
        self.number: dict[Monomial, int] = {}
        self.count = 0

    def __getitem__(self, mono: Monomial) -> int:
        if mono not in self.number:
            for g in self.group:
                for sign in (1, -1):
                    self.number[tuple(sorted((g[s], k, sign * q) for s, k, q in mono))] = self.count
            self.count += 1
        return self.number[mono]


def class_sums(polynomial: dict[Monomial, Fraction | int], classes: Classes) -> dict[int, Fraction | int]:
    """The sum of the coefficients over each class. A polynomial that is invariant under the
    automorphisms and conjugation has constant coefficients on each class, so two such polynomials are
    equal exactly when these sums agree; and the sums of p and of an image of p are the same."""
    out: dict[int, Fraction | int] = {}
    for mono, x in polynomial.items():
        n = classes[mono]
        out[n] = out.get(n, 0) + x
    return out


def left_side(
    edges: list[tuple[int, int]], h: Fraction, c: Fraction, m: Fraction, g: Fraction
) -> dict[Monomial, Fraction]:
    """H_h + c (M - m)^2 - g, with s_i.s_j = z_i z_j + (u_i conj(u_j) + conj(u_i) u_j) divided by 2."""
    out: dict[Monomial, Fraction] = {}

    def add(mono: Monomial, x: Fraction) -> None:
        out[mono] = out.get(mono, Fraction(0)) + x

    for i, j in edges:
        add(((i, 1, 0), (j, 1, 0)), Fraction(1))
        add(((i, 0, 1), (j, 0, -1)), Fraction(1, 2))
        add(((i, 0, -1), (j, 0, 1)), Fraction(1, 2))
    for i in range(SITES):
        add(((i, 1, 0),), -h - 2 * c * m)
        add(((i, 2, 0),), c)
        for j in range(i + 1, SITES):
            add(((i, 1, 0), (j, 1, 0)), 2 * c)
    add((), c * m * m - g)
    return out


def read_monomial(value: object) -> Monomial:
    need(isinstance(value, list) and len(value) <= SITES, "matrix entry: not a monomial")
    mono = []
    for part in value:
        rows(part, 3, "matrix entry")
        s = whole(part[0], 0, SITES - 1, "site")
        k = whole(part[1], 0, 9, "power of z")
        q = whole(part[2], -9, 9, "charge")
        need(k or q, "matrix entry: a factor 1 in a monomial")
        mono.append((s, k, q))
    need(all(a[0] < b[0] for a, b in zip(mono, mono[1:])), "matrix entry: sites are not increasing")
    return tuple(mono)


def read_block(value: object, classes: Classes, group: list) -> tuple[list[list[list[int]]], list[dict[int, int]]]:
    """A block is a list of [p, q, x_1, x_2]: the entry (p, q) of the matrix of certificate n is x_n,
    and so are the entry (q, p) and their images under the automorphisms. Entries not covered are 0.
    Returns the two full matrices and, for each, the class sums of sum_{p,q} Q[p,q] conj(p) q."""
    index: dict[Monomial, int] = {}
    filled: dict[tuple[int, int], int] = {}
    entries = []
    sums: list[dict[int, int]] = [{}, {}]

    def image(g: tuple[int, ...], mono: Monomial) -> int:
        moved = tuple(sorted((g[s], k, q) for s, k, q in mono))
        return index.setdefault(moved, len(index))

    for number, entry in enumerate(rows(value, None, "block")):
        p, q = (read_monomial(x) for x in rows(entry, 4, "matrix entry")[:2])
        need(all(type(x) is int for x in entry[2:]), "matrix entry: not an integer")
        entries.append(entry[2:])
        places = set()
        for g in group:
            a, b = image(g, p), image(g, q)
            places |= {(a, b), (b, a)}
        for place in places:
            need(place not in filled, "two matrix entries for one pair of monomials")
            filled[place] = number
        product = class_sums(conj_times(p, q), classes)
        for total, x in zip(sums, entry[2:]):
            for n, y in product.items():
                total[n] = total.get(n, 0) + x * y * len(places)
    size = len(index)
    matrices = [[[0] * size for _ in range(size)] for _ in range(2)]
    for (a, b), number in filled.items():
        for matrix, x in zip(matrices, entries[number]):
            matrix[a][b] = x
    return matrices, sums


# Step 5: positive definiteness ----------------------------------------------------------


def positive_definite(matrix: list[list[int]], unit: int) -> bool:
    """Whether the symmetric integer matrix A passes this sufficient test for A > 0. `unit` is the
    integer that stands for 1 (the common denominator); it only sets the working precision.

    With B = f A, f a power of 4, and a small integer e > 0, an integer lower triangular L is built
    row by row so that B - e I = L L^T + R holds exactly, R symmetric with small entries. If
    e I + R is strictly diagonally dominant with positive diagonal, it is positive definite
    (Gershgorin), and so is B = L L^T + (e I + R)."""
    size = len(matrix)
    f = 4 ** max(0, (120 - unit.bit_length()) // 2)
    e = (unit * f) >> 33
    lower: list[list[int]] = []
    diagonal = [0] * size
    others = [0] * size
    for i in range(size):
        row: list[int] = []
        for j in range(i):
            above = lower[j]
            rest = matrix[i][j] * f - sum(map(mul, row, above))  # row has length j here
            entry = rest // above[j]
            row.append(entry)
            r = abs(rest - entry * above[j])
            others[i] += r
            others[j] += r
        rest = matrix[i][i] * f - e - sum(map(mul, row, row))
        if rest <= 0:
            return False
        root = isqrt(rest)
        row.append(root)
        lower.append(row)
        diagonal[i] = e + rest - root * root
    return all(diagonal[i] > others[i] for i in range(size))


# Everything together --------------------------------------------------------------------


def check(record: object) -> list[str]:
    """The claims shown by the record; raises Rejected if a step fails."""
    keys = {"field", "edges", "low_state", "high_state", "window", "critical_field", "jump", "energy_floor",
            "window_certificate", "energy_certificate", "blocks"}
    record = table(record, keys, "record")

    # 1. the graph
    edges = []
    for edge in rows(record["edges"], 30, "edges"):
        a, b = (whole(v, 0, SITES - 1, "edge") for v in rows(edge, 2, "edge"))
        need(a < b, "edge: not written as [a, b] with a < b")
        edges.append((a, b))
    need(len(set(edges)) == 30, "an edge is repeated")
    group = automorphisms(edges)

    # 2. the test states
    h0 = rational(record["field"], "field")
    m_low, e_low = test_state(record["low_state"], edges, h0, "low_state")
    m_high, e_high = test_state(record["high_state"], edges, h0, "high_state")

    # 3. the deduction, from H_h0 >= g - c (M - m)^2 and H_h0 >= floor, both shown in 4 and 5
    window = table(record["window"], {"low", "high"}, "window")
    a, b = rational(window["low"], "window"), rational(window["high"], "window")
    head = table(record["window_certificate"], {"c", "m", "g", "denominator"}, "window_certificate")
    c, m, g = (rational(head[k], k) for k in ("c", "m", "g"))
    need(c >= 0, "c is negative")
    need(m_low < a < b < m_high, "the window does not lie between the magnetizations of the test states")
    bound = g - c * max((a - m) ** 2, (b - m) ** 2)
    need(bound > max(e_low, e_high), "the certificate does not exclude the whole window")

    floor = rational(record["energy_floor"], "energy_floor")
    need(floor <= min(e_low, e_high), "the energy floor is above the energy of a test state")
    field = table(record["critical_field"], {"above", "below"}, "critical_field")
    above, below = rational(field["above"], "critical_field"), rational(field["below"], "critical_field")
    need(above < h0 - (e_low - floor) * Fraction(1, b - m_low), "the lower bound for h* is not shown")
    need(below > h0 + (e_high - floor) * Fraction(1, m_high - a), "the upper bound for h* is not shown")
    jump = rational(record["jump"], "jump")
    need(jump <= b - a, "the jump is not shown to be this large")

    # 4. the identities
    other = table(record["energy_certificate"], {"denominator"}, "energy_certificate")
    units = [whole(x["denominator"], 1, 10**60, "denominator") for x in (head, other)]
    classes = Classes(group)
    blocks = []
    sums: list[dict[int, int]] = [{}, {}]
    for block in rows(record["blocks"], None, "blocks"):
        matrices, parts = read_block(block, classes, group)
        blocks.append(matrices)
        for total, part in zip(sums, parts):
            for n, x in part.items():
                total[n] = total.get(n, 0) + x
    targets = [left_side(edges, h0, c, m, g), left_side(edges, h0, Fraction(0), Fraction(0), floor)]
    for name, target, total, unit in zip(CERTIFICATES, targets, sums, units):
        wanted = class_sums(target, classes)
        same = all(wanted.get(n, 0) * unit == total.get(n, 0) for n in range(classes.count))
        need(same, f"{name}: the two sides are different polynomials")

    # 5. positive definiteness
    for number, matrices in enumerate(blocks):
        for name, matrix, unit in zip(CERTIFICATES, matrices, units):
            need(positive_definite(matrix, unit), f"{name}: matrix {number} is not shown to be positive definite")

    sizes = ", ".join(str(len(matrices[0])) for matrices in blocks)
    print(f"two certificates with matrices of sizes {sizes}; {classes.count} classes of monomials compared")
    return [
        f"E({h0}) >= {record['energy_floor']}",
        "for no real h does a ground state of H_h on the icosahedron graph have magnetization M with "
        f"{window['low']} <= M <= {window['high']}",
        f"critical field h* > {field['above']}",
        f"critical field h* < {field['below']}",
        f"magnetization jump at h* > {record['jump']}",
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = path.read_bytes()
        if data[:2] == b"\x1f\x8b":
            data = gzip.decompress(data)
        record = json.loads(data, parse_float=no_float, parse_constant=no_float)
    except (OSError, EOFError, ValueError, RecursionError, Rejected) as error:
        print(f"REJECTED: {path}: {error}", file=sys.stderr)
        return 1
    try:
        claims = check(record)
    except Rejected as error:
        print(f"REJECTED: {error}", file=sys.stderr)
        return 1
    for claim in claims:
        print(f"CLAIM: {claim}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
