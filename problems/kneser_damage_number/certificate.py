"""The symbolic part of PROOF.md: the 2 x 2 blocks of the matrix S, and the signs of the polynomials they lead to.

Run from the repo root (about a minute):
    uv run python problems/kneser_damage_number/certificate.py

Everything is exact. A block is computed over a field, which is either the rational numbers (then m, k, i are
Fractions; check_lemmas.py compares these values with matrices built from the definitions) or the field of rational
functions in a, b, e over the integers. In the second case i = i0 + a, k = k0 + a + b and m = n - k = k + d0 + e, so
that a, b, e >= 0 runs over all cases of a lemma, and a polynomial whose coefficients are all positive is positive in
all of them. Notation as in PROOF.md, sections 4 to 6; everything is divided by c = C(n-2, k-1).
"""

from __future__ import annotations

import sys
from multiprocessing import Pool

from sympy import ZZ
from sympy.polys.fields import field

EVEN, ODD = 0, 1  # the parity of d = n - 2k decides the kernel


def lift(parity, m, k, i):
    """lambda_i of (4.4): theta_i / beta'_i, where beta'_i = (k)_i / (m)_i."""
    if parity == EVEN:
        return (m + 1) / (m + 1)
    n, d = m + k, m - k
    return ((d + 1) * (n + 1) ** 2 + (d - 1) * (n + 1 - 2 * i) ** 2) / (2 * d * (n + 1) * (n + 1 - 2 * i))


def scale(parity, m, k):
    """D and X of (4.5), from theta_0, ..., theta_3."""
    n = m + k
    one = (m + 1) / (m + 1)
    theta, beta = [], one
    for i in range(4):
        theta.append(beta * lift(parity, m, k, i * one) if i < 3 or k - 2 != 0 else 0 * one)
        beta = beta * (k - i) / (m - i)
    u = k * k - k * m + m * m - k - m
    big_d = (
        theta[0] * k * m * (m - 1) / (n * (n - 1) * (n - 2))
        + theta[1] * (m - 1) * u / (n * (n - 2) * (n - 3))
        - theta[2] * (m - 1) * u / ((n - 1) * (n - 2) * (n - 4))
        - theta[3] * (k - 2) * (m - 1) * (m - 2) / ((n - 2) * (n - 3) * (n - 4))
    )
    big_e = (
        theta[0] * k * m / (n * (n - 1))
        - theta[1] * k * (m - k) / (n * (n - 2))
        - theta[2] * k * (k - 1) / ((n - 1) * (n - 2))
    )
    return big_d, big_e / big_d


def rho2(m, k, i):
    """rho^2 = |psi|^2 / |phi_1|^2, (5.3)."""
    return i * (m + k - i + 1) * (m - i) / (m * m * (k - i + 1))


def shift_entries(m, k, i, r):
    """Q N_11, Q N_12 / rho and Q N_22, where N = K_r + K_r^t is divided by C(k-i, r-i) C(n-r-i, k-r) and
    Q = (r-i+1)(r-i+2)(n-i-r)(n-i-r-1): formulas (5.6) and (5.7) in the basis phi_1, psi."""
    d = m - k
    p, h, g = k - i + 1, r - i + 2, m + k - i - r - 1
    # the images of phi_1 and phi_2, in the basis phi_1, phi_2, times Q / (k-r)
    a11 = (d + r) * h * g * (h - 1) + (r + 1) * h * (k - r) * (k - r - 1)
    a21 = (d + r) * h * g * p + (r + 1) * p * (k - r) * (k - r - 1)
    a12 = -g * i * p * h
    a22 = -g * p * (i * h + (i - 1) * (k - r))
    # change to phi_1, psi = phi_2 + (i/m) phi_1
    x = i / m
    b11, b21 = a11 - x * a21, a21
    b12, b22 = a12 + x * a11 - x * (a22 + x * a21), a22 + x * a21
    return [(k - r) * t for t in (2 * b11, b21 + b12 / rho2(m, k, i), 2 * b22)]


def steps(m, k, i, t):
    """The five coefficients c_0, c_1, c_2, c_-1, c_-2 of (5.9) for the entry number t of shift_entries. The two
    upward ones are left out for i = k, where theta_{i+1} = theta_{i+2} = 0."""
    n = m + k
    g = n - 2 * i
    at = lambda r: shift_entries(m, k, i, r)[t]
    up1 = up2 = 0
    if k - i != 0:
        up2 = at(n - i - 1) / (g * (g + 1) * (g - 1) * (g - 2))
        up1 = -at(n - i) / ((g + 1) * (g + 2) * g) + up2 * (g - 1)
    dn2 = at(i - 2) / ((g + 1) * (g + 2) * (g + 3) * (g + 4))
    dn1 = at(i - 1) / (g * (g + 1) * (g + 2)) - dn2 * (g + 3)
    zero = at(i) / (2 * g * (g - 1)) - dn1 * (g + 1) - dn2 * (g + 1) * (g + 2) / 2
    return zero, up1, up2, dn1, dn2


def ratios(m, k, i, r):
    """1 and the four ratios in (5.8) that go with steps."""
    g = m + k - i - r
    return (
        (m + 1) / (m + 1),
        (r - i) / g,
        (r - i) * (r - i - 1) / (g * (g - 1)),
        (g + 1) / (r - i + 1),
        (g + 1) * (g + 2) / ((r - i + 1) * (r - i + 2)),
    )


def combine(parity, m, k, i, coefficients):
    """The sum over the kernel's weights of theta_i^(r) times (c . ratios), divided by beta'_i: (5.10)."""
    zero, up1, up2, dn1, dn2 = coefficients
    total = zero * lift(parity, m, k, i)
    if k - i != 0:
        ratio1, ratio2 = (k - i) / (m - i), (k - i) * (k - i - 1) / ((m - i) * (m - i - 1))
        total = total + up1 * ratio1**2 * lift(parity, m, k, i + 1)
        if ratio2 != 0:
            total = total + up2 * ratio2**2 * lift(parity, m, k, i + 2)
    ratio1, ratio2 = (m - i + 1) / (k - i + 1), (m - i + 1) * (m - i + 2) / ((k - i + 1) * (k - i + 2))
    return total + dn1 * ratio1**2 * lift(parity, m, k, i - 1) + dn2 * ratio2**2 * lift(parity, m, k, i - 2)


def block(parity, sign, beta, m, k, i):
    """S_11, S_12 / rho, S_22 on A_i, with sign = (-1)^i and beta in place of beta_i: (6.1)."""
    d = m - k
    big_d, x = scale(parity, m, k)
    factor = beta * k * (m - i) / (m * (m - 1)) / big_d
    t11, t12, t22 = (combine(parity, m, k, i, steps(m, k, i, t)) * factor for t in range(3))
    q = 2 * (k - 1) * (2 - x) / d
    s11 = 2 - 2 * x + q * m - sign * beta * (m - i) * (2 * k * (2 - x) / d + d * (d - 1) / (m * (m - 1))) - t11
    s12 = sign * beta * (m * (2 - x) - d * (d - 1) / (m - 1)) - t12
    s22 = 2 - 2 * x - sign * beta * d * (d - 1) * i * (m + k - i + 1) / (m * (m - 1) * (k - i + 1)) - t22
    return s11, s12, s22


def pair_steps(m, k, i):
    """The coefficients of (5.9) for the component B_i, from (5.12)."""
    g = m + k - 2 * i
    up1 = up2 = 0
    if k - i != 0:
        up2 = 2 * (m - i - 1) ** 2 * (m - i) / (g * (g - 1) * (g - 2))
        up1 = -2 * (m - i) ** 3 / (g * (g + 1)) + up2 * (g - 1)
    dn1 = 2 * (k - i + 1) ** 2 * (m - i) / (g * (g + 1) * (g + 2))
    zero = 2 * (k - i) ** 2 * (m - i) / (g * (g - 1)) - dn1 * (g + 1)
    return zero, up1, up2, dn1, 0 * dn1


def pair_value(parity, beta, m, k, i):
    """The two parts 2 - 2X and T_B of the number S = 2 - 2X - T_B on B_i: (6.2)."""
    big_d, x = scale(parity, m, k)
    t = combine(parity, m, k, i, pair_steps(m, k, i))
    return 2 - 2 * x, t * beta * k * (m - i) / (m * (m - 1)) / big_d


def constant_value(parity, m, k):
    """The number S on the constant functions: (5.13)."""
    n, d = m + k, m - k
    big_d, x = scale(parity, m, k)
    lifts = [lift(parity, m, k, i * (m + 1) / (m + 1)) for i in range(3)]
    # the row sum of K_r + K_r^t over C(k,r) C(n-r,k-r) is zero + up1 r/(n-r) + up2 r(r-1)/((n-r)(n-r-1))
    row = lambda r: 2 * (k - r) * ((d + r) * (n - r - 1) + (k - r) * (k - r - 1))
    up2 = row(n - 1) / ((n - 1) * (n - 2))
    up1 = -row(n) / n + up2 * (n - 1)
    zero = row(0 * m) / (n * (n - 1))
    ratio1, ratio2 = k / m, k * (k - 1) / (m * (m - 1))
    t = zero * lifts[0] + up1 * ratio1**2 * lifts[1] + up2 * ratio2**2 * lifts[2]
    q = 2 * (k - 1) * (2 - x) / d
    # t is relative to C(n,k) C(k,r) ... : the kernel is divided by C(k,e) C(m+e,e) = C(k,r) C(n-r,k-r)
    return n * (n - 1) / k - 2 - 2 * (2 - x) * (m - 1) ** 2 / d - d * (d - 1) / k - t / big_d + q * (m - 1)


def beta_bar(m, k, i):
    """The upper bound (6.3) for beta_i, an equality for i = 1, 2 and for d = 2."""
    return (k - i + 1) / (k - i + 1 + (i - 1) * (m - k - 1))


def beta_bar_odd(m, k, i):
    """The upper bound (6.4) for beta_i, valid for d >= 3."""
    p = (k - i + 1) * (k - i + 2)
    return 2 * p / (2 * p + (m - k - 1) * (k * (k + 1) - p))


# ---------------------------------------------------------------- signs over ZZ(a, b, e)

FIELD, A, B, E = field("a,b,e", ZZ)
ONE = FIELD(1)


def coefficient_sign(poly):
    """1 or -1 if all coefficients have that sign, 0 for the zero polynomial, None otherwise."""
    values = list(poly.coeffs())
    if not values:
        return 0
    return 1 if min(values) > 0 else -1 if max(values) < 0 else None


def positive(x):
    """True if numerator and denominator have coefficients of one and the same sign (no constant term needed: the
    value is then >= 0 for a, b, e >= 0 wherever the denominator is not 0)."""
    x = FIELD(x)
    signs = coefficient_sign(x.numer), coefficient_sign(x.denom)
    return None not in signs and signs[0] * signs[1] == 1


def nonzero_denominator(x):
    """True if the denominator has a constant term, so that it does not vanish for a, b, e >= 0."""
    return FIELD(x).denom.coeff(1) != 0


def strictly_positive(x):
    """True if x > 0 for all a, b, e >= 0: as in positive, and numerator and denominator have constant terms."""
    return positive(x) and nonzero_denominator(x) and FIELD(x).numer.coeff(1) != 0


def det_positive(s11, s12, s22, r2):
    """The sign of s11 s22 - r2 s12^2, brought over a common denominator without cancelling anything."""
    left = s11.numer * s22.numer * s12.denom**2 * r2.denom
    right = s12.numer**2 * r2.numer * s11.denom * s22.denom
    return coefficient_sign(left - right) == 1 and (left - right).coeff(1) != 0


def cases(parity):
    """i, k, m for the four families of indices: (name, i, k, m)."""
    d = 2 + parity + E
    return {
        "i = 1": (ONE, 2 + B, 2 + B + d),
        "i = 2 < k": (2 * ONE, 3 + B, 3 + B + d),
        "i = k = 2": (2 * ONE, 2 * ONE, 2 + d),
        "3 <= i < k": (3 + A, 4 + A + B, 4 + A + B + d),
        "3 <= i = k": (3 + A, 3 + A, 3 + A + d),
        "2 <= i < k": (2 + A, 3 + A + B, 3 + A + B + d),
        "2 <= i = k": (2 + A, 2 + A, 2 + A + d),
    }


def lemma(job):
    """One line of the table in PROOF.md, section 6: returns (text, passed)."""
    parity, name, what = job
    label = f"d {'odd >= 3' if parity else 'even >= 2'}, {what}, {name}"
    if what == "scalars":
        m, k = 2 + B + 2 + parity + E, 2 + B
        big_d, x = scale(parity, m, k)
        gap = (m + k - 2) / (2 * (m - 1)) - x
        ok = strictly_positive(big_d) and strictly_positive(x) and nonzero_denominator(gap)
        ok = ok and coefficient_sign(gap.numer) == coefficient_sign(gap.denom) == 1
        if parity == EVEN:  # the values for d = 2 used on A_(k+1)
            ok = ok and scale(EVEN, k + 2, k) == (1 / (k + 2), k / (k + 1))
        return label, ok and constant_value(parity, m, k) == 0
    i, k, m = cases(parity)[name]
    if what == "B_i":
        bar = beta_bar(m, k, i) if parity == EVEN or name == "i = 1" else beta_bar_odd(m, k, i)
        x, t = pair_value(parity, bar, m, k, i)
        return label, strictly_positive(x) and positive(x - t) and nonzero_denominator(x - t)
    passed = True
    for sign in {"i = 1": (-1,), "i = 2 < k": (1,), "i = k = 2": (1,)}.get(name, (1, -1)):
        s11, s12, s22 = block(parity, sign, beta_bar(m, k, i), m, k, i)
        passed = passed and strictly_positive(s11) and strictly_positive(s22)
        if name in ("i = 1", "i = 2 < k", "i = k = 2"):
            passed = passed and s11 * s22 == rho2(m, k, i) * s12 * s12
        else:
            passed = passed and nonzero_denominator(s12) and det_positive(s11, s12, s22, rho2(m, k, i))
    return label, passed


def expansion_identity(_job):
    """(5.9): the five ratios with the coefficients of steps and pair_steps give back the entries, as rational
    functions of m, k, i, r."""
    _, m, k, i, r = field("m,k,i,r", ZZ)
    n = m + k
    q = (r - i + 1) * (r - i + 2) * (n - i - r) * (n - i - r - 1)
    ok = True
    basis = ratios(m, k, i, r)
    for t in range(3):
        total = sum(c * x for c, x in zip(steps(m, k, i, t), basis, strict=True))
        ok = ok and total == shift_entries(m, k, i, r)[t] / q
    total = sum(c * x for c, x in zip(pair_steps(m, k, i), basis, strict=True))
    ok = ok and total == 2 * (k - r) ** 2 * (m - i) * (r - i + 2) / q
    # for i = 1 nothing goes two steps down, so theta_{-1} is never used
    ok = ok and all(steps(m, k, m / m, t)[4] == 0 for t in range(3))
    return "the expansion (5.9)", ok


def pairs_lemma(_job):
    """Section 7: k = 2 with the one-term kernel M(1) = 1, M(0) = 0, so D = m - 1 and X = 2/(m-1); m = 4 + e."""
    ok, m, one = True, 4 + E, ONE
    k, d, x = 2 * one, m - 2, 2 / (m - 1)
    q = 2 * (2 - x) / d
    for i, sign, beta in ((one, -1, one), (2 * one, 1, 1 / d)):
        # C(k-i, r-i) / (r-i+1) = C(k-i+1, r-i+1) / (k-i+1) = 1 for r = 1 and i = 1, 2, and C(n-r-i, k-r) = m + 1 - i
        g = m + 1 - i
        t11, t12, t22 = (t * g / ((3 - i) * g * (g - 1)) / (m - 1) for t in shift_entries(m, k, i, one))
        s11 = 2 - 2 * x + q * m - sign * beta * (m - i) * (4 * (2 - x) / d + d * (d - 1) / (m * (m - 1))) - t11
        s12 = sign * beta * (m * (2 - x) - d * (d - 1) / (m - 1)) - t12
        s22 = 2 - 2 * x - sign * beta * d * (d - 1) * i * (m + 3 - i) / (m * (m - 1) * (3 - i)) - t22
        ok = ok and strictly_positive(s11) and strictly_positive(s22)
        ok = ok and s11 * s22 == rho2(m, k, i) * s12 * s12
    row = 2 * (d + 1) / (m - 1)  # each (R,y) has 2 choices of F and d + 1 of z; the transpose has the same row sums
    n = m + 2
    ok = ok and n * (n - 1) / k - 2 - 2 * (2 - x) * (m - 1) ** 2 / d - d * (d - 1) / k - 2 * row + q * (m - 1) == 0
    return "k = 2, the one-term kernel", ok


JOBS = [(ODD, "3 <= i < k", "A_i"), (EVEN, "3 <= i < k", "A_i")]
JOBS += [(p, name, "A_i") for p in (EVEN, ODD) for name in ("i = 1", "i = 2 < k", "i = k = 2", "3 <= i = k")]
JOBS += [(p, name, "B_i") for p in (EVEN, ODD) for name in ("i = 1", "2 <= i < k", "2 <= i = k")]
JOBS += [(p, "all k >= 2", "scalars") for p in (EVEN, ODD)]


def main() -> int:
    with Pool() as pool:
        results = pool.map(lemma, JOBS, chunksize=1) + [expansion_identity(None), pairs_lemma(None)]
    for text, passed in results:
        print("pass" if passed else "FAIL", text)
    return 0 if all(passed for _, passed in results) else 1


if __name__ == "__main__":
    sys.exit(main())
