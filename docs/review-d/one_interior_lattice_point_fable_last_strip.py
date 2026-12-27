"""Reviewer's check of Lemma 3 of problems/one_interior_lattice_point/PROOF.md for the angles next to 30 degrees.

It imports nothing from that folder.  It is written from the statement of Lemma 3 alone.

Why this range: verify.py of the folder encloses sin(v + 240 degrees) on a strip of angles by its two end values.  Its last
strip ends a little above 30 degrees (tan(v/2) = 67/250, v = 30.0054 degrees), and sin(v + 240 degrees) has its minimum -1 at
v = 30 degrees, inside that strip.  So for 29.9946 < v <= 30 degrees the true value lies below the enclosure, by up to
4.5e-9.  This program repeats the box check for tan(v/2) from 267/1000 to 268/1000 (v from 29.90 to 30.0054 degrees) with
the lower bound -1 for that sine, and for every z in [-1/2, 1/2]^2.

All numbers are fractions.  sqrt3 is enclosed by two fractions, and every bound is taken at the less favourable end.  A box
(a strip of t = tan(v/2) times a square of z) is settled only if one of the two cases of Lemma 3 holds on all of it;
otherwise it is cut.  The program stops with an error if a box cannot be settled.

Run: uv run python docs/review-d/one_interior_lattice_point_fable_last_strip.py
"""

from __future__ import annotations

import sys
import time
from fractions import Fraction as Fr
from itertools import product
from math import isqrt

RHO = Fr(80307, 100000)
TOLERANCE = Fr(7, 100)  # depth more than this
DISC = Fr(796, 1000)  # |p - z| less than this
REACH = Fr(16, 10)  # |p_i - z| at most this
WEIGHT = {"A": Fr(90, 100), "B": Fr(96, 100), "C": Fr(36, 100)}
T_FROM, T_TO = Fr(267, 1000), Fr(268, 1000)

SCALE = 10**30
R3 = (Fr(isqrt(3 * SCALE * SCALE), SCALE), Fr(isqrt(3 * SCALE * SCALE) + 1, SCALE))
assert R3[0] ** 2 < 3 < R3[1] ** 2
# the range of t reaches 30 degrees: tan 15 degrees = 2 - sqrt3
assert T_FROM < 2 - R3[1] and 2 - R3[0] < T_TO
SIDE = (2 * R3[0] * RHO, 2 * R3[1] * RHO)  # the side of E, 2 sqrt3 rho

Interval = tuple[Fr, Fr]
POINTS = [(x, y) for x, y in product(range(-3, 4), repeat=2) if (x, y) != (0, 0)]


def cos_sin(t: Fr) -> tuple[Fr, Fr]:
    """cos v and sin v for tan(v/2) = t, exactly."""
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


def normals(t0: Fr, t1: Fr) -> list[tuple[Interval, Interval]]:
    """Enclosures of u_0, u_1, u_2 = the unit vectors at v, v + 120, v + 240 degrees, for t0 <= tan(v/2) <= t1 <= 0.268."""
    (c0, s0), (c1, s1) = cos_sin(t0), cos_sin(t1)  # cos v falls and sin v rises with t; all four are positive
    lo, hi = R3
    u0 = ((c1, c0), (s0, s1))
    # v + 120 lies between 120 and 151 degrees: cos and sin both fall
    u1 = ((-c1 / 2 - hi * s1 / 2, -c0 / 2 - lo * s0 / 2), (-s1 / 2 + lo * c1 / 2, -s0 / 2 + hi * c0 / 2))
    # v + 240 lies between 240 and 271 degrees: cos rises; sin falls to -1 at 270 degrees and rises after it
    sin_high = max(-s0 / 2 - lo * c0 / 2, -s1 / 2 - lo * c1 / 2)
    u2 = ((-c0 / 2 + lo * s0 / 2, -c1 / 2 + hi * s1 / 2), (Fr(-1), sin_high))
    for (a, b), (c, d) in (u0, u1, u2):
        assert a <= b and c <= d
    return [u0, u1, u2]


def times(a: Interval, b: Interval) -> Interval:
    every = [x * y for x in a for y in b]
    return min(every), max(every)


def lattice_triangles() -> list[tuple[tuple[tuple[int, int], ...], dict[int, str]]]:
    """Counterclockwise triples of lattice points other than 0 with squared distances 1, 2, 5, and the names of the sides."""
    out = []
    for p in product(POINTS, repeat=3):
        opposite = [(p[(i + 1) % 3][0] - p[(i + 2) % 3][0]) ** 2 + (p[(i + 1) % 3][1] - p[(i + 2) % 3][1]) ** 2 for i in range(3)]
        turn = (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[1][1] - p[0][1]) * (p[2][0] - p[0][0])
        if sorted(opposite) == [1, 2, 5] and turn > 0:
            # side i is named A, B, C if the two points other than p_i have squared distance 2, 1, 5
            out.append((p, {i: {2: "A", 1: "B", 5: "C"}[opposite[i]] for i in range(3)}))
    return out


TRIANGLES = lattice_triangles()


def settled(t0: Fr, t1: Fr, x: Fr, y: Fr, size: Fr) -> str:
    """'first' or 'second' if that case of Lemma 3 holds for every t in [t0, t1] and every z in the square; else ''."""
    u = normals(t0, t1)
    gap = {p: ((p[0] - x - size, p[0] - x), (p[1] - y - size, p[1] - y)) for p in POINTS}  # p - z
    far2 = {p: max(a * a for a in g[0]) + max(a * a for a in g[1]) for p, g in gap.items()}  # the largest |p - z|^2
    if any(d < DISC * DISC for d in far2.values()):
        return "first"
    # least depth of p below side i: rho - u_i . (p - z), with the largest value of the product
    depth = {p: [RHO - (times(c, g[0])[1] + times(s, g[1])[1]) for c, s in u] for p, g in gap.items()}
    if any(min(d) > TOLERANCE for d in depth.values()):
        return "first"
    for points, name in TRIANGLES:
        if any(far2[p] > REACH * REACH for p in points):
            continue
        if any(depth[points[i]][j] <= TOLERANCE for i in range(3) for j in range(3) if i != j):
            continue
        good = True
        for i, p in enumerate(points):
            c, s = u[i]
            # (u_iy, -u_ix) . (p - z)
            first, second = times(s, gap[p][0]), times((-c[1], -c[0]), gap[p][1])
            along = (first[0] + second[0], first[1] + second[1])
            for corner, value in (((i + 1) % 3, along[1]), ((i + 2) % 3, -along[0])):
                # the weight is 1/2 + value/side; take the side that makes it largest
                weight = Fr(1, 2) + (value / SIDE[0] if value >= 0 else value / SIDE[1])
                good = good and weight <= WEIGHT[name[corner]]
        if good:
            return "second"
    return ""


def main() -> int:
    start = time.time()
    cells = 20
    todo = [(T_FROM, T_TO, Fr(i, cells) - Fr(1, 2), Fr(j, cells) - Fr(1, 2), Fr(1, cells)) for i in range(cells) for j in range(cells)]
    count = {"first": 0, "second": 0, "": 0}
    smallest = Fr(1)
    while todo:
        t0, t1, x, y, size = todo.pop()
        result = settled(t0, t1, x, y, size)
        count[result] += 1
        if result:
            continue
        smallest = min(smallest, size)
        if size < Fr(1, 10**6) or t1 - t0 < Fr(1, 10**9):
            print(f"NOT SETTLED: t in [{float(t0)}, {float(t1)}], z in [{float(x)}, {float(x + size)}] x [{float(y)}, {float(y + size)}]")
            return 1
        if (t1 - t0) * 2 > size:  # dv is about 2 dt, and |p - z| is about 1 to 2: cut the longer edge
            middle = (t0 + t1) / 2
            todo += [(t0, middle, x, y, size), (middle, t1, x, y, size)]
        else:
            half = size / 2
            todo += [(t0, t1, x + a * half, y + b * half, half) for a in (0, 1) for b in (0, 1)]
    total = sum(count.values())
    print(f"t = tan(v/2) from {T_FROM} to {T_TO}, z in [-1/2, 1/2]^2: {total} boxes, {count['first']} with the first case, "
          f"{count['second']} with the second, {count['']} cut further (smallest square cut: {float(smallest)})")
    print(f"Lemma 3 holds on this range; {time.time() - start:.0f} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
