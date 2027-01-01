"""CV1 program 1: section 1 of PROOF.md (the ears), from the definitions.

Exact (fractions): identity (0); the derivative formulas; that (1) is the condition dS = lambda dA; (2), (3), (4) for arbitrary weights;
the derivative in (5); the two kinds of boundary points in part (i) of the proof of Lemma 2.
Floating point (evidence only): Lemma 1 and Lemma 2 on random, near-regular and near-degenerate polygons, with a hill climb
that tries to push sum E^(1/3) above the bound; Psi at regular polygons; stationarity at the regular polygon.
"""

from __future__ import annotations

import math
import random
import sys
from fractions import Fraction as F

from convex_polygon_fewer_vertices_fable_common import area2, det, strictly_convex_ccw

random.seed(20270101)
FAIL = []


def check(cond: bool, what: str) -> None:
    if not cond:
        FAIL.append(what)
        print("FAIL:", what)


def rational_circle_polygon(n: int, affine: bool = True):
    """n rational points on the unit circle in counterclockwise order, possibly under a rational affine map."""
    while True:
        ts = sorted({F(random.randint(-4000, 4000), 1000) for _ in range(n)})
        if len(ts) != n:
            continue
        pts = [((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)) for t in ts]  # angle 2 atan t increases with t
        if affine:
            a, b, c, d = (F(random.randint(-9, 9), 3) for _ in range(4))
            if a * d - b * c <= 0:
                continue
            pts = [(a * x + b * y, c * x + d * y) for x, y in pts]
        if strictly_convex_ccw(pts):
            return pts


def edges(pts):
    n = len(pts)
    return [(pts[(i + 1) % n][0] - pts[i][0], pts[(i + 1) % n][1] - pts[i][1]) for i in range(n)]


def ears(pts):
    """E_i = area of v_(i-1) v_i v_(i+1) = [e_(i-1), e_i]/2."""
    e = edges(pts)
    n = len(pts)
    return [det(e[i - 1], e[i]) / 2 for i in range(n)]


def add(u, v, a=1, b=1):
    return (a * u[0] + b * v[0], a * u[1] + b * v[1])


# ---------- exact part ----------
def exact_part() -> None:
    # (0): [x,y] z + [y,z] x + [z,x] y = 0
    for _ in range(2000):
        x, y, z = [(random.randint(-99, 99), random.randint(-99, 99)) for _ in range(3)]
        v = add(add((det(x, y) * z[0], det(x, y) * z[1]), (det(y, z) * x[0], det(y, z) * x[1])), (det(z, x) * y[0], det(z, x) * y[1]))
        check(v == (0, 0), "(0) three vectors")
    count = 0
    for n in range(4, 11):
        for _ in range(40):
            pts = rational_circle_polygon(n)
            e = edges(pts)
            E = ears(pts)
            A = F(area2(pts), 2)
            a = [det(e[i - 1], e[i]) for i in range(n)]
            b = [det(e[i - 1], e[(i + 1) % n]) for i in range(n)]
            d = [add(e[i - 1], e[i]) for i in range(n)]
            check(all(x > 0 for x in E), "ears positive")
            for i in range(n):  # (0) with the edges
                lhs = add((a[i] * e[(i + 1) % n][0], a[i] * e[(i + 1) % n][1]), (a[(i + 1) % n] * e[i - 1][0], a[(i + 1) % n] * e[i - 1][1]))
                check(lhs == (b[i] * e[i][0], b[i] * e[i][1]), "(0) edges")
            tau = [F(random.randint(1, 50), 7) for _ in range(n)]  # tau_i belongs to e_i
            p = [1 / (tau[i - 1] * tau[i]) for i in range(n)]
            X = [p[i] * E[i] for i in range(n)]
            S = sum(X)
            lam = F(random.randint(1, 40), 9)  # arbitrary, not S/A: the identities do not need it
            # derivatives: move v_i by delta; everything is exactly linear in delta
            i = random.randrange(n)
            delta = (F(random.randint(-9, 9), 1000), F(random.randint(-9, 9), 1000))
            moved = list(pts)
            moved[i] = add(pts[i], delta)
            E2 = ears(moved)
            A2 = F(area2(moved), 2)
            check(A2 - A == -det(d[i], delta) / 2, "dA")
            check(E2[i] - E[i] == -det(d[i], delta) / 2, "dE_i")
            check(E2[(i + 1) % n] - E[(i + 1) % n] == det(e[(i + 1) % n], delta) / 2, "dE_(i+1)")
            check(E2[i - 1] - E[i - 1] == det(e[i - 2], delta) / 2, "dE_(i-1)")
            check(all(E2[j] == E[j] for j in range(n) if j not in {i, (i + 1) % n, (i - 1) % n}), "other ears fixed")
            # R_i = p_i d_i - p_(i+1) e_(i+1) - p_(i-1) e_(i-2) - lambda d_i ; dS - lambda dA = -[R_i, delta]/2
            R = []
            for j in range(n):
                v = add((p[j] * d[j][0], p[j] * d[j][1]), (p[(j + 1) % n] * e[(j + 1) % n][0], p[(j + 1) % n] * e[(j + 1) % n][1]), 1, -1)
                v = add(v, (p[j - 1] * e[j - 2][0], p[j - 1] * e[j - 2][1]), 1, -1)
                v = add(v, (lam * d[j][0], lam * d[j][1]), 1, -1)
                R.append(v)
            S2 = sum(p[j] * E2[j] for j in range(n))
            check((S2 - S) - lam * (A2 - A) == -det(R[i], delta) / 2, "(1) is dS = lambda dA")
            for j in range(n):
                j1, j2 = (j + 1) % n, (j + 2) % n
                two = 2 * X[j1] + 2 * X[j2] - p[j] * b[j] - 2 * lam * E[j1]  # (2) for index j
                three = 2 * X[j] + 2 * X[j - 1] - p[j1] * b[j] - 2 * lam * E[j]  # (3) for index j
                check(det(R[j1], e[j1]) == two, "(2)")
                check(det(e[j - 1], R[j]) == three, "(3)")
                four = (p[j1] * (X[j1] + X[j2]) - lam * X[j1]) - (p[j] * (X[j - 1] + X[j]) - lam * X[j])
                check(p[j1] * two - p[j] * three == 2 * four, "(4) from (2), (3)")
            # (5): as a function of tau_i alone the sum is c0 + c1/tau_i with c1 = tau_i (X_i + X_(i+1))
            i = random.randrange(n)

            def total(t):
                w = list(tau)
                w[i] = t
                return sum(E[j] / (w[j - 1] * w[j]) for j in range(n))

            t1, t2, t3 = F(3, 5), F(11, 4), F(7, 2)
            c1 = (total(t1) - total(t2)) / (1 / t1 - 1 / t2)
            check(c1 == (total(t1) - total(t3)) / (1 / t1 - 1 / t3), "(5) form c0 + c1/t")
            check(c1 == tau[i] * (X[i] + X[(i + 1) % n]), "(5) derivative -(X_i + X_(i+1))/tau_i")
            count += 1
    print(f"exact: (0), derivatives, (1)-(5) on {count} rational convex polygons, n = 4..10")

    # boundary points of Lemma 2 (i)
    count = 0
    for n in range(4, 10):
        for _ in range(40):
            q = rational_circle_polygon(n - 1)  # P'
            m = n - 1
            tq = [F(random.randint(1, 50), 7) for _ in range(m)]
            Eq = ears(q)
            valq = sum(Eq[j] / (tq[j - 1] * tq[j]) for j in range(m)) * sum(tq) ** 2
            j = random.randrange(m)  # the edge f = q_j -> q_(j+1) with weight tq[j]
            x = F(random.randint(1, 99), 100)
            f = (q[(j + 1) % m][0] - q[j][0], q[(j + 1) % m][1] - q[j][1])
            # first kind: a new vertex on the edge (angle 180 degrees)
            newv = (q[j][0] + x * f[0], q[j][1] + x * f[1])
            P = q[: j + 1] + [newv] + q[j + 1 :]
            tP = tq[:j] + [x * tq[j], (1 - x) * tq[j]] + tq[j + 1 :]
            EP = ears(P)
            check(EP[j + 1] == 0 and F(area2(P), 2) == F(area2(q), 2), "first kind: ear 0, same area")
            valP = sum(EP[i] / (tP[i - 1] * tP[i]) for i in range(n)) * sum(tP) ** 2
            check(valP == valq, "first kind: same value of phi (sum tau)^2")
            # second kind: a doubled vertex (e_(i-1) = 0), weight delta on the edge of length 0
            dl = F(1, 10**6)
            P = q[: j + 1] + [q[j]] + q[j + 1 :]
            tP = tq[:j] + [dl, tq[j]] + tq[j + 1 :]
            EP = ears(P)
            check(EP[j] == 0 and EP[j + 1] == 0, "second kind: two ears 0")
            sP = sum(EP[i] / (tP[i - 1] * tP[i]) for i in range(n))
            sq = sum(Eq[i] / (tq[i - 1] * tq[i]) for i in range(m))
            check(sP == sq - Eq[j] / (tq[j - 1] * tq[j]), "second kind: the terms are those of P' without the one at v_(i-1)")
            check(sP * sum(tP) ** 2 <= valq * (1 + dl / sum(tq)) ** 2, "second kind: value at most (1 + delta')^2 times that of P'")
            count += 1
    print(f"exact: both kinds of boundary points, {count} cases, n = 4..9")


# ---------- floating point part ----------
def eps(n: int) -> float:
    return 4 / n * math.sin(math.pi / n) ** 2


def fl_ears(pts):
    """Ears from the coordinates as exact fractions (a float is a fraction), rounded once at the end: no cancellation."""
    n = len(pts)
    q = [(F(x), F(y)) for x, y in pts]
    out = []
    for i in range(n):
        ax, ay = q[i - 1]
        bx, by = q[i]
        cx, cy = q[(i + 1) % n]
        out.append(float(((bx - ax) * (cy - by) - (by - ay) * (cx - bx)) / 2))
    return out


def fl_area(pts):
    q = [(F(x), F(y)) for x, y in pts]
    return float(sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) / 2)


def lemma1_ratio(pts) -> float:
    n = len(pts)
    E = fl_ears(pts)
    if min(E) <= 0:
        return -1.0
    return sum(x ** (1 / 3) for x in E) / (n * (eps(n) * fl_area(pts)) ** (1 / 3))


def psi(pts, sweeps: int = 400) -> float:
    """Least value of (sum E_i/(tau_(i-1) tau_i)) (sum tau)^2 / A by exact coordinate steps (closed form for one coordinate)."""
    n = len(pts)
    E = fl_ears(pts)
    A = fl_area(pts)
    tau = [1.0] * n
    for _ in range(sweeps):
        for i in range(n):
            c1 = E[i] / tau[i - 1] + E[(i + 1) % n] / tau[(i + 1) % n]
            c0 = sum(E[j] / (tau[j - 1] * tau[j]) for j in range(n) if j != i and j != (i + 1) % n)
            s0 = sum(tau) - tau[i]
            # minimise (c0 + c1/t)(s0 + t)^2: 2 c0 t^2 + c1 t - c1 s0 = 0
            tau[i] = (-c1 + math.sqrt(c1 * c1 + 8 * c0 * c1 * s0)) / (4 * c0) if c0 > 0 else s0
    return sum(E[j] / (tau[j - 1] * tau[j]) for j in range(n)) * sum(tau) ** 2 / A


def random_float_polygon(n: int, kind: str):
    if kind == "circle":
        ang = sorted(random.uniform(0, 2 * math.pi) for _ in range(n))
        pts = [(math.cos(t), math.sin(t)) for t in ang]
    elif kind == "near_regular":
        pts = [(math.cos(2 * math.pi * i / n) + random.gauss(0, 1e-3), math.sin(2 * math.pi * i / n) + random.gauss(0, 1e-3)) for i in range(n)]
    elif kind == "clustered":  # vertices that nearly coincide, and very flat corners
        ang = sorted(random.choice([0.3, 1.9, 4.0]) + random.gauss(0, 1e-3) if random.random() < 0.5 else random.uniform(0, 2 * math.pi) for _ in range(n))
        pts = [(math.cos(t), math.sin(t)) for t in ang]
    else:  # parabola: long and thin
        xs = sorted(random.uniform(-1, 1) ** 3 * 5 for _ in range(n))
        pts = [(x, x * x) for x in xs]
    a, b, c, d = 1 + random.random(), random.uniform(-1, 1), random.uniform(-1, 1), 1 + random.random()
    return [(a * x + b * y, c * x + d * y) for x, y in pts]


def float_part() -> None:
    worst = 0.0
    tested = 0
    for n in range(3, 13):
        for kind in ("circle", "near_regular", "clustered", "parabola"):
            for _ in range(150):
                pts = random_float_polygon(n, kind)
                r = lemma1_ratio(pts)
                if r < 0:
                    continue
                tested += 1
                worst = max(worst, r)
                check(r <= 1 + 1e-9, f"Lemma 1 on a {kind} polygon, n = {n}: ratio {r}")
    print(f"float: Lemma 1 on {tested} polygons, n = 3..12; largest ratio (sum of cube roots)/(bound) = {worst:.12f}")
    # hill climb: try to exceed the bound
    best_overall = 0.0
    for n in (4, 5, 6, 7, 9, 12):
        for start in range(3):
            pts = random_float_polygon(n, "circle")
            cur = lemma1_ratio(pts)
            step = 0.2
            for it in range(4000):
                i = random.randrange(n)
                trial = list(pts)
                trial[i] = (pts[i][0] + random.gauss(0, step), pts[i][1] + random.gauss(0, step))
                r = lemma1_ratio(trial)
                if r > cur:
                    pts, cur = trial, r
                elif it % 200 == 199:
                    step *= 0.7
            best_overall = max(best_overall, cur)
            check(cur <= 1 + 1e-9, f"hill climb exceeds the bound of Lemma 1, n = {n}: {cur}")
            # at the end of the climb the polygon should be close to affinely regular: all ears nearly equal
            E = fl_ears(pts)
            if cur > 1 - 1e-6:
                check(max(E) / min(E) < 1.05, f"n = {n}: ratio close to 1 but ears not nearly equal")
    print(f"float: hill climbs for Lemma 1 end at ratio {best_overall:.12f} (never above 1)")
    # Lemma 2: Psi <= M_n, equality at regular polygons, Hoelder step
    worst = 0.0
    for n in range(3, 11):
        M = 4 * n * n * math.sin(math.pi / n) ** 2
        reg = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        check(abs(psi(reg) - M) < 1e-8 * M, f"Psi(regular {n}-gon) = M_n")
        check(abs(fl_ears(reg)[0] / fl_area(reg) - eps(n)) < 1e-13, "ear of the regular polygon is eps(n) A")
        if n >= 4:
            Mprev = 4 * (n - 1) ** 2 * math.sin(math.pi / (n - 1)) ** 2
            check(Mprev < M, "M_n increases")
        for kind in ("circle", "near_regular", "clustered", "parabola"):
            for _ in range(12):
                pts = random_float_polygon(n, kind)
                if min(fl_ears(pts)) <= 0:
                    continue
                v = psi(pts)
                worst = max(worst, v / M)
                check(v <= M * (1 + 1e-7), f"Lemma 2: Psi > M_n on a {kind} polygon, n = {n}: {v / M}")
                E = fl_ears(pts)
                tau = [random.uniform(0.1, 2) for _ in range(n)]
                lhs = sum(x ** (1 / 3) for x in E)
                rhs = sum(E[j] / (tau[j - 1] * tau[j]) for j in range(n)) ** (1 / 3) * sum(tau) ** (2 / 3)
                check(lhs <= rhs * (1 + 1e-12), "Hoelder step")
    print(f"float: Lemma 2 (least value over the weights by coordinate steps), n = 3..10; largest Psi/M_n = {worst:.10f}")
    # M_3 = 27
    check(abs(4 * 9 * math.sin(math.pi / 3) ** 2 - 27) < 1e-12, "M_3 = 27")
    # stationarity (1) at the regular polygon with equal weights and lambda = S/A
    for n in range(4, 12):
        reg = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        e = [(reg[(i + 1) % n][0] - reg[i][0], reg[(i + 1) % n][1] - reg[i][1]) for i in range(n)]
        E = fl_ears(reg)
        p = n * n
        lam = p * sum(E) / fl_area(reg)
        for i in range(n):
            d = (e[i - 1][0] + e[i][0], e[i - 1][1] + e[i][1])
            r = (p * d[0] - p * e[(i + 1) % n][0] - p * e[i - 2][0] - lam * d[0], p * d[1] - p * e[(i + 1) % n][1] - p * e[i - 2][1] - lam * d[1])
            check(abs(r[0]) + abs(r[1]) < 1e-9 * p, f"(1) at the regular {n}-gon")
    print("float: (1) holds at regular polygons with equal weights, n = 4..11")


if __name__ == "__main__":
    exact_part()
    float_part()
    print("FAIL" if FAIL else "OK")
    sys.exit(1 if FAIL else 0)
