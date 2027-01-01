"""CV1 program 5: the three polygons of Theorem 2 (b) (section 7 of PROOF.md), exactly, with an own dynamic programme.

Data: result.json of the folder (argument 1, default problems/convex_polygon_fewer_vertices/result.json). Nothing is imported from the repository.
For each polygon (whole-number coordinates):
  - strictly convex, counterclockwise, goes round once (exact);
  - the least loss over ALL sets of EXACTLY k dropped vertices, by a dynamic programme over (position, number dropped) that adds the
    polygons cut off by the runs (exact whole numbers; no penalty q is used, so this is another method than verify.py);
  - check: least loss > k eps_high(n) A, so every hull of n - k vertices is smaller than A (1 - k eps(n)); the margin;
  - the best set found is rebuilt and its kept polygon measured directly by the shoelace formula;
  - 300 random sets of k vertices: shoelace area of the kept polygon = A - (sum of run polygons), and none beats the optimum.
Small polygons: the dynamic programme against brute force over all sets (exact).
Own construction (float to build, exact afterwards): the one-defect 89-gon of the table in section 7 (d = 4, G = 2.79), rounded to
whole numbers by this program, and the regular 89-gon rounded the same way (which must NOT be a counterexample).
"""

from __future__ import annotations

import itertools
import json
import math
import random
import sys
from fractions import Fraction as F
from pathlib import Path

from convex_polygon_fewer_vertices_fable_common import area2, cross, eps_bounds, strictly_convex_ccw

random.seed(11)
FAIL = []


def check(cond: bool, what: str) -> None:
    if not cond:
        FAIL.append(what)
        print("FAIL:", what)


def run_costs(pts, k: int):
    """cost[i][r] = twice the area of the polygon v_i, v_(i+1), ..., v_(i+r+1) (the vertices i+1..i+r are dropped), r = 0..k."""
    n = len(pts)
    cost = []
    for i in range(n):
        row = [0]
        for r in range(1, k + 1):
            poly = [pts[(i + j) % n] for j in range(r + 2)]
            row.append(area2(poly) if r <= 2 else row[-1] + cross(pts[i], pts[(i + r) % n], pts[(i + r + 1) % n]))
        cost.append(row)
    return cost


def least_loss_exact_k(pts, k: int):
    """Least twice-loss over all sets of exactly k dropped vertices, and one best set."""
    n = len(pts)
    assert 1 <= k <= n - 3
    cost = run_costs(pts, k)
    best_val, best_set = None, None
    for start in range(k + 1):  # among k + 1 consecutive vertices one is kept
        # table[at][c]: least loss with vertex start+at kept and c vertices dropped among start+1 .. start+at-1
        table = [dict() for _ in range(n + 1)]
        table[0][0] = (0, None)
        for at in range(n):
            here = table[at]
            if not here:
                continue
            row = cost[(start + at) % n]
            for c, (val, _) in here.items():
                for r in range(0, min(k - c, n - at - 1) + 1):
                    nv = val + row[r]
                    tgt = table[at + r + 1]
                    old = tgt.get(c + r)
                    if old is None or nv < old[0]:
                        tgt[c + r] = (nv, (at, c))
        end = table[n].get(k)
        if end is not None and (best_val is None or end[0] < best_val):
            best_val = end[0]
            dropped = []
            at, c = n, k
            while at > 0:
                pat, pc = table[at][c][1]
                dropped.extend((start + j) % n for j in range(pat + 1, at))
                at, c = pat, pc
            best_set = sorted(dropped)
    return best_val, best_set


def kept_area2(pts, dropped) -> int:
    d = set(dropped)
    return area2([p for i, p in enumerate(pts) if i not in d])


def loss_by_runs(pts, dropped) -> int:
    n = len(pts)
    d = set(dropped)
    total = 0
    for i in range(n):
        if i in d or (i + 1) % n not in d:
            continue
        r = 0
        while (i + r + 1) % n in d:
            r += 1
        total += area2([pts[(i + j) % n] for j in range(r + 2)])
    return total


def brute_least_loss(pts, k: int) -> int:
    A2 = area2(pts)
    return min(A2 - kept_area2(pts, drop) for drop in itertools.combinations(range(len(pts)), k))


def self_test() -> None:
    cases = 0
    for _ in range(60):
        n = random.randint(5, 11)
        ang = sorted(random.uniform(0, 2 * math.pi) for _ in range(n))
        pts = [(round(1e6 * math.cos(t) * 2), round(1e6 * math.sin(t))) for t in ang]
        if not strictly_convex_ccw(pts):
            continue
        for k in range(1, n - 2):
            val, best = least_loss_exact_k(pts, k)
            check(val == brute_least_loss(pts, k), f"dynamic programme differs from brute force, n = {n}, k = {k}")
            check(len(best) == k and area2(pts) - kept_area2(pts, best) == val, "best set rebuilt")
            cases += 1
    print(f"exact: own dynamic programme = brute force over all sets on {cases} (polygon, k) cases, n <= 11")


def examine(pts, k: int, name: str, expect_counterexample: bool = True):
    n = len(pts)
    check(strictly_convex_ccw(pts), f"{name}: not strictly convex / not once round")
    A2 = area2(pts)
    val, best = least_loss_exact_k(pts, k)
    check(len(best) == k and len(set(best)) == k, f"{name}: best set has k members")
    check(A2 - kept_area2(pts, best) == val, f"{name}: shoelace area of the best kept polygon agrees")
    lo, hi = eps_bounds(n)
    is_counter = val > k * hi * A2
    not_counter = val <= k * lo * A2
    check(is_counter == expect_counterexample and (is_counter or not_counter), f"{name}: counterexample = {is_counter}, expected {expect_counterexample}")
    margin = F(val, A2) / (k * hi)
    worst_random = None
    for _ in range(300):
        drop = random.sample(range(n), k)
        direct = A2 - kept_area2(pts, drop)
        check(direct == loss_by_runs(pts, drop), f"{name}: loss is not the sum over runs")
        check(direct >= val, f"{name}: a random set beats the optimum")
        worst_random = direct if worst_random is None else min(worst_random, direct)
    # local moves around the optimum: exchange one dropped vertex for one kept vertex
    bs = set(best)
    better = 0
    for a in best:
        for b in range(n):
            if b in bs:
                continue
            if A2 - kept_area2(pts, (bs - {a}) | {b}) < val:
                better += 1
    check(better == 0, f"{name}: a single exchange improves the 'optimum'")
    runs = sorted(len(list(g)) for key, g in itertools.groupby([(i in bs) for i in range(n)] * 1) if key)
    print(f"  {name}: n = {n}, k = {k}: least loss/(k eps_high(n) A) = {float(margin):.8f}; largest kept area/A = {float(1 - F(val, A2)):.10f} "
          f"vs 1 - k eps(n) = {float(1 - k * hi):.10f}; run lengths of the best set (cut at index 0): {runs}")
    return margin


def defect_polygon(n: int, d: int, G: float, half: list[tuple[float, float]], scale: int = 10**10):
    """Section 7: n - d points on the unit circle at angles pi/2 + G f/2 + j f, and the points (+-X f, 1 - Y f^2)."""
    f = 2 * math.pi / (n - d - 1 + G)
    pts = [(math.cos(math.pi / 2 + G * f / 2 + j * f), math.sin(math.pi / 2 + G * f / 2 + j * f)) for j in range(n - d)]
    xs = sorted([(x, y) for x, y in half] + [(-x, y) for x, y in half], reverse=True)  # after a_m the x-coordinate falls from +g to -g
    pts += [(x * f, 1 - y * f * f) for x, y in xs]
    return [(round(scale * x), round(scale * y)) for x, y in pts]


def main() -> None:
    self_test()
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("problems/convex_polygon_fewer_vertices/result.json")
    record = json.loads(path.read_text())
    stated = {77: F(100002, 100000), 89: F(100013, 100000), 135: F(1000004, 1000000)}
    print("exact: the three recorded polygons")
    for entry in record["polygons"]:
        n, k = entry["n"], entry["k"]
        pts = [tuple(p) for p in entry["vertices"]]
        check(all(type(c) is int for p in pts for c in p) and len(pts) == n, "whole numbers, n points")
        margin = examine(pts, k, f"recorded {n}-gon")
        check(margin >= stated[n], f"margin stated in section 7 for n = {n} is not reached: {float(margin)}")
        check(n in (3 * k - 1, 3 * k), "n = 3k - 1 or 3k")
    print("exact after rounding: own construction from the table of section 7, and regular polygons as a control")
    m = examine(defect_polygon(89, 4, 2.79, [(0.82, 0.39), (0.38, 0.05)]), 30, "own one-defect 89-gon (d = 4, G = 2.79)")
    check(m > 1, "own 89-gon")
    examine(defect_polygon(77, 6, 4.793, [(1.416, 1.0411), (0.8266, 0.4562), (0.381, 0.1219)]), 26, "own one-defect 77-gon (d = 6, G = 4.793)")
    reg = [(round(10**10 * math.cos(2 * math.pi * j / 89)), round(10**10 * math.sin(2 * math.pi * j / 89))) for j in range(89)]
    val, _ = least_loss_exact_k(reg, 30)
    lo, hi = eps_bounds(89)
    ratio = F(val, area2(reg)) / (30 * lo)
    # rounding the coordinates to 10^-10 changes each ear by about 10^-7 of itself, and the best set picks the favourable ones
    check(abs(ratio - 1) < F(1, 10**6) and val <= 30 * hi * area2(reg), "regular 89-gon (rounded): the least loss is k eps(n) A up to rounding, and it is no counterexample")
    print(f"  regular 89-gon rounded to 10^-10: least loss/(k eps(n) A) = {float(ratio):.12f} (no counterexample, as Lemma 5 says)")
    # the shape described in section 7 against the recorded 89-gon (float, description only)
    rec = next(e for e in record["polygons"] if e["n"] == 89)
    mine = defect_polygon(89, 4, 2.79, [(0.82, 0.39), (0.38, 0.05)])
    rp = [tuple(p) for p in rec["vertices"]]
    dist = min(max(abs(rp[(i + s) % 89][0] - mine[i][0]) + abs(rp[(i + s) % 89][1] - mine[i][1]) for i in range(89)) for s in range(89))
    print(f"  recorded 89-gon against the shape of the table (best rotation of the labels): largest coordinate difference {dist} units of 10^-10")


if __name__ == "__main__":
    main()
    print("FAIL" if FAIL else "OK")
    sys.exit(1 if FAIL else 0)
