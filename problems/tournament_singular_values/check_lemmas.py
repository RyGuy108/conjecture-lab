"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/tournament_singular_values/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed. Arithmetic is exact, except in `section_values`.
"""

from __future__ import annotations

import random
import sys
from collections.abc import Iterator
from fractions import Fraction
from itertools import combinations, permutations
from math import cos, pi, sin, sqrt, tan

Matrix = list[list[int]]
Pair = tuple[int, int]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def tournament(n: int, back: set[Pair]) -> Matrix:
    """M_F of section 2, with the vertices 0, ..., n - 1."""
    m = [[0] * n for _ in range(n)]
    for i, j in combinations(range(n), 2):
        if (i, j) in back:
            m[j][i] = 1
        else:
            m[i][j] = 1
    return m


def irreducible(m: Matrix) -> bool:
    for table in (m, [list(c) for c in zip(*m, strict=True)]):
        reached, new = {0}, [0]
        while new:
            row = table[new.pop()]
            fresh = [j for j, x in enumerate(row) if x and j not in reached]
            reached.update(fresh)
            new += fresh
        if len(reached) < len(m):
            return False
    return True


def turned(m: Matrix, i: int, j: int) -> Matrix:
    out = [row[:] for row in m]
    out[i][j], out[j][i] = m[j][i], m[i][j]
    return out


def chains(n: int) -> Iterator[tuple[int, ...]]:
    for size in range(n - 1):
        for middle in combinations(range(1, n - 1), size):
            yield (0, *middle, n - 1)


def pairs(chain: tuple[int, ...]) -> set[Pair]:
    return set(zip(chain, chain[1:], strict=False))


def neighbours(chain: tuple[int, ...], r: int) -> tuple[list[int], list[int]]:
    """The sets A and B of section 3 for the member number r of the chain."""
    p, k, q = chain[r - 1 : r + 2]
    a = [*chain[max(r - 2, 0) : r - 1], *range(p + 1, k)]
    b = [*range(k + 1, q), *chain[r + 2 : r + 3]]
    return a, b


def section_chains(change: str = "") -> None:
    """Section 2, first part; (3.2); and the list in section 4."""
    for n in range(3, 9):
        s_n = tournament(n, {(0, n - 1)})
        for chain in chains(n):
            m = tournament(n, pairs(chain))
            need(irreducible(m), "section 2, chains are irreducible")
            empty = True
            for r in range(1, len(chain) - 1):
                a, b = neighbours(chain, r)
                if change == "touching arcs":
                    a = [*a, chain[r - 1]]
                empty = empty and not (a and b)
                for i in a:
                    for j in b:
                        need(m[i][j] == 1, "(3.2), i -> j")
                        need(irreducible(turned(m, i, j)), "(3.2), still irreducible after turning an arc")
            if n < 4:
                continue
            special = {(0, n - 1), (0, 1, n - 1), (0, n - 2, n - 1), (0, 1, n - 2, n - 1)}
            if change == "three chains":
                special.discard((0, 1, n - 2, n - 1))
            need(empty == (chain in special), "section 4, the list of chains")
            if chain in special:
                order = list(range(n))
                if 1 in chain:
                    order[0], order[1] = 1, 0
                if n - 2 in chain:
                    order[n - 2], order[n - 1] = n - 1, n - 2
                need([[m[i][j] for j in order] for i in order] == s_n, "section 4, copies of S_n")


def bracket(v: list[Pair], i: int, j: int) -> int:
    return v[i][0] * v[j][1] - v[i][1] * v[j][0]


def section_reduction(change: str = "") -> None:
    """(2.1) with random vectors (y_i, x_i) in order of their angles, some of them parallel."""
    rng = random.Random(5)
    for _ in range(4000):
        n = rng.randint(3, 9)
        v = [(rng.randint(0, 6), rng.randint(0, 6)) for _ in range(n)]
        v = [w if w != (0, 0) else (1, 1) for w in v]
        v.sort(key=lambda w: Fraction(w[1], w[0] + w[1]))
        need(all(bracket(v, i, j) >= 0 for i, j in combinations(range(n), 2)), "section 2, order of the angles")
        back = {p for p in combinations(range(n), 2) if rng.random() < 0.5}
        if not irreducible(tournament(n, back)):
            continue

        def covers(f: set[Pair], n: int = n) -> bool:
            return all(any(a <= k < b for a, b in f) for k in range(n - 1))

        need(covers(back), "section 2, the back arcs cover all gaps")
        small = set(back)
        for p in sorted(back, key=lambda _: rng.random()):
            if covers(small - {p}):
                small.discard(p)
        cost = sum(bracket(v, i, j) for i, j in back)
        now = sorted(small)
        while True:
            need(all(x[0] < y[0] and x[1] < y[1] and y[0] <= x[1] for x, y in zip(now, now[1:], strict=False)), "(2.1), order of the pairs")
            need(all(x[1] < z[0] for x, z in zip(now, now[2:], strict=False)), "(2.1), no pair can be left out")
            at = next((r for r in range(len(now) - 1) if now[r + 1][0] < now[r][1]), None)
            if at is None:
                break
            (a1, b1), (a2, b2) = now[at : at + 2]
            old = bracket(v, a1, b1) + bracket(v, a2, b2)
            options = [[(a1, a2), (a2, b2)], [(a1, b1), (b1, b2)]]
            if change == "always the first":
                options.pop()
            best = min(options, key=lambda new: sum(bracket(v, i, j) for i, j in new))
            need(sum(bracket(v, i, j) for i, j in best) <= old, "(2.1), one of the two replacements does not raise the cost")
            now[at : at + 2] = best
        chain = (now[0][0], *(b for _, b in now))
        need(chain[0] == 0 and chain[-1] == n - 1 and pairs(chain) == set(now), "(2.1), the result is a chain")
        need(sum(bracket(v, i, j) for i, j in now) <= cost, "(2.1), cost")


def solve(a: list[list[Fraction]], b: list[Fraction]) -> tuple[Fraction, list[Fraction]]:
    """The determinant of a, and the solution of a z = b, for a with non-zero leading minors."""
    n, m, det = len(a), [[*row, x] for row, x in zip(a, b, strict=True)], Fraction(1)
    for i in range(n):
        need(m[i][i] != 0, "a leading minor is 0")
        det *= m[i][i]
        m[i] = [x / m[i][i] for x in m[i]]
        for j in range(n):
            if j != i:
                m[j] = [x - m[j][i] * y for x, y in zip(m[j], m[i], strict=True)]
    return det, [row[-1] for row in m]


def section_triangle(change: str = "") -> None:
    """The proof of (3.1): the difference of the two maxima, for any x, y and any s > 1, by solving for the critical point."""
    rng = random.Random(3)
    for _ in range(300):
        n = rng.randint(4, 9)
        chain = rng.choice([c for c in chains(n) if len(c) > 2])
        r = rng.randint(1, len(chain) - 2)
        x, y = ([Fraction(rng.randint(0, 9)) for _ in range(n)] for _ in range(2))
        s = 1 + Fraction(rng.randint(1, 30), 7)
        three = chain[r - 1 : r + 2]
        rest = [i for i in range(n) if i not in three]

        def maximum(c: tuple[int, ...], n: int = n, x: list[Fraction] = x, y: list[Fraction] = y, s: Fraction = s, three: tuple[int, ...] = three, rest: list[int] = rest) -> Fraction:
            m = tournament(n, pairs(c))
            fixed = 2 * sum(y[i] * m[i][j] * x[j] for i in rest for j in rest) - s * sum(x[i] ** 2 + y[i] ** 2 for i in rest)
            linear = [sum(m[u][j] * x[j] for j in rest) for u in three] + [sum(y[i] * m[i][u] for i in rest) for u in three]
            zero = Fraction(0)
            a = [[s if i == j else zero for j in range(6)] for i in range(6)]
            for i in range(3):
                for j in range(3):
                    a[i][3 + j] = a[3 + j][i] = -Fraction(m[three[i]][three[j]])
            det, z = solve(a, linear)
            need(det > 0, "s I - H is positive definite")
            return fixed + sum(p * q for p, q in zip(linear, z, strict=True))

        a, b = neighbours(chain, r)
        if change == "without the neighbours":
            a, b = [i for i in a if i not in chain], [j for j in b if j not in chain]
        e = sum(y[i] * x[j] - x[i] * y[j] for i in a for j in b)
        without = tuple(i for i in chain if i != chain[r])
        need(maximum(without) - maximum(chain) == 2 * e / (s * s - 1), "(3.1), difference of the maxima")


def largest(m: Matrix) -> tuple[float, list[float], list[float]]:
    """The largest singular value with unit vectors x, y >= 0, by the power method on M^T M."""
    n = len(m)
    x = [1.0] * n
    for _ in range(4000):
        y = [sum(m[i][j] * x[j] for j in range(n)) for i in range(n)]
        x = [sum(m[i][j] * y[i] for i in range(n)) for j in range(n)]
        size = sqrt(sum(v * v for v in x))
        x = [v / size for v in x]
    y = [sum(m[i][j] * x[j] for j in range(n)) for i in range(n)]
    s = sqrt(sum(v * v for v in y))
    return s, x, [v / s for v in y]


def section_values(change: str = "") -> None:
    """Theorem 2, (1.2), and the vectors of S_n in section 4, with floating-point numbers."""
    for n in range(4, 16):
        s, x, y = largest(tournament(n, {(0, n - 1)}))
        need(x[0] < 1e-9 and y[-1] < 1e-9 and min(x[1:]) > 1e-6 and min(y[:-1]) > 1e-6, "section 4, zero coordinates")
        need(all(y[i] * x[j] - x[i] * y[j] > 1e-9 for i, j in combinations(range(n), 2)), "section 4, the angles increase")
        need(all(abs(y[j] - x[n - 1 - j]) < 1e-9 for j in range(n)), "Part B, symmetry")
        smaller = largest(tournament(n - 1, set()))[0]
        need(smaller < s - 1e-6, "(1.2)")
        need(abs(smaller - 1 / (2 * sin(pi / (4 * n - 6)))) < 1e-9, "largest singular value of the transitive tournament")
        c = 2 * n - (4 if change == "2n - 4" else 5)
        low, high = 0.0, pi / c
        for _ in range(100):
            t = (low + high) / 2
            if tan(pi / 4 - c * t / 4) > sin(t) / (cos(t) + 2 * sin(t / 2)):
                low = t
            else:
                high = t
        need(abs(s - 1 / (2 * sin(low / 2))) < 1e-9, "Theorem 2")


def determinant(a: Matrix) -> int:
    """By the method of Bareiss, with row exchanges."""
    m, n, sign, before = [row[:] for row in a], len(a), 1, 1
    for k in range(n - 1):
        at = next((i for i in range(k, n) if m[i][k]), None)
        if at is None:
            return 0
        if at != k:
            m[k], m[at], sign = m[at], m[k], -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                m[i][j] = (m[i][j] * m[k][k] - m[i][k] * m[k][j]) // before
        before = m[k][k]
    return sign * m[-1][-1]


def pfaffian(k: Matrix, index: tuple[int, ...]) -> int:
    if not index:
        return 1
    first, rest = index[0], index[1:]
    return sum((-1) ** r * k[first][j] * pfaffian(k, rest[:r] + rest[r + 1 :]) for r, j in enumerate(rest))


def section_determinants(change: str = "") -> None:
    """Sections 5 to 7: for random tournaments and the odd numbers a = 3, 5, 7, 9, 11, ... (so that y is a whole number)."""
    rng = random.Random(8)
    for n in range(2, 7):
        for case in range(8):
            chance = rng.choice((0.2, 0.5))
            back = {p for p in combinations(range(n), 2) if rng.random() < chance} if case else set()
            m = tournament(n, back)
            k = [[m[i][j] - m[j][i] for j in range(n)] for i in range(n)]
            bordered = [[*row, 1] for row in k] + [[-1] * n + [0]]
            even = [0] * (n + 1)
            odd = [0] * (n + 1)
            for size in range(n + 1):
                for chosen in combinations(range(n), size):
                    value = pfaffian(k, chosen) if size % 2 == 0 else pfaffian(bordered, (*chosen, n))
                    need(value % 2 == 1, "section 6, the Pfaffians are odd")
                    need(bool(back) or value == 1, "section 6, the Pfaffians of the transitive tournament")
                    (odd if size % 2 else even)[size] += value**2
            for i, j, h in permutations(range(n), 3):
                if m[i][j] and m[j][h] and m[h][i]:
                    need(k[i][j] - k[i][h] + k[j][h] == 3, "section 7, 3-cycles")
            # Both sides of (5.1), times a, have degree at most 2n + 1 in a and the same parity in each power: n + 2 values are enough.
            for a in range(3, 3 + 2 * (n + 2), 2):
                f = determinant([[k[i][j] + (a if i == j else 0) for j in range(n)] for i in range(n)])
                g = determinant([[bordered[i][j] + (a if i == j < n else 0) for j in range(n + 1)] for i in range(n + 1)])
                need(f == sum(c * a ** (n - size) for size, c in enumerate(even)), "section 6, expansion of f")
                need(g == sum(c * a ** (n - size) for size, c in enumerate(odd)), "section 6, expansion of g")
                y4 = a * a - 1
                left = determinant([[4 * sum(p * q for p, q in zip(m[i], m[j], strict=True)) + (y4 if i == j else 0) for j in range(n)] for i in range(n)])
                need(a * left == a * f * f - (1 if change == "one term" else 2) * f * g + a * g * g, "(5.1)")
                big, small = (a + 1) ** n, (a - 1) ** n
                f_u, g_u = (big + small) // 2, (big - small) // 2
                if change == "larger start":
                    f_u += 1
                need(f >= f_u and g >= g_u, "section 6, f and g are least for the transitive tournament")
                need(bool(back) or (f, g) == (f_u, g_u), "section 6, f and g of the transitive tournament")
                need(2 * (a * f_u - g_u) == (a - 1) * big + (a + 1) * small > 0, "section 7, first derivative")
                need(2 * (a * g_u - f_u) == (a * a - 1) * ((a + 1) ** (n - 1) - (a - 1) ** (n - 1)) > 0, "section 7, second derivative")


SECTIONS = {
    "chains": (section_chains, ["touching arcs", "three chains"]),
    "reduction to chains": (section_reduction, ["always the first"]),
    "turning a 3-cycle": (section_triangle, ["without the neighbours"]),
    "values": (section_values, ["2n - 4"]),
    "determinants": (section_determinants, ["one term", "larger start"]),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {error}")
                else:
                    print(f"FAIL: the wrong variant {change!r} of {name} was not noticed")
                    return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"FAIL {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
