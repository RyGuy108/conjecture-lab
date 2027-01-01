#!/usr/bin/env python3
"""Reviewer's own recomputation of the numbers of PROOF.md, sections 10 to 12 (account D, model claude-fable-5-2).

Written from the formulas of PROOF.md.  Imports nothing from problems/.  Fractions, every bound rounded to the safe side on the
grid 10^-40.  Prints a count of checks; exits 1 if any check fails.

    uv run --no-sync python kwong_definite_solutions_fable_chain.py          # about 1 to 2 minutes
    uv run --no-sync python kwong_definite_solutions_fable_chain.py --all    # every order 15..99 in part K and L

Parts
  J  section 12: the recursion for all n >= 100 with eta = 21/25; the constants printed in the proof
  J2 section 12 for single n > 100, stage by stage with the true q_l, against the closed bounds "between the stages n + 6 and N + 6"
  K  sections 10 and 11: the recursion for single orders n with the radius R of chain.json
  L  R < r_n: a rational c <= cosh(pi / R) for which the matrix M_n(2c) has a negative leading principal minor (whole numbers)
  M  wrong variants that must fail
"""
from __future__ import annotations

import sys
import time
from fractions import Fraction as Fr
from math import comb, isqrt

ALL = "--all" in sys.argv
CHECKS = 0
FAILED: list[str] = []
T0 = time.time()
GRID = 10**40


def ok(cond: bool, label: str) -> bool:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILED.append(label)
        print("  FAIL:", label)
    return bool(cond)


def stamp(name: str) -> None:
    print(f"[{time.time() - T0:6.1f} s] {name}: {CHECKS} checks so far, {len(FAILED)} failed")


class Stop(Exception):
    """A condition of the proof does not hold for these numbers."""


def up(x) -> Fr:
    x = Fr(x)
    return Fr(-((-x.numerator * GRID) // x.denominator), GRID)


def dn(x) -> Fr:
    x = Fr(x)
    return Fr((x.numerator * GRID) // x.denominator, GRID)


def exp_up(x: Fr) -> Fr:
    """e^x <= the sum to k plus x^(k+1)/(k+1)! * 2, once k + 2 >= 2x (the rest is a geometric series with ratio <= 1/2)."""
    assert x >= 0
    term, total, k = Fr(1), Fr(1), 0
    while True:
        k += 1
        term = up(term * x / k)
        total += term
        if k + 1 >= 2 * x and term <= Fr(1, GRID):  # a term rounded up is never below one unit of the grid
            return up(total + 2 * term)


def sqrt_dn(x: Fr) -> Fr:
    assert x >= 0
    return Fr(isqrt((x.numerator * GRID * GRID) // x.denominator), GRID)


def small_root(y: Fr) -> Fr:
    """An upper bound of the smaller root of e(1 - e) = y."""
    if not 0 <= 4 * y < 1:
        raise Stop("e(1 - e) = y has no root")
    return up((1 - sqrt_dn(1 - 4 * y)) / 2)


PI_UP, PI_DN = Fr(3141592653589793239, 10**18), Fr(3141592653589793238, 10**18)
INV_E_UP = Fr(10**9, 2718281828)  # e > 2.718281828


def b_factor(beta: Fr, gamma: Fr) -> Fr:
    """sup of beta (1 - y) e^(gamma y) over 0 <= y <= 1."""
    return beta if gamma <= 1 else up(beta * exp_up(gamma - 1) / gamma)


# ----------------------------------------------------------------------------- part J: section 12
def start_numbers(n: int, eta: Fr) -> dict[str, Fr]:
    """The numbers at the stage M = n + 6 for r = eta n (PROOF.md, "Start at M = n + 6")."""
    m, r = n + 6, eta * n
    half = Fr(2, 2 * m + 1)
    c = up((Fr(m) / r) ** 2 * (1 + Fr(1, 2 * m)))
    e_star = small_root(up(c / (m * m)))
    c1 = up(c / (1 - e_star))
    kappa = up(4 * c1 / (1 - 2 * e_star))
    a_half = up(PI_UP / (2 * r))
    big = up((1 + a_half) * (m + 1))
    for _ in range(3):
        big = up(1 + kappa * big * half)
    dev = up(kappa * big * half)
    return {
        "lam": 1 - dev, "Lam": 1 + dev,
        "beta": exp_up(up(c1 / (1 - e_star) * half)),
        "gamma": up((big * (2 * n + 6) / (r * (1 - 2 * e_star))) ** 2 * half),
        "bm": dn(1 - c1 * half), "bp": exp_up(up(c1 / (1 - e_star) * half)),
    }


def step_12(num: dict[str, Fr], q: Fr, s: Fr) -> dict[str, Fr]:
    """One step l -> l - 1 with (12.2) and (12.3); q >= ((n + l)/(l r))^2 and s >= q^(1/2)/rho."""
    if num["lam"] < 0:
        raise Stop("lambda < 0 before a step")
    eps = small_root(up(b_factor(num["beta"], num["gamma"]) * q / 4))
    if 2 * eps >= 1:
        raise Stop("eps >= 1/2")
    lam_big = up(num["Lam"] / (1 - 2 * eps))
    out = {"lam": dn(num["lam"] * (1 - eps) - eps * lam_big), "Lam": lam_big, "beta": up(num["beta"] / (1 - eps)), "gamma": up(num["gamma"] + lam_big**2 * q)}
    e0 = small_root(up(num["bp"] * q / 4))
    g = up(num["bp"] * q / (4 * (1 - e0) ** 2))
    if g >= 1:
        raise Stop("g >= 1")
    gap = num["bp"] - num["bm"]
    d_plus = up((num["bm"] * s + gap * q / 4) / ((1 - e0) * (1 - g)))
    d_minus = up((gap * q / 4) / ((1 - e0) * (1 - g)))
    out["bm"] = dn(num["bm"] * (1 - d_plus / (1 - e0)))
    out["bp"] = up(num["bp"] * (1 + d_minus / (1 - e0)))
    return out


def closed_bounds(first: int, eta: Fr) -> tuple[dict[str, Fr], dict[str, Fr]]:
    """The numbers at the stage N + 6 that hold for every n >= N (PROOF.md, "From the stage n + 6 to the stage N + 6")."""
    num = start_numbers(first, eta)
    big_q = up((Fr(2, 2 * first + 13) + (2 * INV_E_UP + Fr(1, 4)) / first) / eta**2)
    big_q1 = up((Fr(2, 2 * first + 13) + INV_E_UP / first) / (eta**2 * first))
    q0 = up(((Fr(1, first + 7) + Fr(1, first)) / eta) ** 2)
    e1 = small_root(up(Fr(6, 5) * q0 / 4))
    big_e = up(Fr(6, 5) * big_q / 4 / (1 - e1))
    lam_big = up(num["Lam"] * exp_up(up(2 * big_e / (1 - 2 * e1))))
    g1 = up(Fr(6, 5) * q0 / (4 * (1 - e1) ** 2))
    z = up(1 / ((1 - e1) ** 2 * (1 - g1)))
    bp = up(num["bp"] * exp_up(up(z * big_q / 40)))
    out = {
        "lam": dn(num["lam"] - big_e * (num["lam"] + lam_big / (1 - 2 * e1))), "Lam": lam_big,
        "beta": up(num["beta"] * exp_up(up(big_e / (1 - e1)))), "gamma": up(num["gamma"] + lam_big**2 * big_q / (1 - 2 * e1) ** 2),
        "bp": bp, "bm": dn(num["bm"] - z * (bp * big_q1 + big_q / 40)),
    }
    if not (out["beta"] <= Fr(6, 5) and out["gamma"] <= 1 and out["bp"] <= Fr(6, 5) and out["bp"] - out["bm"] <= Fr(1, 10) and out["lam"] > 0):
        raise Stop("the conditions used above the stage N + 6 do not hold")
    return num, out


def uniform(first: int, eta: Fr, show: bool = False) -> dict[str, Fr]:
    start, num = closed_bounds(first, eta)
    if show:
        print("  at the stage M = N + 6, n = N:      " + "  ".join(f"{k} = {float(v):.6f}" for k, v in start.items()))
        print("  at the stage N + 6, every n >= N:   " + "  ".join(f"{k} = {float(v):.6f}" for k, v in num.items()))
    for l in range(first + 6, 1, -1):
        root = (Fr(1, l) + Fr(1, first)) / eta
        num = step_12(num, up(root * root), up(root / (eta * l * first)))
    if show:
        print("  at the stage 1:                     " + "  ".join(f"{k} = {float(v):.6f}" for k, v in num.items()))
    if num["lam"] <= 0:
        raise Stop("lambda <= 0 at the stage 1")
    # (12.4): beta- (n - 7)^2 cos^2(pi/10) > eta^2 n^2, cos^2(pi/10) = (5 + 5^(1/2))/8, 5^(1/2) > 2.2360679
    assert Fr(22360679, 10**7) ** 2 < 5
    num["eig2"] = dn(num["bm"] * Fr(first - 7, first) ** 2 * (5 + Fr(22360679, 10**7)) / 8)
    if num["eig2"] <= eta * eta:
        raise Stop("the largest eigenvalue of J is not shown to be above eta n")
    return num


def part_j() -> None:
    eta = Fr(21, 25)
    num = uniform(100, eta, show=True)
    ok(num["lam"] > Fr(14, 100), "J: lambda > 0.14 at the stage 1")
    ok(num["bm"] > Fr(959, 1000), "J: beta- > 0.959 at the stage 1")
    ok(num["bp"] < Fr(1031, 1000), "J: beta+ < 1.031 at the stage 1")
    ok(num["eig2"] > Fr(866, 1000) ** 2, "J: the largest eigenvalue of J is above 0.866 n")
    print(f"  (beta-)^(1/2) (1 - 7/N) cos(pi/10) >= {float(num['eig2']) ** 0.5:.5f}  >  eta = {float(eta):.2f}")
    # the two elementary sums used for Q and Q'
    ok(2 * INV_E_UP + Fr(1, 4) < Fr(986, 1000) and INV_E_UP < Fr(368, 1000), "J: 2/e + 1/4 < 0.986 and 1/e < 0.368")
    stamp("J (section 12, all n >= 100)")


def part_j2() -> None:
    """For single n > N: the start numbers, then the true steps from n + 6 to N + 6, against the closed bounds; then down to 1."""
    eta, first = Fr(21, 25), 100
    start_first, closed = closed_bounds(first, eta)
    for n in (101, 103, 137, 200, 272, 500, 1000, 3000):
        num = start_numbers(n, eta)
        ok(num["lam"] >= start_first["lam"] and all(num[k] <= start_first[k] for k in ("Lam", "beta", "gamma", "bp")) and num["bm"] >= start_first["bm"],
           f"J2: n = {n}: the start numbers are not worse than those for n = N")
        # sums of q_l and of q_l^(1/2)/rho over N + 7 <= l <= n + 6 against Q and Q'
        sum_q = sum(((Fr(1, l) + Fr(1, n)) / eta) ** 2 for l in range(first + 7, n + 7))
        sum_s = sum((Fr(1, l) + Fr(1, n)) / eta / (eta * l * n) for l in range(first + 7, n + 7))
        big_q = (Fr(2, 2 * first + 13) + (2 * INV_E_UP + Fr(1, 4)) / first) / eta**2
        big_q1 = (Fr(2, 2 * first + 13) + INV_E_UP / first) / (eta**2 * first)
        ok(sum_q <= big_q and sum_s <= big_q1, f"J2: n = {n}: the sums of q_l and q_l^(1/2)/rho are below Q and Q'")
        for l in range(n + 6, first + 6, -1):
            root = (Fr(1, l) + Fr(1, n)) / eta
            num = step_12(num, up(root * root), up(root / (eta * l * n)))
        ok(num["lam"] >= closed["lam"] and all(num[k] <= closed[k] for k in ("Lam", "beta", "gamma", "bp")) and num["bm"] >= closed["bm"],
           f"J2: n = {n}: the numbers at the stage N + 6, step by step, are inside the closed bounds")
        for l in range(first + 6, 1, -1):
            root = (Fr(1, l) + Fr(1, n)) / eta
            num = step_12(num, up(root * root), up(root / (eta * l * n)))
        ok(num["lam"] > Fr(14, 100) and num["bm"] > Fr(959, 1000) and num["bp"] < Fr(1031, 1000), f"J2: n = {n}: the stage 1 with the true q_l")
    stamp("J2 (section 12, single n, step by step)")


# ----------------------------------------------------------------------------- part K: sections 10 and 11 for one order
RADII = {15: 120333, 16: 129403, 17: 138505, 18: 147639, 19: 156800, 20: 165987, 21: 175198, 22: 184431, 23: 193686, 24: 202960,
         25: 212252, 26: 221561, 27: 230887, 28: 240228, 29: 249584, 30: 258953, 31: 268335, 32: 277730, 33: 287137, 34: 296555,
         35: 305983, 36: 315422, 37: 324871, 38: 334329, 39: 343796, 40: 353272, 41: 344483, 42: 353955, 43: 363435, 44: 372923,
         45: 382419, 46: 391922, 47: 401432, 48: 410949, 49: 420473, 50: 430003, 51: 439539, 52: 449082, 53: 458630, 54: 468184,
         55: 477743, 56: 487308, 57: 496878, 58: 506453, 59: 516033, 60: 525617, 61: 535206, 62: 544800, 63: 554397, 64: 564000,
         65: 573606, 66: 583216, 67: 592830, 68: 602448, 69: 612070, 70: 621695, 71: 631324, 72: 640956, 73: 650592, 74: 660231,
         75: 669873, 76: 679519, 77: 689167, 78: 698819, 79: 708474, 80: 718131, 81: 727791, 82: 737454, 83: 747120, 84: 756789,
         85: 766460, 86: 776133, 87: 785810, 88: 795488, 89: 805169, 90: 814853, 91: 824539, 92: 834227, 93: 843917, 94: 853610,
         95: 863304, 96: 873001, 97: 882700, 98: 892401, 99: 902104}  # chain.json, in units of 10^-4


def single_order(n: int, radius: Fr, extra: int = 10, rounds: int = 8, keep: dict | None = None) -> Fr:
    """Sections 10 and 11 for r >= radius, start at M = n + extra. Returns the least lambda_k, k <= n, at the stage 1.
    keep, if given, receives the bounds at each stage: keep[l] = (lam, Lam, beta, gamma) as lists over k."""
    m = n + extra
    if m < n + rounds - 1:
        raise Stop("M is too small for this number of rounds")
    a_half = up(PI_UP / (2 * radius))
    # section 10
    eps = [Fr(0)]
    for k in range(1, 2 * m + 1):
        eps.append(up(Fr(k * (k + 1), 4 * m * m) / radius**2 / (1 - eps[-1])))
        if 2 * eps[-1] >= 1:
            raise Stop("eps >= 1/2 in section 10")
    tail = Fr(2 * m * m, 2 * m + 1)
    a = [up((1 + a_half) * Fr(k + 2, 2)) for k in range(2 * m + 1)]  # Lemma 3, for k <= 2M
    valid = 2 * m
    dev: list[Fr] = []
    for _ in range(rounds):
        t = [a[0]]
        for k in range(1, valid + 1):
            t.append(up((a[k] * (k + 1) + eps[k] * t[-1]) / (1 - eps[k])))
        g = [Fr(0)] + [up(eps[k] * (t[k - 1] + t[k])) for k in range(1, valid + 1)]
        valid -= 1
        dev = [up(tail * (g[k + 1] + g[k]) / (k + 1)) for k in range(valid + 1)]
        a = [min(a[k], 1 + dev[k]) for k in range(valid + 1)]
    top = n + m - 1  # K_M
    if valid < top:
        raise Stop("too few indices after the rounds")
    lam = [1 - dev[k] for k in range(top + 1)]
    big = a[: top + 1]
    beta = [Fr(1)] + [exp_up(up(tail * eps[k - 1] / (1 - eps[k - 1]))) for k in range(1, top + 1)]
    gamma = [Fr(0)] + [up((t[k] / radius) ** 2 * Fr(2, 2 * m + 1)) for k in range(1, top + 1)]
    if keep is not None:
        keep[m] = (lam[:], big[:], beta[:], gamma[:])
    # section 11
    for l in range(m, 1, -1):
        top = n + l - 1
        if min(lam[: top + 1]) < 0:
            raise Stop(f"a lambda is negative at the stage {l}")
        rho = radius * l
        eps, t = [Fr(0)], [big[0]]
        for k in range(1, top + 1):
            b = Fr(1) if k <= 2 * l + 2 else b_factor(beta[k], gamma[k])
            eps.append(up(b * k * (k + 1) / (4 * rho * rho) / (1 - eps[-1])))
            if 2 * eps[-1] >= 1:
                raise Stop(f"eps >= 1/2 at the stage {l}")
            t.append(up((big[k] * (k + 1) + eps[k] * t[-1]) / (1 - eps[k])))
        new_lam = [dn(lam[k] * (1 - eps[k + 1]) - eps[k + 1] * t[k + 1] / (k + 1)) for k in range(top)]
        new_big = [up(t[k] / (k + 1)) for k in range(top)]
        new_beta = [Fr(1)] + [up(beta[k] / (1 - eps[k - 1])) for k in range(1, top)]
        new_gamma = [Fr(0)] + [up(gamma[k] + max(Fr(0), t[k] ** 2 - (lam[k - 1] * k) ** 2) / rho**2) for k in range(1, top)]
        lam, big, beta, gamma = new_lam, new_big, new_beta, new_gamma
        if keep is not None:
            keep[l - 1] = (lam[:], big[:], beta[:], gamma[:])
    assert len(lam) == n + 1
    return min(lam)


def part_k() -> None:
    orders = sorted(RADII) if ALL else [15, 16, 17, 18, 24, 40, 41, 42, 60, 99]
    print("  n    R        least lambda_k at the stage 1")
    for n in orders:
        radius = Fr(RADII[n], 10**4)
        try:
            least = single_order(n, radius)
        except Stop as error:
            least = Fr(-1)
            print(f"  {n}: {error}")
        if n in (15, 16, 17, 40, 41, 99) or not ALL:
            print(f"  {n:2d}   {float(radius):8.4f}   {float(least):.4f}")
        bound = Fr(5, 100) if n == 15 else Fr(9, 100) if n == 16 else Fr(12, 100)
        ok(least > bound, f"K: n = {n}: the least lambda at the stage 1 is above {float(bound)}")
    # what the proof says about n = 14 (r_14 = 11.13...)
    try:
        least = single_order(14, Fr(1113, 100))
    except Stop:
        least = Fr(-1)
    ok(least <= 0, "K: for n = 14 the same recursion does not end with positive numbers")
    # M = n + 7 is the least start that 8 rounds allow
    try:
        single_order(20, Fr(RADII[20], 10**4), extra=6)
        allowed = True
    except Stop:
        allowed = False
    ok(not allowed, "K: the start M = n + 6 with 8 rounds has too few indices")
    stamp("K (sections 10 and 11, single orders)")


# ----------------------------------------------------------------------------- part L: R < r_n
def moments(p: int, q: int, count: int) -> list[int]:
    """Whole numbers m_j = (-1)^j f^(2j)(0) (p + q)^(j + 1) / 1, f = 1/(cosh x + p/q): from (cosh x + c) f = 1 at x = 0,
    (1 + c) f^(2j)(0) = - sum over i >= 1 of C(2j, 2i) f^(2j - 2i)(0)."""
    s = p + q
    f = [Fr(q, s)]
    for j in range(1, count):
        f.append(-sum(comb(2 * j, 2 * i) * f[j - i] for i in range(1, j + 1)) * Fr(q, s))
    out = []
    for j, x in enumerate(f):
        y = (-1) ** j * x * s ** (j + 1)
        assert y.denominator == 1
        out.append(y.numerator)
    return out


def first_negative_minor(h: list[list[int]]) -> int | None:
    """Bareiss elimination of a symmetric matrix of whole numbers: the least k for which the leading principal minor of order k is
    negative, or None if all are positive. (Stops with an error at a minor 0.)"""
    m = [row[:] for row in h]
    n, prev = len(m), 1
    for k in range(n):
        if m[k][k] < 0:
            return k + 1
        if m[k][k] == 0:
            raise Stop("a leading principal minor is 0")
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                m[i][j] = (m[i][j] * m[k][k] - m[i][k] * m[k][j]) // prev
        prev = m[k][k]
    return None


def below_cosh(radius: Fr, q: int = 10**12) -> tuple[int, int]:
    """p/q <= cosh(pi / radius): seven terms of the series with a lower bound of pi, rounded down."""
    x = PI_DN / radius
    part = sum(x ** (2 * k) / Fr(_fact(2 * k)) for k in range(7))
    return (part.numerator * q) // part.denominator, q


def _fact(k: int) -> int:
    out = 1
    for i in range(2, k + 1):
        out *= i
    return out


def not_psd(n: int, p: int, q: int) -> bool:
    """M_n(2 p/q) has a negative leading principal minor in its part with even or with odd indices. These parts are, up to signs
    of rows and columns and positive factors, the matrices [m_(a+b)] of order ceil(n/2) and [m_(a+b+1)] of order floor(n/2)."""
    mom = moments(p, q, n)
    even = [[mom[a + b] for b in range((n + 1) // 2)] for a in range((n + 1) // 2)]
    odd = [[mom[a + b + 1] for b in range(n // 2)] for a in range(n // 2)]
    return first_negative_minor(even) is not None or first_negative_minor(odd) is not None


def part_l() -> None:
    # the two parts against the matrix M_n itself, for a small order
    c = Fr(5, 2)
    f = [Fr(1) / (1 + c)]
    for k in range(1, 9):
        f.append(-sum(comb(k, j) * (1 if j % 2 == 0 else 0) * f[k - j] for j in range(1, k + 1)) / (1 + c))
    mom = moments(5, 2, 5)
    ok(all(Fr(mom[j], 7 ** (j + 1)) == (-1) ** j * f[2 * j] for j in range(5)), "L: the moments against the derivatives of f at 0")
    orders = sorted(RADII) if ALL else [15, 16, 17, 24, 40, 41, 60]
    for n in orders:
        radius = Fr(RADII[n], 10**4)
        ok(not_psd(n, *below_cosh(radius)), f"L: n = {n}: M_n(2c) is not positive semidefinite for a c <= cosh(pi / R), so R < r_n")
        ok(Fr(3) < radius < n, f"L: n = {n}: 3 < R < n")
    # the other side, to see that the test can say no: well above r_n the matrix is positive definite
    ok(not not_psd(15, *below_cosh(Fr(13))), "L: n = 15 and R = 13 > r_15: no negative minor")
    ok(not_psd(15, *below_cosh(Fr(12))), "L: n = 15 and R = 12 < r_15: a negative minor")
    stamp("L (R < r_n)")


# ----------------------------------------------------------------------------- part M: wrong variants
def part_m() -> None:
    def runs(function, *args, **kwargs) -> bool:
        try:
            function(*args, **kwargs)
            return True
        except Stop:
            return False

    ok(not runs(uniform, 70, Fr(21, 25)), "M: section 12 with N = 70 must fail (RESULT.md, dead ends)")
    ok(runs(uniform, 80, Fr(21, 25)), "M: section 12 with N = 80 works (RESULT.md)")
    ok(not runs(uniform, 100, Fr(9, 10)), "M: eta = 9/10 must fail (the eigenvalue bound 0.866 n is below it)")
    ok(not runs(uniform, 100, Fr(3, 5)), "M: eta = 3/5 must fail")

    def least(n, radius, **kw):
        if single_order(n, radius, **kw) <= 0:
            raise Stop("not positive")

    ok(not runs(least, 15, Fr(9)), "M: n = 15 with R = 9 must fail")
    ok(not runs(least, 30, Fr(20)), "M: n = 30 with R = 20 must fail")
    ok(not not_psd(16, *below_cosh(Fr(RADII[17], 10**4))), "M: the radius of order 17 is not shown to be below r_16")
    stamp("M (wrong variants)")


def main() -> int:
    part_j()
    part_j2()
    part_k()
    part_l()
    part_m()
    print(f"{CHECKS} checks, {len(FAILED)} failed")
    for label in FAILED:
        print("FAILED:", label)
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main())
