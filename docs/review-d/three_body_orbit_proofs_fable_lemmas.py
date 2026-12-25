"""Recomputation of the formulas of problems/three_body_orbit_proofs/second_proof/NOTES.md, sections 0 to 2
(account D, claude-fable-5-2, 2026-12-24). Exact rational arithmetic; nothing is loaded from problems/.

    python3 docs/review-d/three_body_orbit_proofs_fable_lemmas.py

1. (ODE): from Newton's equations for three unit masses, with the forces as free symbols, the relative vectors
   d1 = r3 - r2, d2 = r1 - r3, d3 = r2 - r1 satisfy d_k'' = F1 + F2 + F3 - 3 F_k, F_k = d_k / |d_k|^3.
2. (L): sum d_k x v_k = d1 x (2 v1 + v2) + d2 x (v1 + 2 v2) when d3 = -(d1 + d2), v3 = -(v1 + v2); and with
   v1 = 0 it is (d1 + 2 d2) x v2 (Lemma B).
3. Positions about the centre of mass: r1 - c = (d2 - d3)/3 and its two companions; so a = d_{k+1} - d_{k+2}
   is 3 (r_k - c) (Lemma R, isosceles).
4. The recursion m rho_0 g_m = - sum_{j=1..m} (m + (p - 1) j) rho_j g_{m-j} for g = rho^(-p), p = 3/2 and 5/2:
   for random rational series rho with rho_0 = 4 (so g_0 = 1/8 or 1/32) the series it gives satisfies
   g^2 rho^(2p) = 1 exactly up to the order computed.
5. The inequality behind kappa in Lemma S, on a grid of exact complex rationals: if |d - dhat| <= eta r with
   dhat real of norm r, then |d.d - r^2| <= (2 eta + eta^2) r^2; squared quantities only, so no roots are taken.
Exit 0 only if all hold.
"""

import random
from fractions import Fraction as Fr


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def add(*vs):
    return tuple(sum(c) for c in zip(*vs))


def mul(s, v):
    return tuple(s * c for c in v)


def rvec(rng):
    return (Fr(rng.randint(-50, 50), rng.randint(1, 9)), Fr(rng.randint(-50, 50), rng.randint(1, 9)))


def series_mul(a, b, n):
    return [sum(a[i] * b[k - i] for i in range(k + 1)) for k in range(n)]


def main():
    rng = random.Random(3)
    ok = True

    # 1. forces as symbols: the coefficient vector of (F1, F2, F3) in each acceleration
    acc_r = {1: (0, -1, 1), 2: (1, 0, -1), 3: (-1, 1, 0)}          # r1'' = F3 - F2, r2'' = F1 - F3, r3'' = F2 - F1
    # where these come from: the force on i from j is (r_j - r_i)/|r_j - r_i|^3, and r3 - r2 = d1, r1 - r3 = d2, r2 - r1 = d3
    pull = {(1, 2): (0, 0, 1), (1, 3): (0, -1, 0), (2, 1): (0, 0, -1), (2, 3): (1, 0, 0), (3, 1): (0, 1, 0), (3, 2): (-1, 0, 0)}
    for i in (1, 2, 3):
        ok &= acc_r[i] == add(*(pull[i, j] for j in (1, 2, 3) if j != i))
    acc_d = {1: add(acc_r[3], mul(-1, acc_r[2])), 2: add(acc_r[1], mul(-1, acc_r[3])), 3: add(acc_r[2], mul(-1, acc_r[1]))}
    for k in (1, 2, 3):
        ok &= acc_d[k] == tuple(1 - 3 * (j == k) for j in (1, 2, 3))
    print("1. (ODE) d_k'' = F1 + F2 + F3 - 3 F_k:", ok)

    # 2 and 3
    two = three = True
    for _ in range(200):
        d1, d2, v1, v2 = rvec(rng), rvec(rng), rvec(rng), rvec(rng)
        d3, v3 = mul(-1, add(d1, d2)), mul(-1, add(v1, v2))
        total = cross(d1, v1) + cross(d2, v2) + cross(d3, v3)
        two &= total == cross(d1, add(mul(2, v1), v2)) + cross(d2, add(v1, mul(2, v2)))
        zero = (Fr(0), Fr(0))
        two &= cross(d1, zero) + cross(d2, v2) + cross(d3, mul(-1, v2)) == cross(add(d1, mul(2, d2)), v2)
        r2 = rvec(rng)
        r3, r1 = add(r2, d1), add(r2, d1, d2)
        c = mul(Fr(1, 3), add(r1, r2, r3))
        three &= add(r1, mul(-1, c)) == mul(Fr(1, 3), add(d2, mul(-1, d3)))
        three &= add(r2, mul(-1, c)) == mul(Fr(1, 3), add(d3, mul(-1, d1)))
        three &= add(r3, mul(-1, c)) == mul(Fr(1, 3), add(d1, mul(-1, d2)))
    print("2. (L) and its form with v1 = 0:", two)
    print("3. positions about the centre of mass:", three)

    # 4
    four = True
    n = 14
    for p2, g0 in ((3, Fr(1, 8)), (5, Fr(1, 32))):                 # p = p2/2
        for _ in range(20):
            rho = [Fr(4)] + [Fr(rng.randint(-9, 9), rng.randint(1, 5)) for _ in range(n - 1)]
            g = [g0]
            for m in range(1, n):
                g.append(-sum((m + Fr(p2 - 2, 2) * j) * rho[j] * g[m - j] for j in range(1, m + 1)) / (m * rho[0]))
            prod = series_mul(g, g, n)
            for _ in range(p2):
                prod = series_mul(prod, rho, n)
            four &= prod == [Fr(1)] + [Fr(0)] * (n - 1)
    print("4. recursion for rho^(-3/2) and rho^(-5/2):", four)

    # 5
    five = True
    for _ in range(4000):
        dhat = rvec(rng)
        r2 = dhat[0] ** 2 + dhat[1] ** 2
        if r2 == 0:
            continue
        eta = Fr(rng.randint(1, 41), 100)
        ere, eim = rvec(rng), rvec(rng)
        norm2 = ere[0] ** 2 + ere[1] ** 2 + eim[0] ** 2 + eim[1] ** 2
        if norm2 == 0:
            continue
        # scale e so that |e|^2 <= eta^2 r^2, with a rational factor
        f = Fr(1)
        while f * f * norm2 > eta * eta * r2:
            f /= 2
        ere, eim = mul(f, ere), mul(f, eim)
        # d.d - r^2 = 2 dhat.e + e.e, as real and imaginary parts
        re = 2 * (dhat[0] * ere[0] + dhat[1] * ere[1]) + sum(a * a - b * b for a, b in zip(ere, eim))
        im = 2 * (dhat[0] * eim[0] + dhat[1] * eim[1]) + sum(2 * a * b for a, b in zip(ere, eim))
        five &= re * re + im * im <= ((2 * eta + eta * eta) * r2) ** 2
    print("5. |d.d - r^2| <= (2 eta + eta^2) r^2 on the tube:", five)

    ok = ok and two and three and four and five
    print("OK" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
