"""Test the numbered statements of PROOF.md on small cases, computed from the definitions. Not a proof.

    uv run python problems/kneser_damage_number/check_lemmas.py          # under a minute

Every object (the game, the matrices, the components, the kernel) is built here from its definition in PROOF.md, and the
formulas of the proof, most of them as coded in certificate.py, are compared with it. All arithmetic is exact: integers,
Fractions, and int64 matrices with entries far below 2^63. A failed statement is printed and the exit code is 1.
"""

from __future__ import annotations

import random
import sys
from collections import Counter
from fractions import Fraction as Fr
from functools import cache
from itertools import combinations, permutations
from math import comb, factorial
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import certificate as cert

tests: Counter = Counter()
failures: Counter = Counter()


def test(ok: bool, name: str, *where: object) -> None:
    tests[name] += 1
    if not ok:
        failures[name] += 1
        if failures[name] < 4:
            print("FAIL", name, *where)


def binom(a: int, b: int) -> int:
    return comb(a, b) if 0 <= b <= a else 0


def falling(x: int, j: int) -> int:
    out = 1
    for step in range(j):
        out *= x - step
    return out


@cache
def sets(n: int, k: int) -> list[frozenset[int]]:
    return [frozenset(s) for s in combinations(range(n), k)]


# ---------------------------------------------------------------- sections 1 to 3: the game


def damage_number(n: int, k: int) -> int:
    """dmg(KG(n, k)) from the rules of the game; the damaged set is taken up to permutations of the points."""
    vertices = sets(n, k)
    index = {v: j for j, v in enumerate(vertices)}
    size = len(vertices)
    near = [[j for j, w in enumerate(vertices) if w == v or not w & v] for v in vertices]
    moves = [[index[frozenset(p[x] for x in v)] for v in vertices] for p in permutations(range(n))]
    memo: dict[frozenset[int], list[list[int]]] = {}
    names: dict[frozenset[int], tuple[frozenset[int], list[int]]] = {}

    def canonical(damaged: frozenset[int]) -> tuple[frozenset[int], list[int]]:
        if damaged not in names:
            best = min((sorted(p[v] for v in damaged), j) for j, p in enumerate(moves))
            names[damaged] = frozenset(best[0]), moves[best[1]]
        return names[damaged]

    def value(damaged: frozenset[int]) -> list[list[int]]:
        """value[c][r]: damage at the end if the cop is at c, the robber at r in `damaged`, and the robber is to move."""
        if damaged in memo:
            return memo[damaged]
        grown = {}
        for x in {x for r in damaged for x in near[r]} - damaged:
            name, p = canonical(damaged | {x})
            grown[x] = (value(name), p)
        now = [[len(damaged)] * size for _ in range(size)]
        changed = True
        while changed:
            changed = False
            for c in range(size):
                for r in damaged:
                    if r == c:
                        continue
                    best = len(damaged)
                    for x in near[r]:
                        if x in near[c]:
                            continue  # the cop catches the robber at once
                        if x in damaged:
                            reply = min(now[y][x] for y in near[c])
                        else:
                            table, p = grown[x]
                            reply = min(table[p[y]][p[x]] for y in near[c])
                        best = max(best, reply)
                    if best > now[c][r]:
                        now[c][r], changed = best, True
        memo[damaged] = now
        return now

    best = 0
    for r in range(size):
        if r not in near[0]:  # the cop starts at 0 (all vertices are alike); a robber who starts next to the cop is caught
            name, p = canonical(frozenset([r]))
            best = max(best, min(value(name)[p[c]][p[r]] for c in near[0]))
    return best


def check_strategy(n: int, k: int) -> None:
    """Lemma 1: every state, every robber move, every choice of X_1."""
    for cop in sets(n, k)[:1]:
        for robber in sets(n, k):
            if robber == cop or not robber & cop:
                continue
            x, y = robber - cop, cop - robber
            for new in sets(n, k):
                if new & robber or not new & cop:
                    continue
                y1 = new & cop
                for chosen in combinations(sorted(x), len(y1)):
                    answer = (new - y1) | set(chosen)
                    ok = len(answer) == k and not answer & cop and answer != new and bool(answer & new)
                    ok = ok and y1 <= y and new - answer == y1 and answer - new == set(chosen)
                    test(ok, "Lemma 1: the cop's answer", n, k, robber, new)


def check_reduction(n: int, k: int) -> None:
    """Lemma 2: what the robber can reach safely contains a star, or C is disjoint from R and n >= 3k."""
    robber = sets(n, k)[0]
    for cop in sets(n, k)[1:]:
        safe = {f for f in sets(n, k) if not f & robber and f != cop and f & cop}
        stars = [y for y in range(n) if y not in robber and all(f in safe for f in sets(n, k) if y in f and not f & robber)]
        if cop & robber:
            ok = set(cop - robber) <= set(stars)
        elif n < 3 * k:
            ok = set(range(n)) - robber - cop <= set(stars) and len(robber | cop) < n
        else:
            ok = all(
                sum(y in f for f in safe) >= binom(n - k - 1, k - 1) - 1 for y in cop
            )
        test(ok, "Lemma 2: the safe moves", n, k, cop)


# ---------------------------------------------------------------- sections 4 and 5: the matrix S


def weights(m: int, k: int) -> list[Fr]:
    """pi_e of (4.3)."""

    def one(t: int, a: Fr) -> list[Fr]:
        out = []
        for e in range(min(t, k) + 1):
            rising = Fr(1)
            for step in range(e):
                rising *= a + step
            out.append(Fr(comb(t, e) * factorial(m + e), factorial(k - e) * factorial(e)) / rising)
        total = sum(out)
        return [x / total for x in out] + [Fr(0)] * (k + 1 - len(out))

    d = m - k
    if d % 2 == 0:
        return one(d // 2, Fr(d, 2) + 1)
    w = Fr(d - 1, 2 * d)
    low, high = one((d - 1) // 2, Fr(d + 3, 2)), one((d + 1) // 2, Fr(d + 1, 2))
    return [(1 - w) * x + w * y for x, y in zip(low, high, strict=True)]


def kernel(m: int, k: int) -> list[Fr]:
    """M(0), ..., M(k-1) of (4.2)."""
    pi = weights(m, k)
    return [sum(pi[e] * Fr(binom(j, k - e), comb(k, e) * comb(m + e, e)) for e in range(k + 1)) for j in range(k)]


def check_kernel(m: int, k: int) -> None:
    """Lemma 4 and the two formulas (4.5)."""
    pi, d = weights(m, k), m - k
    test(min(pi) >= 0 and sum(pi) == 1, "Lemma 4: weights", m, k)
    for i in range(k + 1):
        theta = sum(p * Fr(falling(k - e, i) * falling(m, i), falling(k, i) * falling(m + e, i)) for e, p in enumerate(pi))
        test(theta == Fr(falling(k, i), falling(m, i)) * cert.lift(d % 2, Fr(m), Fr(k), Fr(i)), "Lemma 4: theta_i", m, k, i)
    values = kernel(m, k)
    big_d = sum(v * binom(k - 2, j - 1) * binom(m - 1, k - j) for j, v in enumerate(values))
    big_e = sum(v * binom(k, j) * binom(m - 2, k - j - 1) for j, v in enumerate(values))
    test(cert.scale(d % 2, Fr(m), Fr(k)) == (big_d, big_e / big_d), "(4.5): D and X", m, k)


class Matrices:
    """E, N_0, B_3 and P_j as integer matrices on the pairs (R, y), y not in R, from their definitions."""

    def __init__(self, n: int, k: int) -> None:
        self.n, self.k = n, k
        self.pairs = [(r, y) for r in sets(n, k) for y in range(n) if y not in r]
        inside = np.array([[x in r for x in range(n)] for r, _ in self.pairs], dtype=np.int64)
        point = np.array([[x == y for x in range(n)] for _, y in self.pairs], dtype=np.int64)
        meet = inside @ inside.T
        y_in_f = point @ inside.T
        z_in_r = inside @ point.T
        same_point = point @ point.T
        disjoint = (meet == 0).astype(np.int64)
        self.e = disjoint * (y_in_f + z_in_r)
        self.n0 = disjoint * (1 - y_in_f) * (1 - z_in_r) * (1 - same_point)
        self.b3 = (meet == k).astype(np.int64) * (1 - same_point)
        both = y_in_f * (1 - z_in_r)
        self.p = [(meet == j).astype(np.int64) * both for j in range(k)]  # z is never in F
        self.inside, self.point = inside, point

    def terms(self, v: np.ndarray) -> list[np.ndarray]:
        return [self.e @ v, self.n0 @ v, self.b3 @ v] + [p @ v + p.T @ v for p in self.p]


def s_coefficients(m: int, k: int, values: list[Fr]) -> tuple[list[Fr], Fr]:
    """Coefficients of I, E, N_0, B_3, P_j + P_j^t in S / c, and X: the definition (4.1) of S without J."""
    n, d = m + k, m - k
    big_d = sum(v * binom(k - 2, j - 1) * binom(m - 1, k - j) for j, v in enumerate(values))
    x = sum(v * binom(k, j) * binom(m - 2, k - j - 1) for j, v in enumerate(values)) / big_d
    b = comb(m - 2, k - 1)
    mu, p, q = (2 - x) / b, Fr(d, (m - 1) * b), 2 * (k - 1) * (2 - x) / d
    assert n == m + k
    return [-2 + 2 * mu * comb(m - 1, k - 1), -mu, -p, q] + [-v / big_d for v in values], x


def combination(coefficients: list[Fr], vectors: list[np.ndarray]) -> tuple[np.ndarray, int]:
    """The exact linear combination as an integer vector and its denominator."""
    common = 1
    for c in coefficients:
        common = common * c.denominator // np.gcd(common, c.denominator)
    common = int(common)
    total = sum(int(c * common) * v.astype(object) for c, v in zip(coefficients, vectors, strict=True))
    return total, common


def equal(left: tuple[np.ndarray, int], parts: list[tuple[Fr, np.ndarray]]) -> bool:
    right = combination([c for c, _ in parts], [v for _, v in parts])
    return bool(np.all(left[0] * right[1] == right[0] * left[1]))


def check_matrix(n: int, k: int, simple: bool = False) -> None:
    """Sections 5 and 6 (or 7, for the one-term kernel): S on test vectors of every component."""
    m, d = n - k, n - 2 * k
    mats = Matrices(n, k)
    values = [Fr(0)] * (k - 1) + [Fr(1)] if simple else kernel(m, k)
    coefficients, x = s_coefficients(m, k, values)
    name = "Section 7: one-term kernel" if simple else "Sections 5, 6"
    where = (n, k)
    size = len(mats.pairs)
    dimension = lambda i: binom(n, i) - binom(n, i - 1)

    def apply(v: np.ndarray) -> tuple[np.ndarray, int]:
        return combination(coefficients, [v] + mats.terms(v))

    ones = np.ones(size, dtype=np.int64)
    image = apply(ones)
    test(equal(image, [(-Fr(size, comb(n - 2, k - 1)), ones)]), name + ": constants", *where)

    total = 1
    for i in range(1, k + 2):
        # u = (x_0 - x_1)(x_2 - x_3) ..., and its derivatives
        factors = [mats.inside[:, 2 * a] - mats.inside[:, 2 * a + 1] for a in range(i)]
        phi1 = np.prod(factors, axis=0)
        phi2 = np.zeros(size, dtype=np.int64)
        for a in range(i):
            others = np.prod(factors[:a] + factors[a + 1 :] + [ones], axis=0)
            phi2 += (mats.point[:, 2 * a] - mats.point[:, 2 * a + 1]) * others
        if i == k + 1:
            test(not phi1.any(), name + ": phi_1 = 0 for i = k+1", *where)
            number = 2 - 2 * x - (-1) ** i * Fr(d * i, (m - 1) * comb(m - 2, k - 1))
            lost = sum((-1) ** (k - 1 - j) * comb(k - 1, j) * v for j, v in enumerate(values))
            big_d = sum(v * binom(k - 2, j - 1) * binom(m - 1, k - j) for j, v in enumerate(values))
            number += 2 * k * lost / big_d
            if not simple:
                test(lost == weights(m, k)[1] / (k * (m + 1)), name + ": (5.11)", *where)
            test(equal(apply(phi2), [(number, phi2)]) and number > 0, name + ": A_(k+1)", *where)
            total += dimension(i)
            continue
        psi = m * phi2 + i * phi1  # m times the psi of the text
        norm1, norm2 = int(phi1 @ phi1), int(psi @ psi)
        r2 = cert.rho2(Fr(m), Fr(k), Fr(i))
        test(int(phi1 @ psi) == 0 and Fr(norm2, norm1 * m * m) == r2, name + ": (5.3)", *where, i)
        if simple:
            top, bottom = apply(phi1), apply(psi)
            s11 = Fr(int(phi1 @ top[0]), top[1] * norm1)
            s12 = Fr(int(psi @ top[0]), top[1] * norm2) * m
            s22 = Fr(int(psi @ bottom[0]), bottom[1] * norm2)
        else:
            beta = Fr(falling(k - 1, i - 1), falling(m - 2, i - 1))
            bar = cert.beta_bar(Fr(m), Fr(k), Fr(i))
            test(beta <= bar and (d < 3 or beta <= cert.beta_bar_odd(Fr(m), Fr(k), Fr(i))), "(6.3), (6.4)", *where, i)
            s11, s12, s22 = cert.block(d % 2, (-1) ** i, beta, Fr(m), Fr(k), Fr(i))
        test(equal(apply(phi1), [(s11, phi1), (s12 / m, psi)]), name + ": S phi_1", *where, i)
        test(equal(apply(psi), [(s12 * r2 * m, phi1), (s22, psi)]), name + ": S psi", *where, i)
        test(s11 >= 0 and s22 >= 0 and s11 * s22 >= r2 * s12 * s12, name + ": A_i is >= 0", *where, i)
        total += 2 * dimension(i)

        # chi = the determinant in the points a, b, c times i - 1 differences
        a, b, c = 0, 1, 2
        rest = [mats.inside[:, 3 + 2 * t] - mats.inside[:, 4 + 2 * t] for t in range(i - 1)] + [ones]
        turn = [(a, b, c), (b, c, a), (c, a, b)]
        chi = sum((mats.inside[:, u] - mats.inside[:, v]) * mats.point[:, w] for u, v, w in turn) * np.prod(rest, axis=0)
        if simple:
            number = 2 * Fr(m - k - 2, m - 1)
        else:
            first, lost = cert.pair_value(d % 2, beta, Fr(m), Fr(k), Fr(i))
            number = first - lost
        test(bool(chi.any()) and equal(apply(chi), [(number, chi)]) and number >= 0, name + ": B_i", *where, i)
        # the dimension of the S_n-module (n-i-1, i, 1), by the hook length formula
        hooks = factorial(n - i - 1) * factorial(i) * (n - i + 1) * (i + 1)
        total += factorial(n) * (n - 2 * i) * i // hooks
    test(total == size, name + ": the components fill the space", *where, total, size)

    if not simple:
        # the family of all sets with exactly one of the points 0, 1 gives a null vector of S (it has 2c members)
        u = np.array([(0 in r and y == 1) or (1 in r and y == 0) for r, y in mats.pairs], dtype=np.int64)
        image, common = apply(u)
        members = int(u.sum())
        value = Fr(int(u @ image), common) + Fr(members * members, comb(n - 2, k - 1))
        test(members == 2 * comb(n - 2, k - 1) and value == 0, "Section 4: u S u = 0 for the extremal family", *where)


# ---------------------------------------------------------------- section 7 and 8


def closure(n: int, k: int, rng: random.Random) -> tuple[set[frozenset[int]], dict]:
    """A closed family (Lemma 2) grown from random choices of cop positions, with its labels as weights u(R, y)."""
    vertices = sets(n, k)
    family, todo, u = {vertices[0]}, [vertices[0]], {}
    limit = rng.choice([2, 4, 8])
    while todo:
        robber = todo.pop()
        choices = [c for c in rng.sample(vertices, min(limit * 4, len(vertices))) if c != robber] or [vertices[-1]]
        if n >= 3 * k and rng.randrange(3) == 0:
            choices = [c for c in vertices if not c & robber]
        safe = lambda c: {f for f in vertices if not f & robber and f != c and f & c}  # noqa: B023
        cop = min(choices, key=lambda c: len(safe(c) - family))
        if cop == robber:
            continue
        for f in safe(cop) - family:
            family.add(f)
            todo.append(f)
        if cop & robber:
            u[robber, min(cop - robber)] = Fr(1)
        elif n < 3 * k:
            u[robber, min(set(range(n)) - robber - cop)] = Fr(1)
        else:
            for y in cop:
                u[robber, y] = Fr(1, k)
    return family, u


def check_inequality(n: int, k: int, rng: random.Random) -> None:
    """Lemma 3 and (7.1) on random closed families: the size, and the bound u'(E - 2sI)u >= ... used there."""
    s = comb(n - k - 1, k - 1)
    for _ in range(6):
        family, u = closure(n, k, rng)
        far = {r for (r, _), v in u.items() if v != 1}
        test({r for r, _ in u} == family and len(family) >= 2 * comb(n - 2, k - 1), "Theorem A on closed families", n, k)
        lhs = Fr(0)
        for (r, y), v in u.items():
            for (f, z), w in u.items():
                if not r & f:
                    lhs += v * w * ((y in f) + (z in r))
        test(lhs >= 2 * s * len(family) - 2 * len(far), "(4.6), (7.1): edges", n, k)


def check_far_condition() -> None:
    """(7.2) for n >= 3k: general kernel for k >= 3, one-term kernel for k = 2 and n >= 9."""
    for k in range(2, 13):
        for m in range(max(2 * k, 7 if k == 2 else 0), 5 * k + 12):
            x = Fr(2, m - 1) if k == 2 else cert.scale((m - k) % 2, Fr(m), Fr(k))[1]
            ok = (1 - Fr(1, k)) * (2 - 2 * x) >= 2 * (2 - x) / comb(m - 2, k - 1)
            test(ok, "(7.2)", m, k)


def main() -> int:
    rng = random.Random(1)
    test(damage_number(5, 2) == 5, "the game on KG(5,2): 5")
    test(damage_number(6, 2) == 8, "the game on KG(6,2): 8")
    for n, k in [(5, 2), (6, 2), (7, 2), (7, 3), (8, 3), (9, 3), (9, 4), (10, 4)]:
        check_strategy(n, k)
    for n, k in [(5, 2), (6, 2), (7, 2), (8, 2), (7, 3), (8, 3), (9, 3), (10, 3), (9, 4), (10, 4), (12, 4)]:
        check_reduction(n, k)
    for k in range(2, 16):
        for d in range(2, 24):
            check_kernel(k + d, k)
    for n, k in [(6, 2), (7, 2), (8, 2), (9, 2), (12, 2), (8, 3), (9, 3), (10, 3), (11, 3), (10, 4), (11, 4)]:
        check_matrix(n, k)
    for n in (6, 7, 8, 9, 10, 13):
        check_matrix(n, 2, simple=True)
    for n, k in [(6, 2), (8, 2), (10, 2), (8, 3), (9, 3), (10, 3)]:
        check_inequality(n, k, rng)
    check_far_condition()
    for name, count in tests.items():
        print("pass" if not failures[name] else "FAIL", f"{name}: {count} tests")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
