"""J1b (c): one block B = {(u, v) primitive : s < v/u <= q s} of PROOF.md section 3.

Exact (int / Fraction): b(u) from the definition, |b(u) - eta s phi(u)| <= 2^omega(u),
b(u) <= eta s u + 1, and the number N of multisets on B with S <= mu (integer power series).
FLOATING POINT (evidence only): ln Z_t, E_t S, Var_t S by direct summation over the vectors of B,
against A/t^2, 2A/t^3 and the variance bound; t*; inequality (5) with Chebyshev; the minimum 3A/t0^2.
"""
import sys
import math
from fractions import Fraction
import numpy as np

ok = True
zeta3 = 1.2020569031595942
kappa = 3 * zeta3 / math.pi ** 2


def check(name, cond, info=""):
    global ok
    print(("pass " if cond else "FAIL ") + name + ("   " + info if info else ""))
    ok = ok and bool(cond)


def b_table(s, q, U):
    """b(u) = #{v : gcd(u, v) = 1, s u < v <= q s u} for 1 <= u <= U, from the definition (exact ends)."""
    b = np.zeros(U + 1, dtype=np.int64)
    for u in range(1, U + 1):
        lo = (s * u).numerator // (s * u).denominator + 1          # smallest integer > s u
        hi = (q * s * u).numerator // (q * s * u).denominator      # largest integer <= q s u
        if hi >= lo:
            v = np.arange(lo, hi + 1, dtype=np.int64)
            b[u] = int((np.gcd(v, u) == 1).sum())
    return b


def phi_omega(U):
    phi = list(range(U + 1))
    om = [0] * (U + 1)
    for p in range(2, U + 1):
        if phi[p] == p:
            for m in range(p, U + 1, p):
                phi[m] -= phi[m] // p
                om[m] += 1
    return phi, om


def moments(b, t):
    u = np.arange(1, len(b), dtype=np.float64)
    bb = b[1:].astype(np.float64)
    e = np.exp(-t * u)           # 1/(e^x - 1) = e/(1 - e), e^x/(e^x - 1)^2 = e/(1 - e)^2: no overflow
    lnZ = float((bb * -np.log1p(-e)).sum())
    E = float((bb * u * e / (1 - e)).sum())
    V = float((bb * u * u * e / (1 - e) ** 2).sum())
    return lnZ, E, V


print("--- lattice input and the three sums (direct summation over the block) ---")
cases = [  # s, q, t
    (Fraction(1), Fraction(11, 10), 0.01),
    (Fraction(1), Fraction(11, 10), 0.002),
    (Fraction(1, 50), Fraction(2), 0.002),
    (Fraction(30), Fraction(101, 100), 0.004),
    (Fraction(7, 3), Fraction(3, 2), 0.003),
    (Fraction(1, 1000), Fraction(3, 2), 0.001),
    (Fraction(1, 1000), Fraction(3, 2), 0.02),
    (Fraction(200), Fraction(6, 5), 0.02),
]
K1 = K2 = K3 = 0.0
for s, q, t in cases:
    eta = q - 1
    U = int(50 / t)
    b = b_table(s, q, U)
    phi, om = phi_omega(min(U, 4000))
    lat = all(abs(int(b[u]) - eta * s * phi[u]) <= 2 ** om[u] and b[u] <= eta * s * u + 1 for u in range(1, min(U, 4000) + 1))
    check("s=%s q=%s: |b(u) - eta s phi(u)| <= 2^omega(u) and b(u) <= eta s u + 1 for u <= %d (exact)" % (s, q, min(U, 4000)), lat)
    es = float(eta * s)
    A = 2 * kappa * es
    lnZ, E, V = moments(b, t)
    Lg = math.log(2 + 1 / t)
    k1 = abs(lnZ - A / t ** 2) / ((1 + es) * Lg / t)
    k2 = abs(E - 2 * A / t ** 3) / ((1 + es) * Lg / t ** 2)
    k3 = V / (es / t ** 4 + Lg / t ** 3)
    K1, K2, K3 = max(K1, k1), max(K2, k2), max(K3, k3)
    print("  t=%g  vectors=%d  lnZ=%.4f  A/t^2=%.4f  (rel %.4f)   E=%.1f  2A/t^3=%.1f (rel %.4f)   Var=%.4e  6A/t^4=%.4e"
          % (t, int(b.sum()), lnZ, A / t ** 2, lnZ / (A / t ** 2) - 1, E, 2 * A / t ** 3, E / (2 * A / t ** 3) - 1, V, 6 * A / t ** 4))
    print("     implied O-constants: lnZ %.4f, E %.4f, Var %.4f" % (k1, k2, k3))
# the variance is about 6A/t^4 = 12 kappa eta s/t^4 = 4.38 eta s/t^4, so its constant is near 4.4 when eta s is large
check("the three O-constants stay bounded over the cases (lnZ <= 1, E <= 1, Var <= 5)", K1 <= 1 and K2 <= 1 and K3 <= 5,
      "max %.3f %.3f %.3f" % (K1, K2, K3))

print("--- exact count N of one block against (5) with Chebyshev ---")
for s, q, mu in [(Fraction(1), Fraction(3, 2), 1500), (Fraction(2), Fraction(2), 2500), (Fraction(1, 7), Fraction(9, 5), 2500), (Fraction(5), Fraction(11, 10), 2000)]:
    eta = q - 1
    U = 6000
    b = b_table(s, q, U)
    # coefficients p(m) of prod_u (1 - x^u)^(-b(u)), exact: m p(m) = sum_{k=1}^m sig(k) p(m-k), sig(k) = sum_{d | k} d b(d)
    sig = [0] * (mu + 1)
    for d in range(1, mu + 1):
        if b[d]:
            w = d * int(b[d])
            for k in range(d, mu + 1, d):
                sig[k] += w
    p = [1] + [0] * mu
    for m in range(1, mu + 1):
        acc = 0
        for k in range(1, m + 1):
            if sig[k]:
                acc += sig[k] * p[m - k]
        assert acc % m == 0
        p[m] = acc // m
    N = sum(p)
    lnN = math.log(N)
    es = float(eta * s)
    A = 2 * kappa * es
    t0 = (2 * A / mu) ** (1 / 3)

    def phi_t(t):
        lnZ, E, V = moments(b, t)
        return E + 2 * math.sqrt(V)
    lo, hi = t0 / 20, t0 * 20
    check("s=%s q=%s mu=%d: E_t S + 2 sigma_t decreasing on a grid and crosses mu" % (s, q, mu),
          phi_t(lo) > mu > phi_t(hi) and all(phi_t(t0 * r) > phi_t(t0 * r * 1.1) for r in [0.1, 0.3, 0.7, 1, 2, 5]))
    for _ in range(80):
        m_ = math.sqrt(lo * hi)
        lo, hi = (m_, hi) if phi_t(m_) > mu else (lo, m_)
    ts = hi  # E + 2 sigma <= mu at ts
    check("  u-range 6000 is enough for Z at t* (t* * 6000 >= 40)", ts * U >= 40)
    lnZ, E, V = moments(b, ts)
    sg = math.sqrt(V)
    mup = mu - 4 * sg
    m_lo = max(0, math.ceil(mup - 1e-9))
    # P_t(mu' <= S <= mu) from the exact coefficients
    prob = sum(p[m] * math.exp(-ts * m - lnZ) for m in range(m_lo, mu + 1))
    Nwin = sum(p[m_lo:])
    lower = lnZ + ts * mup - math.log(4 / 3)
    main = 3 * A ** (1 / 3) * (mu / 2) ** (2 / 3)
    rankin = min(moments(b, t0 * r)[0] + t0 * r * mu for r in [x / 20 for x in range(4, 81)])
    print("  t0=%.5f  t*=%.5f (t*/t0=%.3f)  E=%.1f  sigma=%.1f  mu'=%.1f  P(mu'<=S<=mu)=%.4f" % (t0, ts, ts / t0, E, sg, mup, prob))
    print("  ln N=%.3f   (5)+Chebyshev lower bound=%.3f   3A^(1/3)(mu/2)^(2/3)=%.3f   Rankin upper min_t(lnZ_t + t mu)=%.3f" % (lnN, lower, main, rankin))
    check("  P_t*(mu' <= S <= mu) >= 3/4", prob >= 0.75)
    check("  (5): #{mu' <= S <= mu} >= Z e^(t mu') P, and ln N >= ln Z_t* + t*(mu - 4 sigma) - ln(4/3)",
          math.log(Nwin) >= lnZ + ts * mup + math.log(prob) - 1e-9 and lnN >= lower)
    check("  ln N <= min_t (ln Z_t + t mu) (sanity)", lnN <= rankin + 1e-9)
print("Note: at these small sizes t ln(2 + 1/t)(1 + eta s)/(eta s) is not small, so ln N is far from 3A^(1/3)(mu/2)^(2/3);")
print("the proof needs this only as c -> infinity. The inequalities hold exactly at every size.")
print("OK" if ok else "FAIL")
sys.exit(0 if ok else 1)
