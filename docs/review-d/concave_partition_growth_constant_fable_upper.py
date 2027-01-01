"""J1b (b): the right side of (4) with the proof's Xi and beta, by direct summation.

FLOATING POINT (numpy): evidence only, not proof.
For c = 1e6, 1e9, 1e12: sum lambda(beta c_Xi(a)) over all primitive vectors a = (u, v) with
beta c_Xi(a) <= Z (the rest is below 1e-6 of the total, see the two cutoffs printed for 1e6 and 1e9),
split into the four ranges of the proof, and compare each range with the bound the proof
gives for it, and the total with kappa^(1/3) c^(1/3) (2/3) ln c.
c_Xi is computed from the three closed cost formulas; e_costs_B1.py checks those against
a quadrature of Xi.
"""
import sys
import math
import numpy as np

ok = True


def check(name, cond, info=""):
    global ok
    print(("pass " if cond else "FAIL ") + name + ("   " + info if info else ""))
    ok = ok and bool(cond)


zeta3 = 1.2020569031595942
kappa = 3 * zeta3 / math.pi ** 2
k13 = kappa ** (1 / 3)
C0 = 1.1655  # sup of sum_{d<=x} mu^2(d)/d - (6/pi^2) ln x for x <= 1e6 (d_arith.py), attained at x = 3


def lam(z):
    return -np.log1p(-np.exp(-z))


def run(c, Z):
    T = 2 * math.log(c)
    s0, s1 = c ** (-1 / 3) / T ** 2, c ** (1 / 3) * T ** 2
    beta = k13 * c ** (-2 / 3)
    mid = c ** (-1 / 3)
    rc0, rc1 = math.sqrt(c * s0), math.sqrt(c * s1)
    flatc = math.sqrt(c / s0)
    sums = np.zeros(4)      # flat, low-mid, up-mid, steep
    counts = np.zeros(4, dtype=np.int64)

    def add(u, v):
        """u, v int64 arrays of equal length (or one scalar): add lambda over coprime pairs with z <= Z."""
        uf, vf = u.astype(np.float64) if isinstance(u, np.ndarray) else float(u), v.astype(np.float64) if isinstance(v, np.ndarray) else float(v)
        r = vf / uf
        C = np.where(r <= s0, vf * flatc, np.where(r <= s1, 2 * np.sqrt(c * uf * vf) - uf * rc0, uf * (2 * rc1 - rc0)))
        z = beta * (C + (uf + vf - 1) / 2)
        keep = z <= Z
        if not keep.any():
            return
        uu = u[keep] if isinstance(u, np.ndarray) else np.full(int(keep.sum()), u, dtype=np.int64)
        vv = v[keep] if isinstance(v, np.ndarray) else np.full(int(keep.sum()), v, dtype=np.int64)
        cop = np.gcd(uu, vv) == 1
        zz, rr = z[keep][cop], r[keep][cop]
        l = lam(zz)
        reg = np.where(rr <= s0, 0, np.where(rr <= mid, 1, np.where(rr <= s1, 2, 3)))
        for k in range(4):
            m = reg == k
            sums[k] += l[m].sum()
            counts[k] += int(m.sum())

    # 1. all pairs with u v <= Pmax (this holds every middle vector with z <= Z, since there z >= beta (c u v)^(1/2))
    Pmax = int((Z / beta) ** 2 / c) + 1
    R = math.isqrt(Pmax)
    CH = 4_000_000
    for u in range(1, R + 1):
        hi = Pmax // u
        for a in range(1, hi + 1, CH):
            add(u, np.arange(a, min(hi, a + CH - 1) + 1, dtype=np.int64))
    for v in range(1, R + 1):
        hi = Pmax // v
        for a in range(R + 1, hi + 1, CH):
            add(np.arange(a, min(hi, a + CH - 1) + 1, dtype=np.int64), v)
    # 2. flat and steep vectors with u v > Pmax: z >= kappa^(1/3) T w + beta * (other)/2, w the small coordinate
    wmax = int(Z / (k13 * T))
    omax = int(2 * Z / beta) + 1
    for w in range(1, wmax + 1):
        lo = Pmax // w + 1
        for a in range(lo, omax + 1, CH):
            o = np.arange(a, min(omax, a + CH - 1) + 1, dtype=np.int64)
            add(o, w)   # flat candidates (u large)
            add(w, o)   # steep candidates (v large)
    return dict(T=T, s0=s0, s1=s1, beta=beta, sums=sums, counts=counts, Pmax=Pmax)


def bounds(c):
    """The proof's bound for each range, evaluated numerically."""
    T = 2 * math.log(c)
    beta = k13 * c ** (-2 / 3)
    v = np.arange(1, 2000, dtype=np.float64)
    a = np.exp(-k13 * T * v)
    flat = float(((2 / beta) * a / (1 - a)).sum())
    lowmid = float(lam(k13 * v).sum()) + (1 + math.log(T)) * 2 * zeta3 / (beta ** 2 * c)
    bp = beta * (1 - 1 / (2 * T))
    # (6/pi^2) int_1^inf f (ln x + 1) + C0 (f(1) + int_1^inf f), f(x) = lam(2 bp sqrt(c x)); x = e^y, trapezoid in y
    ymax = math.log((60 / (2 * bp)) ** 2 / c)
    y = np.linspace(0, ymax, 2_000_001)
    x = np.exp(y)
    f = lam(2 * bp * np.sqrt(c * x))
    w = np.full_like(y, y[1] - y[0])
    w[0] = w[-1] = (y[1] - y[0]) / 2
    I_f = float((f * x * w).sum())
    I_fl = float((f * (y + 1) * x * w).sum())
    f1 = float(lam(2 * bp * math.sqrt(c)))
    upmid = 6 / math.pi ** 2 * I_fl + C0 * (f1 + I_f)
    return flat, lowmid, upmid


for c, Zs in [(1e6, (25.0, 20.0)), (1e9, (25.0, 20.0)), (1e12, (22.0,))]:
    res = [run(c, Z) for Z in Zs]
    r = res[0]
    T, beta = r["T"], r["beta"]
    unit = k13 * c ** (1 / 3)
    print("\nc = %.0e: T = %.3f, s0 = %.3e, s1 = %.3e, beta = %.4e, cutoff Z = %s, pairs with u v <= %d" % (c, T, r["s0"], r["s1"], beta, Zs[0], r["Pmax"]))
    if len(res) > 1:
        d = (res[0]["sums"].sum() - res[1]["sums"].sum()) / res[0]["sums"].sum()
        print("  relative change of the sum from cutoff %s to %s: %.2e" % (Zs[1], Zs[0], d))
        check("the cutoff does not matter (change < 1e-5)", 0 <= d < 1e-5)
    bf, bl, bu = bounds(c)
    names = ["flat  r<=s0", "middle s0<r<=c^-1/3", "middle c^-1/3<r<=s1", "steep r>s1"]
    bnds = [bf, bl, bu, bf]
    for k in range(4):
        print("  %-22s vectors %10d  sum lambda = %14.6f   proof's bound = %14.6f   (sum in units of kappa^(1/3)c^(1/3): %.4f, bound: %.4f)"
              % (names[k], r["counts"][k], r["sums"][k], bnds[k], r["sums"][k] / unit, bnds[k] / unit))
        check("  range '%s': sum <= the proof's bound" % names[k], r["sums"][k] <= bnds[k] * (1 + 1e-9))
    print("  middle-upper bound minus (1/3) ln c, in units: %.4f   [the proof says O(1)]" % (bu / unit - math.log(c) / 3))
    half = beta / 2 * c * (1 + 2 / 3 * math.log(c) + 4 * math.log(T))
    G = half + r["sums"].sum()
    Gb = half + bf + bl + bu + bf
    lead = unit * (2 / 3) * math.log(c)
    print("  (beta/2) int Xi^2 = %.4f = %.4f units [(1/3) ln c = %.4f, 1/2 + 2 ln T = %.4f]" % (half, half / unit, math.log(c) / 3, 0.5 + 2 * math.log(T)))
    print("  G := (beta/2) int Xi^2 + sum lambda = %.4f;   leading term kappa^(1/3)c^(1/3)(2/3)ln c = %.4f;   G/leading = %.4f" % (G, lead, G / lead))
    print("  error (G - leading)/(kappa^(1/3)c^(1/3)) = %.4f actual, %.4f from the proof's bounds;  ln ln c = %.4f;  ratio actual/lnln c = %.3f"
          % ((G - lead) / unit, (Gb - lead) / unit, math.log(math.log(c)), (G - lead) / unit / math.log(math.log(c))))
    n = c / 3 * math.log(c)
    print("  with n = (c/3) ln c = %.4e: right side of (4) / (n^(1/3) (ln n)^(2/3)) = %.4f   (C* = 1.0311; beta n = %.4f = leading/2)"
          % (n, (beta * n + G) / (n ** (1 / 3) * math.log(n) ** (2 / 3)), beta * n))
    check("  G >= leading term (the error term is positive here) and G <= proof's bound", lead <= G <= Gb * (1 + 1e-9))
print("\nNote: the error term is O(ln ln c) with a large constant (about (2 pi^2/3)(1 + ln T) from the range s0 < r <= c^(-1/3) alone),")
print("so G/leading tends to 1 only like ln ln c/ln c; the numbers above show the order, not the limit.")
print("OK" if ok else "FAIL")
sys.exit(0 if ok else 1)
