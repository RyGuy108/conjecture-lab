"""Reviewer's own small checks for the audit notes of 2027-01-01 (account D, model claude-fable-5-2).

Run from the repository root:  uv run python docs/review-d/audit_small_checks_fable_own.py

 1. problems/convex_polygon_fewer_vertices/verify.py, the function strictly_convex (loaded as the object under test),
    against a reference written here: the points are strictly convex in counterclockwise order exactly when every
    corner turns left and the directions of the sides go round once.  All lists of 3, 4 and 5 points of a 4 x 4 grid,
    lists of 6 points of a 3 x 3 grid, and some figures that go round twice.
 2. a067599_fixed_point: 32 * 9^2 = 2592 solves the equation m P^e = c 10^(L+l) + P 10^l + e with c = a(32) = 25,
    although 9 is no prime, so 2592 is no fixed point (a(2592) = 2534).
 3. a182510_xor_zeros: the number of k <= 2^20 with |a(k)| <= 2k + 5, counted from k = 0 and from k = 2.
Whole numbers only.
"""
import importlib.util
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve()
while not (ROOT / "problems").is_dir():
    ROOT = ROOT.parent


def ok(cond, what):
    if not cond:
        print("FAIL:", what)
        sys.exit(1)


def reference(pts):
    n = len(pts)
    dirs = [(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]) for i in range(n)]
    if any(d == (0, 0) for d in dirs):
        return False
    if any(dirs[i][0] * dirs[(i + 1) % n][1] - dirs[i][1] * dirs[(i + 1) % n][0] <= 0 for i in range(n)):
        return False
    upper = [dy > 0 or (dy == 0 and dx > 0) for dx, dy in dirs]
    return sum(1 for i in range(n) if not upper[i] and upper[(i + 1) % n]) == 1


def part1():
    spec = importlib.util.spec_from_file_location("cv", ROOT / "problems" / "convex_polygon_fewer_vertices" / "verify.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    test = mod.strictly_convex
    count = convex = 0
    grid4 = [(x, y) for x in range(4) for y in range(4)]
    grid3 = [(x, y) for x in range(3) for y in range(3)]
    for size, grid in ((3, grid4), (4, grid4), (5, grid4), (6, grid3)):
        for pts in itertools.product(grid, repeat=size):
            pts = list(pts)
            r = reference(pts)
            ok(test(pts) == r, f"strictly_convex differs from the reference at {pts}")
            count += 1
            convex += r
    # figures that go round twice: every corner turns left, but they are not convex polygons
    star = [(0, 30), (-18, -24), (29, 9), (-29, 9), (18, -24)]
    ok(not reference(star) and not test(star), "pentagram")
    twice = [(40, 0), (28, 29), (0, 41), (-29, 29), (-41, 0), (-29, -29), (0, -41), (29, -29),
             (30, 1), (21, 22), (1, 31), (-22, 22), (-31, 1), (-22, -22), (1, -31), (22, -22)]
    ok(not reference(twice) and not test(twice), "a spiral of two turns")
    for pts in ([(0, 0), (4, 0), (4, 4), (0, 4)], [(0, 0), (5, 0), (7, 3), (4, 6), (0, 4)]):
        ok(reference(pts) and test(pts) and not test(pts[::-1]) and not test(pts + pts), "squares and a pentagon")
        ok(not test(pts[:1] + pts) and not test([pts[1], pts[0]] + pts[2:]), "a repeated point, two points exchanged")
    print(f"1. strictly_convex equals the reference on {count} point lists ({convex} of them convex), and refuses the pentagram, "
          "a spiral of two turns, reversed, doubled and repeated lists: ok")


def a067599(n):
    out, p = "", 2
    while n > 1:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            out += f"{p}{e}"
        p += 1
    return int(out)


def part2():
    ok(a067599(32) == 25 and 32 * 9 ** 2 == 25 * 100 + 9 * 10 + 2 == 2592, "the equation at m = 32, P = 9, e = 2")
    ok(a067599(2592) == 2534, "a(2592)")
    ok(not any(a067599(n) == n for n in range(2, 200000)), "no fixed point below 200000")
    print("2. a067599: 32 * 9^2 = 2592 = 25 * 100 + 9 * 10 + 2 solves the equation with the composite P = 9; a(2592) = 2534, "
          "no fixed point; none for n < 200000: ok")


def part3():
    prev2, prev1 = 0, 1   # a(0), a(1)
    small = [True, True]  # |a(k)| <= 2k + 5 at k = 0, 1
    for k in range(2, 2 ** 20 + 1):
        cur = (prev1 ^ k) - prev2
        small.append(abs(cur) <= 2 * k + 5)
        prev2, prev1 = prev1, cur
    print(f"3. a182510: #{{k <= 2^20 : |a(k)| <= 2k + 5}} = {sum(small)} from k = 0, {sum(small[1:])} from k = 1, "
          f"{sum(small[2:])} from k = 2")
    ok(sum(small) == 1623 and sum(small[2:]) == 1621, "the two counts")


if __name__ == "__main__":
    part1()
    part2()
    part3()
    print("OK")
