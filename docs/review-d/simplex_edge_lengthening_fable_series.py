"""Task J2c, program 2: the sentence added to Lemma 2 of problems/simplex_edge_lengthening/PROOF.md, and the
statement attributed to Vybiral (Corollary 2) in the remark after Lemma 3.

Lemma 2.  For 0 < s < 1: 1 - (1-b)^s = sum_{k>=1} a_k b^k, g_j = a_{j+2}/a_2, G = sum g_j b^j, 1/G = 1 - B,
B = sum_{j>=1} beta_j b^j.  Added sentence: "As g_k >= beta_k g_0 = beta_k >= 0, the series B converges absolutely
where G does, so for |b| <= 1, and G (1 - B) = 1 holds there also for the values of the series."

Exact (Fractions), for s in {1/10, 1/3, 1/2, 2/3, 9/10, 99/100} and all k <= K:
  - a_k from the binomial series, computed from the definition a_k = -C(s,k) (-1)^k, compared with the printed product;
  - beta_k from the recurrence that defines 1/G, and 0 <= beta_k <= g_k;
  - the Cauchy product G (1 - B) = 1 coefficient by coefficient;
  - partial sums: sum_{j<=K} g_j < (1-s)/a_2 = G(1) and sum_{j<=K} beta_j < 1 - a_2/(1-s) = 1 - 1/G(1);
  - H = (1-B)^(-1/2) = G^(1/2) as a power series: h_j >= 0, h_0 = 1, H^2 = G, so kappa = sqrt(a_2/(1-s)) b H has
    coefficients >= 0, and (1-s) kappa^2 = sum_{k>=2} a_k b^k coefficient by coefficient.
Floating point (evidence only, and weak for small s, where the series converge slowly), N = 4000 terms, s = 0.5,
0.7, 0.9: G(b)(1 - B(b)) at b = 1, -1, i, exp(2i), exp(0.3i), and kappa(b)^2 against (1-(1-b)^s - s b)/(1-s) at
these points; the error must be within the bound that the tail of G(1) gives.

Vybiral, Corollary 2: for a real positive semidefinite m x m matrix K with ones on the diagonal, K o K - J/m >= 0.
In the form of the remark: sum l_i l_j K_ij^2 >= (sum l_i)^2 / m for every real vector l (signs allowed).
Exact: K_ij = w_i.w_j / (|w_i||w_j|) with integer vectors w_i in Z^r (r <= m, so K may be singular);
K_ij^2 is rational.  Also the trace identity sum l_i l_j K_ij^2 = tr(S^2), S = sum l_i w_i w_i^T / |w_i|^2, tr S = sum l_i.
"""
import cmath
import random
import sys
import time
from fractions import Fraction as Fr

random.seed(3)
T0 = time.time()
FAIL = []
COUNT = {}


def need(cond, what):
    COUNT[what] = COUNT.get(what, 0) + 1
    if not cond:
        FAIL.append(what)


def binom_coeff(s, k):
    """C(s, k) = s (s-1) ... (s-k+1) / k!  (definition)."""
    c = Fr(1)
    for i in range(k):
        c = c * (s - i) / (i + 1)
    return c


K = 90
for s in (Fr(1, 10), Fr(1, 3), Fr(1, 2), Fr(2, 3), Fr(9, 10), Fr(99, 100)):
    # (1-b)^s = sum C(s,k) (-b)^k, so a_k = -C(s,k) (-1)^k for k >= 1
    a = [None] + [-binom_coeff(s, k) * (-1) ** k for k in range(1, K + 3)]
    for k in range(1, K + 3):
        printed = s
        for i in range(1, k):
            printed *= (i - s)
        for i in range(1, k + 1):
            printed /= i
        need(a[k] == printed and a[k] > 0, "a_k = s(1-s)(2-s)...(k-1-s)/k! > 0")
    need(a[1] == s, "a_1 = s")
    g = [a[j + 2] / a[2] for j in range(K + 1)]
    need(g[0] == 1 and all(x > 0 for x in g), "g_0 = 1, g_j > 0")
    for j in range(K):
        need(g[j + 1] / g[j] == (j + 2 - s) / (j + 3), "g_{j+1}/g_j = (j+2-s)/(j+3)")
    for j in range(1, K):
        need(g[j] ** 2 <= g[j - 1] * g[j + 1], "g_j^2 <= g_{j-1} g_{j+1}")
    beta = [Fr(0)] * (K + 1)
    for k in range(1, K + 1):
        beta[k] = g[k] - sum(beta[j] * g[k - j] for j in range(1, k))
        need(0 <= beta[k] <= g[k], "0 <= beta_k <= g_k (the added sentence)")
    # Cauchy product G (1 - B) = 1
    onem = [Fr(1)] + [-x for x in beta[1:]]
    for k in range(K + 1):
        c = sum(g[j] * onem[k - j] for j in range(k + 1))
        need(c == (1 if k == 0 else 0), "G (1 - B) = 1 as power series")
    G1 = (1 - s) / a[2]
    need(sum(g) < G1, "partial sums of G(1) below (1-s)/a_2")
    need(sum(beta) < 1 - 1 / G1 < 1, "partial sums of B(1) below 1 - 1/G(1) < 1")
    # H with H^2 = G
    h = [Fr(1)] + [Fr(0)] * K
    for k in range(1, K + 1):
        h[k] = (g[k] - sum(h[j] * h[k - j] for j in range(1, k))) / 2
        need(h[k] >= 0, "coefficients of G^(1/2) = (1-B)^(-1/2) are >= 0")
    for k in range(K + 1):
        need(sum(h[j] * h[k - j] for j in range(k + 1)) == g[k], "H^2 = G")
    # (1-s) kappa^2 = a_2 b^2 H^2: coefficient of b^k is a_2 g_{k-2} = a_k
    for k in range(2, K + 2):
        need(a[2] * g[k - 2] == a[k], "(1-s) kappa^2 = sum_{k>=2} a_k b^k")

# floating point, many terms
N = 4000
for s in (0.5, 0.7, 0.9):
    a = [0.0] * (N + 3)
    a[1] = s
    for k in range(1, N + 2):
        a[k + 1] = a[k] * (k - s) / (k + 1)
    g = [a[j + 2] / a[2] for j in range(N + 1)]
    beta = [0.0] * (N + 1)
    for k in range(1, N + 1):
        acc = g[k]
        for j in range(1, k):
            acc -= beta[j] * g[k - j]
        beta[k] = acc
    tail = 1.0 - sum(a[1:N + 3])  # = sum of the a_k not used
    tG = tail / a[2]              # tail of G(1); the tail of B(1) is at most this, because beta_k <= g_k
    G1 = (1 - s) / a[2]
    worst = 0.0
    for b in (1, -1, 1j, cmath.exp(2j), cmath.exp(0.3j)):
        Gv = sum(g[j] * b ** j for j in range(N + 1))
        Bv = sum(beta[j] * b ** j for j in range(1, N + 1))
        err = abs(Gv * (1 - Bv) - 1)
        worst = max(worst, err)
        # |G_N (1-B_N) - G (1-B)| <= tG |1-B| + |G_N| tB <= (2 + G1) tG
        need(err <= (2 + G1) * tG + 1e-9, "float: G(b)(1-B(b)) = 1 on |b| = 1 up to the tail")
        need(abs(Bv) <= 1 - a[2] / (1 - s) + 1e-12, "float: |B(b)| <= B(1) = 1 - 1/G(1)")
        lhs = (1 - (1 - b) ** s - s * b) / (1 - s)
        kap2 = a[2] / (1 - s) * b * b / (1 - Bv)
        worst = max(worst, abs(lhs - kap2))
        # |1/(1-B_N) - 1/(1-B)| <= tB / ((1-B(1))(1-B_N(1))) <= G1^2 tG, times a_2/(1-s) = 1/G1
        need(abs(lhs - kap2) <= G1 * tG + 1e-9, "float: kappa(b)^2 = (1-(1-b)^s - s b)/(1-s) on |b| = 1")
    print(f"s={s}: tail of G(1) after {N} terms {tG:.3e}, largest error seen {worst:.3e}; sum beta_j (j<={N}) = {sum(beta):.6f}, 1-1/G(1) = {1 - a[2] / (1 - s):.6f}")

# Vybiral's Corollary 2 in the form of the remark, exact
for trial in range(4000):
    m = random.randint(2, 6)
    r = random.randint(1, m)
    w = [[random.randint(-4, 4) for _ in range(r)] for _ in range(m)]
    if any(all(x == 0 for x in v) for v in w):
        continue
    nn = [sum(x * x for x in v) for v in w]
    K2 = [[Fr(sum(x * y for x, y in zip(w[i], w[j])) ** 2, nn[i] * nn[j]) for j in range(m)] for i in range(m)]
    l = [Fr(random.randint(-9, 9), random.randint(1, 5)) for _ in range(m)]
    q = sum(l[i] * l[j] * K2[i][j] for i in range(m) for j in range(m))
    need(q >= sum(l) ** 2 / m, "sum l_i l_j K_ij^2 >= (sum l_i)^2/m, real l of any sign (exact)")
    S = [[sum(l[i] * Fr(w[i][p] * w[i][c], nn[i]) for i in range(m)) for c in range(r)] for p in range(r)]
    need(sum(S[p][p] for p in range(r)) == sum(l), "tr S = sum l_i")
    need(sum(S[p][c] * S[c][p] for p in range(r) for c in range(r)) == q, "tr S^2 = sum l_i l_j K_ij^2")
# equality case of the remark: orthonormal w_i and l_i = 1/m
for m in range(2, 7):
    q = sum(Fr(1, m) * Fr(1, m) * (1 if i == j else 0) for i in range(m) for j in range(m))
    need(q == Fr(1, m), "equality for K = I, l = (1/m,...,1/m)")

for k in sorted(COUNT):
    print(f"{COUNT[k]:7d} checks: {k}")
print("time %.1f s" % (time.time() - T0))
if FAIL:
    print("failed:", sorted(set(FAIL)))
    print("FAIL")
    sys.exit(1)
print("OK")
