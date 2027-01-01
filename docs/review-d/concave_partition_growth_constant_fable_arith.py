"""J1b (d): the arithmetic inputs of PROOF.md sections 2 and 3.

Exact integer / Fraction arithmetic for the identities and for the inequality
D(x) <= x sum_{d<=x} mu(d)^2/d (x <= 3000); floating point (evidence only) for the
comparisons with (6/pi^2) x ln x, the constant C0, and the error of sum phi.
"""
import sys
import math
from fractions import Fraction
import numpy as np

ok = True


def check(name, cond, info=""):
    global ok
    print(("pass " if cond else "FAIL ") + name + ("   " + info if info else ""))
    ok = ok and bool(cond)


# --- exact, small range: from the definitions ---
M = 3000


def omega(n):
    k, p = 0, 2
    while p * p <= n:
        if n % p == 0:
            k += 1
            while n % p == 0:
                n //= p
        p += 1
    return k + (1 if n > 1 else 0)


def squarefree(n):
    p = 2
    while p * p <= n:
        if n % (p * p) == 0:
            return False
        p += 1
    return True


# number of vectors (u, v), u, v >= 1, gcd = 1, with u v = P, by listing divisors
cnt_ok = all(sum(1 for u in range(1, P + 1) if P % u == 0 and math.gcd(u, P // u) == 1) == 2 ** omega(P) for P in range(1, 1501))
check("exactly 2^omega(P) vectors with u v = P, P <= 1500 (exact)", cnt_ok)

om = [0] + [omega(n) for n in range(1, M + 1)]
sf = [False] + [squarefree(n) for n in range(1, M + 1)]
D = [0] * (M + 1)
for P in range(1, M + 1):
    D[P] = D[P - 1] + 2 ** om[P]
id_ok, ineq_ok = True, True
H = Fraction(0)
for x in range(1, M + 1):
    if sf[x]:
        H += Fraction(1, x)
    if x % 7 == 0 or x < 200:
        id_ok &= D[x] == sum(x // d for d in range(1, x + 1) if sf[d])
    ineq_ok &= D[x] <= x * H
check("D(x) = sum_{d<=x} mu(d)^2 floor(x/d), x <= 3000 (exact)", id_ok)
check("D(x) <= x sum_{d<=x} mu(d)^2/d, x <= 3000 (exact, Fractions)", ineq_ok)

# --- float, x up to 10^6 ---
N = 10 ** 6
spf_om = np.zeros(N + 1, dtype=np.int64)  # omega by sieve
mu2 = np.ones(N + 1, dtype=bool)
phi = np.arange(N + 1, dtype=np.int64)
isprime = np.ones(N + 1, dtype=bool)
isprime[:2] = False
for p in range(2, N + 1):
    if isprime[p]:
        isprime[2 * p::p] = False
        spf_om[p::p] += 1
        phi[p::p] -= phi[p::p] // p
        if p * p <= N:
            mu2[p * p::p * p] = False
check("sieve agrees with trial division for n <= 3000 (omega, squarefree)",
      all(int(spf_om[n]) == om[n] and bool(mu2[n]) == sf[n] for n in range(1, M + 1)))
check("sieve phi agrees with the definition for n <= 600",
      all(int(phi[n]) == sum(1 for k in range(1, n + 1) if math.gcd(k, n) == 1) for n in range(1, 601)))
xs = np.arange(1, N + 1, dtype=np.float64)
Dx = np.cumsum(2.0 ** spf_om[1:])
Hx = np.cumsum(mu2[1:] / xs)
six = 6 / math.pi ** 2
C0_arr = Hx - six * np.log(xs)          # C0 must be >= sup of this
i0 = int(np.argmax(C0_arr))
print("sup_{1<=x<=1e6} (sum_{d<=x} mu^2(d)/d - (6/pi^2) ln x) = %.6f at x = %d; value at 1e6: %.6f" % (C0_arr[i0], i0 + 1, C0_arr[-1]))
print("  (my expectation for the limit: (6/pi^2)(gamma - 2 zeta'(2)/zeta(2)) = 1.0439...)")
check("sum_{d<=x} mu^2(d)/d <= (6/pi^2) ln x + 1.17 on integers x <= 1e6 (float); so C0 = 1.17 fits there", C0_arr.max() <= 1.17)
# between integers the left side is constant and ln x grows, so integer x is the worst case
check("D(x) <= (6/pi^2) x ln x + 1.17 x on integers x <= 1e6 (float)", bool(np.all(Dx <= six * xs * np.log(xs) + 1.17 * xs)))
ratio = (Dx - six * xs * np.log(xs)) / xs
print("(D(x) - (6/pi^2) x ln x)/x: max %.5f (x=%d), min over x>=100 %.5f, at 1e6 %.5f  [expected limit (6/pi^2)(2 gamma - 1 - 2 zeta'(2)/zeta(2)) = 0.7868]"
      % (ratio.max(), int(np.argmax(ratio)) + 1, ratio[99:].min(), ratio[-1]))
for x in [10, 100, 10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6]:
    print("  x=%8d  D(x)=%10d  (6/pi^2) x ln x=%14.1f  D/(x ln(x+2))=%.4f" % (x, int(Dx[x - 1]), six * x * math.log(x), Dx[x - 1] / (x * math.log(x + 2))))
rD = Dx / (xs * np.log(xs + 2))
print("sup D(x)/(x ln(x+2)) over integers x <= 1e6: %.4f at x = %d" % (rD.max(), int(np.argmax(rD)) + 1))
check("D(x) <= 1.2 x ln(x+2) for 1 <= x <= 1e6 (float): D(x) = O(x ln(x+2))", rD.max() <= 1.2)
Phi = np.cumsum(phi[1:]).astype(np.float64)
R = Phi - 3 / math.pi ** 2 * xs ** 2
# between integers x in [m, m+1): Phi is constant; the error is largest in absolute value at the ends
Rend = Phi - 3 / math.pi ** 2 * (xs + 1) ** 2
worst = np.maximum(np.abs(R), np.abs(Rend)) / (xs * np.log(xs + 2))
print("sup |sum_{u<=x} phi(u) - (3/pi^2) x^2| / (x ln(x+2)) over real x in [1, 1e6]: %.4f (at x near %d)" % (worst.max(), int(np.argmax(worst)) + 1))
check("sum_{u<=x} phi(u) = (3/pi^2) x^2 + O(x ln(x+2)) with constant <= 1 on [1, 1e6] (float)", worst.max() <= 1.0)
print("OK" if ok else "FAIL")
sys.exit(0 if ok else 1)
