"""Review J2b, part 3: stratified_sampling_precedence, the changed sentences of sections 5 and 6.

FLOATING POINT is used for everything that involves cos, exp, log or sqrt: those parts are evidence only.
The parts marked 'exact' use fractions.  Nothing is imported from the repository.

Setting of section 5: the n rates c, t, ..., t; X = number of successes; m = t + (c - t)/n; Y binomial (n, m),
independent; f(v) = E exp(iv(X - Y)); g = P(X > Y) - P(X < Y).
"""

import cmath
import math
import random
import sys
from fractions import Fraction

FAILS = []


def check(ok, what):
    if not ok:
        FAILS.append(what)
        print("FAIL:", what)


def pmf(rates):
    """Law of the number of successes, by the definition (one trial after the other)."""
    out = [1]
    for p in rates:
        new = [0] * (len(out) + 1)
        for k, x in enumerate(out):
            new[k] += x * (1 - p)
            new[k + 1] += x * p
        out = new
    return out


def g_of(rates):
    n = len(rates)
    m = sum(rates) / n
    px, py = pmf(rates), pmf([m] * n)
    return sum(px[x] * py[y] * ((x > y) - (x < y)) for x in range(n + 1) for y in range(n + 1))


def one_trial_identity(rng):
    """|1 - p + p exp(iv)|^2 = 1 - 2p(1-p)(1 - cos v)  (float)."""
    worst = 0.0
    for _ in range(20000):
        p, v = rng.random(), rng.uniform(-7, 7)
        worst = max(worst, abs(abs(1 - p + p * cmath.exp(1j * v)) ** 2 - (1 - 2 * p * (1 - p) * (1 - math.cos(v)))))
    check(worst < 1e-12, f"one-trial identity, error {worst}")
    print(f"one trial: |1-p+p e^(iv)|^2 = 1 - 2p(1-p)(1-cos v) on 20000 random (p, v), largest error {worst:.1e}  [float]")


def sum_of_variances():
    """exact: sum of p(1-p) over the 2n trials = 2n t(1-t) + [c(1-c) - t(1-t) + (1-2t)(c-t)] - (c-t)^2/n."""
    worst = Fraction(0)
    for c, t in [(Fraction(1), Fraction(3, 10)), (Fraction(9, 10), Fraction(2, 5)), (Fraction(3, 4), Fraction(1, 2)),
                 (Fraction(1), Fraction(1, 100)), (Fraction(1, 2), Fraction(99, 200))]:
        for n in (2, 3, 10, 1000, 10 ** 6):
            m = t + (c - t) / n
            total = c * (1 - c) + (n - 1) * t * (1 - t) + n * m * (1 - m)
            rest = total - 2 * n * t * (1 - t)
            check(rest == c * (1 - c) - t * (1 - t) + (1 - 2 * t) * (c - t) - (c - t) ** 2 / n, f"variance sum, {c}, {t}, {n}")
            worst = max(worst, abs(rest))
    check(worst <= 1, "the O(1) term is not bounded by 1")
    print(f"sum of p(1-p) over the 2n trials = 2n t(1-t) + O(1): closed form of the rest confirmed, |rest| <= {float(worst):.3f}  [exact]")


def log_abs2(c, t, n, u):
    """log |f(u)|^2 by the formula for one trial, as printed: the sum over the 2n trials."""
    m = t + (c - t) / n
    w = 2 * math.sin(u / 2) ** 2  # 1 - cos u
    return (math.log1p(-2 * c * (1 - c) * w) + (n - 1) * math.log1p(-2 * t * (1 - t) * w) + n * math.log1p(-2 * m * (1 - m) * w))


def abs_f_direct(c, t, n, u):
    """|f(u)| from the definition f(u) = E exp(iu(X - Y)), with the two laws computed trial by trial."""
    m = t + (c - t) / n
    px, py = pmf([c] + [t] * (n - 1)), pmf([m] * n)
    fx = sum(p * cmath.exp(1j * u * k) for k, p in enumerate(px))
    fy = sum(p * cmath.exp(-1j * u * k) for k, p in enumerate(py))
    return abs(fx * fy)


def the_limit():
    print("|f(v/sqrt(n))| against exp(-t(1-t) v^2)  [float]; last columns: n * (difference), and the printed error term")
    print("    c     t     v        n     |f(v/sqrt n)|   exp(-t(1-t)v^2)   n*diff     n*(log|f|^2 + (v^2/n) sum p(1-p))/v^4")
    for c, t in [(1.0, 0.3), (0.9, 0.4), (0.75, 0.5), (1.0, 0.26)]:
        for v in (0.5, 1.0, 2.0, 3.0):
            limit = math.exp(-t * (1 - t) * v * v)
            scaled = []
            for n in (10 ** 2, 10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6):
                u = v / math.sqrt(n)
                la = log_abs2(c, t, n, u)
                val = math.exp(la / 2)
                m = t + (c - t) / n
                var = c * (1 - c) + (n - 1) * t * (1 - t) + n * m * (1 - m)
                err_term = n * (la + (v * v / n) * var) / v ** 4
                scaled.append(n * (val - limit))
                check(abs(err_term) < 0.2, f"the error term is not O(v^4/n): {err_term}")
                if n in (10 ** 2, 10 ** 4, 10 ** 6):
                    print(f"  {c:5.2f} {t:5.2f} {v:4.1f} {n:8d}   {val:.10f}    {limit:.10f}   {scaled[-1]:+9.4f}   {err_term:+.5f}")
            check(abs(scaled[-1] - scaled[-2]) < 0.02 * max(1.0, abs(scaled[-1])), f"n * difference does not settle: {scaled}")
            check(abs(math.exp(log_abs2(c, t, 10 ** 6, v / 1000) / 2) - limit) < 1e-5, "no convergence")
    # the product formula against the definition of f, for small n
    worst = 0.0
    for c, t in [(1.0, 0.3), (0.9, 0.4), (0.75, 0.5)]:
        for n in (2, 5, 40, 150):
            for v in (0.5, 1.0, 2.0, 3.0):
                u = v / math.sqrt(n)
                worst = max(worst, abs(abs_f_direct(c, t, n, u) - math.exp(log_abs2(c, t, n, u) / 2)))
    check(worst < 1e-12, f"product formula against the definition: {worst}")
    print(f"the sum over the 2n trials against |E exp(iu(X-Y))| from the two laws, n in 2, 5, 40, 150: largest error {worst:.1e}  [float]")


def binom_pmf(n, p):
    if p <= 0:
        return [1.0] + [0.0] * n
    if p >= 1:
        return [0.0] * n + [1.0]
    # ratio recurrence P(k+1)/P(k) = (n-k)p / ((k+1)(1-p)) outward from the mode, then normalised to sum 1.
    # (lgamma loses about 1e-10 relative accuracy at n = 10^5, which is too much for g of size 1e-9.)
    mode = min(n, int((n + 1) * p))
    out = [0.0] * (n + 1)
    out[mode] = 1.0
    ratio = p / (1 - p)
    for k in range(mode, n):
        out[k + 1] = out[k] * (n - k) * ratio / (k + 1)
    for k in range(mode, 0, -1):
        out[k - 1] = out[k] * k / ((n - k + 1) * ratio)
    total = math.fsum(out)
    return [x / total for x in out]


def formula_14():
    """(14): n^(3/2) g -> -(L/(3 pi)) * int_0^inf x^2 exp(-t(1-t)x^2) dx = -L / (12 sqrt(pi) (t(1-t))^(3/2))  [float]."""
    print("(14): n^(3/2) g for the rates c, t, ..., t against the limit  [float]")
    for c, t in [(1.0, 0.3), (0.9, 0.4), (1.0, 0.26), (0.8, 0.45)]:
        big_l = (c - t) ** 2 * (2 * c + 4 * t - 3)
        check(big_l > 0, "L > 0")
        limit = -big_l / (12 * math.sqrt(math.pi) * (t * (1 - t)) ** 1.5)
        row = []
        for n in (10 ** 3, 10 ** 4, 10 ** 5):
            base = binom_pmf(n - 1, t)
            px = [0.0] * (n + 1)
            for k, x in enumerate(base):
                px[k] += x * (1 - c)
                px[k + 1] += x * c
            py = binom_pmf(n, t + (c - t) / n)
            # g = P(X > Y) - P(X < Y) = sum_x P(X = x) [P(Y < x) - P(Y > x)]
            below = [0.0]
            for y in py:
                below.append(below[-1] + y)  # below[x] = P(Y < x)
            above = [0.0] * (n + 2)
            for x in range(n, -1, -1):
                above[x] = above[x + 1] + (py[x + 1] if x + 1 <= n else 0.0)  # above[x] = P(Y > x)
            g = math.fsum(px[x] * (below[x] - above[x]) for x in range(n + 1))
            row.append(n ** 1.5 * g)
        check(abs(row[-1] - limit) < 0.03 * abs(limit) and row[-1] < 0, f"(14) for c = {c}, t = {t}: {row} against {limit}")
        print(f"  c = {c}, t = {t}: n^(3/2) g at n = 10^3, 10^4, 10^5: {row[0]:+.5f} {row[1]:+.5f} {row[2]:+.5f}; limit {limit:+.5f}")


def section_6(rng):
    # exact: the two examples of the caution
    rates = [Fraction(0), Fraction(1, 2), Fraction(1, 2), Fraction(1, 2)]
    before = min(rates) + max(rates)
    s = sorted(rates)
    mean = (s[0] + s[-1]) / 2
    after_rates = [mean] + s[1:-1] + [mean]
    after = min(after_rates) + max(after_rates)
    m = sum(rates) / 4
    check(before == Fraction(1, 2) and after == Fraction(3, 4), f"min + max: {before} -> {after}")
    check(max(rates) + m == max(after_rates) + sum(after_rates) / 4 == Fraction(7, 8), "max + m is not kept")
    print(f"rates 0, 1/2, 1/2, 1/2: min + max = {before} at the start and {after} after one step; max + m = 7/8 both times  [exact]")
    rates = [Fraction(1, 5)] * 6 + [Fraction(9, 10)]
    m = sum(rates) / 7
    check(max(rates) + 2 * m == Fraction(3, 2), "max + 2m != 3/2")
    g0 = g_of(rates)
    mean = (Fraction(1, 5) + Fraction(9, 10)) / 2
    g1 = g_of([mean] + [Fraction(1, 5)] * 5 + [mean])
    check(g1 > g0 >= 0, f"six 1/5 and one 9/10: g = {g0}, after one step {g1}")
    print(f"six rates 1/5 and one 9/10: max + 2m = 3/2, g = {float(g0):.6e} >= 0, after one averaging step g = {float(g1):.6e} (larger)  [exact]")

    # Kleiner's Delta_k, formulas (1.2), (1.3) of arXiv:2610.10664v1 as I read them from the PDF  [float]
    def delta(k):
        d = max(2, math.floor((9 + math.sqrt(8 * k + 33)) / 8))
        a, b = math.sqrt((k + 1) * (k + 2)), math.sqrt(d * (d - 1))
        return (d * a - k * b) / (a + b), d, a / (a + b)

    low = min(delta(k)[0] for k in range(0, 20001))
    check(low > 0.5, "Delta_k <= 1/2 for some k")
    gap = max(abs(delta(k)[0] - 0.5 - 1 / math.sqrt(2 * k)) * k for k in range(1, 20001))
    check(gap < 1, "Delta_k is not 1/2 + 1/sqrt(2k) + O(1/k)")
    print(f"Kleiner's Delta_k for k = 0..20000: least value {low:.5f} > 1/2; k * |Delta_k - 1/2 - 1/sqrt(2k)| <= {gap:.3f}  [float]")
    # 'greatest': the tie law Bin(k + d, q_k) has mean k + Delta_k; a slightly larger q gives a strict reversal with a
    # mean only slightly above k + Delta_k, so no number above Delta_k has the property
    for k in (0, 1, 2, 5, 30, 100):
        dl, d, q = delta(k)
        law = binom_pmf(k + d, q)
        check(abs(law[k] - law[k + 2]) < 1e-12 and abs((k + d) * q - k - dl) < 1e-9, f"tie law, k = {k}")
        q2 = q + 1e-6
        law = binom_pmf(k + d, q2)
        check(law[k + 2] > law[k] and (k + d) * q2 - k < dl + 1e-3, f"strict reversal just above, k = {k}")
    print("  the binomial law of Theorem 1.1 there ties, P(B = k) = P(B = k + 2), with mean k + Delta_k; q + 10^-6 gives a strict")
    print("  reversal with mean below k + Delta_k + 10^-3: so Delta_k is the GREATEST number with the printed property (k in 0,1,2,5,30,100)")
    # random sums: P(F = r+2) > P(F = r) implies E F > r + Delta_r
    seen = 0
    closest = 9.0
    for _ in range(60000):
        rates = [rng.random() ** rng.choice([0.3, 1, 3]) for _ in range(rng.randint(2, 12))]
        law = pmf(rates)
        for r in range(0, len(rates) - 1):
            if law[r + 2] > law[r] + 1e-13:
                seen += 1
                margin = sum(rates) - r - delta(r)[0]
                closest = min(closest, margin)
                check(margin > 0, f"a strict reversal with mean <= r + Delta_r: {rates}, r = {r}")
    print(f"  {seen} strict reversals in random sums of 2..12 trials: E F - r - Delta_r > 0 each time, least {closest:.4f}  [float]")
    # the consequence printed in bold: max t_i + m <= Delta_(n-2) gives g >= 0
    tested = 0
    least = 1.0
    while tested < 4000:
        n = rng.randint(2, 9)
        rates = [rng.random() * rng.choice([0.3, 0.6, 1.0]) for _ in range(n)]
        if max(rates) + sum(rates) / n <= delta(n - 2)[0]:
            tested += 1
            val = g_of(rates)
            least = min(least, val)
            check(val > -1e-12, f"max + m <= Delta_(n-2) but g = {val}: {rates}")
    print(f"  {tested} random lists with max t_i + m <= Delta_(n-2), n = 2..9: least g = {least:.2e} (>= 0 up to rounding)  [float]")


def main():
    rng = random.Random(20261231)
    one_trial_identity(rng)
    sum_of_variances()
    the_limit()
    formula_14()
    section_6(rng)
    print("FAIL" if FAILS else "OK")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
