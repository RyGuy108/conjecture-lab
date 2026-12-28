"""Section 5 of problems/election_solution_points/PROOF.md, computed again by account D (reviewer), in floating point.

Run from the repository root:  uv run python docs/review-d/election_solution_points_fable_table.py
Nothing is imported from problems/. Five voters in the plane, majority rule.  eps(x) is the supremum over y of the third
largest of the five numbers |v - x| - |v - y|.  For three given voters the least of their three numbers is a concave function
of y, so its maximum is found by two nested ternary searches; eps(x) is the largest of the ten maxima.  The rows of the table
of PROOF.md are recomputed as printed there (distances to three decimals).  Evidence only, as all floating point.
"""
import itertools
import math

V = [(4.0, 8.0), (6.0, 3.0), (11.0, 14.0), (1.0, 5.0), (9.0, 2.5)]
fails = 0


def need(ok, what):
    global fails
    if not ok:
        fails += 1
        print("FAIL", what)


def third(x, y):
    return sorted(math.dist(v, x) - math.dist(v, y) for v in V)[2]      # third largest of five = third smallest


def best_for(x, three):
    """max over y of the least gain of three voters: a concave function of y, so two nested ternary searches find it."""
    def gain(y):
        return min(math.dist(v, x) - math.dist(v, y) for v in three)

    def along(y0):
        lo, hi = -10.0, 25.0
        for _ in range(90):
            m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
            if gain((y0, m1)) < gain((y0, m2)):
                lo = m1
            else:
                hi = m2
        return gain((y0, (lo + hi) / 2)), (lo + hi) / 2

    lo, hi = -10.0, 25.0
    for _ in range(90):
        m1, m2 = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if along(m1)[0] < along(m2)[0]:
            lo = m1
        else:
            hi = m2
    y0 = (lo + hi) / 2
    value, y1 = along(y0)
    return value, (y0, y1)


def eps(x):
    """eps(x) is the largest, over the ten sets of three voters, of the value above (if positive)."""
    return max(best_for(x, three) for three in itertools.combinations(V, 3))


# the table of PROOF.md: x, printed value of the paper, y, three voters, value given as computed
ROWS = [((5.504, 4.998), 0.261, (3.75, 7.5), (0, 2, 3), 0.7988),
        ((6.065, 5.935), 0.235, (5.25, 3.5), (1, 3, 4), 0.6436),
        ((5.469, 4.525), 0.251, (3.5, 7.5), (0, 2, 3), 1.0059)]
PRINTED = {0: ("3.358", "0.559", "10.547", "9.737", "4.504", "3.717"),
           1: ("2.936", "0.901", "5.151", "4.507", "4.518", "3.881"),
           2: ("3.773", "0.707", "10.971", "9.925", "4.494", "3.536")}
for k, (x, printed, y, who, given) in enumerate(ROWS):
    dists = []
    gains = []
    for i in who:
        a, b = math.dist(V[i], x), math.dist(V[i], y)
        dists += [f"{a:.3f}", f"{b:.3f}"]
        gains.append(a - b)
    need(tuple(dists) == PRINTED[k], f"row {k + 1}: distances {dists}")
    need(min(gains) > 2 * printed, f"row {k + 1}: the least gain is not well above the printed value")
    value, y_best = eps(x)
    need(abs(value - given) < 5e-4, f"row {k + 1}: eps computed {value:.5f}, PROOF.md has {given}")
    need(value >= min(gains) - 1e-9, f"row {k + 1}")
    print(f"row {k + 1}: x = {x}, printed in the paper {printed}; gains of the three voters at y = {y}: "
          + ", ".join(f"{g:.3f}" for g in gains) + f"; eps(x) computed {value:.4f} at y = ({y_best[0]:.3f}, {y_best[1]:.3f})")

# the least value: a pattern search downhill from each of the three places and from the centre of mass ends at the same point
ends = []
for start in [r[0] for r in ROWS] + [(6.2, 6.5)]:
    x, value = start, eps(start)[0]
    step = 0.2
    while step > 1e-5:
        moved = False
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            z = (x[0] + dx * step, x[1] + dy * step)
            t = eps(z)[0]
            if t < value - 1e-10:
                x, value, moved = z, t, True
                break
        if not moved:
            step /= 2
    ends.append((x, value))
    print(f"downhill from {start}: ends at ({x[0]:.4f}, {x[1]:.4f}) with eps = {value:.5f}")
for x, value in ends:
    need(math.dist(x, (5.1784, 5.7557)) < 2e-3 and abs(value - 0.44254) < 2e-4, f"end point {x} {value}")

# the statement on convexity: eps(2, 0.5) against the mean of eps(2, 2) and eps(2, -1)
a, b, c = eps((2.0, 2.0))[0], eps((2.0, -1.0))[0], eps((2.0, 0.5))[0]
print(f"eps(2, 2) = {a:.4f}, eps(2, -1) = {b:.4f}, mean {(a + b) / 2:.4f}, eps(2, 0.5) = {c:.4f}")
need(a <= 3.521 + 1e-6 and b <= 5.221 + 1e-6 and c >= 4.415 - 1e-6 and c > (a + b) / 2, "convexity example")
print("failures", fails)
raise SystemExit(1 if fails else 0)
