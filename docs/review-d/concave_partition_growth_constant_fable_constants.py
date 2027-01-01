"""J1b (a): constants and closed forms of PROOF.md sections 2 and 3.

FLOATING POINT / mpmath (30 digits): evidence only, not proof.
Checks: the integrals of lambda, lambda(z) <= e^-z/(1-e^-z), kappa, C*, 2 kappa^(1/3),
(beta/2) int Xi^2, the integrals of f and f ln x, the constant of the middle-upper sum,
the final algebra of section 2, t0 and its range, g(eta), L(eta), the minimum 3A/t0^2,
the value 3 kappa^(1/3) c^(1/3) g(eta), the final algebra of section 3.
"""
import sys
import mpmath as mp

mp.mp.dps = 30
ok = True


def check(name, cond, info=""):
    global ok
    print(("pass " if cond else "FAIL ") + name + ("   " + info if info else ""))
    ok = ok and bool(cond)


def close(a, b, tol=mp.mpf(10) ** -15):
    return abs(a - b) <= tol * max(1, abs(a), abs(b))


lam = lambda z: -mp.log1p(-mp.exp(-z))
z2, z3 = mp.zeta(2), mp.zeta(3)

# --- Notation ---
I0 = mp.quad(lam, [0, 1, 5, 50, mp.inf])
I1 = mp.quad(lambda z: z * lam(z), [0, 1, 5, 50, mp.inf])
I1log = mp.quad(lambda z: z * lam(z) * mp.log(z), [0, 1, 5, 50, mp.inf])
check("int lambda = zeta(2)", close(I0, z2), mp.nstr(I0, 15))
check("int z lambda = zeta(3)", close(I1, z3), mp.nstr(I1, 15))
# my own closed form: sum_k k^-3 (1 - gamma - ln k) = (1-gamma) zeta(3) + zeta'(3)
I1log_closed = (1 - mp.euler) * z3 + mp.zeta(3, derivative=1)
check("int z lambda ln z finite, = (1-gamma)zeta(3)+zeta'(3)", close(I1log, I1log_closed), mp.nstr(I1log, 15))
worst = max(lam(z) - mp.exp(-z) / (1 - mp.exp(-z)) for z in [mp.mpf(k) / 100 for k in range(1, 4001)])
check("lambda(z) <= e^-z/(1-e^-z) on z = 0.01..40", worst <= 0, "max diff " + mp.nstr(worst, 5))
check("lambda decreasing and convex on grid",
      all(lam(mp.mpf(k) / 50) > lam(mp.mpf(k + 1) / 50) and
          lam(mp.mpf(k) / 50) + lam(mp.mpf(k + 2) / 50) > 2 * lam(mp.mpf(k + 1) / 50) for k in range(1, 1500)))

kappa = 3 * z3 / mp.pi ** 2
Cstar = (9 * z3 / mp.pi ** 2) ** (mp.mpf(1) / 3)
k13 = kappa ** (mp.mpf(1) / 3)
print("kappa =", mp.nstr(kappa, 12), " C* =", mp.nstr(Cstar, 12), " 2 kappa^(1/3) =", mp.nstr(2 * k13, 12))
check("kappa = 0.36538...", mp.floor(kappa * 10 ** 5) == 36538)
check("C* = 1.03107...", mp.floor(Cstar * 10 ** 5) == 103107)
check("C* = (3 kappa)^(1/3)", close(Cstar, (3 * kappa) ** (mp.mpf(1) / 3)))
check("2 kappa = 6 zeta(3)/pi^2", close(2 * kappa, 6 * z3 / mp.pi ** 2))
check("2 kappa^(1/3) = 1.4298... > 2/3", mp.floor(2 * k13 * 10 ** 4) == 14298)

# --- Section 2 ---
for c in [mp.mpf(10) ** 6, mp.mpf(10) ** 9, mp.mpf(10) ** 12, mp.mpf(10) ** 30]:
    T = 2 * mp.log(c)
    s0, s1 = c ** (-mp.mpf(1) / 3) / T ** 2, c ** (mp.mpf(1) / 3) * T ** 2
    beta = k13 * c ** (-mp.mpf(2) / 3)
    Xi2 = lambda s: c / s0 if s <= s0 else (c / s if s <= s1 else 0)
    # quadrature of the definition, in the variable x = ln s on (s0, s1] (the range is too wide for plain quad)
    intXi2 = mp.quad(Xi2, [0, s0]) + mp.quad(lambda x: Xi2(mp.exp(x)) * mp.exp(x), mp.linspace(mp.log(s0), mp.log(s1), 9))
    check("int Xi^2 = c(1 + (2/3) ln c + 4 ln T), c=%s" % mp.nstr(c, 3),
          close(intXi2, c * (1 + mp.mpf(2) / 3 * mp.log(c) + 4 * mp.log(T)), mp.mpf(10) ** -12))
    half = beta / 2 * c * (1 + mp.mpf(2) / 3 * mp.log(c) + 4 * mp.log(T))
    check("(beta/2) int Xi^2 = kappa^(1/3) c^(1/3) ((1/3) ln c + 1/2 + 2 ln T)",
          close(half, k13 * c ** (mp.mpf(1) / 3) * (mp.log(c) / 3 + mp.mpf(1) / 2 + 2 * mp.log(T))))
    check("e^(-kappa^(1/3) T) = c^(-2 kappa^(1/3))", close(mp.exp(-k13 * T), c ** (-2 * k13)))
    bp = beta * (1 - 1 / (2 * T))
    f = lambda x: lam(2 * bp * mp.sqrt(c * x))
    # substitution x = z^2/(4 bp^2 c)
    cut = 1 / (4 * bp ** 2 * c)
    F0 = mp.quad(f, [0, cut, 100 * cut, 2500 * cut])
    check("int_0^inf f = zeta(3)/(2 beta'^2 c)", close(F0, z3 / (2 * bp ** 2 * c), mp.mpf(10) ** -10))
    F1 = mp.quad(lambda x: f(x) * mp.log(x), [0, cut, 100 * cut, 2500 * cut])
    F1_closed = (z3 * (mp.log(1 / (bp ** 2 * c)) - mp.log(4)) + 2 * I1log_closed) / (2 * bp ** 2 * c)
    check("int_0^inf f ln x = (zeta(3)/(2 beta'^2 c))(ln(1/(beta'^2 c)) - ln 4 + 2 I1log/zeta(3))",
          close(F1, F1_closed, mp.mpf(10) ** -10))
    check("(6/pi^2) zeta(3)/(2 beta^2 c) = kappa^(1/3) c^(1/3)",
          close(6 / mp.pi ** 2 * z3 / (2 * beta ** 2 * c), k13 * c ** (mp.mpf(1) / 3)))
    check("2 zeta(3)/(beta^2 c) = (2 pi^2/3) kappa^(1/3) c^(1/3)",
          close(2 * z3 / (beta ** 2 * c), 2 * mp.pi ** 2 / 3 * k13 * c ** (mp.mpf(1) / 3)))
    check("ln(1/(beta^2 c)) = (1/3) ln c - (2/3) ln kappa",
          close(mp.log(1 / (beta ** 2 * c)), mp.log(c) / 3 - mp.mpf(2) / 3 * mp.log(kappa)))
    # parts over [0,1] and f(1) are O(ln c): need lambda(z) <= ln(2/z) on (0,1]
    eps = 2 * bp * mp.sqrt(c)
    part01 = mp.quad(lambda x: f(x) * abs(mp.log(x)), [0, mp.mpf(1) / 100, 1])
    check("int_0^1 f |ln x| <= ln(2/eps) + 1/2 and f(1) <= ln(2/eps), eps = 2 beta' c^(1/2) = %s" % mp.nstr(eps, 4),
          part01 <= mp.log(2 / eps) + mp.mpf(1) / 2 and f(1) <= mp.log(2 / eps),
          "int=%s f(1)=%s ln c=%s" % (mp.nstr(part01, 6), mp.nstr(f(1), 6), mp.nstr(mp.log(c), 6)))
    # final choice (c/3) ln c = n
    n = c / 3 * mp.log(c)
    check("beta n = kappa^(1/3) c^(1/3) (ln c)/3", close(beta * n, k13 * c ** (mp.mpf(1) / 3) * mp.log(c) / 3))
    check("kappa^(1/3) c^(1/3) ln c = (3 kappa)^(1/3) n^(1/3) (ln c)^(2/3)",
          close(k13 * c ** (mp.mpf(1) / 3) * mp.log(c), Cstar * n ** (mp.mpf(1) / 3) * mp.log(c) ** (mp.mpf(2) / 3)))
    check("steep bound: 2 c^(1/2)(s1^(1/2)-s0^(1/2)) = 2 c^(2/3) T - 2 c^(1/3)/T >= c^(2/3) T",
          close(2 * mp.sqrt(c) * (mp.sqrt(s1) - mp.sqrt(s0)), 2 * c ** (mp.mpf(2) / 3) * T - 2 * c ** (mp.mpf(1) / 3) / T)
          and 2 * c ** (mp.mpf(2) / 3) * T - 2 * c ** (mp.mpf(1) / 3) / T >= c ** (mp.mpf(2) / 3) * T)

# lambda(z) <= ln(2/z) on (0, 1]
check("lambda(z) <= ln(2/z) for z in (0,1]", all(lam(mp.mpf(k) / 1000) <= mp.log(2000 / mp.mpf(k)) for k in range(1, 1001)))
print("sum_v lambda(kappa^(1/3) v) =", mp.nstr(mp.nsum(lambda v: lam(k13 * v), [1, mp.inf]), 10), "(the O(1) of the middle-lower range)")

# --- Section 3 ---
third = mp.mpf(1) / 3
for eta in [mp.mpf(1), mp.mpf(1) / 2, mp.mpf(1) / 10, mp.mpf(1) / 100, mp.mpf(1) / 1000]:
    q = 1 + eta
    g = (2 * eta) ** third * ((1 - 1 / mp.sqrt(q)) / 2) ** (2 * third)
    L = 2 * k13 * (g / mp.log(q)) * (3 * mp.log(q) / eta) ** third
    fac = (4 * eta / (1 - 1 / mp.sqrt(q))) ** third
    print("eta=%s  g=%s  g/(eta/2)=%s  L=%s  L/C*=%s  t0-factor=%s" % (
        mp.nstr(eta, 4), mp.nstr(g, 10), mp.nstr(g / (eta / 2), 10), mp.nstr(L, 10), mp.nstr(L / Cstar, 10), mp.nstr(fac, 8)))
    check("eta/(1-q^(-1/2)) = q + q^(1/2)", close(eta / (1 - 1 / mp.sqrt(q)), q + mp.sqrt(q)))
    check("t0 factor (4 eta/(1-q^(-1/2)))^(1/3) in [2, 2.4]: so between the 1 and 3 used", 2 <= fac <= mp.mpf("2.4"))
    check("L(eta) < C*", L < Cstar)
    check("|g/(eta/2) - 1| <= eta", abs(g / (eta / 2) - 1) <= eta)
    for c, s in [(mp.mpf(10) ** 30, mp.mpf(3) / 7), (mp.mpf(10) ** 40, mp.mpf(250))]:
        A = 2 * kappa * eta * s
        mu = mp.sqrt(c / s) * (1 - 1 / mp.sqrt(q))
        t0 = (2 * A / mu) ** third
        check("A = (6/pi^2) zeta(3) eta s", close(A, 6 / mp.pi ** 2 * z3 * eta * s))
        check("t0 = (4 kappa eta)^(1/3) s^(1/2) c^(-1/6) (1-q^(-1/2))^(-1/3)",
              close(t0, (4 * kappa * eta) ** third * mp.sqrt(s) * c ** (-mp.mpf(1) / 6) * (1 - 1 / mp.sqrt(q)) ** (-third)))
        tmin = mp.findroot(lambda t: -2 * A / t ** 3 + mu, t0)
        check("A/t^2 + t mu is smallest at t0 with value 3A/t0^2 = 3 A^(1/3) (mu/2)^(2/3) = 3 kappa^(1/3) c^(1/3) g",
              close(tmin, t0) and close(A / t0 ** 2 + t0 * mu, 3 * A / t0 ** 2)
              and close(3 * A / t0 ** 2, 3 * A ** third * (mu / 2) ** (2 * third))
              and close(3 * A / t0 ** 2, 3 * k13 * c ** third * g)
              and all(A / (t0 * r) ** 2 + t0 * r * mu >= 3 * A / t0 ** 2 for r in [mp.mpf(1) / 2, mp.mpf(9) / 10, mp.mpf(11) / 10, 2]))
        check("2A/t0^3 = mu", close(2 * A / t0 ** 3, mu))
    # final algebra of section 3 with n = (c/3)(ln c) eta/ln q, and ln n replaced by ln c
    c = mp.mpf(10) ** 50
    n = c / 3 * mp.log(c) * eta / mp.log(q)
    lhs = 2 * k13 * c ** third * mp.log(c) * g / mp.log(q)
    rhs = L * n ** third * mp.log(c) ** (2 * third)
    check("2 kappa^(1/3) c^(1/3)(ln c) g/ln q = L(eta) n^(1/3) (ln c)^(2/3)", close(lhs, rhs))
    check("J * 3 kappa^(1/3) c^(1/3) g with J=(2/3) ln c/ln q equals the same", close((mp.mpf(2) / 3) * mp.log(c) / mp.log(q) * 3 * k13 * c ** third * g, lhs))
etas = [mp.mpf(10) ** -k for k in range(1, 9)]
Ls = [2 * k13 * (((2 * e) ** third * ((1 - 1 / mp.sqrt(1 + e)) / 2) ** (2 * third)) / mp.log(1 + e)) * (3 * mp.log(1 + e) / e) ** third for e in etas]
check("L(eta) increases to C* as eta -> 0 (eta = 1e-1..1e-8)", all(a < b for a, b in zip(Ls, Ls[1:])) and abs(Ls[-1] - Cstar) < mp.mpf(10) ** -7,
      "C* - L(1e-8) = " + mp.nstr(Cstar - Ls[-1], 5))

# identities used in the colength bound
for qf in [mp.mpf(2), mp.mpf(11) / 10, mp.mpf(1001) / 1000]:
    check("q(1-q^(-1/2))/(q^(1/2)-1) = q^(1/2)", close(qf * (1 - 1 / mp.sqrt(qf)) / (mp.sqrt(qf) - 1), mp.sqrt(qf)))
for c in [mp.mpf(10) ** 25, mp.mpf(10) ** 60]:
    T = mp.log(c) ** 2
    s0, s1 = T ** 2 * c ** -third, c ** third / T ** 2
    check("(c/s0)^(1/2) = (c s1)^(1/2) = c^(2/3)/T and ln(s1/s0) = (2/3) ln c - 4 ln T",
          close(mp.sqrt(c / s0), c ** (2 * third) / T) and close(mp.sqrt(c * s1), c ** (2 * third) / T)
          and close(mp.log(s1 / s0), 2 * third * mp.log(c) - 4 * mp.log(T)))
# where the block construction of section 3 starts to exist: ln(s1/s0) >= ln q needs (2/3) ln c > 8 ln ln c
x = mp.findroot(lambda L_: 2 * third * L_ - 8 * mp.log(L_), 45)
print("section 3: s1 > s0 only for ln c >", mp.nstr(x, 6), "i.e. c > 10^%s" % mp.nstr(x / mp.log(10), 4))
print("OK" if ok else "FAIL")
sys.exit(0 if ok else 1)
