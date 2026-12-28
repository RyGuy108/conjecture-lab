"""Reviewer's own check of problems/m_matrix_product_minors/PROOF.md (account D).

Run from the repo root:
    uv run python docs/review-d/m_matrix_product_minors_fable_own.py

Nothing is imported from the problem folder. All arithmetic is exact (fractions).
An M-matrix is a real matrix with entries <= 0 off the diagonal and an inverse >= 0.

1. Theorem 2: the matrices A and B of section 3 for n = 4, ..., 14, built from the printed
   formulas: both are M-matrices (the inverse is computed), the entries of M = A[L] B[L] are the
   printed ones, exactly n principal minors of order 2 of AB are positive, they are the pairs
   (0, j) and (1, 2), and the other n(n-3)/2 are negative.
2. Theorem 1, (1), (2), (3), Lemma 1 and Lemma 2 on random M-matrices of the orders 2 to 6 with
   whole entries, many of them sparse, and on the example of section 3 with entries changed at
   random (orders 4 to 7): the graph G is connected, is not a tree for n >= 3, and
   all vertices of degree 1 have the same neighbour.
3. The two inequalities of the paragraph on vertices of degree 1, in every case where some
   vertex of G has degree 1.
4. Wrong variants, which must be noticed: K = 1 in place of 2n^3; the diagonal 1 in place of
   1/4 in B; a matrix that is not an M-matrix as a factor.
"""

from __future__ import annotations

import random
import sys
from fractions import Fraction
from itertools import combinations

failures = 0
checks = 0


def report(name: str, good: bool) -> None:
    global failures, checks
    checks += 1
    if not good:
        failures += 1
    print(("ok   " if good else "FAIL ") + name)


def mul(a, b):
    return [[sum(a[i][m] * b[m][j] for m in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def inverse(a):
    """Exact inverse by elimination, or None if the matrix is singular."""
    n = len(a)
    w = [[Fraction(x) for x in row] + [Fraction(int(i == j)) for j in range(n)] for i, row in enumerate(a)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if w[r][col] != 0), None)
        if pivot is None:
            return None
        w[col], w[pivot] = w[pivot], w[col]
        w[col] = [x / w[col][col] for x in w[col]]
        for r in range(n):
            if r != col and w[r][col] != 0:
                w[r] = [x - w[r][col] * y for x, y in zip(w[r], w[col])]
    return [row[n:] for row in w]


def is_m_matrix(a) -> bool:
    n = len(a)
    if any(a[i][j] > 0 for i in range(n) for j in range(n) if i != j):
        return False
    inv = inverse(a)
    return inv is not None and all(x >= 0 for row in inv for x in row)


def minor2(c, i, j):
    return c[i][i] * c[j][j] - c[i][j] * c[j][i]


def example(n: int, big=None, quarter=Fraction(1, 4)):
    """A and B of section 3. Rows 0, 1, 2 and 3 + k for k = 0, ..., s - 1."""
    s, t = n - 3, n * n
    K = 2 * n**3 if big is None else big
    a = [[Fraction(int(i == j)) for j in range(n)] for i in range(n)]
    b = [[Fraction(0)] * n for _ in range(n)]
    for i in range(n):
        b[i][i] = Fraction(1) if i < 3 else quarter
    for i in range(1, n):
        a[i][0] -= K
        b[0][i] -= K
    a[1][2] -= t
    b[1][2] -= t
    for k in range(s):
        a[3 + k][1] -= 1
        a[3 + k][2] -= k
        b[2][3 + k] -= s - k
    return a, b


# 1: Theorem 2.
for n in range(4, 15):
    a, b = example(n)
    s, t, K = n - 3, n * n, 2 * n**3
    c = mul(a, b)
    good = is_m_matrix(a) and is_m_matrix(b)
    good = good and c[0][0] == 1 and all(c[0][j] == -K and c[j][0] == -K for j in range(1, n))
    m = [[c[i][j] - K * K for j in range(1, n)] for i in range(1, n)]  # indices shifted by 1
    printed = {(0, 0): 1, (0, 1): -2 * t, (1, 0): 0, (1, 1): 1}
    for k in range(s):
        printed[(0, 2 + k)] = t * (s - k)
        printed[(2 + k, 0)] = -1
        printed[(1, 2 + k)] = -(s - k)
        printed[(2 + k, 1)] = t - k
        for l in range(s):
            printed[(2 + k, 2 + l)] = k * (s - l) + (Fraction(1, 4) if k == l else 0)
    good = good and all(m[i][j] == printed[(i, j)] for i in range(n - 1) for j in range(n - 1))
    positive = {(i, j) for i, j in combinations(range(n), 2) if minor2(c, i, j) > 0}
    negative = {(i, j) for i, j in combinations(range(n), 2) if minor2(c, i, j) < 0}
    expected = {(0, j) for j in range(1, n)} | {(1, 2)}
    good = good and positive == expected and len(negative) == n * (n - 3) // 2
    report(f"Theorem 2, n = {n}: A and B are M-matrices, M as printed, exactly {n} positive minors of order 2, {n * (n - 3) // 2} negative", good)

# 4a: wrong variants of the example.
a, b = example(5, big=1)
c = mul(a, b)
report("wrong variant noticed: with K = 1 the number of positive minors for n = 5 is not 5", sum(minor2(c, i, j) > 0 for i, j in combinations(range(5), 2)) != 5)
a, b = example(6, quarter=Fraction(1))
c = mul(a, b)
report("wrong variant noticed: with the diagonal 1 in place of 1/4 the number for n = 6 is not 6", sum(minor2(c, i, j) > 0 for i, j in combinations(range(6), 2)) != 6)


# 2 and 3: Theorem 1 on random M-matrices.
def random_m_matrix(n: int, rng: random.Random, density: float):
    """A whole matrix with entries <= 0 off the diagonal, kept only if its inverse is >= 0."""
    while True:
        a = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i != j and rng.random() < density:
                    a[i][j] = -rng.choice((1, 1, 2, 3, 7, 40))
        for i in range(n):
            a[i][i] = rng.choice((1, 2, 5, 30)) + (rng.random() < 0.5) * sum(-x for x in a[i])
        if is_m_matrix(a):
            return a


def graph(c):
    n = len(c)
    return {(i, j) for i, j in combinations(range(n), 2) if minor2(c, i, j) > 0}


def connected(n: int, edges) -> bool:
    seen, stack = {0}, [0]
    while stack:
        v = stack.pop()
        for i, j in edges:
            for x, y in ((i, j), (j, i)):
                if x == v and y not in seen:
                    seen.add(y)
                    stack.append(y)
    return len(seen) == n


def near_example(n: int, rng: random.Random):
    """The example of section 3 with its entries changed at random; kept only if both are M-matrices."""
    while True:
        a, b = example(n, big=rng.choice((2 * n**3, n**3, 50, 7)))
        for m in (a, b):
            for i in range(n):
                for j in range(n):
                    if i != j and m[i][j] != 0 and rng.random() < 0.5:
                        m[i][j] *= Fraction(rng.randint(1, 9), rng.randint(1, 9))
                    elif i != j and rng.random() < 0.08:
                        m[i][j] = -Fraction(1, rng.choice((1, 3, 10, 1000)))
                if rng.random() < 0.5:
                    m[i][i] *= Fraction(rng.randint(1, 9), rng.randint(1, 9))
        if is_m_matrix(a) and is_m_matrix(b):
            return a, b


rng = random.Random(20261228)
cases = with_leaf = fewest = 0
least = {}
all_good = True
for n in (2, 3, 4, 5, 6, 7):
    for number in range(4000 if n <= 4 else 2500):
        density = rng.choice((0.15, 0.3, 0.5, 0.8, 1.0))
        if n >= 4 and number % 2:
            a, b = near_example(n, rng)
        elif n == 7:
            continue
        else:
            a, b = random_m_matrix(n, rng, density), random_m_matrix(n, rng, density)
        c = mul(a, b)
        cases += 1
        # (1), (2), (3)
        good = all(c[i][i] >= a[i][i] * b[i][i] > 0 for i in range(n))
        edges = graph(c)
        for i, j in combinations(range(n), 2):
            if c[i][j] <= 0 and c[j][i] <= 0:
                good = good and (i, j) in edges
            if (i, j) not in edges:
                good = good and c[i][j] > 0 and c[j][i] > 0
        # Lemma 1, for every division into two parts
        for mask in range(1, 2**n - 1):
            S = [i for i in range(n) if mask >> i & 1]
            T = [i for i in range(n) if not mask >> i & 1]
            block = [c[i][j] for i in S for j in T]
            good = good and (all(x == 0 for x in block) or any(x < 0 for x in block))
        # Lemma 2
        r = inverse(b)
        z = [sum(row) for row in r]
        good = good and all(x > 0 for x in z)
        good = good and sum(z[i] * c[i][j] * z[j] for i in range(n) for j in range(n)) <= sum(c[i][i] * z[i] ** 2 for i in range(n))
        # Theorem 1
        good = good and connected(n, edges)
        degree = [sum(v in e for e in edges) for v in range(n)]
        if n >= 3:
            good = good and len(edges) >= n
            leaves = [v for v in range(n) if degree[v] == 1]
            neighbours = {next(x if y == v else y for x, y in edges if v in (x, y)) for v in leaves}
            good = good and len(neighbours) <= 1
            if leaves:
                with_leaf += 1
                # the inequalities of the paragraph: c_ih < 0, and c_il r_ll <= -c_ih r_hl for l not i, h
                for i in leaves:
                    h = next(x if y == i else y for x, y in edges if i in (x, y))
                    good = good and c[i][h] < 0 and c[h][i] < 0
                    good = good and all(c[i][l] * r[l][l] <= -c[i][h] * r[h][l] for l in range(n) if l not in (i, h))
            least[n] = min(least.get(n, 99), len(edges))
            fewest += len(edges) == n
        if not good:
            all_good = False
report(f"(1), (2), (3), Lemma 1, Lemma 2 and Theorem 1 on {cases} products of the orders 2 to 7: random M-matrices, and the example of section 3 with entries changed at random", all_good)
report(f"cases with a vertex of degree 1: {with_leaf}; cases with exactly n edges: {fewest}; least number of edges seen: {sorted(least.items())}", with_leaf > 0 and all(least[n] >= n for n in least))

# 4b: a factor that is not an M-matrix can give a disconnected graph or a tree.
bad = 0
for _ in range(3000):
    n = 4
    a = [[rng.choice((-3, -1, 0, 1, 2)) if i != j else rng.choice((1, 2, 5)) for j in range(n)] for i in range(n)]
    b = random_m_matrix(n, rng, 0.8)
    edges = graph(mul(a, b))
    if not connected(n, edges) or len(edges) < n:
        bad += 1
report(f"wrong variant noticed: with a factor that need not be an M-matrix, Theorem 1 fails in {bad} of 3000 cases", bad > 0)

print(f"checks: {checks}, failures: {failures}")
sys.exit(1 if failures else 0)
