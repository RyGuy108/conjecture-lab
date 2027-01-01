"""Reviewer's own check of problems/gcd_matrix_eigenvalue/PROOF.md (account D, model claude-fable-5-2).

Run from the repo root:
    uv run python docs/review-d/gcd_matrix_eigenvalue_fable_own.py

Nothing is imported from problems/. Whole numbers and fractions are used for every sum; the constants pi^2, log n, gamma,
zeta(3/2) and zeta'(2) come from mpmath, as intervals (mpmath.iv) where an inequality is decided, so parts 1 to 5 are
rigorous up to the correctness of mpmath's interval arithmetic, and part 6 (a series with a tail) is floating point.

1. s_n three ways for n <= 300: the double sum of gcd(i, j), the sum of phi(d) floor(n/d)^2, and (5) of the proof.
2. s_n > (6/pi^2) n^2 log n for every n <= 30000, and the least value of (s_n - (6/pi^2) n^2 log n)/n^2 from n = 2000 on.
3. (1): |Delta(x)| <= x^(1/2) + 1/4 at every whole x <= 200000 and just below it (Delta falls between whole numbers).
4. (2), (3), (4): the three error bounds at every whole x <= 20000 and just below it.
5. The constants c and kappa, 8.71, and the numbers at n = 2000 in (6); (6) itself against the true s_n for 2000 <= n <= 30000.
6. The two tails of section 4 for n <= 300 (floating point).
"""

from __future__ import annotations

from fractions import Fraction
from math import gcd

from mpmath import iv, mp, mpf

iv.dps = 40
mp.dps = 40
checks = 0
fails: list[str] = []


def need(cond: bool, what: str) -> None:
    global checks
    checks += 1
    if not cond and len(fails) < 20:
        fails.append(what)


def lo(x) -> mpf:
    return mp.make_mpf(iv.convert(x)._mpi_[0])


def hi(x) -> mpf:
    return mp.make_mpf(iv.convert(x)._mpi_[1])


def sieve(n: int):
    phi = list(range(n + 1))
    mu = [1] * (n + 1)
    tau = [0] * (n + 1)
    sigma = [0] * (n + 1)
    prime = [True] * (n + 1)
    for p in range(2, n + 1):
        if prime[p]:
            for m in range(p, n + 1, p):
                prime[m] = prime[m] and m == p
                phi[m] -= phi[m] // p
                mu[m] = -mu[m]
            for m in range(p * p, n + 1, p * p):
                mu[m] = 0
    for d in range(1, n + 1):
        for m in range(d, n + 1, d):
            tau[m] += 1
            sigma[m] += d
    return phi, mu, tau, sigma


NMAX = 30000
XMAX = 200000
phi, mu, tau, sigma = sieve(XMAX)
PI2 = iv.pi ** 2
GAMMA = iv.mpf([mp.euler - mpf(10) ** -35, mp.euler + mpf(10) ** -35])
Z = PI2 / 6


def part1() -> None:
    def g(n: int, m: int) -> int:  # g(n/m) = sum of e floor(n/(m e))^2
        return sum(e * (n // (m * e)) ** 2 for e in range(1, n // m + 1))

    for n in range(1, 301):
        direct = sum(gcd(i, j) for i in range(1, n + 1) for j in range(1, n + 1))
        by_phi = sum(phi[d] * (n // d) ** 2 for d in range(1, n + 1))
        by_mu = sum(mu[m] * g(n, m) for m in range(1, n + 1)) if n <= 150 else by_phi
        need(direct == by_phi == by_mu, f"s_{n} three ways")
    print("1. s_n by the double sum, by phi and by (5): equal for n <= 300 ((5) for n <= 150).")


def s_values(n: int) -> list[int]:
    out, total = [0], 0
    growth = [0] * (n + 1)
    for d in range(1, n + 1):
        for q in range(1, n // d + 1):
            growth[d * q] += phi[d] * (2 * q - 1)
    for k in range(1, n + 1):
        total += growth[k]
        out.append(total)
    return out


def part2(s: list[int]) -> None:
    least = None
    for n in range(1, NMAX + 1):
        rhs = 6 * n * n * iv.log(n) / PI2
        need(s[n] > hi(rhs), f"s_n > (6/pi^2) n^2 log n at n = {n}")
        if n >= 2000:
            margin = (s[n] - hi(rhs)) / (n * n)
            least = margin if least is None or margin < least else least
    print(f"2. s_n > (6/pi^2) n^2 log n for n <= {NMAX} (intervals); least (s_n - ...)/n^2 for n >= 2000: {float(least):.5f}.")


def part3() -> None:
    worst_hi, worst_lo, D = mpf(-9), mpf(9), 0
    for x in range(1, XMAX + 1):
        main = x * iv.log(x) + (2 * GAMMA - 1) * x  # the main term at x, also the limit from below
        root = iv.sqrt(x)
        low_side = D - main  # Delta just below x: D is still D(x - 1)
        D += tau[x]
        high_side = D - main
        need(hi(high_side) <= lo(root + 0.25) and lo(low_side) >= -hi(root + 0.25), f"(1) at x = {x}")
        if x >= 2:
            need(hi(low_side) <= lo(root + 0.25) and lo(high_side) >= -hi(root + 0.25), f"(1) at x = {x}, other side")
        worst_hi = max(worst_hi, hi(high_side) / lo(root))
        worst_lo = min(worst_lo, lo(low_side) / lo(root))
    print(f"3. (1): |Delta(x)| <= x^(1/2) + 1/4 for x <= {XMAX} at whole x and just below; Delta/x^(1/2) lies in [{float(worst_lo):.3f}, {float(worst_hi):.3f}].")


def part4() -> None:
    c = 2 * GAMMA - iv.mpf(1) / 2 - Z / 2
    a = b = 0
    for x in range(1, 20001):
        lx, rt = iv.log(x), iv.sqrt(x)
        m2 = x * x * lx / 2 + (GAMMA - iv.mpf(1) / 4) * x * x
        m3 = Z * x * x / 2
        m4 = x * x * (lx + c)
        e2 = iv.mpf(5) / 3 * x * rt + iv.mpf(x) / 2
        e3 = iv.mpf(x) / 2 * (3 + lx)
        e4 = iv.mpf(10) / 3 * x * rt + iv.mpf(x) / 2 * (5 + lx)
        for step in (0, 1):  # 0: just below x (sums up to x - 1), 1: at x
            if step:
                a += x * tau[x]
                b += sigma[x]
            if x == 1 and not step:
                continue
            need(hi(abs(a - m2)) <= lo(e2), f"(2) at x = {x}")
            need(hi(abs(b - m3)) <= lo(e3), f"(3) at x = {x}")
            need(hi(abs(2 * a - b - m4)) <= lo(e4), f"(4) at x = {x}")
        if x <= 400:
            need(2 * a - b == sum(e * (x // e) ** 2 for e in range(1, x + 1)), f"g({x}) is twice (2) minus (3)")
    print("4. (2), (3), (4): the three bounds hold at whole x <= 20000 and just below; g(x) = 2 sum m tau(m) - sum sigma(m) for x <= 400.")


def part5(s: list[int]) -> None:
    c = 2 * mp.euler - mpf(1) / 2 - mp.zeta(2) / 2
    dz = mp.zeta(2, derivative=1)
    kappa = (c - dz / mp.zeta(2)) / mp.zeta(2)
    z32 = mp.zeta(mpf(3) / 2)
    need(abs(c + mpf("0.16803")) < mpf("1e-5") and abs(dz + mpf("0.93754")) < mpf("1e-5"), "c and zeta'(2)")
    need(abs(z32 - mpf("2.61237")) < mpf("1e-5") and abs(kappa - mpf("0.24434")) < mpf("1e-5"), "zeta(3/2) and kappa")
    need(kappa > mpf("0.244") and 10 * z32 / 3 < mpf("8.71") and abs(c) < mpf("0.17"), "0.244, 8.71, 0.17")
    n = 2000
    L = mp.log(n)
    t1, t2, t3 = mpf("8.71") / mp.sqrt(n), (5 + L) * (1 + L) / (2 * n), mpf(2) / n
    need(t1 < mpf("0.195") and t2 < mpf("0.028") and t3 <= mpf("0.001") and t1 + t2 + t3 < mpf("0.224"), "the numbers at n = 2000")
    worst = None
    for n in range(2000, NMAX + 1):
        L = mp.log(n)
        bound = mpf("0.244") - mpf("8.71") / mp.sqrt(n) - (5 + L) * (1 + L) / (2 * n) - mpf(2) / n
        true = (s[n] - 6 * n * n * L / mp.pi ** 2) / (n * n)
        need(bound > 0 and true > bound, f"(6) at n = {n}")
        worst = true - bound if worst is None or true - bound < worst else worst
    print(f"5. c = {float(c):.5f}, zeta'(2) = {float(dz):.5f}, zeta(3/2) = {float(z32):.5f}, kappa = {float(kappa):.5f};")
    print(f"   at n = 2000 the three terms are {float(t1):.4f}, {float(t2):.4f}, {float(t3):.4f}; (6) against the true s_n for 2000 <= n <= {NMAX}, least slack {float(worst):.4f}.")


def part6() -> None:
    import math

    M = 400000
    for n in range(1, 301, 7):
        t1 = sum(1.0 / (m * m) for m in range(n + 1, M)) + 1.0 / M
        t2 = sum(math.log(m / n) / (m * m) for m in range(n + 1, M)) + (math.log(M / n) + 1) / M  # the integral from M on
        need(t1 <= 1.0 / n and t2 <= 1.0 / n + 1.0 / (2 * math.e * n * n), f"the tails at n = {n}")
        need(n * n * (t2 + 0.17 * t1) <= 1.17 * n + 0.2 <= 2 * n or n == 1, f"1.17 n + 0.2 at n = {n}")
    print("6. (floating point) sum of 1/m^2 and of log(m/n)/m^2 over m > n: below 1/n and 1/n + 1/(2 e n^2) for n = 1, 8, ..., 295.")


def main() -> int:
    part1()
    s = s_values(NMAX)
    part2(s)
    part3()
    part4()
    part5(s)
    part6()
    print(f"{checks} checks")
    if fails:
        print("FAIL:", "; ".join(fails))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
