"""Test the steps of PROOF.md on examples, from the definitions.

Run from the repo root: uv run python problems/one_interior_lattice_point/check_lemmas.py [--self-test]

This proves nothing; it looks for mistakes. --self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import math
import random
import sys
from itertools import combinations, pairwise, product

Point = tuple[float, float]
TINY = 1e-9
W0 = math.sqrt(4 + math.sqrt(3))
W_MAX = 1 + math.sqrt(2)
C = 2 / 3 * (2 - math.sqrt(3)) * W0
RHO = 0.80307
SIXTY = math.pi / 3


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def dot(p: Point, q: Point) -> float:
    return p[0] * q[0] + p[1] * q[1]


def cross(p: Point, q: Point) -> float:
    return p[0] * q[1] - p[1] * q[0]


def minus(p: Point, q: Point) -> Point:
    return p[0] - q[0], p[1] - q[1]


def mean(weights: list[float], points: list[Point]) -> Point:
    return sum(a * p[0] for a, p in zip(weights, points, strict=True)), sum(a * p[1] for a, p in zip(weights, points, strict=True))


def hull(points: list[Point]) -> list[Point]:
    """Corners in counterclockwise order."""
    points = sorted(set(points))
    chains = []
    for order in (points, points[::-1]):
        chain: list[Point] = []
        for p in order:
            while len(chain) > 1 and cross(minus(chain[-1], chain[-2]), minus(p, chain[-1])) <= 1e-12:
                chain.pop()
            chain.append(p)
        chains.append(chain[:-1])
    return chains[0] + chains[1]


def sides(k: list[Point]) -> list[tuple[Point, float]]:
    """(outer unit normal, level) of each side of a polygon with counterclockwise corners."""
    out = []
    for p, q in pairwise([*k, k[0]]):
        length = math.dist(p, q)
        u = ((q[1] - p[1]) / length, (p[0] - q[0]) / length)
        out.append((u, dot(u, p)))
    return out


def width(k: list[Point]) -> float:
    return min(level - min(dot(u, p) for p in k) for u, level in sides(k))


def solve(rows: list[tuple[Point, float]]) -> tuple[Point, float] | None:
    """(z, r) with r = level - u.z for three sides, if the normals have 0 inside their hull."""
    (a, p), (b, q), (c, s) = rows
    if min(cross(a, b), cross(b, c), cross(c, a)) <= 1e-9:
        return None
    la, lb, lc = cross(b, c), cross(c, a), cross(a, b)
    total = la + lb + lc
    r = (la * p + lb * q + lc * s) / total
    det = cross(a, b)
    z = (((p - r) * b[1] - (q - r) * a[1]) / det, ((q - r) * a[0] - (p - r) * b[0]) / det)
    return z, r


def incircle(k: list[Point]) -> tuple[Point, float, list[tuple[Point, float]]] | None:
    """Centre, radius and the three touching sides of the largest disc; None if two parallel sides decide. Checked against the definition."""
    rows = sides(k)
    for three in combinations(rows, 3):
        found = solve(list(three))
        if found and all(level - dot(u, found[0]) >= found[1] - 1e-9 for u, level in rows):
            return found[0], found[1], list(three)
    return None


def smallest_circle(k: list[Point]) -> tuple[float, list[Point]]:
    """Radius of the smallest enclosing circle and the two or three corners that decide it."""
    best = (math.inf, [])
    for p, q in combinations(k, 2):
        z = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        rad = math.dist(p, q) / 2
        if rad < best[0] and all(math.dist(z, x) <= rad + 1e-9 for x in k):
            best = (rad, [p, q])
    for p, q, s in combinations(k, 3):
        b, c = minus(q, p), minus(s, p)
        d = 2 * cross(b, c)
        if abs(d) < 1e-9:
            continue
        z = (p[0] + (c[1] * dot(b, b) - b[1] * dot(c, c)) / d, p[1] + (b[0] * dot(c, c) - c[0] * dot(b, b)) / d)
        rad = math.dist(z, p)
        if rad < best[0] - 1e-9 and all(math.dist(z, x) <= rad + 1e-9 for x in k):
            best = (rad, [p, q, s])
    return best


def diameter(k: list[Point]) -> float:
    return max(math.dist(p, q) for p, q in combinations(k, 2))


def interior_lattice_points(k: list[Point], slack: float = 1e-12) -> list[Point]:
    rows = sides(k)
    xs, ys = [p[0] for p in k], [p[1] for p in k]
    box = product(range(math.floor(min(xs)), math.ceil(max(xs)) + 1), range(math.floor(min(ys)), math.ceil(max(ys)) + 1))
    return [p for p in box if all(level - dot(u, p) > slack for u, level in rows)]


def triangle(normals: list[Point], levels: list[float]) -> list[Point]:
    """The corner i is opposite side i."""
    out = []
    for i in range(3):
        a, b, p, q = normals[(i + 1) % 3], normals[(i + 2) % 3], levels[(i + 1) % 3], levels[(i + 2) % 3]
        det = cross(a, b)
        out.append(((p * b[1] - q * a[1]) / det, (q * a[0] - p * b[0]) / det))
    return out


def regular(angle: float) -> list[Point]:
    return [(math.cos(angle + 2 * SIXTY * i), math.sin(angle + 2 * SIXTY * i)) for i in range(3)]


POINTS_CAB = [(-1.0, 0.0), (-1.0, -1.0), (0.0, 1.0)]


def best_triangle(change: str = "") -> list[Point]:
    u = (-(1 + 2 * math.sqrt(3)) / 2 / W0, math.sqrt(3) / 2 / W0)
    normals = regular(math.atan2(u[1], u[0]) + (0.05 if change else 0.0))
    return triangle(normals, [dot(v, p) for v, p in zip(normals, POINTS_CAB, strict=True)])


def section_1(change: str = "") -> None:
    k = best_triangle(change)
    need(abs(width(k) - W0) < 1e-9, "altitude of E*")
    need([tuple(map(int, p)) for p in interior_lattice_points(k, 1e-9)] == [(0, 0)], "interior lattice points of E*")
    for p, q in zip(k, [(1.31927, -0.64120), (-0.41277, 1.51349), (-1.41277, -1.06385)], strict=True):
        need(math.dist(p, q) < 2e-5, "corners of E*")
    r = incircle(k)[1]
    need(abs(width(k) - 2 * r - W0 / 3) < 1e-9 and abs(2 * smallest_circle(k)[0] - diameter(k) - C) < 1e-9, "values for E*")
    need(W0 / 3 > math.sqrt(2) / 12 * (5 + math.sqrt(3)) and C > math.sqrt(2) * (7 / 6 - math.sqrt(3) / 2), "larger than conjectured")
    for (u, level), i in zip(sides(k), (2, 0, 1), strict=True):  # sides of the hull order: from corner 0 to 1 is side 2, and so on
        p = POINTS_CAB[i]
        need(abs(dot(u, p) - level) < 1e-9, "a lattice point on each side")
        need(min(math.dist(p, x) for x in k) > 0.1, "and not at a corner")
    outside = [max(dot(u, p) - level for u, level in sides(k)) for p in [(-1, 1), (0, -1), (1, 0), (1, -1), (1, 1)]]
    need(min(outside) > 0.1, "the other five points")


def h(v: float) -> float:
    return (1 - math.sin(v)) / (2 * math.sin(v) ** 2 * math.cos(v))


def random_polygon(rng: random.Random) -> list[Point]:
    n = rng.randint(3, 8)
    if rng.random() < 0.4:  # close to an equilateral triangle
        eps = rng.choice([0.01, 0.1, 0.3])
        return hull([(math.cos(2 * SIXTY * i) + rng.gauss(0, eps), math.sin(2 * SIXTY * i) + rng.gauss(0, eps)) for i in range(3)])
    return hull([(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(n)])


def section_2(change: str = "") -> None:
    """Lemma 1 with (1), (2), (3), and Lemma 2 with (5)."""
    rng = random.Random(1)
    tested = 0
    for _ in range(3000):
        k = random_polygon(rng)
        w, d = width(k), diameter(k)
        rad, touching = smallest_circle(k)
        need(2 * rad - d <= (2 / 3 * (2 - math.sqrt(3)) - (0.01 if change == "radius" else 0)) * w + TINY, "2R - d in Lemma 1")
        found = incircle(k)
        if found:
            _, r, rows = found
            need(w <= 3 * r + TINY, "w <= 3r")
            t = triangle([u for u, _ in rows], [level for _, level in rows])
            heights = [rows[i][1] - dot(rows[i][0], t[i]) for i in range(3)]
            deepest = [max(rows[i][1] - dot(rows[i][0], p) for p in k) for i in range(3)]
            need(min(heights) >= w - TINY and min(deepest) >= w - TINY, "(1)")
            need(abs(w / r - sum(w / x for x in heights)) < 1e-6 * w / r, "(2)")
            lengths = [math.dist(t[(i + 1) % 3], t[(i + 2) % 3]) for i in range(3)]
            need(abs(lengths[0] * heights[0] - lengths[1] * heights[1]) < 1e-6 * lengths[0] * heights[0], "sides proportional to 1/H")
        if len(touching) == 3:
            tested += 1
            a, b, c = sorted(math.dist(p, q) for p, q in combinations(touching, 2))
            v = math.acos((a * a + b * b - c * c) / (2 * a * b))
            need(SIXTY - TINY <= v <= math.pi / 2 + 1e-6 and c <= d + TINY, "set-up B")
            need(w >= 4 * rad * math.sin(v) ** 2 * math.cos(v) - TINY and (2 * rad - d) <= w * h(v) + 1e-7, "(3)")
    need(tested > 500, "too few examples for (3)")
    steps = [SIXTY + (math.pi / 6 - 1e-3) * i / 4000 for i in range(4001)]
    need(all(h(x) > h(y) for x, y in pairwise(steps)), "h is decreasing")
    for v in steps[:-1]:
        slope = -math.tan(math.pi / 4 + v / 2) - 2 / math.tan(v) + math.tan(v)
        step = 1e-6
        need(abs((math.log(h(v + step)) - math.log(h(v - step))) / (2 * step) - slope) < 1e-3 * abs(slope), "derivative of log h")
    for _ in range(300):
        g1, g2 = rng.uniform(0.2, 1.4), rng.uniform(0.2, 1.4)
        size, turn = rng.uniform(0.5, 2), rng.uniform(0, 7)
        l = [size * math.sin(g) for g in (g1, g2, math.pi - g1 - g2)]
        area = l[0] * l[1] * math.sin(math.pi - g1 - g2) / 2
        u = [(math.cos(turn + x), math.sin(turn + x)) for x in (0, g1 + g2, math.pi + g2)]
        # normals: the angle from u_1 to u_2 is 180 degrees minus the third angle, and so on
        need(max(abs(sum(x * y[i] for x, y in zip(l, u, strict=True))) for i in (0, 1)) < 1e-9, "sum l_i u_i = 0")
        p = [(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(3)]
        if change != "orientation" or cross(minus(p[1], p[0]), minus(p[2], p[0])) > 0:
            signed = cross(minus(p[1], p[0]), minus(p[2], p[0])) / 2
        else:
            signed = -cross(minus(p[1], p[0]), minus(p[2], p[0])) / 2
        d2 = [math.dist(p[(i + 1) % 3], p[(i + 2) % 3]) ** 2 for i in range(3)]
        right = sum((l[(i + 1) % 3] ** 2 + l[(i + 2) % 3] ** 2 - l[i] ** 2) * d2[i] for i in range(3)) / 2 + 8 * area * signed
        top = 0.0
        for j in range(720):
            co, si = math.cos(math.pi * j / 720), math.sin(math.pi * j / 720)
            top = max(top, sum(x * dot(v, (co * q[0] - si * q[1], si * q[0] + co * q[1])) for x, v, q in zip(l, u, p, strict=True)) ** 2)
        need(right * (1 - 2e-5) - 1e-9 <= top <= right + 1e-9, "(4)")
    for _ in range(2000):
        y = [rng.uniform(0.8, 1) for _ in range(3)]
        lc, la, lb = (x / sum(y) for x in y)
        f = math.sqrt((1 / 2) * (1 / 2 - lc) * (1 / 2 - la) * (1 / 2 - lb))
        need(f <= math.sqrt(3) / 36 + TINY, "area")
        first = ((lc**2 + la**2 - lb**2) * 1 + (lc**2 + lb**2 - la**2) * 2 + (la**2 + lb**2 - lc**2) * 5) / 2 + 4 * f
        need(first <= 2 * la**2 + 3 * lb**2 - lc**2 + math.sqrt(3) / 9 + TINY, "(5)")


def almost(rng: random.Random, q: float) -> tuple[list[Point], list[float], float, list[Point], list[float]]:
    """T of set-up A for w = W0 (1 + q) with w - 2r >= W0/3, incentre 0: corners, altitudes, r, normals, e. Side i is opposite corner i."""
    w = W0 * (1 + q)
    s = q / (2 / 3 + q) * rng.choice([1, rng.random()])
    cut = sorted([0, rng.random(), rng.random(), 1])
    e = [s * (y - x) for x, y in pairwise(cut)]
    if rng.random() < 0.3:
        e = rng.sample([s, 0.0, 0.0], 3)
    y = [1 - x for x in e]
    r = w / sum(y)
    g = [math.acos((y[(i + 1) % 3] ** 2 + y[(i + 2) % 3] ** 2 - y[i] ** 2) / (2 * y[(i + 1) % 3] * y[(i + 2) % 3])) for i in range(3)]
    turn = rng.uniform(0, 7)
    angles = [turn, turn + math.pi - g[2], turn + 2 * math.pi - g[2] - g[0]]
    normals = [(math.cos(x), math.sin(x)) for x in angles]
    return triangle(normals, [r] * 3), [w / x for x in y], r, normals, e


def section_3(change: str = "") -> None:
    """The numbers in Lemma 4 and at the start of section 4, on random T and A_i."""
    rng = random.Random(3)
    q_max = W_MAX / W0 - 1
    need(q_max < 0.00838 and q_max / (2 / 3 + q_max) < 0.01242, "q and s")
    weights = 0
    for _ in range(20000):
        t, heights, r, normals, e = almost(rng, rng.choice([q_max, rng.uniform(0, q_max)]))
        for i in range(3):
            need(abs(r - dot(normals[i], t[i]) - heights[i]) < 1e-9, "altitudes of T")
        need(abs(r - RHO) < 0.0051, "inradius")
        turn = math.atan2(normals[0][1], normals[0][0])
        regular_normals = regular(turn)
        apart = max(math.dist(x, y) for x, y in zip(normals, regular_normals, strict=True))
        need(apart < (0.01 if change == "angle" else 0.0149), "angles of T")
        need(max(heights) < 2.5 and max(math.dist(x, y) for x, y in combinations(t, 2)) < 2.86, "size of T")
        a = []
        for i in range(3):
            share, amount = rng.random(), e[i] * rng.choice([1, rng.random()])
            coordinates = [0.0, 0.0, 0.0]
            coordinates[i], coordinates[(i + 1) % 3], coordinates[(i + 2) % 3] = 1 - amount, amount * share, amount * (1 - share)
            a.append(mean(coordinates, t))
        big = [(-2 * RHO * u[0], -2 * RHO * u[1]) for u in regular_normals]
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            need(max(r - dot(normals[i], a[j]), r - dot(normals[i], a[k])) < 0.0313, "depth of A_j")
            rad, phi = 1.6 * math.sqrt(rng.random()), rng.uniform(0, 7)
            p = (rad * math.cos(phi), rad * math.sin(phi))
            need(abs((r - dot(normals[i], p)) - (RHO - dot(regular_normals[i], p))) < 0.029, "depths below E and T")
            n = regular_normals[i]
            along = 1 / 2 + (n[1] * p[0] - n[0] * p[1]) / (2 * math.sqrt(3) * RHO)
            edge = minus(big[j], big[k])
            need(abs(along - dot(minus(p, big[k]), edge) / dot(edge, edge)) < 1e-9, "(6)")
            if 0 < along <= 0.96:
                weights += 1
                v = (normals[i][1], -normals[i][0])
                g = dot(minus(p, a[k]), v) / dot(minus(a[j], a[k]), v)
                need(abs(g - along) < 0.09, "change of the weights")
    need(weights > 10000, "too few weights")


def section_4(change: str = "") -> None:
    """The chain to (8), and (9)."""
    rng = random.Random(4)
    q_max = W_MAX / W0 - 1
    for _ in range(20000):
        q = rng.uniform(0, q_max)
        t, heights, r, normals, e = almost(rng, q)
        l = [r / x for x in heights]
        a = []
        for i in range(3):
            share, coordinates = rng.random(), [0.0, 0.0, 0.0]
            coordinates[i], coordinates[(i + 1) % 3], coordinates[(i + 2) % 3] = 1 - e[i], e[i] * share, e[i] * (1 - share)
            a.append(mean(coordinates, t))
        total, gs = 0.0, [0.0, 0.0, 0.0]
        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            g, beyond = rng.uniform(-0.1, 1.1), rng.choice([0, rng.uniform(0, 0.3)])
            on_line = mean([g, 1 - g], [a[j], a[k]])
            p = (on_line[0] + beyond * normals[i][0], on_line[1] + beyond * normals[i][1])
            total += l[i] * dot(normals[i], p)
            gs[j], gs[k] = max(gs[j], g), max(gs[k], 1 - g)
        need(r - total <= r * sum(x * y for x, y in zip(gs, e, strict=True)) + 1e-9, "the chain before (8)")
        s = sum(e)
        ea, eb, ec = e
        right = 2 * (1 - ea) ** 2 + 3 * (1 - eb) ** 2 - (1 - ec) ** 2 + math.sqrt(3) / 9 * (3 - s) ** 2
        need(right <= W0**2 - 5.154 * ea - 7.154 * eb + 0.846 * ec + 3.2 * s**2 + 1e-12, "(8)")
        worst = (1.1 if change == "weight" else 0.99, 1.05, 0.45)
        x = sum(g * y for g, y in zip(worst, e, strict=True))
        left = (W0 * (1 + q) * (1 - x)) ** 2
        need(left >= W0**2 + 11.464 * q - 11.561 * x - 1e-12, "left side of (8)")
        need(left - right > 1.8 * q, "(9)")


def section_5(change: str = "") -> None:
    """The start of section 5, (10) and (11)."""
    rng = random.Random(5)
    need(W_MAX * h(SIXTY + 0.0028) < 0.42747 < C and abs(h(SIXTY) * W0 - C) < 1e-12, "bound for x")
    need(math.sin(SIXTY + 0.0028) / math.sin(SIXTY - 0.0056) < 1.0050, "ratio of the altitudes")
    need(W0 / 3 > 0.7980 and W_MAX * 1.0050 / 3 < 0.8089, "inradius of S")

    def big_n(a: float, b: float) -> tuple[float, float]:
        sa, sb, sc = math.sin(SIXTY + a), math.sin(SIXTY + b), math.sin(SIXTY - a - b)
        return 2 * sa**2 + 3 * sb**2 - sc**2 + 2 * sa * sb * sc, sa * sb * sc

    def f(a: float, b: float) -> float:
        n, p = big_n(a, b)
        return (1 - math.sin(SIXTY + max(a, b, -a - b))) * math.sqrt(n) / p

    need(abs(f(0, 0) - C) < 1e-12, "f at 60 degrees")
    for _ in range(20000):
        x = rng.uniform(1e-5, 0.0028)
        y = rng.uniform(-2 * x, x)
        a, b = rng.choice([(x, y), (y, x), (y, -x - y)])
        need(max(a, b, -a - b) <= x + 1e-15 and min(a, b, -a - b) >= -2 * x - 1e-15, "deviations")
        m = rng.uniform(0.02, 1)
        step = 1e-2
        aa, bb, cc = SIXTY + m * a, SIXTY + m * b, SIXTY - m * (a + b)
        v = max(aa, bb, cc)
        n, p = big_n(m * a, m * b)
        cots = a / math.tan(aa) + b / math.tan(bb) - (a + b) / math.tan(cc)
        prime = 2 * a * math.sin(2 * aa) + 3 * b * math.sin(2 * bb) + (a + b) * math.sin(2 * cc) + 2 * p * cots
        formula = -x * math.cos(v) / (1 - math.sin(v)) + prime / (2 * n) - cots
        slope = (math.log(f((m + step) * a, (m + step) * b)) - math.log(f((m - step) * a, (m - step) * b))) / (2 * step)
        need(abs(slope - formula) < 1e-3 * x, "(11)")
        need(formula < (-3.1 if change == "slope" else -2.9) * x and 4.27 < n < 4.33, "bound for (11)")
        need(f(a, b) < C, "f < c")
    # (10): S from its angles, and points on or beyond its sides that form a triangle with squared sides 1, 2, 5
    for _ in range(3000):
        angles = [SIXTY + rng.gauss(0, 0.05) for _ in range(2)]
        angles.append(math.pi - sum(angles))
        turn = rng.uniform(0, 7)
        co, si = math.cos(turn), math.sin(turn)
        q = [(co * x - si * y, si * x + co * y) for x, y in POINTS_CAB]  # order C, A, B
        gc, ga, gb = angles
        normals = [(1.0, 0.0), (math.cos(math.pi - gb), math.sin(math.pi - gb)), (math.cos(2 * math.pi - gb - gc), math.sin(2 * math.pi - gb - gc))]
        levels = [dot(u, p) - rng.choice([0, 0.1 * rng.random()]) for u, p in zip(normals, q, strict=True)]
        k = triangle(normals, levels)
        if levels[0] - dot(normals[0], k[0]) < 0.1:  # the three half-planes have no triangle in common
            continue
        circle = math.dist(k[1], k[2]) / math.sin(gc)
        sc, sa, sb = math.sin(gc), math.sin(ga), math.sin(gb)
        need(abs(math.dist(k[0], k[2]) - circle * sa) < 1e-9 * circle, "sides of S")
        p = sa * sb * sc
        need((circle * p) ** 2 <= 2 * sa**2 + 3 * sb**2 - sc**2 + 2 * p + 1e-9, "(10)")


def section_6(change: str = "") -> None:
    """Theorem 2 on random sets with one interior lattice point."""
    rng = random.Random(6)
    top_a = W0 / 3 - (0.005 if change else 0)
    tested, best = 0, 0.0
    base = best_triangle()
    for trial in range(12000):
        if trial % 2:
            eps = 10 ** rng.uniform(-4, -0.5)
            k = hull([(x + rng.gauss(0, eps), y + rng.gauss(0, eps)) for x, y in base])
        else:
            size = rng.uniform(0.8, 1.8)
            k = hull([(rng.random() + size * x, rng.random() + size * y) for x, y in random_polygon(rng)])
        if len(k) < 3:
            continue
        inside = interior_lattice_points(k)
        if not inside:
            continue
        if len(inside) > 1:  # push the sides back to the lattice points other than the one nearest to the mean
            gx, gy = sum(p[0] for p in k) / len(k), sum(p[1] for p in k) / len(k)
            keep = min(inside, key=lambda p: math.dist(p, (gx, gy)))
            factor = 1.0
            for p in inside:
                if p != keep:
                    o = (keep[0] - 0.0, keep[1] - 0.0)
                    factor = min(factor, max((dot(u, p) - dot(u, o)) / (level - dot(u, o)) for u, level in sides(k)))
            k = [(keep[0] + factor * (x - keep[0]), keep[1] + factor * (y - keep[1])) for x, y in k]
            inside = interior_lattice_points(k, 1e-9)
        if len(inside) != 1:
            continue
        tested += 1
        found = incircle(k)
        w = width(k)
        if found:
            best = max(best, w - 2 * found[1])
            need(w - 2 * found[1] <= top_a + 1e-7, "Theorem 2 (a)")
        need(2 * smallest_circle(k)[0] - diameter(k) <= C + 1e-7, "Theorem 2 (b)")
        need(w <= W_MAX + 1e-7, "Scott's theorem")
    need(tested > 5000 and best > 0.797, "too few examples, or none close to the bound")


SECTIONS = {
    "1": (section_1, "turned"),
    "2": (section_2, "radius"),
    "2, Lemma 2": (section_2, "orientation"),
    "3": (section_3, "angle"),
    "4": (section_4, "weight"),
    "5": (section_5, "slope"),
    "6": (section_6, "smaller bound"),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, change) in SECTIONS.items():
        if "--self-test" in args:
            try:
                section(change)
            except Wrong as error:
                print(f"section {name}: the wrong statement was noticed ({error})")
            else:
                print(f"section {name}: a wrong statement was not noticed", file=sys.stderr)
                return 1
        elif name != "2, Lemma 2":
            try:
                section()
            except Wrong as error:
                print(f"section {name}: {error}", file=sys.stderr)
                return 1
            print(f"section {name}: no mistake found")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
