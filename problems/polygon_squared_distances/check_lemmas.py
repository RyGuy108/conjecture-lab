"""Test the steps of PROOF.md on examples, from the definitions.

Run from the repo root: uv run python problems/polygon_squared_distances/check_lemmas.py [--self-test]

This proves nothing; it looks for mistakes. --self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import math
import random
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.polygon_squared_distances import search

Point = tuple[float, float]
TINY = 1e-9


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def spread(points: list[Point]) -> float:
    """S: the sum of squared distances from the centroid."""
    n = len(points)
    gx, gy = sum(p[0] for p in points) / n, sum(p[1] for p in points) / n
    return sum((x - gx) ** 2 + (y - gy) ** 2 for x, y in points)


def perimeter(points: list[Point]) -> float:
    return sum(math.dist(p, q) for p, q in zip(points, [*points[1:], points[0]], strict=True))


def random_convex(rng: random.Random, k: int) -> list[Point]:
    """Strictly convex k-gon: random sides with sum 0, sorted by direction."""
    while True:
        sides = [(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(k)]
        mx, my = sum(s[0] for s in sides) / k, sum(s[1] for s in sides) / k
        sides = sorted(((x - mx, y - my) for x, y in sides), key=lambda s: math.atan2(s[1], s[0]))
        points, x, y = [], 0.0, 0.0
        for dx, dy in sides:
            x, y = x + dx, y + dy
            points.append((x, y))
        turns = [a[0] * b[1] - a[1] * b[0] for a, b in zip(sides, [*sides[1:], sides[0]], strict=True)]
        if min(turns) > 1e-3:
            return points


def section_2(change: str = "") -> None:
    """Three corners: S, the bound (3) and its least value, in exact arithmetic (y enters only through y^2)."""
    rng = random.Random(1)
    for _ in range(4000):
        n = rng.randint(3, 12)
        c = Fraction(rng.randint(1, 499), 1000)
        rest = 1 - c
        u = rest * Fraction(rng.randint(0, 1000), 1000)
        t1, t2 = (c + u) / 2, (c - u) / 2
        x = Fraction(rng.randint(-1000, 1000), 1000)
        a, b = t1 - x, t2 + x
        yy = (rest**2 - c**2) * (1 - u**2 / rest**2) / 4
        # the corner (x, y) has distance sum `rest` from (-a, 0) and (b, 0): (rest^2 + p - q)^2 = 4 rest^2 p with p, q the squared distances
        p, q = t1**2 + yy, t2**2 + yy
        need((rest**2 + p - q) ** 2 == 4 * rest**2 * p, "section 2: ellipse")
        share = Fraction(rng.randint(0, 1000), 1000)  # d = share * y
        total = a**2 + b**2 + x**2 + ((n - 1) * share**2 + (1 - share) ** 2) * yy
        inner = 1 if change == "no extra points" else 1 - Fraction(1, n)
        bound = c**2 / 2 + u**2 / 6 + inner * (1 - 2 * c) * (1 - u**2 / rest**2) / 4
        need(total >= bound, "(3)")
        need(bound >= (1 - Fraction(1, n**2)) / 8, "least value of (3)")
        c, share = Fraction(n - 1, 2 * n), Fraction(1, n)
        yy = (1 - 2 * c) / 4
        least = c**2 / 2 + ((n - 1) * share**2 + (1 - share) ** 2) * yy
        need(least == (1 - Fraction(1, n**2)) / 8, "value at the limit triangle")


def section_3(change: str = "") -> None:
    """Derivatives of F and P, and the split of P into terms, against difference quotients."""
    rng = random.Random(2)

    def big_f(v: list[Point], z: Point, m: int) -> float:
        (ax, ay), (bx, by) = v[0], v[1]
        h = ((bx - ax) * (z[1] - ay) - (by - ay) * (z[0] - ax)) / math.dist(v[0], v[1])
        return sum(math.dist(p, z) ** 2 for p in v) + m * h * h

    for _ in range(300):
        k, m = rng.randint(3, 7), rng.randint(0, 4)
        v = random_convex(rng, k)
        # move v_1 v_2 to the horizontal axis, with the foot of z at the origin
        angle = math.atan2(v[1][1] - v[0][1], v[1][0] - v[0][0])
        v = [(x * math.cos(angle) + y * math.sin(angle), y * math.cos(angle) - x * math.sin(angle)) for x, y in v]
        t = rng.uniform(0.2, 0.8)
        hx, hy = v[0][0] + t * (v[1][0] - v[0][0]), v[0][1]
        v = [(x - hx, y - hy) for x, y in v]
        a, b, d = -v[0][0], v[1][0], rng.uniform(0.01, 1)
        z, c = (0.0, d), a + b
        angles = []
        for j in range(k):
            p, q = v[j - 1], v[(j + 1) % k]
            angles.append(math.acos(sum((p[i] - v[j][i]) * (q[i] - v[j][i]) for i in (0, 1)) / math.dist(p, v[j]) / math.dist(q, v[j])))
        c1, s1, c2, s2 = math.cos(angles[0]), math.sin(angles[0]), math.cos(angles[1]), math.sin(angles[1])
        lever = a if change == "lever" else b
        other = b if change == "lever" else a
        expect_f = {0: (-2 * a, -2 * d - 2 * m * d * lever / c), 1: (2 * b, -2 * d - 2 * m * d * other / c)}
        expect_p = {0: (-1 - c1, -s1), 1: (1 + c2, -s2)}
        for j in range(k):
            for i in (0, 1):
                step = 1e-6
                up = [tuple(x + step * (jj == j and ii == i) for ii, x in enumerate(p)) for jj, p in enumerate(v)]
                down = [tuple(x - step * (jj == j and ii == i) for ii, x in enumerate(p)) for jj, p in enumerate(v)]
                slope_f = (big_f(up, z, m) - big_f(down, z, m)) / (2 * step)
                slope_p = (perimeter(up) - perimeter(down)) / (2 * step)
                if j < 2:
                    need(abs(slope_f - expect_f[j][i]) < 1e-5 * (1 + abs(slope_f)), "derivative of F")
                    need(abs(slope_p - expect_p[j][i]) < 1e-4, "derivative of P")
                else:
                    need(abs(slope_f - 2 * (v[j][i] - z[i])) < 1e-5 * (1 + abs(slope_f)), "derivative of F")
        # the distance of z from the side v_k v_1, used in (7)
        (px, py), (qx, qy) = v[-1], v[0]
        dist = ((qx - px) * (z[1] - py) - (qy - py) * (z[0] - px)) / math.dist(v[-1], v[0])
        need(abs(dist - (a * s1 - d * c1)) < 1e-7, "distance used in (7)")
        need(abs((1 + c1) ** 2 / 2 + s1**2 / 2 - 1 - c1) < TINY, "term of v_1 in P")


def section_4(change: str = "") -> None:
    """(9) and the case lists for m = 0 and m > 0 on a grid of f."""
    top = math.pi if change == "large f" else math.pi / 2
    h = [(1 - math.cos(math.pi * i / 600)) * 600 / (math.pi * i) for i in range(1, 601)]
    need(all(h[i] <= h[j] + TINY for i in range(int(600 * top / math.pi)) for j in range(i, 600)), "(9)")
    for k in range(4, 40):
        for p in range(k + 1):
            # m = 0: p (pi - f) + (k - p) f = 2 pi
            f = None if k == 2 * p else (2 - p) * math.pi / (k - 2 * p)
            values = [f] if f is not None else ([math.pi * i / 100 for i in range(1, 51)] if p == 2 else [])
            for x in values:
                if TINY < x < math.pi / 2 - TINY or (p == 0 and abs(x - math.pi / 2) < TINY):
                    need(p <= 2, "m = 0, p >= 3")
                    need(p * (1 + math.cos(x)) + (k - p) * (1 - math.cos(x)) <= 4 + TINY, "m = 0")
        big_m = k - 2
        for p, i in product(range(big_m + 1), range(1, 401)):
            f = math.pi / 2 * i / 400
            total = p * (math.pi - f) + (big_m - p) * f
            if total >= 2 * math.pi - TINY or (p and i == 400):
                continue
            left = p * (1 + math.cos(f)) + (big_m - p) * (1 - math.cos(f))
            holds = left <= 2 - 2 * math.cos(total / 2) + TINY
            if p <= 2:
                need(holds, "(10)")
            else:
                x = math.pi - f
                need(p == 3 and big_m == 3 and math.pi / 2 < x < 2 * math.pi / 3 + TINY, "p >= 3")
                need(math.sin(x) > math.sin(3 * x / 2), "p = 3")


def section_all(change: str = "") -> None:
    """The bound itself on random members of D, by descent, and near the limit."""
    rng = random.Random(3)
    factor = 1.001 if change == "larger constant" else 1.0
    for _ in range(3000):
        k = rng.randint(3, 8)
        v = random_convex(rng, k)
        extra = []
        for _ in range(rng.randint(0, 6)):
            j, t = rng.randrange(k), rng.random()
            extra.append(tuple(v[j][i] + t * (v[(j + 1) % k][i] - v[j][i]) for i in (0, 1)))
        n = k + len(extra)
        need(spread([*v, *extra]) >= factor * (1 - 1 / n**2) / 8 * perimeter(v) ** 2 - TINY, "(2)")
    for n in range(3, 13):
        v = [(x / search.UNIT, y / search.UNIT) for x, y in search.polygon(n)]
        for _ in range(100):
            w = [(x + rng.gauss(0, 1e-4), y + rng.gauss(0, 1e-4)) for x, y in v]
            # moved points may leave the convex position, but the bound with the perimeter of the hull still holds up to this size
            need(spread(w) >= factor * (1 - 1 / n**2) / 8 * perimeter([w[0], w[-2], w[-1]]) ** 2 * (1 - 1e-4), "(2) near the limit")


def section_5(change: str = "") -> None:
    """Theorem 2 on random closed polygons, its count on a line, and its examples."""
    rng = random.Random(4)
    for n in range(3, 12):
        part = n if change == "angle" else 2 * n
        t = 1 / 4 if n % 2 == 0 else 1 / (4 * math.cos(math.pi / part) ** 2)
        s = n / 4 if n % 2 == 0 else (n + 1) / 4
        star = [(math.cos(i * math.pi * (n - 1) / n), math.sin(i * math.pi * (n - 1) / n)) for i in range(n)]
        two = [(float(i % 2), 0.0) for i in range(n)]
        best = two if n % 2 == 0 else star
        need(abs(n * spread(best) / perimeter(best) ** 2 - 1 / (4 * math.cos(math.pi * (n % 2) / (2 * n)) ** 2)) < TINY, "example for t")
        need(n * spread(best) >= t * perimeter(best) ** 2 - TINY, "t on its example")
        need(abs(sum(math.dist(p, q) for i, p in enumerate(two) for q in two[:i]) - s * perimeter(two)) < TINY, "example for s")
        for _ in range(200):
            v = [(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(n)]
            need(n * spread(v) >= t * perimeter(v) ** 2, "t")
            need(sum(math.dist(p, q) for i, p in enumerate(v) for q in v[:i]) >= s * perimeter(v), "s")
    for n in range(3, 11):
        for left in product((0, 1), repeat=n):
            j = sum(left)
            sides = sum(left[i] != left[i - 1] for i in range(n))
            need(sides <= 2 * min(j, n - j) and 4 * j * (n - j) >= (n + n % 2) * sides, "count on a line")


SECTIONS = {
    "section 2": (section_2, ["no extra points"]),
    "section 3": (section_3, ["lever"]),
    "section 4": (section_4, ["large f"]),
    "theorem 1": (section_all, ["larger constant"]),
    "section 5": (section_5, ["angle"]),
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
