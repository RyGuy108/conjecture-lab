"""CV1 program 6: section 8 of PROOF.md: the two defects, Lemma 6 and the limit in Lemma 7.

Exact (fractions), data from a copy of result.json:
  - G >= 1, the chain Q is strictly convex and its points go from left to right (this is needed and is more than "every turn to the left");
  - D = max over subsets T of the d + 2 inner points of |T| - 2 cut(T): own dynamic programme; brute force over all 64 subsets for d = 4
    (cut(T) directly as the difference of two shoelace areas); for d = 24 the dynamic programme against 4000 random subsets and single
    changes of the best set; the dynamic programme against brute force on random convex chains with up to 14 inner points;
  - 3 delta/D for both defects.
Floating point (evidence):
  - Lemma 6 over ALL sets S with |S| <= n/2 on random one-defect polygons (n <= 14), with G >= 1; and the same with G < 1, to see where
    the condition G >= 1 matters;
  - Lemma 6 for the polygons P_n of Lemma 7 with the defect d = 4, against the least loss over all sets of exactly k vertices
    (own dynamic programme of program 5);
mpmath 30 digits (evidence): D_(P_n) - D = O(f^2), A = pi (1 + O(f^2)), e/(eps(n) A) = 1 + 3 delta/n + O(n^-2), for n up to 10^6, and from
  which n on the bound of Lemma 6 is above k eps(n) A for k = ceil(n/r).
"""

from __future__ import annotations

import itertools
import json
import math
import random
import sys
from fractions import Fraction as F
from pathlib import Path

import mpmath as mp

from convex_polygon_fewer_vertices_fable_common import area2, cross
from convex_polygon_fewer_vertices_fable_polygons import least_loss_exact_k

random.seed(23)
mp.mp.dps = 30
FAIL = []


def check(cond: bool, what: str) -> None:
    if not cond:
        FAIL.append(what)
        print("FAIL:", what)


# ---------- the chain Q and D ----------
def chain_of(G, pts):
    g = G / 2
    return [(-g - 1, (g + 1) ** 2 / 2), (-g, g * g / 2)] + list(pts) + [(g, g * g / 2), (g + 1, (g + 1) ** 2 / 2)]


def two_cut(chain, dropped) -> object:
    """Twice the area between the chain and the chain without the dropped inner points: difference of two shoelace areas."""
    kept = [p for i, p in enumerate(chain) if i not in dropped]
    return abs(area2(chain)) - abs(area2(kept))


def D_brute(chain):
    inner = range(1, len(chain) - 1)
    best = None
    for size in range(len(chain) - 1):
        for T in itertools.combinations(inner, size):
            v = len(T) - two_cut(chain, set(T))
            if best is None or v > best[0]:
                best = (v, T)
    return best


def D_dp(chain):
    """Longest path: keep index 0 and the last index; going from kept i to kept j drops i+1..j-1 and cuts the polygon i..j."""
    last = len(chain) - 1
    best = [None] * (last + 1)
    best[0] = (0, None)
    for j in range(1, last + 1):
        for i in range(j):
            poly = chain[i : j + 1]
            cut2 = abs(area2(poly)) if j - i >= 2 else 0
            v = best[i][0] + (j - i - 1) - cut2
            if best[j] is None or v > best[j][0]:
                best[j] = (v, i)
    T = []
    j = last
    while j > 0:
        i = best[j][1]
        T.extend(range(i + 1, j))
        j = i
    return best[last][0], tuple(sorted(T))


def convex_left_to_right(chain) -> bool:
    return all(chain[i][0] < chain[i + 1][0] for i in range(len(chain) - 1)) and all(cross(chain[i - 1], chain[i], chain[i + 1]) > 0 for i in range(1, len(chain) - 1))


def defects_exact(record) -> dict:
    # the dynamic programme against brute force on random convex chains
    cases = 0
    while cases < 40:
        d = random.randint(1, 12)
        G = F(random.randint(100, 100 * (d + 1) - 1), 100)
        g = G / 2
        xs = sorted({F(random.randint(int(-g * 1000) + 1, int(g * 1000) - 1), 1000) for _ in range(d)})
        if len(xs) != d:
            continue
        pts = [(x, x * x / 2 * F(random.randint(0, 90), 100) + (g * g / 2 - x * x / 2) * 0 - F(random.randint(0, 30), 100) * (g * g - x * x) / 2) for x in xs]
        ch = chain_of(G, pts)
        if not convex_left_to_right(ch):
            continue
        check(D_dp(ch)[0] == D_brute(ch)[0], "D: dynamic programme differs from brute force")
        cases += 1
    print(f"exact: own dynamic programme for D = brute force over all subsets on {cases} random convex chains (d <= 12)")
    out = {}
    for entry in record["defects"]:
        den = entry["denominator"]
        G = F(entry["gap"], den)
        pts = [(F(x, den), F(y, den)) for x, y in entry["points"]]
        d = len(pts)
        ch = chain_of(G, pts)
        check(G >= 1, "G >= 1")
        check(convex_left_to_right(ch), f"d = {d}: chain Q strictly convex, left to right")
        D, T = D_dp(ch)
        check(len(T) - two_cut(ch, set(T)) == D, "D: best set rebuilt from the definition")
        delta = d + 1 - G
        if d <= 6:
            Db, Tb = D_brute(ch)
            check(Db == D, "D: brute force over all subsets")
        else:
            for _ in range(4000):
                S = {i for i in range(1, len(ch) - 1) if random.random() < random.choice([0.2, 0.5, 0.8])}
                check(len(S) - two_cut(ch, S) <= D, "D: a random subset is better")
            for i in range(1, len(ch) - 1):
                S = set(T) ^ {i}
                check(len(S) - two_cut(ch, S) <= D, "D: a single change is better")
            for i, j in itertools.combinations(range(1, len(ch) - 1), 2):
                S = set(T) ^ {i, j}
                check(len(S) - two_cut(ch, S) <= D, "D: a double change is better")
        ratio = 3 * delta / D
        check(ratio > F(*entry["ratio"]), "3 delta/D above the recorded ratio")
        print(f"  defect d = {d}, G = {float(G)}: delta = {delta} = {float(delta):.4f}, D = {float(D):.10f}, best T (indices in Q) = {T}, "
              f"3 delta/D = {float(ratio):.8f} > {entry['ratio'][0]}/{entry['ratio'][1]}")
        if d == 4:
            check(G == F(69, 25) and delta == F(56, 25) and D == F(221, 100) and ratio == F(672, 221), "the numbers of the small example in section 8")
            parts = [two_cut(ch, {1}), two_cut(ch, {6}), two_cut(ch, {3, 4})]
            check(T == (1, 3, 4, 6) and sum(parts) == two_cut(ch, set(T)), "best set: a_1, a_m and the two inner points")
            print(f"    2 cut of the three runs: {[float(p) for p in parts]} (section 8 prints 0.463, 0.463, 0.864)")
            check([round(float(p), 3) for p in parts] == [0.463, 0.463, 0.864], "the three printed areas")
        else:
            check(F(3098, 1000) < ratio, "3 delta/D > 3.098")
            check(abs(float(G) - 14.4231) < 1e-12 and abs(float(delta) - 10.5769) < 1e-9 and abs(float(D) - 10.2397) < 1e-4 and abs(float(ratio) - 3.09877) < 1e-5, "the printed numbers of the large defect")
        out[d] = (G, pts, D, delta)
    return out


# ---------- Lemma 6 on small polygons, all sets ----------
def one_defect_polygon(m: int, d: int, G: float):
    """a_1..a_m on the unit circle with steps f = 2 pi/(m - 1 + G), a_1 at angle pi/2 + G f/2, and d random points in the gap."""
    f = 2 * math.pi / (m - 1 + G)
    circ = [(math.cos(math.pi / 2 + G * f / 2 + j * f), math.sin(math.pi / 2 + G * f / 2 + j * f)) for j in range(m)]
    a1, am = circ[0], circ[-1]
    for _ in range(200):
        ts = sorted(random.uniform(0.02, 0.98) for _ in range(d))
        pts = []
        for t in ts:  # from a_m towards a_1, pushed outwards
            x = am[0] + t * (a1[0] - am[0])
            y = am[1] + t * (a1[1] - am[1])
            r = math.hypot(x, y)
            lift = random.uniform(0.0, 1.0) * (1 - r) * random.choice([0.3, 0.9, 1.2, 2.0])
            pts.append((x * (1 + lift / r), y * (1 + lift / r)))
        poly = circ + pts
        n = len(poly)
        if all(cross(poly[i - 2], poly[i - 1], poly[i]) > 1e-12 for i in range(n)) and all(cross(poly[0], poly[i], poly[i + 1]) > 0 for i in range(1, n - 1)):
            return poly, f
    return None, f


def lemma6_all_sets(G_low: float, G_high_of_d, label: str, expect_ok: bool) -> None:
    tested = 0
    violations = 0
    worst = 0.0
    second_case_seen = 0
    where = set()
    for _ in range(260):
        d = random.randint(1, 3)
        m = random.randint(d + 3, 11 - d + 3) if d < 3 else random.randint(d + 3, d + 6)
        G = random.uniform(G_low, G_high_of_d(d))
        poly, f = one_defect_polygon(m, d, G)
        if poly is None:
            continue
        n = m + d
        if n < 2 * d + 3 or n > 14:
            continue
        e = math.sin(f) * (1 - math.cos(f))
        A2 = area2(poly)
        W = [m - 1] + list(range(m, n)) + [0]

        def loss(S):
            return (A2 - area2([p for i, p in enumerate(poly) if i not in S])) / 2

        DP_ = max(len(T) - loss(set(T)) / e for size in range(len(W) + 1) for T in itertools.combinations(W, size))
        tested += 1
        for k in range(1, n // 2 + 1):
            for S in itertools.combinations(range(n), k):
                gap = loss(set(S)) - e * (k - DP_)
                if gap < -1e-9 * e:
                    violations += 1
                    worst = min(worst, gap / e)
                    where.add((n, d, k))
                if k == m - 2 and set(S) == set(range(1, m - 1)):
                    second_case_seen += 1
    status = "no violation" if violations == 0 else f"{violations} violations, worst (loss - e (k - D_P))/e = {worst:.4f}, at (n, d, k) in {sorted(where)}"
    print(f"  float: Lemma 6 over all sets S, {label}: {tested} polygons; sets of the second case met {second_case_seen} times; {status}")
    if expect_ok:
        check(violations == 0, f"Lemma 6 violated with {label}")


# ---------- the polygons P_n of Lemma 7 ----------
def P_n(n: int, G, pts, mpf=float):
    """Section 7/8: n - d points on the unit circle and the d points (X f, 1 - Y f^2), in counterclockwise order."""
    d = len(pts)
    two_pi = 2 * (mp.pi if mpf is not float else math.pi)
    cos, sin = (mp.cos, mp.sin) if mpf is not float else (math.cos, math.sin)
    f = two_pi / (n - d - 1 + mpf(G))
    half_pi = two_pi / 4
    circ = [(cos(half_pi + mpf(G) * f / 2 + j * f), sin(half_pi + mpf(G) * f / 2 + j * f)) for j in range(n - d)]
    extra = [(mpf(x) * f, 1 - mpf(y) * f * f) for x, y in sorted(pts, reverse=True)]
    return circ + extra, f


def lemma6_on_P_n(defect) -> None:
    G, pts, D, delta = defect
    Gf, ptsf = float(G), [(float(x), float(y)) for x, y in pts]
    d = len(pts)
    for n, ks in [(40, [13, 20]), (89, [30, 44]), (120, [40, 41]), (150, [50])]:
        poly, f = P_n(n, Gf, ptsf)
        m = n - d
        check(all(cross(poly[i - 2], poly[i - 1], poly[i]) > 0 for i in range(n)), f"P_{n} is convex")
        e = math.sin(f) * (1 - math.cos(f))
        A2 = area2(poly)
        W = [m - 1] + list(range(m, n)) + [0]

        def loss(S):
            return (A2 - area2([p for i, p in enumerate(poly) if i not in S])) / 2

        DP_ = max(len(T) - loss(set(T)) / e for size in range(len(W) + 1) for T in itertools.combinations(W, size))
        eps = 4 / n * math.sin(math.pi / n) ** 2
        for k in ks:
            val, _ = least_loss_exact_k(poly, k)
            least = val / 2
            bound = e * (k - DP_)
            check(least >= bound * (1 - 1e-9), f"Lemma 6 fails on P_{n}, k = {k}")
            print(f"  float: P_{n} (defect d = {d}), k = {k}: least loss/(k eps A) = {least / (k * eps * A2 / 2):.8f}, bound of Lemma 6/(k eps A) = {bound / (k * eps * A2 / 2):.8f}, D_P = {DP_:.6f}")


def limit(defect, r: F) -> None:
    G, pts, D, delta = defect
    d = len(pts)
    Gm = mp.mpf(G.numerator) / G.denominator
    g = Gm / 2
    mid = [(mp.mpf(x.numerator) / x.denominator, mp.mpf(y.numerator) / y.denominator) for x, y in pts]
    ideal = chain_of(Gm, mid)
    Dm = mp.mpf(D.numerator) / D.denominator
    dl = mp.mpf(delta.numerator) / delta.denominator

    def stats(n: int):
        """For P_n, from the definitions: convex at the defect?, D_(P_n), area A, e, eps(n), distance of the scaled chain from Q."""
        f = 2 * mp.pi / (n - d - 1 + Gm)
        # the chain a_2, a_1, defect, a_m, a_(m-1) in the coordinates X = x/f, Y = (1 - y)/f^2 (left to right)
        arc = lambda t: (-mp.sin(t) / f, (1 - mp.cos(t)) / f**2)  # the point of the circle at angle pi/2 + t
        ch = [arc((g + 1) * f), arc(g * f)] + mid + [arc(-g * f), arc(-(g + 1) * f)]
        convex = convex_left_to_right(ch)
        dev = max(abs(p[0] - q[0]) + abs(p[1] - q[1]) for p, q in zip(ch, ideal))
        e = mp.sin(f) * (1 - mp.cos(f))
        unit = 2 * e / f**3  # loss/e = f^3 (scaled area)/e = (twice the scaled area)/unit
        last = len(ch) - 1
        best = [mp.mpf(0)] + [None] * last
        for j in range(1, last + 1):
            best[j] = max(best[i] + (j - i - 1) - (abs(area2(ch[i : j + 1])) / unit if j - i >= 2 else 0) for i in range(j))
        top = [(-mp.sin(g * f), mp.cos(g * f))] + [(x * f, 1 - y * f * f) for x, y in mid] + [(mp.sin(g * f), mp.cos(g * f))]
        gap_area = sum(abs(top[i][0] * top[i + 1][1] - top[i + 1][0] * top[i][1]) for i in range(len(top) - 1)) / 2
        A = (n - d - 1) * mp.sin(f) / 2 + gap_area
        eps = mp.mpf(4) / n * mp.sin(mp.pi / n) ** 2
        return convex, best[last], A, e, eps, dev, f

    rows = []
    for n in [10**2, 10**3, 10**4, 10**5, 10**6]:
        convex, D_P, A, e, eps, dev, f = stats(n)
        rows.append((n, str(convex), float((D_P - Dm) / f**2), float((A / mp.pi - 1) / f**2), float((e / (eps * A) - 1 - 3 * dl / n) * n * n), float(dev / f**2)))
    print(f"  mpmath: defect d = {d}; columns n, convex at the defect, (D_P - D)/f^2, (A/pi - 1)/f^2, n^2 (e/(eps A) - 1 - 3 delta/n), (distance of the scaled chain from Q)/f^2")
    for row in rows:
        print("     n = %-8d %-5s %+.5f  %+.5f  %+.5f  %.5f" % row)
    check(all(r_[1] == "True" for r_ in rows[2:]), f"P_n is not convex for large n (d = {d})")
    for col in (2, 3, 4, 5):  # bounded, and settled in the last two rows: the terms are of the stated order
        vals = [abs(r_[col]) for r_ in rows]
        check(max(vals) < 50 * max(1.0, float(d)) ** 3 and abs(vals[-1] - vals[-2]) <= 0.02 * max(1.0, vals[-1]), f"an error term is not of the stated order (column {col}, d = {d})")
    # from which n on is P_n convex, and the bound e (k - D_P)/(k eps A) of Lemma 6 above 1 for k = ceil(n/r) (the least k with n <= r k)?
    grid = list(range(2 * d + 3, 1200)) + sorted({int(1200 * 1.03**i) for i in range(1, 330)})
    last_not_convex = last_not_above = None
    for n in grid:
        convex, D_P, A, e, eps, dev, f = stats(n)
        k = -((-n * r.denominator) // r.numerator)
        if not convex:
            last_not_convex = n
        if not convex or e * (k - D_P) / (k * eps * A) <= 1:
            last_not_above = n
    print(f"  mpmath: d = {d}, r = {float(r)}: on the grid n = {grid[0]}..{grid[-1]} P_n is convex for all tested n > {last_not_convex}; "
          f"with k = ceil(n/r) the bound of Lemma 6 is above k eps(n) A for all tested n > {last_not_above}")
    check(last_not_above is None or last_not_above < grid[-1] // 10, "the bound does not become larger than k eps(n) A")


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("problems/convex_polygon_fewer_vertices/result.json")
    record = json.loads(path.read_text())
    defects = defects_exact(record)
    lemma6_all_sets(1.0, lambda d: d + 0.95, "G >= 1", True)
    lemma6_all_sets(0.15, lambda d: 0.98, "G < 1 (outside the lemma)", False)
    lemma6_on_P_n(defects[4])
    limit(defects[4], F(304, 100))
    limit(defects[24], F(3098, 1000))
    print("FAIL" if FAIL else "OK")
    sys.exit(1 if FAIL else 0)
