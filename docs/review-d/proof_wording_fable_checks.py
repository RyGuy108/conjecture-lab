"""Checks by account D (reviewer) of steps that were added to twelve PROOF.md files on 2026-12-28.

Run from the repository root:  uv run python docs/review-d/proof_wording_fable_checks.py
It imports nothing from problems/. Everything is exact (fractions, whole numbers, sympy), except the last part,
the count of cyclic polygons with given sides, which is in floating point and is evidence only.
Exit 0 when no check fails.
"""
from fractions import Fraction
from itertools import combinations
import random
fails = 0
def need(ok, what):
    global fails
    if not ok:
        fails += 1; print("FAIL", what)

# r_stable_second_hypersimplex, section 3: the points e_i + e_j, circular distance >= r, span R^n (n >= 2r + 1).
def rank(rows):
    rows = [[Fraction(x) for x in r] for r in rows]; rk = 0
    for c in range(len(rows[0])):
        p = next((i for i in range(rk, len(rows)) if rows[i][c] != 0), None)
        if p is None: continue
        rows[rk], rows[p] = rows[p], rows[rk]
        for i in range(len(rows)):
            if i != rk and rows[i][c] != 0:
                f = rows[i][c] / rows[rk][c]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[rk])]
        rk += 1
    return rk
count = 0
for r in range(1, 6):
    for n in range(2 * r + 1, 2 * r + 8):
        pts = [[1 if l in (i, j) else 0 for l in range(n)] for i, j in combinations(range(n), 2) if min(j - i, n - j + i) >= r]
        need(rank(pts) == n, f"dimension n={n} r={r}"); count += 1
        if n == 2 * r:  # never
            pass
# below the range (n = 2r) the points do not span: the statement needs n >= 2r + 1
for r in range(2, 6):
    n = 2 * r
    pts = [[1 if l in (i, j) else 0 for l in range(n)] for i, j in combinations(range(n), 2) if min(j - i, n - j + i) >= r]
    need(rank(pts) < n, f"n = 2r should fail, r={r}")
print("hypersimplex dimension cases", count)

# monotone_linked_pairs, section 1: t(n,k) - t(n-1,k) = m - k + 1 for mk + 1 <= n <= (m+1)k, m >= k.
def t(n, k):
    if n <= k * k: return 0
    return sum((x - k + 1) * (x - k) // 2 for x in ((n + i - 1) // k for i in range(1, k + 1)))
count = 0
for k in range(1, 9):
    for m in range(k, k + 12):
        for n in range(m * k + 1, (m + 1) * k + 1):
            need(n > k * k + k * (m - k), "n > k^2 + kD")
            need(t(n, k) - t(n - 1, k) == m - k + 1, f"t step n={n} k={k}"); count += 1
print("t(n,k) steps", count)

# unique_k_factor_degrees, section 5: p numbers in 0..p-1, at most two neighbouring values, even sum: a graph exists.
# Built by the step of the proof: start from any graph with e edges and move an edge while two degrees differ by 2 or more.
rng = random.Random(3); count = 0
for p in range(1, 13):
    for a in range(0, p):
        for q in range(0, p + 1):
            if (q and a + 1 > p - 1) or (p * a + q) % 2: continue
            e = (p * a + q) // 2
            edges = set(rng.sample(list(combinations(range(p), 2)), e))
            while True:
                deg = [sum(v in ed for ed in edges) for v in range(p)]
                u = max(range(p), key=deg.__getitem__); v = min(range(p), key=deg.__getitem__)
                if deg[u] - deg[v] < 2: break
                nb = lambda x: {y for y in range(p) if (min(x, y), max(x, y)) in edges}
                w = next(iter(nb(u) - nb(v) - {v}))          # exists by the argument of the proof
                edges.remove((min(u, w), max(u, w))); edges.add((min(v, w), max(v, w)))
            need(sorted(deg) == sorted([a] * (p - q) + [a + 1] * q), f"degrees p={p} a={a} q={q}"); count += 1
print("degree sequences", count)

# tournament_hall_exponent, after (4): floor(x^2/4) <= C(j,2) + 2 gives x^2 <= 2j^2 - 2j + 9 <= (3j/2)^2 for j >= 6.
count = 0
for j in range(0, 400):
    for x in range(0, 900):
        if x * x // 4 <= j * (j - 1) // 2 + 2:
            need(x * x <= 2 * j * j - 2 * j + 9, "step to 9")
            if j >= 6: need(4 * x * x <= 9 * j * j, "3j/2")
            count += 1
need(not all(x * x <= 2 * 5 * 5 - 10 + 8 for x in range(0, 40) if x * x // 4 <= 12), "with 8 in place of 9 the bound should fail for j = 5")
print("pairs (j, x)", count)

# fractional_defect_two_colours, Lemma 4: sums and balanced rows and columns of the board.
M = [[1, 69, 1, 4, 69], [69, 1, 69, 11, 28], [0, 0, 0, 69, 69]]
rows = [Fraction(sum(r), 69) for r in M]; cols = [Fraction(sum(r[j] for r in M), 69) for j in range(5)]
need([sum(r) for r in M] == [144, 178, 138] and [c * 69 for c in cols] == [70, 70, 70, 84, 166], "sums")
need([abs(x - Fraction(5, 2)) < Fraction(1, 2) for x in rows] == [True, True, False], "balanced rows are 1 and 2")
need([abs(x - Fraction(3, 2)) < Fraction(1, 2) for x in cols] == [True] * 4 + [False], "balanced columns are the first four")
need(all(abs(x - Fraction(5, 2)) < Fraction(3, 2) for x in rows) and all(abs(x - Fraction(3, 2)) < Fraction(3, 2) for x in cols), "(b)")
need(abs(rows[0] - Fraction(5, 2)) == Fraction(57, 138) and abs(rows[1] - Fraction(5, 2)) == Fraction(11, 138), "distances 28.5/69 and 5.5/69")

# inverse_thue_morse_primes, section 4 (iii): y^2 = v + 8(y - 2) + 24/5 with v = y^2 - 8y + 56/5 (coefficients of 1, y, y^2).
v = (Fraction(56, 5), -8, 1); s = (v[0] - 16 + Fraction(24, 5), v[1] + 8, v[2])
need(s == (0, 0, 1), "y^2")

# symmetric_hitting_times, section 4: eigenvalues of the Laplacian of the complete multipartite graph with a parts of size b.
import sympy
count = 0
for a in range(2, 5):
    for b in range(1, 5):
        N = a * b
        L = sympy.Matrix(N, N, lambda i, j: (a - 1) * b if i == j else (0 if i // b == j // b else -1))
        ev = L.eigenvals()
        want = {0: 1}; want[(a - 1) * b] = want.get((a - 1) * b, 0) + a * (b - 1); want[a * b] = want.get(a * b, 0) + a - 1
        want = {k: m for k, m in want.items() if m}
        need({int(k): m for k, m in ev.items()} == want, f"eigenvalues a={a} b={b}"); count += 1
print("multipartite graphs", count)

# cyclic_polygon_product, section 1 (floating point).
# Count the cyclic polygons with given sides: solutions u = 1/(2R) in (0, 1/a_1] of
#    sum_i arcsin(a_i u) = pi                       (centre inside or on the polygon), or
#    sum_{i>=2} arcsin(a_i u) = arcsin(a_1 u)       (centre outside), a_1 the largest side.
# Sign changes on a fine grid, refined by bisection; random sides with a_1 < sum of the others.
import math
def roots(g, hi, steps=4000):
    xs = [hi * (i + 1) / steps for i in range(steps)]
    vals = [g(x) for x in xs]
    count = 0
    for i in range(steps - 1):
        if vals[i] == 0 or vals[i] * vals[i + 1] < 0:
            count += 1
    if vals[-1] == 0:
        count += 1
    return count
rng = random.Random(7)
bad = 0; kinds = [0, 0]; total = 0
for trial in range(3000):
    n = rng.randint(3, 9)
    a = sorted((rng.random() ** rng.choice((1, 3)) + 1e-3 for _ in range(n)), reverse=True)
    if rng.random() < 0.3:
        a[0] = (sum(a[1:])) * rng.uniform(0.6, 0.9999)      # one long side: centre often outside
        a.sort(reverse=True)
    if a[0] >= sum(a[1:]):
        continue
    total += 1
    hi = 1 / a[0]
    asin = lambda x: math.asin(min(1.0, x))
    g1 = lambda u: sum(asin(x * u) for x in a) - math.pi
    g2 = lambda u: sum(asin(x * u) for x in a[1:]) - asin(a[0] * u)
    r1, r2 = roots(g1, hi), roots(g2, hi)
    h_end = sum(asin(x * hi) for x in a[1:])
    expect = (1, 0) if h_end > math.pi / 2 + 1e-9 else (0, 1)
    if abs(h_end - math.pi / 2) > 1e-6 and (r1, r2) != expect:
        bad += 1
        print("differs", a, r1, r2, expect)
    kinds[0] += r1; kinds[1] += r2
print("cyclic polygons: lists of sides", total, "first kind", kinds[0], "second kind", kinds[1], "lists without exactly one solution", bad)
need(bad == 0, "cyclic polygon count")

print("failures", fails)
raise SystemExit(1 if fails else 0)
