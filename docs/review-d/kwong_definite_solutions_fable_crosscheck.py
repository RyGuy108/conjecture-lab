#!/usr/bin/env python3
"""Reviewer's test of the inside of the author's verify.py (account D, model claude-fable-5-2).

Unlike the reviewer's other programs this one LOADS the author's verify.py (by path, as the object under test) and compares what
its functions return with values computed from the definitions by the reviewer's own code (kwong_definite_solutions_fable_own.py).

    uv run --no-sync python kwong_definite_solutions_fable_crosscheck.py PATH/TO/problems/kwong_definite_solutions/verify.py

  1  count_matrices(n) against the reviewer's enumeration of all ASMs, n <= 6
  2  coefficients(...) for 3 <= n <= 14: E_n(h, s) at rational points against W_n(x) computed from the derivatives of f, through (2).
     Five random points for each n. This tests the author's counting for every order of the certificate, and formula (2) for n <= 14.
  3  positive(p, end): on polynomials with known sign; it must never say "positive" for one that is not
  4  the certificate again with Sturm sequences (sympy) in place of positive(), for n <= 14
"""
from __future__ import annotations

import importlib.util
import os
import random
import sys
import time
from fractions import Fraction as Fr
from math import factorial

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kwong_definite_solutions_fable_own as own  # the reviewer's own file

spec = importlib.util.spec_from_file_location("author_verify", sys.argv[1])
author = importlib.util.module_from_spec(spec)
spec.loader.exec_module(author)

CHECKS, FAILED, T0 = 0, [], time.time()


def ok(cond: bool, label: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILED.append(label)
        print("  FAIL:", label)


def stamp(name: str) -> None:
    print(f"[{time.time() - T0:6.1f} s] {name}: {CHECKS} checks so far, {len(FAILED)} failed", flush=True)


def main() -> int:
    # 1
    for n in range(1, 7):
        ok(author.count_matrices(n) == own.asm_table(n), f"1: count_matrices({n}) is the table of all ASMs by (d, mu)")
    stamp("1 (counts)")
    # 2
    rng = random.Random(99)
    coeff = {}
    for n in range(3, 15):
        e = author.coefficients(author.count_matrices(n), n)
        coeff[n] = e
        sf = 1
        for k in range(n):
            sf *= factorial(k)
        points = [(Fr(rng.randint(10**6 + 1, 4 * 10**6), 10**6), Fr(rng.randint(10**4 + 1, 9 * 10**4), 10**4)) for _ in range(3)]
        points += [(Fr(rng.randint(10**5, 10**6 - 1), 10**6), Fr(rng.randint(10**4 + 1, 4 * 10**4), 10**4)) for _ in range(2)]  # also c < 1
        for c, ex in points:
            ch = (ex + 1 / ex) / 2
            h, s = (c - 1) * (ch - 1) / (ch + c), 2 * c - 2
            big_e = sum(cf * h**k * s**i for k, row in enumerate(e) for i, cf in enumerate(row) if cf)
            w = own.w_dets(c, ex, n)[-1]
            ok(w == Fr(sf * sf, 2 ** (n * (n - 1) // 2)) * (ch + c) ** (-(n * (n + 1) // 2)) * big_e, f"2: E_{n} of verify.py against W_{n}(x) from the derivatives, c = {c}, e^x = {ex}")
        ok(len(e) == n * (n - 1) // 2 + 1 and any(e[-1]), f"2: E_{n} has degree n(n-1)/2 in h")
    stamp("2 (E_n for n <= 14)")
    # 3
    half = Fr(1, 2)
    tests = [
        ("1 - x on [0, 999/1000]", [1, -1], Fr(999, 1000), True),
        ("1 - x on [0, 1] (zero at the end)", [1, -1], Fr(1), False),
        ("x on [0, 1] (zero at 0)", [0, 1], Fr(1), False),
        ("(2x - 1)^2 on [0, 1] (double zero inside)", [1, -4, 4], Fr(1), False),
        ("(2x - 1)^2 - 10^-9 on [0, 1] (small dip below 0)", [Fr(1) - Fr(1, 10**9), -4, 4], Fr(1), False),
        ("(2x - 1)^2 on [0, 1/3]", [1, -4, 4], Fr(1, 3), True),
        ("-1", [-1], Fr(1), False),
        ("0", [0], Fr(1), False),
        ("1", [1], Fr(5), True),
        ("(x - 2)(x - 3) on [0, 19/10]", [6, -5, 1], Fr(19, 10), True),
        ("(x - 2)(x - 3) on [0, 5/2]", [6, -5, 1], Fr(5, 2), False),
        ("(x - 2)(x - 3) on [0, 4] (positive at both ends, negative between)", [6, -5, 1], Fr(4), False),
        ("(100 x - 37)^2 (100 x - 38)^2 + 10^-3 on [0, 1]", None, Fr(1), True),
        ("(1000 x - 377)(1000 x - 378) on [0, 1] (negative on an interval of length 1/1000)", [377 * 378, -755000, 10**6], Fr(1), False),
    ]
    for name, p, end, expect in tests:
        if p is None:  # (100x-37)^2 (100x-38)^2 + 1/1000, times 1000
            a = [37 * 38, -7500, 10**4]
            sq = [sum(a[i] * a[k - i] for i in range(3) if 0 <= k - i < 3) for k in range(5)]
            p = [1000 * v for v in sq]
            p[0] += 1
        scale = 1
        for cf in p:
            scale = scale * Fr(cf).denominator // __import__("math").gcd(scale, Fr(cf).denominator)
        ints = [int(Fr(cf) * scale) for cf in p]
        got = author.positive(ints, end)
        if expect:
            ok(got, f"3: positive() accepts {name}")
        else:
            ok(not got, f"3: positive() refuses {name}")
    # random: compare with exact root counting
    import sympy as sp

    x = sp.Symbol("x")
    disagree_unsafe = 0
    refused_though_positive = 0
    for _ in range(300):
        deg = rng.randint(1, 6)
        roots = [Fr(rng.randint(-20, 40), 10) for _ in range(deg)]
        poly = sp.Poly(sp.prod([10 * x - int(10 * r) for r in roots]) * rng.choice((1, -1)) + rng.choice((0, 0, 1, 7)), x)
        ints = [int(v) for v in reversed(poly.all_coeffs())]
        end = Fr(rng.randint(1, 30), 10)
        truth = poly.eval(0) > 0 and poly.count_roots(0, sp.Rational(end.numerator, end.denominator)) == 0
        got = author.positive(ints, end)
        if got and not truth:
            disagree_unsafe += 1
        if truth and not got:
            refused_though_positive += 1
    ok(disagree_unsafe == 0, "3: positive() never accepts a random polynomial with a zero in the interval (300 tried)")
    print(f"  positive() refused {refused_though_positive} of the random polynomials that are positive (this is allowed, it is the safe side)")
    stamp("3 (positive())")
    # 4
    unit = Fr(1, 10**8)
    for n in range(3, 15):
        up = own.CLAIMED[n] * unit
        lo = up - unit
        sup, slo = sp.Rational(up.numerator, up.denominator), sp.Rational(lo.numerator, lo.denominator)
        e = coeff[n]
        p0 = sp.Poly(list(reversed(e[0])), x)
        ok(p0.eval(0) > 0 and p0.count_roots(0, slo) == 0 and p0.eval(sup) <= 0, f"4: order {n}: e_0 has no zero in [0, lo] and is <= 0 at up (Sturm)")
        good = True
        for k in range(1, len(e)):
            pk = sp.Poly(list(reversed(e[k])), x)
            good &= pk.eval(0) > 0 and pk.count_roots(0, sup) == 0
        ok(bool(good), f"4: order {n}: e_k > 0 on [0, up] for all k >= 1 (Sturm)")
    stamp("4 (the certificate with Sturm sequences, n <= 14)")
    print(f"{CHECKS} checks, {len(FAILED)} failed")
    for label in FAILED:
        print("FAILED:", label)
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main())
