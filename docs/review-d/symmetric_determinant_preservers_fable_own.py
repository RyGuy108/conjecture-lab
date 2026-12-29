"""Reviewer's check of problems/symmetric_determinant_preservers/PROOF.md, written from the text of the proof.

Run from the repo root:
    uv run python docs/review-d/symmetric_determinant_preservers_fable_own.py

Nothing is imported from the problem folder and no file is read. All arithmetic is exact: the fields with 2, 4, 8 and 16 elements and
the ring GF(2)[x] (a field of fractions of it is not perfect) as bit patterns, the field with 3 elements as numbers modulo 3, and
polynomials in t over these as tuples of coefficients. Determinants and Pfaffians are expanded from their definitions.

What is computed: the steps of Theorem 1 for the field with 3 elements; the formulas (5), (6), (7); that the maps (3) have
property (1) and what goes wrong for a wrong constant or an even n; the steps 1 to 4 of section 5 on maps of both kinds; the
pieces of step 3; and, without assuming anything about the map, the number of all maps with (1) for (q, n) = (2, 2), (3, 2),
(4, 2) and (2, 3). The last is the number 40320 of section 6. The case (3, 3) is not counted here.
"""

from __future__ import annotations

import random
import sys
from itertools import product

CHECKS = 0
FAILURES = 0


def report(what: str, good: bool) -> None:
    global CHECKS, FAILURES
    CHECKS += 1
    FAILURES += not good
    print(("ok   " if good else "FAIL ") + what)


# ---------------------------------------------------------------- rings


class Char2:
    """GF(2)[x] if modulus is None, else GF(2)[x] modulo an irreducible polynomial. An element is the integer whose bits are its coefficients."""

    def __init__(self, modulus: int | None = None) -> None:
        self.modulus, self.zero, self.one, self.table = modulus, 0, 1, None
        if modulus is not None:
            self.degree = modulus.bit_length() - 1
            self.elements = list(range(1 << self.degree))
            self.table = [[self.slow(a, b) for b in self.elements] for a in self.elements]

    def slow(self, a: int, b: int) -> int:
        out = 0
        while b:
            if b & 1:
                out ^= a
            a, b = a << 1, b >> 1
        if self.modulus is not None:
            for bit in range(out.bit_length() - 1, self.degree - 1, -1):
                if out >> bit & 1:
                    out ^= self.modulus << (bit - self.degree)
        return out

    def add(self, a: int, b: int) -> int:
        return a ^ b

    def neg(self, a: int) -> int:
        return a

    def mul(self, a: int, b: int) -> int:
        return self.slow(a, b) if self.table is None else self.table[a][b]

    def inv(self, a: int) -> int:
        return self.table[a].index(1)

    def sqrt(self, a: int) -> int:
        return next(b for b in self.elements if self.table[b][b] == a)

    def random(self, rng: random.Random) -> int:
        return rng.randrange(8) if self.modulus is None else rng.choice(self.elements)


class Prime3:
    zero, one, elements = 0, 1, [0, 1, 2]

    def add(self, a: int, b: int) -> int:
        return (a + b) % 3

    def neg(self, a: int) -> int:
        return -a % 3

    def mul(self, a: int, b: int) -> int:
        return a * b % 3

    def inv(self, a: int) -> int:
        return a

    def random(self, rng: random.Random) -> int:
        return rng.randrange(3)


class Poly:
    """Polynomials in t over a ring; (c_0, c_1, ...) without zeros at the end."""

    def __init__(self, base) -> None:
        self.base, self.zero, self.one = base, (), (base.one,)

    def trim(self, a: list) -> tuple:
        while a and a[-1] == self.base.zero:
            a.pop()
        return tuple(a)

    def add(self, a: tuple, b: tuple) -> tuple:
        if len(a) < len(b):
            a, b = b, a
        return self.trim([self.base.add(x, b[i]) if i < len(b) else x for i, x in enumerate(a)])

    def neg(self, a: tuple) -> tuple:
        return tuple(self.base.neg(x) for x in a)

    def mul(self, a: tuple, b: tuple) -> tuple:
        if not a or not b:
            return ()
        out = [self.base.zero] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                out[i + j] = self.base.add(out[i + j], self.base.mul(x, y))
        return self.trim(out)

    def line(self, constant, slope) -> tuple:
        """constant + slope * t."""
        return self.trim([constant, slope])


def coefficient(p: tuple, k: int, zero=0):
    return p[k] if k < len(p) else zero


F2, F4, F8, F16, RING, F3 = Char2(0b10), Char2(0b111), Char2(0b1011), Char2(0b10011), Char2(), Prime3()

# ---------------------------------------------------------------- matrices over a ring


def det(ring, m):
    if not m:
        return ring.one
    total = ring.zero
    for j, x in enumerate(m[0]):
        if x != ring.zero:
            term = ring.mul(x, det(ring, [row[:j] + row[j + 1 :] for row in m[1:]]))
            total = ring.add(total, ring.neg(term) if j % 2 else term)
    return total


def pfaffian(ring, m):
    """Characteristic 2, so no signs: the sum over j of m_0j times the Pfaffian without the rows and columns 0 and j."""
    if not m:
        return ring.one
    total = ring.zero
    for j in range(1, len(m)):
        if m[0][j] != ring.zero:
            keep = [i for i in range(1, len(m)) if i != j]
            total = ring.add(total, ring.mul(m[0][j], pfaffian(ring, [[m[a][b] for b in keep] for a in keep])))
    return total


def without(m, i):
    keep = [a for a in range(len(m)) if a != i]
    return [[m[a][b] for b in keep] for a in keep]


def q_of(ring, a):
    n = len(a)
    return [[ring.zero if k == l else ring.add(ring.mul(a[k][k], a[l][l]), ring.mul(a[k][l], a[k][l])) for l in range(n)] for k in range(n)]


def d_of(a):
    return [a[i][i] for i in range(len(a))]


def f_of(ring, q, d):
    total = ring.zero
    for i, x in enumerate(d):
        total = ring.add(total, ring.mul(x, pfaffian(ring, without(q, i))))
    return total


def wedge(ring, u, v):
    return [[ring.add(ring.mul(u[k], v[l]), ring.mul(u[l], v[k])) for l in range(len(u))] for k in range(len(u))]


def plus(ring, a, b):
    return [[ring.add(x, y) for x, y in zip(r, s)] for r, s in zip(a, b)]


def scaled(ring, t, a):
    return [[ring.mul(t, x) for x in row] for row in a]


def times(ring, a, b):
    out = [[ring.zero] * len(b[0]) for _ in a]
    for i, row in enumerate(a):
        for h, x in enumerate(row):
            if x != ring.zero:
                for j, y in enumerate(b[h]):
                    out[i][j] = ring.add(out[i][j], ring.mul(x, y))
    return out


def turned(a):
    return [list(row) for row in zip(*a)]


def apply(ring, m, v):
    return [x[0] for x in times(ring, m, [[y] for y in v])]


def adjugate(ring, m):
    n = len(m)
    out = [[ring.zero] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            minor = det(ring, [[m[a][b] for b in range(n) if b != i] for a in range(n) if a != j])
            out[i][j] = ring.neg(minor) if (i + j) % 2 else minor
    return out


def inverse(field, m):
    return scaled(field, field.inv(det(field, m)), adjugate(field, m))


def rank(field, rows) -> int:
    rows = [list(r) for r in rows]
    out = 0
    for c in range(len(rows[0]) if rows else 0):
        pivot = next((r for r in range(out, len(rows)) if rows[r][c] != field.zero), None)
        if pivot is None:
            continue
        rows[out], rows[pivot] = rows[pivot], rows[out]
        scale = field.inv(rows[out][c])
        rows[out] = [field.mul(scale, x) for x in rows[out]]
        for r in range(len(rows)):
            if r != out and rows[r][c] != field.zero:
                factor = rows[r][c]
                rows[r] = [field.add(x, field.neg(field.mul(factor, y))) for x, y in zip(rows[r], rows[out])]
        out += 1
    return out


def identity(ring, n):
    return [[ring.one if i == j else ring.zero for j in range(n)] for i in range(n)]


def random_symmetric(ring, n, rng):
    a = [[ring.zero] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            a[i][j] = a[j][i] = ring.random(rng)
    return a


def random_alternate(ring, n, rng):
    a = random_symmetric(ring, n, rng)
    for i in range(n):
        a[i][i] = ring.zero
    return a


def random_invertible(field, n, rng):
    while True:
        p = [[field.random(rng) for _ in range(n)] for _ in range(n)]
        if det(field, p) != field.zero:
            return p


def from_d_and_q(field, d, q):
    """The symmetric matrix with the diagonal d and Q = q; the field is perfect of characteristic 2."""
    n = len(d)
    return [[d[k] if k == l else field.sqrt(field.add(q[k][l], field.mul(d[k], d[l]))) for l in range(n)] for k in range(n)]


def as_polynomials(poly, constant, slope):
    """The matrix constant + t * slope over the polynomial ring."""
    return [[poly.line(x, y) for x, y in zip(r, s)] for r, s in zip(constant, slope)]


def power(ring, a, e):
    out = ring.one
    for _ in range(e):
        out = ring.mul(out, a)
    return out


# ---------------------------------------------------------------- the maps (2) and (3)


def map_2(field, a, p):
    return lambda m: scaled(field, a, times(field, times(field, p, m), turned(p)))


def map_3(field, k, p):
    def phi(m):
        s = [field.sqrt(m[i][i]) for i in range(len(m))]
        inner = [[field.add(field.mul(k, m[i][j]), field.mul(field.add(1, k), field.mul(s[i], s[j]))) for j in range(len(m))] for i in range(len(m))]
        return times(field, times(field, p, inner), turned(p))

    return phi


def has_property_on(field, phi, pairs) -> bool:
    return all(det(field, plus(field, a, scaled(field, t, b))) == det(field, plus(field, phi(a), scaled(field, t, phi(b)))) for a, b in pairs for t in field.elements)


# ---------------------------------------------------------------- Theorem 1


def theorem_1(rng: random.Random) -> None:
    poly = Poly(F3)
    for n in (2, 3):
        places = [(i, j) for i in range(n) for j in range(i, n)]
        everything = []
        for entries in product(range(3), repeat=len(places)):
            m = [[0] * n for _ in range(n)]
            for (i, j), x in zip(places, entries):
                m[i][j] = m[j][i] = x
            everything.append(m)
        invertible = [m for m in everything if det(F3, m)]
        report(f"section 2, n = {n}: the invertible symmetric matrices over 3 elements span the space", rank(F3, [[m[i][j] for i, j in places] for m in invertible]) == len(places))
        ranks = [rank(F3, m) for m in everything]
        degree_one = all(len(det(poly, as_polynomials(poly, a, b))) <= 2 for b, r in zip(everything, ranks) if r == 1 for a in everything)
        report(f"section 2, n = {n}: for B of rank 1, det(A + tB) has degree at most 1 in t for all A ({ranks.count(1)} matrices B)", degree_one)
        reached = all(any(len(det(poly, as_polynomials(poly, a, b))) == r + 1 for a in everything) for b, r in zip(everything, ranks) if r >= 2)
        report(f"section 2, n = {n}: for B of rank r >= 2 some A gives the degree r", reached)
    # n = 2: all S with ab - c^2 = det(a E_11 + b E_22 + cS) for all a, b, c
    found = []
    for s11, s12, s22 in product(range(3), repeat=3):
        if all((a * b - c * c) % 3 == ((a + c * s11) * (b + c * s22) - c * c * s12 * s12) % 3 for a, b, c in product(range(3), repeat=3)):
            found.append((s11, s12, s22))
    report("section 2, n = 2: the equation holds exactly for S = H_12 and S = -H_12", sorted(found) == [(0, 1, 0), (0, 2, 0)])
    # n = 3, (i, j, k) = (1, 2, 3): all signs e with product 1 and all S
    found = []
    for e in ((1, 1, 1), (1, 2, 2), (2, 1, 2), (2, 2, 1)):
        for s in product(range(3), repeat=6):
            s11, s12, s13, s22, s23, s33 = s
            good = True
            for a, b, c, x in product(range(3), repeat=4):
                m11, m22, m33 = a * e[0] + c * s11, b * e[1] + c * s22, x * e[2] + c * s33
                m12, m13, m23 = c * s12, c * s13, c * s23
                value = m11 * (m22 * m33 - m23 * m23) - m12 * (m12 * m33 - m23 * m13) + m13 * (m12 * m23 - m22 * m13)
                if (value - x * (a * b - c * c)) % 3:
                    good = False
                    break
            if good:
                found.append((e, s))
    expected = sorted((e, (0, h, 0, 0, 0, 0)) for e in ((1, 1, 1), (2, 2, 1)) for h in (1, 2))
    report("section 2, n = 3: the equation holds exactly for e_k = 1 and S = H_ij or -H_ij", sorted(found) == expected)
    h = [[0, 1, 1], [1, 0, 1], [1, 1, 0]]
    report("section 2: det(H_12 + H_13 + H_23) = 2", det(F3, h) == 2)
    # the maps (2) for n = 3: a = 1, because a^3 det(P)^2 = a
    basis = [[[1 if (i, j) in ((r, c), (c, r)) else 0 for j in range(3)] for i in range(3)] for r in range(3) for c in range(r, 3)]
    images = set()
    for entries in product(range(3), repeat=9):
        p = [list(entries[0:3]), list(entries[3:6]), list(entries[6:9])]
        if det(F3, p):
            images.add(tuple(tuple(map(tuple, times(F3, times(F3, p, b), turned(p)))) for b in basis))
    report(f"the maps (2) for 3 elements and n = 3: {len(images)} different maps (the record of the folder counts 5616 maps with (1))", len(images) == 5616)


# ---------------------------------------------------------------- section 3


def section_3(rng: random.Random) -> None:
    five = bordered = True
    for ring, name in ((RING, "GF(2)[x]"), (F4, "4 elements"), (F8, "8 elements")):
        for n in (2, 3, 4, 5):
            for _ in range(12 if n < 5 else 4):
                a = random_symmetric(ring, n, rng)
                value = pfaffian(ring, q_of(ring, a)) if n % 2 == 0 else f_of(ring, q_of(ring, a), d_of(a))
                five &= det(ring, a) == value
                if n % 2:
                    q, d = random_alternate(ring, n, rng), [ring.random(rng) for _ in range(n)]
                    big = [q[i] + [d[i]] for i in range(n)] + [d + [ring.zero]]
                    bordered &= pfaffian(ring, big) == f_of(ring, q, d)
    report("(5): det A = Pf(Q(A)) for even n and f(Q(A), d(A)) for odd n, for n = 2 to 5 over GF(2)[x] and the fields with 4 and 8 elements", five)
    report("section 3: f(Q, d) is the Pfaffian of [[Q, d], [d^T, 0]]", bordered)
    wrong = sum(det(F4, a) != pfaffian(F4, [[0 if i == j else F4.mul(a[i][j], a[i][j]) for j in range(4)] for i in range(4)]) for a in (random_symmetric(F4, 4, rng) for _ in range(40)))
    report(f"  wrong variant: with the entries a_kl^2 in place of Q(A), (5) fails for {wrong} of 40 matrices", wrong > 0)

    six_q = six_f = six_det = True
    for ring in (RING, F4, F8):
        for n in (2, 3, 4, 5):
            for _ in range(8 if n < 5 else 3):
                a, b, t = random_symmetric(ring, n, rng), random_symmetric(ring, n, rng), ring.random(rng)
                total = plus(ring, a, scaled(ring, t, b))
                right = plus(ring, plus(ring, q_of(ring, a), scaled(ring, t, wedge(ring, d_of(a), d_of(b)))), scaled(ring, ring.mul(t, t), q_of(ring, b)))
                six_q &= q_of(ring, total) == right
                if n % 2:
                    q, d, v = random_alternate(ring, n, rng), [ring.random(rng) for _ in range(n)], [ring.random(rng) for _ in range(n)]
                    six_f &= f_of(ring, plus(ring, q, wedge(ring, d, v)), d) == f_of(ring, q, d)
                    short = f_of(ring, plus(ring, q_of(ring, a), scaled(ring, ring.mul(t, t), q_of(ring, b))), [ring.add(x, ring.mul(t, y)) for x, y in zip(d_of(a), d_of(b))])
                    six_det &= det(ring, total) == short
                else:
                    six_det &= det(ring, total) == pfaffian(ring, right)
    report("(6): Q(A + tB) = Q(A) + t d(A) ^ d(B) + t^2 Q(B)", six_q)
    report("(6): f(Q + d ^ v, d) = f(Q, d)", six_f)
    report("(6): the two formulas for det(A + tB)", six_det)

    seven = degree = True
    depends_on_d = 0
    for field in (F4, F8):
        poly = Poly(field)
        for n in (2, 3, 4):
            for _ in range(10):
                b = random_symmetric(field, n, rng)
                q1, q2, c = random_alternate(field, n, rng), random_alternate(field, n, rng), field.random(rng)
                vectors = [[field.random(rng) for _ in range(n)] for _ in range(5)]
                a1, a1b = from_d_and_q(field, vectors[0], q1), from_d_and_q(field, vectors[1], q1)
                a2 = from_d_and_q(field, vectors[2], q2)
                a3 = from_d_and_q(field, vectors[3], plus(field, q1, q2))
                a4 = from_d_and_q(field, vectors[4], scaled(field, c, q1))
                h = [coefficient(det(poly, as_polynomials(poly, b, a)), 2) for a in (a1, a1b, a2, a3, a4)]
                seven &= h[0] == h[1] and h[3] == field.add(h[0], h[2]) and h[4] == field.mul(c, h[0])
                first = [coefficient(det(poly, as_polynomials(poly, b, a)), 1) for a in (a1, a1b)]
                depends_on_d += first[0] != first[1]
                if n % 2 == 0:
                    u, v = vectors[0], vectors[1]
                    degree &= len(pfaffian(poly, as_polynomials(poly, q1, wedge(field, u, v)))) <= 2
    report("(7): the coefficient of t^2 in det(B + tA) depends only on Q(A), and linearly", seven)
    report("(7): Pf(Q + t u ^ v) has degree at most 1 in t", degree)
    report(f"  wrong variant: the coefficient of t is not a function of Q(A) in {depends_on_d} of 60 cases", depends_on_d > 0)


# ---------------------------------------------------------------- section 4


def section_4(rng: random.Random) -> None:
    for field, name, n, pairs in ((F4, "4", 3, 60), (F8, "8", 3, 30), (F16, "16", 3, 12), (F8, "8", 5, 4)):
        good, additive, wrong = True, 0, 0
        ks = [k for k in field.elements if k not in (0, 1)]
        for k in ks if len(ks) <= 6 else rng.sample(ks, 4):
            p = random_invertible(field, n, rng)
            # multiply the first row so that k^((n-1)/2) det P = 1
            factor = field.inv(field.mul(power(field, k, (n - 1) // 2), det(field, p)))
            p[0] = [field.mul(factor, x) for x in p[0]]
            phi = map_3(field, k, p)
            sample = [(random_symmetric(field, n, rng), random_symmetric(field, n, rng)) for _ in range(pairs)]
            good &= has_property_on(field, phi, sample)
            additive += all(phi(plus(field, a, b)) == plus(field, phi(a), phi(b)) for a, b in sample)
            p[0] = [field.mul(k, x) for x in p[0]]
            wrong += has_property_on(field, map_3(field, k, p), sample)
        report(f"section 4: the maps (3) have (1), {name} elements, n = {n}, on {pairs} random pairs for each k and all t", good)
        report(f"  none of them is additive on its sample; with det P multiplied by k none has (1) ({name} elements, n = {n})", additive == 0 and wrong == 0)
    e11, e22 = [[1, 0, 0], [0, 0, 0], [0, 0, 0]], [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
    g = map_3(F4, 2, identity(F4, 3))
    difference = plus(F4, g(plus(F4, e11, e22)), plus(F4, g(e11), g(e22)))
    report("section 4: g(E_11 + E_22) - g(E_11) - g(E_22) = (1 + k)(E_12 + E_21)", difference == [[0, 3, 0], [3, 0, 0], [0, 0, 0]])
    # even n: kA + (1 + k) s s^T does not keep the zeros of det(A + tB), so no constant repairs it
    broken = 0
    for n in (2, 4):
        g = map_3(F4, 2, identity(F4, n))
        for _ in range(400):
            a, b, t = random_symmetric(F4, n, rng), random_symmetric(F4, n, rng), F4.random(rng)
            broken += (det(F4, plus(F4, a, scaled(F4, t, b))) == 0) != (det(F4, plus(F4, g(a), scaled(F4, t, g(b)))) == 0)
    report(f"  wrong variant: for n = 2 and 4 the map kA + (1 + k) s s^T does not keep det(A + tB) = 0 ({broken} of 800 cases)", broken > 0)
    k_one = map_3(F4, 1, identity(F4, 3))
    a = random_symmetric(F4, 3, rng)
    report("section 4: for k = 1 the map (3) is A -> P A P^T", k_one(a) == a)


# ---------------------------------------------------------------- section 5


def steps_on_a_map(field, n, phi, expected_l, r, rng) -> bool:
    """Steps 1, 2 and 4 of section 5, with G computed from the map as in the proof."""
    one = identity(field, n)
    g = []
    for i in range(n):
        a = [row[:] for row in one]
        a[i][i] = field.zero  # I - E_ii
        adj = adjugate(field, phi(a))
        g.append([adj[j][j] for j in range(n)])
    if det(field, g) == field.zero:
        return False
    low = inverse(field, g)
    good = low == expected_l
    c = det(field, low)
    if n % 2:
        good &= field.mul(c, power(field, r, (n - 1) // 2)) == 1
    for _ in range(12):
        a = random_symmetric(field, n, rng)
        image = phi(a)
        good &= apply(field, g, d_of(image)) == d_of(a) and d_of(image) == apply(field, low, d_of(a))
        good &= q_of(field, image) == scaled(field, r, times(field, times(field, low, q_of(field, a)), turned(low)))
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                total = field.zero
                for k in range(n):
                    total = field.add(total, field.mul(field.mul(low[i][k], low[j][k]), field.mul(a[k][k], a[k][k])))
                    for l in range(k + 1, n):
                        m = field.add(field.mul(low[i][k], low[j][l]), field.mul(low[i][l], low[j][k]))
                        total = field.add(total, field.mul(r, field.mul(m, field.mul(a[k][l], a[k][l]))))
                        total = field.add(total, field.mul(field.add(1, r), field.mul(m, field.mul(a[k][k], a[l][l]))))
                good &= field.mul(image[i][j], image[i][j]) == total
    return good


def section_5(rng: random.Random) -> None:
    good = True
    count = 0
    for field, n in ((F4, 3), (F8, 3), (F8, 5)):
        for _ in range(4 if n == 3 else 1):
            k = rng.choice([x for x in field.elements if x not in (0, 1)])
            p = random_invertible(field, n, rng)
            factor = field.inv(field.mul(power(field, k, (n - 1) // 2), det(field, p)))
            p[0] = [field.mul(factor, x) for x in p[0]]
            squares = [[field.mul(x, x) for x in row] for row in p]
            good &= steps_on_a_map(field, n, map_3(field, k, p), squares, field.mul(k, k), rng)
            count += 1
    report(f"section 5, steps 1, 2, 4 and (8) on {count} maps (3): G is invertible, L = (p_ij^2), d(phi(A)) = L d(A), Q(phi(A)) = k^2 L Q(A) L^T, c r^((n-1)/2) = 1", good)
    good, count = True, 0
    for field, n in ((F4, 2), (F4, 3), (F8, 3), (F4, 4), (F8, 4)):
        for _ in range(3):
            p = random_invertible(field, n, rng)
            # a with a^n det(P)^2 = 1: try all a
            options = [a for a in field.elements if a and field.mul(power(field, a, n), field.mul(det(field, p), det(field, p))) == 1]
            if not options:
                continue
            a = rng.choice(options)
            low = [[field.mul(a, field.mul(x, x)) for x in row] for row in p]
            good &= steps_on_a_map(field, n, map_2(field, a, p), low, 1, rng)
            count += 1
    report(f"section 5, the same on {count} maps (2): L = (a p_ij^2) and r = 1", good and count >= 8)

    # step 2: det(C + tA) = t^2 Q(A)_kl + O(t^3)
    good = True
    for field in (F4, F8):
        poly = Poly(field)
        for n in (2, 3, 4):
            a = random_symmetric(field, n, rng)
            q = q_of(field, a)
            for k in range(n):
                for l in range(k + 1, n):
                    c = [[field.one if i == j and i not in (k, l) else field.zero for j in range(n)] for i in range(n)]
                    value = det(poly, as_polynomials(poly, c, a))
                    good &= coefficient(value, 0) == 0 and coefficient(value, 1) == 0 and coefficient(value, 2) == q[k][l]
    report("step 2: det(C + tA) = t^2 Q(A)_kl + O(t^3) for C = the sum of the E_ii with i != k, l", good)

    # step 3: the three rules, and the formula for Pf(Q + t u ^ v)
    rules = formula = True
    for ring in (RING, F4, F8):
        for n in (2, 3, 4, 5):
            for _ in range(4):
                low = [[ring.random(rng) for _ in range(n)] for _ in range(n)]
                q, d, v = random_alternate(ring, n, rng), [ring.random(rng) for _ in range(n)], [ring.random(rng) for _ in range(n)]
                moved = times(ring, times(ring, low, q), turned(low))
                c = det(ring, low)
                if n % 2:
                    rules &= f_of(ring, moved, apply(ring, low, d)) == ring.mul(c, f_of(ring, q, d))
                else:
                    rules &= pfaffian(ring, moved) == ring.mul(c, pfaffian(ring, q))
                rules &= wedge(ring, apply(ring, low, d), apply(ring, low, v)) == times(ring, times(ring, low, wedge(ring, d, v)), turned(low))
    for field in (F4, F8):
        poly = Poly(field)
        for n in (2, 4):
            done = 0
            while done < 8:
                q = random_alternate(field, n, rng)
                if pfaffian(field, q) == 0:
                    continue
                done += 1
                u, v = [field.random(rng) for _ in range(n)], [field.random(rng) for _ in range(n)]
                slope = sum_of(field, [field.mul(x, y) for x, y in zip(v, apply(field, inverse(field, q), u))])
                left = pfaffian(poly, as_polynomials(poly, q, wedge(field, u, v)))
                formula &= left == poly.line(pfaffian(field, q), field.mul(pfaffian(field, q), slope))
    report("step 3: f(L Q L^T, L d) = det(L) f(Q, d), Pf(L Q L^T) = det(L) Pf(Q), (Lu) ^ (Lv) = L (u ^ v) L^T", rules)
    report("step 3: Pf(Q + t u ^ v) = Pf(Q)(1 + t v^T Q^(-1) u) for invertible Q, n = 2 and 4", formula)

    # step 3: the invertible alternate matrices span Alt_4 over 4 elements, the pair of the proof, and the vector of the pf_i
    places = [(i, j) for i in range(4) for j in range(i + 1, 4)]
    rows = []
    for entries in product(F4.elements, repeat=6):
        m = [[0] * 4 for _ in range(4)]
        for (i, j), x in zip(places, entries):
            m[i][j] = m[j][i] = x
        if pfaffian(F4, m):
            rows.append(list(entries))
    report(f"step 3: the {len(rows)} invertible alternate 4 x 4 matrices over 4 elements span the space of dimension 6", rank(F4, rows) == 6)
    pair = True
    for field in (F4, F8):
        for t in field.elements:
            if t in (0, 1):
                continue
            j = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]]
            first = plus(field, wedge(field, [1, 0, 0, 0], [0, 1, 0, 0]), j)
            second = plus(field, scaled(field, t, wedge(field, [1, 0, 0, 0], [0, 1, 0, 0])), j)
            pair &= pfaffian(field, first) != 0 and pfaffian(field, second) != 0
    report("step 3: e_1 ^ e_2 + J and t e_1 ^ e_2 + J are invertible for t != 0, 1", pair)
    kernel = True
    for field, n in ((F4, 3), (F8, 3), (F4, 5), (F8, 5)):
        for _ in range(10):
            q = random_alternate(field, n, rng)
            p = [pfaffian(field, without(q, i)) for i in range(n)]
            r = rank(field, q)
            kernel &= apply(field, q, p) == [0] * n and (any(p) == (r == n - 1))
    report("step 3: Q p = 0 for the vector p of the pf_i(Q), and p != 0 exactly if the rank is n - 1", kernel)

    # step 4: the matrix of the squares
    good = True
    for ring in (RING, F4, F8):
        for n in (2, 3, 4):
            for _ in range(5):
                p, x = [[ring.random(rng) for _ in range(n)] for _ in range(n)], random_symmetric(ring, n, rng)
                low = [[ring.mul(e, e) for e in row] for row in p]
                image = times(ring, times(ring, p, x), turned(p))
                good &= d_of(image) == apply(ring, low, d_of(x)) and det(ring, low) == ring.mul(det(ring, p), det(ring, p))
                good &= q_of(ring, image) == times(ring, times(ring, low, q_of(ring, x)), turned(low))
    report("step 4: d(P X P^T) = L d(X), Q(P X P^T) = L Q(X) L^T and det L = det(P)^2 for L = (p_ij^2), also over GF(2)[x]", good)
    # step 4, r != 1: over GF(2)[x] the element x is not a square, and squares are closed under addition
    squares = {RING.mul(a, a) for a in range(64)}
    report("step 4: the squares of GF(2)[x] are closed under addition, and x is not a square", all((RING.mul(a, a) ^ RING.mul(b, b)) in squares for a in range(8) for b in range(8)) and 0b10 not in squares)

    # n = 3 over 4 elements, the reviewer's second argument: in the coordinates (d, q), q = (Q_23, Q_13, Q_12), the maps of the
    # theorem are (d, q) -> (L d, L^(-T) q) with L invertible, and r = 1 / det L decides between (2) and (3)
    good, kinds = True, [0, 0]
    for _ in range(40):
        low = random_invertible(F4, 3, rng)
        r = F4.inv(det(F4, low))
        p = [[F4.sqrt(x) for x in row] for row in low]
        phi = map_2(F4, 1, p) if r == 1 else map_3(F4, F4.sqrt(r), p)
        kinds[r != 1] += 1
        back = turned(inverse(F4, low))
        for _ in range(12):
            a, b = random_symmetric(F4, 3, rng), random_symmetric(F4, 3, rng)
            qa, qi = q_of(F4, a), q_of(F4, phi(a))
            good &= d_of(phi(a)) == apply(F4, low, d_of(a))
            good &= [qi[1][2], qi[0][2], qi[0][1]] == apply(F4, back, [qa[1][2], qa[0][2], qa[0][1]])
            good &= has_property_on(F4, phi, [(a, b)])
    report(f"n = 3, 4 elements: for 40 invertible L the map of step 4 ({kinds[0]} of kind (2), {kinds[1]} of kind (3)) is (d, q) -> (L d, L^(-T) q) and has (1)", good and min(kinds) > 0)


def sum_of(ring, values):
    total = ring.zero
    for x in values:
        total = ring.add(total, x)
    return total


# ---------------------------------------------------------------- all maps, nothing assumed


def all_maps(field, n: int) -> tuple[int, int, bool]:
    """(number of maps with (1), number of maps (2), whether every map (2) was found among them)."""
    places = [(i, j) for i in range(n) for j in range(i, n)]
    keys = list(product(field.elements, repeat=len(places)))
    index = {key: at for at, key in enumerate(keys)}
    size = len(keys)

    def matrix(key):
        m = [[0] * n for _ in range(n)]
        for (i, j), x in zip(places, key):
            m[i][j] = m[j][i] = x
        return m

    def key_of(m):
        return tuple(m[i][j] for i, j in places)

    values = [det(field, matrix(key)) for key in keys]
    multiple = [[index[tuple(field.mul(t, x) for x in key)] for key in keys] for t in field.elements]
    total = [[index[tuple(field.add(x, y) for x, y in zip(a, b))] for b in keys] for a in keys]
    table = [[tuple(values[total[a][multiple[t][b]]] for t in field.elements) for b in range(size)] for a in range(size)]

    def has_property(phi) -> bool:
        return all(table[phi[a]][phi[b]] == table[a][b] for a in range(size) for b in range(size))

    # the maps (2), each checked from the table
    known = set()
    for entries in product(field.elements, repeat=n * n):
        p = [list(entries[n * i : n * i + n]) for i in range(n)]
        square = field.mul(det(field, p), det(field, p))
        if square == 0:
            continue
        for a in field.elements:
            if a and field.mul(power(field, a, n), square) == 1:
                known.add(tuple(index[key_of(scaled(field, a, times(field, times(field, p, matrix(key)), turned(p))))] for key in keys))
    if not all(has_property(phi) for phi in known):
        return -1, len(known), False

    # a base: matrices A_1, ..., A_m whose rows of the table tell all B apart
    base, label = [], [0] * size
    for a in range(size):
        if len(set(label)) == size:
            break
        new = list(zip(label, table[a]))
        if len(set(new)) > len(set(label)):
            names = {pair: at for at, pair in enumerate(sorted(set(new)))}
            label, base = [names[pair] for pair in new], base + [a]
    signature = [tuple(table[a][b] for a in base) for b in range(size)]

    verdict: dict[tuple, bool] = {}
    count = 0
    found_known = set()

    def leaf(images: tuple) -> None:
        nonlocal count
        if images not in verdict:
            where = {}
            for y in range(size):
                where[tuple(table[x][y] for x in images)] = y
            phi = [where.get(s, -1) for s in signature]
            good = len(where) == size and -1 not in phi and has_property(phi)
            # a map (2) after a map with (1) has (1), and after a map without (1) it has not; so one check serves a whole class
            for g in known:
                verdict[tuple(g[x] for x in images)] = good
            if good and tuple(phi) in known:
                found_known.update(tuple(g[x] for x in images) for g in known)
        count += verdict[images]

    def search(images: tuple) -> None:
        at = len(images)
        if at == len(base):
            leaf(images)
            return
        b = base[at]
        for y in range(size):
            if table[y][y] == table[b][b] and all(table[images[i]][y] == table[base[i]][b] and table[y][images[i]] == table[b][base[i]] for i in range(at)):
                search((*images, y))

    search(())
    return count, len(known), len(found_known) == len(known)


def counts() -> None:
    for field, q, n, number, of_kind_2 in ((F2, 2, 2, 6, 6), (F3, 3, 2, 48, 48), (F4, 4, 2, 60, 60), (F2, 2, 3, 40320, 168)):
        found, known, inside = all_maps(field, n)
        report(f"all maps with (1), nothing assumed, {q} elements and n = {n}: {found} maps, of which {known} are maps (2)", (found, known, inside) == (number, of_kind_2, True))


def main() -> int:
    rng = random.Random(20261228)
    theorem_1(rng)
    section_3(rng)
    section_4(rng)
    section_5(rng)
    counts()
    print(f"checks: {CHECKS}, failures: {FAILURES}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
