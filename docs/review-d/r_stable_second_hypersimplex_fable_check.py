"""Review check for problems/r_stable_second_hypersimplex (PROOF.md, Lemmas 1 to 6 and Theorems A to D).

Run from the repo root:
    uv run python docs/review-d/r_stable_second_hypersimplex_fable_check.py              # about 30 seconds
    uv run python docs/review-d/r_stable_second_hypersimplex_fable_check.py --more       # about 4 minutes: larger n
    uv run python docs/review-d/r_stable_second_hypersimplex_fable_check.py --self-test  # wrong statements must be noticed

Written for the review by account D (model claude-fable-5-2). It imports nothing from problems/ and reads no recorded
data. Everything is computed from the definitions in STATEMENT.md and PROOF.md, in integers and fractions.

A. Lattice points. A point x of Z^n with sum 2m is in mP if and only if x = sum of c_e (e_i + e_j) over the allowed pairs
   with c_e >= 0. Such c exist if and only if a flow exists from n sources to n sinks with supplies and demands x and an
   arc i -> j for every allowed pair (c_ij = (f_ij + f_ji)/2 in one direction, f_ij = f_ji = c_ij in the other). For
   every x the program has either the numbers c, checked, or a set A with x(A) > x(neighbours of A), which no point of mP
   has. From L(m): the numerator of the Ehrhart series against the sets of Theorem A; the dimension n - 1.
B. Lemma 1 (chains), the closed paths and their away corners: Lemma 4, Lemma 5, Lemma 3 and the bijection of Theorem A.
C. Theorem B: log-concavity and no internal zeros from the sets; the midpoints of K_{i+1} and K_{i-1} lie in K_i.
D. Lemma 6: the inequality on random functions in dimensions 1 and 2, and the entropy step of its proof.
E. Open setting: Lemma 2, Lemma 3, the set T and the count of Theorem D on random walls and centres.
F. Theorem C from the source's description of the regions: faces, graphs, independent sets, and h*(P(n, r)) -
   h*(P(n, r+1)) = x times the sum of the independence polynomials (Proposition 4.6 of the source, arXiv:1408.4713v3),
   the numbers of vertices in its Example 4.3 and the table and the polynomials of its Example 4.7.
"""

from __future__ import annotations

import argparse
import itertools
import math
import random
from fractions import Fraction
from math import comb


class Wrong(Exception):
    pass


def need(condition: bool, what: str) -> None:
    if not condition:
        raise Wrong(what)


def log_concave(c: list[int]) -> bool:
    inner = all(c[i - 1] * c[i + 1] <= c[i] * c[i] for i in range(1, len(c) - 1))
    positive = [i for i, value in enumerate(c) if value]
    return inner and positive == list(range(positive[0], positive[-1] + 1)) if positive else inner


# ------------------------------------------------------------------ A


def allowed(n: int, r: int) -> list[list[int]]:
    return [[j for j in range(n) if min((i - j) % n, (j - i) % n) >= r] for i in range(n)]


def in_dilate(x: tuple[int, ...], adj: list[list[int]]) -> bool:
    """Is x a nonnegative combination of the e_i + e_j? With a checked certificate either way."""
    n = len(x)
    supply, demand = list(x), list(x)
    flow = [[0] * n for _ in range(n)]
    while True:
        left = {i: -1 for i in range(n) if supply[i] > 0}
        right: dict[int, int] = {}
        queue = list(left)
        end = -1
        while queue and end < 0:
            i = queue.pop()
            for j in adj[i]:
                if j in right:
                    continue
                right[j] = i
                if demand[j] > 0:
                    end = j
                    break
                for back in range(n):
                    if flow[back][j] > 0 and back not in left:
                        left[back] = j
                        queue.append(back)
        if end < 0:
            break
        j = end
        while True:
            i = right[j]
            flow[i][j] += 1
            if left[i] < 0:
                supply[i] -= 1
                break
            flow[i][left[i]] -= 1
            j = left[i]
        demand[end] -= 1
    if not any(supply):
        c = {(i, j): Fraction(flow[i][j] + flow[j][i], 2) for i in range(n) for j in adj[i] if i < j}
        need(all(value >= 0 for value in c.values()), "a negative coefficient")
        for i in range(n):
            need(sum(value for pair, value in c.items() if i in pair) == x[i], "the coefficients do not give x")
        return True
    block = set(left)
    neighbours = {j for i in block for j in adj[i]}
    need(sum(x[i] for i in block) > sum(x[j] for j in neighbours), "no certificate that x is outside")
    return False


def vectors(n: int, total: int, largest: int):
    if n == 1:
        if total <= largest:
            yield (total,)
        return
    for first in range(min(total, largest) + 1):
        for rest in vectors(n - 1, total - first, largest):
            yield (first, *rest)


def count_points(n: int, r: int, m: int, window: int | None = None) -> int:
    """L(m) from the convex hull. Also: mP is cut out by x >= 0, sum 2m and at most m in each window of r coordinates
    (the description that the folder's verify.py counts with; it is the first step of Lemma 1 and its converse)."""
    if m == 0:
        return 1
    adj = allowed(n, r)
    window = r if window is None else window
    total = 0
    for x in vectors(n, 2 * m, 2 * m):
        inside = in_dilate(x, adj)
        described = all(sum(x[(start + k) % n] for k in range(window)) <= m for start in range(n))
        need(inside == described, f"n = {n}, r = {r}, m = {m}: {x} is {'in' if inside else 'not in'} mP, against the inequalities")
        total += inside
    return total


def window_sets(n: int, r: int, i: int, width: int | None = None) -> list[frozenset[int]]:
    """The sets of 2i elements of Z_n with at most i elements in each window of r + 1 consecutive elements."""
    width = r + 1 if width is None else width
    out = []
    for s in itertools.combinations(range(n), 2 * i):
        chosen = set(s)
        if all(sum((start + k) % n in chosen for k in range(width)) <= i for start in range(n)):
            out.append(frozenset(s))
    return out


def h_sets(n: int, r: int, width: int | None = None) -> list[int]:
    return [len(window_sets(n, r, i, width)) for i in range(n // 2 + 1)]


def rank(rows: list[list[Fraction]]) -> int:
    rows = [row[:] for row in rows]
    done = 0
    for col in range(len(rows[0])):
        pivot = next((k for k in range(done, len(rows)) if rows[k][col]), None)
        if pivot is None:
            continue
        rows[done], rows[pivot] = rows[pivot], rows[done]
        for k in range(len(rows)):
            if k != done and rows[k][col]:
                factor = rows[k][col] / rows[done][col]
                rows[k] = [a - factor * b for a, b in zip(rows[k], rows[done], strict=True)]
        done += 1
    return done


def part_a(cases: list[tuple[int, int, int]], width_shift: int = 0, window_shift: int = 0) -> dict[tuple[int, int], list[int]]:
    counts = {}
    for n, r, top in cases:
        points = [count_points(n, r, m, r + window_shift) for m in range(top + 1)]
        counts[n, r] = points
        # numerator of the series: (1 - t)^n times the sum of L(m) t^m
        numerator = [sum((-1) ** k * comb(n, k) * points[m - k] for k in range(m + 1)) for m in range(top + 1)]
        h = h_sets(n, r, r + 1 + width_shift)
        expected = [h[i] if i < len(h) else 0 for i in range(top + 1)]
        need(numerator == expected, f"Theorem A: n = {n}, r = {r}: the series gives {numerator}, the sets {expected}")
        adj = allowed(n, r)
        vertices = [[Fraction(int(k in (i, j))) for k in range(n)] for i in range(n) for j in adj[i] if i < j]
        need(rank([[a - b for a, b in zip(v, vertices[0], strict=True)] for v in vertices[1:]]) == n - 1, f"n = {n}, r = {r}: the dimension is not n - 1")
    return counts


# ------------------------------------------------------------------ B


def centre(n: int, time: int, lift: int = 0) -> int:
    """D at a time; lift moves it up (then it is no longer g-invariant; for the self-test)."""
    s = n // 2
    if (time - s) % 2 == 0:
        return s + lift
    if n % 2:
        return s + 1 + lift
    return (s + 1 if time % (2 * n) < n else s - 1) + lift


def count_chains(n: int, r: int, m: int, low: int | None = None) -> int:
    """Lemma 1: multisets p_1 <= ... <= p_m of points of the strip with times in [0, n) and p_m <= g(p_1)."""
    low = r if low is None else low
    pts = [(u, t - u) for t in range(n) for u in range(-n, n + 1) if low <= t - 2 * u <= n - low]
    below = {p: [q for q in pts if p[0] <= q[0] and p[1] <= q[1]] for p in pts}
    total = 0
    for first in pts:
        image = (first[1], first[0] + n)
        ways = {first: 1}
        for _ in range(m - 1):
            new: dict[tuple[int, int], int] = {}
            for p, w in ways.items():
                for q in below[p]:
                    new[q] = new.get(q, 0) + w
            ways = new
        total += sum(w for p, w in ways.items() if p[0] <= image[0] and p[1] <= image[1])
    return total


def closed_paths(n: int, r: int) -> list[list[int]]:
    """The d-functions on the times 0, ..., n - 1 of the g-invariant paths in the strip."""
    out: list[list[int]] = []

    def extend(d: list[int]) -> None:
        if len(d) == n:
            if abs(n - d[0] - d[-1]) == 1:
                out.append(d[:])
            return
        for step in (-1, 1):
            value = d[-1] + step
            if r <= value <= n - r:
                d.append(value)
                extend(d)
                d.pop()

    for start in range(r, n - r + 1):
        if start % 2 == 0:
            extend([start])
    return out


def corners_closed(n: int, d: list[int], lift: int = 0) -> list[tuple[int, int, bool]]:
    """The away corners at the times 0, ..., n - 1 as (time, d, above)."""
    out = []
    for t in range(n):
        before = d[t - 1] if t else n - d[n - 1]
        after = d[t + 1] if t < n - 1 else n - d[0]
        mid = centre(n, t, lift)
        if d[t] > mid and before < d[t] > after:
            out.append((t, d[t], True))
        if d[t] < mid and before > d[t] < after:
            out.append((t, d[t], False))
    return out


def part_b(cases: list[tuple[int, int]], counts: dict[tuple[int, int], list[int]], low_shift: int = 0, lift: int = 0, up_for_above: bool = False, lemma4_shift: int = 0) -> None:
    for n, r in cases:
        points = counts.get((n, r), [])
        for m in range(1, min(len(points), 5)):
            need(count_chains(n, r, m, r + low_shift) == points[m], f"Lemma 1: n = {n}, r = {r}, m = {m}: chains and lattice points differ")
        paths = closed_paths(n, r)
        for t in range(-n, 3 * n):  # the centre is a g-invariant path in the strip
            need(centre(n, t + n) == n - centre(n, t) and abs(centre(n, t + 1) - centre(n, t)) == 1 and r <= centre(n, t) <= n - r, "the centre")
        away = [corners_closed(n, d, lift) for d in paths]
        numbers = [len(c) for c in away]
        need(sum(1 for a in numbers if a == 0) == 1, f"Lemma 3: n = {n}, r = {r}: not exactly one closed path without away corners")
        for m in range(len(points)):
            need(points[m] == sum(comb(m - a + n - 1 + lemma4_shift, n - 1) for a in numbers if a <= m), f"Lemma 4: n = {n}, r = {r}, m = {m}")
        top = n // 2
        sets = [set(window_sets(n, r, i)) for i in range(top + 1)]
        seen: set[frozenset[int]] = set()
        for d, corner in zip(paths, away, strict=True):
            i = len(corner)
            need(i <= top, "more away corners than n/2")
            image = []
            for t, value, above in corner:
                u, v = (t - value) // 2, (t + value) // 2
                q = (u + 1, v) if above != up_for_above else (u, v + 1)
                need(r + 1 <= q[1] - q[0] <= n - r - 1, f"Lemma 5: n = {n}, r = {r}: an image outside r + 1 <= d <= n - r - 1")
                image.append(q)
            image.sort()
            chain = image + [(q[1], q[0] + n) for q in image[:1]]
            need(all(a[0] < b[0] and a[1] < b[1] for a, b in zip(chain, chain[1:])), f"Lemma 3: n = {n}, r = {r}: images not ordered by <<")
            s = frozenset(c % n for q in image for c in q)
            need(len(s) == 2 * i and s in sets[i], f"Theorem A: n = {n}, r = {r}: a path does not give a set of the theorem")
            need(s not in seen or i == 0, f"Theorem A: n = {n}, r = {r}: two paths give the same set")
            seen.add(s)
        need(len(paths) == sum(len(x) for x in sets), f"Theorem A: n = {n}, r = {r}: {len(paths)} paths, {sum(len(x) for x in sets)} sets")
        # Lemma 5: phi is a bijection onto the points with r + 1 <= d <= n - r - 1 (times 1, ..., 2n)
        images = []
        for t in range(2 * n):
            for value in range(r, n - r + 1):
                if (value - t) % 2 == 0 and value != centre(n, t):
                    images.append((t + 1, value - 1 if value > centre(n, t) else value + 1))
        target = [(t, value) for t in range(1, 2 * n + 1) for value in range(r + 1, n - r) if (value - t) % 2 == 0]
        need(sorted(images) == sorted(target), f"Lemma 5: n = {n}, r = {r}: phi is not a bijection")


# ------------------------------------------------------------------ C


def k_vectors(n: int, r: int, i: int) -> set[tuple[int, ...]]:
    out = set()
    for s in window_sets(n, r, i):
        shifted = {(e % n) + 1 for e in s}  # elements 1, ..., n
        out.add(tuple(sum(1 for e in shifted if e <= j) for j in range(n + 1)))
    return out


def in_k(x: tuple[int, ...], n: int, r: int, i: int) -> bool:
    """The conditions of the proof of Theorem B, from the text."""
    if x[0] != 0 or x[n] != 2 * i or any(not 0 <= x[j + 1] - x[j] <= 1 for j in range(n)):
        return False
    for j in range(n):
        if j + r + 1 <= n:
            if x[j + r + 1] - x[j] > i:
                return False
        elif x[j + r + 1 - n] - x[j] > -i:
            return False
    return True


def part_c(top: int, small: int, gap: int = 1) -> None:
    for n in range(3, top + 1):
        for r in range(1, (n - 1) // 2 + 1):
            h = h_sets(n, r)
            need(log_concave(h), f"Theorem B: n = {n}, r = {r}: {h} is not log-concave without internal zeros")
            need(all(h[i] == comb(n, 2 * i) for i in range(r + 1, n // 2 + 1)), f"Corollary: n = {n}, r = {r}: h_i for i > r")
            need(h[1] == n * (n - 1 - 2 * r) // 2, f"Corollary: n = {n}, r = {r}: h_1")
            printed = {(7, 1): [1, 14, 35, 7], (9, 2): [1, 18, 81, 84, 9], (9, 3): [1, 9, 27, 30, 9], (11, 3): [1, 22, 143, 297, 165, 11]}
            need((n, r) not in printed or h == printed[n, r], f"n = {n}, r = {r}: not the polynomial printed in Example 4.7 of the source")
            need(n != 2 * r + 2 or h == [comb(r + 1, i) for i in range(r + 2)], f"n = {n}, r = {r}: not (1 + x)^(r + 1), Proposition 4.5 of the source")
            if r == 3:  # the formulas that STATEMENT.md gives in place of the source's Corollary 4.15
                padded = h + [0] * 4
                need(padded[2] == comb(n, 4) - n * (3 * n - 16) and padded[3] == comb(n, 6) - n * (n - 5) * (n - 6) // 2, f"r = 3, n = {n}: h_2 or h_3")
            if n > small:
                continue
            k = [k_vectors(n, r, i) for i in range(n // 2 + 1)]
            for i in range(len(k)):
                need(all(in_k(x, n, r, i) for x in k[i]), "K_i: a set of the theorem violates the conditions")
                grid = [x for x in itertools.product(*[range(2 * i + 1)] * (n + 1)) if in_k(x, n, r, i)] if n <= 6 else None
                need(grid is None or set(grid) == k[i], f"K_i is not the set of the vectors of the sets: n = {n}, r = {r}, i = {i}")
            for i in range(gap, len(k) - 1):
                for x in k[i + 1]:
                    for y in k[i - gap]:
                        down = tuple((a + b) // 2 for a, b in zip(x, y, strict=True))
                        up = tuple(-((-a - b) // 2) for a, b in zip(x, y, strict=True))
                        need(down in k[i] and up in k[i], f"Theorem B: n = {n}, r = {r}, i = {i}: a midpoint is outside K_i")


# ------------------------------------------------------------------ D


def part_d(rng: random.Random, rounds: int, both_down: bool = False) -> None:
    for _ in range(rounds):
        dim = rng.choice((1, 2))
        box = list(itertools.product(range(4), repeat=dim))
        f = {x: rng.choice((0, 0, 1, 2, 5)) for x in box}
        g = {x: rng.choice((0, 0, 1, 3)) for x in box}
        if rng.random() < 0.5:  # indicator functions
            f = {x: min(v, 1) for x, v in f.items()}
            g = {x: min(v, 1) for x, v in g.items()}
        h: dict[tuple[int, ...], float] = {}
        k: dict[tuple[int, ...], float] = {}
        for x, fx in f.items():
            for y, gy in g.items():
                if fx * gy:
                    down = tuple((a + b) // 2 for a, b in zip(x, y, strict=True))
                    up = down if both_down else tuple(-((-a - b) // 2) for a, b in zip(x, y, strict=True))
                    root = math.sqrt(fx * gy)
                    h[down] = max(h.get(down, 0.0), root)
                    k[up] = max(k.get(up, 0.0), root)
        need(sum(f.values()) * sum(g.values()) <= sum(h.values()) * sum(k.values()) * (1 + 1e-12), "Lemma 6 fails on an example")
    # the entropy step in dimension 1
    phi = lambda p: p * math.log(p) if p > 0 else 0.0  # noqa: E731
    for _ in range(rounds):
        xs = sorted(rng.sample(range(12), rng.randint(1, 5)))
        ys = sorted(rng.sample(range(12), rng.randint(1, 5)))
        fw = [Fraction(rng.randint(1, 9)) for _ in xs]
        gw = [Fraction(rng.randint(1, 9)) for _ in ys]
        fw, gw = [w / sum(fw) for w in fw], [w / sum(gw) for w in gw]
        pairs, i, j = [], 0, 0
        fl, gl = fw[:], gw[:]
        while i < len(xs) and j < len(ys):
            p = min(fl[i], gl[j])
            pairs.append((xs[i], ys[j], p))
            fl[i] -= p
            gl[j] -= p
            i, j = i + (fl[i] == 0), j + (gl[j] == 0)
        sums = [x + y for x, y, _ in pairs]
        need(all(a < b for a, b in zip(sums, sums[1:])) and sum(p for *_, p in pairs) == 1, "the pairing of the proof of Lemma 6")
        alpha: dict[int, Fraction] = {}
        beta: dict[int, Fraction] = {}
        for s, (_, _, p) in zip(sums, pairs, strict=True):
            alpha[s // 2] = alpha.get(s // 2, 0) + p
            beta[-(-s // 2)] = beta.get(-(-s // 2), 0) + p
        left = sum(phi(float(p)) for p in alpha.values()) + sum(phi(float(p)) for p in beta.values())
        right = sum(phi(float(p)) for p in fw) + sum(phi(float(p)) for p in gw)
        need(left <= right + 1e-12, "Lemma 6: the entropy step fails")
        for a in range(len(pairs)):
            for b in range(a + 1, len(pairs)):
                c = lambda lo, hi: phi(float(sum(p for *_, p in pairs[lo : hi + 1]))) - sum(phi(float(p)) for *_, p in pairs[lo : hi + 1])  # noqa: E731
                need(c(a, b) >= sum(c(l, l + 1) for l in range(a, b)) - 1e-12, "Lemma 6: inequality (1) fails")


# ------------------------------------------------------------------ E


def all_paths(a: int, b: int, ok) -> list[list[tuple[int, int]]]:
    out: list[list[tuple[int, int]]] = []

    def extend(path: list[tuple[int, int]]) -> None:
        x, y = path[-1]
        if (x, y) == (a, b):
            out.append(path[:])
            return
        for step in ((x + 1, y), (x, y + 1)):
            if step[0] <= a and step[1] <= b and ok(step):
                path.append(step)
                extend(path)
                path.pop()

    extend([(0, 0)])
    return out


def away_open(path: list[tuple[int, int]], mid: list[int], first: int = 0) -> list[tuple[int, int]]:
    """The away corners strictly inside a path; mid[t] is the d of the centre at time t; the path starts at time `first`."""
    out = []
    for k in range(1, len(path) - 1):
        x, y = path[k]
        d, before, after = y - x, path[k - 1][1] - path[k - 1][0], path[k + 1][1] - path[k + 1][0]
        if (d > mid[first + k] and before < d > after) or (d < mid[first + k] and before > d < after):
            out.append(path[k])
    return out


def part_e(rng: random.Random, rounds: int, wrong_phi: bool = False) -> None:
    for _ in range(rounds):
        a, b = rng.randint(1, 5), rng.randint(1, 5)
        three = []
        for _ in range(3):
            steps = [1] * b + [-1] * a
            rng.shuffle(steps)
            three.append([0, *itertools.accumulate(steps)])
        low, mid, high = (list(x) for x in zip(*[sorted(column) for column in zip(*three, strict=True)], strict=True))
        between = lambda p: low[p[0] + p[1]] <= p[1] - p[0] <= high[p[0] + p[1]]  # noqa: E731
        paths = all_paths(a, b, between)
        points = sorted({p for path in paths for p in path})
        need(all(between(p) for p in points), "a point outside the walls")
        # Lemma 2, for every pair A <= B of points between the walls
        for start in points:
            for end in points:
                if start != end and start[0] <= end[0] and start[1] <= end[1]:
                    t0 = start[0] + start[1]
                    free = [[(start[0] + x, start[1] + y) for x, y in path] for path in all_paths(end[0] - start[0], end[1] - start[1], lambda p: True)]
                    good = [path for path in free if not away_open(path, mid, t0)]
                    need(len(good) == 1, "Lemma 2: not exactly one path without away corners between two points")
                    lo = [max(start[1] - start[0] - k, end[1] - end[0] - (len(good[0]) - 1 - k)) for k in range(len(good[0]))]
                    hi = [min(start[1] - start[0] + k, end[1] - end[0] + (len(good[0]) - 1 - k)) for k in range(len(good[0]))]
                    median = [sorted((lo[k], mid[t0 + k], hi[k]))[1] for k in range(len(lo))]
                    need([y - x for x, y in good[0]] == median and all(between(p) for p in good[0]), "Lemma 2: the path is not the median, or leaves the walls")
        # Lemma 3 and Theorem D
        off = [p for p in points if p[1] - p[0] != mid[p[0] + p[1]]]

        def phi(p: tuple[int, int]) -> tuple[int, int]:
            above = p[1] - p[0] > mid[p[0] + p[1]]
            return (p[0] + 1, p[1]) if above != wrong_phi else (p[0], p[1] + 1)

        corner_sets = [frozenset(away_open(path, mid)) for path in paths]
        need(len(set(corner_sets)) == len(paths), "Lemma 3: two paths with the same away corners")
        good_sets: list[frozenset[tuple[int, int]]] = []

        def grow(chosen: list[tuple[int, int]], rest: list[tuple[int, int]]) -> None:
            good_sets.append(frozenset(chosen))
            for k, p in enumerate(rest):
                q = phi(p)
                if all((q[0] - phi(c)[0]) * (q[1] - phi(c)[1]) > 0 for c in chosen):
                    grow([*chosen, p], rest[k + 1 :])

        grow([], off)
        need(set(good_sets) == set(corner_sets), "Lemma 3: the sets of away corners are not the sets with comparable images")
        c = [sum(1 for s in corner_sets if len(s) == i) for i in range(max(map(len, corner_sets)) + 1)]
        need(log_concave(c), f"Theorem D: {c} is not log-concave without internal zeros")
        # the set T and the vectors (X, Y)
        on_high = {((t - high[t]) // 2, (t + high[t]) // 2) for t in range(a + b + 1)}
        on_low = {((t - low[t]) // 2, (t + low[t]) // 2) for t in range(a + b + 1)}
        u_top = {u: max(v for (x, v) in on_high if x == u - 1) for u in range(1, a + 1)}
        v_top = {v: max(u for (u, y) in on_low if y == v - 1) for v in range(1, b + 1)}
        t_set = {(u, v) for u in range(1, a + 1) for v in range(1, b + 1) if v <= u_top[u] and u <= v_top[v]}
        need(wrong_phi or (t_set == {phi(p) for p in off} and len(t_set) == len(off)), "Theorem D: the set T is not as described")
        for i in range(len(c)):
            total = 0
            for first in itertools.combinations(range(1, a + 1), i):
                for second in itertools.combinations(range(1, b + 1), i):
                    xs = [sum(1 for e in first if e <= j) for j in range(a + 1)]
                    ys = [sum(1 for e in second if e <= j) for j in range(b + 1)]
                    total += all(xs[j] <= ys[u_top[j]] for j in range(1, a + 1)) and all(ys[j] <= xs[v_top[j]] for j in range(1, b + 1))
            need(wrong_phi or total == c[i], "Theorem D: the vectors (X, Y) are not as many as the paths")


# ------------------------------------------------------------------ F


def region(n: int, r: int, label: int, with_diagonal: bool = True):
    """The l-region of the source: paths, and for each path its minimal new face without the origin."""
    width = n - 2 * r
    end = (n - r, r)

    def name(p: tuple[int, int]) -> int | None:
        x, y = p
        if x == y:
            return (label + y - 1) % n + 1
        if x - y == width:
            return (label - r + y - 1) % n + 1
        return None

    def ok(p: tuple[int, int]) -> bool:
        return 0 <= p[0] - p[1] <= width and (name(p) is None or name(p) <= label)

    star = [(0, 0), (1, 0)]
    for t in range(r):
        star += [(t + 2, t), (t + 2, t + 1)]
    star += [(x, r) for x in range(r + 2, n - r + 1)]
    paths = all_paths(n - r, r, ok)
    faces = []
    for path in paths:
        face = set()
        for k in range(1, len(path) - 1):
            p = path[k]
            if p[0] == p[1] and with_diagonal:
                face.add(p)
            elif path[k - 1][1] == p[1] and path[k + 1][0] == p[0] and p not in star:
                face.add(p)
        faces.append(frozenset(face))
    return paths, faces, star, end


def part_f(cases: list[tuple[int, int]], with_diagonal: bool = True, table_shift: int = 0) -> None:
    for n, r in cases:
        total = [0] * (r + 3)
        full_edges = None
        for label in range(n, 0, -1):
            paths, faces, star, end = region(n, r, label, with_diagonal)
            if not paths:
                continue
            need(star in paths and len(star) == n + 1 and star[-1] == end, f"the path lambda* is not in the region: n = {n}, r = {r}, l = {label}")
            mid = [y - x for x, y in star]
            for path, face in zip(paths, faces, strict=True):
                need(not with_diagonal or face == frozenset(away_open(path, mid)), "Theorem C: a face is not the set of away corners")
            ds = [[y - x for x, y in path] for path in paths]
            low, high = [min(col) for col in zip(*ds, strict=True)], [max(col) for col in zip(*ds, strict=True)]
            between = all_paths(n - r, r, lambda p: low[p[0] + p[1]] <= p[1] - p[0] <= high[p[0] + p[1]])  # noqa: B023
            need(sorted(between) == sorted(paths), "Theorem C: the region is not the set of paths between its walls")
            need(len(set(faces)) == len(paths), "Theorem C: two paths with the same face")
            vertices = sorted({p for path in paths for p in path} - set(star))
            together = {frozenset(pair) for face in faces for pair in itertools.combinations(face, 2)}
            edges = {frozenset(pair) for pair in itertools.combinations(vertices, 2)} - together
            if label == n:
                full_edges, full_vertices = edges, set(vertices)
            need(set(vertices) <= full_vertices and edges == {e for e in full_edges if e <= set(vertices)}, "G_{n,r,l} is not an induced subgraph of G_{n,r,n}")
            independent: list[frozenset[tuple[int, int]]] = []

            def grow(chosen: list[tuple[int, int]], rest: list[tuple[int, int]]) -> None:
                independent.append(frozenset(chosen))
                for k, p in enumerate(rest):
                    if all(frozenset((p, c)) not in edges for c in chosen):  # noqa: B023
                        grow([*chosen, p], rest[k + 1 :])

            grow([], vertices)
            need(set(independent) == set(faces), f"Theorem C: n = {n}, r = {r}, l = {label}: the independent sets are not the faces")
            poly = [sum(1 for s in independent if len(s) == i) for i in range(max(map(len, independent)) + 1)]
            need(log_concave(poly), f"Theorem C: n = {n}, r = {r}, l = {label}: {poly} is not log-concave without internal zeros")
            if (n, r) == (13, 5):
                need(len(vertices) == [0, 1, 2, 3, 4, 5, 5, 5, 6, 7, 8, 9, 10][label - 1], "Example 4.3 of the source: the number of vertices")
            if (n, r) == (9, 2):  # the table of Example 4.7 of the source
                table = {1: [1, 4, 3], 2: [1, 5, 5], 8: [1, 7, 6], 9: [1, 8, 10]}.get(label, [1, 6, 6])
                need(poly == table[: 3 + table_shift] + [0] * table_shift, f"Example 4.7 of the source: I(G_(9,2,{label}); x)")
            for i, value in enumerate(poly):
                total[i + 1] += value
        h_this, h_next = h_sets(n, r), h_sets(n, r + 1)
        difference = [x - y for x, y in zip(h_this, h_next, strict=True)]
        size = max(len(difference), len(total))
        need(difference + [0] * (size - len(difference)) == total + [0] * (size - len(total)), f"n = {n}, r = {r}: h*(P(n, r)) - h*(P(n, r+1)) is not x times the sum of the independence polynomials")


# ------------------------------------------------------------------ main


def run(more: bool) -> None:
    rng = random.Random(20261226)
    top_n = 10 if more else 9
    cases = [(n, r, n - 1 if n <= 7 else n // 2 + 1) for n in range(3, top_n + 1) for r in range(1, (n - 1) // 2 + 1)]
    counts = part_a(cases)
    print(f"A: Theorem A from lattice point counts for {len(cases)} pairs (n, r), n up to {max(c[0] for c in cases)}; every point with a certificate; mP is cut out by the window inequalities")
    closed = [(n, r) for n in range(3, 16 if more else 14) for r in range(1, (n - 1) // 2 + 1)]
    part_b(closed, counts)
    print(f"B: Lemmas 1, 3, 4, 5 and the bijection of Theorem A for {len(closed)} pairs (n, r), n up to {closed[-1][0]}")
    part_c(19 if more else 16, 11 if more else 10)
    print(f"C: Theorem B: log-concave without internal zeros for all r and n up to {19 if more else 16}; midpoints for n up to {11 if more else 10}")
    part_d(rng, 20000 if more else 3000)
    print("D: Lemma 6 and the steps of its proof on random examples")
    part_e(rng, 3000 if more else 400)
    print("E: Lemma 2, Lemma 3 and Theorem D on random walls and centres")
    regions = [(n, r) for n in range(5, 16 if more else 14) for r in range(1, (n - 3) // 2 + 1)]
    part_f(regions)
    print(f"F: Theorem C for {len(regions)} pairs (n, r) with n >= 2r + 3, every l; the differences of h* agree with the source's regions")


def self_test() -> None:
    rng = random.Random(3)
    counts = part_a([(6, 1, 5), (7, 2, 4)])
    wrong = [
        ("Theorem A with windows of r elements", lambda: part_a([(7, 2, 3)], width_shift=-1)),
        ("Theorem A with windows of r + 2 elements", lambda: part_a([(7, 1, 3)], width_shift=1)),
        ("mP described with windows of r + 1 coordinates", lambda: part_a([(7, 2, 3)], window_shift=1)),
        ("Lemma 1 with the strip r - 1 <= d <= n - r + 1", lambda: part_b([(6, 1)], counts, low_shift=-1)),
        ("the centre two steps higher", lambda: part_b([(8, 1)], counts, lift=2)),
        ("phi with E and N exchanged", lambda: part_b([(7, 2)], counts, up_for_above=True)),
        ("Lemma 4 with n in place of n - 1 in the upper entry", lambda: part_b([(7, 2)], counts, lemma4_shift=1)),
        ("midpoints of K_{i+1} and K_{i-2}", lambda: part_c(8, 8, gap=2)),
        ("Lemma 6 with both midpoints rounded down", lambda: part_d(rng, 400, both_down=True)),
        ("Lemma 3 in the open setting with phi exchanged", lambda: part_e(rng, 40, wrong_phi=True)),
        ("Theorem C without the points on y = x", lambda: part_f([(7, 2)], with_diagonal=False)),
        ("Example 4.7 of the source with a term more", lambda: part_f([(9, 2)], table_shift=1)),
    ]
    for name, call in wrong:
        try:
            call()
        except Wrong as error:
            print(f"noticed: {name} ({str(error)[:110]})")
        else:
            raise SystemExit(f"NOT noticed: {name}")
    print(f"self-test: {len(wrong)} wrong statements noticed")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--more", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    try:
        run(args.more)
    except Wrong as error:
        print(f"WRONG: {error}")
        return 1
    print("all parts hold")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
