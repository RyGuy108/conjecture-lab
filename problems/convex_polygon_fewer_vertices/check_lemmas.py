"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/convex_polygon_fewer_vertices/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed. Everything here is a test in floating point, apart from
`section_sets` and the margins in `section_polygons`, which are exact.
"""

from __future__ import annotations

import json
import random
import sys
from fractions import Fraction
from itertools import combinations, pairwise
from math import atan2, ceil, cos, exp, log, pi, sin, sqrt, tan
from pathlib import Path

from mpmath import mp, mpf

Point = tuple[float, float]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def close(a: float, b: float, scale: float = 1.0) -> bool:
    return abs(a - b) <= 1e-7 * (scale + abs(a) + abs(b))


def det(a: Point, b: Point) -> float:
    return a[0] * b[1] - a[1] * b[0]


def minus(a: Point, b: Point) -> Point:
    return a[0] - b[0], a[1] - b[1]


def area(points: list[Point]) -> float:
    return sum(det(points[i - 1], points[i]) for i in range(len(points))) / 2


def eps(n: int) -> float:
    """Ear of the regular n-gon divided by its area, from the coordinates."""
    ring = regular(n)
    return area(ring[:3]) / area(ring)


def outer(n: int) -> float:
    """Triangle over a side of the regular n-gon divided by its area, from the coordinates."""
    return triangle_over(regular(n), 1) / area(regular(n))


def regular(n: int) -> list[Point]:
    return [(cos(2 * pi * i / n), sin(2 * pi * i / n)) for i in range(n)]


def meet(a: Point, b: Point, c: Point, d: Point) -> Point:
    """The common point of the lines a b and c d."""
    u, v = minus(b, a), minus(d, c)
    s = det(minus(c, a), v) / det(u, v)
    return a[0] + s * u[0], a[1] + s * u[1]


def triangle_over(points: list[Point], i: int) -> float:
    """T_i: the triangle over the side from corner i to corner i + 1; infinity if the two neighbours do not meet beyond it."""
    n = len(points)
    a, b, c, d = (points[(i + j) % n] for j in (-1, 0, 1, 2))
    if det(minus(b, a), minus(d, c)) <= 1e-12:
        return float("inf")
    return area([b, meet(a, b, d, c), c])


def edges_to_points(edges: list[Point]) -> list[Point]:
    points, x, y = [], 0.0, 0.0
    for ex, ey in edges:
        points.append((x, y))
        x, y = x + ex, y + ey
    return points


def convex_polygon(rng: random.Random, n: int) -> list[Point]:
    """A random strictly convex n-gon: random, or a regular one with moved corners, or one with short sides."""
    while True:
        kind = rng.random()
        if kind < 0.4:
            size = rng.choice((0.02, 0.1, 0.3)) * 2 * pi / n
            points = [(x + size * rng.gauss(0, 1), y + size * rng.gauss(0, 1)) for x, y in regular(n)]
        else:
            angles = [exp(rng.gauss(0, 0.8)) for _ in range(n)]
            total, turned, edges = sum(angles), 0.0, []
            for w in angles:
                turned += 2 * pi * w / total
                length = exp(rng.gauss(0, 0.8)) * (0.05 if kind > 0.8 and rng.random() < 0.3 else 1)
                edges.append((length * cos(turned), length * sin(turned)))
            sx, sy = sum(e[0] for e in edges) / n, sum(e[1] for e in edges) / n
            points = edges_to_points(sorted(((x - sx, y - sy) for x, y in edges), key=lambda e: atan2(e[1], e[0])))
        whole = area(points)
        if whole <= 0:
            continue
        points = [(x / sqrt(whole), y / sqrt(whole)) for x, y in points]
        turns = [area([points[i - 2], points[i - 1], points[i]]) for i in range(n)]
        if min(turns) > 1e-6 and all(area([points[i - 1], points[i], points[j]]) > 0 for i in range(n) for j in range(n) if j not in (i, (i - 1) % n)):
            return points


def affine(points: list[Point]) -> list[Point]:
    return [(2 * x + 0.7 * y + 3, 0.3 * x + 0.5 * y - 1) for x, y in points]


def ears_and_edges(points: list[Point]) -> tuple[list[float], list[Point]]:
    """E_i, the triangle at corner i, and e_i, the edge from corner i to corner i + 1."""
    n = len(points)
    return [area([points[i - 1], points[i], points[(i + 1) % n]]) for i in range(n)], [minus(points[(i + 1) % n], points[i]) for i in range(n)]


def section_ears(change: str = "") -> None:
    """Section 1."""
    rng = random.Random(1)
    need(all(4 * n * n * sin(pi / n) ** 2 < 4 * (n + 1) ** 2 * sin(pi / (n + 1)) ** 2 for n in range(3, 200)), "M_n increases")
    for _ in range(250):
        n = rng.randint(4, 10)
        points = convex_polygon(rng, n)
        ears, e = ears_and_edges(points)
        a = [det(e[i - 1], e[i]) for i in range(n)]
        b = [det(e[i - 1], e[(i + 1) % n]) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            need(close(a[i], 2 * ears[i]), "a_i = 2 E_i")
            need(all(close(a[i] * e[j][c] + a[j] * e[i - 1][c], b[i] * e[i][c]) for c in (0, 1)), "(0)")
        # derivatives of S - lambda A for fixed weights; both are quadratic in one corner, so the symmetric difference is exact
        weights = [exp(rng.gauss(0, 0.5)) for _ in range(n)]
        p = [1 / (weights[i - 1] * weights[i]) for i in range(n)]
        value = [p[i] * ears[i] for i in range(n)]
        lam = sum(value) / area(points)

        def target(corners: list[Point], p: list[float] = p, lam: float = lam) -> float:
            return sum(x * y for x, y in zip(p, ears_and_edges(corners)[0], strict=True)) - lam * area(corners)

        left = []
        for i in range(n):
            d = (e[i - 1][0] + e[i][0], e[i - 1][1] + e[i][1])
            w = tuple(p[i] * d[c] - p[(i + 1) % n] * e[(i + 1) % n][c] - p[i - 1] * e[i - 2][c] - lam * d[c] for c in (0, 1))
            left.append(w)
            for c in (0, 1):
                moved = []
                for step in (0.5, -0.5):
                    q = list(points)
                    q[i] = (q[i][0] + (step if c == 0 else 0), q[i][1] + (step if c == 1 else 0))
                    moved.append(target(q))
                direction = (1.0, 0.0) if c == 0 else (0.0, 1.0)
                need(close(moved[0] - moved[1], -det(w, direction) / 2, sum(value)), "(1), the derivative with respect to a corner")
        for i in range(n):
            j, h = (i + 1) % n, (i + 2) % n
            second = 2 * value[j] + 2 * value[h] - p[i] * b[i] - 2 * lam * ears[j]
            third = 2 * value[i] + 2 * value[i - 1] - p[i if change == "index in (3)" else j] * b[i] - 2 * lam * ears[i]
            need(close(second, det(left[j], e[j]), sum(value)), "(2)")
            need(close(third, det(e[i - 1], left[i]), sum(value)), "(3)")
            fourth = p[j] * (value[j] + value[h]) - lam * value[j] - p[i] * (value[i - 1] + value[i]) + lam * value[i]
            need(close(2 * fourth, p[j] * second - p[i] * third, sum(value) * max(p)), "(4)")
        # (5), and a good choice of the weights
        for i in range(n):
            up, down = list(weights), list(weights)
            up[i], down[i] = weights[i] * (1 + 1e-5), weights[i] * (1 - 1e-5)
            sums = [sum(ears[m] / (w[m - 1] * w[m]) for m in range(n)) for w in (up, down)]
            need(abs((sums[0] - sums[1]) / (2e-5 * weights[i]) + (value[i] + value[(i + 1) % n]) / weights[i]) < 1e-5 * (1 + sum(value) / weights[i]), "(5)")
        bound = 4 * n * n * sin(pi / n) ** 2 * area(points)
        if change == "smaller constant":
            bound *= 0.99
        need(sum(x ** (1 / 3) for x in ears) ** 3 <= bound * (1 + 1e-9), "Lemma 1")
        best = float("inf")
        for _ in range(3000):
            now = [ears[i] / (weights[i - 1] * weights[i]) for i in range(n)]
            best = min(best, sum(now) * sum(weights) ** 2)
            if best <= bound:
                break
            weights = [w * sqrt((now[i] + now[(i + 1) % n]) / (w * 2 * sum(now) / sum(weights))) for i, w in enumerate(weights)]
        need(best <= bound * (1 + 1e-9), "Lemma 2")
    for n in range(4, 12):
        points = affine(regular(n))
        ears, _ = ears_and_edges(points)
        need(close(sum(x ** (1 / 3) for x in ears) ** 3, n**3 * eps(n) * area(points)), "Lemma 1, equality")
        need(close(eps(n), 4 / n * sin(pi / n) ** 2), "eps(n)")


def solve(rows: list[list[Fraction]]) -> list[Fraction] | None:
    """The solution of a square system, each row with its right side at the end; None if it is singular."""
    m, n = [list(r) for r in rows], len(rows)
    for i in range(n):
        at = next((r for r in range(i, n) if m[r][i] != 0), None)
        if at is None:
            return None
        m[i], m[at] = m[at], m[i]
        head = m[i][i]
        m[i] = [x / head for x in m[i]]
        for r in range(n):
            if r != i and m[r][i] != 0:
                factor = m[r][i]
                m[r] = [x - factor * y for x, y in zip(m[r], m[i], strict=True)]
    return [r[-1] for r in m]


def section_sets(change: str = "") -> None:
    """Lemma 3: all extreme points of R, in fractions."""
    for n in range(4, 8):
        for k in range(1, (n + 1) // 2):
            total = Fraction(2 * k + 1, 2) if change == "half a set" else Fraction(k)
            faces = [([Fraction(int(j == i)) for j in range(n)], Fraction(0)) for i in range(n)]
            faces += [([Fraction(int(j in (i, (i + 1) % n))) for j in range(n)], Fraction(1)) for i in range(n)]
            found = 0
            for chosen in combinations(faces, n - 1):
                x = solve([[Fraction(1)] * n + [total]] + [[*row, side] for row, side in chosen])
                if x is None or min(x) < 0 or any(x[i - 1] + x[i] > 1 for i in range(n)):
                    continue
                found += 1
                need(all(v in (0, 1) for v in x), "Lemma 3, an extreme point with an entry between 0 and 1")
            need(found > 0, "Lemma 3, there is an extreme point")


def best_inside(points: list[Point], m: int) -> float:
    return max(area(list(chosen)) for chosen in combinations(points, m))


def section_inside(change: str = "") -> None:
    """Sections 2, 3 and 5."""
    for k in range(2, 80):
        first = ceil(Fraction(24 * k, 7))
        for n in (first, first + 1, first + 7, 5 * k, 20 * k):
            before, now, m = eps(n - 1), eps(n), n - 1
            rho = before / now
            need(rho <= (n / (n - 1)) ** 3 and rho - 1 <= 3 / m + 3 / m**2 + 1 / m**3, "section 3, bound for rho")
            need((k - 1) * (rho - 1) <= (21 - 30 / m - 44 / m**2 - 17 / m**3) / 24 + 1e-9, "section 3, bound for (k - 1)(rho - 1)")
            s = (k - (k - 1) * rho) / (1 - (k - 1) * before)
            need(close((1 - s * now) * (1 - (k - 1) * before), 1 - k * now), "section 3, definition of s")
            need(s > 1 / 8 and 0 < (k - 1) * before <= 7 / 24, "section 3, s > 1/8")
            a = s ** (1 / 3)
            for step in range(1, 40):
                lam = max(1.0, s + 1e-6) * 1.1**step
                root = lam ** (1 / 3)
                worst = n * root - 2 * k * (lam - 1) * (root - a) / (lam - s)
                g = n * (root**2 + root * a + a * a) - 2 * k * (root**2 + root + 1)
                need(close(worst - n, (root - 1) * g / (root**2 + root * a + a * a), n) and g >= 0, "section 3, G")
                for part in range(30):
                    z = part * (lam - s) / 20
                    need(max(s, lam - z) ** (1 / 3) >= root - z * (root - a) / (lam - s) - 1e-9, "section 3, concave function above its chord")
    rng = random.Random(2)
    pairs = [(4, 1), (5, 1), (6, 1), (6, 2), (7, 2), (8, 2), (9, 2), (10, 3), (11, 3)]
    if change == "too few corners":
        pairs = [(7, 3)]
    for n, k in pairs:
        for case in range(60):
            points = convex_polygon(rng, n)
            if change == "too few corners" and case < 5:
                points = regular(n - 1)
                points[0:1] = [(1 - 1e-4, -1e-4), (1 - 1e-4, 1e-4)]
            need(best_inside(points, n - k) >= area(points) * (1 - k * eps(n)) * (1 - 1e-12), f"Theorem 1 for n = {n}, k = {k}")
    for n in range(4, 14):
        for k in range(1, n // 2 + 1):
            value = area(regular(n)) * (1 - k * eps(n))
            if n - k >= 3 and value >= pi / 2:
                need(close(best_inside(regular(n), n - k), value), "Lemma 5")
    for n in range(4, 8):
        k = 1
        need(close(best_inside(affine(regular(n)), n - k), area(affine(regular(n))) * (1 - k * eps(n))), "Theorem 1, equality")
    need(1.7204 < area(regular(5)) * (1 - eps(5)) < 1.7206, "section 5, n = 5")
    lowest = [n / 2 * sin(2 * pi / n) * (1 - 4 / 3 * sin(pi / n) ** 2) for n in range(6, 100)]
    need(close(lowest[0], sqrt(3)) and lowest == sorted(lowest), "section 5, n >= 6")
    need(close(1 - 2 * eps(5), 1 / sqrt(5)), "f(5, 3)")


def section_range(change: str = "") -> None:
    """Section 6."""
    for n in range(7, 300):
        ratio = eps(n - 1) / eps(n)
        need(ratio >= (n / (n - 1)) ** 3 * exp(-(pi**2) / 2 * (1 / (n - 1) ** 2 - 1 / n**2)) - 1e-12, "section 6, lower bound for the ratio")
        need((3 * n - 2) * (n - 1) ** 2 > 4.94 * n * (2 * n - 1) and (n - 1) ** 2 * (n + 2) == n**3 - 3 * n + 2, "section 6, last inequality")
        big = n - 1
        need(big / 4 * sin(4 * pi / big) > (1.706 if big >= 7 else 1.29), "section 6, all steps equal to 2")
        for k in range(2, (n - 1) // 2 + 1):
            if n <= 3 * k - (1 if change == "one more" else 2):
                need((k - 1) * eps(n - 1) > k * eps(n), "section 6, the comparison")
            if n >= 3 * k - 1:
                need((k - 1) * eps(n - 1) < k * eps(n), "section 6, remark")
    need((3 - 1) * eps(6) > 3 * eps(7), "section 6, n = 7")
    for n, k in ((7, 3), (9, 4), (10, 4)):
        points = regular(n - 1)
        points[0:1] = [(1 - 1e-5, -1e-5), (1 - 1e-5, 1e-5)]
        need(best_inside(points, n - k) < area(points) * (1 - k * eps(n)) - 1e-4, "Theorem 2 (a) on examples")


def section_polygons(change: str = "") -> None:
    """The margins in section 7: the least loss for exactly k dropped corners, in whole numbers, for the first two polygons of the record."""
    record = json.loads(Path(__file__).with_name("result.json").read_text())
    for entry, margin in zip(record["polygons"], (1.00002, 1.00014 if change == "larger margin" else 1.00013), strict=False):
        n, k, points = entry["n"], entry["k"], [tuple(p) for p in entry["vertices"]]
        longest = 12
        run = [[0] * (longest + 2) for _ in range(n)]
        for i in range(n):
            for r in range(1, longest + 2):
                p, q, w = points[i], points[(i + r) % n], points[(i + r + 1) % n]
                run[i][r] = run[i][r - 1] + det(minus(q, p), minus(w, p))
        no = 1 << 200
        least = min(row[longest + 1] for row in run)  # what a longer run costs at least
        for start in range(longest + 1):
            table = [[no] * (k + 1) for _ in range(n + 1)]
            table[0][0] = 0
            for at in range(n):
                costs = run[(start + at) % n]
                for used, here in enumerate(table[at]):
                    if here < no:
                        for r in range(min(longest, k - used, n - at - 1) + 1):
                            table[at + r + 1][used + r] = min(table[at + r + 1][used + r], here + costs[r])
            least = min(least, table[n][k])
        whole = sum(det(points[i - 1], points[i]) for i in range(n))
        need(least / whole / (k * 4 / n * sin(pi / n) ** 2) >= margin, f"section 7, the margin for n = {n}")


def lost(points: list[Point], dropped: set[int]) -> float:
    return area(points) - area([p for i, p in enumerate(points) if i not in dropped])


def with_defect(rng: random.Random, m: int, d: int, gap: float) -> tuple[list[Point], float] | None:
    f = 2 * pi / (m - 1 + gap)
    arc = [(cos(pi / 2 + gap * f / 2 + j * f), sin(pi / 2 + gap * f / 2 + j * f)) for j in range(m)]
    for _ in range(500):
        angles = sorted((rng.uniform(-gap * f / 2, gap * f / 2) for _ in range(d)), reverse=True)
        radii = [1 + rng.uniform(-0.3, 1) * rng.random() * f * f / 2 for _ in range(d)]
        points = arc + [(r * sin(x), r * cos(x)) for r, x in zip(radii, angles, strict=True)]
        n = m + d
        if all(area([points[i - 2], points[i - 1], points[i]]) > 1e-9 for i in range(n)) and all(area([points[0], points[i], points[i + 1]]) > 0 for i in range(1, n - 1)):
            return points, f
    return None


def section_defect(change: str = "") -> None:
    """Lemma 6, over all sets of k corners."""
    rng = random.Random(4)
    done = 0
    while done < 150:
        d = rng.randint(1, 4)
        n = rng.randint(2 * d + 3, 12)
        m = n - d
        made = with_defect(rng, m, d, rng.uniform(1, d + 1.6))
        if made is None:
            continue
        points, f = made
        done += 1
        e = sin(f) * (1 - cos(f))
        need(all(close(area([points[i - 1], points[i], points[i + 1]]), e) for i in range(1, m - 1)), "Lemma 6, the ears of the arc")
        if change == "larger ears":
            e *= 1.2
        special = [m - 1, *range(m, n), 0]
        gain = max(len(t) - lost(points, set(t)) / e for size in range(d + 3) for t in combinations(special, size))
        for k in range(1, n // 2 + 1):
            for chosen in combinations(range(n), k):
                need(lost(points, set(chosen)) >= e * (k - gain) - 1e-10, "Lemma 6")
    for _ in range(200):
        x, y = rng.uniform(0.1, 3), rng.uniform(0.1, 3)
        need(close(area([(1.0, 0.0), (cos(x), sin(x)), (cos(x + y), sin(x + y))]), 2 * sin(x / 2) * sin(y / 2) * sin((2 * pi - x - y) / 2)), "Lemma 6, triangle in the unit circle")


def section_limit(change: str = "") -> None:
    """Lemma 7 and its proof, for the first defect of Theorem 2 (c), with 50 digits."""
    with mp.workdps(50):
        d, gap = 4, mpf(276) / 100
        pairs = [(mpf(84) / 100, mpf(40) / 100), (mpf(36) / 100, mpf(4) / 100)]
        delta = d + 1 - gap
        if change == "wrong delta":
            delta = d - gap

        def largest(chain: list[Point], ear: float) -> float:
            """max |T| - cut(T)/ear over the inner points of the chain, by going through all sets."""
            inner, best, sign = range(1, len(chain) - 1), 0, 1 if det(minus(chain[1], chain[0]), minus(chain[2], chain[1])) > 0 else -1
            for size in range(len(chain) - 1):
                for t in combinations(inner, size):
                    kept = [i for i in range(len(chain)) if i not in t]
                    cut = 0
                    for a, b in pairwise(kept):
                        if b > a + 1:
                            cut += sign * area(chain[a : b + 1])
                    best = max(best, size - cut / ear)
            return best

        g = gap / 2
        half = [(x, y) for x, y in reversed(pairs)] + [(g, g * g / 2), (g + 1, (g + 1) ** 2 / 2)]
        limit = largest([(-x, y) for x, y in reversed(half)] + half, mpf(1) / 2)
        need(abs(limit - mpf(221) / 100) < 1e-20, "Theorem 2 (c), D of the first defect")
        for n in (1000, 10000, 100000):
            f = 2 * mp.pi / (n - (d + 1 - gap))
            arc = [(mp.sin(t * f), mp.cos(t * f)) for t in (g, g + 1)]
            points = [(x * f, 1 - y * f * f) for x, y in pairs]
            part = [arc[1], arc[0], *points, *((-x, y) for x, y in reversed(points)), (-arc[0][0], arc[0][1]), (-arc[1][0], arc[1][1])]
            ear = mp.sin(f) * (1 - mp.cos(f))
            whole = (n - d - 3) * mp.sin(f) / 2 + sum(det(p, q) for p, q in pairwise(part)) / 2
            of_n = largest(part, ear)
            size = 4 * mp.sin(mp.pi / n) ** 2 / n * whole
            need(abs(whole - mp.pi) * n**2 < 40 and abs(of_n - limit) * n**2 < 100, "section 8, A and D_P")
            need(abs(ear / size - 1 - 3 * delta / n) * n**2 < 60, "section 8, e/(eps(n) A)")
            k = n // 3
            need(ear * (k - of_n) / (k * size) > 1, "Theorem 2 (c), n = 3k + 1")


def around(points: list[Point], shift: list[float]) -> list[Point]:
    """The polygon whose side lines are those of `points`, moved outwards by the given distances."""
    n, lines = len(points), []
    for i in range(n):
        p, q = points[i], points[(i + 1) % n]
        e = minus(q, p)
        size = sqrt(e[0] ** 2 + e[1] ** 2)
        u = (e[1] / size * shift[i], -e[0] / size * shift[i])
        lines.append(((p[0] + u[0], p[1] + u[1]), (q[0] + u[0], q[1] + u[1])))
    return [meet(*lines[i - 1], *lines[i]) for i in range(n)]


def section_outside(change: str = "") -> None:
    """Sections 9 and 10."""
    rng = random.Random(6)
    for case in range(300):
        n = rng.randint(5, 9)
        points = convex_polygon(rng, n)
        ears, e = ears_and_edges(points)
        lengths = [sqrt(x * x + y * y) for x, y in e]
        turns = [atan2(det(e[i - 1], e[i]), e[i - 1][0] * e[i][0] + e[i - 1][1] * e[i][1]) for i in range(n)]
        over = [triangle_over(points, i) for i in range(n)]
        kappa = [2 * det(e[i - 1], e[(i + 1) % n]) / (4 * ears[i] * ears[(i + 1) % n]) for i in range(n)]
        for i in range(n):
            need(close(1 / over[i], max(kappa[i], 0), max(map(abs, kappa))), "section 9, 1/T_i = max(kappa_i, 0)")
        z = [rng.gauss(0, 1) for _ in range(n)]
        z = [x - sum(z) / n for x in z]
        eta = [x / w for x, w in zip(z, lengths, strict=True)]
        s = 0.1 * min(min(lengths), 1) * min(sin(t) for t in turns) / max(map(abs, eta))
        areas = [area(around(points, [q * x for x in eta])) for q in (s, -s, 0)]
        second = (areas[0] + areas[1] - 2 * areas[2]) / s**2  # this is 2q
        cot = [1 / tan(t) for t in turns]
        formula = sum(2 * eta[i - 1] * eta[i] / sin(turns[i]) - (cot[i] + cot[(i + 1) % n]) * eta[i] ** 2 for i in range(n))
        if change == "one cotangent":
            formula += cot[0] * eta[0] ** 2
        size = sum(abs(eta[i - 1] * eta[i] / sin(turns[i])) + (abs(cot[i]) + abs(cot[(i + 1) % n])) * eta[i] ** 2 for i in range(n))
        need(abs(second - formula) < 1e-6 * size + 1e-12 / s**2, "section 9, the area of the moved polygon")
        need(abs(areas[0] - areas[1]) < 1e-9, "section 9, the area does not change to first order")
        right = 2 * sum(z[i - 1] * z[i] / ears[i] for i in range(n))
        if change == "factor 3":
            right *= 1.5
        need(sum(k * x * x for k, x in zip(kappa, z, strict=True)) >= right - 1e-7 * (1 + abs(right)), "Lemma 8")
        need(sum(1 / t for t in over) >= n / (outer(n) * area(points)) * (1 - 1e-9), "Lemma 9")
        need(min(over) <= outer(n) * area(points) * (1 + 1e-9), "Theorem 3 (a), upper bound for k = 1")
        if case < 120:
            points = convex_polygon(rng, 9)
            over = [triangle_over(points, i) for i in range(9)]
            best = min(over[i] + over[j] for i, j in combinations(range(9), 2) if j - i not in (1, 8))
            need(best <= 2 * outer(9) * area(points) * (1 + 1e-9), "Theorem 3 (a), upper bound for n = 9, k = 2")
    for n in range(5, 60):
        need(close(outer(n), tan(pi / n) * tan(2 * pi / n) / n, 0) and close(outer(n), eps(n) / (2 * cos(2 * pi / n)), 0), "(7)")

    def c(x: float) -> float:
        return tan(pi / x) * tan(2 * pi / x) / x

    for n in [*range(9, 400), 1000, 5000]:
        for k in range(2, (n + 1) // 5 + 1):
            s = (k - (k - 1) * c(n - 1) / c(n)) / (1 + (k - 1) * c(n - 1))
            need(2 * k / n <= s < 1, "Lemma 10")
            need(close((1 + s * c(n)) * (1 + (k - 1) * c(n - 1)), 1 + k * c(n)), "section 10, definition of s")
        if n >= 40:
            m = n - 1
            h = 3 / m - 3 / (2 * m * m) + 35 / m**3
            delta = c(n - 1) / c(n) - 1
            need(log(1 + delta) <= h < 3 / m and delta <= 3 / m + 3 / m**2 + 40 / m**3 and c(m) <= 20 / m**3, "section 10, estimates for n >= 40")
            need(4 / 5 - 42 / 5 / m - 8 / m**2 > 0, "section 10, last line")
            real = (n + 1) / 5
            left, right = n * (1 - (real - 1) * delta), 2 * real * (1 + (real - 1) * c(m))
            need(left >= 2 * m / 5 + 8 / 5 - 34 / 5 / m - 8 / m**2 and right <= 2 * m / 5 + 4 / 5 + 8 / 5 / m, "section 10, the two sides of (8)")
    u = 2 * pi / 39
    need(0.842 < (u / sin(u) + 2 * u / sin(2 * u) - 2) / u**2 < 0.843 and 4 * pi**2 * 0.843 < 34, "section 10, the derivative")
    for x in (5.0, 9.0, 40.0, 300.0):
        u = 2 * pi / x
        need(abs(-(log(c(x + 1e-4)) - log(c(x - 1e-4))) / 2e-4 - (1 + u / sin(u) + 2 * u / sin(2 * u)) / x) < 1e-5, "section 10, formula for the derivative")


def normals_area(angles: list[float], n: int) -> float:
    """Area of the polygon with these outer normals whose sides touch the regular n-gon of inradius 1; infinity if it is not bounded."""
    angles = sorted(a % (2 * pi) for a in angles)
    gaps = [(angles[(i + 1) % len(angles)] - a) % (2 * pi) for i, a in enumerate(angles)]
    if max(gaps) >= pi - 1e-9 or min(gaps) < 1e-6:
        return float("inf")
    corners = [(cos(pi * (2 * i + 1) / n) / cos(pi / n), sin(pi * (2 * i + 1) / n) / cos(pi / n)) for i in range(n)]
    support = [max(x * cos(a) + y * sin(a) for x, y in corners) for a in angles]
    points = []
    for i, a in enumerate(angles):
        b, h, w = angles[i - 1], support[i], support[i - 1]
        points.append(((w * sin(a) - h * sin(b)) / sin(a - b), (h * cos(b) - w * cos(a)) / sin(a - b)))
    if any(det(minus(points[(i + 1) % len(points)], points[i]), (cos(a), sin(a))) > 1e-9 for i, a in enumerate(angles)):
        return float("inf")
    return area(points)


def section_around(change: str = "") -> None:
    """Section 11, with the regular n-gon of inradius 1; its normals have the angles 2 pi i/n."""
    rng = random.Random(7)
    for n, k in ((8, 1), (9, 1), (9, 2), (11, 2), (12, 3), (13, 4)):
        tau = (n - 2 * k) * tan(pi / n) + k * tan(2 * pi / n)
        whole = area(regular(n)) / cos(pi / n) ** 2
        need(close(whole, n * tan(pi / n)) and close(tau, whole * (1 + k * outer(n))) and tau < 2 + pi / 2, "section 11, tau")
        if change == "larger value":
            tau *= 1.001
        flush = min(normals_area([2 * pi * i / n for i in chosen], n) for chosen in combinations(range(n), n - k))
        need(close(flush, tau), "Lemma 11, case (a)")
        for _ in range(400):
            size = rng.choice((0.01, 0.1, 0.5))
            chosen = rng.sample(range(n), n - k)
            need(normals_area([2 * pi * i / n + size * rng.gauss(0, 1) for i in chosen], n) >= tau - 1e-9, "Lemma 11 on random polygons")
    for step in range(100):
        psi = pi + step * pi / 100
        need(2 * tan(psi / 4) + pi - psi / 2 >= 2 + pi / 2 - 1e-12, "Lemma 11, case (c)")

    def value(n: int, k: float) -> float:
        return n * tan(pi / n) * (1 + k * outer(n))

    for number, (low, high) in ((value(9, 2), (3.498, 3.4981)), (value(8, 1), (3.4852, 3.4853)), (value(6, 1), (4.041, 4.042)), (value(7, 1), (3.661, 3.662)), (value(10, 4), (3.5555, 3.5565))):
        need(low < number < high, "section 11, numbers")
    need(all(value(n, (n + 1) / 5) >= value(n + 1, (n + 2) / 5) for n in range(9, 300)) and all(value(n, 1) >= value(n + 1, 1) for n in range(8, 300)), "section 11, tau decreases")
    for n in range(11, 300):
        for k in range(2, (n - 1) // 2 + 1):
            if n <= 3 * k - 2:
                need(value(n - 1, k - 1) < 2 + pi / 2, "Theorem 3 (b), the condition")
                need((k - 1) * outer(n - 1) > k * outer(n), "Theorem 3 (b), the comparison")


SECTIONS = {
    "cube roots of the ears": (section_ears, ["index in (3)", "smaller constant"]),
    "sets without neighbours": (section_sets, ["half a set"]),
    "Theorem 1": (section_inside, ["too few corners"]),
    "Theorem 2 (a)": (section_range, ["one more"]),
    "Theorem 2 (b)": (section_polygons, ["larger margin"]),
    "one defect": (section_defect, ["larger ears"]),
    "Theorem 2 (c)": (section_limit, ["wrong delta"]),
    "outside": (section_outside, ["factor 3", "one cotangent"]),
    "outside, regular polygons": (section_around, ["larger value"]),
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
