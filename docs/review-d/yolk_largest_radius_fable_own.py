"""Reviewer's own check of problems/yolk_largest_radius/PROOF.md (account D, model claude-fable-5-2).

Run from the repo root:  uv run python docs/review-d/yolk_largest_radius_fable_own.py
Nothing is imported from problems/. Parts 1 to 3 use whole numbers and fractions. Parts 4 to 8 use floating point (numpy) and are evidence only.

 1. Lemma 4: the least value of (4/3) a^2 p^2 - 2ab p on [0, 3/4] is -(3/4) h(a, b), and the bracket of (7) is not negative.
 2. Section 6, K = 5: every graph on five vertices without an isolated vertex, in which every vertex is avoided by some edge,
    has edges a'b', a'c', d'e' on five different vertices.
 3. Section 6: for families of K <= 5 majorities of n = 3, 5, 7 voters such that no voter is in all of them, a division
    into three groups with (a) to (d) of Lemma 4 exists (all families for n = 3, 5 and K <= 5 up to the order of the sets; a sample for n = 7).
 4. Lemma 1, formula (1), the inverse map, hulls; Lemma 2 with the centre and the radius of its proof.
 5. Lemma 3, last paragraph, at ANY point c: with t(c) the largest distance of 0 from the hulls after the map, the ball of
    Lemma 2 meets every hull K_S, so r(X) <= t(c). Then (2) to (6) are not needed for this direction.
 6. Theorems 2 and 4: a point c with t(c) <= 1/2 (m <= 4) or t(c)^2 <= (n - 1)/(3n - 1) (m = 5, 6) is found by a search, for random
    voters and for voters close to the extremal configurations. A c that is found proves the bound for that configuration
    up to rounding; if the search fails, nothing follows.
 7. Theorem 3 and its corollary: the examples (five voters at four places in the plane, n = 7, 9, the examples in space with
    k = 2 and k = 3) have radius 1/2: the weighted directions give >= 1/2, the centre 0 gives <= 1/2.
 8. Theorem 5: delta(c, x) >= 1/sqrt(1 - b^2) for c.v <= 0 and x.v = b.
"""

from __future__ import annotations

import itertools
import math
import os
import random
import tempfile
from fractions import Fraction

import numpy as np

rng = random.Random(20270101)
nrng = np.random.default_rng(20270101)
checks = 0
fails: list[str] = []


def need(cond: bool, what: str) -> None:
    global checks
    checks += 1
    if not cond and len(fails) < 20:
        fails.append(what)


# 1 ---------------------------------------------------------------------------------------------------------------------

def h(a: Fraction, b: Fraction) -> Fraction:
    return b * b if b <= a else 2 * a * b - a * a


def part1() -> None:
    grid = [Fraction(i, 240) * Fraction(3, 4) for i in range(241)]
    for trial in range(4000):
        parts = sorted(rng.randint(0, 60) for _ in range(2))
        a, b, c = Fraction(parts[0], 60), Fraction(parts[1] - parts[0], 60), Fraction(60 - parts[1], 60)
        if trial % 7 == 0:
            a, b, c = rng.choice([(a + c, b, Fraction(0)), (Fraction(0), a + b, c), (a, Fraction(0), b + c)])
        bracket = (a + b + c) ** 2 - 3 * h(a, b) - 3 * h(b, c) - 3 * h(c, a)
        need(bracket >= 0, "the bracket of (7)")
        for x, y in ((a, b), (b, c), (c, a)):
            least = min(Fraction(4, 3) * x * x * p * p - 2 * x * y * p for p in grid)
            need(least >= -Fraction(3, 4) * h(x, y), "h is a lower bound")
            if x > 0:
                p = min(Fraction(3, 4), 3 * y / (4 * x))
                need(Fraction(4, 3) * x * x * p * p - 2 * x * y * p == -Fraction(3, 4) * h(x, y), "h is attained")
    print("1. Lemma 4: the least value -(3/4) h(a, b) and the bracket of (7) >= 0, 4000 rational triples (fractions).")


# 2 ---------------------------------------------------------------------------------------------------------------------

def part2() -> None:
    pairs = list(itertools.combinations(range(5), 2))
    good = 0
    for mask in range(1 << 10):
        edges = [pairs[i] for i in range(10) if mask >> i & 1]
        if any(all(v not in e for e in edges) for v in range(5)):
            continue  # an isolated vertex
        if any(all(v in e for e in edges) for v in range(5)):
            continue  # no edge avoids v
        found = False
        for a in range(5):
            nb = [x for x in range(5) if (min(a, x), max(a, x)) in edges and x != a]
            for b, c in itertools.combinations(nb, 2):
                d, e = [x for x in range(5) if x not in (a, b, c)]
                if (d, e) in edges:
                    found = True
        need(found, f"graph {mask}")
        good += 1
    print(f"2. Section 6: all {good} graphs on five vertices with the two properties have edges a'b', a'c', d'e' (whole numbers).")


# 3 ---------------------------------------------------------------------------------------------------------------------

def division_exists(sets: list[frozenset[int]], n: int) -> bool:
    K = len(sets)
    member = [frozenset(i for i in range(K) if v in sets[i]) for v in range(n)]  # the indices of the sets of each voter

    def common(group: list[int], extra: int | None = None) -> bool:
        want = set(group) | ({extra} if extra is not None else set())
        return any(want <= m for m in member)

    for assign in itertools.product(range(3), repeat=K):
        X, Y, Z = ([i for i in range(K) if assign[i] == g] for g in range(3))
        if not all(common(X, y) for y in Y) or not all(common(Y, z) for z in Z) or not all(common(Z, x) for x in X):
            continue
        groups = [X, Y, Z]
        if any(not g for g in groups) and not all(common(g) for g in groups if g):
            continue
        return True
    return False


def part3() -> None:
    counts = {}
    for n in (3, 5, 7):
        majorities = [frozenset(s) for r in range((n + 1) // 2, n + 1) for s in itertools.combinations(range(n), r)]
        for K in (2, 3, 4, 5):
            if n == 7:
                families = [[rng.choice(majorities) for _ in range(K)] for _ in range(4000)]
                families += [[frozenset(rng.sample(range(7), 4)) for _ in range(K)] for _ in range(8000)]
            else:
                families = [list(f) for f in itertools.combinations_with_replacement(majorities, K)]
            tested = 0
            for family in families:
                if any(all(v in s for s in family) for v in range(n)):
                    continue  # a voter in all K sets: excluded after Lemma 3
                need(division_exists(family, n), f"no division for n = {n}, K = {K}")
                tested += 1
            counts[(n, K)] = tested
    print("3. Section 6: a division with (a) to (d) exists for every family of K <= 5 majorities without a voter in all of them: "
          + ", ".join(f"n={n} K={K}: {v}" for (n, K), v in counts.items() if v) + " (n = 7 is a sample; K = 2 never occurs).")


# floating point --------------------------------------------------------------------------------------------------------

def g_map(c: np.ndarray, x: np.ndarray, inverse: bool = False) -> np.ndarray:
    q = float(np.linalg.norm(c))
    if q == 0:
        return x.copy()
    e = c / q
    if inverse:
        q = -q
    x1 = x @ e
    xo = x - np.outer(x1, e) if x.ndim == 2 else x - x1 * e
    den = 1 + q * x1
    first = (x1 + q) / den
    rest = math.sqrt(1 - q * q) * xo / (den[:, None] if x.ndim == 2 else den)
    return (np.outer(first, e) if x.ndim == 2 else first * e) + rest


def delta(x: np.ndarray, y: np.ndarray) -> float:
    return float((1 - x @ y) / math.sqrt((1 - x @ x) * (1 - y @ y)))


def _triangle(A: np.ndarray, B: np.ndarray, C: np.ndarray) -> float:
    """The distance from 0 to the triangle A B C, by the regions of its corners, sides and inside (no linear system, so points
    that are close together do no harm)."""
    ab, ac = B - A, C - A
    d1, d2 = -(ab @ A), -(ac @ A)
    if d1 <= 0 and d2 <= 0:
        return float(np.linalg.norm(A))
    d3, d4 = -(ab @ B), -(ac @ B)
    if d3 >= 0 and d4 <= d3:
        return float(np.linalg.norm(B))
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        return float(np.linalg.norm(A + (d1 / (d1 - d3) if d1 != d3 else 0.0) * ab))
    d5, d6 = -(ab @ C), -(ac @ C)
    if d6 >= 0 and d5 <= d6:
        return float(np.linalg.norm(C))
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        return float(np.linalg.norm(A + (d2 / (d2 - d6) if d2 != d6 else 0.0) * ac))
    va = d3 * d6 - d5 * d4
    if va <= 0 and (d4 - d3) >= 0 and (d5 - d6) >= 0:
        w = (d4 - d3) / ((d4 - d3) + (d5 - d6)) if (d4 - d3) + (d5 - d6) != 0 else 0.0
        return float(np.linalg.norm(B + w * (C - B)))
    den = va + vb + vc
    return float(np.linalg.norm(A + ab * (vb / den) + ac * (vc / den)))


def _segment(A: np.ndarray, B: np.ndarray) -> float:
    """The distance from 0 to the segment A B."""
    d = B - A
    dd = float(d @ d)
    if dd == 0.0:
        return float(np.linalg.norm(A))
    return float(np.linalg.norm(A + min(1.0, max(0.0, -float(A @ d) / dd)) * d))


def dist_hull(c: np.ndarray, pts: np.ndarray) -> float:
    """The distance from c to the convex hull of the rows of pts (at most five points). The closest point lies on a segment or in
    a triangle of the points, or inside a simplex of four or five of them; then it is the foot on their affine hull, with weights
    >= 0. A triangle whose corners are (nearly) on one line is replaced by its sides.
    Every value that is returned belongs to a point of the hull, so rounding can only make the result too large."""
    P = pts - c
    k = len(P)
    best = min(float(np.linalg.norm(p)) for p in P)
    for i, j in itertools.combinations(range(k), 2):
        best = min(best, _segment(P[i], P[j]))
    for i, j, l in itertools.combinations(range(k), 3):
        ab, ac = P[j] - P[i], P[l] - P[i]
        if (ab @ ab) * (ac @ ac) - (ab @ ac) ** 2 > 1e-12 * max(ab @ ab, ac @ ac) ** 2:
            best = min(best, _triangle(P[i], P[j], P[l]))
    G = P @ P.T
    for r in range(4, k + 1):
        for idx in itertools.combinations(range(k), r):
            sub = G[np.ix_(idx, idx)]
            M = np.ones((r + 1, r + 1))
            M[:r, :r] = sub
            M[r, r] = 0
            rhs = np.zeros(r + 1)
            rhs[r] = 1
            try:
                w = np.linalg.solve(M, rhs)[:r]
            except np.linalg.LinAlgError:
                continue
            if w.min() >= 0 and abs(w.sum() - 1) < 1e-9:
                best = min(best, math.sqrt(max(float(w @ sub @ w), 0.0)))
    return best


def majorities_of(n: int) -> list[tuple[int, ...]]:
    return list(itertools.combinations(range(n), (n + 1) // 2))


def t_of(c: np.ndarray, X: np.ndarray, maj) -> float:
    Z = g_map(c, X, inverse=True)
    zero = np.zeros(X.shape[1])
    return max(dist_hull(zero, Z[list(S)]) for S in maj)


def search(f, m: int, start: np.ndarray, rounds: int = 60) -> tuple[np.ndarray, float]:
    """A plain pattern search; any point it returns is a valid point, so its value is an upper bound of the least value."""
    x, fx, step = start.copy(), f(start), 0.25
    dirs = [v for i in range(m) for v in (np.eye(m)[i], -np.eye(m)[i])]
    for _ in range(rounds):
        moved = False
        for d in dirs + [nrng.normal(size=m) / math.sqrt(m) for _ in range(m)]:
            y = x + step * d
            if y @ y < 0.999:
                fy = f(y)
                if fy < fx - 1e-13:
                    x, fx, moved = y, fy, True
        if not moved:
            step /= 2
            if step < 1e-9:
                break
    return x, fx


def polish(f, m: int, x: np.ndarray, fx: float, rounds: int = 400) -> tuple[np.ndarray, float]:
    step = 0.02
    for _ in range(rounds):
        moved = False
        for _ in range(12 * m):
            d = nrng.normal(size=m)
            y = x + step * d / np.linalg.norm(d)
            if y @ y < 0.9999:
                fy = f(y)
                if fy < fx - 1e-14:
                    x, fx, moved = y, fy, True
        if not moved:
            step /= 1.6
            if step < 1e-10:
                break
    return x, fx


def part4() -> None:
    worst = 0.0
    for _ in range(3000):
        m = rng.randint(2, 6)
        c = nrng.normal(size=m)
        c *= rng.uniform(0, 0.97) / np.linalg.norm(c)
        x, y = (v * rng.uniform(0, 0.99) / np.linalg.norm(v) for v in nrng.normal(size=(2, m)))
        gx, gy = g_map(c, x), g_map(c, y)
        q = float(np.linalg.norm(c))
        e = c / q
        lhs = 1 - gx @ gy
        rhs = (1 - q * q) * (1 - x @ y) / ((1 + q * (x @ e)) * (1 + q * (y @ e)))
        need(abs(lhs - rhs) < 1e-9 and gx @ gx < 1 and abs(delta(gx, gy) - delta(x, y)) < 1e-7 * delta(x, y), "Lemma 1, (1)")
        need(np.allclose(g_map(c, gx, inverse=True), x, atol=1e-9) and np.allclose(g_map(c, np.zeros(m)), c), "the inverse map and g_c(0) = c")
        w = nrng.dirichlet(np.ones(4))
        pts = nrng.normal(size=(4, m))
        pts *= (nrng.uniform(0, 0.99, size=4) / np.linalg.norm(pts, axis=1))[:, None]
        image = g_map(c, w @ pts)
        w2 = w * (1 + q * (pts @ e))
        need(np.allclose(image, (w2 / w2.sum()) @ g_map(c, pts), atol=1e-9), "Lemma 1, hulls")
        t = rng.uniform(0, 0.999)
        a = q * (1 - t * t) / (1 - q * q * t * t)
        radius = t * math.sqrt((1 - q * q) / (1 - q * q * t * t))
        z = x * (t * rng.choice([1.0, rng.random()]) / np.linalg.norm(x))
        d = float(np.linalg.norm(g_map(c, z) - a * e))
        need(d <= radius + 1e-9 and radius <= t + 1e-15, "Lemma 2")
        worst = max(worst, d / radius if radius > 0 else 0)
    print(f"4. (floating point) Lemma 1 and Lemma 2 at 3000 random places, dimension 2 to 6; largest distance/radius in Lemma 2: {worst:.9f}.")


def min_norm(G: np.ndarray) -> np.ndarray:
    """Gilbert's method: the point of least norm in the convex hull of the rows of G."""
    x = G[np.argmin((G * G).sum(axis=1))].copy()
    for _ in range(3000):
        j = int(np.argmin(G @ x))
        d = G[j] - x
        dd = d @ d
        if dd < 1e-30 or x @ x - G[j] @ x < 1e-18:
            break
        x = x + min(1.0, max(0.0, -(x @ d) / dd)) * d
    return x


def descend(X: np.ndarray, maj, c: np.ndarray, fx: float, iters: int = 400) -> tuple[np.ndarray, float]:
    """Descent for the maximum of the functions c -> distance of 0 from g(K_S): the direction is minus the shortest vector in the
    hull of the gradients (central differences) of the functions within eps of the maximum. A pattern search stalls at the kinks
    of this function; this does not. Every point returned is a valid c, so its value is an upper bound of the least value."""
    m = X.shape[1]
    zero = np.zeros(m)

    def one(y: np.ndarray, S) -> float:
        return dist_hull(zero, g_map(y, X, inverse=True)[list(S)])

    def values(y: np.ndarray) -> np.ndarray:
        Z = g_map(y, X, inverse=True)
        return np.array([dist_hull(zero, Z[list(S)]) for S in maj])

    best_c, best, eps, h = c.copy(), fx, 1e-2, 1e-6
    for _ in range(iters):
        v = values(c)
        f = float(v.max())
        grads = np.array([[(one(c + h * e, maj[i]) - one(c - h * e, maj[i])) / (2 * h) for e in np.eye(m)]
                          for i in range(len(maj)) if v[i] >= f - eps])
        d = -min_norm(grads)
        nd = float(np.linalg.norm(d))
        moved = False
        if nd >= 1e-7:
            d /= nd
            step = 0.1
            while step > 1e-12 and not moved:
                y = c + step * d
                if y @ y < 0.9999:
                    fy = float(values(y).max())
                    if fy < f - 1e-3 * step * nd:
                        c, moved = y, True
                        if fy < best:
                            best_c, best = y.copy(), fy
                step /= 2
        if not moved:
            if eps < 1e-9:
                break
            eps /= 4
    return best_c, best


def sample(m: int, n: int, kind: int) -> np.ndarray:
    if kind == 0:  # random in the ball
        X = nrng.normal(size=(n, m))
        return X * (nrng.uniform(0.2, 0.98, size=n) ** (1 / m) / np.linalg.norm(X, axis=1))[:, None]
    # close to an extremal configuration: an equilateral triangle in a great circle, or e and points with y.e = -1/2
    X = np.zeros((n, m))
    if kind == 1 or m == 2:
        corners = [np.array([math.cos(a), math.sin(a)] + [0.0] * (m - 2)) for a in (0.3, 0.3 + 2 * math.pi / 3, 0.3 + 4 * math.pi / 3)]
        for i in range(n):
            X[i] = corners[i % 3]
    else:
        e = np.zeros(m)
        e[0] = 1
        for i in range(n):
            if i < (n - 1) // 2:
                X[i] = e
            else:
                v = nrng.normal(size=m)
                v[0] = 0
                v *= math.sqrt(3) / 2 / np.linalg.norm(v)
                if i == n - 1:  # put -e/2 into the hull
                    v = -(X[(n - 1) // 2 : n - 1].sum(axis=0) - (n - 1) // 2 * 0 * e)
                    v[0] = 0
                    v *= math.sqrt(3) / 2 / np.linalg.norm(v)
                X[i] = -e / 2 + v
    X = 0.999 * X + nrng.normal(scale=rng.choice([1e-4, 1e-3, 1e-2]), size=(n, m))
    norms = np.linalg.norm(X, axis=1)
    return X * np.minimum(1, 0.9995 / norms)[:, None]


def part5and6() -> None:
    worst5, rows = 0.0, []
    plan = [(2, 3, 12), (2, 5, 12), (3, 5, 12), (4, 5, 12), (2, 7, 4), (3, 7, 4), (4, 7, 4), (5, 7, 3), (6, 7, 2)]
    for m, n, count in plan:
        maj = majorities_of(n)
        bound = 0.5 if m <= 4 else math.sqrt((n - 1) / (3 * n - 1))
        top, top_r = 0.0, 0.0
        for trial in range(count):
            X = sample(m, n, trial % 3)
            # part 5, at a random c
            c = nrng.normal(size=m)
            c *= rng.uniform(0, 0.9) / np.linalg.norm(c)
            t = t_of(c, X, maj)
            q = float(np.linalg.norm(c))
            centre = q * (1 - t * t) / (1 - q * q * t * t) * c / q
            radius = t * math.sqrt((1 - q * q) / (1 - q * q * t * t))
            reach = max(dist_hull(centre, X[list(S)]) for S in maj)
            need(reach <= radius + 1e-9, f"Lemma 3: the ball of Lemma 2 meets all hulls, m = {m}, n = {n}")
            worst5 = max(worst5, reach / radius if radius > 0 else 0)
            # part 6, a search for c
            start = X.mean(axis=0) * 0.5
            c, t = search(lambda y: t_of(y, X, maj), m, start)
            if t > bound - 2e-3:  # the function has kinks, where a pattern search stalls: go on with the descent over the active sets
                c, t = polish(lambda y: t_of(y, X, maj), m, c, t)
                c, t = descend(X, maj, c, t)
            if t > bound + 1e-7:
                np.save(os.path.join(tempfile.gettempdir(), f"yolk_fail_{m}_{n}_{trial}.npy"), X)
            need(t <= bound + 1e-7, f"Theorem 2 or 4: no c found with t <= {bound:.4f}, m = {m}, n = {n}: t = {t:.6f}")
            top = max(top, t)
            q = float(np.linalg.norm(c))
            if q > 0:
                centre = q * (1 - t * t) / (1 - q * q * t * t) * c / q
                top_r = max(top_r, max(dist_hull(centre, X[list(S)]) for S in maj))
        rows.append(f"m={m} n={n}: t <= {top:.5f}, r <= {top_r:.5f} (bound {bound:.4f})")
    print(f"5. (floating point) Lemma 3 at a random c: the ball of Lemma 2 meets every hull; largest distance/radius {worst5:.9f}.")
    print("6. (floating point) a point c found by search, largest values over the configurations: " + "; ".join(rows) + ".")


def radius_example(X: np.ndarray, us: list[np.ndarray], ls: list[float]) -> tuple[float, float]:
    n = len(X)
    low = sum(l * sorted(X @ u)[(n - 1) // 2] for l, u in zip(ls, us)) / sum(l * np.linalg.norm(u) for l, u in zip(ls, us))
    high = max(dist_hull(np.zeros(X.shape[1]), X[list(S)]) for S in majorities_of(n))
    return low, high


def part7() -> None:
    A, B, C = (np.array([math.cos(a), math.sin(a)]) for a in (math.pi / 2, math.pi / 2 + 2 * math.pi / 3, math.pi / 2 + 4 * math.pi / 3))
    us = [-(C), -(A), -(B)]  # the normals of the sides AB, BC, CA that point away from 0
    out = []
    beyond_ab = [0.9 * (A + B) / np.linalg.norm(A + B), (A + B) / 2 + 0.2 * (A - B), 0.999 * (A + B) / np.linalg.norm(A + B)]
    for D in beyond_ab:
        X = np.array([A, B, C, C, D])
        low, high = radius_example(X, us, [1, 1, 1])
        need(abs(low - 0.5) < 1e-12 and abs(high - 0.5) < 1e-9 and len({tuple(np.round(x, 9)) for x in X}) == 4, "five voters at four places")
    out.append("five voters at four places in the plane")
    inside = np.array([A, B, C, C, 0.3 * (A + B)])  # the fifth voter inside the triangle: the condition fails
    c, r = search(lambda y: max(dist_hull(y, inside[list(S)]) for S in majorities_of(5)), 2, np.zeros(2))
    need(r < 0.5 - 1e-3, "a fifth voter inside the triangle gives less than 1/2")
    for n in (7, 9, 11):
        for _ in range(5):
            X = np.array([(A, B, C)[i % 3] for i in range(n - 1)] + [nrng.uniform(-0.7, 0.7, size=2)])
            low, high = radius_example(X, us, [1, 1, 1])
            need(abs(low - 0.5) < 1e-12 and abs(high - 0.5) < 1e-9, f"n = {n}: n - 1 voters at the corners, one anywhere")
    out.append("n = 7, 9, 11 with one voter anywhere in the disc")
    e = np.array([0.0, 0.0, 1.0])
    for k, angles in ((2, (0.0, math.pi)), (3, (0.0, 2.2, 4.1)), (3, (0.0, 2 * math.pi / 3, 4 * math.pi / 3)), (2, (0.4, 0.4 + math.pi))):
        ys = [np.array([math.sqrt(3) / 2 * math.cos(a), math.sqrt(3) / 2 * math.sin(a), -0.5]) for a in angles]
        n = 2 * len(ys) - 1 if len(ys) == 3 else 5
        X = np.array([e] * ((n - 1) // 2) + ys + [ys[0]] * ((n + 1) // 2 - len(ys)))
        # weights: -e/2 = sum a_i y_i, and (1/2) u_0 + sum a_i u_i = 0
        M = np.array([[y[0] for y in ys], [y[1] for y in ys], [1.0] * len(ys)])
        a = np.linalg.lstsq(M, np.array([0.0, 0.0, 1.0]), rcond=None)[0]
        need(a.min() > -1e-12, "-e/2 is in the hull")
        low, high = radius_example(X, [-e] + [y + e for y in ys], [0.5] + list(a))
        need(abs(low - 0.5) < 1e-12 and abs(high - 0.5) < 1e-9, f"the example in space with k = {k}")
    out.append("the examples in space with k = 2 and k = 3")
    print("7. (floating point) radius 1/2, from below by the weighted directions and from above by the centre 0: " + "; ".join(out) + ";")
    print(f"   with the fifth voter inside the triangle the radius is at most {r:.4f}.")


def part8() -> None:
    least = math.inf
    for _ in range(20000):
        m = rng.randint(2, 5)
        v = nrng.normal(size=m)
        v /= np.linalg.norm(v)
        b = rng.uniform(0.01, 0.499)
        c = nrng.normal(size=m)
        c *= rng.uniform(0, 0.999) / np.linalg.norm(c)
        if c @ v > 0:
            c = c - 2 * (c @ v) * v
        xo = nrng.normal(size=m)
        xo -= (xo @ v) * v
        xo *= rng.uniform(0, 0.999) * math.sqrt(1 - b * b) / np.linalg.norm(xo)
        x = b * v + xo
        ratio = delta(c, x) * math.sqrt(1 - b * b)
        need(ratio >= 1 - 1e-12, "section 8")
        least = min(least, ratio)
    print(f"8. (floating point) section 8: delta(c, x) sqrt(1 - b^2) >= 1 at 20,000 places; least value {least:.6f}.")


def main() -> int:
    part1()
    part2()
    part3()
    part4()
    part5and6()
    part7()
    part8()
    print(f"{checks} checks")
    if fails:
        print("FAIL:", "; ".join(fails))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
