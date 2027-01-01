"""Reviewer's own checks for problems/markov_norm_properties (account D, 2027-01-01).

Run from the repo root:
    uv run python docs/review-d/markov_norm_properties_fable_own.py

Nothing is imported from the problem folder. Parts 1 to 3 (Theorem 1 and the numbers of Theorem 3) use whole numbers and fractions.
Parts 4 to 7 use floating point numbers (numpy, mpmath) and are evidence only; each of them says so in its line of output.
"""

from __future__ import annotations

import cmath
import math
import random
from fractions import Fraction
from math import comb, factorial

import mpmath as mp
import numpy as np

rng = random.Random(20270101)
nrng = np.random.default_rng(20270101)
CHECKS = 0
FAILED: list[str] = []


def need(cond: bool, what: str) -> None:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILED.append(what)


# Theorem 1 -------------------------------------------------------------------------------------------------------------

def ilog4(n: int) -> int:
    out = 0
    while n >= 4:
        n //= 4
        out += 1
    return out


W = {
    "1 + floor(log_4 n)": lambda n: 1 + ilog4(n),
    "n": lambda n: n,
    "ceil(sqrt n)": lambda n: math.isqrt(n - 1) + 1,
    "2 for n >= 4, else 1 (bounded)": lambda n: 2 if n >= 4 else 1,
}


def weights(w, top: int) -> list[int]:
    """b_0, ..., b_top from the definition: b_k = w(N_j)^(2 N_j - k) for N_j = 4^j <= k <= 2 N_j, else 1."""
    b = [1] * (top + 1)
    j = 1
    while 4**j <= top:
        N = 4**j
        for k in range(N, min(2 * N, top) + 1):
            b[k] = w(N) ** (2 * N - k)
        j += 1
    return b


def norm(b: list[int], p: list) -> Fraction:
    return sum((Fraction(b[k]) * abs(a) for k, a in enumerate(p)), Fraction(0))


def deriv(p: list, times: int = 1) -> list:
    for _ in range(times):
        p = [k * a for k, a in enumerate(p)][1:]
    return p


def shift(p: list, r: Fraction) -> list:
    """The coefficients of P(z + r), by Horner's rule."""
    out: list = [Fraction(0)]
    for a in reversed(p):
        new = [Fraction(0)] * (len(out) + 1)
        for k, c in enumerate(out):
            new[k] += r * c
            new[k + 1] += c
        new[0] += a
        out = new
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


def part1() -> None:
    top = 2 * 4**4
    for name, w in W.items():
        b = weights(w, top)
        need(all(x >= 1 for x in b) and b[0] == 1, f"{name}: weights >= 1")
        # (a): the step b_(k-1) <= w(k) b_k, and the inequality itself on polynomials with whole coefficients
        need(all(b[k - 1] <= w(k) * b[k] for k in range(1, top + 1)), f"{name}: b_(k-1) <= w(k) b_k")
        for _ in range(200):
            n = rng.randint(1, 80)
            p = [rng.randint(-9, 9) for _ in range(n + 1)]
            need(norm(b, deriv(p)) <= n * w(n) * norm(b, p), f"{name}: (a) for a polynomial of degree <= {n}")
        # the factor n w(n) cannot be replaced by n w(n) / 2 in general: z^k with N_j < k <= 2 N_j has ||P'|| = k w_j ||P||
        for j in range(1, 5):
            N, wj = 4**j, w(4**j)
            need(b[N] == wj**N and b[2 * N] == 1, f"{name}: b at N_j and 2 N_j")
            mono = [0] * (2 * N) + [1]
            need(norm(b, deriv(mono)) == 2 * N * wj * norm(b, mono), f"{name}: the derivative of z^(2N)")
            # (b) a monic polynomial of degree n has norm >= b_n
            q = [rng.randint(-5, 5) for _ in range(2 * N)] + [1]
            need(norm(b, q) >= b[2 * N] == 1, f"{name}: (b)")
            # (c) the derivative of order N of z^(2N), from the definition of the derivative
            d = deriv(mono, N)
            need(norm(b, d) == factorial(N) * comb(2 * N, N) * wj**N, f"{name}: (c) value")
            need(Fraction(2 * N) ** N * Fraction(1000, 2718) ** N <= factorial(N) * Fraction(2) ** N, f"(c): (2N)^N / N! <= (2e)^N, N = {N}")
            # (d) the coefficient of z^N in (z + r)^(2N)
            if N <= 16:
                for r in (Fraction(1, 3), Fraction(5, 2)):
                    s = shift(mono, r)
                    need(s[N] == comb(2 * N, N) * r**N and norm(b, s) >= r**N * wj**N, f"{name}: (d)")
            # (e) M_n(q, n) = n! for n = 2N, and M_n(q, N) >= N^N w_j^N
            n = 2 * N
            need(factorial(n) // factorial(N) >= N**N, "(2N)!/N! >= N^N")
            if N <= 16:
                for _ in range(20):
                    p = [rng.randint(-9, 9) for _ in range(n + 1)]
                    need(norm(b, deriv(p, n)) <= factorial(n) * norm(b, p), f"{name}: (e) M_n(q, n) <= n!")
                need(norm(b, deriv(mono, n)) == factorial(n) * norm(b, mono), f"{name}: (e) equality for z^n")
        # (f) degrees 4^(j+1) - 1
        for j in range(2, 4):
            n = 4 ** (j + 1) - 1
            for k in range(1, 6):
                need(b[n] == 1 and b[n - k] == 1, f"{name}: (f) weights 1")
                mono = [0] * n + [1]
                need(norm(b, deriv(mono, k)) == math.perm(n, k) and math.perm(n, k) * 2**k >= n**k, f"{name}: (f)")
    print(f"1. Theorem 1 (a) to (f) from the definition of the weights, four functions w, degrees up to {top} (whole numbers).")


def m_exact(b: list[int], n: int, k: int) -> Fraction:
    """M_n(q, k) for a weighted sum of moduli: the largest of ||(z^j)^(k)|| / ||z^j||, k <= j <= n (the unit ball of P_n is the
    hull of the multiples of the monomials, and the norm of a derivative is convex)."""
    return max(Fraction(math.perm(j, k) * b[j - k], b[j]) for j in range(k, n + 1))


def part2() -> None:
    # Remark 1: bounded w gives V. Markov's inequality with s = 1 and M = 2
    b = weights(W["2 for n >= 4, else 1 (bounded)"], 128)
    for n in range(1, 129, 7):
        for k in range(1, n + 1, max(1, n // 6)):
            need(m_exact(b, n, k) <= 2**k * math.perm(n, k), f"Remark 1: n = {n}, k = {k}")
    # that the maximum over monomials is M_n(q, k): polynomials with whole coefficients never exceed it
    b = weights(W["n"], 32)
    for _ in range(300):
        n = rng.randint(1, 32)
        k = rng.randint(1, n)
        p = [rng.randint(-9, 9) for _ in range(n + 1)]
        if any(p):
            need(norm(b, deriv(p, k)) <= m_exact(b, n, k) * norm(b, p), "M_n(q, k) is reached at a monomial")
    # (e): the quotient of the two sides of (KL), and of the second inequality, grows with j (logarithms, floating point)
    rows = []
    for name in ("1 + floor(log_4 n)", "n"):
        w = W[name]
        quotients = []
        for j in range(1, 6):
            N = 4**j
            n = 2 * N
            lb = [0.0] * (n + 1)
            for i in range(1, j + 1):
                for k in range(4**i, 2 * 4**i + 1):
                    lb[k] = (2 * 4**i - k) * math.log(w(4**i))
            def lm(k: int) -> float:
                return max(math.lgamma(t + 1) - math.lgamma(t - k + 1) + lb[t - k] - lb[t] for t in range(k, n + 1))
            a = math.log(N) / math.log(n)
            lhs = lm(N) / N
            rhs = (1 - a) * lm(1) + a * lm(n) / n
            need(abs(lm(n) - math.lgamma(n + 1)) < 1e-6 * n, "M_n(q, n) = n! for n = 2N")
            need(lm(1) <= math.log(n * w(n)) + 1e-9, "M_n(q, 1) <= n w(n)")
            quotients.append(math.exp(lhs - rhs))
            # the second inequality with a = 1, m' = 1: left / right, N-th root
            second = math.exp((lm(N) - math.lgamma(N + 1) - N * math.log(2)) / N)
            need(second >= w(N) / 2 - 1e-9, "second inequality of (e)")
        need(all(x < y for x, y in zip(quotients, quotients[1:])), f"(e): the quotient grows, w = {name}")
        rows.append(f"w = {name}: " + ", ".join(f"{x:.2f}" for x in quotients))
    print("2. Remark 1 for a bounded w (whole numbers); (floating point) left side of (KL) divided by the right side with C = 1, for j = 1 to 5: " + "; ".join(rows) + ".")


# Theorem 3 -------------------------------------------------------------------------------------------------------------

def part3() -> None:
    # (a) the basis T_0 = 1, T_n = z^(n-1) (z - n): the coefficient c_n of a monic polynomial of degree n is 1
    for _ in range(200):
        n = rng.randint(1, 12)
        p = [Fraction(rng.randint(-9, 9)) for _ in range(n)] + [Fraction(1)]
        rest, coords = p[:], [Fraction(0)] * (n + 1)
        for d in range(n, -1, -1):
            coords[d] = rest[d]
            if d >= 1:
                rest[d - 1] += d * coords[d]  # subtract c_d (z^d - d z^(d-1))
            rest[d] = Fraction(0)
        back = [Fraction(0)] * (n + 1)
        for d, c in enumerate(coords):
            back[d] += c
            if d >= 1:
                back[d - 1] -= d * c
        need(back == p and coords[n] == 1 and sum(abs(c) for c in coords) >= 1, "Theorem 3 (a): c_n = 1")
        need((sum(abs(c) for c in coords) == 1) == all(c == 0 for c in coords[:n]), "Theorem 3 (a): equality only for T_n")
    s = [Fraction(1)]
    for n in range(1, 30):
        s.append(n * s[-1])
    need(all(s[n] == factorial(n) for n in range(30)) and factorial(25) > 10**25, "moments n!")
    # Remark 5: at 0, T_n(0) = 0 for n >= 2 and T_1(0) = -1
    # (b) the numbers
    a = Fraction(7, 10)
    need(27 * a**4 / 256 == Fraction(64827, 2560000) and (1 - a) ** 3 == Fraction(69120, 2560000), "g(7/10)^3 and (3/10)^3")
    need((Fraction(2, 3) + Fraction(1, 2)) / (Fraction(2, 3) + 1) == a, "(s + 1/2)/(s + 1) at s = 2/3")
    print("3. Theorem 3 (a): the coefficient of T_n, the moments n!; (b): 7/10, 64827/2560000 and 69120/2560000 (fractions).")


def part4() -> None:
    mp.mp.dps = 30
    # the arcsine law on [0, 1]: moments, and the Chebyshev polynomials of [0, 1] have mean 0
    def moment(s):
        return mp.quad(lambda u: mp.sin(u / 2) ** (2 * s), [0, mp.pi]) / mp.pi  # t = sin^2(u/2)

    for s in (mp.mpf(2) / 3, mp.mpf(5) / 3, 1, 2, mp.mpf("0.3")):
        need(abs(moment(s) - mp.gamma(s + mp.mpf(1) / 2) / (mp.sqrt(mp.pi) * mp.gamma(s + 1))) < mp.mpf(10) ** -20, "moments of the arcsine law")
    ratio = moment(mp.mpf(5) / 3) / moment(mp.mpf(2) / 3)
    need(abs(ratio - mp.mpf(7) / 10) < mp.mpf(10) ** -20, "a = 7/10 from the arcsine law")
    for l in range(1, 7):
        need(abs(mp.quad(lambda u: mp.cos(l * u), [0, mp.pi])) < mp.mpf(10) ** -20, "Chebyshev polynomials of [0, 1] have mean 0")
    # a*: g(a) = 1 - a
    g = lambda x: (3 * x / 4) * (x / 4) ** (mp.mpf(1) / 3)
    astar = mp.findroot(lambda x: g(x) - (1 - x), mp.mpf("0.7"))
    need(abs(astar - mp.mpf(7) / 10) > mp.mpf("0.001"), "a* is not 7/10")
    # the maximum of t^(1/3) |t - a| over [0, 1] from the definition, on a grid, for real and complex a
    ts = np.linspace(0, 1, 200001)
    cube = np.cbrt(ts)
    def height(a: complex) -> float:
        return float(np.max(cube * np.abs(ts - a)))
    best = height(float(astar))
    need(abs(best - float(1 - astar)) < 1e-9, "the maximum at a* is 1 - a*")
    for a in np.linspace(-0.5, 1.5, 2001):
        need(height(a) >= best - 1e-9, "a* is the best real a")
        need(abs(height(a) - max(float(g(a)) if a > 0 else 0.0, abs(1 - a), 0.0)) < 1e-6 if 0 < a < 1 else True, "the maximum is max(g(a), 1 - a)")
    for _ in range(4000):
        a = complex(float(astar) + nrng.normal(scale=0.2), nrng.normal(scale=0.2))
        need(height(a) >= best - 1e-9, "a* is the best complex a")
    # T_4 = z (z^3 - a*) on the star: no polynomial z^4 + lower terms near it has a smaller maximum (a convex problem, so this is
    # a test of the least value), and T_3 = z^3 - 1/2, T_1 = z
    v = cmath.exp(2j * cmath.pi / 3)
    rad = np.linspace(0, 1, 4001)
    S = np.concatenate([rad, v * rad, v * v * rad])
    def peak(coeffs: np.ndarray) -> float:
        val = np.zeros_like(S)
        for c in coeffs[::-1]:
            val = val * S + c
        return float(np.max(np.abs(val)))
    for base in ([0, -float(astar), 0, 0, 1], [-0.5, 0, 0, 1], [0, 1]):
        base = np.array(base, dtype=complex)
        ref = peak(base)
        worse = 0
        for _ in range(3000):
            d = nrng.normal(size=len(base) - 1) + 1j * nrng.normal(size=len(base) - 1)
            trial = base.copy()
            trial[:-1] += rng.choice([1e-1, 1e-2, 1e-3]) * d / np.linalg.norm(d)
            worse += peak(trial) >= ref - 1e-9
        need(worse == 3000, f"Chebyshev polynomial of degree {len(base) - 1} of the star")
    print(f"4. (floating point) Theorem 3 (b): a* = {mp.nstr(astar, 12)}, least maximum {mp.nstr(1 - astar, 12)}; the arcsine law gives 0.7; "
          "no nearby polynomial has a smaller maximum on the star for degrees 1, 3, 4.")


# Theorem 2 -------------------------------------------------------------------------------------------------------------

CIRCLE = np.exp(2j * np.pi * np.arange(720) / 720)
E_POINTS = np.concatenate([CIRCLE, [2.0]])  # the maximum on the disc is on the circle


def sup_e(p: np.ndarray) -> float:
    return float(np.max(np.abs(np.polynomial.polynomial.polyval(E_POINTS, p))))


def q_norm(p: np.ndarray, m: float) -> float:
    total, d, k = 0.0, p.astype(complex), 0
    while len(d):
        total += sup_e(d) * math.exp(-m * math.lgamma(k + 1))
        d = np.polynomial.polynomial.polyder(d) if len(d) > 1 else d[:0]
        k += 1
    return total


def part5() -> None:
    for m in (1.5, 2.0, 3.0):
        for _ in range(60):
            n = int(nrng.integers(1, 12))
            p = nrng.normal(size=n + 1) + 1j * nrng.normal(size=n + 1)
            need(q_norm(np.polynomial.polynomial.polyder(p), m) <= n**m * q_norm(p, m) * (1 + 1e-9), "Theorem 2 (a)")
    # (b): q(P^s)^(1/s) tends to ||P||_E, for P = (z - 2) z^2 and P = z^2 + 1. Integer coefficients, and the maxima
    # taken with 40 digits on 120 points of the circle and the point 2 (doubles lose everything at s = 40)
    rows = []
    mp.mp.dps = 40
    pts = [mp.expjpi(mp.mpf(2 * j) / 120) for j in range(120)] + [mp.mpf(2)]
    def sup_mp(c: list[int]) -> mp.mpf:
        return max(abs(mp.polyval(c[::-1], z)) for z in pts)
    def q_mp(c: list[int]) -> mp.mpf:
        total, k = mp.mpf(0), 0
        while c:
            total += sup_mp(c) / mp.factorial(k) ** 2
            c = [j * a for j, a in enumerate(c)][1:]
            k += 1
        return total
    for p in ([0, 0, -2, 1], [1, 0, 1]):
        base = sup_mp(p)
        vals = []
        power = [1]
        for s in range(1, 41):
            nxt = [0] * (len(power) + len(p) - 1)
            for i, a in enumerate(power):
                for j, b in enumerate(p):
                    nxt[i + j] += a * b
            power = nxt
            if s in (1, 5, 10, 20, 40):
                vals.append(q_mp(power) ** (mp.mpf(1) / s))
        need(all(x >= base for x in vals) and all(x > y for x, y in zip(vals, vals[1:])) and vals[-1] < 1.6 * base, "Theorem 2 (b)")
        rows.append(f"||P||_E = {mp.nstr(base, 5)}: " + ", ".join(mp.nstr(x, 5) for x in vals))
    # the set D u {2}: ||(z - 2) z^(n-1)||_E <= 3, the value at 2 + r, and the limit 2 + r
    for n in (2, 5, 30, 200):
        p = np.zeros(n + 1, dtype=complex)
        p[n], p[n - 1] = 1, -2
        need(sup_e(p) <= 3 + 1e-9, "||P||_E <= 3")
        for r in (0.01, 0.5, 3.0):
            val = abs(np.polynomial.polynomial.polyval(2 + r, p))
            need(abs(val - r * (2 + r) ** (n - 1)) <= 1e-9 * val, "P(2 + r)")
    for r in (0.01, 0.5):
        need(abs(math.exp((math.log(r) + 3999 * math.log(2 + r) - math.log(3)) / 4000) - (2 + r)) < 0.01 * (2 + r), "the limit 2 + r")
    # (d): the elementary inequalities
    for _ in range(3000):
        s = rng.uniform(1, 6)
        xs = [rng.uniform(0, 3) for _ in range(rng.randint(1, 8))]
        need(sum(x**s for x in xs) <= sum(xs) ** s * (1 + 1e-12), "sum x^s <= (sum x)^s")
        alpha, A = rng.uniform(0.05, 3), rng.uniform(0.1, 5)
        n = rng.randint(1, 60)
        k = rng.randint(1, n)
        r = (k / n) ** (1 / alpha)
        left = -k * math.log(r) + n * A * r**alpha
        right = A * k + (k * math.log(n) - math.lgamma(k + 1)) / alpha
        need(left <= right + 1e-9, "r^(-k) exp(n A r^alpha) <= e^(Ak) (n^k/k!)^(1/alpha)")
        big = rng.uniform(1, 50)
        need(math.log(big) <= big**alpha / alpha, "log r <= r^alpha / alpha")
        x = rng.uniform(0, 1)
        need(math.exp(A * x) <= 1 + (math.exp(A) - 1) * x + 1e-12, "e^(Ax) <= 1 + (e^A - 1) x")
    # V. Markov's inequality gives the bound of phi, on the maximum norm of the disc (M = 1, s = 1): phi(D, r) = 1 + r <= e^r
    # Taylor's formula and the mean over a circle, for a random polynomial
    for _ in range(100):
        n = int(nrng.integers(1, 10))
        p = nrng.normal(size=n + 1) + 1j * nrng.normal(size=n + 1)
        k = int(nrng.integers(0, n + 1))
        r = float(nrng.uniform(0.2, 2))
        z = complex(nrng.normal(), nrng.normal())
        us = 2 * np.pi * np.arange(64) / 64
        mean = np.mean(np.exp(-1j * k * us) * np.polynomial.polynomial.polyval(z + r * np.exp(1j * us), p)) / r**k
        dk = p.copy()
        for _ in range(k):
            dk = np.polynomial.polynomial.polyder(dk)
        need(abs(mean - np.polynomial.polynomial.polyval(z, dk) / math.factorial(k)) < 1e-8 * (1 + abs(mean)), "P^(k)/k! as a mean")
    print("5. (floating point) Theorem 2 (a) for m = 1.5, 2, 3; (b) q(P^s)^(1/s) for s = 1, 5, 10, 20, 40 and m = 2: " + "; ".join(rows)
          + "; the polynomial (z - 2) z^(n-1); the inequalities used in (d).")


# Theorem 4 -------------------------------------------------------------------------------------------------------------

def part6() -> None:
    mp.mp.dps = 30
    G = mp.catalan
    J = mp.quad(lambda u: mp.log(2 * max(abs(mp.cos(u)), abs(mp.sin(u)))), mp.linspace(0, mp.pi, 9)) / mp.pi
    need(abs(J - 2 * G / mp.pi) < mp.mpf(10) ** -15, "J = 2G/pi")
    I = mp.quad(lambda u: mp.log(mp.cos(u)), [0, mp.pi / 4])
    need(abs(I + mp.pi / 4 * mp.log(2) - G / 2) < mp.mpf(10) ** -20, "I + (pi/4) log 2 = G/2")
    bound = mp.e ** (-2 * G / mp.pi)
    need(mp.mpf("0.558") < bound < mp.mpf("0.5582"), "exp(-2G/pi)")
    # C_inf: the largest H over max(|z_1|, |z_2|) = 1
    top_e, top_b = 0.0, 0.0
    for _ in range(200000):
        z1 = cmath.exp(1j * rng.uniform(0, 2 * math.pi))
        z2 = rng.uniform(0, 1) ** 0.3 * cmath.exp(1j * rng.uniform(0, 2 * math.pi))
        top_e = max(top_e, abs(z1 + z2), abs(z1 - z2))
        top_b = max(top_b, math.sqrt(abs(z1) ** 2 + abs(z2) ** 2))
    need(1.99 < top_e <= 2 + 1e-12 and 1.41 < top_b <= math.sqrt(2) + 1e-12, "the largest H on the unit polydisc boundary")
    # points of E: z = ((w1 + w2)/2, (w1 - w2)/2) with |w1|, |w2| <= 1; a homogeneous polynomial has its maximum for |w1| = |w2| = 1,
    # and by homogeneity w1 = 1 is enough
    th = 2 * np.pi * np.arange(512) / 512
    Z1, Z2 = (1 + np.exp(1j * th)) / 2, (1 - np.exp(1j * th)) / 2
    need(float(np.max(np.abs(Z1))) <= 1 + 1e-12 and float(np.max(np.abs(Z2))) <= 1 + 1e-12, "|z_k| <= 1 on E")
    def sup_hom(coeffs: np.ndarray, n: int) -> float:
        """Maximum on E of sum coeffs[i] z_1^(n-i) z_2^i."""
        val = sum(c * Z1 ** (n - i) * Z2**i for i, c in enumerate(coeffs))
        return float(np.max(np.abs(val)))
    low = float(bound)
    rows = []
    for n in range(1, 7):
        least = 9.0
        for b in range(0, n + 1):  # the monomial z_1^(n-b) z_2^b plus monomials with a larger power of z_2
            free = n - b
            def f(x: np.ndarray) -> float:
                c = np.zeros(n + 1, dtype=complex)
                c[b] = 1
                c[b + 1:] = x[:free] + 1j * x[free:]
                return sup_hom(c, n)
            x, fx, step = np.zeros(2 * free), f(np.zeros(2 * free)), 0.5
            for _ in range(60):
                if free == 0:
                    break
                moved = False
                for _ in range(12 * free):
                    d = nrng.normal(size=2 * free)
                    y = x + step * d / np.linalg.norm(d)
                    fy = f(y)
                    need(fy >= low**n - 1e-9, "Jensen's bound on a competitor")
                    if fy < fx - 1e-13:
                        x, fx, moved = y, fy, True
                if not moved:
                    step /= 1.7
                    if step < 1e-7:
                        break
            need(fx >= low**n - 1e-9, "Jensen's bound at the best competitor found")
            least = min(least, fx ** (1 / n))
        rows.append(f"{least:.4f}")
    # t* = 1: a homogeneous competitor of z_k^n has the value 1 at the unit vector e_k, which lies in E and in B
    need(max(abs(1 + 0), abs(1 - 0)) <= 1, "e_1 is in E")
    # t(B) <= 2^(-1/2): the largest |z_1 z_2| on the ball is 1/2
    top = 0.0
    for _ in range(200000):
        a = rng.uniform(0, math.pi / 2)
        top = max(top, math.cos(a) * math.sin(a))
    need(0.4999 < top <= 0.5 + 1e-12, "max |z_1 z_2| on the ball")
    print(f"6. (floating point) Theorem 4: J = 2G/pi = {mp.nstr(J, 10)}, exp(-J) = {mp.nstr(bound, 8)}; largest H on max|z_k| = 1: {top_e:.4f} and {top_b:.4f};")
    print("   least ||Q||_E^(1/n) found over the monomials of degree n = 1 to 6 (upper bounds of the least values, all >= exp(-J)): " + ", ".join(rows) + ".")


def part7() -> None:
    # section 0: the two forms of phi (degree at most n, exact degree) agree; here on the maximum norm of the unit disc,
    # where sup |P(z + zeta)| <= (1 + r)^n ||P|| (Bernstein-Walsh) with equality for z^n
    for _ in range(300):
        n = int(nrng.integers(1, 9))
        p = nrng.normal(size=n + 1) + 1j * nrng.normal(size=n + 1)
        r = float(nrng.uniform(0, 3))
        base = float(np.max(np.abs(np.polynomial.polynomial.polyval(CIRCLE, p))))
        moved = float(np.max(np.abs(np.polynomial.polynomial.polyval((1 + r) * CIRCLE, p))))
        need(moved <= (1 + r) ** n * base * (1 + 1e-9), "phi(D, r) <= 1 + r")
    print("7. (floating point) phi(D, r) = 1 + r on random polynomials, so phi(D, r)/r does not increase for the disc.")


def main() -> int:
    part1()
    part2()
    part3()
    part4()
    part5()
    part6()
    part7()
    print(f"{CHECKS} checks")
    if FAILED:
        print("FAIL: " + "; ".join(sorted(set(FAILED))[:12]))
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
