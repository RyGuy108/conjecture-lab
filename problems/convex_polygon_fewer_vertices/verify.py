"""Re-check, with whole numbers and fractions, the finite parts of PROOF.md.

Run from the repo root:
    uv run python problems/convex_polygon_fewer_vertices/verify.py            # result.json
    uv run python problems/convex_polygon_fewer_vertices/verify.py PATH       # another record, e.g. a control

eps(n) = (4/n) sin^2(pi/n) and c(n) = tan(pi/n) tan(2 pi/n)/n. The record has four parts.
  1. polygons (PROOF.md, section 7): n, k, a penalty q and n integer points. The points must be the corners of a strictly convex polygon, in
     counterclockwise order: every other corner is strictly to the left of each side. Let A be its area. For every set of k corners that is dropped, twice the lost area is at least q k + V, where V is the
     least value of (twice the area cut off) - q (number of dropped corners) over all sets of dropped corners without a run longer than k. V is found by
     shortest paths. It is checked that q k + V > k eps(n) 2A. So every convex polygon with at most n - k corners in it has less area than (1 - k eps(n)) A.
  2. defects (section 8): G, d points and a fraction r. It is checked that G >= 1, that the chain Q is strictly convex, and that 3 (d + 1 - G) > r D, where
     D is the largest value of |T| - 2 (area cut off by dropping T), over all sets T of the d + 2 inner points of Q.
  3. first_orders (section 4): N_1, N_2, ...; for every k and every n with N_k <= n < 24k/7 the conditions of section 4 hold.
  4. outside_orders [a, b] (section 10): inequality (8) for a <= n <= b and the largest k with n >= 5k - 1.
sin^2(pi/n) is enclosed between fractions; the bounds for pi come from pi = 16 arctan(1/5) - 4 arctan(1/239). Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from functools import cache
from math import isqrt
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
KEYS = {"polygons", "defects", "first_orders", "outside_orders"}
Point = tuple[int, int] | tuple[Fraction, Fraction]


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object, low: int, high: int) -> bool:
    return type(x) is int and low <= x <= high


def list_of_points(raw: object, name: str) -> list[tuple[int, int]]:
    need(type(raw) is list and all(type(p) is list and len(p) == 2 and all(whole(x, -(10**15), 10**15) for x in p) for p in raw), f"{name}: points must be pairs of whole numbers")
    return [(p[0], p[1]) for p in raw]


# Bounds for sin^2(pi/n)


def arctan(q: int) -> tuple[Fraction, Fraction]:
    """arctan(1/q) between two fractions: the partial sums of an alternating series with decreasing terms."""
    total = Fraction(0)
    for j in range(12):
        low = total
        total += Fraction((-1) ** j, (2 * j + 1) * q ** (2 * j + 1))
    return min(low, total), max(low, total)


FIVE, OTHER = arctan(5), arctan(239)
PI = (16 * FIVE[0] - 4 * OTHER[1], 16 * FIVE[1] - 4 * OTHER[0])


@cache
def sine_squared(n: int) -> tuple[Fraction, Fraction]:
    """sin^2(pi/n) between two fractions, for n >= 4: sin increases on [0, 1], and its series there is alternating with decreasing terms."""
    ends = []
    for angle, terms in ((PI[0] * Fraction(1, n), 8), (PI[1] * Fraction(1, n), 9)):  # an even number of terms is too small, an odd number too large
        term, total = angle, Fraction(0)
        for j in range(terms):
            total += term
            term *= -angle * angle * Fraction(1, (2 * j + 2) * (2 * j + 3))
        ends.append(total * total)
    return ends[0], ends[1]


def eps(n: int) -> tuple[Fraction, Fraction]:
    low, high = sine_squared(n)
    return Fraction(4, n) * low, Fraction(4, n) * high


def outer(n: int) -> tuple[Fraction, Fraction]:
    """c(n) = 2 S/(n (1 - 2S)) with S = sin^2(pi/n), for n >= 5."""
    low, high = sine_squared(n)
    return Fraction(2 * low, n * (1 - 2 * low)), Fraction(2 * high, n * (1 - 2 * high))


# Polygons


def turn(p: Point, q: Point, r: Point) -> int | Fraction:
    """Twice the signed area of the triangle p q r."""
    return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def strictly_convex(points: list[tuple[int, int]]) -> bool:
    """Every other corner is strictly to the left of each side. Left turns at all corners are not enough: a polygon that goes round twice has them too."""
    n = len(points)
    sides = [(points[i], points[(i + 1) % n], {i, (i + 1) % n}) for i in range(n)]
    return all(turn(p, q, points[j]) > 0 for p, q, ends in sides for j in range(n) if j not in ends)


def least_value(points: list[tuple[int, int]], k: int, penalty: int) -> int:
    """The least (twice the area cut off) - penalty * (number dropped), over all ways to drop corners in runs of at most k, with k + 1 < n."""
    n = len(points)
    cost = []
    for i in range(n):
        row = [0]
        for r in range(1, k + 1):  # drop i+1, ..., i+r: the polygon i, i+1, ..., i+r+1 is cut off
            row.append(row[-1] + turn(points[i], points[(i + r) % n], points[(i + r + 1) % n]))
        cost.append([c - penalty * r for r, c in enumerate(row)])
    least = None
    for start in range(k + 1):  # one of the first k + 1 corners is kept
        best: list[int | None] = [0] + [None] * n
        for at in range(n):
            here = best[at]
            if here is None:
                continue
            for r, c in enumerate(cost[(start + at) % n][: n - at]):
                old = best[at + r + 1]
                if old is None or here + c < old:
                    best[at + r + 1] = here + c
        end = best[n]
        if end is not None and (least is None or end < least):
            least = end
    need(least is not None, "no way round")
    return least


def check_polygon(entry: object) -> tuple[int, int]:
    need(type(entry) is dict and set(entry) == {"n", "k", "penalty", "vertices"}, "polygon: wrong keys")
    n, k, penalty = entry["n"], entry["k"], entry["penalty"]
    need(whole(n, 4, 200) and whole(k, 1, 100) and 2 * k <= n and n - k >= 3, "polygon: n and k are out of range")
    need(whole(penalty, 0, 10**30), f"n = {n}: the penalty must be a whole number")
    points = list_of_points(entry["vertices"], f"n = {n}")
    need(len(points) == n, f"n = {n}: the number of corners is not n")
    need(strictly_convex(points), f"n = {n}: not strictly convex, or not in counterclockwise order")
    double_area = sum(turn(points[0], points[i], points[i + 1]) for i in range(1, n - 1))
    lost = penalty * k + least_value(points, k, penalty)
    need(lost > k * eps(n)[1] * double_area, f"n = {n}, k = {k}: the loss is not shown to be larger than k eps(n) A")
    return n, k


# Defects


def check_defect(entry: object) -> tuple[int, int]:
    need(type(entry) is dict and set(entry) == {"denominator", "gap", "points", "ratio"}, "defect: wrong keys")
    bottom, gap, ratio = entry["denominator"], entry["gap"], entry["ratio"]
    need(whole(bottom, 1, 10**9) and whole(gap, 1, 10**12), "defect: denominator and gap must be positive whole numbers")
    need(type(ratio) is list and len(ratio) == 2 and all(whole(x, 1, 10**9) for x in ratio), "defect: the ratio must be two positive whole numbers")
    points = [(Fraction(x, bottom), Fraction(y, bottom)) for x, y in list_of_points(entry["points"], "defect")]
    d, size = len(points), Fraction(gap, bottom)
    need(1 <= d <= 60, "defect: the number of points is out of range")
    need(size >= 1, "defect: the gap is smaller than one step")
    g = size * Fraction(1, 2)
    arc = [(x, Fraction(x * x, 2)) for x in (g, g + 1)]
    chain = [(-x, y) for x, y in reversed(arc)] + points + arc
    last = len(chain) - 1
    need(all(chain[i][0] < chain[i + 1][0] for i in range(last)), "defect: the points are not in order from left to right")
    need(all(turn(chain[i - 1], chain[i], chain[i + 1]) > 0 for i in range(1, last)), "defect: the chain is not strictly convex")
    # most[j]: the largest |T| - 2 cut(T) for sets T of points between the first point and point j, both kept
    most = [Fraction(0)]
    for j in range(1, last + 1):
        choices, cut = [], Fraction(0)
        for i in range(j - 1, -1, -1):  # drop i+1, ..., j-1; the polygon i, ..., j grows by the triangle i, i+1, j
            if i < j - 1:
                cut += turn(chain[i], chain[i + 1], chain[j])
            choices.append(most[i] + (j - i - 1) - cut)
        most.append(max(choices))
    need(3 * (d + 1 - size) * ratio[1] > ratio[0] * most[-1], "defect: 3 delta/D is not above the recorded ratio")
    return ratio[0], ratio[1]


# The two ranges


def cube_root_below(x: Fraction) -> Fraction:
    """A fraction a >= 0 with a^3 <= x and an error of at most 10^-12."""
    scale = 10**12
    top = x.numerator * scale**3 // x.denominator
    low, high = 0, 2 * scale * (isqrt(x.numerator // x.denominator) + 1)
    while high - low > 1:
        middle = (low + high) // 2
        low, high = (middle, high) if middle**3 <= top else (low, middle)
    return Fraction(low, scale)


def inside_step(n: int, k: int) -> bool:
    """The conditions of PROOF.md, section 4, for k >= 2 and n >= 5."""
    now, before = eps(n), eps(n - 1)
    rest = 1 - (k - 1) * before[1]
    if 2 * k >= n or 3 * k > n or rest <= 0:
        return False
    s = Fraction(k * now[0] - (k - 1) * before[1], now[1] * (1 - (k - 1) * before[0]))
    if s <= 0:
        return False
    a = cube_root_below(s)
    return n * (1 + a + a * a) >= 6 * k


def check_first_orders(raw: object) -> list[int]:
    need(type(raw) is list and 1 <= len(raw) <= 100 and all(whole(n, 4, 1000) for n in raw), "first_orders must be a list of whole numbers")
    need(raw[0] == 4, "first_orders: k = 1 starts at n = 4")
    for k, first in enumerate(raw[1:], 2):
        n = first
        while 7 * n < 24 * k:
            need(n >= 6 and n - 1 >= raw[k - 2], f"k = {k}, n = {n}: the case (n - 1, k - 1) is not covered")
            need(inside_step(n, k), f"k = {k}, n = {n}: the conditions of section 4 fail")
            n += 1
    return raw


def check_outside_orders(raw: object) -> tuple[int, int]:
    need(type(raw) is list and len(raw) == 2 and all(whole(n, 9, 500) for n in raw) and raw[0] <= raw[1], "outside_orders must be two whole numbers from 9 to 500")
    for n in range(raw[0], raw[1] + 1):
        k = (n + 1) // 5
        now, before = outer(n), outer(n - 1)
        need(n * (k - (k - 1) * Fraction(before[1], now[0])) >= 2 * k * (1 + (k - 1) * before[1]), f"n = {n}, k = {k}: inequality (8) fails")
    return raw[0], raw[1]


def check(record: object) -> list[str]:
    need(type(record) is dict and set(record) == KEYS, "wrong keys")
    need(type(record["polygons"]) is list and 1 <= len(record["polygons"]) <= 5, "polygons must be a list")
    need(type(record["defects"]) is list and 1 <= len(record["defects"]) <= 5, "defects must be a list")
    pairs = [check_polygon(entry) for entry in record["polygons"]]
    ratios = [check_defect(entry) for entry in record["defects"]]
    orders = check_first_orders(record["first_orders"])
    low, high = check_outside_orders(record["outside_orders"])
    p, q = max(ratios, key=lambda r: Fraction(*r))
    return [
        f"for (n, k) = {', '.join(map(str, pairs))} there is a convex n-gon such that every convex polygon with at most n - k vertices in it has less than 1 - (4k/n) sin^2(pi/n) times its area",
        f"there is a defect as in PROOF.md, section 8, with 3 delta/D > {p}/{q}",
        f"for k = 1, ..., {len(orders)} and all n with N_k <= n < 24k/7, where N_k = {', '.join(map(str, orders))}, the conditions of PROOF.md, section 4, hold",
        f"for all n from {low} to {high} and all k >= 2 with n >= 5k - 1 inequality (8) of PROOF.md, section 10, holds",
    ]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        claims = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    for claim in claims:
        print(f"CLAIM: {claim}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
