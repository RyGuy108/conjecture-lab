"""Reviewer's own check of problems/convex_polygon_fewer_vertices/PROOF.md (account D, model claude-fable-5-2).

Run from the repo root:
    uv run python docs/review-d/convex_polygon_fewer_vertices_fable_own.py [path to the folder's result.json]

Nothing is imported from problems/; the folder's result.json is read as data (three polygons and two defects).
Areas of polygons with whole coordinates are whole numbers (twice the area); eps(n), c(n) and the like come from mpmath
with 40 digits. Parts marked (floating point) are evidence only.

 1. Lemma 1 on random convex polygons (floating point), and Theorem 1 by going through all sets of n - k vertices of
    random convex polygons with whole coordinates, for nine pairs (n, k).
 2. Section 3: s > 1/8 and G(1) > 0 for 24k <= 7n, n <= 400; section 4: the ten extra pairs, and that N_k - 1 fails.
 3. Lemma 5 on regular polygons, all sets, n <= 14 (floating point).
 4. Theorem 2 (a) and the remark after it, and Theorem 3 (b): the comparisons for n <= 300.
 5. Theorem 2 (b): for the three recorded polygons the least loss over all sets of exactly k vertices, by a count
    around the polygon in whole numbers, against k eps(n) A.
 6. Theorem 2 (c): D of the two defects (the small one over all 64 subsets, both by a shortest path), 3 delta/D.
 7. Lemma 6 on polygons with the small defect, n = 24, ..., 60: least loss for every k <= n/2 against e (k - D_P)
    (floating point), and the limit e/(eps(n) A) = 1 + 3 delta/n + O(1/n^2).
 8. Lemma 8, Lemma 9 and the upper bound of Theorem 3 (a) for (9, 2) and (14, 3) on random polygons (floating point).
 9. Lemma 10: (8) for every k >= 2 and 5k - 1 <= n <= 600; the numbers of section 11.
10. A wrong record for the folder's verify.py: a closed polygon that goes round twice. With --spiral=PATH the record is written to PATH
    (the other parts of the record are copied from result.json); verify.py accepts it, which it should not.
"""

from __future__ import annotations

import itertools
import json
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

from mpmath import mp, mpf

mp.dps = 40
checks = 0
fails: list[str] = []
rng = random.Random(20270101)


def need(cond: bool, what: str) -> None:
    global checks
    checks += 1
    if not cond and len(fails) < 20:
        fails.append(what)


def eps(n) -> mpf:
    return 4 * mp.sin(mp.pi / n) ** 2 / n


def cc(n) -> mpf:
    return mp.tan(mp.pi / n) * mp.tan(2 * mp.pi / n) / n


def area2(pts) -> int | Fraction | float:
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))


def strictly_convex(pts) -> bool:
    n = len(pts)
    for i in range(n):
        a, b, c = pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        if (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) <= 0:
            return False
    # one turn only: the angles of the edges go around once
    turns = sum(1 for i in range(n) if math.atan2(pts[(i + 1) % n][1] - pts[i][1], pts[(i + 1) % n][0] - pts[i][0])
                > math.atan2(pts[(i + 2) % n][1] - pts[(i + 1) % n][1], pts[(i + 2) % n][0] - pts[(i + 1) % n][0]))
    return turns == 1


def convex_by_definition(pts) -> bool:
    """Every other corner lies strictly to the left of every side (exact for whole numbers and fractions)."""
    n = len(pts)
    return all((pts[(i + 1) % n][0] - pts[i][0]) * (pts[j][1] - pts[i][1]) - (pts[(i + 1) % n][1] - pts[i][1]) * (pts[j][0] - pts[i][0]) > 0
               for i in range(n) for j in range(n) if j != i and j != (i + 1) % n)


def spiral(n: int, scale: int = 10**9):
    """A closed polygon with n corners that goes round twice and turns left at every corner. It is not a convex polygon."""
    theta = 4 * math.pi / n
    return [(round(scale * (1 + theta * theta / 2 * i / n) * math.cos(i * theta)), round(scale * (1 + theta * theta / 2 * i / n) * math.sin(i * theta))) for i in range(n)]


def part10(record: dict, write: str | None) -> None:
    """The two tests of convexity in the folder's verify.py (written again here from their description) accept the spiral."""
    accepted = []
    for n in (16, 24, 40, 60):
        p = spiral(n)
        t = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        left_turns = all(t(p[i - 2], p[i - 1], p[i]) > 0 for i in range(n))
        fan = all(t(p[0], p[i], p[i + 1]) > 0 for i in range(1, n - 1))
        need(left_turns and fan and not convex_by_definition(p), f"the spiral with {n} corners")
        accepted.append(n)
    if write:
        p = spiral(16)
        ears = min((p[i][0] - p[i - 1][0]) * (p[(i + 1) % 16][1] - p[i - 1][1]) - (p[i][1] - p[i - 1][1]) * (p[(i + 1) % 16][0] - p[i - 1][0]) for i in range(16))
        out = dict(record)
        out["polygons"] = [{"n": 16, "k": 1, "penalty": ears, "vertices": [list(q) for q in p]}]
        Path(write).write_text(json.dumps(out))
    print(f"10. A closed polygon that goes round twice (n = {accepted}) turns left at every corner and has all triangles p_0 p_i p_(i+1) positive,")
    print("    and it is not convex. The three recorded polygons are convex by the definition (part 5)." + (f" Wrong record written to {write}." if write else ""))


def random_polygon(n: int, whole: bool = True, near_regular: bool = False):
    while True:
        if near_regular:
            angles = [2 * math.pi * (i + rng.uniform(-0.02, 0.02)) / n for i in range(n)]
        else:
            angles = sorted(rng.uniform(0, 2 * math.pi) for _ in range(n))
        a, b, t = rng.uniform(0.3, 1), rng.uniform(0.3, 1), rng.uniform(-1, 1)
        pts = [(a * math.cos(x) + t * b * math.sin(x), b * math.sin(x)) for x in angles]
        if whole:
            pts = [(round(10**7 * x), round(10**7 * y)) for x, y in pts]
        if strictly_convex(pts):
            return pts


def part1() -> None:
    worst = 0.0
    for _ in range(3000):
        n = rng.randint(4, 12)
        p = random_polygon(n, whole=False, near_regular=rng.random() < 0.3)
        A = area2(p) / 2
        ears = [abs(area2([p[i - 1], p[i], p[(i + 1) % n]])) / 2 for i in range(n)]
        lhs, rhs = sum(e ** (1 / 3) for e in ears), n * (float(eps(n)) * A) ** (1 / 3)
        need(lhs <= rhs * (1 + 1e-12), "Lemma 1")
        worst = max(worst, lhs / rhs)
    least = {}
    for n, k, trials in ((4, 1, 300), (5, 1, 300), (6, 1, 300), (6, 2, 300), (7, 2, 300), (8, 2, 300), (9, 2, 200), (10, 2, 100), (10, 3, 100)):
        e = eps(n)
        for trial in range(trials):
            p = random_polygon(n, near_regular=trial % 3 == 0)
            A2 = area2(p)
            best = max(area2([p[i] for i in keep]) for keep in itertools.combinations(range(n), n - k))
            ratio = (1 - mpf(best) / A2) / (k * e)  # the part lost, in units of k eps(n)
            need(ratio < 1, f"Theorem 1 for ({n}, {k})")
            least[(n, k)] = max(least.get((n, k), mpf(0)), ratio)
    print(f"1. Lemma 1 on 3000 polygons (floating point), largest quotient {worst:.6f}; Theorem 1 on 2200 polygons with whole")
    print("   coordinates, all sets: the loss is below k eps(n) A each time; largest loss/(k eps(n) A):",
          ", ".join(f"({n},{k}) {float(v):.6f}" for (n, k), v in least.items()))


def s_value(n: int, k: int) -> mpf:
    rho = eps(n - 1) / eps(n)
    return (k - (k - 1) * rho) / (1 - (k - 1) * eps(n - 1))


def test_section4(n: int, k: int) -> bool:
    den = 1 - (k - 1) * eps(n - 1)
    s = s_value(n, k)
    return 2 * k < n and 0 < den <= 1 and s > 0 and n * (1 + mp.cbrt(s) + mp.cbrt(s) ** 2) - 6 * k >= 0


def part2() -> None:
    low = mpf(9)
    for n in range(7, 401):
        for k in range(2, 7 * n // 24 + 1):
            s = s_value(n, k)
            low = min(low, s)
            a = mp.cbrt(s)
            need(s > mpf(1) / 8 and n * (1 + a + a * a) - 6 * k > 0 and 0 < 1 - (k - 1) * eps(n - 1) < 1, f"s and G(1) at ({n}, {k})")
    N = [4, 6, 10, 13, 17, 20, 24, 27, 30, 34, 37, 41]
    extra = [(n, k) for k in range(2, 13) for n in range(N[k - 1], 50) if 7 * n < 24 * k]
    need(extra == [(6, 2), (10, 3), (13, 4), (17, 5), (20, 6), (27, 8), (30, 9), (34, 10), (37, 11), (41, 12)], "the list of extra pairs")
    for n, k in extra:
        need(test_section4(n, k) and n - 1 >= N[k - 2] and 3 * k <= n, f"extra pair ({n}, {k})")
    for k in range(2, 13):
        need(not test_section4(N[k - 1] - 1, k), f"N_k - 1 fails for k = {k}")
    print(f"2. s > 1/8 and G(1) > 0 for all 24k <= 7n, n <= 400 (least s {float(low):.4f}); the ten extra pairs pass the test of section 4, N_k - 1 fails it.")


def part3() -> None:
    count = 0
    for n in range(4, 15):
        pts = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        A = n / 2 * math.sin(2 * math.pi / n)
        for k in range(1, n // 2 + 1):
            if n - k < 3:
                continue
            value = A * (1 - k * float(eps(n)))
            best = max(area2([pts[i] for i in keep]) / 2 for keep in itertools.combinations(range(n), n - k))
            if value >= math.pi / 2:
                need(abs(best - value) < 1e-12, f"Lemma 5 at ({n}, {k})")
                count += 1
            else:
                need(best >= value - 1e-12, f"the formula is a lower bound at ({n}, {k})")
    print(f"3. (floating point) Lemma 5: regular n-gons, n <= 14, all sets: the largest area is A (1 - k eps(n)) in all {count} cases with the condition.")


def part4() -> None:
    a = b = c = 0
    for n in range(7, 301):
        for k in range(1, n // 2 + 1):
            if 2 * k < n <= 3 * k - 2:
                need((k - 1) * eps(n - 1) > k * eps(n), f"Theorem 2 (a) at ({n}, {k})")
                a += 1
                if n >= 11:
                    need((k - 1) * cc(n - 1) > k * cc(n), f"Theorem 3 (b) at ({n}, {k})")
                    need((n - 1) * mp.tan(mp.pi / (n - 1)) * (1 + (k - 1) * cc(n - 1)) < 2 + mp.pi / 2, f"the condition of Lemma 11 at ({n}, {k})")
                    c += 1
            elif n >= 3 * k - 1 and k >= 2:
                need((k - 1) * eps(n - 1) < k * eps(n), f"the remark of section 6 at ({n}, {k})")
                b += 1
    print(f"4. (k-1) eps(n-1) > k eps(n) for the {a} pairs with 2k < n <= 3k - 2, n <= 300, and < for the {b} pairs with n >= 3k - 1; Theorem 3 (b) for {c} pairs.")


def least_loss(pts, k: int) -> int:
    """Least twice-area lost when exactly k vertices are dropped (whole coordinates)."""
    n = len(pts)
    best = None
    ext = pts + pts
    pre = [0]
    for i in range(2 * n - 1):
        pre.append(pre[-1] + ext[i][0] * ext[i + 1][1] - ext[i + 1][0] * ext[i][1])

    def cost(i: int, r: int) -> int:  # the polygon ext[i], ..., ext[i + r + 1]
        j = i + r + 1
        return pre[j] - pre[i] + ext[j][0] * ext[i][1] - ext[i][0] * ext[j][1]

    for start in range(k + 1):  # one of k + 1 neighbours is kept
        INF = None
        dp = {(start, 0): 0}
        layer = [[INF] * (k + 1) for _ in range(n + 1)]
        layer[0][0] = 0  # position p means the kept vertex start + p
        for p in range(n):
            for used in range(k + 1):
                v = layer[p][used]
                if v is None:
                    continue
                for r in range(0, k - used + 1):
                    q = p + r + 1
                    if q > n:
                        break
                    w = v + cost(start + p, r)
                    if layer[q][used + r] is None or w < layer[q][used + r]:
                        layer[q][used + r] = w
        v = layer[n][k]
        if v is not None and (best is None or v < best):
            best = v
    return best


def part5(record: dict) -> None:
    out = []
    for poly in record["polygons"]:
        n, k = poly["n"], poly["k"]
        pts = [tuple(p) for p in poly["vertices"]]
        need(len(pts) == n and strictly_convex(pts) and convex_by_definition(pts) and all(type(x) is int for p in pts for x in p), f"the polygon for ({n}, {k})")
        loss = least_loss(pts, k)
        margin = mpf(loss) / (k * eps(n) * area2(pts))
        need(margin > 1, f"Theorem 2 (b) for ({n}, {k})")
        out.append(f"({n}, {k}) {mp.nstr(margin, 9)}")
    print("5. Theorem 2 (b): least loss over all sets of exactly k vertices, divided by k eps(n) A: " + ", ".join(out) + ".")


def chain_of(defect: dict) -> tuple[list[tuple[Fraction, Fraction]], Fraction]:
    den = defect["denominator"]
    G = Fraction(defect["gap"], den)
    g = G / 2
    inner = [(Fraction(x, den), Fraction(y, den)) for x, y in defect["points"]]
    q = [(-g - 1, (g + 1) ** 2 / 2), (-g, g * g / 2)] + inner + [(g, g * g / 2), (g + 1, (g + 1) ** 2 / 2)]
    return q, G


def defect_D(q) -> Fraction:
    """Largest |T| - 2 cut(T) over subsets T of the inner points q[1..-2], by a path over the kept points."""
    m = len(q)

    def cut2(i: int, j: int) -> Fraction:  # twice the area between the chain q[i..j] and the segment q[i] q[j]
        return abs(area2(q[i : j + 1]))

    best = {0: Fraction(0)}
    for j in range(1, m):
        best[j] = max(best[i] + (j - i - 1) - cut2(i, j) for i in range(j) if j - i - 1 == 0 or (i >= 0 and j <= m - 1))
    return best[m - 1]


def part6(record: dict) -> None:
    out = []
    for number, defect in enumerate(record["defects"]):
        q, G = chain_of(defect)
        d = len(q) - 4
        need(G >= 1 and all((q[i + 1][0] - q[i][0]) * (q[i + 2][1] - q[i + 1][1]) - (q[i + 1][1] - q[i][1]) * (q[i + 2][0] - q[i + 1][0]) > 0
                            for i in range(len(q) - 2)), "G >= 1 and Q turns left everywhere")
        need(all(q[i][0] < q[i + 1][0] for i in range(len(q) - 1)), "X increases along Q")
        D = defect_D(q)
        if d <= 8:
            inner = list(range(1, len(q) - 1))
            brute = max(Fraction(len(T)) - (abs(area2(q)) - abs(area2([q[i] for i in range(len(q)) if i not in T])))
                        for r in range(len(inner) + 1) for T in itertools.combinations(inner, r))
            need(brute == D, "D by all subsets and by a path")
        delta = d + 1 - G
        ratio = 3 * delta / D
        if number == 0:
            need(G == Fraction(69, 25) and delta == Fraction(56, 25) and D == Fraction(221, 100) and ratio == Fraction(672, 221), "the small defect")
        else:
            need(ratio > Fraction(3098, 1000) and d == 24, "the second defect gives more than 3.098")
        need(ratio > Fraction(*defect["ratio"]), "3 delta/D is above the recorded ratio")
        out.append(f"d = {d}, G = {float(G):.4f}, delta = {float(delta):.4f}, D = {float(D):.6f}, 3 delta/D = {float(ratio):.6f}")
    print("6. Theorem 2 (c), in fractions: " + "; ".join(out) + ".")


def defect_polygon(q, G: Fraction, n: int):
    d = len(q) - 4
    f = 2 * math.pi / (n - d - 1 + float(G))
    m = n - d
    circle = [(math.cos(math.pi / 2 + float(G) * f / 2 + j * f), math.sin(math.pi / 2 + float(G) * f / 2 + j * f)) for j in range(m)]
    gap = [(float(x) * f, 1 - float(y) * f * f) for x, y in reversed(q[2:-2])]  # from a_m to a_1 the x-coordinate falls
    return circle + gap, f, m


def part7(record: dict) -> None:
    q, G = chain_of(record["defects"][0])
    d = len(q) - 4
    delta = float(d + 1 - G)
    tested = 0
    for n in range(24, 61, 4):
        pts, f, m = defect_polygon(q, G, n)
        need(strictly_convex(pts), f"P_n is convex, n = {n}")
        A2 = area2(pts)
        e = math.sin(f) * (1 - math.cos(f))
        W = [m - 1] + list(range(m, n)) + [0]
        DP = max(len(T) - (A2 - area2([pts[i] for i in range(n) if i not in T])) / 2 / e for r in range(len(W) + 1) for T in itertools.combinations(W, r))
        for k in range(1, n // 2 + 1):
            loss = float_least_loss(pts, k) / 2
            need(loss >= e * (k - DP) - 1e-12, f"Lemma 6 at n = {n}, k = {k}")
            tested += 1
    errs = []
    for n in (1000, 2000, 4000):
        pts, f, m = defect_polygon(q, G, n)
        A = area2(pts) / 2
        e = math.sin(f) * (1 - math.cos(f))
        errs.append((e / (float(eps(n)) * A) - 1 - 3 * delta / n) * n * n)
    need(max(abs(x) for x in errs) < 50 and abs(errs[0] - errs[2]) < 1, "e/(eps(n) A) = 1 + 3 delta/n + O(1/n^2)")
    print(f"7. (floating point) Lemma 6 on P_n with the small defect, n = 24, 28, ..., 60, every k <= n/2: {tested} cases; "
          f"(e/(eps(n) A) - 1 - 3 delta/n) n^2 = {errs[0]:.3f}, {errs[1]:.3f}, {errs[2]:.3f} at n = 1000, 2000, 4000.")


def float_least_loss(pts, k: int) -> float:
    n = len(pts)
    ext = pts + pts
    pre = [0.0]
    for i in range(2 * n - 1):
        pre.append(pre[-1] + ext[i][0] * ext[i + 1][1] - ext[i + 1][0] * ext[i][1])
    best = math.inf
    for start in range(k + 1):
        layer = [[math.inf] * (k + 1) for _ in range(n + 1)]
        layer[0][0] = 0.0
        for p in range(n):
            for used in range(k + 1):
                v = layer[p][used]
                if v == math.inf:
                    continue
                for r in range(0, k - used + 1):
                    q = p + r + 1
                    if q > n:
                        break
                    i, j = start + p, start + q
                    w = v + pre[j] - pre[i] + ext[j][0] * ext[i][1] - ext[i][0] * ext[j][1]
                    if w < layer[q][used + r]:
                        layer[q][used + r] = w
        best = min(best, layer[n][k])
    return best


def outside(p):
    """alpha_i, l_i, kappa_i and T_i of a convex polygon, the triangles from intersections of lines (floating point)."""
    n = len(p)
    e = [(p[(i + 1) % n][0] - p[i][0], p[(i + 1) % n][1] - p[i][1]) for i in range(n)]
    det = lambda u, v: u[0] * v[1] - u[1] * v[0]
    E = [det(e[i - 1], e[i]) / 2 for i in range(n)]
    kappa = [2 * det(e[i - 1], e[(i + 1) % n]) / (det(e[i - 1], e[i]) * det(e[i], e[(i + 1) % n])) for i in range(n)]
    T = []
    for i in range(n):
        u, v = e[i - 1], e[(i + 1) % n]
        if det(u, v) <= 1e-14:
            T.append(math.inf)
            continue
        # the point p[i] + a u = p[i + 1] - b v beyond the side i
        w = (p[(i + 1) % n][0] - p[i][0], p[(i + 1) % n][1] - p[i][1])
        a = det(w, v) / det(u, v)
        x = (p[i][0] + a * u[0], p[i][1] + a * u[1])
        T.append(abs(area2([p[i], p[(i + 1) % n], x])) / 2)
    return E, kappa, T


def part8() -> None:
    worst9 = 0.0
    for _ in range(2000):
        n = rng.randint(5, 12)
        p = random_polygon(n, whole=False, near_regular=rng.random() < 0.4)
        A = area2(p) / 2
        E, kappa, T = outside(p)
        for i in range(n):
            ok = (kappa[i] <= 1e-9) if T[i] == math.inf else abs(1 / T[i] - kappa[i]) < 1e-5 * abs(kappa[i]) + 1e-9  # very short sides lose digits
            need(ok, "T_i = 1/kappa_i")
        z = [rng.uniform(-1, 1) for _ in range(n)]
        mean = sum(z) / n
        z = [x - mean for x in z]
        lhs = sum(kappa[i] * z[i] ** 2 for i in range(n))
        rhs = 2 * sum(z[i - 1] * z[i] / E[i] for i in range(n))
        need(lhs >= rhs - 1e-9 * (abs(lhs) + abs(rhs) + 1), "Lemma 8")
        total = sum(0 if t == math.inf else 1 / t for t in T)
        need(total >= n / (float(cc(n)) * A) * (1 - 1e-12), "Lemma 9")
        worst9 = max(worst9, n / (float(cc(n)) * A) / total)
    worst = {}
    for n, k, trials in ((9, 2, 1500), (14, 3, 400)):
        c = float(cc(n))
        for trial in range(trials):
            p = random_polygon(n, whole=False, near_regular=trial % 2 == 0)
            A = area2(p) / 2
            E, kappa, T = outside(p)
            best = min(sum(T[i] for i in I) for I in itertools.combinations(range(n), k)
                       if all((j - i) % n not in (1, n - 1) for i in I for j in I if i != j))
            need(best <= k * c * A * (1 + 1e-12), f"Theorem 3 (a), upper bound, ({n}, {k})")
            worst[(n, k)] = max(worst.get((n, k), 0.0), best / (k * c * A))
    print(f"8. (floating point) Lemma 8 and Lemma 9 on 2000 polygons (largest quotient in Lemma 9: {worst9:.6f}); the best k sides to leave out cost")
    print("   at most k c(n) A: " + ", ".join(f"({n},{k}) largest quotient {v:.6f}" for (n, k), v in worst.items()) + ".")


def part9() -> None:
    closest = None
    for n in range(9, 601):
        for k in range(2, (n + 1) // 5 + 1):
            s = (k - (k - 1) * cc(n - 1) / cc(n)) / (1 + (k - 1) * cc(n - 1))
            need(mpf(2 * k) / n <= s < 1, f"Lemma 10 at ({n}, {k})")
            gap = s - mpf(2 * k) / n
            if closest is None or gap < closest[0]:
                closest = (gap, n, k, s)
    t92 = 9 * mp.tan(mp.pi / 9) * (1 + 2 * cc(9))
    t81 = 8 * mp.tan(mp.pi / 8) * (1 + cc(8))
    t61 = 6 * mp.tan(mp.pi / 6) * (1 + cc(6))
    t71 = 7 * mp.tan(mp.pi / 7) * (1 + cc(7))
    t104 = 10 * mp.tan(mp.pi / 10) * (1 + 4 * cc(10))
    lim = 2 + mp.pi / 2
    need(abs(t92 - mpf("3.4980")) < mpf("1e-4") and abs(t81 - mpf("3.4852")) < mpf("1e-4") and t92 < lim and t81 < lim, "3.4980 and 3.4852")
    need(abs(t61 - mpf("4.041")) < mpf("1e-3") and abs(t71 - mpf("3.661")) < mpf("1e-3") and t104 < mpf("3.5561") < lim, "4.041, 3.661, 3.556")
    for n in range(9, 601):
        for k in range(2, (n + 1) // 5 + 1):
            need(n * mp.tan(mp.pi / n) * (1 + k * cc(n)) <= t92, f"tau at ({n}, {k}) is at most the value at (9, 2)")
    need(abs(1 - 2 * eps(5) - 1 / mp.sqrt(5)) < mpf("1e-30"), "1 - 2 eps(5) = 1/sqrt 5")
    print(f"9. Lemma 10 for all k >= 2, 5k - 1 <= n <= 600; closest at (n, k) = ({closest[1]}, {closest[2]}): s = {float(closest[3]):.4f}, 2k/n = {2 * closest[2] / closest[1]:.4f};")
    print(f"   tau(9, 2) = {float(t92):.4f}, tau(8, 1) = {float(t81):.4f}, tau(6, 1) = {float(t61):.3f}, tau(7, 1) = {float(t71):.3f}, tau(10, 4) = {float(t104):.4f}, 2 + pi/2 = {float(lim):.4f}.")


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--spiral=")]
    write = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--spiral=")), None)
    path = Path(args[0]) if args else Path("problems/convex_polygon_fewer_vertices/result.json")
    record = json.loads(path.read_text())
    part1()
    part2()
    part3()
    part4()
    part5(record)
    part6(record)
    part7(record)
    part8()
    part9()
    part10(record, write)
    print(f"{checks} checks")
    if fails:
        print("FAIL:", "; ".join(fails))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
