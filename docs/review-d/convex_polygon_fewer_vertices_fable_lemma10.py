"""CV2 program 1: Lemma 10 and the numbers of sections 10 and 11, with exact fractions.

Nothing is imported from the repository. c(n) = tan(pi/n) tan(2 pi/n)/n is enclosed between two fractions:
pi between two 50-digit decimals, sin and cos by their alternating series (argument in (0, 1)).
Checked (rigorous, fractions):
  A. inequality (8)  n (1 - (k-1) delta) >= 2k (1 + (k-1) c(n-1))  for 9 <= n <= 400 and EVERY integer k with
     2 <= k <= (n+1)/5 (the proof's program checks only the largest k, for n <= 40), and s < 1;
  B. the printed values s(9, 2) = 0.4507..., 2k/n = 0.4444...;
  C. the three estimates of the part n >= 40 for m = 39, ..., 400: delta <= 3/m + 3/m^2 + 40/m^3, c(m) <= 20/m^3,
     and the final difference; the constant 0.843 at u = 2 pi/39;
  D. where (8) first fails below n = 5k - 1 (information only);
  E. section 11: tau(9,2), tau(8,1), tau(6,1), tau(7,1), the bound 2 + pi/2, monotonicity of the bound U(n) for n <= 400,
     Theorem 3 (b): for 11 <= n <= 400 and all k with 2k < n <= 3k - 2: tau(n-1, k-1) < 2 + pi/2 and (k-1) c(n-1) > k c(n);
     and the excluded pairs with n <= 10.
"""
from fractions import Fraction as F
import sys

PI_LO = F(314159265358979323846264338327950288419716939937510, 10**50)
PI_HI = PI_LO + F(1, 10**50)


def sin_iv(lo, hi):
    """sin on [lo, hi] inside (0, 1): increasing; even number of terms is below, odd above."""
    def part(x, terms):
        t, s = x, F(0)
        for j in range(terms):
            s += t
            t = -t * x * x / ((2 * j + 2) * (2 * j + 3))
        return s
    return part(lo, 14), part(hi, 15)


def cos_iv(lo, hi):
    """cos on [lo, hi] inside (0, 1): decreasing."""
    def part(x, terms):
        t, s = F(1), F(0)
        for j in range(terms):
            s += t
            t = -t * x * x / ((2 * j + 1) * (2 * j + 2))
        return s
    return part(hi, 14), part(lo, 15)


SCALE = 10**40
TAN = {}


def tan_iv(num, den):
    """tan(num*pi/den) for 0 < num*pi/den < 1.4 (both series alternate with decreasing terms for x^2 < 2), rounded outwards to 40 decimals."""
    if (num, den) not in TAN:
        lo, hi = PI_LO * num / den, PI_HI * num / den
        assert 0 < lo and hi < F(14, 10)
        s, c = sin_iv(lo, hi), cos_iv(lo, hi)
        assert c[0] > 0
        a, b = s[0] / c[1], s[1] / c[0]
        TAN[(num, den)] = (F(a.numerator * SCALE // a.denominator, SCALE), F(-((-b.numerator * SCALE) // b.denominator), SCALE))
    return TAN[(num, den)]


CACHE = {}


def c_iv(n):
    if n not in CACHE:
        a, b = tan_iv(1, n), tan_iv(2, n)
        CACHE[n] = (a[0] * b[0] / n, a[1] * b[1] / n)
    return CACHE[n]


def tau_iv(n, k):
    a, b = tan_iv(1, n), tan_iv(2, n)
    return (n - 2 * k) * a[0] + k * b[0], (n - 2 * k) * a[1] + k * b[1]


ok = True


def check(cond, text):
    global ok
    if not cond:
        ok = False
        print("FAIL:", text)


BOUND_LO = 2 + PI_LO / 2  # 2 + pi/2 from below

# A. inequality (8), all k
worst = None
for n in range(9, 401):
    cn, cb = c_iv(n), c_iv(n - 1)
    check(cb[0] > cn[1], f"c decreases at {n}")
    dl_hi = cb[1] / cn[0] - 1
    dl_lo = cb[0] / cn[1] - 1
    for k in range(2, (n + 1) // 5 + 1):
        left = n * (1 - (k - 1) * dl_hi)
        right = 2 * k * (1 + (k - 1) * cb[1])
        check(left >= right, f"(8) at n={n}, k={k}")
        s_lo = (1 - (k - 1) * dl_hi) / (1 + (k - 1) * cb[1])
        s_hi = (1 - (k - 1) * dl_lo) / (1 + (k - 1) * cb[0])
        check(s_hi < 1, f"s<1 at {n},{k}")
        m = s_lo - F(2 * k, n)
        if worst is None or m < worst[0]:
            worst = (m, n, k)
print(f"A. (8) and s < 1 hold for 9 <= n <= 400 and all 2 <= k <= (n+1)/5; least s - 2k/n = {float(worst[0]):.6f} at (n, k) = {worst[1:]}")

# B. printed values
cn, cb = c_iv(9), c_iv(8)
s_lo = (2 - cb[1] / cn[0]) / (1 + cb[1])
s_hi = (2 - cb[0] / cn[1]) / (1 + cb[0])
check(F(45085, 100000) < s_lo and s_hi < F(45086, 100000), "s(9,2) = 0.45085...")
printed_ok = F(4507, 10000) < s_lo and s_hi < F(4508, 10000)
print(f"B. s(9, 2) in [{float(s_lo):.10f}, {float(s_hi):.10f}], 2k/n = {4/9:.10f}; the printed value 0.4507... is {'right' if printed_ok else 'NOT right (it is 0.45085...)'}")

# C. the estimates for n >= 40 (m = n - 1 >= 39)
for m in range(39, 401):
    cn, cb = c_iv(m + 1), c_iv(m)
    dl_hi = cb[1] / cn[0] - 1
    check(dl_hi <= F(3, m) + F(3, m * m) + F(40, m**3), f"delta bound m={m}")
    check(cb[1] <= F(20, m**3), f"c(m) <= 20/m^3 at m={m}")
    check(F(4, 5) - F(42, 5 * m) - F(8, m * m) > 0, f"final difference m={m}")
    # the real k = (m+2)/5 of the proof
    k = F(m + 2, 5)
    check((m + 1) * (1 - (k - 1) * dl_hi) >= 2 * k * (1 + (k - 1) * cb[1]), f"(8) with real k at m={m}")
# 0.843: (u/sin u + 2u/sin 2u - 2)/u^2 at u = 2 pi/39
ulo, uhi = PI_LO * 2 / 39, PI_HI * 2 / 39
s1, s2 = sin_iv(ulo, uhi), sin_iv(2 * ulo, 2 * uhi)
assert s1[0] > 0 and s2[0] > 0
val_hi = (uhi / s1[0] + 2 * uhi / s2[0] - 2) / (ulo * ulo)
check(val_hi < F(843, 1000), "0.843")
check(4 * PI_HI * PI_HI * F(843, 1000) < 34, "4 pi^2 0.843 < 34")
t1, t2 = tan_iv(1, 39), tan_iv(2, 39)
check(39 * 39 * t1[1] * t2[1] < 20, "m^2 tan tan < 20 at 39")
print(f"C. estimates of the part n >= 40 hold for m = 39..400; the constant is {float(val_hi):.6f} < 0.843; 39^2 tan tan = {float(39*39*t1[1]*t2[1]):.5f} < 20")

# D. below the range (information)
info = []
for k in range(2, 21):
    for n in range(5 * k - 2, 2 * k, -1):
        cn, cb = c_iv(n), c_iv(n - 1)
        dl_lo = cb[0] / cn[1] - 1
        if n * (1 - (k - 1) * dl_lo) < 2 * k * (1 + (k - 1) * cb[0]):
            info.append((k, n))
            break
print("D. information: for each k the largest n < 5k - 1 where (8) certainly fails (k, n):", info)

# E. section 11
def U(n):
    a = tan_iv(1, n)
    c = c_iv(n)
    return n * a[0] * (1 + F(n + 1, 5) * c[0]), n * a[1] * (1 + F(n + 1, 5) * c[1])

t92, t81, t61, t71 = tau_iv(9, 2), tau_iv(8, 1), tau_iv(6, 1), tau_iv(7, 1)
check(F(34980, 10000) < t92[0] and t92[1] < F(34981, 10000), "tau(9,2)=3.4980")
check(F(34852, 10000) < t81[0] and t81[1] < F(34853, 10000), "tau(8,1)=3.4852")
check(F(4041, 1000) < t61[0] and t61[1] < F(4042, 1000), "tau(6,1)=4.041")
check(F(3661, 1000) < t71[0] and t71[1] < F(3662, 1000), "tau(7,1)=3.661")
check(t92[1] < BOUND_LO and t81[1] < BOUND_LO, "both below 2+pi/2")
check(t61[0] > 2 + PI_HI / 2 and t71[0] > 2 + PI_HI / 2, "n=6,7 above")
for n in range(9, 401):
    for k in range(2, (n + 1) // 5 + 1):
        check(tau_iv(n, k)[1] < BOUND_LO, f"tau({n},{k}) < 2+pi/2")
for n in range(8, 401):
    check(tau_iv(n, 1)[1] < BOUND_LO, f"tau({n},1) < 2+pi/2")
for n in range(9, 400):
    check(U(n + 1)[1] < U(n)[0], f"U decreases at {n}")
print(f"E1. tau(9,2) = {float(t92[0]):.6f}, tau(8,1) = {float(t81[0]):.6f}, tau(6,1) = {float(t61[0]):.6f}, tau(7,1) = {float(t71[0]):.6f}, 2 + pi/2 = {float(BOUND_LO):.6f}; tau < 2 + pi/2 for all pairs of (a) with n <= 400")
closest = None
count = 0
for n in range(11, 401):
    for k in range(3, n):
        if 2 * k < n <= 3 * k - 2:
            count += 1
            t = tau_iv(n - 1, k - 1)
            check(t[1] < BOUND_LO, f"(b) condition at ({n},{k})")
            check((k - 1) * c_iv(n - 1)[0] > k * c_iv(n)[1], f"(b) comparison at ({n},{k})")
            gap = BOUND_LO - t[1]
            if closest is None or gap < closest[0]:
                closest = (gap, n, k)
print(f"E2. Theorem 3 (b): {count} pairs with 11 <= n <= 400; condition and comparison hold; closest to 2 + pi/2: gap {float(closest[0]):.5f} at (n, k) = {closest[1:]}")
for n in range(5, 11):
    for k in range(2, n):
        if 2 * k < n <= 3 * k - 2:
            t = tau_iv(n - 1, k - 1)
            print(f"    excluded pair (n, k) = ({n}, {k}): tau(n-1, k-1) = {float(t[0]):.4f} ({'above' if t[0] > 2 + PI_HI/2 else 'below'} 2 + pi/2), comparison (k-1)c(n-1) > k c(n): {(k-1)*c_iv(n-1)[0] > k*c_iv(n)[1] if n-1 >= 5 else 'n-1 < 5'}")
print("OK" if ok else "FAIL")
sys.exit(0 if ok else 1)
