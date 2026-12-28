"""The table in the proof of Lemma 9 of problems/stratified_sampling_precedence/PROOF.md, computed again by account D (reviewer).

Run from the repository root:  uv run python docs/review-d/stratified_sampling_precedence_fable_table.py
Nothing is imported from problems/.  Fractions only, and every rounding goes to the side that makes the check harder:
pi is enclosed between two fractions, arctan between partial sums of its alternating series.
Checked: the constants 2.6127 and 0.2703; M(1) < 0.5452; 0.4138 < M'(1) < 0.4139; the two forms of b(T); for each interval
[u, v] of the table, (tangent of M at v, rounded up) * b(u) is at most the printed bound, and the printed bound is below 4;
the intervals follow each other from 0 to 2.1; b(2.1) < 0; the first bullet of case I (the bound 0.913); the constants of
case II.  Two wrong tables are tried and must be noticed.
"""
from fractions import Fraction as F

fails = 0


def need(ok, what):
    global fails
    if not ok:
        fails += 1
        print("FAIL", what)


PI_LOW, PI_HIGH = F(314159265, 10**8), F(314159266, 10**8)


def arctan_bounds(x, terms=60):
    """Lower and upper bound of arctan x for a fraction 0 < x <= 1: the alternating series with falling terms."""
    total, low, high = F(0), None, None
    for k in range(terms):
        total += (-1) ** k * x ** (2 * k + 1) / (2 * k + 1)
        if k % 2:
            low = total
        else:
            high = total
    return low, high


# arctan 1 = pi/4, arctan(1/2) from the series
half_low, half_high = arctan_bounds(F(1, 2))
M1_HIGH = (PI_HIGH / 4 + 2 * half_high) / PI_LOW
M1_LOW = (PI_LOW / 4 + 2 * half_low) / PI_HIGH
need(M1_HIGH < F(5452, 10**4), "M(1) < 0.5452")
need(M1_LOW > F(5451, 10**4), "M(1) is not much below 0.5452")
# M'(T) = (1/(1 + T^2) + 1/(1 + T^2/4))/pi, so M'(1) = 1.3/pi
need(F(4138, 10**4) < F(13, 10) / PI_HIGH and F(13, 10) / PI_LOW < F(4139, 10**4), "0.4138 < M'(1) < 0.4139")
need(F(29) / (6 * F(185, 100)) < F(26127, 10**4) and 1 / (2 * F(185, 100)) < F(2703, 10**4), "2.6127 and 0.2703")


def b(t):
    y = t * t
    first = F(104508, 10**4) + F(2703, 10**4) * (4 + y) - 2 * y * (4 + y) / (1 + y)
    second = F(5532, 1000) - F(17297, 10**4) * y + 6 / (1 + y)
    need(first == second, f"the two forms of b at {t}")
    return second


def tangent_high(v):
    """An upper bound of M(1) + M'(1)(v - 1)."""
    slope = F(4139, 10**4) if v >= 1 else F(4138, 10**4)
    return F(5452, 10**4) + slope * (v - 1)


ENDS = [F(0), F(5, 10), F(6, 10), F(69, 100), F(76, 100), F(83, 100), F(9, 10), F(97, 100), F(105, 100), F(115, 100), F(13, 10), F(16, 10), F(21, 10)]
PRINTED = [F(x, 100) for x in (391, 376, 389, 392, 396, 398, 397, 396, 394, 391, 385, 280)]


def table_holds(ends, printed, limit=F(4)):
    ok = True
    for u, v, bound in zip(ends, ends[1:], printed):
        value = tangent_high(v) * b(u)
        ok = ok and b(u) > 0 and value <= bound < limit
    return ok


need(len(ENDS) == len(PRINTED) + 1 and all(x < y for x, y in zip(ENDS, ENDS[1:])), "the intervals follow each other")
need(table_holds(ENDS, PRINTED), "the table")
for u, v, bound in zip(ENDS, ENDS[1:], PRINTED):
    value = tangent_high(v) * b(u)
    print(f"[{float(u):.2f}, {float(v):.2f}]  tangent at v <= {float(tangent_high(v)):.5f}  b(u) = {float(b(u)):.5f}  product <= {float(value):.5f}  printed {float(bound):.2f}")
need(b(F(21, 10)) < 0, "b(2.1) < 0")
# b falls: b(y) = 5.532 - 1.7297 y + 6/(1 + y) has a negative derivative in y, and the tangent of M has a positive slope
# wrong tables that must be noticed: one interval too long, and one bound lowered by 0.01
need(not table_holds([F(0), F(6, 10)] + ENDS[3:], [F(391, 100)] + PRINTED[2:]), "a table with [0, 0.6] should fail")
wrong = list(PRINTED)
wrong[5] = F(397, 100)
need(not table_holds(ENDS, wrong), "3.97 for [0.83, 0.9] should fail")

# first bullet of case I: 1 >= M (2.883 - 1.7297 y), with M <= 2T/pi; T(2.883 - 1.7297 T^2) is largest at T^2 = 2.883/5.1891
need(F(26127, 10**4) + F(2703, 10**4) == F(2883, 1000), "2.6127 + 0.2703 = 2.883")
need(3 * F(17297, 10**4) == F(51891, 10**4), "3 * 1.7297 = 5.1891")
y0 = F(2883, 1000) / F(51891, 10**4)
# the largest value is (2/3) * 2.883 * sqrt(y0); its square is compared
largest_squared = (F(2, 3) * F(2883, 1000)) ** 2 * y0
need(largest_squared < F(14327, 10**4) ** 2, "the largest value is below 1.4327")
need(2 * F(14327, 10**4) / PI_LOW < F(913, 1000), "(2/pi) * 1.4327 < 0.913")

# case II, a^2 > 1/2:  K = (29 q/6 + 1/2)/1.85 with q = 1/(1 + a^2),  w = (2/pi)(arctan 2a + arctan a)
def K(q):
    return (F(29, 6) * q + F(1, 2)) / F(185, 100)


need(F(1, 4) + F(4, 7) > F(821, 1000), "H_0 > 0.821 for a^2 <= 3/4 (the value at a^2 = 3/4)")
need(K(F(2, 3)) < F(20121, 10**4), "K < 2.0121 for a^2 >= 1/2")
need(K(F(4, 7)) < F(17633, 10**4), "K < 1.7633 for a^2 >= 3/4")
need(K(F(1, 2)) < F(1577, 1000), "K < 1.577 for a^2 >= 1")
need(F(1, 1 + 4) + F(1, 2) >= F(7, 10), "H_0 >= 0.7 at a^2 = 1")
need(F(8 * 1, 2) / (1 + 2) == F(4, 3) and F(8 * 3, 4) / (1 + 3) == F(3, 2) and F(8) / 5 == F(16, 10), "2s >= 4/3, 3/2, 1.6")
# w < 1.1212 for a^2 <= 3/4 and w < 1.2049 for a^2 <= 1: arctan 2a + arctan a = pi - arctan(3a/(2a^2 - 1)) for 2a^2 > 1.
# a^2 = 3/4: the tangent of (pi - sum) is 3a/(2a^2 - 1) = 6a = 3 sqrt 3; a^2 = 1: it is 3.  arctan t = pi/2 - arctan(1/t).
def w_high(t_low):
    """Upper bound of (2/pi)(pi - arctan t) for t >= t_low > 1, with arctan t = pi/2 - arctan(1/t)."""
    inv_low, inv_high = arctan_bounds(1 / t_low)
    return 2 * (PI_HIGH / 2 + inv_high) / PI_LOW


need(F(5196, 1000) ** 2 < 27, "5.196 < 3 sqrt 3")
need(w_high(F(5196, 1000)) < F(11212, 10**4), "w < 1.1212 for a^2 <= 3/4")
need(w_high(F(3)) < F(12049, 10**4), "w < 1.2049 for a^2 <= 1")
need(F(11212, 10**4) * (F(20121, 10**4) - F(4, 3)) < F(7611, 10**4) < F(821, 1000), "w(K - 2s) < 0.7611 < 0.821")
need(F(12049, 10**4) * (F(17633, 10**4) - F(3, 2)) < F(32, 100) < F(7, 10), "w(K - 2s) < 0.32 < 0.7")
print("failures", fails)
raise SystemExit(1 if fails else 0)
