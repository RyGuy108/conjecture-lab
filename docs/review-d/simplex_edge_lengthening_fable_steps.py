"""Reviewer's check of problems/simplex_edge_lengthening/PROOF.md, step by step.

Run from the repo root:
    uv run python docs/review-d/simplex_edge_lengthening_fable_steps.py [number of random simplices per dimension, default 40]

Nothing is imported from the problems folder. Lemma 2 is checked with fractions; everything else with
50 digits (mpmath) and a margin of 10^-25, so those lines are evidence on examples and not a proof.

What is computed, each from the definitions:
  Lemma 2      the coefficients a_k, beta_j (Kaluza) and those of kappa, for rational s, as fractions;
               the identity 1 - (1-b)^s - s b = (1-s) kappa(b)^2 at points of [-1, 1].
  Lemma 3      sum l_i l_j (1 - b_ij)^s <= 1 - 1/m for random B and random weights of both signs.
  Theorem 1    (a) to (d) from coordinates of X and of the simplex with edges d^s.
  Corollary 2  the bound by the product of the edges.
  Theorem 2    the three matrices, existence, both inequalities, equality for the regular simplex.
  Theorem 3    the matrix M, its signature, points y_i, the Jacobian of the projective map; for
               triangles the areas from the angles.
  Proposition 4 the matrix M, and that d_ij + t <= pi, which the proof does not say.
Wrong variants at the end must be noticed.
"""

from __future__ import annotations

import random
import sys
import time
from fractions import Fraction
from itertools import combinations

from mpmath import mp, mpf, matrix, sqrt, acos, asin, cos, sin, cosh, sinh, acosh, pi, det, cholesky, lu_solve, eigsy, factorial, log, exp

mp.dps = 50
EPS = mpf(10) ** -25
checks = 0
failures = 0


def ok(condition: bool, what: str) -> None:
    global checks, failures
    checks += 1
    if not condition:
        failures += 1
        if failures <= 20 and not what.startswith("WRONG"):
            print("FAIL:", what)


# ---------------------------------------------------------------- Lemma 2, with fractions

def lemma2(s: Fraction, terms: int) -> None:
    a = [Fraction(0), s]
    for k in range(1, terms + 2):
        a.append(a[k] * (k - s) / (k + 1))          # a_(k+1) = a_k (k - s)/(k + 1)
    # a_k from the binomial series itself: -(-1)^k binom(s, k)
    binom = Fraction(1)
    for k in range(1, 8):
        binom = binom * (s - (k - 1)) / k
        ok(a[k] == -((-1) ** k) * binom, f"a_{k} for s = {s}")
    ok(all(x > 0 for x in a[1:]), f"a_k > 0, s = {s}")
    g = [a[j + 2] / a[2] for j in range(terms)]
    ok(all(g[j] * g[j] <= g[j - 1] * g[j + 1] for j in range(1, terms - 1)), f"g log-convex, s = {s}")
    beta = [Fraction(0)]
    for k in range(1, terms):
        beta.append(g[k] - sum(beta[j] * g[k - j] for j in range(1, k)))   # g_k = sum_(j=1..k) beta_j g_(k-j)
    ok(all(x >= 0 for x in beta), f"beta_j >= 0, s = {s}")
    ok(sum(beta) < 1 - a[2] / (1 - s), f"partial sums of beta stay below 1 - 1/G(1), s = {s}")
    # root of G as a power series: r^2 = G, r_0 = 1
    r = [Fraction(1)]
    for k in range(1, terms):
        r.append((g[k] - sum(r[j] * r[k - j] for j in range(1, k))) / 2)
    ok(all(x >= 0 for x in r), f"coefficients of kappa >= 0, s = {s}")
    # the identity at some points, with the truncated series and a bound for the tail (coefficients sum to at most 1)
    sf = mpf(s.numerator) / s.denominator
    c1 = sqrt(mpf(a[2].numerator) / a[2].denominator / (1 - sf))
    for b in (mpf(-1) / 2, mpf(-1) / 5, mpf(1) / 7, mpf(1) / 2, mpf(3) / 5):
        kap = c1 * b * sum(mpf(r[j].numerator) / r[j].denominator * b ** j for j in range(terms))
        left = 1 - (1 - b) ** sf - sf * b
        ok(abs(left - (1 - sf) * kap ** 2) < 4 * abs(b) ** terms + EPS, f"identity of Lemma 2, s = {s}, b = {b}")


# ---------------------------------------------------------------- geometry from edge lengths

def gram(dsq, n):
    return matrix([[(dsq[0][j] + dsq[0][k] - dsq[j][k]) / 2 for k in range(1, n + 1)] for j in range(1, n + 1)])


def points(dsq, n):
    """Corners of a simplex with these squared edges: 0 and the rows of the Cholesky factor."""
    lower = cholesky(gram(dsq, n))
    return [[mpf(0)] * n] + [[lower[j, k] for k in range(n)] for j in range(n)]


def volume(dsq, n):
    return sqrt(det(gram(dsq, n))) / factorial(n)


def circumradius(p, n):
    a = matrix([[2 * (p[j][k] - p[0][k]) for k in range(n)] for j in range(1, n + 1)])
    b = matrix([sum(p[j][k] ** 2 - p[0][k] ** 2 for k in range(n)) for j in range(1, n + 1)])
    o = lu_solve(a, b)
    return sqrt(sum((p[0][k] - o[k]) ** 2 for k in range(n)))


def facet_volume(dsq, n, i):
    keep = [j for j in range(n + 1) if j != i]
    sub = [[dsq[a][b] for b in keep] for a in keep]
    return volume(sub, n - 1) if n >= 2 else mpf(1)


def measures(dsq, n):
    v = volume(dsq, n)
    heights = [n * v / facet_volume(dsq, n, i) for i in range(n + 1)]
    inradius = n * v / sum(facet_volume(dsq, n, i) for i in range(n + 1))
    return v, circumradius(points(dsq, n), n), heights, inradius


def random_simplex(rng, n, flat):
    p = [[mpf(rng.randint(-1000, 1000)) / 100 for _ in range(n)] for _ in range(n + 1)]
    if flat:                                     # nearly degenerate: squeeze the last coordinate
        for row in p:
            row[-1] = row[-1] / 500
    return [[sum((p[i][k] - p[j][k]) ** 2 for k in range(n)) for j in range(n + 1)] for i in range(n + 1)]


def power(dsq, s):
    return [[x ** s if x else mpf(0) for x in row] for row in dsq]


def regular(n):
    return [[mpf(0) if i == j else mpf(1) for j in range(n + 1)] for i in range(n + 1)]


def positive_definite(m):
    try:
        cholesky(m)
        return True
    except ValueError:
        return False


# ---------------------------------------------------------------- the checks

def euclidean(rng, n, count, wrong):
    v_star, r_star_big, h_star, r_star = measures(regular(n), n)
    ok(abs(r_star_big ** 2 - mpf(n) / (2 * (n + 1))) < EPS and abs(h_star[0] ** 2 - mpf(n + 1) / (2 * n)) < EPS
       and abs(r_star - h_star[0] / (n + 1)) < EPS, f"constants of the regular simplex, n = {n}")
    for trial in range(count):
        dsq = random_simplex(rng, n, flat=trial % 4 == 3)
        if det(gram(dsq, n)) < mpf(10) ** -12:
            continue
        v, big_r, h, r = measures(dsq, n)
        pairs = list(combinations(range(n + 1), 2))
        edges = [sqrt(dsq[i][j]) for i, j in pairs]
        for s in (mpf(1) / 2, mpf(rng.randint(1, 99)) / 100):
            ds = power(dsq, s)
            ok(positive_definite(gram(ds, n)), f"X^s exists, n = {n}")
            vs, big_rs, hs, rs = measures(ds, n)
            ok(big_rs <= big_r ** s * r_star_big ** (1 - s) + EPS, f"Theorem 1 (a), n = {n}, s = {s}")
            ok(all(hs[i] >= h[i] ** s * h_star[0] ** (1 - s) - EPS for i in range(n + 1)), f"Theorem 1 (b), n = {n}")
            ok(vs >= v ** s * v_star ** (1 - s) - EPS, f"Theorem 1 (c), n = {n}")
            ok(rs >= r ** s * r_star ** (1 - s) - EPS, f"Theorem 1 (d), n = {n}")
            if wrong:
                ok(big_rs >= big_r ** s * r_star_big ** (1 - s), "WRONG: (a) reversed")
        # Corollary 2
        product = mpf(1)
        for e in edges:
            product *= e
        ok(v <= v_star * product ** (mpf(2) / (n + 1)) + EPS, f"Corollary 2, n = {n}")
        # Theorem 2
        mean = sum(edges) / len(edges)
        for t in (mpf(rng.randint(1, 300)) / 100, mpf(1) / 1000, mpf(50)):
            longer = [[mpf(0) if i == j else (sqrt(dsq[i][j]) + t) ** 2 for j in range(n + 1)] for i in range(n + 1)]
            g3 = gram(dsq, n) + 2 * t * gram(power(dsq, mpf(1) / 2), n) + t * t * gram(regular(n), n)
            diff = gram(longer, n) - g3
            ok(max(abs(diff[i, j]) for i in range(n) for j in range(n)) < EPS * (1 + t * t) * 1000, f"the three matrices, n = {n}")
            ok(positive_definite(gram(longer, n)), f"X_t exists, n = {n}")
            vt = volume(longer, n)
            ok(vt ** (mpf(1) / n) >= v ** (mpf(1) / n) + t * v_star ** (mpf(1) / n) - EPS, f"Theorem 2, first form, n = {n}")
            ok(vt >= v * (1 + t / mean) ** n * (1 - EPS), f"Theorem 2, second form, n = {n}")
            if wrong:
                ok(vt >= v * (1 + t / mean) ** (n + 1), "WRONG: exponent n + 1")
                ok(vt >= v * (1 + t / min(edges)) ** n, "WRONG: shortest edge in place of the mean")
    # equality for the regular simplex with edge 3
    reg = [[9 * x for x in row] for row in regular(n)]
    v = volume(reg, n)
    longer = [[mpf(0) if i == j else mpf(16) for j in range(n + 1)] for i in range(n + 1)]
    ok(abs(volume(longer, n) - v * (mpf(4) / 3) ** n) < EPS * 10 ** 6, f"equality for the regular simplex, n = {n}")


def lemma3(rng, m, count, wrong):
    for _ in range(count):
        dim = rng.randint(1, m)
        vec = []
        for _ in range(m):
            w = [mpf(rng.gauss(0, 1)) for _ in range(dim)]
            norm = sqrt(sum(x * x for x in w))
            vec.append([x / norm for x in w])
        c = [[sum(a * b for a, b in zip(vec[i], vec[j])) for j in range(m)] for i in range(m)]
        b = [[mpf(1) / m + mpf(m - 1) / m * c[i][j] if i != j else mpf(1) for j in range(m)] for i in range(m)]
        weights = [mpf(rng.uniform(-3, 3)) for _ in range(m)]
        total = sum(weights)
        if abs(total) < mpf(1) / 100:
            continue
        weights = [w / total for w in weights]
        for s in (mpf(1) / 2, mpf(rng.randint(1, 99)) / 100):
            value = sum(weights[i] * weights[j] * (1 - b[i][j]) ** s for i in range(m) for j in range(m) if i != j)
            ok(value <= 1 - mpf(1) / m + EPS, f"Lemma 3, m = {m}")
            if wrong:
                ok(value <= 1 - mpf(2) / m, "WRONG: Lemma 3 with 1 - 2/m")
    # equality: b_ij = 0 and l_i = 1/m
    ok(abs(sum(mpf(1) / m ** 2 for i in range(m) for j in range(m) if i != j) - (1 - mpf(1) / m)) < EPS, f"Lemma 3, equality, m = {m}")


def lorentz(u, v):
    return sum(a * b for a, b in zip(u[1:], v[1:])) - u[0] * v[0]


def hyperbolic(rng, n, count):
    m = n + 1
    for _ in range(count):
        x = []
        for _ in range(m):
            p = [mpf(rng.gauss(0, 1)) for _ in range(n)]
            x.append([sqrt(1 + sum(a * a for a in p))] + p)
        c = [[-lorentz(x[i], x[j]) if i != j else mpf(1) for j in range(m)] for i in range(m)]
        if abs(det(matrix(c))) < mpf(10) ** -10:
            continue
        d = [[acosh(c[i][j]) if i != j else mpf(0) for j in range(m)] for i in range(m)]
        t = mpf(rng.randint(1, 300)) / 100
        mm = matrix([[-cosh(d[i][j] + t) if i != j else mpf(-1) for j in range(m)] for i in range(m)])
        values, vectors = eigsy(mm)
        ok(sum(1 for k in range(m) if values[k] < 0) == 1 and sum(1 for k in range(m) if values[k] > 0) == n, f"signature of M, n = {n}")
        # Q = M + e^t C is positive definite
        q = mm + exp(t) * matrix(c)
        ok(positive_definite(q), f"Q positive definite, n = {n}")
        # points y_i with Gram matrix M: column k of `vectors` scaled by sqrt|value|; the negative direction is coordinate 0
        order = sorted(range(m), key=lambda k: values[k])
        y = [[vectors[i, k] * sqrt(abs(values[k])) for k in order] for i in range(m)]
        if y[0][0] < 0:
            y = [[-a for a in row] for row in y]
        ok(all(row[0] > 0 for row in y), f"the y_i lie on one sheet, n = {n}")
        ok(all(abs(acosh(-lorentz(y[i], y[j])) - d[i][j] - t) < mpf(10) ** -20 for i in range(m) for j in range(i)), f"distances of the y_i, n = {n}")
        # L x_i = y_i, Jacobian |det L| / |Lv|^(n+1) at points v of X
        xm = matrix([[x[i][k] for i in range(m)] for k in range(m)])
        ym = matrix([[y[i][k] for i in range(m)] for k in range(m)])
        big_l = ym * xm ** -1
        dl = abs(det(big_l))
        for _ in range(5):
            w = [mpf(rng.random()) + mpf(1) / 1000 for _ in range(m)]
            v = [sum(w[i] * x[i][k] for i in range(m)) for k in range(m)]
            norm = sqrt(-lorentz(v, v))
            v = [a / norm for a in v]
            lv = [sum(big_l[k, j] * v[j] for j in range(m)) for k in range(m)]
            ok(lorentz(lv, lv) < 0 and dl / sqrt(-lorentz(lv, lv)) ** (n + 1) > 1, f"Jacobian > 1, n = {n}")
        if n == 2:
            def area(dist):
                total = mpf(0)
                for a, b, e in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
                    la, lb, lc = dist[e][a], dist[e][b], dist[a][b]
                    total += acos((cosh(la) * cosh(lb) - cosh(lc)) / (sinh(la) * sinh(lb)))
                return pi - total
            ok(area([[d[i][j] + t if i != j else mpf(0) for j in range(3)] for i in range(3)]) > area(d), "hyperbolic triangle: the area grows")


def spherical(rng, m, count):
    worst = mpf(0)
    for _ in range(count):
        r = mpf(rng.uniform(0.05, 1.55))
        dim = rng.randint(2, m + 1)
        c = []
        pts = []
        for _ in range(m):
            w = [mpf(rng.gauss(0, 1)) for _ in range(dim)]
            norm = sqrt(sum(a * a for a in w))
            pts.append([cos(r)] + [sin(r) * a / norm for a in w])
        d = [[acos(min(mpf(1), sum(a * b for a, b in zip(pts[i], pts[j])))) if i != j else mpf(0) for j in range(m)] for i in range(m)]
        top = asin(cos(r) ** 2)
        for t in (top, top * mpf(rng.randint(1, 99)) / 100):
            mm = matrix([[cos(d[i][j] + t) if i != j else mpf(1) for j in range(m)] for i in range(m)])
            ok(positive_definite(mm), f"Proposition 4, M positive definite, m = {m}")
            ok(all(d[i][j] + t <= pi + EPS for i in range(m) for j in range(m) if i != j), f"Proposition 4, d + t <= pi, m = {m}")
        worst = max(worst, 2 * r + top - pi)
    ok(worst <= 0, "2 r + arcsin(cos^2 r) <= pi")
    # for all r on a grid: tan r >= 1/2 when r >= pi/4
    ok(all(2 * (pi / 2 * k / 2000) + asin(cos(pi / 2 * k / 2000) ** 2) <= pi + EPS for k in range(1, 2000)), "2 r + arcsin(cos^2 r) <= pi on a grid")
    # three points on a great circle, perimeter near 2 pi: no longer triangle
    gap = mpf(1) / 100
    side = (2 * pi - gap) / 3
    mm = matrix([[cos(side + gap) if i != j else mpf(1) for j in range(3)] for i in range(3)])
    ok(not positive_definite(mm), "sphere: perimeter 2 pi - 0.01 and t = 0.01, no triangle")


def main() -> int:
    global failures
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    start = time.time()
    rng = random.Random(20261228)
    for s in (Fraction(1, 2), Fraction(1, 3), Fraction(9, 10), Fraction(1, 50), Fraction(2, 7)):
        lemma2(s, 60)
    for m in range(2, 8):
        lemma3(rng, m, count, wrong=False)
    for n in range(2, 7):
        euclidean(rng, n, count, wrong=False)
    for n in range(2, 6):
        hyperbolic(rng, n, count)
    for m in range(3, 7):
        spherical(rng, m, count)
    good_checks, good_failures = checks, failures
    # wrong variants: each must fail at least once
    noticed = 0
    for run in (lambda: euclidean(rng, 3, 10, wrong=True), lambda: lemma3(rng, 4, 30, wrong=True)):
        before = failures
        run()
        noticed += failures > before
    failures = good_failures
    print(f"wrong variants noticed: {noticed} of 2 groups")
    print(f"checks {good_checks}, failures {good_failures}, {time.time() - start:.0f} s")
    return 0 if good_failures == 0 and noticed == 2 else 1


if __name__ == "__main__":
    raise SystemExit(main())
