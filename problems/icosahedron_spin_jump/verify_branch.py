"""Exact check of the branch of ground states above the magnetization jump of the icosahedron.

Run from the repo root:
    uv run python problems/icosahedron_spin_jump/verify_branch.py            # the recorded result
    uv run python problems/icosahedron_spin_jump/verify_branch.py PATH       # another input, e.g. a control

Standard library, integers and Fractions only. Exit 0 only if every step below holds.

Notation. E is the edge list, s_0, ..., s_11 are unit vectors in R^3, M = sum_i z_i, H_0 = sum_{ij in E} s_i.s_j,
r = sqrt 5 > 0. A number a + b r with rational a, b is the pair (a, b). Put

    f = H_0 - [-5 r + (M - 2) + (4 + r)(M - 2)^2 / 20].

A monomial is a product over sites of z^k u^q or z^k conj(u)^q, u = x + i y. Steps (PROOF.md, part 2):

1. E is the edge list of the icosahedron graph; its 120 automorphisms are found.
2. The numbers of the deduction. The bounds for h* and the window are read from result.json, which verify.py checks.
3. The graph without two antipodal vertices is the circulant graph on 10 vertices with steps 1 and 2.
   Its smallest eigenvalue is -r, for the frequencies 3 and 7 only.
4. The relations: polynomials in the z_i that vanish at every state with f = 0 and M > 5, each written as an
   explicit combination of images of the charge 0 forms with the factor M - 5.
5. Every matrix Z is symmetric and positive definite: all its leading principal minors are positive.
6. The identity: the average over the automorphisms of
       p = sum over blocks, sum_{i,j} Z[i,j] conj(w_i) w_j  (times M - 5 in some blocks)
   is f, modulo x_i^2 + y_i^2 + z_i^2 = 1.
Steps 5 and 6 give f >= 0 for every state with M >= 5 (Proposition 6); steps 3 and 4 give the cases of
equality (Lemmas 7 and 8, Proposition 9), and step 2 the ground states above h* (Theorem 10).
"""

from __future__ import annotations

import gzip
import json
import re
import sys
from fractions import Fraction
from math import comb
from pathlib import Path

RECORDED = Path(__file__).with_name("branch.json.gz")
JUMP_RECORD = Path(__file__).with_name("result.json")
SITES = 12
RATIONAL = re.compile(r"-?[0-9]{1,60}(?:/[1-9][0-9]{0,59})?")
SECTORS = [("1", 0), ("1", 1), ("1", 2), ("1", 3), ("M-5", 0), ("M-5", 1), ("M-5", 2)]

Pair = tuple[int, int]
Monomial = tuple[tuple[int, int, int], ...]


class Rejected(Exception):
    """The input does not show the claim."""


def need(condition: object, message: str) -> None:
    if not condition:
        raise Rejected(message)


# Reading the record ---------------------------------------------------------------------


def no_float(text: str) -> None:
    raise Rejected(f"the record holds the inexact number {text}")


def load(path: Path) -> object:
    data = path.read_bytes()
    if data[:2] == b"\x1f\x8b":
        data = gzip.decompress(data)
    return json.loads(data, parse_float=no_float, parse_constant=no_float)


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


# Numbers a + b sqrt 5 ---------------------------------------------------------------------


def sign(x: tuple) -> int:
    """The sign of a + b r, r = sqrt 5 > 0; r is irrational, so only (0, 0) is zero."""
    a, b = x
    if a >= 0 and b >= 0:
        return int(a > 0 or b > 0)
    if a <= 0 and b <= 0:
        return -1
    larger = a * a > 5 * b * b
    return 1 if larger == (a > 0) else -1


def plus(x: tuple, y: tuple) -> tuple:
    return x[0] + y[0], x[1] + y[1]


def minus(x: tuple, y: tuple) -> tuple:
    return x[0] - y[0], x[1] - y[1]


def product(x: tuple, y: tuple) -> tuple:
    return x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0]


def inverse(x: tuple) -> tuple:
    """(a - b r) / (a^2 - 5 b^2), for x not zero."""
    norm = Fraction(1, x[0] * x[0] - 5 * x[1] * x[1])
    return x[0] * norm, -x[1] * norm


# Step 1: the graph ----------------------------------------------------------------------


def regular_icosahedron() -> list[list[bool]]:
    """Adjacency of the 12 points (0, e, d phi) and cyclic shifts, e, d = +-1. A coordinate
    a + b phi is the pair (a, b), and phi^2 = phi + 1. The inner products of distinct points are phi
    (nearest), -phi and -(2 + phi)."""
    points = []
    for shift in range(3):
        for e in (1, -1):
            for d in (1, -1):
                p = [(0, 0), (e, 0), (0, d)]
                points.append(p[shift:] + p[:shift])

    def dot(p: list, q: list) -> Pair:
        one = sum(a * c + b * d for (a, b), (c, d) in zip(p, q))
        phi = sum(a * d + b * c + b * d for (a, b), (c, d) in zip(p, q))
        return one, phi

    return [[dot(p, q) == (0, 1) for q in points] for p in points]


def automorphisms(near: list[list[bool]]) -> list[tuple[int, ...]]:
    """All automorphisms of the graph; rejects a graph that is not the icosahedron graph."""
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
    back = [found[0].index(v) for v in range(SITES)]
    group = [tuple(g[back[v]] for v in range(SITES)) for g in found]
    pairs = [(v, w) for v in range(SITES) for w in range(SITES)]
    need(all(near[g[v]][g[w]] == near[v][w] for g in group for v, w in pairs), "internal: not an automorphism")
    return group


# Step 2: the deduction --------------------------------------------------------------------


def deduction(record: dict, window: tuple[Fraction, Fraction], field: tuple[Fraction, Fraction]) -> None:
    """The statements about numbers in Proposition 9 and Theorem 10 of PROOF.md."""

    def number(x: Fraction | int) -> tuple:
        return Fraction(x), Fraction(0)

    root = (Fraction(0), Fraction(1))
    beta = plus(number(4), root)  # 4 + sqrt 5
    slope = inverse(beta)
    need(product(beta, slope) == (1, 0), "internal: inverse")

    def floor(m: tuple) -> tuple:
        """-5 r + (M - 2) + (4 + r)(M - 2)^2 / 20"""
        d = minus(m, number(2))
        return plus(minus(d, product(number(5), root)), product(product(beta, number(Fraction(1, 20))), product(d, d)))

    def magnetization(h: tuple) -> tuple:
        """mu(h) = 2 + 10 (h - 1) / (4 + r)"""
        return plus(number(2), product(product(number(10), minus(h, number(1))), slope))

    def energy(h: tuple) -> tuple:
        """-5 r - 2 h - 5 (h - 1)^2 / (4 + r)"""
        d = minus(h, number(1))
        return minus(product(number(-5), root), plus(product(number(2), h), product(product(number(5), slope), product(d, d))))

    # Polynomials of degree at most 2 in each variable that agree on a 3 x 3 grid are equal.
    for i in range(3):
        for j in range(3):
            h, m = number(i), number(j)
            d = minus(m, magnetization(h))
            square = product(product(beta, number(Fraction(1, 20))), product(d, d))
            need(minus(floor(m), product(h, m)) == plus(energy(h), square), "completing the square fails")
        # the energy 10 t + 20 t^2 - 5 r (1 - t^2) of a decagon state with M = 2 + 10 t
        t = i
        state = plus(number(10 * t + 20 * t * t), product(number(-5 * (1 - t * t)), root))
        need(state == floor(number(2 + 10 * t)), "a decagon state does not have equality")
    top = plus(number(5), root)  # the saturation field 5 + sqrt 5
    need(magnetization(top) == (12, 0), "mu is not 12 at saturation")
    need(energy(top) == minus(number(30), product(number(12), top)), "wrong energy at saturation")
    need(sign(slope) > 0, "mu is not increasing")

    above, below = field
    need(window[1] >= 5, "ground states above h* are not known to have M > 5")
    need(1 < above < below, "wrong bounds for h*")
    need(sign(minus(top, number(below))) > 0, "h* is not below saturation")
    ends = table(record["upper_end"], {"above", "below"}, "upper_end")
    low, high = magnetization(number(above)), magnetization(number(below))
    need(sign(minus(low, number(rational(ends["above"], "upper_end")))) >= 0, "the lower bound for the upper end is not shown")
    need(sign(minus(number(rational(ends["below"], "upper_end")), high)) >= 0, "the upper bound for the upper end is not shown")
    jump = rational(record["jump"], "jump")
    need(sign(minus(minus(low, number(window[0])), number(jump))) >= 0, "the jump is not shown to be this large")


# Step 3: ten spins around two poles ---------------------------------------------------------


def antipodes(near: list[list[bool]]) -> list[int]:
    """The one vertex at distance 3 from each vertex."""
    out = []
    for v in range(SITES):
        far = [w for w in range(SITES) if w != v and not near[v][w] and not any(a and b for a, b in zip(near[v], near[w]))]
        need(len(far) == 1, "internal: antipode")
        out.append(far[0])
    need(all(out[out[v]] == v for v in range(SITES)), "internal: antipode")
    return out


def ring(near: list[list[bool]], anti: list[int], group: list[tuple[int, ...]]) -> None:
    """For each pair of antipodal vertices: each has 5 neighbours among the other ten vertices, and these
    have a cyclic order in which neighbours are exactly the vertices one or two steps apart. All such
    orders, over the six pairs, are images of one another under the automorphisms."""
    orders = set()
    for v in range(SITES):
        if v > anti[v]:
            continue
        others = [w for w in range(SITES) if w not in (v, anti[v])]
        need(all(sum(near[p][w] for w in others) == 5 for p in (v, anti[v])), "a pole does not have 5 neighbours in the ring")

        def extend(order: list[int]) -> None:
            k = len(order)
            if k == 10:
                orders.add(tuple(order))
                return
            for w in others:
                if w not in order and all(near[w][order[j]] == ((k - j) % 10 in (1, 2, 8, 9)) for j in range(k)):
                    extend([*order, w])

        extend([])
        need(any(set(order) == set(others) for order in orders), "the ten vertices have no such order")
    need(len(orders) == 120, "wrong number of cyclic orders")
    first = min(orders)
    need({tuple(g[v] for v in first) for g in group} == orders, "the cyclic orders are not all equivalent")

    # c_j = 2 cos(36 j degrees), as (a, b) for (a + b r) / 2: c_0 = 2, c_1 = (1 + r) / 2, c_{j+1} = c_1 c_j - c_{j-1}
    c = [(4, 0), (1, 1)]
    while len(c) < 12:
        x = product(c[1], c[-1])
        need(x[0] % 2 == 0 and x[1] % 2 == 0, "internal: cosines")
        c.append(minus((x[0] // 2, x[1] // 2), c[-2]))
    need(c[10] == c[0] and c[11] == c[1], "internal: cosines are not periodic")
    twice = [plus(c[j], c[2 * j % 10]) for j in range(10)]  # twice the eigenvalue c_j + c_{2j} of the frequency j
    need([j for j in range(10) if twice[j] == (0, -2)] == [3, 7], "-sqrt 5 is not the eigenvalue of 3 and 7 only")
    need(all(sign(plus(twice[j], (0, 2))) > 0 for j in range(10) if j not in (3, 7)), "-sqrt 5 is not the smallest eigenvalue")


# Polynomials --------------------------------------------------------------------------------
# On one site the functions z^k u^q (q >= 0) and z^k conj(u)^(-q) (q < 0) form a basis of the
# polynomials in x, y, z modulo x^2 + y^2 + z^2 = 1. A monomial is a sorted tuple of (site, k, q) with
# (k, q) != (0, 0).


def times_on_site(k: int, q: int, m: int, s: int) -> list[tuple[int, int, int]]:
    """z^k [q] times z^m [s] as a list of (power of z, charge, coefficient). For q and s of opposite
    sign, t = min(|q|, |s|) factors u conj(u) = 1 - z^2 appear."""
    t = min(abs(q), abs(s)) if q * s < 0 else 0
    return [(k + m + 2 * j, q + s, comb(t, j) * (-1) ** j) for j in range(t + 1)]


def times(p: Monomial, q: Monomial) -> dict[Monomial, int]:
    left = {s: (k, c) for s, k, c in p}
    right = {s: (k, c) for s, k, c in q}
    out: list[tuple[tuple, int]] = [((), 1)]
    for s in sorted(left.keys() | right.keys()):
        factor = times_on_site(*left.get(s, (0, 0)), *right.get(s, (0, 0)))
        out = [(mono + (((s, k, c),) if k or c else ()), x * y) for mono, x in out for k, c, y in factor]
    total: dict[Monomial, int] = {}
    for mono, x in out:
        total[mono] = total.get(mono, 0) + x
    return total


def conj(p: Monomial) -> Monomial:
    return tuple((s, k, -q) for s, k, q in p)


def moved(g: tuple[int, ...], p: Monomial) -> Monomial:
    """The monomial with every site v replaced by g[v]."""
    return tuple(sorted((g[s], k, q) for s, k, q in p))


class Classes:
    """Classes of monomials under the 120 automorphisms and complex conjugation."""

    def __init__(self, group: list[tuple[int, ...]]) -> None:
        self.group = group
        self.number: dict[Monomial, int] = {}
        self.count = 0

    def __getitem__(self, mono: Monomial) -> int:
        if mono not in self.number:
            for g in self.group:
                image = moved(g, mono)
                self.number[image] = self.number[conj(image)] = self.count
            self.count += 1
        return self.number[mono]

    def sums(self, polynomial: dict[Monomial, int]) -> dict[int, int]:
        """The sum of the coefficients over each class."""
        out: dict[int, int] = {}
        for mono, x in polynomial.items():
            n = self[mono]
            out[n] = out.get(n, 0) + x
        return out


def target(edges: list[Pair]) -> dict[Monomial, Pair]:
    """20 f = 20 H_0 + 100 r - 20 (M - 2) - (4 + r)(M^2 - 4 M + 4), with integer pairs as coefficients."""
    out: dict[Monomial, Pair] = {}

    def add(mono: Monomial, a: int, b: int) -> None:
        out[mono] = plus(out.get(mono, (0, 0)), (a, b))

    for i, j in edges:  # s_i.s_j = z_i z_j + (u_i conj(u_j) + conj(u_i) u_j) / 2
        add(((i, 1, 0), (j, 1, 0)), 20, 0)
        add(((i, 0, 1), (j, 0, -1)), 10, 0)
        add(((i, 0, -1), (j, 0, 1)), 10, 0)
    for i in range(SITES):
        add(((i, 1, 0),), -20 + 16, 4)
        add(((i, 2, 0),), -4, -1)
        for j in range(i + 1, SITES):
            add(((i, 1, 0), (j, 1, 0)), -8, -2)
    add((), 40 - 16, 100 - 4)
    return out


# The certificate ------------------------------------------------------------------------------


def read_monomial(value: object, charge: int) -> Monomial:
    need(isinstance(value, list) and len(value) <= SITES, "not a monomial")
    mono = []
    for part in value:
        rows(part, 3, "monomial")
        s, k, q = whole(part[0], 0, SITES - 1, "site"), whole(part[1], 0, 9, "power"), whole(part[2], -9, 9, "charge")
        need(k or q, "a factor 1 in a monomial")
        mono.append((s, k, q))
    need(all(a[0] < b[0] for a, b in zip(mono, mono[1:])), "monomial: sites are not increasing")
    need(sum(q for _, _, q in mono) == charge, "a monomial of the wrong charge")
    return tuple(mono)


def read_pair(value: object, what: str) -> Pair:
    a, b = rows(value, 2, what)
    need(type(a) is int and type(b) is int, f"{what}: not integers")
    return a, b


def read_block(value: object, size: int) -> tuple[list[dict[int, Pair]], list[list[Pair]]]:
    """The forms w_i, each a dictionary from monomials (by number) to coefficients, and the full matrix."""
    value = table(value, {"forms", "matrix"}, "block")
    forms = []
    for form in rows(value["forms"], None, "forms"):
        w: dict[int, Pair] = {}
        for term in rows(form, None, "form"):
            k = whole(rows(term, 3, "form")[0], 0, size - 1, "form")
            need(k not in w, "a monomial twice in one form")
            w[k] = read_pair(term[1:], "form")
        forms.append(w)
    half = rows(value["matrix"], len(forms), "matrix")
    lower = [[read_pair(x, "matrix") for x in rows(row, i + 1, "matrix row")] for i, row in enumerate(half)]
    n = len(forms)
    return forms, [[lower[max(i, j)][min(i, j)] for j in range(n)] for i in range(n)]


def positive_definite(matrix: list[list[Pair]]) -> bool:
    """Whether the symmetric matrix over Z[r] is positive definite. Fraction-free elimination (Bareiss)
    gives the leading principal minors as pivots, and by Sylvester's criterion all must be positive."""
    n = len(matrix)
    a = [row[:] for row in matrix]
    previous = (1, 0)
    for k in range(n):
        if sign(a[k][k]) <= 0:
            return False
        norm = previous[0] * previous[0] - 5 * previous[1] * previous[1]
        for i in range(k + 1, n):
            for j in range(k + 1, i + 1):
                x = minus(product(a[i][j], a[k][k]), product(a[i][k], a[j][k]))
                x = product(x, (previous[0], -previous[1]))
                need(x[0] % norm == 0 and x[1] % norm == 0, "internal: a division in the elimination is not exact")
                a[i][j] = (x[0] // norm, x[1] // norm)
        previous = a[k][k]
    return True


def pair_classes(monomials: list[Monomial], group: list[tuple[int, ...]]) -> tuple[list[list[int]], list[Pair]]:
    """Numbers for the classes of pairs (k, l) of monomials under the automorphisms and exchange, as a
    table, and one pair from each class."""
    index = {p: k for k, p in enumerate(monomials)}
    need(len(index) == len(monomials), "a monomial is listed twice")
    images = [[index.get(moved(g, p), -1) for p in monomials] for g in group]
    need(all(k >= 0 for image in images for k in image), "the list of monomials is not closed under the automorphisms")
    size = len(monomials)
    label = [[-1] * size for _ in range(size)]
    first = []
    for k in range(size):
        for m in range(k, size):
            if label[k][m] < 0:
                for image in images:
                    a, b = image[k], image[m]
                    label[a][b] = label[b][a] = len(first)
                first.append((k, m))
    return label, first


def sector_sums(factor: str, monomials: list[Monomial], blocks: list, classes: Classes) -> dict[int, Pair]:
    """The class sums of sum over blocks, sum_{i,j} Z[i,j] conj(w_i) w_j, times M - 5 if the factor says so.

    With W the matrix of the forms, the sum is sum_{k,l} X[k,l] conj(p_k) p_l, X = W^T Z W. The class sums of
    conj(p_k) p_l are the same for all pairs (k, l) in one class (an automorphism permutes the monomials within
    each class, and so does conjugation), so only the sums of X over the classes of pairs are needed."""
    label, first = pair_classes(monomials, classes.group)
    one, root = [0] * len(first), [0] * len(first)
    for forms, matrix in blocks:
        for w, line in zip(forms, matrix):
            row: dict[int, list[int]] = {}  # the form sum_j Z[i,j] w_j
            for v, (c, d) in zip(forms, line):
                for m, (a, b) in v.items():
                    x = row.setdefault(m, [0, 0])
                    x[0] += c * a + 5 * d * b
                    x[1] += c * b + d * a
            dense = [(m, c, d) for m, (c, d) in row.items()]
            for k, (a, b) in w.items():
                here = label[k]
                for m, c, d in dense:
                    n = here[m]
                    one[n] += a * c + 5 * b * d
                    root[n] += a * d + b * c
    out: dict[int, Pair] = {}
    for (k, m), a, b in zip(first, one, root):
        polynomial = times(conj(monomials[k]), monomials[m])
        if factor == "M-5":
            longer: dict[Monomial, int] = {}
            for mono, x in polynomial.items():
                longer[mono] = longer.get(mono, 0) - 5 * x
                for v in range(SITES):
                    for more, y in times(mono, ((v, 1, 0),)).items():
                        longer[more] = longer.get(more, 0) + x * y
            polynomial = longer
        for n, x in classes.sums(polynomial).items():
            out[n] = plus(out.get(n, (0, 0)), (a * x, b * x))
    return out


# Step 4: the relations ------------------------------------------------------------------------


def wanted_relations(anti: list[int]) -> list[dict[Monomial, int]]:
    """The 73 polynomials of Lemma 7. The axes are the six antipodal pairs, a is the smaller vertex of its axis,
    and y_a = 1 - z_a:
      z_v - z_v'  for antipodal v, v' (12),
      (z_a - z_b)(z_c - z_d)  for four different axes (45),
      5 (y_a^2 - y_b^2) - (y_a - y_b) Y  for two axes, Y the sum of the six y (15),
      5 (sum of the y_a^2) - Y^2 (1)."""

    def poly(*terms: tuple) -> dict[Monomial, int]:
        """The sum of c f g over the triples (c, f, g); a linear function is a dictionary, None for its constant."""
        out: dict[Monomial, int] = {}
        for c, f, g in terms:
            for v, x in f.items():
                for w, y in g.items():
                    sites = sorted(s for s in (v, w) if s is not None)
                    mono = ((v, 2, 0),) if len(sites) == 2 and v == w else tuple((s, 1, 0) for s in sites)
                    out[mono] = out.get(mono, 0) + c * x * y
        return {mono: x for mono, x in out.items() if x}

    axes = [v for v in range(SITES) if v < anti[v]]
    y = {a: {None: 1, a: -1} for a in axes}
    total = {None: 6, **{a: -1 for a in axes}}
    out = [poly((1, {v: 1, anti[v]: -1}, {None: 1})) for v in range(SITES)]
    pairs = [(a, b) for a in axes for b in axes if a < b]
    out += [poly((1, {a: 1, b: -1}, {c: 1, d: -1})) for a, b in pairs for c, d in pairs if a < c and len({a, b, c, d}) == 4]
    out += [poly((5, y[a], y[a]), (-5, y[b], y[b]), (-1, {a: -1, b: 1}, total)) for a, b in pairs]
    out.append(poly(*((5, y[a], y[a]) for a in axes), (-1, total, total)))
    need(len(out) == 73, "internal: relations")
    return out


def relations(value: object, monomials: list[Monomial], blocks: list, anti: list[int], group: list) -> None:
    """Each record is a combination of images of forms: terms [block, form, automorphism g, a, b] stand for
    (a + b r) times the form with every site v replaced by g[v]. Its value must be the denominator times a
    polynomial, and the images of these polynomials, up to sign and the exchange of antipodes, must cover all wanted ones."""
    allowed = set(group)
    axis = [min(v, anti[v]) for v in range(SITES)]
    shown = set()

    def on_axes(polynomial: dict[Monomial, int]) -> frozenset:
        """Replace z_v by z_a, a the smaller vertex of the axis of v; allowed once z_v = z_v' is known."""
        out: dict[Monomial, int] = {}
        for mono, x in polynomial.items():
            sites = [axis[s] for s, k, _ in mono for _ in range(k)]
            image = tuple(sorted((s, sites.count(s), 0) for s in set(sites)))
            out[image] = out.get(image, 0) + x
        return frozenset((mono, x) for mono, x in out.items() if x)

    wanted = wanted_relations(anti)
    for number, relation in enumerate(rows(value, None, "relations")):
        relation = table(relation, {"denominator", "terms"}, "relation")
        unit = whole(relation["denominator"], 1, 10**12, "relation denominator")
        total: dict[Monomial, Pair] = {}
        for term in rows(relation["terms"], None, "relation"):
            block, form, g, a, b = rows(term, 5, "relation term")
            forms = blocks[whole(block, 0, len(blocks) - 1, "relation block")][0]
            w = forms[whole(form, 0, len(forms) - 1, "relation form")]
            g = tuple(rows(g, SITES, "automorphism"))
            need(all(type(v) is int for v in g) and g in allowed, "a relation uses a map that is not an automorphism")
            x = read_pair([a, b], "relation term")
            for k, y in w.items():
                mono = moved(g, monomials[k])
                total[mono] = plus(total.get(mono, (0, 0)), product(x, y))
        need(all(b == 0 and a % unit == 0 for a, b in total.values()), "a relation does not have integer coefficients")
        shown_here = {mono: a // unit for mono, (a, _) in total.items() if a}
        need(shown_here, "an empty relation")
        need(all(q == 0 for mono in shown_here for _, _, q in mono), "a relation contains x or y")
        for g in group:
            image = {moved(g, mono): x for mono, x in shown_here.items()}
            if number == 0:
                shown.add(frozenset(image.items()))
            else:
                shown.add(on_axes(image))
                shown.add(on_axes({mono: -x for mono, x in image.items()}))
        if number == 0:
            need(all(frozenset(p.items()) in shown for p in wanted[:SITES]), "z_v = z_v' for antipodes is not shown")
    need(all(frozenset(p.items()) in shown for p in wanted), "a wanted relation is not shown")


# Everything together ----------------------------------------------------------------------------


def premises() -> tuple[tuple[Fraction, Fraction], tuple[Fraction, Fraction]]:
    """The window and the bounds for h* of the first part, claims of verify.py."""
    first = load(JUMP_RECORD)
    need(isinstance(first, dict) and isinstance(first.get("window"), dict), "result.json: wrong form")
    window = table(first["window"], {"low", "high"}, "window")
    field = table(first.get("critical_field"), {"above", "below"}, "critical_field")
    return (
        (rational(window["low"], "window"), rational(window["high"], "window")),
        (rational(field["above"], "critical_field"), rational(field["below"], "critical_field")),
    )


def check(record: object) -> list[str]:
    """The claims shown by the record; raises Rejected if a step fails."""
    record = table(record, {"edges", "denominator", "sectors", "relations", "upper_end", "jump"}, "record")

    # 1. the graph
    edges = []
    near = [[False] * SITES for _ in range(SITES)]
    for edge in rows(record["edges"], 30, "edges"):
        a, b = (whole(v, 0, SITES - 1, "edge") for v in rows(edge, 2, "edge"))
        need(a < b, "edge: not written as [a, b] with a < b")
        edges.append((a, b))
        near[a][b] = near[b][a] = True
    need(len(set(edges)) == 30, "an edge is repeated")
    group = automorphisms(near)
    anti = antipodes(near)

    # 2. and 3. the deduction and the ring
    window, field = premises()
    deduction(record, window, field)
    ring(near, anti, group)

    # the certificate
    unit = whole(record["denominator"], 1, 10**200, "denominator")
    sectors = []
    for value, (factor, charge) in zip(rows(record["sectors"], len(SECTORS), "sectors"), SECTORS):
        value = table(value, {"factor", "charge", "monomials", "blocks"}, "sector")
        need(value["factor"] == factor and value["charge"] == charge and type(value["charge"]) is int, "wrong sector")
        monomials = [read_monomial(x, charge) for x in rows(value["monomials"], None, "monomials")]
        blocks = [read_block(x, len(monomials)) for x in rows(value["blocks"], None, "blocks")]
        sectors.append((factor, charge, monomials, blocks))

    # 4. the relations, from the forms with charge 0 and the factor M - 5
    _, _, monomials, blocks = next(s for s in sectors if s[:2] == ("M-5", 0))
    relations(record["relations"], monomials, blocks, anti, group)

    # 5. positive definite matrices
    for factor, charge, _, blocks in sectors:
        for number, (_, matrix) in enumerate(blocks):
            need(positive_definite(matrix), f"factor {factor}, charge {charge}: matrix {number} is not positive definite")

    # 6. the identity, times 20 and the common denominator
    classes = Classes(group)
    total: dict[int, Pair] = {}
    for factor, _, monomials, blocks in sectors:
        for n, x in sector_sums(factor, monomials, blocks, classes).items():
            total[n] = plus(total.get(n, (0, 0)), x)
    wanted: dict[int, Pair] = {}
    for mono, x in target(edges).items():
        n = classes[mono]
        wanted[n] = plus(wanted.get(n, (0, 0)), x)
    for n in range(classes.count):
        a, b = total.get(n, (0, 0))
        c, d = wanted.get(n, (0, 0))
        need((20 * a, 20 * b) == (unit * c, unit * d), "the two sides of the identity are different polynomials")

    count = sum(len(blocks) for _, _, _, blocks in sectors)
    size = sum(len(matrix) for _, _, _, blocks in sectors for _, matrix in blocks)
    print(f"{count} positive definite matrices of total size {size}; {classes.count} classes of monomials compared")
    print("premises from result.json, checked by verify.py: the window and the bounds for h*")
    floor = "-5 sqrt(5) + (M - 2) + (4 + sqrt(5)) (M - 2)^2 / 20"
    return [
        f"no state with M >= 5 has H_0 < {floor}",
        f"no state with M > 5 has H_0 = {floor}, except the decagon states and the state with all spins up",
        f"upper end of the magnetization jump at h* > {record['upper_end']['above']}",
        f"upper end of the magnetization jump at h* < {record['upper_end']['below']}",
        f"magnetization jump at h* > {record['jump']}",
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = load(path)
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
