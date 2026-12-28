"""Reviewer's check of problems/polynomial_preserving_maps/PROOF.md, written from the definitions in that file.

Run from the repo root:
    uv run python docs/review-d/polynomial_preserving_maps_fable_own.py

Nothing is imported from the problem folder and no file is read. Fields are built here from an irreducible polynomial found by search.
P, L, s, H, phi_k and D are computed as section 2 and 3 of PROOF.md define them, and the statements are then tested:
the equation P(x + c y) = P(phi(x) + c phi(y)) for all points over the fields with 2, 3, 4, 5, 7, 8 and 9 elements (Theorem 2) and with
4 elements (Theorem 1), and at random points over the fields with 8, 9, 25 and 27 elements (Theorem 1), together with (1), (2), rad P and L_P.
Wrong variants of the maps and of the polynomial have to fail.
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


class Field:
    """The field with p^e elements. An element is a number below p^e; its digits in base p are the coefficients of a polynomial in t."""

    def __init__(self, p: int, e: int) -> None:
        self.p, self.e, self.q = p, e, p**e
        q = self.q
        digits = [[x // p**i % p for i in range(e)] for x in range(q)]
        number = {tuple(d): x for x, d in enumerate(digits)}
        self.add = [[number[tuple((a + b) % p for a, b in zip(dx, dy))] for dy in digits] for dx in digits]
        self.neg = [number[tuple(-a % p for a in dx)] for dx in digits]
        for low in product(range(p), repeat=e):  # t^e + low, tried until every element other than 0 has an inverse
            mul = [[0] * q for _ in range(q)]
            for x in range(q):
                for y in range(q):
                    long = [0] * (2 * e - 1)
                    for i, a in enumerate(digits[x]):
                        for j, b in enumerate(digits[y]):
                            long[i + j] = (long[i + j] + a * b) % p
                    for top in range(2 * e - 2, e - 1, -1):
                        for i, a in enumerate(low):
                            long[top - e + i] = (long[top - e + i] - long[top] * a) % p
                    mul[x][y] = number[tuple(long[:e])]
            if all(1 in row for row in mul[1:]):
                self.mul = mul
                break
        else:
            raise SystemExit("no field found")
        self.inv = [0] + [row.index(1) for row in self.mul[1:]]

    def power(self, x: int, k: int) -> int:
        out = 1
        for _ in range(k):
            out = self.mul[out][x]
        return out

    def root(self, x: int) -> int:
        """The p-th root."""
        return self.power(x, self.p ** (self.e - 1))

    def total(self, values: list[int]) -> int:
        out = 0
        for v in values:
            out = self.add[out][v]
        return out

    def times(self, *values: int) -> int:
        out = 1
        for v in values:
            out = self.mul[out][v]
        return out

    def vector_sum(self, x: tuple[int, ...], y: tuple[int, ...], c: int = 1) -> tuple[int, ...]:
        return tuple(self.add[a][self.mul[c][b]] for a, b in zip(x, y))


def rank(F: Field, rows: list[tuple[int, ...]]) -> int:
    rows = [list(r) for r in rows]
    out = 0
    for j in range(len(rows[0]) if rows else 0):
        pivot = next((r for r in rows if r[j]), None)
        if pivot is None:
            continue
        out += 1
        scale = F.inv[pivot[j]]
        rows = [[F.add[a][F.neg[F.times(r[j], scale, b)]] for a, b in zip(r, pivot)] for r in rows]
    return out


def preserves(F: Field, points: list[tuple[int, ...]], value: dict, phi: dict) -> bool:
    return all(value[F.vector_sum(x, y, c)] == value[F.vector_sum(phi[x], phi[y], c)] for x in points for y in points for c in range(F.q))


def additive(F: Field, points: list[tuple[int, ...]], phi: dict) -> bool:
    return all(phi[F.vector_sum(x, y)] == F.vector_sum(phi[x], phi[y]) for x in points for y in points)


def radical(F: Field, points: list[tuple[int, ...]], value: dict) -> list[tuple[int, ...]]:
    return [u for u in points if all(value[F.vector_sum(a, u, c)] == value[a] for a in points for c in range(1, F.q))]


# ---------------------------------------------------------------- Theorem 2


def theorem_2_two_elements() -> None:
    F = Field(2, 1)
    points = list(product(range(2), repeat=3))
    value = {x: x[0] * x[1] * x[2] for x in points}
    phi = {x: x for x in points}
    phi[(1, 0, 0)], phi[(0, 1, 1)] = (0, 1, 1), (1, 0, 0)
    gradients = [(x[1] * x[2], x[0] * x[2], x[0] * x[1]) for x in points]
    good = preserves(F, points, value, phi) and not additive(F, points, phi) and rank(F, gradients) == 3 and radical(F, points, value) == [(0, 0, 0)]
    report("Theorem 2, 2 elements: the map preserves x1 x2 x3 for all x, y, c, is not additive, the gradients have rank 3, rad P = 0", good)
    u = (1, 1, 1)
    report("  the two facts used: phi(u) = u and phi(x + u) = phi(x) + u for all x", phi[u] == u and all(phi[F.vector_sum(x, u)] == F.vector_sum(phi[x], u) for x in points))
    wrong = {x: x for x in points}
    wrong[(1, 0, 0)], wrong[(0, 1, 0)] = (0, 1, 0), (1, 0, 0)
    report("  wrong variant: exchanging (1,0,0) and (0,1,0), which do not differ by u, does not preserve P", not preserves(F, points, value, wrong))


def anisotropic_form(F: Field) -> tuple[int, int] | None:
    """r, s with x^2 + r x y + s y^2 without zeros other than 0."""
    for r in range(F.q):
        for s in range(F.q):
            if all(F.total([F.mul[x][x], F.times(r, x, y), F.times(s, y, y)]) for x in range(F.q) for y in range(F.q) if (x, y) != (0, 0)):
                return r, s
    return None


def theorem_2(p: int, e: int) -> None:
    F = Field(p, e)
    q = F.q
    r, s = anisotropic_form(F)
    points = list(product(range(q), repeat=2))

    def form(x: tuple[int, int]) -> int:
        return F.total([F.mul[x[0]][x[0]], F.times(r, x[0], x[1]), F.times(s, x[1], x[1])])

    value = {x: F.power(form(x), q - 1) for x in points}
    zero_one = all(value[x] == (x != (0, 0)) for x in points)
    k = 2 if q > 2 else None
    line = {(c, 0) for c in range(q)}
    phi = {x: (F.mul[k][x[0]], F.mul[k][x[1]]) if x in line else x for x in points}
    two = F.add[1][1]
    minus_one = F.neg[1]
    gradients = []
    for x in points:
        outer = F.times(minus_one, F.power(form(x), q - 2))  # q - 1 is -1 in F
        inner = (F.add[F.mul[two][x[0]]][F.mul[r][x[1]]], F.add[F.mul[r][x[0]]][F.times(two, s, x[1])])
        gradients.append((F.mul[outer][inner[0]], F.mul[outer][inner[1]]))
    good = zero_one and preserves(F, points, value, phi) and not additive(F, points, phi) and rank(F, gradients) == 2 and radical(F, points, value) == [(0, 0)]
    report(f"Theorem 2, {q} elements: P = N^(q-1) is 1 off the origin, phi preserves it for all x, y, c, is not additive, the gradients have rank 2, rad P = 0", good)
    plain = {x: form(x) for x in points}
    report(f"  wrong variant, {q} elements: the same map does not preserve N itself", not preserves(F, points, plain, phi))
    shear = {x: (F.add[x[0]][1], x[1]) if x[1] == 1 else x for x in points}
    report(f"  wrong variant, {q} elements: a map that moves the line y = 1 along itself does not preserve N^(q-1)", not preserves(F, points, value, shear))


# ---------------------------------------------------------------- Theorem 1


class Example:
    """Section 2 and 3 of PROOF.md over the field F of characteristic p. A point is (x_1, x_2, x_3, a_1..a_(p-1), b_0..b_(p-1))."""

    def __init__(self, F: Field) -> None:
        self.F, self.p, self.n = F, F.p, 2 * F.p + 2

    def split(self, X: tuple[int, ...]) -> tuple[tuple[int, ...], tuple[int, ...], tuple[int, ...]]:
        p = self.p
        return X[:3], X[3 : p + 2], X[p + 2 :]

    def P(self, X: tuple[int, ...]) -> int:
        F, p = self.F, self.p
        x, a, b = self.split(X)
        terms = [F.times(F.power(x[0], p - 1), F.power(x[1], p - 1), x[2])]
        for j in range(1, p):
            terms.append(F.times(x[2], F.power(x[0], p - 1 - j), F.power(x[1], j - 1), F.power(a[j - 1], p)))
        for j in range(p):
            terms.append(F.neg[F.times(F.power(x[0], p - 1 - j), F.power(x[1], j), F.power(b[j], p))])
        return F.total(terms)

    def L(self, z: tuple[int, ...], a: tuple[int, ...], b: tuple[int, ...]) -> int:
        F, p = self.F, self.p
        terms = [F.times(F.power(z[0], p - 1 - j), F.power(z[1], j - 1), z[2], a[j - 1]) for j in range(1, p)]
        terms += [F.neg[F.times(F.power(z[0], p - 1 - j), F.power(z[1], j), b[j])] for j in range(p)]
        return F.total(terms)

    def s(self, v: tuple[int, ...]) -> tuple[tuple[int, ...], tuple[int, ...]]:
        F, p = self.F, self.p
        a = tuple(F.times(F.power(v[0], j), F.power(v[1], p - j)) for j in range(1, p))
        b = tuple(F.times(F.power(v[0], j), F.power(v[1], p - 1 - j), v[2]) for j in range(p))
        return a, b

    def H(self, z: tuple[int, ...], v: tuple[int, ...]) -> int:
        return self.L(z, *self.s(v))

    def phi_k(self, k: int, X: tuple[int, ...]) -> tuple[int, ...]:
        F = self.F
        x, a, b = self.split(X)
        sa, sb = self.s(tuple(F.root(c) for c in x))
        one_minus_k = F.add[1][F.neg[k]]
        return x + tuple(F.add[F.mul[k][c]][F.mul[one_minus_k][d]] for c, d in zip(a + b, sa + sb))

    def D(self, k: int, X: tuple[int, ...]) -> tuple[int, ...]:
        F, p = self.F, self.p
        x, a, b = self.split(X)
        back = F.inv[k]
        return (x[0], x[1], F.mul[F.power(back, p)][x[2]]) + a + tuple(F.mul[back][c] for c in b)

    def phi(self, k: int, X: tuple[int, ...]) -> tuple[int, ...]:
        return self.D(k, self.phi_k(k, X))

    def gradient_support(self) -> bool:
        """P depends on a_j and b_j only through p-th powers: P(x, a, b) = P(x, a', b') if the p-th powers agree, which is always so; and the
        formal derivative of a p-th power is 0. Tested here as: P is additive in each a_j^p and b_j^p for fixed x."""
        F, rng = self.F, random.Random(5)
        for _ in range(300):
            X = tuple(rng.randrange(F.q) for _ in range(self.n))
            i = rng.randrange(3, self.n)
            d1, d2 = rng.randrange(F.q), rng.randrange(F.q)
            at = lambda d: self.P(X[:i] + (d,) + X[i + 1 :])  # noqa: E731
            if F.add[at(F.add[d1][d2])][at(0)] != F.add[at(d1)][at(d2)]:
                return False
        return True


def theorem_1_random(p: int, e: int, trials: int) -> None:
    F = Field(p, e)
    E = Example(F)
    rng = random.Random(100 * p + e)
    q = F.q
    point = lambda: tuple(rng.randrange(q) for _ in range(E.n))  # noqa: E731
    triple = lambda: tuple(rng.randrange(q) for _ in range(3))  # noqa: E731

    good_1 = True
    for _ in range(trials):
        X = point()
        x, a, b = E.split(X)
        z = tuple(F.root(c) for c in x)
        inside = F.add[E.L(z, a, b)][F.neg[E.H(z, z)]]
        good_1 &= E.P(X) == F.power(inside, p)
        good_1 &= E.H(z, z) == F.neg[F.times(F.power(z[0], p - 1), F.power(z[1], p - 1), z[2])]
    report(f"(1) and H(z; z) = -M over the field with {q} elements, {trials} random points", good_1)

    good_2 = True
    for _ in range(trials):
        v, w, m = triple(), triple(), rng.randrange(q)
        z = F.vector_sum(v, w, m)
        good_2 &= F.add[E.H(z, v)][F.mul[F.power(m, p)][E.H(z, w)]] == E.H(z, z)
    report(f"(2) over the field with {q} elements, {trials} random v, w, m", good_2)

    k_values = [k for k in range(q) if k not in (0, 1)]
    good_3 = good_4 = True
    bad_no_d = bad_d = bad_s = 0
    for _ in range(trials):
        X, Y, c, k = point(), point(), rng.randrange(q), rng.choice(k_values)
        target = E.P(F.vector_sum(X, Y, c))
        good_3 &= E.P(F.vector_sum(E.phi_k(k, X), E.phi_k(k, Y), c)) == F.mul[F.power(k, p)][target]
        good_4 &= E.P(F.vector_sum(E.phi(k, X), E.phi(k, Y), c)) == target
        bad_no_d += E.P(F.vector_sum(E.phi_k(k, X), E.phi_k(k, Y), c)) != target
        wrong_d = lambda Z: (lambda x, a, b: (x[0], x[1], F.mul[F.inv[k]][x[2]]) + a + tuple(F.mul[F.inv[k]][t] for t in b))(*E.split(E.phi_k(k, Z)))  # noqa: E731
        bad_d += E.P(F.vector_sum(wrong_d(X), wrong_d(Y), c)) != target
        swapped = lambda Z: Z[:3] + tuple(F.add[F.mul[k][t]][F.mul[F.add[1][F.neg[k]]][u]] for t, u in zip(Z[3:], sum(E.s(tuple(Z[:3])), ())))  # noqa: E731
        bad_s += E.P(F.vector_sum(E.D(k, swapped(X)), E.D(k, swapped(Y)), c)) != target
    report(f"section 3 over {q} elements: P(phi_k(X) + c phi_k(Y)) = k^p P(X + cY), {trials} random X, Y, c, k", good_3)
    report(f"section 3 over {q} elements: phi = D phi_k preserves P, the same X, Y, c, k", good_4)
    report(f"  wrong variant over {q} elements: phi_k without D fails ({bad_no_d} of {trials})", bad_no_d > 0)
    if p > 2 or e > 1:
        report(f"  wrong variant over {q} elements: s(x) in place of s(x^(1/p)) fails ({bad_s} of {trials})", bad_s > 0)
    if e > 1:
        report(f"  wrong variant over {q} elements: D with k^(-1) on x_3 in place of k^(-p) fails ({bad_d} of {trials})", bad_d > 0)

    k = k_values[0]
    not_additive = False
    for _ in range(200):
        X, Y = point(), point()
        not_additive |= E.phi(k, F.vector_sum(X, Y)) != F.vector_sum(E.phi(k, X), E.phi(k, Y))
    report(f"section 3 over {q} elements: phi is not additive, and P is additive in each a_j^p and b_j^p", not_additive and E.gradient_support())


def theorem_1_four_elements() -> None:
    """All points: 4096 points, vectors as numbers with two bits for a coordinate, so that adding is the exclusive or."""
    F = Field(2, 2)
    E = Example(F)
    n, q = 6, 4
    points = list(product(range(q), repeat=n))
    code = {X: sum(c << (2 * i) for i, c in enumerate(X)) for X in points}
    value = [0] * len(points)
    for X in points:
        value[code[X]] = E.P(X)
    multiple = [[0] * len(points) for _ in range(q)]
    for X in points:
        for c in range(q):
            multiple[c][code[X]] = code[tuple(F.mul[c][t] for t in X)]

    def determinant(X: tuple[int, ...]) -> int:
        x1, x2, x3, a1, b0, b1 = X
        m = [[x1, a1, b1], [a1, x2, b0], [b1, b0, x3]]
        terms = [F.times(m[0][s0], m[1][s1], m[2][s2]) for s0, s1, s2 in ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0))]
        return F.total(terms)  # the signs are +1 in characteristic 2

    report("p = 2: P is the determinant of the symmetric matrix of section 2, at all 4096 points over the field with 4 elements", all(value[code[X]] == determinant(X) for X in points))

    everything = range(len(points))
    for k in (2, 3):
        table = [0] * len(points)
        for X in points:
            table[code[X]] = code[E.phi(k, X)]
        good = True
        for y in everything:
            for c in range(q):
                left = list(map(value.__getitem__, map(multiple[c][y].__xor__, everything)))
                right = list(map(value.__getitem__, map(multiple[c][table[y]].__xor__, table)))
                if left != right:
                    good = False
                    break
            if not good:
                break
        not_additive = any(table[x ^ y] != table[x] ^ table[y] for x in range(64) for y in everything)
        report(f"Theorem 1, 4 elements, k = {k}: phi preserves P for all 4096 x, all 4096 y and all c, and is not additive", good and not_additive)
        if k == 2:
            THE_TABLE.extend(table)
    in_radical = [u for u in everything if all(value[a ^ multiple[c][u]] == value[a] for c in range(1, q) for a in everything)]
    report("section 4, 4 elements: rad P = 0, by all u, a and c", in_radical == [0])

    gradients = set()
    for X in points:
        x1, x2, x3, a1, b0, b1 = X
        # formal partial derivatives of x1 x2 x3 + x3 a1^2 + x1 b0^2 + x2 b1^2 in characteristic 2
        gradients.add((F.add[F.mul[x2][x3]][F.mul[b0][b0]], F.add[F.mul[x1][x3]][F.mul[b1][b1]], F.add[F.mul[x1][x2]][F.mul[a1][a1]], 0, 0, 0))
    report("section 4, 4 elements: the gradients at all points have rank 3", rank(F, list(gradients)) == 3)


THE_TABLE: list[int] = []


def main() -> int:
    theorem_2_two_elements()
    for p, e in ((3, 1), (2, 2), (5, 1), (7, 1), (2, 3), (3, 2)):
        theorem_2(p, e)
    for p, e, trials in ((2, 2, 3000), (2, 3, 3000), (3, 2, 2000), (3, 3, 600), (5, 2, 400)):
        theorem_1_random(p, e, trials)
    theorem_1_four_elements()
    print(f"checks: {CHECKS}, failures: {FAILURES}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
