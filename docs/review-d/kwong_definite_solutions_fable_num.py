#!/usr/bin/env python3
"""Reviewer's own numerical checks of PROOF.md, sections 6 to 12 (account D, model claude-fable-5-2).

High precision floating point (mpmath): this is evidence that the formulas are right, not proof.  Part N is exact (fractions).
The functions f_l come from the definition (7.1).  Imports nothing from problems/; part T uses the reviewer's own
kwong_definite_solutions_fable_chain.py (same folder) for the bounds.  Prints a count of checks; exits 1 if any check fails.

    uv run --no-sync python kwong_definite_solutions_fable_num.py

Parts
  N  (6.1) at t = t_3 = 8 and t = t_4 = 4: det[f(x_i - y_j)] > 0 for increasing x and y, exact; negative examples above t_n
  O  the engine: f_l^(m)(x) by a series in theta/r against direct integration of (7.1); f_0 = (sinh a / a) f_t; (7.2)
  P  (7.3), (7.4), Lemma 1 with (8.0), (a), (b), (c), and (8.1), at points with rational T
  Q  Lemma 3 at the stages l = 1, 2, 3 for k <= 2l + 2; what happens at k = 2l + 3
  R  Schoenberg's theorem as quoted: minors of cos^(2l)(theta/2) of order <= 2l + 2, and of order 2l + 3
  S  x = 0: the largest eigenvalue of J(r) against r at r_15 (section 13), and the bounds of section 12 for n = 100
  T  the bounds (11.1) of my own recursion against the true alpha_k and b_k for n = 15
"""
from __future__ import annotations

import os
import random
import sys
import time
from fractions import Fraction as Fr
from math import comb

import mpmath as mp

CHECKS = 0
FAILED: list[str] = []
T0 = time.time()


def ok(cond: bool, label: str) -> bool:
    global CHECKS
    CHECKS += 1
    if not cond:
        FAILED.append(label)
        print("  FAIL:", label)
    return bool(cond)


def stamp(name: str) -> None:
    print(f"[{time.time() - T0:6.1f} s] {name}: {CHECKS} checks so far, {len(FAILED)} failed", flush=True)


def close(a, b, tol) -> bool:
    return abs(a - b) <= tol * (1 + abs(a) + abs(b))


# ----------------------------------------------------------------------------- derivatives of f_* = 1/(1 + cosh x)
_POLYS: list[list[Fr]] = [[Fr(1, 2), Fr(0), Fr(-1, 2)]]  # f_* = (1 - T^2)/2, T = tanh(x/2), dT/dx = (1 - T^2)/2


def star_polys(top: int) -> list[list[Fr]]:
    while len(_POLYS) <= top:
        p = _POLYS[-1]
        new = [Fr(0)] * (len(p) + 1)
        for k in range(1, len(p)):
            new[k - 1] += k * p[k] / 2
            new[k + 1] -= k * p[k] / 2
        _POLYS.append(new)
    return _POLYS


_EXACT: dict[Fr, list[Fr]] = {}


def star_derivs(t: Fr, top: int) -> list[mp.mpf]:
    """f_*^(q)(x), q = 0..top, at the point with tanh(x/2) = t (a fraction): exact, then rounded."""
    have = _EXACT.setdefault(t, [])
    if len(have) <= top:
        if t == 0:  # f_*^(2j-2)(0) = (4^j - 1) B_2j / j
            for q in range(len(have), top + 1):
                if q % 2:
                    have.append(Fr(0))
                else:
                    j = q // 2 + 1
                    num, den = mp.bernfrac(2 * j)
                    have.append(Fr((4**j - 1) * int(num), int(den) * j))
        else:
            for p in star_polys(top)[len(have): top + 1]:
                acc = Fr(0)
                for cf in reversed(p):
                    acc = acc * t + cf
                have.append(acc)
    rounded = _ROUNDED.setdefault((t, mp.mp.dps), [])
    for v in have[len(rounded): top + 1]:
        rounded.append(mp.mpf(v.numerator) / v.denominator)
    return rounded[: top + 1]


_ROUNDED: dict[tuple[Fr, int], list[mp.mpf]] = {}


def phi(p: int, z) -> mp.mpf:
    """integral of s^p cos(z s) over 0 <= s <= 1 = sum of (-1)^k z^(2k) / ((2k)! (p + 2k + 1))."""
    if z == 0:
        return mp.mpf(1) / (p + 1)
    total, term, k = mp.mpf(0), mp.mpf(1), 0
    z2 = z * z
    while True:
        piece = term / (p + 2 * k + 1)
        total += piece
        if k > abs(z) and abs(piece) < mp.mpf(10) ** (-mp.mp.dps - 5):
            return total
        k += 1
        term = -term * z2 / ((2 * k - 1) * (2 * k))


def theta_weights(l: int, top: int) -> list[mp.mpf]:
    """w[p] = (integral of g_l(theta) theta^p over [-pi, pi]) / pi^p for even p, g_l = C_l cos^(2l)(theta/2) with integral 1.
    cos^(2l)(theta/2) = 4^(-l) sum over j of C(2l, l + j) cos(j theta)."""
    old = mp.mp.dps
    mp.mp.dps = old + int(1.4 * l) + 10  # the sum over k in phi loses about l pi / 2.3 digits
    out = []
    for p in range(0, top + 1, 2):
        s = comb(2 * l, l) * phi(p, 0) + 2 * sum(comb(2 * l, l + j) * phi(p, j * mp.pi) for j in range(1, l + 1))
        out.append(s / comb(2 * l, l))
    mp.mp.dps = old
    return [+x for x in out]


def stage_derivs(l, r, t: Fr, top: int) -> list[mp.mpf]:
    """f_l^(m)(x), m = 0..top, at tanh(x/2) = t, from (7.1): f_l(x) = integral of g_l(theta) f_*(x + theta/r), by Taylor's series of
    f_* at x (radius of convergence >= pi > pi/r).  l = None is the stage infinity."""
    if l is None:
        return star_derivs(t, top)
    a = mp.pi / r
    eps = mp.mpf(10) ** (-mp.mp.dps - 8)
    pmax = 40
    while True:
        star = star_derivs(t, top + pmax)
        w = theta_weights(l, pmax)
        out, done = [], True
        for m in range(top + 1):
            total, fact = mp.mpf(0), mp.mpf(1)
            small = 0
            for i, p in enumerate(range(0, pmax + 1, 2)):
                if p:
                    fact = fact * a * a / ((p - 1) * p)
                piece = star[m + p] * fact * w[i]
                total += piece
                small = small + 1 if abs(piece) <= eps * abs(total) else 0
            if small < 3:
                done = False
                break
            out.append(total)
        if done:
            return out
        pmax *= 2
        if pmax > 6000:
            raise RuntimeError("the series does not converge")


def direct_derivs(l: int, r, x, top: int) -> list[mp.mpf]:
    """The same numbers by numerical integration of (7.1), derivative under the integral."""
    c = mp.mpf(4) ** l / (2 * mp.pi * comb(2 * l, l))
    polys = star_polys(top)
    out = []
    for m in range(top + 1):
        def integrand(theta, m=m):
            tt = mp.tanh((x + theta / r) / 2)
            return c * mp.cos(theta / 2) ** (2 * l) * mp.polyval([mp.mpf(cf.numerator) / cf.denominator for cf in reversed(polys[m])], tt)
        out.append(mp.quad(integrand, mp.linspace(-mp.pi, mp.pi, 9)))
    return out


def closed_derivs(c, x, top: int) -> list[mp.mpf]:
    """f^(m)(x) for f = 1/(cosh x + c), from (cosh x + c) f = 1."""
    ch, sh = mp.cosh(x), mp.sinh(x)
    f = [1 / (ch + c)]
    for k in range(1, top + 1):
        f.append(-sum(comb(k, j) * (ch if j % 2 == 0 else sh) * f[k - j] for j in range(1, k + 1)) / (ch + c))
    return f


# ----------------------------------------------------------------------------- the functional L and what belongs to it
class Stage:
    """Everything of PROOF.md, section 7, for one function F and one point x, from the numbers F^(m)(x), m = 0..2K+2."""

    def __init__(self, d: list[mp.mpf], big_k: int):
        self.k = big_k
        assert len(d) >= 2 * big_k + 3
        i = mp.mpc(0, 1)
        self.mom = [(-i) ** m * d[m] for m in range(len(d))]  # L(w^m) = (-i)^m F^(m)(x)
        self.w = [mp.mpf(1)]
        self.s = [mp.mpf(0)]
        self.sprime = [mp.mpf(0)]
        self.p: list[list] = [[mp.mpc(1)]]
        self.pprime: list[list] = [[mp.mpc(0)]]
        for k in range(1, big_k + 2):
            h = mp.matrix(k, k)
            h1 = mp.matrix(k, k)
            h2 = mp.matrix(k, k)
            for a in range(k):
                for b in range(k):
                    h[a, b] = self.mom[a + b]
                    h1[a, b] = i * self.mom[a + b + 1]      # dL(q)/dx = L(i w q)
                    h2[a, b] = -self.mom[a + b + 2]
            det = mp.det(h)
            self.w.append(mp.re(det))
            self.imag = abs(mp.im(det)) / abs(det)
            inv = mp.inverse(h)
            m1 = inv * h1
            self.s.append(-mp.re(sum(m1[a, a] for a in range(k))))                      # S_k = -(log W_k)'
            m2 = inv * h2
            self.sprime.append(-mp.re(sum(m2[a, a] for a in range(k)) - sum((m1 * m1)[a, a] for a in range(k))))  # S_k'
            # monic orthogonal polynomial of degree k: sum of c_a L(w^(a+b)) = -L(w^(k+b)), b < k
            rhs = mp.matrix([-self.mom[k + b] for b in range(k)])
            cf = inv * rhs
            self.p.append([cf[a] for a in range(k)] + [mp.mpc(1)])
            rhs1 = mp.matrix([-i * self.mom[k + b + 1] for b in range(k)])
            cf1 = inv * (rhs1 - h1 * cf)
            self.pprime.append([cf1[a] for a in range(k)] + [mp.mpc(0)])
        self.alpha = [self.s[k + 1] - self.s[k] for k in range(big_k + 1)]
        self.b = [mp.mpf(0)] + [self.w[k + 1] * self.w[k - 1] / self.w[k] ** 2 for k in range(1, big_k + 1)]

    def value(self, k: int, z, prime: bool = False):
        return mp.polyval(list(reversed((self.pprime if prime else self.p)[k])), z)


def chebyshev(mom: list, count: int) -> tuple[list, list]:
    """Recursion coefficients from moments (Chebyshev's algorithm): p_(k+1) = (w - a_k) p_k - b_k p_(k-1), k < count."""
    sig_old = [mp.mpc(0)] * len(mom)
    sig = list(mom)
    a = [sig[1] / sig[0]]
    b = [mp.mpf(0)]
    for k in range(1, count):
        new = [mp.mpc(0)] * len(mom)
        for j in range(k, len(mom) - k):
            new[j] = sig[j + 1] - a[k - 1] * sig[j] - b[k - 1] * sig_old[j]
        b.append(new[k] / sig[k - 1])
        a.append(new[k + 1] / new[k] - sig[k] / sig[k - 1])
        sig_old, sig = sig, new
    return a, b


# ----------------------------------------------------------------------------- part N: (6.1), exact
def part_n() -> None:
    rng = random.Random(3)

    def kernel_det(c: Fr, ex: list[Fr], ey: list[Fr]) -> Fr:
        # f(x - y) = 1/(cosh(x - y) + c) with e^x, e^y rational
        m = [[1 / ((a / b + b / a) / 2 + c) for b in ey] for a in ex]
        n, d = len(m), Fr(1)
        for k in range(n):
            piv = next((i for i in range(k, n) if m[i][k] != 0), None)
            if piv is None:
                return Fr(0)
            if piv != k:
                m[k], m[piv], d = m[piv], m[k], -d
            d *= m[k][k]
            for i in range(k + 1, n):
                f = m[i][k] / m[k][k]
                m[i] = [u - f * v for u, v in zip(m[i], m[k])]
        return d

    def sample(n: int, kind: int) -> list[Fr]:
        if kind == 0:
            vals = {Fr(rng.randint(1, 10**5), 10**3) for _ in range(n)}
        elif kind == 1:
            vals = {1 + Fr(rng.randint(1, 10**4), 10**6) for _ in range(n)}
        else:
            vals = {Fr(2) ** rng.randint(-12, 12) * Fr(rng.randint(95, 105), 100) for _ in range(n)}
        return sorted(vals)

    for n, c in ((3, Fr(4)), (4, Fr(2))):
        worst = None
        for trial in range(400):
            r = rng.choice(range(1, n + 1))
            ex, ey = sample(r, trial % 3), sample(r, (trial // 3) % 3)
            if len(ex) < r or len(ey) < r:
                continue
            d = kernel_det(c, ex, ey)
            worst = d if worst is None else min(worst, d)
            if d <= 0:
                break
        ok(worst is not None and worst > 0, f"N: t = t_{n}: every minor det[f(x_i - y_j)] of order <= {n} tried is positive")
        # above t_n: a negative minor of order n with merged nodes
        nodes = [1 + Fr(i, 1000) for i in range(n)]
        ok(kernel_det(c + Fr(1, 100), nodes, nodes) < 0, f"N: t = t_{n} + 0.02: a negative minor of order {n}")
        ok(kernel_det(c, nodes, nodes) > 0, f"N: t = t_{n}: the same minor is positive")
    stamp("N ((6.1), exact)")


# ----------------------------------------------------------------------------- part O: the engine
def part_o() -> None:
    mp.mp.dps = 40
    for l, r, t in ((1, mp.mpf("1.7"), Fr(1, 3)), (2, mp.mpf(5), Fr(3, 5)), (3, mp.mpf("12.0333"), Fr(0))):
        x = 2 * mp.atanh(mp.mpf(t.numerator) / t.denominator)
        a = stage_derivs(l, r, t, 8)
        b = direct_derivs(l, r, x, 8)
        ok(all(close(u, v, mp.mpf(10) ** -25) for u, v in zip(a, b)), f"O: series against direct integration of (7.1), l = {l}, r = {r}")
    for r, t in ((mp.mpf("1.6"), Fr(1, 2)), (mp.mpf(7), Fr(9, 10)), (mp.mpf(30), Fr(0))):
        x = 2 * mp.atanh(mp.mpf(t.numerator) / t.denominator)
        a = mp.pi / r
        f0 = stage_derivs(0, r, t, 10)
        ft = closed_derivs(mp.cosh(a), x, 10)
        ok(all(close(u, mp.sinh(a) / a * v, mp.mpf(10) ** -30) for u, v in zip(f0, ft)), f"O: f_0 = (sinh a / a) f_t, r = {r}")
        ok(not all(close(u, v, mp.mpf(10) ** -30) for u, v in zip(f0, ft)), f"O: wrong variant (f_0 = f_t without the factor) noticed, r = {r}")
        for l in (1, 2, 5):
            hi = stage_derivs(l, r, t, 12)
            lo = stage_derivs(l - 1, r, t, 10)
            ok(all(close(lo[m], hi[m] + hi[m + 2] / (l * r) ** 2, mp.mpf(10) ** -30) for m in range(11)), f"O: (7.2) for l = {l}, r = {r}")
            ok(not all(close(lo[m], hi[m] - hi[m + 2] / (l * r) ** 2, mp.mpf(10) ** -30) for m in range(11)), f"O: wrong variant of (7.2) (minus sign) noticed, l = {l}")
    stamp("O (the functions f_l)")


# ----------------------------------------------------------------------------- part P: (7.3), (7.4), Lemma 1, (8.1)
def part_p() -> None:
    mp.mp.dps = 60
    tol = mp.mpf(10) ** -28
    big_k = 5
    i = mp.mpc(0, 1)
    # (7.4)
    for t in (Fr(0), Fr(1, 4), Fr(7, 10)):
        st = Stage(stage_derivs(None, None, t, 2 * big_k + 4), big_k)
        tt = mp.mpf(t.numerator) / t.denominator
        ok(all(close(st.s[k], k * (k + 1) * tt / 2, tol) and close(st.b[k], k * (k + 1) * (1 - tt * tt) / 4, tol) for k in range(1, big_k + 1))
           and all(close(st.alpha[k], (k + 1) * tt, tol) for k in range(big_k + 1)), f"P: (7.4) at T = {t}")
    cases = [(1, mp.mpf("1.5225"), Fr(1, 3)), (1, mp.mpf("2.4"), Fr(3, 5)), (2, mp.mpf(4), Fr(1, 7)), (3, mp.mpf("12.0333"), Fr(1, 2)), (1, mp.mpf(6), Fr(9, 10)), (2, mp.mpf(3), Fr(0))]
    for l, r, t in cases:
        rho = l * r
        st = Stage(stage_derivs(l, r, t, 2 * big_k + 4), big_k)
        new = Stage(stage_derivs(l - 1, r, t, 2 * big_k + 4), big_k)
        tag = f"l = {l}, r = {r}, T = {t}"
        ok(st.imag < tol and all(w > 0 for w in st.w), f"P: W_k real and positive, {tag}")
        # (7.3)
        ok(all(close(st.sprime[k], st.b[k], tol) for k in range(1, big_k + 1)), f"P: (7.3) b_k = S_k', {tag}")
        z = mp.mpc("0.7", "-1.3")
        ok(all(close(st.value(k + 1, z), (z - i * st.alpha[k]) * st.value(k, z) - st.b[k] * (st.value(k - 1, z) if k else 0), tol) for k in range(big_k)), f"P: (7.3) recursion, {tag}")
        ok(all(close(st.value(k, z, prime=True), -i * st.b[k] * st.value(k - 1, z), tol) for k in range(1, big_k + 1)), f"P: (7.3) dp_k/dx = -i b_k p_(k-1), {tag}")
        ok(all(close(mp.conj(st.value(k, rho)), (-1) ** k * st.value(k, -rho), tol) for k in range(big_k + 1)), f"P: conj p_k(w) = (-1)^k p_k(-w), {tag}")
        # Lemma 1
        rr = [st.value(k + 1, rho) / st.value(k, rho) for k in range(big_k)]
        big_r = [mp.re(v) for v in rr]
        tau = [-mp.im(v) / mp.re(v) for v in rr]
        e = [rho - v for v in big_r]
        ok(all(v > 0 for v in big_r), f"P: R_k > 0, {tag}")
        ok(all(close(new.w[k], rho ** (-2 * k - 1) * st.w[k] * abs(st.value(k, rho)) ** 2 * big_r[k], tol) for k in range(big_k)), f"P: Lemma 1, W_k^new, {tag}")
        ok(not all(close(new.w[k], rho ** (-2 * k) * st.w[k] * abs(st.value(k, rho)) ** 2 * big_r[k], tol) for k in range(big_k)), f"P: wrong variant (power -2k) noticed, {tag}")
        ok(all(close(e[k], st.b[k] / (big_r[k - 1] * (1 + tau[k - 1] ** 2)), tol) and close(big_r[k] * tau[k], st.alpha[k] + e[k] * tau[k - 1], tol) for k in range(1, big_k))
           and close(big_r[0] * tau[0], st.alpha[0], tol) and close(e[0], 0, tol), f"P: (8.0), {tag}")
        g = [mp.mpf(0)] + [e[k] * (tau[k - 1] + tau[k]) for k in range(1, big_k)]
        ok(all(close(new.s[k], st.s[k] - g[k], tol) for k in range(big_k)), f"P: Lemma 1 (a), {tag}")
        ok(all(close(new.alpha[k], big_r[k + 1] * tau[k] - e[k + 1] * tau[k + 1], tol) for k in range(big_k - 1)), f"P: Lemma 1 (b), {tag}")
        ok(all(close(new.b[k], st.b[k] * big_r[k + 1] * (1 + tau[k] ** 2) / (big_r[k - 1] * (1 + tau[k - 1] ** 2)), tol) for k in range(1, big_k - 1)), f"P: Lemma 1 (c), {tag}")
        # (8.1), for any l: R_k' = (alpha_k + 2 I_k) R_k - rho I_k, with r_k' from the derivatives of p_k
        for k in range(big_k):
            pk, pk1 = st.value(k, rho), st.value(k + 1, rho)
            dr = (st.value(k + 1, rho, prime=True) * pk - pk1 * st.value(k, rho, prime=True)) / pk**2
            im = mp.im(rr[k])
            ok(close(mp.re(dr), (st.alpha[k] + 2 * im) * big_r[k] - rho * im, tol), f"P: (8.1) for k = {k}, {tag}")
    stamp("P (sections 7 and 8)")


# ----------------------------------------------------------------------------- part Q: Lemma 3
def part_q() -> None:
    mp.mp.dps = 45
    slack = mp.mpf(10) ** -18
    seen_negative = {}
    for l in (1, 2, 3):
        top_k = 2 * l + 3  # one more than the lemma covers
        for r in (mp.mpf("1.5225"), mp.mpf("2.5"), mp.mpf(6), mp.mpf(20)):
            a = mp.pi / r
            good = True
            for t in (Fr(0), Fr(1, 50), Fr(1, 5), Fr(1, 2), Fr(4, 5), Fr(19, 20), Fr(99, 100)):
                tt = mp.mpf(t.numerator) / t.denominator
                x = 2 * mp.atanh(tt)
                st = Stage(stage_derivs(l, r, t, 2 * top_k + 4), top_k)
                kap = mp.sech(max(x - a, 0) / 2) ** 2
                for k in range(1, 2 * l + 3):
                    good &= st.w[k] > 0
                    good &= st.sprime[k] <= k * (k + 1) / mp.mpf(4) * kap + slack            # b_k = -(log W_k)'' <= kappa(x)
                    good &= st.s[k] <= (1 + a / 2) * k * (k + 1) * tt / 2 + slack
                    if k <= 2 * l + 1:
                        good &= st.sprime[k] > 0 and st.s[k] >= -slack
                for k in range(0, 2 * l + 1):
                    good &= abs(st.alpha[k]) <= (1 + a / 2) * (k + 1) * (k + 2) * tt / 2 + slack
                if st.w[2 * l + 3] < 0:
                    seen_negative[l] = (r, t)
            ok(bool(good), f"Q: Lemma 3 at the stage {l}, r = {r}, seven points")
    print("  W_(2l+3) < 0 seen (so the order 2l + 2 of Lemma 3 cannot be raised there):", {l: (str(v[0]), str(v[1])) for l, v in seen_negative.items()})
    # a wrong variant: the bound without the shift by a. (It holds at many points; for large x it fails, because there
    # b_k e^x tends to a limit that is larger at the stage l than at the stage infinity.)
    l, r = 1, mp.mpf("1.5225")
    noticed = []
    for t in (Fr(1, 2), Fr(9, 10), Fr(99, 100)):
        tt = mp.mpf(t.numerator) / t.denominator
        st = Stage(stage_derivs(l, r, t, 12), 4)
        noticed.append(any(st.sprime[k] > k * (k + 1) / mp.mpf(4) * (1 - tt * tt) * (1 + mp.mpf(10) ** -10) for k in range(1, 5)))
    print("  b_k <= k(k+1)/4 sech^2(x/2) (no shift by a) fails at T = 1/2, 9/10, 99/100:", noticed)
    ok(any(noticed), "Q: wrong variant (sech^2(x/2) without the shift a) noticed")
    stamp("Q (Lemma 3)")


# ----------------------------------------------------------------------------- part R: Schoenberg's theorem
def part_r() -> None:
    mp.mp.dps = 50
    rng = random.Random(5)

    def chi(l: int, u):
        return mp.cos(u / 2) ** (2 * l) if abs(u) < mp.pi else mp.mpf(0)

    def minor(l: int, zs, ys):
        m = [[chi(l, z - y) for y in ys] for z in zs]
        n, d = len(m), mp.mpf(1)
        for k in range(n):  # elimination with the largest pivot; a column of zeros gives 0
            piv = max(range(k, n), key=lambda i: abs(m[i][k]))
            if m[piv][k] == 0:
                return mp.mpf(0)
            if piv != k:
                m[k], m[piv], d = m[piv], m[k], -d
            d *= m[k][k]
            for i in range(k + 1, n):
                f = m[i][k] / m[k][k]
                m[i] = [u - f * v for u, v in zip(m[i], m[k])]
        return d

    for l in (1, 2):
        order = 2 * l + 2
        worst = mp.mpf(1)
        for trial in range(300):
            p = rng.randint(2, order)
            width = mp.mpf(rng.choice(("0.5", "2", "4", "7")))
            zs = sorted(mp.mpf(rng.random()) * width for _ in range(p))
            ys = sorted(mp.mpf(rng.random()) * width + mp.mpf(rng.uniform(-1, 1)) for _ in range(p))
            worst = min(worst, minor(l, zs, ys))
        ok(worst > -mp.mpf(10) ** -35, f"R: cos^{2 * l}(theta/2): all random minors of order <= {order} are >= 0 (least: {mp.nstr(worst, 3)})")
        # order 2l + 3: equally spaced nodes inside the support give a negative minor
        found = None
        for step in ("0.3", "0.5", "0.8", "1.0", "1.5"):
            zs = [mp.mpf(step) * j for j in range(order + 1)]
            d = minor(l, zs, zs)
            if d < -mp.mpf(10) ** -35:
                found = (step, d)
                break
        ok(found is not None, f"R: cos^{2 * l}(theta/2): a negative minor of order {order + 1} exists" + (f" (step {found[0]}: {mp.nstr(found[1], 3)})" if found else ""))
    stamp("R (Schoenberg's theorem)")


# ----------------------------------------------------------------------------- part S: x = 0
def jacobi_zero(l: int, r, count: int) -> list[mp.mpf]:
    """b_1, ..., b_count at the stage l and x = 0 (all alpha_k are 0 there)."""
    d = stage_derivs(l, r, Fr(0), 2 * count + 2)
    mom = [(-1) ** (m // 2) * d[m] if m % 2 == 0 else mp.mpf(0) for m in range(2 * count + 3)]
    a, b = chebyshev([mp.mpc(v) for v in mom], count + 1)
    assert all(abs(v) < mp.mpf(10) ** -30 for v in a)
    return [mp.re(v) for v in b[1:]]


def largest_eigenvalue(b: list[mp.mpf]) -> mp.mpf:
    """Of the matrix J with diagonal 0 and b_k^(1/2) next to it. The pivots of z - J are q_1 = z, q_(k+1) = z - b_k / q_k; the number
    of negative ones is the number of eigenvalues of J above z. Bisection."""
    def above(z) -> int:
        q, cnt = z, 0
        if q < 0:
            cnt += 1
        for bk in b:
            q = z - bk / (q if q != 0 else mp.mpf(10) ** -40)
            if q < 0:
                cnt += 1
        return cnt
    lo, hi = mp.mpf(0), 2 * mp.sqrt(max(b)) + 1
    assert above(hi) == 0 and above(lo) > 0
    for _ in range(90):
        mid = (lo + hi) / 2
        if above(mid) == 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def part_s() -> None:
    # r_15 from the stage 0 alone: t = 2 cosh(pi/r) and the first zero of W_15(0) (bisection on the sign of the pivots)
    mp.mp.dps = 120
    n = 15

    def stage0_positive(r) -> bool:
        c = mp.cosh(mp.pi / r)
        d = closed_derivs(c, mp.mpf(0), 2 * n)
        mom = [mp.mpc((-1) ** (m // 2) * d[m]) if m % 2 == 0 else mp.mpc(0) for m in range(2 * n + 1)]
        _, b = chebyshev(mom, n)
        return all(mp.re(v) > 0 for v in b[1:])  # b_k = W_(k+1) W_(k-1) / W_k^2 > 0 for k < n: W_1, ..., W_n > 0

    lo, hi = mp.mpf(11), mp.mpf(13)
    ok(not stage0_positive(lo) and stage0_positive(hi), "S: W_15^(0)(0) changes sign between r = 11 and r = 13")
    for _ in range(40):
        mid = (lo + hi) / 2
        if stage0_positive(mid):
            hi = mid
        else:
            lo = mid
    r15 = (lo + hi) / 2
    print(f"  r_15 = {mp.nstr(r15, 12)}   (chain.json has R = 12.0333 for n = 15)")
    ok(mp.mpf("12.0333") < r15 < mp.mpf("12.0335"), "S: r_15 is just above the recorded R")
    # section 13: for r > r_n the largest eigenvalue of J (stage 1, x = 0) is below r; at r_n it is r; below r_n it is above r
    vals = {}
    for name, r in (("below", r15 - mp.mpf("0.01")), ("at", r15), ("above", r15 + mp.mpf("0.01"))):
        vals[name] = largest_eigenvalue(jacobi_zero(1, r, n)) - r
    print("  largest eigenvalue of J(r) minus r at r_15 - 0.01, r_15, r_15 + 0.01:", ", ".join(mp.nstr(vals[k], 5) for k in ("below", "at", "above")))
    ok(vals["below"] > mp.mpf(10) ** -4 and abs(vals["at"]) < mp.mpf(10) ** -9 and vals["above"] < -mp.mpf(10) ** -4, "S: the largest eigenvalue of J(r) crosses r at r = r_15")
    # section 12 for n = 100
    mp.mp.dps = 700
    n = 100
    for r in (mp.mpf(84), mp.mpf(95), mp.mpf(130)):
        b = jacobi_zero(1, r, n)
        ratio = [4 * b[k - 1] / (k * (k + 1)) for k in range(1, n + 1)]
        lam = largest_eigenvalue(b)
        print(f"  n = 100, r = {r}: 4 b_k / (k(k+1)) between {mp.nstr(min(ratio), 8)} and {mp.nstr(max(ratio), 8)}; largest eigenvalue of J = {mp.nstr(lam, 8)}")
        ok(min(ratio) > mp.mpf("0.959673") and max(ratio) < mp.mpf("1.029968"), f"S: n = 100, r = {r}: b_k at the stage 1 inside the bounds of section 12")
        ok(lam > mp.mpf("0.866") * n, f"S: n = 100, r = {r}: the largest eigenvalue of J is above 0.866 n")
        if r == 84:
            ok(lam > r, "S: n = 100: at r = 84 the largest eigenvalue of J is above r, as r_100 > 84 needs")
    mp.mp.dps = 60
    stamp("S (x = 0)")


# ----------------------------------------------------------------------------- part T: the bounds (11.1) against the truth
def part_t() -> None:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import kwong_definite_solutions_fable_chain as chain  # the reviewer's own file

    n, radius = 15, Fr(120333, 10**4)
    keep: dict = {}
    chain.single_order(n, radius, keep=keep)
    mp.mp.dps = 220
    slack = mp.mpf(10) ** -30
    for r in (mp.mpf("12.0333"), mp.mpf(40)):
        for l in (25, 3, 1):
            top = n + l - 1
            lam, big, beta, gamma = keep[l]
            good, margin = True, mp.mpf(10)
            for t in (Fr(1, 20), Fr(1, 2), Fr(19, 20)):
                tt = mp.mpf(t.numerator) / t.denominator
                d = stage_derivs(l, r, t, 2 * top + 4)
                i = mp.mpc(0, 1)
                a, b = chebyshev([(-i) ** m * d[m] for m in range(2 * top + 4)], top + 1)
                for k in range(top + 1):
                    al = mp.re(a[k] / i)  # a_k = i alpha_k
                    good &= abs(mp.im(a[k] / i)) < slack
                    low, high = mp.mpf(lam[k].numerator) / lam[k].denominator, mp.mpf(big[k].numerator) / big[k].denominator
                    good &= low * (k + 1) * tt - slack <= al <= high * (k + 1) * tt + slack
                    margin = min(margin, al / ((k + 1) * tt) - low)
                    if k >= 1:
                        bk = mp.re(b[k])
                        bound = k * (k + 1) / mp.mpf(4) * (1 - tt * tt) * (mp.mpf(beta[k].numerator) / beta[k].denominator) * mp.exp(mp.mpf(gamma[k].numerator) / gamma[k].denominator * tt * tt)
                        good &= 0 < bk <= bound + slack
            print(f"  n = 15, r = {r}, stage {l:2d}, k <= {top}: least alpha_k/((k+1)T) - lambda_k = {mp.nstr(margin, 4)}")
            ok(bool(good), f"T: n = 15, r = {r}, stage {l}: the true alpha_k and b_k, k <= {top}, are inside (11.1)")
    mp.mp.dps = 60
    stamp("T (bounds (11.1) against the truth)")


def main() -> int:
    part_n()
    part_o()
    part_p()
    part_q()
    part_r()
    part_s()
    part_t()
    print(f"{CHECKS} checks, {len(FAILED)} failed")
    for label in FAILED:
        print("FAILED:", label)
    return 1 if FAILED else 0


if __name__ == "__main__":
    raise SystemExit(main())
