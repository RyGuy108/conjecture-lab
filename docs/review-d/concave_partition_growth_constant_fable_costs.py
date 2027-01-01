"""J1b (e): the cost formulas of section 2 and inequality (4) against exact counts.

Usage: python -I e_costs_B1.py [path to the OEIS b-file of A084913]   (the file is read as data only)

Exact (int): N(n) for n <= 110, by counting multisets of primitive vectors with formula (1)
(Lemma 1 is taken as given, as the task says), compared with the OEIS table when a path is given.
FLOATING POINT (evidence only): c_Xi(a) by quadrature of the proof's Xi against the three closed
formulas and their lower bounds; n(k) >= sum k_a c_Xi(a) - (1/2) int Xi^2 on random chains;
ln N(n) <= right side of (4) for the proof's Xi and beta at several c.
"""
import sys
import math
import random
import numpy as np
import mpmath as mp

ok = True
zeta3 = 1.2020569031595942
kappa = 3 * zeta3 / math.pi ** 2
k13 = kappa ** (1 / 3)


def check(name, cond, info=""):
    global ok
    print(("pass " if cond else "FAIL ") + name + ("   " + info if info else ""))
    ok = ok and bool(cond)


def params(c):
    T = 2 * math.log(c)
    return T, c ** (-1 / 3) / T ** 2, c ** (1 / 3) * T ** 2, k13 * c ** (-2 / 3)


def cost_closed(u, v, c):
    """C_a = u int_0^r Xi from the proof's three formulas."""
    T, s0, s1, beta = params(c)
    r = v / u
    if r <= s0:
        return v * c ** (2 / 3) * T
    if r <= s1:
        return 2 * math.sqrt(c * u * v) - u * math.sqrt(c * s0)
    return u * (2 * math.sqrt(c * s1) - math.sqrt(c * s0))


# --- 1. cost formulas against quadrature of Xi ---
mp.mp.dps = 25
random.seed(5)
worst = 0.0
lb_ok = True
for c in [30.0, 1e3, 1e6, 1e9]:
    T, s0, s1, beta = params(c)
    Xi = lambda s: mp.sqrt(c / s0) if s <= s0 else (mp.sqrt(c / s) if s <= s1 else mp.mpf(0))
    vecs = []
    while len(vecs) < 60:
        kind = len(vecs) % 4
        if kind == 0:   # flat
            v = random.randint(1, 5); u = random.randint(int(v / s0) + 1, int(3 * v / s0) + 2)
        elif kind == 1:  # steep
            u = random.randint(1, 5); v = random.randint(int(u * s1) + 1, int(3 * u * s1) + 2)
        elif kind == 2:  # middle, below c^(-1/3)
            v = random.randint(1, 9); u = random.randint(int(v * c ** (1 / 3)) + 1, max(int(v * c ** (1 / 3)) + 2, int(v / s0) - 1))
        else:           # middle, above c^(-1/3)
            u = random.randint(1, 400); v = random.randint(max(1, int(u * c ** (-1 / 3)) + 1), int(u * min(s1, 50.0)) + 1)
        if math.gcd(u, v) == 1:
            vecs.append((u, v))
    for u, v in vecs:
        r = mp.mpf(v) / u
        pts = sorted(set([mp.mpf(0)] + [p for p in (mp.mpf(s0), mp.mpf(s1)) if p < r] + [r]))
        quad = u * mp.quad(Xi, pts)
        cl = cost_closed(u, v, c)
        worst = max(worst, abs(float(quad) - cl) / cl)
        rr = v / u
        P = u * v
        if rr <= s0:
            pass
        elif rr <= s1:
            lb_ok &= cl >= math.sqrt(c * P) * (1 - 1e-12)
            lb_ok &= abs(cl - 2 * math.sqrt(c * P) * (1 - 0.5 * math.sqrt(s0 / rr))) <= 1e-9 * cl
            if rr >= c ** (-1 / 3):
                lb_ok &= cl >= 2 * math.sqrt(c * P) * (1 - 1 / (2 * T)) * (1 - 1e-12)
        else:
            if c ** (1 / 3) * T ** 2 >= 2:
                lb_ok &= cl >= u * c ** (2 / 3) * T * (1 - 1e-12)
check("three cost formulas = u * quadrature of Xi over [0, r] (240 vectors, c = 30, 1e3, 1e6, 1e9)", worst < 1e-9, "max rel diff %.2e" % worst)
check("their lower bounds: (cP)^(1/2); 2(cP)^(1/2)(1 - 1/(2T)) for r >= c^(-1/3); u c^(2/3) T when steep", lb_ok)

# --- 2. exact N(n) ---
NMAX = 110
vecs = [(u, v) for u in range(1, 2 * NMAX + 2) for v in range(1, (2 * NMAX + 2) // (u + 1) + 1)
        if math.gcd(u, v) == 1 and (u * v + u + v - 1) // 2 <= NMAX]
vecs.sort(key=lambda a: (a[1] / a[0]))
assert all(vecs[i][1] * vecs[i + 1][0] < vecs[i + 1][1] * vecs[i][0] for i in range(len(vecs) - 1))  # strictly increasing slopes
dp = [[0] * (NMAX + 1) for _ in range(NMAX + 1)]   # dp[h][n]
dp[0][0] = 1
for u, v in vecs:
    w = (u * v + u + v - 1) // 2
    for h in range(0, NMAX + 1 - v):       # increasing h: further copies of the same vector
        add = u * h + w
        if add > NMAX:
            break
        row, new = dp[h], dp[h + v]
        for n in range(0, NMAX + 1 - add):
            if row[n]:
                new[n + add] += row[n]
pc = [sum(dp[h][n] for h in range(NMAX + 1)) for n in range(NMAX + 1)]
print("pc(0..15) from multisets and formula (1):", pc[:16])
if len(sys.argv) > 1:
    table = {}
    with open(sys.argv[1]) as fh:
        for line in fh:
            parts = line.split()
            if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                table[int(parts[0])] = int(parts[1])
    check("pc(n) equals the OEIS A084913 table for n <= %d" % NMAX, all(table.get(n) == pc[n] for n in range(NMAX + 1)))
else:
    print("(no OEIS table given: pc(n) not compared with A084913)")
Ncum = [sum(pc[:n + 1]) for n in range(NMAX + 1)]
check("pc non-decreasing and N(n) <= (n+1) pc(n) for n <= %d (exact; Lemma 4 as used)" % NMAX,
      all(pc[n] <= pc[n + 1] for n in range(NMAX)) and all(Ncum[n] <= (n + 1) * pc[n] for n in range(NMAX + 1)))

# --- 3. B1 on random chains with the proof's Xi ---
worst = float("inf")
for c in [30.0, 1e3, 1e6]:
    T, s0, s1, beta = params(c)
    intXi2 = c * (1 + math.log(s1 / s0))
    for trial in range(400):
        chain = {}
        for _ in range(random.randint(1, 8)):
            u, v = random.randint(1, 60), random.randint(1, 60)
            if math.gcd(u, v) == 1:
                chain[(u, v)] = chain.get((u, v), 0) + random.randint(1, 4)
        if not chain:
            continue
        edges = sorted(chain, key=lambda a: a[1] / a[0])
        h = n = 0
        for (u, v) in edges:
            for _ in range(chain[(u, v)]):
                n += u * h + (u * v + u + v - 1) // 2
                h += v
        rhs = sum(k * (cost_closed(u, v, c) + (u + v - 1) / 2) for (u, v), k in chain.items()) - intXi2 / 2
        worst = min(worst, (n - rhs) / max(1.0, abs(n)))
check("n(k) >= sum k_a c_Xi(a) - (1/2) int Xi^2 on 1200 random chains (float)", worst >= -1e-9, "min relative slack %.3e" % worst)


# --- 4. ln N(n) <= right side of (4) ---
def sum_lambda(c, Z=40.0):
    T, s0, s1, beta = params(c)
    M = int(2 * Z / beta) + 2        # beta c_Xi >= beta (u + v - 1)/2
    tot = 0.0
    rc0, rc1, fl = math.sqrt(c * s0), math.sqrt(c * s1), math.sqrt(c / s0)
    for u in range(1, M + 1):
        v = np.arange(1, M - u + 2, dtype=np.int64)
        vf = v.astype(np.float64)
        r = vf / u
        C = np.where(r <= s0, vf * fl, np.where(r <= s1, 2 * np.sqrt(c * u * vf) - u * rc0, u * (2 * rc1 - rc0)))
        z = beta * (C + (u + vf - 1) / 2)
        m = (z <= Z)
        if m.any():
            m &= np.gcd(v, u) == 1
            tot += float((-np.log1p(-np.exp(-z[m]))).sum())
    return tot, beta, c * (1 + math.log(s1 / s0))


best = {}
all_ok = True
tight = float("inf")
for c in [3.0, 6.0, 12.0, 25.0, 50.0, 100.0, 200.0]:
    S, beta, intXi2 = sum_lambda(c)
    for n in range(0, NMAX + 1):
        rhs = beta * n + beta / 2 * intXi2 + S
        all_ok &= math.log(Ncum[n]) <= rhs
        tight = min(tight, rhs - math.log(Ncum[n]))
        if n in (20, 50, 110) and (n not in best or rhs < best[n][0]):
            best[n] = (rhs, c)
check("ln N(n) <= beta n + (beta/2) int Xi^2 + sum lambda(beta c_Xi(a)) for n <= %d and c = 3..200 (float)" % NMAX, all_ok,
      "smallest slack %.3f" % tight)
for n in sorted(best):
    print("  n=%3d  ln N(n)=%.3f  ln pc(n)=%.3f  best right side of (4) over these c: %.3f (c=%g)" % (n, math.log(Ncum[n]), math.log(pc[n]), best[n][0], best[n][1]))
print("OK" if ok else "FAIL")
sys.exit(0 if ok else 1)
