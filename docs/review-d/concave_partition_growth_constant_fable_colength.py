"""J1b (f): the colength bound of PROOF.md section 3, and the function n*(c).

Exact (Fraction): for parameters with rational square roots (c = m^2, s0 = (a/b)^2, q = (p/r)^2),
random and greedily filled members k of the family F: the budgets telescope, X_k(s) <= (c/s_i)^(1/2)
on (s_i, s_(i+1)], X_k <= (c/s0)^(1/2) on [0, s0], X_k = 0 from s_J on, area = (1/2) int X_k^2 <=
(c/2)(1 + J eta), perimeter part <= (1/2)((c/s0)^(1/2) + q^(1/2) (c s_J)^(1/2)), n(k) from (1) equals
area + perimeter part (identity (3), taken as given) and n(k) <= n*(c).
FLOATING POINT (evidence only): n*(c) is increasing for ln c in [46, 400] and jumps by a factor
1 + O(1/J) where J does; J and n*(c) against their stated asymptotics.
"""
import sys
import math
import random
from fractions import Fraction as Fr

ok = True


def check(name, cond, info=""):
    global ok
    print(("pass " if cond else "FAIL ") + name + ("   " + info if info else ""))
    ok = ok and bool(cond)


random.seed(11)
tests = 0
slack_min = None
all_ok = {k: True for k in ["telescope", "X", "area", "perim", "id3", "nstar", "geom"]}
for (m, a, b, p, r, J) in [(240, 1, 3, 5, 4, 4), (600, 2, 5, 6, 5, 5), (900, 1, 1, 7, 6, 3), (500, 3, 2, 11, 10, 6), (1000, 1, 10, 3, 2, 5), (360, 1, 4, 9, 8, 7)]:
    c = Fr(m * m)
    rs0 = Fr(a, b)                       # s0^(1/2)
    rq = Fr(p, r)                        # q^(1/2)
    q, eta = rq * rq, rq * rq - 1
    s = [rs0 * rs0 * q ** j for j in range(J + 1)]
    rs = [rs0 * rq ** j for j in range(J + 1)]          # s_j^(1/2)
    mu = [m / rs[j] - m / rs[j + 1] for j in range(J)]
    all_ok["telescope"] &= all(mu[j] == (m / rs[j]) * (1 - 1 / rq) for j in range(J))
    all_ok["telescope"] &= all(sum(mu[i:]) == m / rs[i] - m / rs[J] for i in range(J))
    all_ok["geom"] &= q * (1 - 1 / rq) * m * sum(rs[:J]) <= rq * m * rs[J]
    all_ok["geom"] &= sum((1 + s[j + 1]) * mu[j] for j in range(J)) <= m / rs0 + rq * m * rs[J]
    nstar = c / 2 * (1 + J * eta) + Fr(1, 2) * (m / rs0 + q * m * rs[J])
    blocks = []
    for j in range(J):
        U = int(mu[j])
        vs = [(u, v) for u in range(1, U + 1) for v in range(int(s[j] * u) + 1, int(s[j + 1] * u) + 1)
              if s[j] * u < v <= s[j + 1] * u and math.gcd(u, v) == 1]
        blocks.append(vs)
    for trial in range(60):
        k = {}
        for j in range(J):
            if not blocks[j]:
                continue
            budget = mu[j]
            greedy = trial % 3 == 0
            for _ in range(200 if greedy else random.randint(1, 12)):
                cand = [x for x in random.sample(blocks[j], min(25, len(blocks[j]))) if x[0] <= budget]
                if not cand:
                    continue
                u, v = random.choice(cand)
                mult = int(budget // u) if (greedy and random.random() < 0.3) else random.randint(1, max(1, int(budget // u) // 3))
                k[(u, v)] = k.get((u, v), 0) + mult
                budget -= mult * u
            assert budget >= 0
        if not k:
            continue
        tests += 1
        # n(k) from (1)
        edges = sorted(k, key=lambda x: Fr(x[1], x[0]))
        h = n = 0
        for (u, v) in edges:
            for _ in range(k[(u, v)]):
                n += u * h + Fr(u * v + u + v - 1, 2)
                h += v
        # X_k from its definition: X(s) = sum of k_a u_a over slopes > s; constant between consecutive slopes
        slopes = sorted(set(Fr(v, u) for (u, v) in k))
        X = lambda x: sum(k[(u, v)] * u for (u, v) in k if Fr(v, u) > x)
        area = Fr(0)
        prev = Fr(0)
        for sl in slopes:
            xv = X(prev)                 # value on [prev, sl)
            area += (sl - prev) * xv * xv
            # bound on X on this piece: find i with prev in (s_i, s_(i+1)] or prev <= s0
            probe = (prev + sl) / 2
            if probe <= s[0]:
                all_ok["X"] &= xv <= m / rs0
            else:
                i = max(j for j in range(J + 1) if s[j] < probe)
                all_ok["X"] &= (xv == 0) if i == J else (xv <= m / rs[i])
            prev = sl
        area /= 2
        all_ok["X"] &= X(s[J]) == 0 and slopes[-1] <= s[J]
        perim = sum(kk * Fr(u + v - 1, 2) for (u, v), kk in k.items())
        all_ok["area"] &= area <= c / 2 * (1 + J * eta)
        all_ok["perim"] &= perim <= Fr(1, 2) * (m / rs0 + rq * m * rs[J])
        all_ok["id3"] &= n == area + perim
        all_ok["nstar"] &= n <= nstar
        sl_ = float(n / nstar)
        slack_min = sl_ if slack_min is None else max(slack_min, sl_)
check("budgets: mu_j = (c/s_j)^(1/2)(1 - q^(-1/2)) and sum_{j>=i} mu_j telescopes (exact)", all_ok["telescope"])
check("sum_j s_(j+1) mu_j <= q^(1/2)(c s_J)^(1/2) and (1/2) sum_j (1 + s_(j+1)) mu_j bound (exact)", all_ok["geom"])
check("X_k(s) <= (c/s_i)^(1/2) on (s_i, s_(i+1)], <= (c/s0)^(1/2) on [0, s0], = 0 from s_J on (%d members, exact)" % tests, all_ok["X"])
check("area (1/2) int X_k^2 <= (c/2)(1 + J eta) (exact)", all_ok["area"])
check("perimeter part <= (1/2)((c/s0)^(1/2) + q^(1/2)(c s_J)^(1/2)) (exact; the display has q in place of q^(1/2), weaker)", all_ok["perim"])
check("n(k) from (1) = area + perimeter part (exact)", all_ok["id3"])
check("n(k) <= n*(c) (exact)", all_ok["nstar"], "largest n(k)/n*(c) seen: %.4f" % slack_min)

# --- n*(c) as a function of c (float) ---
def nstar_f(L, eta):
    """n*(c) with ln c = L; returns (ln n*, J)."""
    q = 1 + eta
    T = L * L
    ls0 = 2 * math.log(T) - L / 3           # ln s0
    ls1 = L / 3 - 2 * math.log(T)
    J = math.floor((ls1 - ls0) / math.log(q))
    lsJ = ls0 + J * math.log(q)
    # terms: (c/2)(1 + J eta), (1/2)(c/s0)^(1/2), (q/2)(c sJ)^(1/2); work with logs, c up to e^400
    t1 = L + math.log((1 + J * eta) / 2)
    t2 = 0.5 * (L - ls0) + math.log(0.5)
    t3 = 0.5 * (L + lsJ) + math.log(q / 2)
    mx = max(t1, t2, t3)
    return mx + math.log(math.exp(t1 - mx) + math.exp(t2 - mx) + math.exp(t3 - mx)), J


for eta in [0.5, 0.1, 0.01]:
    inc = True
    worst_jump = 0.0
    prev, prevJ = nstar_f(46.0, eta)
    L = 46.0
    step = 1e-3
    njumps = 0
    while L < 400:
        L += step
        cur, J = nstar_f(L, eta)
        inc &= cur > prev
        if J != prevJ:
            njumps += 1
            inc &= J == prevJ + 1
            # the jump itself: subtract the smooth growth over one step (about step * 1)
            worst_jump = max(worst_jump, (math.exp(cur - prev - step) - 1) * J)
        prev, prevJ = cur, J
    check("eta=%g: n*(c) increasing and J non-decreasing by steps of 1 for ln c in [46, 400] (grid 1e-3, float)" % eta, inc,
          "%d jumps, largest (relative jump) * J = %.3f" % (njumps, worst_jump))
    check("eta=%g: the jump factor is 1 + O(1/J): (relative jump) * J <= 1.1" % eta, worst_jump <= 1.1)
    for L in [50.0, 100.0, 1e3, 1e5, 1e7]:
        q = 1 + eta
        ln_n, J = nstar_f(L, eta) if L <= 600 else (None, math.floor((2 * L / 3 - 8 * math.log(L)) / math.log(q)))
        rJ = J * math.log(q) / (2 * L / 3)
        if ln_n is not None:
            rn = math.exp(ln_n - L - math.log(L / 3 * eta / math.log(q)))
            print("   ln c=%g: J=%d, J ln q/((2/3) ln c)=%.4f, n*(c)/((c/3)(ln c) eta/ln q)=%.4f" % (L, J, rJ, rn))
        else:
            print("   ln c=%g: J=%d, J ln q/((2/3) ln c)=%.4f" % (L, J, rJ))
print("Note: J ln q/((2/3) ln c) = 1 - 12 ln ln c/ln c - ..., so the o(1) of section 3 is of order ln ln c/ln c (slow, but it tends to 0).")
print("OK" if ok else "FAIL")
sys.exit(0 if ok else 1)
