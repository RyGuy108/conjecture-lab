"""Reviewer's own check of problems/modular_hyperbola_sum_difference/PROOF.md (account D, model claude-fable-5-2).

Run from the repo root:  uv run python docs/review-d/modular_hyperbola_sum_difference_fable_own.py
Nothing is imported from problems/. Whole numbers and fractions only.

 1. #S(n) and #D(n) from the definition (all x with x y = 1 mod n, 1 <= x, y <= n - 1) for 2 <= n <= 4000; for n <= 150 also
    by listing all pairs (x, y). F1 for all coprime products up to 4000, F2 for prime powers, F3, F4, F5, and (1).
 2. The numbers of n <= 3000 with c(n) < 1, = 1, > 1.
 3. The atoms of X_p: (1 - 1/p)(1 + sum_{k >= 2} p^(-k)) = 1 - 1/p + 1/p^2 and 1/p <= 1 - 1/p + 1/p^2, primes below 1000.
 4. Section 3: the set E, c(9m) = (2/3) prod (p + 1)/(p - 1) from the definition for 9m <= 4000, delta between rational bounds
    (pi from Machin's formula), ln(3/2) > 2(1/5 + 1/375 + 1/15625), 3/(y ln(3/2)) <= 0.074, (delta - 0.074)/9 > 0.012, the sum
    of h over m <= X in M against 3X/y with the rational bound 3/p for g(p), and the count of M against delta X.
 5. Section 4 on the table up to 4000: nothing is proved there by a table; the program only prints the spread of c.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from math import gcd

TOP = 4000
checks = 0


def need(cond: bool, what: str) -> None:
    global checks
    checks += 1
    if not cond:
        print("FAIL:", what)
        sys.exit(1)


def sizes(n: int) -> tuple[int, int]:
    s, d = set(), set()
    for x in range(1, n):
        if gcd(x, n) == 1:
            y = pow(x, -1, n)
            s.add((x + y) % n)
            d.add((x - y) % n)
    return len(s), len(d)


def sizes_by_pairs(n: int) -> tuple[int, int]:
    s, d = set(), set()
    for x in range(1, n):
        for y in range(1, n):
            if (x * y) % n == 1:
                s.add((x + y) % n)
                d.add((x - y) % n)
    return len(s), len(d)


def main() -> int:
    table = {n: sizes(n) for n in range(2, TOP + 1)}
    for n in range(2, 151):
        need(table[n] == sizes_by_pairs(n), f"pairs, n = {n}")
    table[1] = (1, 1)
    c = {n: Fraction(a, b) for n, (a, b) in table.items()}
    primes = [p for p in range(2, TOP + 1) if all(p % q for q in range(2, int(p**0.5) + 1))]
    pairs = 0
    for a in range(2, TOP + 1):
        for b in range(a + 1, TOP // a + 1):
            if gcd(a, b) == 1:
                need(table[a * b] == (table[a][0] * table[b][0], table[a][1] * table[b][1]), f"F1 at {a} * {b}")
                pairs += 1
    powers = 0
    for p in primes:
        if p % 4 == 1:
            q = p
            while q <= TOP:
                need(c[q] == 1, f"F2 at {q}")
                q *= p
                powers += 1
            need(table[p] == ((p + 1) // 2, (p + 1) // 2), f"both sizes at {p}")
        if p % 4 == 3:
            need(table[p] == ((p + 1) // 2, (p - 1) // 2), f"F3 at {p}")
            need(c[p] == 1 + Fraction(2, p - 1) and Fraction(2, p - 1) <= Fraction(3, p), f"(1) at {p}")
    need(table[9] == (2, 3) and c[2] == 1 and c[4] == 1, "F4, F5")
    print(f"1. sizes from the definition up to {TOP}; F1 at {pairs} coprime products, F2 at {powers} prime powers, F3, F4, F5, (1).")
    below = sum(c[n] < 1 for n in range(2, 3001))
    equal = sum(c[n] == 1 for n in range(2, 3001))
    above = sum(c[n] > 1 for n in range(2, 3001))
    need((below, equal, above) == (412, 664, 1923), f"counts {below}, {equal}, {above}")
    print(f"2. n from 2 to 3000: c < 1 for {below}, c = 1 for {equal}, c > 1 for {above}.")
    for p in primes:
        if p < 1000:
            tail = Fraction(1, p * (p - 1))  # sum of p^(-k) over k >= 2
            need((1 - Fraction(1, p)) * (1 + tail) == 1 - Fraction(1, p) + Fraction(1, p * p), f"atom at {p}")
            need(Fraction(1, p) <= 1 - Fraction(1, p) + Fraction(1, p * p), f"other atoms at {p}")
    # is 0 taken again at some k >= 2 for p = 3 mod 4? On the table it is not: c(p^k) != 1.
    again = [p**k for p in primes if p % 4 == 3 for k in range(2, 12) if p**k <= TOP and c[p**k] == 1]
    print(f"3. the atom identity for primes below 1000; prime powers p^k <= {TOP}, p = 3 mod 4, k >= 2, with c = 1: {again}.")
    y = 100
    E = [2, 3] + [p for p in primes if p % 4 == 3 and 7 <= p <= y]
    need(E == [2, 3, 7, 11, 19, 23, 31, 43, 47, 59, 67, 71, 79, 83], "the set E")

    def arctan_bounds(k: int) -> tuple[Fraction, Fraction]:
        x, total, sign, j = Fraction(1, k), Fraction(0), 1, 0
        term = x
        while j < 40:
            total += sign * term / (2 * j + 1)
            term *= x * x
            sign, j = -sign, j + 1
        last = term / (2 * j + 1)  # alternating series: the error is at most the first term left out
        return total - last, total + last

    a5, a239 = arctan_bounds(5), arctan_bounds(239)
    pi_low, pi_high = 16 * a5[0] - 4 * a239[1], 16 * a5[1] - 4 * a239[0]
    need(Fraction(314159265, 10**8) < pi_low <= pi_high < Fraction(314159266, 10**8), "pi")
    prod = Fraction(1)
    for p in E:
        prod *= Fraction(p, p + 1)
    d_low, d_high = 6 * prod / pi_high**2, 6 * prod / pi_low**2
    need(Fraction(19181993, 10**8) < d_low <= d_high < Fraction(19181994, 10**8), "delta")
    log_low = 2 * (Fraction(1, 5) + Fraction(1, 375) + Fraction(1, 15625))  # 2 artanh(1/5), all terms positive
    need(Fraction(3) / (y * log_low) <= Fraction(74, 1000), "3/(y ln(3/2)) <= 0.074")
    need((d_low - Fraction(74, 1000)) / 9 > Fraction(12, 1000), "(delta - 0.074)/9 > 0.012")
    need(Fraction(3) / (99 * log_low) > Fraction(74, 1000), "with y = 99 the constant 0.074 would fail")
    in_e = set(E)
    X = 60000
    small = [p for p in range(2, X + 1) if all(p % q for q in range(2, int(p**0.5) + 1))]
    fac: dict[int, list[int]] = {m: [] for m in range(1, X + 1)}
    square = [False] * (X + 1)
    for p in small:
        for m in range(p, X + 1, p):
            fac[m].append(p)
        for m in range(p * p, X + 1, p * p):
            square[m] = True
    count, total, formula = 0, Fraction(0), 0
    for m in range(1, X + 1):
        if square[m] or any(p in in_e for p in fac[m]):
            continue
        count += 1
        big = [p for p in fac[m] if p % 4 == 3]
        need(all(p > y for p in big), f"a prime = 3 mod 4 at most y divides {m}")
        total += sum(Fraction(3, p) for p in big)
        if 9 * m <= TOP:
            value = Fraction(2, 3)
            for p in big:
                value *= Fraction(p + 1, p - 1)
            need(c[9 * m] == value, f"c(9m) at m = {m}")
            formula += 1
        if m % 5000 == 0:
            need(total <= Fraction(3 * m, y), f"sum of h up to {m}")
            need(abs(count - d_low * m) < Fraction(m, 100), f"#M up to {m}")
    print(f"4. E has {len(E)} primes; delta in ({float(d_low):.8f}, {float(d_high):.8f}); c(9m) from the definition at {formula} m; "
          f"#M up to {X}: {count} (delta X = {float(d_low * X):.1f}); sum of 3/p over M up to {X}: {float(total):.2f} <= 3X/y = {3 * X / y:.0f}.")
    values = sorted(c[n] for n in range(3000, TOP + 1))
    print(f"5. (no proof) c(n) for 3000 <= n <= {TOP}: least {values[0]}, median {values[len(values) // 2]}, largest {values[-1]}.")
    print(f"{checks} checks")
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
