"""Reviewer's own check of problems/curve_to_ellipse_steps (account D, 2027-01-01). Imports nothing from problems/.

Run:  uv run --no-sync python curve_to_ellipse_steps_fable_own.py [path to result.json]

Part A uses whole numbers and fractions only (exact). Part B uses interval arithmetic for the number b* and floating-point or
multi-precision numbers elsewhere; those are marked "evidence". Each wrong variant must be noticed; the program exits 1 if a check
fails or a wrong variant passes. It prints the number of checks.
"""

from __future__ import annotations

import json
import random
import sys
from fractions import Fraction as Fr
from math import comb, floor, log10

import mpmath as mp
import numpy as np
from mpmath import iv

CHECKS = 0
NOTICED = 0
FAILED: list[str] = []


def ok(cond: bool, what: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILED.append(what)
        print("FAILED:", what)


def must_fail(cond_holds: bool, what: str) -> None:
    """A deliberately wrong statement: it is an error if it holds."""
    global NOTICED
    if cond_holds:
        FAILED.append("wrong variant passed: " + what)
        print("WRONG VARIANT PASSED:", what)
    else:
        NOTICED += 1


# ----------------------------------------------------------------------------------------------------------------------------------
# A1. The step from its definition, applied to the closed form of the curve with a_l = r^|l| (no Fourier coefficients used).
#     z(t) = sum r^|l| w^l = v1 + v2 - 1 with w = exp(2 pi i t), v1 = 1/(1 - r w), v2 = 1/(1 - r/w).
#     D = d/dt = 2 pi i theta, theta = w d/dw, so P_k = 1 + D^2/(2 pi k)^2 = 1 - theta^2/k^2.
#     theta v1^j = j (v1^(j+1) - v1^j)  (as theta(rw) = rw and rw = 1 - 1/v1), theta v2^j = -j (v2^(j+1) - v2^j).
#     So theta^2 acts in the same way on polynomials in v1 and in v2, and P_k 1 = 1.
# ----------------------------------------------------------------------------------------------------------------------------------
def theta(p: list[int]) -> list[int]:
    out = [0] * (len(p) + 1)
    for j, c in enumerate(p):
        out[j + 1] += j * c
        out[j] -= j * c
    return out


def steps_on_v(order: list[int], sign: int = -1, shift: int = 0) -> tuple[list[int], int]:
    """Numerator polynomial and denominator of (prod P_k) v. sign=+1 and shift!=0 are wrong variants."""
    p, den = [0, 1], 1
    for k in order:
        k = k + shift
        t2 = theta(theta(p))
        p = [k * k * (p[j] if j < len(p) else 0) + sign * t2[j] for j in range(len(t2))]
        den *= k * k
    return p, den


def value(p: list[int], den: int, v: Fr) -> Fr:
    acc = Fr(0)
    for c in reversed(p):
        acc = acc * v + c
    return acc / den


def curve_after(order: list[int], r: Fr, half: bool, **kw) -> Fr:
    """T_S z at t = 0 (half=False) or t = 1/2 (half=True), exactly."""
    p, den = steps_on_v(order, **kw)
    v = 1 / (1 + r) if half else 1 / (1 - r)
    return 2 * value(p, den, v) - 1


def fourier_side(order: list[int], r: Fr, half: bool) -> tuple[Fr, Fr]:
    """Partial sum of 1 + 2 sum_l (+-r)^l prod (1 - l^2/k^2) and a bound for the rest (terms fall by 1/2 from L0 on)."""
    top = max(order)
    x = -r if half else r
    total = Fr(1)
    l = 1
    while True:
        prod = Fr(1)
        for k in order:
            prod *= Fr(k * k - l * l, k * k)
        term = 2 * x**l * prod
        total += term
        if l > top:
            ratio = r
            for k in order:
                ratio *= Fr((l + 1) ** 2 - k * k, l * l - k * k)
            if ratio <= Fr(1, 2):  # the quotient falls with l for l > top
                return total, abs(term)
        l += 1


def part_a1(record: dict) -> None:
    r = Fr(1, 5)
    ok(curve_after([], r, False) == Fr(3, 2), "z(0) = 3/2 for r = 1/5")
    # small orders: the operator side against the Fourier side, at t = 0 and t = 1/2
    for order in ([2], [2, 3], [3, 2], [2, 3, 4, 5, 6], [6, 4, 2], list(range(2, 13)), [7, 11, 2, 5]):
        for half in (False, True):
            e = curve_after(order, r, half)
            s, rest = fourier_side(order, r, half)
            ok(abs(e - s) <= rest, f"operator and Fourier side agree, order {order}, half={half}")
            must_fail(abs(curve_after(order, r, half, sign=+1) - s) <= rest, "step 1 - D^2/(2 pi k)^2")
            must_fail(abs(curve_after(order, r, half, shift=1) - s) <= rest, "step with k + 1 for k")
    ok(curve_after([2, 3], r, False) == curve_after([3, 2], r, False), "the steps commute")

    # natural order, exact values at t = 0
    p, den = [0, 1], 1
    sizes = {}
    v0 = 1 / (1 - r)
    biggest = 0
    for m in range(2, 201):
        t2 = theta(theta(p))
        p = [m * m * (p[j] if j < len(p) else 0) - t2[j] for j in range(len(t2))]
        den *= m * m
        e = 2 * value(p, den, v0) - 1
        sizes[m] = e
        if m in (12, 40, 193):
            s, rest = fourier_side(list(range(2, m + 1)), r, False)
            ok(abs(e - s) <= rest, f"natural order, m = {m}: operator and Fourier side agree")
    ok(abs(sizes[193]) > 10**10, "|T_193 z(0)| > 10^10 for a_l = 5^-|l|")
    # lower bound by one Fourier term, all terms with l > m having one sign at t = 0
    c = Fr(1)
    for k in range(2, 194):
        c *= Fr(273 * 273 - k * k, k * k)
    ok(abs(sizes[193]) >= 2 * c / 5**273 - 2, "|T_193 z(0)| >= 2 c(273,193) 5^-273 - 2")
    ok(all(abs(sizes[m + 20]) > 10 * abs(sizes[m]) for m in range(60, 181, 20)), "|T_m z(0)| grows, m = 60, 80, ..., 200")
    print("  exact |T_m z(0)|, a_l = 5^-|l|, natural order: "
          + ", ".join(f"m={m}: 10^{log10(abs(sizes[m])):.2f}" for m in (10, 50, 100, 150, 193, 200)))
    must_fail(all(abs(sizes[m]) < 2 for m in range(2, 201)), "the natural order stays bounded at t = 0")

    # the other side of the threshold 1/rho = 0.17157...: r = 1/6 < 1/rho < 1/5. Exact distance from the ellipse part at t = 0.
    r6 = Fr(1, 6)
    ok(le_a_b_sqrt2(Fr(5), 3, 2) and not le_a_b_sqrt2(Fr(6), 3, 2), "5 < rho < 6")
    p, den = [0, 1], 1
    v6 = 1 / (1 - r6)
    dist = {}
    for m in range(2, 201):
        t2 = theta(theta(p))
        p = [m * m * (p[j] if j < len(p) else 0) - t2[j] for j in range(len(t2))]
        den *= m * m
        if m % 50 == 0:
            dist[m] = abs(2 * value(p, den, v6) - 1 - (1 + 2 * r6 * Fr(m + 1, 2 * m)))
    ok(dist[50] > dist[100] > dist[150] > dist[200] and dist[200] < Fr(1, 10**6), "a_l = 6^-|l|: T_m z(0) nears the ellipse part")
    print("  exact |T_m z(0) - ellipse part|, a_l = 6^-|l|: " + ", ".join(f"m={m}: 10^{log10(dist[m]):.2f}" for m in sorted(dist)))

    # the recorded order: exact value at t = 0 and t = 1/2 against the ellipse part
    order = record["order"]
    half_prod = Fr(1)
    for k in order:
        half_prod *= Fr(k * k - 1, k * k)
    for half in (False, True):
        e = curve_after(order, r, half)
        ellipse_part = 1 + (-1 if half else 1) * 2 * r * half_prod
        ok(abs(e - ellipse_part) < Fr(1, 10**9), f"recorded order: T_S z = 1 +- (2/5) prod(1 - 1/k^2) up to 10^-9, half={half}")
    nat = curve_after(list(range(2, 157)), r, False)
    must_fail(abs(nat - (1 + 2 * r * Fr(157, 2 * 156))) < Fr(1, 10**9), "the natural order of 155 steps is as close")
    print(f"  after the 155 natural steps |T z(0) - ellipse part| = 10^{log10(abs(nat - (1 + 2 * r * Fr(157, 312)))):.2f}")


# ----------------------------------------------------------------------------------------------------------------------------------
# A2. (3), (4), (5), (6) of PROOF.md, exactly.
# ----------------------------------------------------------------------------------------------------------------------------------
SQRT2_HI = Fr(141421356238, 10**11)
SQRT2_LO = Fr(141421356237, 10**11)
PI_LO = Fr(314159265, 10**8)


def rho_power(l: int) -> tuple[int, int]:
    a, b = 1, 0
    for _ in range(l):
        a, b = 3 * a + 4 * b, 2 * a + 3 * b
    return a, b  # (3 + 2 sqrt 2)^l = a + b sqrt 2


def le_a_b_sqrt2(q: Fr, a: int, b: int) -> bool:
    d = q - a
    return d <= 0 or d * d <= 2 * b * b


def part_a2() -> None:
    ok(rho_power(2) == (17, 12), "rho^2 = 17 + 12 sqrt 2")
    worst6 = None
    violated_55 = False
    dropped = False
    for l in range(2, 161):
        a, b = rho_power(l)
        c = Fr(1)
        best = Fr(0)
        for m in range(1, l):
            if m >= 2:
                c *= Fr(l * l - m * m, m * m)  # definition: prod_{k=2}^m |1 - l^2/k^2|
            t = comb(l, m) * comb(l + m, m)
            ok(c == Fr(t * (l - m), l * (l * l - 1)), f"(3) l={l} m={m}")
            if c == Fr(t, l * (l * l - 1)) and l - m != 1:
                dropped = True
            ok(le_a_b_sqrt2(c * (l * l - 1), a, b), f"(4) l={l} m={m}")
            if c * (l * l - 1) > Fr(55, 10) ** l:
                violated_55 = True
            best = max(best, c)
        # (5): sum of t_m = P_l(3) by the three-term recurrence, and the lower bound
        if l >= 12:
            lo = Fr(a) + b * SQRT2_LO
            val = best * Fr(l) ** 5  # compare with l^(-9/2) rho^l through l^5 > l^(9/2)
            worst6 = min(worst6, val / lo) if worst6 is not None else val / lo
    must_fail(dropped, "(3) without the factor l - m")
    must_fail(not violated_55, "(4) with 5.5 for rho")
    p0, p1 = 1, 3
    for l in range(1, 301):
        total = sum(comb(l, m) * comb(l + m, m) for m in range(l + 1))
        ok(total == p1, f"sum t_m = P_{l}(3)")
        a2, b2 = rho_power(2 * l)
        ok(total * total * 16 * PI_LO * PI_LO * l >= 9 * (a2 + b2 * SQRT2_HI), f"(5) l={l}")
        if l == 2:
            must_fail(total == comb(2 * l, l) * 2**l, "sum t_m = binom(2l,l) 2^l")
        p0, p1 = p1, ((2 * l + 1) * 3 * p1 - l * p0) // (l + 1)
    ok(worst6 is not None and worst6 > Fr(1, 100), "(6): max_m c(l,m) >= 0.01 l^-5 rho^l for 12 <= l <= 160")
    print(f"  (6): min over 12 <= l <= 160 of max_m c(l,m) l^5 / rho^l = {float(worst6):.4f}")


# ----------------------------------------------------------------------------------------------------------------------------------
# A3. (16) by exhaustion: S inside S' inside {2..8}, elements added in decreasing order, every l from 2 to 26.
# ----------------------------------------------------------------------------------------------------------------------------------
def c_exact(l: int, s: tuple[int, ...] | list[int]) -> Fr:
    out = Fr(1)
    for k in s:
        out *= Fr(abs(k * k - l * l), k * k)
    return out


def part_a3() -> None:
    universe = list(range(2, 9))
    ls = list(range(2, 27))
    bad_decreasing = 0
    bad_increasing = 0
    pairs = 0
    table: dict[tuple[int, int], Fr] = {}

    def c_mask(l: int, mask: int) -> Fr:
        key = (l, mask)
        if key not in table:
            table[key] = c_exact(l, [k for i, k in enumerate(universe) if mask >> i & 1])
        return table[key]

    for big in range(1 << len(universe)):
        sub = big
        while True:
            small = sub
            extra = [i for i in range(len(universe)) if (big >> i & 1) and not (small >> i & 1)]
            pairs += 1
            for reverse, name in ((True, "dec"), (False, "inc")):
                cur = small
                for i in sorted(extra, reverse=reverse):
                    cur |= 1 << i
                    for l in ls:
                        if l in universe and cur >> (l - 2) & 1:
                            continue
                        in_small = l in universe and bool(small >> (l - 2) & 1)
                        in_big = l in universe and bool(big >> (l - 2) & 1)
                        c = c_mask(l, cur)
                        good = (not in_small and c <= c_mask(l, small)) or (not in_big and c <= c_mask(l, big))
                        if not good:
                            if name == "dec":
                                bad_decreasing += 1
                            else:
                                bad_increasing += 1
            if sub == 0:
                break
            sub = (sub - 1) & big
    ok(bad_decreasing == 0, f"(16) for all {pairs} pairs S in S' in {{2..8}}, l <= 26")
    must_fail(bad_increasing == 0, "(16) with the elements added in increasing order")
    print(f"  (16): {pairs} pairs of sets, 0 violations in decreasing order, {bad_increasing} in increasing order")


# ----------------------------------------------------------------------------------------------------------------------------------
# A4. The claim of verify.py, with my own code and my own argument for large l:
#     for l > M = max(order) and a prefix S' of the order S, c(l,S') 5^-l <= f(l) = l^(2n) 5^-l / prod k^2 (n = |S|), and
#     f(l+1)/f(l) = (1 + 1/l)^(2n)/5 < 1 as soon as (l+1)^(2n) < 5 l^(2n). So f falls from there on.
# ----------------------------------------------------------------------------------------------------------------------------------
def order_claim(order: list[int], marks: list[list[int]], q: int) -> bool:
    n = len(order)
    if len(set(order)) != n or min(order) < 2:
        return False
    den_all = 1
    for k in order:
        den_all *= k * k
    e_last = max(e for _, e in marks)
    big = max(order) + 1
    while not ((big + 1) ** (2 * n) < q * big ** (2 * n)):
        big += 1
    while not (big ** (2 * n) * 10**e_last <= den_all * q**big):
        big += 1
    # now every coefficient at l >= big is at most 10^-e_last after every prefix; check l < big one by one
    num = [1] * (big + 1)
    den = 1
    for step, k in enumerate(order, start=1):
        den *= k * k
        for l in range(2, big + 1):
            num[l] *= abs(l * l - k * k)
        es = [e for start, e in marks if start <= step]
        if es:
            bound = 10 ** max(es)
            for l in range(2, big + 1):
                if num[l] * bound > den * q**l:
                    return False
    return True


def natural_claim(l: int, m: int, e: int, q: int) -> bool:
    num, den = 1, q**l
    for k in range(2, m + 1):
        num *= l * l - k * k
        den *= k * k
    return 2 <= m < l and num > den * 10**e


def part_a4(record: dict) -> None:
    order, marks, q = record["order"], record["marks"], record["base"]
    ok(q == 5 and len(order) == 155 and marks == [[3, 2], [13, 5], [44, 8], [155, 11]] and record["natural"] == [273, 193, 10],
       "the record is the one that claims.toml describes")
    ok(order_claim(order, marks, q), "recorded order: all coefficients with |l| >= 2 within the marks, every l")
    ok(natural_claim(*record["natural"], q), "natural order: coefficient at 273 after steps 2..193 is > 10^10")
    must_fail(order_claim(order, [[3, 2], [13, 5], [44, 8], [155, 12]], q), "10^-12 at the end")
    must_fail(order_claim(order, [[2, 2]], q), "10^-2 from step 2 on")
    must_fail(order_claim(sorted(order), marks, q), "the same steps in increasing order")
    swapped = [3 if k == 2 else 2 if k == 3 else k for k in order]
    must_fail(order_claim(swapped, marks, q), "steps 2 and 3 exchanged")
    ok(Fr(1, 25) * c_exact(2, swapped[:3]) > Fr(1, 100), "with 2 and 3 exchanged the coefficient at 2 after three steps is > 10^-2")
    must_fail(order_claim(order[:43] + [273] + order[45:] + [8], marks, q), "step 8 moved to the end")
    must_fail(order_claim(order, marks, 4), "base 4")
    must_fail(natural_claim(273, 193, 11, q), "natural order: larger than 10^11")
    ok(order_claim([2], [[1, 2]], 5), "one step 2: coefficient at 3 is exactly 10^-2")
    must_fail(order_claim([2], [[1, 3]], 5), "one step 2 with 10^-3")


# ----------------------------------------------------------------------------------------------------------------------------------
# B1. Theorem 3: h = K - E, L = 4 E', the derivative (8), and an enclosure of b* by interval arithmetic (AGM).
# ----------------------------------------------------------------------------------------------------------------------------------
def k_and_e_interval(k):
    """Enclosures of the complete elliptic integrals K(k), E(k), modulus k, by the arithmetic-geometric mean."""
    a, g = iv.mpf(1), iv.sqrt(1 - k * k)
    total = k * k / 2
    c = None
    steps = 12
    for n in range(1, steps + 1):
        a, g, c = (a + g) / 2, iv.sqrt(a * g), (a - g) / 2
        total += iv.mpf(2) ** (n - 1) * c * c
    tail = iv.mpf([0, (iv.mpf(2) ** (steps + 1) * c * c).b + mp.mpf(10) ** (-45)])
    agm = iv.mpf([min(g.a, a.a), max(a.b, g.b)])
    big_k = iv.pi / (2 * agm)
    return big_k, big_k * (1 - total - tail)


def ratio_interval(b):
    k1, e1 = k_and_e_interval(b)
    _, e2 = k_and_e_interval(iv.sqrt(1 - b * b))
    return (k1 - e1) / (4 * e2)


def part_b1() -> None:
    iv.dps = 50
    mp.mp.dps = 30
    sigma0 = iv.log(1 + iv.sqrt(2)) / iv.pi
    lo, hi = ratio_interval(iv.mpf("0.96862")), ratio_interval(iv.mpf("0.96863"))
    ok(lo.b < sigma0.a and sigma0.b < hi.a, "interval arithmetic: F(0.96862) < sigma_0 < F(0.96863)")
    must_fail(ratio_interval(iv.mpf("0.9687")).b < sigma0.a, "b* > 0.9687")
    must_fail(ratio_interval(iv.mpf("0.9685")).a > sigma0.b, "b* < 0.9685")
    bstar = mp.findroot(lambda b: (mp.ellipk(b * b) - mp.ellipe(b * b)) / (4 * mp.ellipe(1 - b * b)) - mp.log(1 + mp.sqrt(2)) / mp.pi,
                        (mp.mpf("0.96"), mp.mpf("0.975")), solver="bisect")
    print(f"  b* = {mp.nstr(bstar, 12)} (evidence), inside (0.96862, 0.96863) (interval arithmetic)")
    ok(abs(mp.exp(2 * mp.pi * mp.log(1 + mp.sqrt(2)) / mp.pi) - (3 + 2 * mp.sqrt(2))) < mp.mpf(10) ** (-25), "exp(2 pi sigma_0) = rho")
    for b in (mp.mpf("0.1"), mp.mpf("0.5"), mp.mpf("0.9"), mp.mpf("0.96862"), mp.mpf("0.99")):
        bp = mp.sqrt(1 - b * b)
        y0 = mp.atanh(b)
        # definitions by quadrature
        h = mp.quad(lambda y: mp.sqrt(max(b * b * mp.cosh(y) ** 2 - mp.sinh(y) ** 2, 0)), mp.linspace(0, y0, 5))
        length = mp.quad(lambda p: mp.sqrt(mp.sin(p) ** 2 + b * b * mp.cos(p) ** 2), mp.linspace(0, 2 * mp.pi, 9))
        big_k = mp.quad(lambda x: 1 / mp.sqrt(1 - b * b * mp.sin(x) ** 2), [0, mp.pi / 2])
        big_e = mp.quad(lambda x: mp.sqrt(1 - b * b * mp.sin(x) ** 2), [0, mp.pi / 2])
        e_prime = mp.quad(lambda x: mp.sqrt(1 - bp * bp * mp.sin(x) ** 2), [0, mp.pi / 2])
        k_prime = mp.quad(lambda x: 1 / mp.sqrt(1 - bp * bp * mp.sin(x) ** 2), [0, mp.pi / 2])
        ok(abs(h - (big_k - big_e)) < mp.mpf(10) ** (-12), f"(7) h = K - E, b = {b}")
        must_fail(abs(h - (big_k - b * big_e)) < mp.mpf(10) ** (-6), "(7) with K - b E")
        ok(abs(length - 4 * e_prime) < mp.mpf(10) ** (-15), f"L = 4 E(b'), b = {b}")
        ki, ei = k_and_e_interval(iv.mpf(str(b)))
        ok(ki.a - mp.mpf(10) ** (-15) < big_k < ki.b + mp.mpf(10) ** (-15)
           and ei.a - mp.mpf(10) ** (-15) < big_e < ei.b + mp.mpf(10) ** (-15), f"AGM enclosures contain the integrals, b = {b}")
        ok(abs(big_e * k_prime + e_prime * big_k - big_k * k_prime - mp.pi / 2) < mp.mpf(10) ** (-15), f"Legendre's relation, b = {b}")
        f = lambda x: (mp.ellipk(x * x) - mp.ellipe(x * x)) / (4 * mp.ellipe(1 - x * x))
        d = mp.diff(f, b)
        ok(abs(d - mp.pi * b / (8 * bp * bp * e_prime**2)) < mp.mpf(10) ** (-10) * abs(d), f"(8), b = {b}")
        must_fail(abs(d - mp.pi * b / (4 * bp * bp * e_prime**2)) < mp.mpf(10) ** (-3) * abs(d), "(8) with 4 for 8")
        # z'(phi) at phi = -iy and the boundary value of sqrt(w) beyond the branch point
        y = y0 * mp.mpf("0.7")
        zp = -mp.sin(-1j * y) + 1j * b * mp.cos(-1j * y)
        ok(abs(zp - 1j * (mp.sinh(y) + b * mp.cosh(y))) < mp.mpf(10) ** (-20), f"z'(-iy), b = {b}")
        y = y0 * mp.mpf("1.4")
        phi = mp.mpc(mp.mpf(10) ** (-12), y)
        w = mp.sin(phi) ** 2 + b * b * mp.cos(phi) ** 2
        ok(abs(mp.sqrt(w) - 1j * mp.sqrt(abs(b * b * mp.cosh(y) ** 2 - mp.sinh(y) ** 2))) < mp.mpf(10) ** (-8), f"sqrt(w) at 0+ + iy, b = {b}")


# ----------------------------------------------------------------------------------------------------------------------------------
# B2. Theorem 3, evidence from the definitions: Fourier coefficients of an ellipse in its arc length (double precision).
# ----------------------------------------------------------------------------------------------------------------------------------
def ellipse_coefficients(b, lmax: int, n: int) -> tuple[list, mp.mpf]:
    """a_l = (1/L) int_0^L Z(s) exp(-2 pi i l s/L) ds for the ellipse cos phi + i b sin phi in its arc length s, by the trapezoid
    rule in phi (n a multiple of 4). s(phi) = int_0^phi sqrt(sin^2 + b^2 cos^2) = b E(phi | -(1 - b^2)/b^2)."""
    b = mp.mpf(b)
    length = mp.quad(lambda p: mp.sqrt(mp.sin(p) ** 2 + b * b * mp.cos(p) ** 2), mp.linspace(0, mp.pi / 2, 5)) * 4
    quarter = [b * mp.ellipe(2 * mp.pi * j / n, -(1 - b * b) / (b * b)) for j in range(n // 4 + 1)]
    s = [mp.mpf(0)] * n
    for j in range(n):
        jj = j % (n // 2)
        base = quarter[jj] if jj <= n // 4 else length / 2 - quarter[n // 2 - jj]
        s[j] = base + (length / 2 if j >= n // 2 else 0)
    rot = [mp.expjpi(-2 * x / length) for x in s]
    weight = []
    for j in range(n):
        phi = 2 * mp.pi * j / n
        weight.append(mp.mpc(mp.cos(phi), b * mp.sin(phi)) * mp.sqrt(mp.sin(phi) ** 2 + b * b * mp.cos(phi) ** 2) * (2 * mp.pi / n) / length)
    out = []
    power = [mp.mpc(1)] * n
    for _ in range(lmax + 1):
        out.append(mp.fsum(w * p for w, p in zip(weight, power)))
        power = [p * r for p, r in zip(power, rot)]
    return out, length


def log10_c(l: int, m: int) -> float:
    k = np.arange(2, m + 1, dtype=float)
    return float(np.sum(np.log10(np.abs(1 - l * l / (k * k)))))


def part_b2() -> None:
    sigma0 = mp.log(1 + mp.sqrt(2)) / mp.pi
    for b, lmax, n, dps, ms, diverges in (("0.5", 161, 800, 50, (10, 30, 90), True), ("0.9", 101, 400, 90, (10, 30, 60), True),
                                          ("0.95", 171, 400, 160, (35, 70, 105), True), ("0.985", 61, 240, 100, (5, 15, 40), False)):
        mp.mp.dps = dps
        a, length = ellipse_coefficients(b, lmax, n)
        bb = mp.mpf(b)
        h = mp.ellipk(bb * bb) - mp.ellipe(bb * bb)
        ok(abs(length - 4 * mp.ellipe(1 - bb * bb)) < mp.mpf(10) ** (-30), f"length, b = {b}")
        ok(abs(a[0]) < mp.mpf(10) ** (-30) and max(abs(a[l]) for l in range(0, lmax + 1, 2)) < mp.mpf(10) ** (-dps + 15),
           f"even coefficients vanish, b = {b}")
        # a second, independent value of one coefficient by adaptive quadrature in phi
        l = 7
        direct = mp.quad(lambda p: mp.mpc(mp.cos(p), bb * mp.sin(p)) * mp.expjpi(-2 * l * bb * mp.ellipe(p, -(1 - bb * bb) / (bb * bb)) / length)
                         * mp.sqrt(mp.sin(p) ** 2 + bb * bb * mp.cos(p) ** 2), mp.linspace(0, 2 * mp.pi, 17)) / length
        ok(abs(direct - a[l]) < mp.mpf(10) ** (-20), f"a_7 by two quadratures, b = {b}")
        l1, l2 = lmax - 40, lmax
        # measured rate of decay, with the factor l^(-5/3) of a singularity of the kind (s - s_0)^(2/3), against 2 pi h/L
        rate = -(mp.log(abs(a[l2]) / abs(a[l1])) + mp.mpf(5) / 3 * mp.log(mp.mpf(l2) / l1)) / (l2 - l1)
        ok(abs(rate - 2 * mp.pi * h / length) < mp.mpf("0.002"), f"decay rate of a_l is 2 pi h/L, b = {b}")
        must_fail(abs(rate - mp.pi * h / length) < mp.mpf("0.002"), "decay rate pi h/L")
        ok((h / length < sigma0) == diverges, f"side of the threshold, b = {b}")
        sup = [max(float(mp.log10(abs(a[l]))) + log10_c(l, m) for l in range(m + 1 + (m % 2), lmax + 1, 2)) for m in ms]
        if diverges:
            ok(sup[0] < sup[1] < sup[2], f"largest coefficient of T_m z grows, b = {b}")
        else:
            ok(sup[0] > sup[1] > sup[2], f"largest coefficient of T_m z falls, b = {b}")
        print(f"  ellipse b = {b}: h/L = {mp.nstr(h / length, 6)} (sigma_0 = {mp.nstr(sigma0, 6)}), rate {mp.nstr(rate, 6)} vs 2 pi h/L = "
              f"{mp.nstr(2 * mp.pi * h / length, 6)}; log10 of the largest coefficient with odd l > m after m = {ms}: {[round(x, 2) for x in sup]}")


# ----------------------------------------------------------------------------------------------------------------------------------
# B3-B5. Section 4: (11), (12), (13), (14).
# ----------------------------------------------------------------------------------------------------------------------------------
def big_g(x):
    x = mp.mpf(x)
    if x == 0:
        return mp.mpf(0)
    last = 0 if x == 1 else (1 - x) * mp.log(abs(1 - x))
    return (1 + x) * mp.log(1 + x) - last - 2 * x * mp.log(x)


def part_b3() -> None:
    mp.mp.dps = 25
    for x in ("0.05", "0.3", "0.9", "1", "1.1", "2.5", "17"):
        x = mp.mpf(x)
        pts = [0, x] if x <= 1 else [0, 1, x]
        direct = mp.quad(lambda s: mp.log(abs(1 / s**2 - 1)), pts)
        ok(abs(direct - big_g(x)) < mp.mpf(10) ** (-12), f"(11) at x = {x}")
        if x <= 1:
            series = 2 * x * (1 + mp.log(1 / x)) - mp.nsum(lambda j: x ** (2 * j + 1) / (j * (2 * j + 1)), [1, mp.inf])
        else:
            series = mp.nsum(lambda j: x ** (1 - 2 * j) / (j * (2 * j - 1)), [1, mp.inf])
        ok(abs(series - big_g(x)) < mp.mpf(10) ** (-12), f"series for G at x = {x}")
    bad = False
    for i in range(1, 4000):
        x = mp.mpf(i) / 400
        gx = big_g(x)
        ok(gx >= 0 and (gx <= 2 * x * (1 + mp.log(1 / x)) if x <= 1 else gx <= 2 / x), f"(12) at x = {x}")
        if x >= 1 and gx > 1 / x:
            bad = True
    must_fail(not bad, "(12) with G <= 1/x")


def i_direct(l: int, f, breaks: list) -> mp.mpf:
    """I(l) = int_1^infinity F(t) log|l^2/t^2 - 1| dt from the definition, in the variable x = log t."""
    pts = sorted(set([mp.mpf(0)] + [mp.log(x) for x in breaks] + [mp.log(l)]))
    fine: list = []
    for p, q in zip(pts, pts[1:]):
        n = max(1, int(mp.ceil(q - p)))
        fine += [p + (q - p) * i / n for i in range(n)]
    fine.append(pts[-1])
    return mp.quad(lambda x: f(mp.exp(x)) * mp.log(abs(l * l * mp.exp(-2 * x) - 1)) * mp.exp(x), fine)


def part_b4() -> None:
    """(13) for omega(t) = c t: phi = c e^x, (1/16) e^-x dphi' = (c/16) dx, nu = this on (log B, log B + 16/c]."""
    mp.mp.dps = 20
    worst = mp.mpf(0)
    for c, base in ((1, 2), (4, 2), (4, 7), (16, 3)):
        end = base * mp.exp(mp.mpf(16) / c)
        f = lambda t, c=c, base=base, end=end: mp.mpf(1) if t <= base else (1 - mp.mpf(c) / 16 * mp.log(t / base) if t < end else mp.mpf(0))
        ls = sorted({2, 3, base, base + 1, 2 * base, int(end**0.25) + 2, int(end**0.5) + 1, int(end**0.75), int(end), int(2 * end),
                     int(30 * end)})
        for l in ls:
            val = i_direct(l, f, [base, end])
            # the same by the formula behind (13): int l (G(e^x/l) - G(1/l)) dnu(x)
            lo, hi = mp.log(base), mp.log(end)
            pts = sorted({lo, hi, min(max(mp.log(l), lo), hi)})
            other = mp.quad(lambda x: mp.mpf(c) / 16 * l * (big_g(mp.exp(x) / l) - big_g(mp.mpf(1) / l)), pts)
            ok(abs(val - other) < mp.mpf(10) ** (-8) * (1 + abs(val)), f"Fubini form of I(l), omega = {c} t, B = {base}, l = {l}")
            ok(val <= mp.mpf(c) * l / 2, f"(13) omega = {c} t, B = {base}, l = {l}")
            worst = max(worst, val / (c * l))
    print(f"  (13): largest I(l)/omega(l) found = {mp.nstr(worst, 6)} (bound 1/2; pi^2/32 = {mp.nstr(mp.pi**2 / 32, 6)})")
    # wrong variant: nu <= (1/4) e^-x dphi'
    c, base = 1, 2
    end = base * mp.exp(mp.mpf(4) / c)
    f = lambda t: mp.mpf(1) if t <= base else (1 - mp.mpf(c) / 4 * mp.log(t / base) if t < end else mp.mpf(0))
    must_fail(all(i_direct(l, f, [base, end]) <= mp.mpf(c) * l / 2 for l in (8, 12, 15, 20, 30)), "(13) with 1/4 for 1/16")
    # omega(t) = t/(2 + log t), through the formula: (2 + X) * int G(e^(x-X)) dnu(x) <= 1/2, u = 2 + x
    dens = lambda u: (u * u - 2 * u + 2) / (16 * u**3)
    mass = lambda u: (mp.log(u) + 2 / u - 1 / u**2) / 16
    u0 = 2 + mp.log(2)
    u1 = mp.findroot(lambda u: mass(u) - mass(u0) - 1, u0 * mp.exp(16))
    worst = mp.mpf(0)
    for big_x in (1, 3, 10, 100, 10**4, 10**6, 3 * 10**7, float(u1) - 2, 2 * float(u1)):
        big_x = mp.mpf(big_x)
        lo, hi = u0 - 2, u1 - 2
        a, bb = max(lo, big_x - 60), min(hi, big_x + 60)
        val = mp.mpf(0)
        if a < bb:
            pts = sorted({a, bb, min(max(big_x, a), bb)} | {min(max(big_x + d, a), bb) for d in (-20, -5, -1, 1, 5, 20)})
            val = mp.quad(lambda x: big_g(mp.exp(x - big_x)) * dens(2 + x), pts)
        ok((2 + big_x) * val <= mp.mpf(1) / 2, f"(13) for t/(2 + log t) at log l = {big_x}")
        worst = max(worst, (2 + big_x) * val)
    print(f"  (13), omega = t/(2 + log t): largest I(l)/omega(l) found = {mp.nstr(worst, 6)}; support of nu ends at log t = {mp.nstr(u1 - 2, 8)}")


def set_from_density(pieces: list[tuple[Fr, Fr, Fr]]) -> list[int]:
    """S = {k >= 2: floor V(k) > floor V(k-1)}, V(t) = int_1^t F, F given by pieces (from, to, value). Exact."""
    top = int(max(q for _, q, _ in pieces)) + 2

    def v(t: int) -> Fr:
        return sum((val * (min(q, Fr(t)) - p) for p, q, val in pieces if p < t), Fr(0))

    return [k for k in range(2, top + 1) if floor(v(k)) > floor(v(k - 1))]


def part_b5() -> None:
    mp.mp.dps = 20
    rng = random.Random(20270101)
    cases: list[list[tuple[Fr, Fr, Fr]]] = []
    cases.append([(Fr(1), Fr(40), Fr(1))])
    cases.append([(Fr(1), Fr(90), Fr(1, 2))])
    cases.append([(Fr(1), Fr(5), Fr(1)), (Fr(5), Fr(300), Fr(1, 50))])
    cases.append([(Fr(1), Fr(3), Fr(1)), (Fr(3), Fr(70), Fr(999, 1000))])
    cases.append([(Fr(1), Fr(2), Fr(1))] + [(Fr(2 * j), Fr(2 * j + 1), Fr(1)) for j in range(1, 40)])
    cases.append([(Fr(1), Fr(2), Fr(1))] + [(Fr(j) + Fr(1, 2), Fr(j + 1), Fr(1)) for j in range(2, 80)])
    for _ in range(120):
        base = rng.randint(2, 9)
        cuts = sorted({Fr(rng.randint(base * 7, 700), 7) for _ in range(rng.randint(1, 9))})
        pieces = [(Fr(1), Fr(base), Fr(1))]
        prev = Fr(base)
        for cut in cuts:
            if cut > prev:
                pieces.append((prev, cut, Fr(rng.randint(0, 20), 20)))
                prev = cut
        cases.append(pieces)
    worst = -mp.inf
    without_power = True
    for pieces in cases:
        s = set_from_density(pieces)
        top = int(max(q for _, q, _ in pieces))
        if pieces[0][2] == 1 and pieces[0][1] >= 2:
            ok(s[: int(pieces[0][1]) - 1] == list(range(2, int(pieces[0][1]) + 1)), "S contains 2, ..., B")
        in_s = set(s)
        for l in list(range(2, 3 * top + 2)) + [10 * top + 1, 1000 * top + 3]:
            if l in in_s:
                continue
            num, den = 1, 1
            for k in s:
                num *= abs(l * l - k * k)
                den *= k * k
            logc = mp.log(mp.mpf(num)) - mp.log(mp.mpf(den))
            integral = sum(mp.mpf(val.numerator) / val.denominator * l
                           * (big_g(mp.mpf(q.numerator) / q.denominator / l) - big_g(mp.mpf(p.numerator) / p.denominator / l))
                           for p, q, val in pieces)
            ok(logc <= integral + 17 * mp.log(l) + 1 + mp.log(2), f"(14), l = {l}")
            worst = max(worst, (logc - integral) / mp.log(l))
            if logc > integral + 2:
                without_power = False
    must_fail(without_power, "(14) without the power of l")
    print(f"  (14): {len(cases)} densities; largest (log c(l,S) - I(l))/log l found = {mp.nstr(worst, 5)} (the proof allows 17 + 1.7/log l)")
    # the antiderivative used above against the definition, once
    pieces = cases[2]
    f = lambda t: mp.mpf(1) if t <= 5 else (mp.mpf(1) / 50 if t <= 300 else mp.mpf(0))
    for l in (7, 41, 299, 900):
        direct = i_direct(l, f, [5, 300])
        formula = sum(mp.mpf(val.numerator) / val.denominator * l * (big_g(mp.mpf(int(q)) / l) - big_g(mp.mpf(int(p)) / l)) for p, q, val in pieces)
        ok(abs(direct - formula) < mp.mpf(10) ** (-8) * (1 + abs(direct)), f"I(l) by quadrature and by the antiderivative, l = {l}")


# ----------------------------------------------------------------------------------------------------------------------------------
# B6. (b) => (c): the bound for ghat, omega(t) = sqrt t (evidence), and Corollary 5.
# ----------------------------------------------------------------------------------------------------------------------------------
def part_b6() -> None:
    e = float(np.e)
    eps = lambda t: 2 / np.sqrt(t)  # omega(t)/t + t^(-1/2) for omega = sqrt t
    n0 = 2
    # sum_{n >= n0} r_n <= r_{n0} + int_{n0}^infinity e eps(t)/t dt = 2e n0^(-3/2) + 4e n0^(-1/2)
    while not (2 * e * n0**-1.5 + 4 * e * n0**-0.5 < 0.25 and eps(n0) <= 1):
        n0 += 1
    n = np.arange(n0, 4_000_000, dtype=float)
    r = e * eps(n) / n
    ok(r.sum() + 4 * e * 4_000_000**-0.5 < 0.25, "sum of r_n < 1/4")
    fails = 0
    narrow = 0
    for y in [float(n0), 2.0 * n0, 1e5, 3e5, 1e6, 2e6, 3e6, 5e6, 1e7, 3e7, 1e8]:
        logs = np.log(np.maximum(np.abs(np.sinc(r * y / np.pi)), 1e-300)).sum()  # truncated product: an upper bound for |ghat|
        if logs > n0 - np.sqrt(y) - np.sqrt(y) + 1e-6:
            fails += 1
        if logs > -np.sqrt(y) - np.sqrt(y):
            narrow += 1
    ok(fails == 0, f"|ghat(y)| <= e^n0 exp(-omega(y) - sqrt y), omega = sqrt t, n0 = {n0}")
    must_fail(narrow == 0, "the bound for ghat without the factor e^n0")
    mp.mp.dps = 30
    for x in ("0", "0.7", "3", "12"):
        x = mp.mpf(x)
        u = 2 + x
        phi = lambda s: mp.exp(s) / (2 + s)
        ok(abs(mp.diff(phi, x) - mp.exp(x) * (u - 1) / u**2) < mp.mpf(10) ** (-15) * mp.exp(x), f"phi' at {x}")
        ok(abs(mp.diff(phi, x, 2) - mp.exp(x) * (u * u - 2 * u + 2) / u**3) < mp.mpf(10) ** (-12) * mp.exp(x), f"phi'' at {x}")
        ok(mp.diff(phi, x) <= phi(x), f"phi' <= phi at {x}")
    ok(mp.mpf(2) * mp.e**8 - 2 > 2000 * mp.log(10), "remark 2: exp(2 e^8 - 2) has more than 2000 digits")


def main(argv: list[str]) -> int:
    path = argv[0] if argv else "problems/curve_to_ellipse_steps/result.json"
    with open(path) as handle:
        record = json.load(handle)
    for name, part in (("A1 the step from its definition, exact", lambda: part_a1(record)), ("A2 (3)-(6), exact", part_a2),
                       ("A3 (16), exact", part_a3), ("A4 the recorded order, exact", lambda: part_a4(record)),
                       ("B1 Theorem 3, intervals and quadrature", part_b1), ("B2 ellipses in arc length, evidence", part_b2),
                       ("B3 (11), (12)", part_b3), ("B4 (13)", part_b4), ("B5 (14)", part_b5), ("B6 ghat, Corollary 5", part_b6)):
        before = CHECKS
        part()
        print(f"{name}: {CHECKS - before} checks")
    print(f"{CHECKS} checks, {NOTICED} wrong variants noticed, {len(FAILED)} failures")
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
