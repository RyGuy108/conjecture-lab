"""Test the numbered statements of PROOF.md on small cases, each side computed from the definitions.

Run from the repo root:
    python3 problems/r_stable_second_hypersimplex/check_lemmas.py               # about 15 seconds
    python3 problems/r_stable_second_hypersimplex/check_lemmas.py --self-test   # wrong variants must be noticed

A path is stored as the list of its points (u, v). Every section goes through all objects of its size, except Lemma 6 in dimension 1 and 2, which
also uses random functions (seed fixed). The option --self-test runs each section with one detail changed and expects a failure.
"""

from __future__ import annotations

import random
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations, pairwise, product
from math import comb

Point = tuple[int, int]


class Wrong(Exception):
    pass


def need(condition: bool, what: str) -> None:
    if not condition:
        raise Wrong(what)


def distance(i: int, j: int, n: int) -> int:
    return min((i - j) % n, (j - i) % n)


def vertices(n: int, r: int) -> list[Point]:
    return [(i, j) for i, j in combinations(range(n), 2) if distance(i, j, n) >= r]


def dilate(n: int, r: int, m: int) -> set[tuple[int, ...]]:
    """All sums of m vertices e_i + e_j."""
    points = {(0,) * n}
    for _ in range(m):
        points = {tuple(x + (k in e) for k, x in enumerate(p)) for p in points for e in vertices(n, r)}
    return points


def below(p: Point, q: Point) -> bool:
    return p[0] <= q[0] and p[1] <= q[1]


def strictly(p: Point, q: Point) -> bool:
    return p[0] < q[0] and p[1] < q[1]


def centre(n: int, time: int) -> int:
    s = n // 2
    if (time - s) % 2 == 0:
        return s
    if n % 2:
        return s + 1
    return s + 1 if time % (2 * n) < n else s - 1


def closed_paths(n: int, r: int) -> list[tuple[int, ...]]:
    """The d-functions on the times 0, ..., 2n of the g-invariant paths in the strip."""
    found = []
    for start in range(r, n - r + 1):
        if start % 2 == 0:
            for steps in product((1, -1), repeat=n):
                d = [start]
                for step in (*steps, *(-s for s in steps)):
                    d.append(d[-1] + step)
                if all(r <= x <= n - r for x in d) and all(d[t + n] == n - d[t] for t in range(n + 1)):
                    found.append(tuple(d))
    return found


def away_times(d: tuple[int, ...], n: int, side: int = 1) -> tuple[int, ...]:
    """The times in 1, ..., n at which the closed path has an away corner."""
    out = []
    for t in range(1, n + 1):
        here, middle = d[t], centre(n, t)
        peak = d[t - 1] < here > d[t + 1]
        dip = d[t - 1] > here < d[t + 1]
        if (peak and side * (here - middle) > 0) or (dip and side * (here - middle) < 0):
            out.append(t)
    return tuple(out)


def point(time: int, d: int) -> Point:
    return (time - d) // 2, (time + d) // 2


# Lemma 1 and the description of mP by inequalities


def lemma_1(change: str = "") -> None:
    for n in range(3, 8):
        for r in range(1, (n - 1) // 2 + 1):
            for m in (1, 2, 3):
                points = dilate(n, r, m)
                bound = m - 1 if change == "window" else m
                box = {
                    x
                    for x in product(range(m + 1), repeat=n)
                    if sum(x) == 2 * m and all(sum(x[(j + t) % n] for t in range(r)) <= bound for j in range(n))
                }
                need(points == box, f"inequalities of mP, n = {n}, r = {r}, m = {m}")
                # chains: g-invariant multisets of comparable points of the strip, by their points with time in 0..n-1
                strip = [
                    (u, v)
                    for u in range(-n, n + 1)
                    for v in range(-n, 2 * n + 1)
                    if 0 <= u + v < n and r <= v - u <= n - r
                ]
                chains = 0

                def grow(chosen: list[Point], first: int, left: int) -> int:
                    if left == 0:
                        u, v = chosen[0]
                        return int(all(below(p, (v, u + n)) for p in chosen))
                    total = 0
                    for k in range(first, len(strip)):
                        p = strip[k]
                        if all(below(p, q) or below(q, p) for q in chosen):
                            total += grow(sorted([*chosen, p], key=sum), k, left - 1)
                    return total

                chains = grow([], 0, m)
                need(chains == len(points), f"Lemma 1, n = {n}, r = {r}, m = {m}: {chains}, {len(points)}")


# Lemma 2


def lemma_2(change: str = "") -> None:
    for n, r in ((5, 1), (6, 1), (7, 2), (8, 2), (9, 3), (9, 1)):
        for start in range(2 * n if n % 2 == 0 else 2):
            for a in range(r, n - r + 1):
                if (a - start) % 2:
                    continue
                by_end: dict[tuple[int, int], list[list[int]]] = {}
                level = [[a]]
                for length in range(1, 9):
                    level = [[*d, d[-1] + s] for d in level for s in (1, -1)]
                    for d in level:
                        if r <= d[-1] <= n - r:
                            by_end.setdefault((length, d[-1]), []).append(d)
                for (length, _), paths in by_end.items():
                    middle = [centre(n, start + t) for t in range(length + 1)]
                    low = [min(d[t] for d in paths) for t in range(length + 1)]
                    high = [max(d[t] for d in paths) for t in range(length + 1)]
                    clean = [
                        d
                        for d in paths
                        if not any(
                            (d[t - 1] < d[t] > d[t + 1] and d[t] > middle[t]) or (d[t - 1] > d[t] < d[t + 1] and d[t] < middle[t])
                            for t in range(1, length)
                        )
                    ]
                    median = [sorted(x)[1] for x in zip(low, middle, high, strict=True)]
                    if change == "low":
                        median = low
                    need(clean == [median], f"Lemma 2, n = {n}, r = {r}, start {start}, {a}")
                    need(all(r <= x <= n - r for x in median), "Lemma 2, walls")


# Lemmas 3, 4, 5 and Theorem A in the closed setting


def closed(change: str = "") -> None:
    for n in range(3, 13):
        for r in range(1, (n - 1) // 2 + 1):
            paths = closed_paths(n, r)
            faces = {}
            for d in paths:
                times = away_times(d, n, -1 if change == "side" else 1)
                corner = tuple(point(t, d[t]) for t in times)
                need(corner not in faces, f"Lemma 3, uniqueness, n = {n}, r = {r}")
                faces[corner] = d
            need(sum(1 for c in faces if not c) == 1, "Lemma 3, paths without away corners")

            # Lemma 5: phi on one period of the strip, with the times 1..n
            strip = [point(t, d) for t in range(1, n + 1) for d in range(r, n - r + 1) if (d - t) % 2 == 0]
            image = {}
            for u, v in strip:
                middle = centre(n, u + v)
                if v - u > middle:
                    image[u, v] = (u + 1, v)
                elif v - u < middle:
                    image[u, v] = (u, v + 1)
            inner = r if change == "inner" else r + 1
            target = {point(t, d) for t in range(2, n + 2) for d in range(inner, n - inner + 1) if (d - t) % 2 == 0}
            need(set(image.values()) == target and len(image) == len(target), f"Lemma 5, n = {n}, r = {r}")

            # Lemma 3: the corner sets are the sets whose images, with their translates, are ordered by <<
            def fits(p: Point, q: Point) -> bool:
                (a, b), (c, d) = image[p], image[q]
                if a + b > c + d:
                    a, b, c, d = c, d, a, b
                ahead = below if change == "weak" else strictly
                return (p == q or ahead((a, b), (c, d))) and strictly((c, d), (b, a + n))

            expected = {()}
            level: list[tuple[Point, ...]] = [()]
            order = sorted(image, key=lambda p: (sum(p), p))
            while level:
                level = [
                    (*c, p)
                    for c in level
                    for p in order
                    if (not c or order.index(p) > order.index(c[-1])) and all(fits(p, q) for q in (*c, p))
                ]
                expected.update(level)
            need(expected == set(faces), f"Lemma 3, n = {n}, r = {r}")

            # Lemma 4 and Theorem A
            number = Counter(len(c) for c in faces)
            if n <= 7:
                for m in range(4):
                    total = sum(comb(m - a + n - 1, n - 1) * k for a, k in number.items() if a <= m)
                    need(total == len(dilate(n, r, m)), f"Lemma 4, n = {n}, r = {r}, m = {m}")
            width = r if change == "width" else r + 1
            for i in range(n // 2 + 1):
                sets = [
                    s
                    for s in combinations(range(n), 2 * i)
                    if all(sum((j + t) % n in s for t in range(width)) <= i for j in range(n))
                ]
                need(len(sets) == number[i], f"Theorem A, n = {n}, r = {r}, i = {i}")
                if i > r:
                    need(number[i] == comb(n, 2 * i), "Corollary, i > r")
                if i == 1:
                    need(2 * number[1] == n * (n - 1 - 2 * r), "Corollary, i = 1")


# Lemma 6


def rounded(x: tuple[int, ...], y: tuple[int, ...]) -> tuple[tuple[int, ...], tuple[int, ...]]:
    return tuple((a + b) // 2 for a, b in zip(x, y, strict=True)), tuple(-(-(a + b) // 2) for a, b in zip(x, y, strict=True))


def lemma_6(change: str = "") -> None:
    rng = random.Random(1408)
    for size, side, rounds in ((1, 7, 400), (2, 3, 150)):
        cells = list(product(range(side), repeat=size))
        for _ in range(rounds):
            density = rng.randint(1, 4)
            f, g = (
                {x: Fraction(rng.randint(1, 9), rng.randint(1, 9)) for x in cells if rng.randint(0, density) == 0}
                for _ in range(2)
            )
            # h is random and k the smallest function that satisfies the condition
            h = {x: Fraction(rng.randint(1, 9), rng.randint(1, 9)) for x in cells}
            k: dict[tuple[int, ...], Fraction] = {}
            for x in f:
                for y in g:
                    low, high = rounded(x, y)
                    if change == "both down":
                        high = low
                    k[high] = max(k.get(high, Fraction(0)), f[x] * g[y] / h[low])
            used = {rounded(x, y)[0] for x in f for y in g}
            need(
                sum(f.values()) * sum(g.values()) <= sum(h[x] for x in used) * sum(k.values()),
                f"Lemma 6, dimension {size}",
            )
    # indicator functions of all pairs of subsets of {0, ..., 4}
    parts = [c for s in range(1, 6) for c in combinations(range(5), s)]
    for a, b in product(parts, repeat=2):
        low = {(x + y) // 2 for x in a for y in b}
        high = low if change == "both down" else {-(-(x + y) // 2) for x in a for y in b}
        need(len(a) * len(b) <= len(low) * len(high), "Lemma 6, sets")


# Theorem B: the sets K_i and the midpoints


def theorem_b(change: str = "") -> None:
    for n in range(3, 11):
        for r in range(1, (n - 1) // 2 + 1):
            layers: dict[int, set[tuple[int, ...]]] = {}
            for i in range(n // 2 + 2):
                layers[i] = set()
                for s in combinations(range(1, n + 1), 2 * i):
                    if all(sum((j + t) % n + 1 in s for t in range(r + 1)) <= i for j in range(n)):
                        layers[i].add(tuple(sum(e <= j for e in s) for j in range(n + 1)))
                        if i:  # no internal zeros
                            other = 1 if change == "neighbour" else i
                            rest = [e for k, e in enumerate(s) if k not in (0, other)]
                            need(
                                all(sum((j + t) % n + 1 in rest for t in range(r + 1)) <= i - 1 for j in range(n)),
                                f"Theorem B, removal, n = {n}, r = {r}",
                            )
            # K_i from its inequalities, for the smaller n
            if n <= 8:
                for i, layer in layers.items():
                    vectors = {
                        x
                        for steps in product((0, 1), repeat=n)
                        if sum(steps) == 2 * i
                        for x in [tuple(sum(steps[:j]) for j in range(n + 1))]
                        if all(
                            x[j + r + 1] - x[j] <= i if j + r + 1 <= n else x[j + r + 1 - n] - x[j] <= -i for j in range(n)
                        )
                    }
                    need(vectors == layer, f"Theorem B, K_i, n = {n}, r = {r}, i = {i}")
            gap = 2 if change == "gap" else 1
            for i in range(gap, n // 2 + 1):
                if i + 1 in layers:
                    for x in layers[i + 1]:
                        for y in layers[i - gap]:
                            low, high = rounded(x, y)
                            need(low in layers[i] and high in layers[i], f"Theorem B, midpoints, n = {n}, r = {r}, i = {i}")
                    need(len(layers[i + 1]) * len(layers[i - 1]) <= len(layers[i]) ** 2, "Theorem B")


# Theorem D and Theorem C


def open_paths(a: int, b: int, allowed) -> list[tuple[Point, ...]]:
    found = []

    def go(path: list[Point]) -> None:
        u, v = path[-1]
        if (u, v) == (a, b):
            found.append(tuple(path))
            return
        for q in ((u + 1, v), (u, v + 1)):
            if q[0] <= a and q[1] <= b and allowed(q):
                go([*path, q])

    go([(0, 0)])
    return found


def corners(path: tuple[Point, ...], middle: tuple[Point, ...]) -> tuple[Point, ...]:
    out = []
    for before, here, after in zip(path, path[1:], path[2:], strict=False):
        d = here[1] - here[0]
        m = middle[sum(here)]
        up, down = before[1] < here[1] and after[0] > here[0], before[0] < here[0] and after[1] > here[1]
        if (up and d > m[1] - m[0]) or (down and d < m[1] - m[0]):
            out.append(here)
    return tuple(out)


def log_concave(values: list[int]) -> bool:
    return min(values) > 0 and all(values[i - 1] * values[i + 1] <= values[i] ** 2 for i in range(1, len(values) - 1))


def by_size(faces: list[tuple[Point, ...]]) -> list[int]:
    number = Counter(len(c) for c in faces)
    return [number[i] for i in range(max(number) + 1)]


def theorem_d(change: str = "") -> None:
    rng = random.Random(2014)
    for a, b in ((2, 2), (3, 2), (2, 3), (3, 3), (4, 3), (3, 4), (4, 4), (5, 3)):
        every = open_paths(a, b, lambda q: True)
        height = {p: tuple(v - u for u, v in p) for p in every}
        triples = [
            (lo, mid, hi)
            for lo, mid, hi in product(every, repeat=3)
            if all(x <= y <= z for x, y, z in zip(height[lo], height[mid], height[hi], strict=True))
        ]
        for lo, mid, hi in triples if len(triples) <= 700 else rng.sample(triples, 700):
            between = [
                p for p in every if all(x <= y <= z for x, y, z in zip(height[lo], height[p], height[hi], strict=True))
            ]
            faces = [corners(p, mid) for p in between]
            need(len(set(faces)) == len(faces), "Lemma 3, open setting, uniqueness")
            points = {q for p in between for q in p} - set(mid)
            image = {
                (u, v): (u + 1, v) if v - u > mid[u + v][1] - mid[u + v][0] else (u, v + 1) for u, v in points
            }
            top = [max((v for x, v in hi if x == u - 1), default=0) for u in range(1, a + 1)]
            right = [max((x for x, y in lo if y == v - 1), default=0) for v in range(1, b + 1)]
            region = {
                (u, v)
                for u in range(1, a + 1)
                for v in range(1, b + 1)
                if (v < top[u - 1] if change == "wall" else v <= top[u - 1]) and u <= right[v - 1]
            }
            need(set(image.values()) == region and len(image) == len(region), "Theorem D, the set T")
            back = {q: p for p, q in image.items()}
            chains = [()]
            level: list[tuple[Point, ...]] = [()]
            while level:
                level = [(*c, q) for c in level for q in region if not c or strictly(c[-1], q)]
                chains += level
            need({tuple(back[q] for q in c) for c in chains} == set(faces), "Lemma 3, open setting")
            # the pairs of sets A, B and the inequalities between X and Y
            values = by_size(faces)
            for i in range(min(a, b) + 1):
                pairs = 0
                for one in combinations(range(1, a + 1), i):
                    x = [sum(e <= j for e in one) for j in range(a + 1)]
                    for two in combinations(range(1, b + 1), i):
                        y = [sum(e <= j for e in two) for j in range(b + 1)]
                        pairs += all(x[j] <= y[top[j - 1]] for j in range(1, a + 1)) and all(
                            y[j] <= x[right[j - 1]] for j in range(1, b + 1)
                        )
                need(pairs == (values[i] if i < len(values) else 0), "Theorem D, counting")
            need(log_concave(values), "Theorem D")


# The table of Example 4.7 in the source: the coefficients of I(G_{9,2,l}; x)
SOURCE_TABLE = {1: [1, 4, 3], 2: [1, 5, 5], **{x: [1, 6, 6] for x in range(3, 8)}, 8: [1, 7, 6], 9: [1, 8, 10]}


def region_polynomial(n: int, r: int, label: int, change: str = "") -> list[int]:
    a, b = n - r, r

    def allowed(q: Point) -> bool:
        x, y = q
        if not 0 <= x - y <= n - 2 * r:
            return False
        labels = []
        if x == y:
            labels.append((label + x - 1) % n + 1)
        if x - y == n - 2 * r:
            labels.append((label - r + y - 1) % n + 1)
        return all(k <= label + (change == "label") for k in labels)

    star = [(0, 0), (1, 0)]
    for t in range(r):
        star += [(t + 2, t), (t + 2, t + 1)]
    star += [(x, r) for x in range(r + 2, a + 1)]
    paths = open_paths(a, b, allowed)
    need(tuple(star) in paths, "Theorem C, the central path is in the region")
    faces = set()
    for p in paths:
        face = [
            here
            for before, here, after in zip(p, p[1:], p[2:], strict=False)
            if here[0] == here[1] or (before[0] < here[0] and after[1] > here[1] and here not in star)
        ]
        need(tuple(face) == corners(p, tuple(star)), "Theorem C, new faces are the away corners")
        faces.add(tuple(face))
    need(len(faces) == len(paths), "Theorem C, a path is fixed by its face")
    points = sorted({q for p in paths for q in p} - set(star), key=lambda q: (sum(q), q))
    together = {pair for f in faces for pair in combinations(f, 2)}
    values, level = [], [()]
    while level:
        values.append(len(level))
        level = [
            (*c, q)
            for c in level
            for q in points
            if (not c or points.index(q) > points.index(c[-1])) and all((p, q) in together for p in c)
        ]
    need(values == by_size(list(faces)), "Theorem C, independent sets are faces")
    return values


def theorem_c(change: str = "") -> None:
    for label, values in SOURCE_TABLE.items():
        need(region_polynomial(9, 2, label, change) == values, f"Example 4.7 of the source, l = {label}")
    for n in range(5, 14):
        for r in range(1, (n - 3) // 2 + 1):
            total = Counter()
            for label in range(1, n + 1):
                values = region_polynomial(n, r, label)
                need(log_concave(values), f"Theorem C, n = {n}, r = {r}, l = {label}")
                total.update(dict(enumerate(values)))
            # Proposition 4.6 of the source: the difference of the h*-polynomials for r and r + 1
            for i in range(n // 2):
                now, following = (
                    sum(
                        all(sum((j + t) % n in s for t in range(w + 1)) <= i + 1 for j in range(n))
                        for s in combinations(range(n), 2 * i + 2)
                    )
                    for w in (r, r + 1)
                )
                need(total[i] == now - following, f"Proposition 4.6 of the source, n = {n}, r = {r}")


SECTIONS = {
    "Lemma 1": (lemma_1, ["window"]),
    "Lemma 2": (lemma_2, ["low"]),
    "Lemmas 3 to 5, Theorem A": (closed, ["side", "inner", "weak", "width"]),
    "Lemma 6": (lemma_6, ["both down"]),
    "Theorem B": (theorem_b, ["neighbour", "gap"]),
    "Theorem D": (theorem_d, ["wall"]),
    "Theorem C": (theorem_c, ["label"]),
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
