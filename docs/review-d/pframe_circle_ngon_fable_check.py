"""Review check for problems/pframe_circle_ngon (PROOF.md and the finite part that verify.py does).

Run from the repo root:
    uv run python docs/review-d/pframe_circle_ngon_fable_check.py              # about 15 seconds
    uv run python docs/review-d/pframe_circle_ngon_fable_check.py --more       # about 30 seconds: more configurations, all N = 5 slices
    uv run python docs/review-d/pframe_circle_ngon_fable_check.py --self-test  # wrong statements must be noticed

Written for the review by account D (model claude-fable-5-2). It imports nothing from problems/; it reads only the
recorded parameters in problems/pframe_circle_ngon/result.json. The energies are computed from the definition, the sum of
|cos(a_i - a_j)|^p over i != j, and compared with what PROOF.md says.

A. Lemma 1: the Fourier coefficients c_k by numerical integration against the formula; d_j >= C(2m, m-j); the sign of
   d_k and |d_k| < D_k for k > m; identity (1) against the energy; the set B; Phi >= Q - sum over B of D_k T_k.
B. Lemma 2: |e_k| <= E_k, the bounds (4) and (5), on configurations.
C. Lemma 4 in fractions. Lemma 3: R(Q)/Q does not decrease. Lemma 5 with my own bounds (integers, rounded up) for the
   recorded cut points, N = 6 to 81, with the boxes for N = 7; and the inequality itself on configurations.
D. Lemma 6: every constant, for m = 40 and (the chain of the proof with the true kappa) for m up to 400.
E. N = 5: the recursion for S_k; Q* < 7.4; Lemma 9: the sum of r_k, |H| <= 1/sin(phi/2), the mean at the pentagon, the
   loss L against 20 (mean - min) computed directly, the tail of Phi against -L on configurations; `settled`: my own
   boxes (floating point with a margin, so evidence, not proof) for the recorded slices, and the enclosures of S_k on
   configurations.
F. N = 5, Lemmas 7 and 8: the roots near the pentagon, g'', (6) on a grid, the sum of |d_k|(k^2 - s^2), and the
   inequality of Lemma 8 on configurations.
G. The theorem on configurations for N = 5 to 9, and the Corollary of section 5.
"""

from __future__ import annotations

import argparse
import json
import math
from fractions import Fraction
from math import comb
from pathlib import Path

import mpmath as mp
import numpy as np

RECORD = Path("problems/pframe_circle_ngon/result.json")
TOL = 1e-9


class Wrong(Exception):
    pass


def need(condition: bool, what: str) -> None:
    if not condition:
        raise Wrong(what)


# ------------------------------------------------------------------ definitions


def energy(a: np.ndarray, p: float) -> float:
    """The p-frame energy of the unit vectors with angles a: the sum of |cos(a_i - a_j)|^p over i != j."""
    diff = a[:, None] - a[None, :]
    return float((np.abs(np.cos(diff)) ** p).sum() - len(a))


def ngon(n: int) -> np.ndarray:
    return np.pi * np.arange(n) / n


def points(a: np.ndarray) -> np.ndarray:
    """z_j = exp(2 i a_j), turned so that the product is 1."""
    z = np.exp(2j * a)
    return z * np.exp(-1j * np.angle(np.prod(z)) / len(a))


def power_sums(z: np.ndarray, kmax: int) -> np.ndarray:
    """S_0, ..., S_kmax."""
    table = np.cumprod(np.tile(z, (kmax, 1)), axis=0).sum(axis=1)
    return np.concatenate(([len(z)], table))


def elementary(z: np.ndarray) -> np.ndarray:
    coefficients = np.poly(z)
    return np.array([(-1) ** k * coefficients[k] for k in range(len(z) + 1)])


def c_m(m: int, s: float) -> float:
    return math.exp(-s * math.log(4) + math.lgamma(2 * s + 1) - math.lgamma(s + m + 1) - math.lgamma(s - m + 1))


def d_list(m: int, s: float, kmax: int) -> np.ndarray:
    """d_k = c_k / c_m for 0 <= k <= kmax (d_0 is not used), from c_{k+1}/c_k = (s - k)/(s + k + 1)."""
    d = np.zeros(kmax + 1)
    d[m] = 1.0
    for k in range(m, kmax):
        d[k + 1] = d[k] * (s - k) / (s + k + 1)
    for k in range(m - 1, 0, -1):
        d[k] = d[k + 1] * (s + k + 1) / (s - k)
    return d


def in_b(n: int, m: int, k: int, flip: bool = False) -> bool:
    odd = (k - m) % 2 == 1
    return k > m and ((odd != flip) != (k % n == 0))


def phi_direct(a: np.ndarray, m: int, s: float) -> float:
    return (energy(a, 2 * s) - energy(ngon(len(a)), 2 * s)) / (2 * c_m(m, s))


def configurations(n: int, rng: np.random.Generator, count: int, sizes: tuple[float, ...] = (0.01, 0.05, 0.2, 0.5)):
    for _ in range(count):
        yield rng.uniform(0, np.pi, n)
        for size in sizes:
            yield ngon(n) + size * rng.normal(size=n)


def tail_d(n: int, m: int, last: int) -> float:
    """N^2 times the sum of D_k over all k >= last (Lemma 4)."""
    r = 2 * m - 1
    return n * n * (r / (r - 1)) / comb(last + m - 2, r - 1)


# ------------------------------------------------------------------ A


def part_a(rng: np.random.Generator, count: int, flip_b: bool = False, shift_w: int = 0) -> None:
    mp.mp.dps = 25
    for m in (2, 3, 4):
        for part in ("0.1", "0.5", "0.9"):
            s = m - 1 + mp.mpf(part)
            for k in range(m + 5):
                integral = mp.quad(lambda th: mp.cos(th / 2) ** (2 * s) * mp.cos(k * th), mp.linspace(0, mp.pi, k + 2)) / mp.pi
                formula = mp.mpf(4) ** (-s) * mp.gamma(2 * s + 1) * mp.rgamma(s + k + 1) * mp.rgamma(s - k + 1)
                need(abs(integral - formula) < mp.mpf(10) ** (-12), f"Lemma 1: c_{k} for s = {s}")
    for m in range(2, 46):
        for part in (0.001, 0.3, 0.7, 0.999):
            s = m - 1 + part
            d = d_list(m, s, m + 300)
            need(c_m(m, s) > 0, "Lemma 1: c_m is not positive")
            for j in range(1, m + 1):
                need(d[j] >= comb(2 * m, m - j + shift_w) * (1 - 1e-12), f"(2): d_{j} < w_{j} for m = {m}, s = {s}")
            for k in range(m + 1, m + 301):
                need(d[k] != 0 and (d[k] > 0) == ((k - m) % 2 == 0), f"(2): the sign of d_{k}")
                need(abs(d[k]) < 1 / comb(k + m - 1, 2 * m - 1), f"(2): |d_{k}| >= D_{k} for m = {m}, s = {s}")
    last = 3000
    for n in range(5, 10):
        m = n // 2
        for part in (0.15, 0.5, 0.9):
            s = m - 1 + part
            d = d_list(m, s, last)
            for a in configurations(n, rng, count):
                power = np.abs(power_sums(points(a), last)) ** 2
                ks = np.arange(1, last + 1)
                terms = d[1:] * (power[1:] - n * n * (ks % n == 0))
                direct = phi_direct(a, m, s)
                slack = tail_d(n, m, last + 1) + 1e-7 * (1 + abs(direct))
                need(abs(terms.sum() - direct) <= slack, f"(1): N = {n}, s = {s}: the series is not the energy difference")
                q = sum(comb(2 * m, m - j) * power[j] for j in range(1, m + 1))
                loss_d = loss_big = 0.0
                for k in range(m + 1, last + 1):
                    if in_b(n, m, k, flip_b):
                        t_k = n * n - power[k] if k % n == 0 else power[k]
                        need(-1e-9 <= t_k <= n * n + 1e-9, "T_k is not between 0 and N^2")
                        loss_d += abs(d[k]) * t_k
                        loss_big += t_k / comb(k + m - 1, 2 * m - 1)
                need(direct >= q - loss_d - slack, f"Phi < Q - sum over B of |d_k| T_k for N = {n}, s = {s}")
                need(loss_d <= loss_big + 1e-12, "the sum with |d_k| is above the sum with D_k")
                # every term outside B and above m is not negative
                for k in range(m + 1, 200):
                    if not in_b(n, m, k, flip_b):
                        need(terms[k - 1] >= -1e-9, f"a term outside B is negative: N = {n}, k = {k}")


# ------------------------------------------------------------------ B


def lemma2_e(s: list[float], n: int) -> list[float]:
    m = n // 2
    e = [1.0] + [0.0] * (n - 1)
    for k in range(1, m + 1):
        e[k] = sum(s[i] * e[k - i] for i in range(1, k + 1)) / k
    for k in range(m + 1, n):
        e[k] = e[n - k]
    return e


def part_b(rng: np.random.Generator, count: int, sigma_factor: float = 1.0) -> None:
    for n in range(5, 13):
        m = n // 2
        for a in configurations(n, rng, count, (0.001, 0.01, 0.1, 0.5)):
            z = points(a)
            el = elementary(z)
            need(abs(el[n] - 1) < TOL, "the product is not 1")
            need(all(abs(el[n - k] - np.conj(el[k])) < TOL for k in range(n + 1)), "e_{N-k} is not the conjugate of e_k")
            power = np.abs(power_sums(z, 6 * n + m))
            e = lemma2_e([0.0] + list(power[1 : m + 1]), n)
            need(all(abs(el[k]) <= e[k] + TOL for k in range(1, n)), f"Lemma 2: |e_k| > E_k for N = {n}")
            gap = 0.0
            for k in range(m + 1, 4 * n):
                inner = sum(e[j] * power[k - j] for j in range(1, min(k, n)))
                if k % n == 0:
                    gap += inner
                    need(power[k] >= n - gap - TOL, f"(4): |S_{k}| < N - g for N = {n}")
                elif k < n:
                    need(power[k] <= k * e[k] + inner + TOL, f"(4): |S_{k}| for N = {n}")
                else:
                    need(power[k] <= power[k - n] + inner + TOL, f"(4): |S_{k}| for N = {n}")
            sigma = sigma_factor * sum(e[1:])
            for k in range(m + 1, 6 * n + m):
                turns = (k + m) // n
                r = abs(k - turns * n)
                need(turns >= 1 and r <= m, "k is not nN + r with |r| <= m")
                if r:
                    need(power[k] <= power[r] + turns * n * sigma + TOL, f"(5): |S_{k}| for N = {n}")
                else:
                    need(n * n - power[k] ** 2 <= (turns * n * sigma) ** 2 + TOL, f"(5): N^2 - |S_{k}|^2 for N = {n}")


# ------------------------------------------------------------------ C

SCALE = 1 << 96


def cdiv(a: int, b: int) -> int:
    return -((-a) // b)


def mul(a: int, b: int) -> int:
    return cdiv(a * b, SCALE)


def root_up(a: int) -> int:
    r = math.isqrt(a * SCALE)
    return r if r * r == a * SCALE else r + 1


class Bounds:
    """My own upper bounds for the sum over B of D_k T_k from |S_j| <= s_j, j <= m (PROOF.md, section 2). Units 2^-96."""

    def __init__(self, n: int, direct: int | None = None, last: int | None = None) -> None:
        self.n, self.m = n, n // 2
        m, r = self.m, 2 * (n // 2) - 1
        self.w = {j: comb(2 * m, m - j) for j in range(1, m + 1)}
        self.last = last if last else (40 * n if n <= 12 else 4 * n)
        self.direct = direct if direct else (3 * n + m if n < 10 else n)
        self.b = [k for k in range(m + 1, self.last) if in_b(n, m, k)]
        self.d = {k: cdiv(SCALE, comb(k + m - 1, r)) for k in self.b}
        self.tail = cdiv(SCALE * r, (r - 1) * comb(self.last + m - 2, r - 1))
        self.tail_squares = cdiv(SCALE * 2 * r * (r - 1) * (r - 2), n * n * (r - 3) * comb(self.last + m - 4, r - 3))
        self.q_star = n * n * (sum(self.d.values()) + self.tail)

    def roots(self, q: int) -> dict[int, int]:
        return {j: root_up(cdiv(q, self.w[j])) for j in self.w}

    def total(self, s: dict[int, int], cap: bool) -> int:
        n, m = self.n, self.m
        full = n * SCALE
        if cap:
            s = {j: min(x, full) for j, x in s.items()}
        e = {0: SCALE}
        for k in range(1, m + 1):
            e[k] = cdiv(sum(s[i] * e[k - i] for i in range(1, k + 1)), k * SCALE)
        for k in range(m + 1, n):
            e[k] = e[n - k]
        sigma = sum(e[k] for k in range(1, n))
        size = dict(s)  # upper bounds for |S_k|
        gaps = {0: 0}
        for k in range(m + 1, self.direct):
            inner = 0
            for j in range(1, min(k, n)):
                inner += e[j] * (full if (k - j) % n == 0 else size[k - j])
            inner = cdiv(inner, SCALE)
            if k % n == 0:
                gaps[k // n] = gaps[k // n - 1] + inner
                continue
            value = inner + (k * e[k] if k < n else size[k - n])
            size[k] = min(value, full) if cap else value
        result = 0
        for k in self.b:
            turns = (k + m) // n
            if k >= self.direct:
                r = abs(k - turns * n)
                root = (s[r] if r else 0) + turns * n * sigma
                t = mul(root, root)
            elif k % n:
                t = mul(size[k], size[k])
            else:
                t = 2 * n * gaps[k // n]
            if cap:
                t = min(t, n * full)
            result += mul(self.d[k], t)
        if cap:
            return result + n * n * self.tail
        root = s[m] + n * sigma
        return result + mul(self.tail_squares, mul(root, root))


def fixed(text: str) -> int:
    value = Fraction(text) * SCALE
    return value.numerator // value.denominator


def lemma5(n: int, cuts: list[str]) -> tuple[float, int]:
    """Returns the largest ratio bound/allowed and the number of boxes (N = 7)."""
    b = Bounds(n)
    q = [fixed(c) for c in cuts]
    need(q[0] > 0 and all(x < y for x, y in zip(q, q[1:])), f"N = {n}: the cut points are not in order")
    first = b.total(b.roots(q[0]), cap=False)
    need(first <= q[0], f"Lemma 5, N = {n}: the first range fails")
    worst = first / q[0]
    for low, high in zip(q, q[1:]):
        value = b.total(b.roots(high), cap=True)
        need(value <= low, f"Lemma 5, N = {n}: a range fails")
        worst = max(worst, value / low)
    if n != 7:
        need(q[-1] >= b.q_star, f"Lemma 5, N = {n}: the cut points stop below Q*")
        return worst, 0
    top = b.roots(b.q_star)
    stack = [((0, 0, 0), (top[1], top[2], top[3]), 0)]
    boxes = 0
    while stack:
        low, high, depth = stack.pop()
        q_low = sum(b.w[j + 1] * (low[j] * low[j] // SCALE) for j in range(3))
        q_high = sum(b.w[j + 1] * mul(high[j], high[j]) for j in range(3))
        if q_low >= b.q_star or q_high <= q[-1]:
            continue
        boxes += 1
        if b.total({j + 1: high[j] for j in range(3)}, cap=True) <= q_low:
            continue
        need(depth < 60, "Lemma 5, N = 7: a box could not be settled")
        i = max(range(3), key=lambda j: b.w[j + 1] * (high[j] - low[j]) ** 2)
        mid = (low[i] + high[i]) // 2
        stack.append((low, high[:i] + (mid,) + high[i + 1 :], depth + 1))
        stack.append((low[:i] + (mid,) + low[i + 1 :], high, depth + 1))
    return worst, boxes


def part_c(rng: np.random.Generator, count: int, record: dict, n_top: int = 81, wrong_sum: bool = False) -> None:
    # Lemma 4, in fractions
    for r in range(2, 10):
        for a in range(r + (1 if wrong_sum else 0), r + 6):
            partial = sum(Fraction(1, comb(x, r)) for x in range(a, 400))
            closed = Fraction(r, (r - 1) * comb(a - 1, r - 1))
            need(partial + Fraction(r, (r - 1) * comb(399, r - 1)) == (closed if not wrong_sum else closed * 2), "Lemma 4, first sum")
            if r >= 4 and a >= r + 1:
                partial = sum(Fraction(x * (x - 1), comb(x, r)) for x in range(a, 400))
                rest = Fraction(r * (r - 1) * (r - 2), (r - 3) * comb(397, r - 3))
                need(partial + rest == Fraction(r * (r - 1) * (r - 2), (r - 3) * comb(a - 3, r - 3)), "Lemma 4, second sum")
    need(all((x + 1) ** 2 <= 2 * x * (x - 1) for x in range(5, 5000)), "(x+1)^2 <= 2x(x-1) fails")
    # Lemma 3: R(Q)/Q does not decrease
    for n in (6, 7, 9, 10, 13, 20, 41):
        b = Bounds(n)
        before = Fraction(0)
        for step in range(1, 41):
            q = fixed("1/50") * step
            ratio = Fraction(b.total(b.roots(q), cap=False), q)
            need(ratio >= before - Fraction(1, 1 << 40), f"Lemma 3: R(Q)/Q decreases for N = {n}")
            before = ratio
    # Lemma 5 for the recorded cut points
    need(record["n_max"] >= n_top, "the record stops before N = 81")
    worst, boxes = 0.0, 0
    for n in range(6, n_top + 1):
        ratio, count7 = lemma5(n, record["cuts"][str(n)])
        worst, boxes = max(worst, ratio), boxes + count7
    print(f"C: Lemma 5 for N = 6 to {n_top} with my bounds: largest bound/allowed = {worst:.6f}; N = 7: {boxes} boxes looked at")
    # the inequality of Lemma 5 on configurations, and my bounds against the true sum
    last = 2000
    for n in range(6, 13):
        m = n // 2
        b = Bounds(n)
        q_star = b.q_star / SCALE
        for a in configurations(n, rng, count, (0.003, 0.01, 0.03, 0.1)):
            power = np.abs(power_sums(points(a), last)) ** 2
            q = sum(b.w[j] * power[j] for j in range(1, m + 1))
            if not 1e-7 < q < q_star:
                continue
            true_sum = tail_d(n, m, last + 1)
            for k in range(m + 1, last + 1):
                if in_b(n, m, k):
                    true_sum += (n * n - power[k] if k % n == 0 else power[k]) / comb(k + m - 1, 2 * m - 1)
            need(true_sum <= q * (1 + 1e-9), f"N = {n}: sum over B of D_k T_k > Q for a configuration with Q = {q}")
            mine = b.total(b.roots(int(q * (1 + 1e-12) * SCALE) + 1), cap=True) / SCALE
            need(true_sum <= mine + 1e-9 + 2 * tail_d(n, m, last + 1), f"N = {n}: my bound is below the true sum")


# ------------------------------------------------------------------ D


def part_d(top: int, kappa_terms: tuple[str, ...] = ("0.115", "0.019", "0.004", "0.150")) -> None:
    mp.mp.dps = 30
    m = 40
    q_star = lambda m: (2 * m + 1) ** 2 * (mp.mpf(1) / (2 * m) + mp.mpf(6) / ((2 * m + 1) * 2 * m * (2 * m - 2)))  # noqa: E731
    need(q_star(m) == 2 * m + 2 + mp.mpf(1) / (2 * m) + mp.mpf(6) * (2 * m + 1) / (2 * m * (2 * m - 2)), "Q*: the two forms differ")
    first = [mp.mpf(m) / (m - i) / mp.sqrt(comb(2 * m, i)) for i in (1, 2, 3)]
    rest = m * (1 + mp.log(m)) / mp.sqrt(comb(2 * m, 4))
    for value, bound in zip([*first, rest], kappa_terms, strict=True):
        need(value <= mp.mpf(bound), f"Lemma 6: a term of kappa at m = 40 is {mp.nstr(value, 6)}, above {bound}")
    need(1 + sum(mp.mpf(x) for x in kappa_terms) < mp.mpf("1.3"), "Lemma 6: the bounds for kappa add up to 1.3 or more")
    need(mp.mpf("1.3") * mp.sqrt(83) / 40 <= mp.mpf("0.297"), "Lemma 6: sigma' at m = 40")
    need(mp.expm1(mp.mpf("0.297")) <= mp.mpf("1.165") * mp.mpf("0.297"), "Lemma 6: exp(x) - 1 <= 1.165 x")
    need(2 * mp.mpf("1.165") * mp.mpf("1.3") <= mp.mpf("3.03"), "Lemma 6: 3.03")
    need((2 + mp.mpf(1) / 40) * mp.mpf("3.03") <= mp.mpf("6.16"), "Lemma 6: 6.16")
    need(mp.mpf("7.16") ** 2 * (mp.mpf(1) / 80 + mp.mpf(6) / (81 * 80 * 78)) <= mp.mpf("0.643"), "Lemma 6: 0.643")
    previous = None
    for m in range(40, top + 1):
        need(q_star(m) <= 2 * m + 3, f"Lemma 6: Q* > 2m + 3 for m = {m}")
        if m in (40, 41, 60):  # the sum of D_k over k >= m + 3, in fractions: the part up to m + 99 and the rest by Lemma 4
            r = 2 * m - 1
            part = sum(Fraction(1, comb(k + m - 1, r)) for k in range(m + 3, m + 100))
            rest = Fraction(r, (r - 1) * comb(2 * m + 98, r - 1))
            need(part + rest == Fraction(6, (2 * m + 1) * 2 * m * (2 * m - 2)), "Lemma 6: the sum of D_k over k >= m + 3")
        terms = [mp.mpf(m) / (m - i) / mp.sqrt(comb(2 * m, i)) for i in range(1, m)]
        kappa = 1 + sum(terms)
        bounds = [terms[0], terms[1], terms[2], m * (1 + mp.log(m)) / mp.sqrt(comb(2 * m, 4))]
        need(sum(terms[3:]) <= bounds[3], "Lemma 6: the terms from i = 4 on")
        if previous:
            need(all(x <= y for x, y in zip(bounds, previous, strict=True)), f"Lemma 6: a bound increases at m = {m}")
        previous = bounds
        need(kappa < mp.mpf("1.3"), f"Lemma 6: kappa >= 1.3 for m = {m}")
        # the chain of the proof with this kappa, for N = 2m + 1 (the larger case)
        q = mp.sqrt(2 * m + 3)
        sigma_prime = kappa * q / m
        n_sigma = (2 * m + 1) * 2 * mp.expm1(sigma_prime) / q  # N sigma / q
        need(n_sigma <= mp.mpf("6.16"), f"Lemma 6: N sigma > 6.16 q for m = {m}")
        one = (1 + n_sigma) ** 2 * (mp.mpf(1) / (2 * m) + mp.mpf(6) / ((2 * m + 1) * 2 * m * (2 * m - 2)))
        two = mp.mpf("6.66") ** 2 / (4 * m * m) * 2 * (2 * m - 1) * (2 * m - 2) * mp.mpf(2 * m - 3) / (2 * m - 4) / comb(4 * m - 4, 2 * m - 4)
        need(one <= mp.mpf("0.643") and two < mp.mpf("0.001"), f"Lemma 6: the two parts for m = {m}")
    # with my bounds of part C, using (5) only: N = 80 to 120, all Q up to 2m + 3
    for n in range(80, 121):
        b = Bounds(n, direct=n // 2 + 1, last=3 * n)
        q = (2 * (n // 2) + 3) * SCALE
        need(b.q_star <= q, f"N = {n}: Q* > 2m + 3")
        need(100 * b.total(b.roots(q), cap=False) <= 65 * q, f"N = {n}: the bound from (5) alone is above 0.65 Q at Q = 2m + 3")


# ------------------------------------------------------------------ E, F: N = 5


def five_d(t: float, kmax: int) -> np.ndarray:
    """|d_k| for 2 <= k <= kmax (index k), for s = 1 + t."""
    d = np.zeros(kmax + 1)
    d[2] = 1.0
    for k in range(2, kmax):
        d[k + 1] = d[k] * (k - 1 - t) / (k + 2 + t)
    return d


def h_values(k0: int, t: float, phis: np.ndarray, terms: int = 3000) -> tuple[np.ndarray, float]:
    """H_t(phi) = sum of r_k cos(k phi), k0 <= k < k0 + terms, and a bound for the rest."""
    r = np.ones(terms + 1)
    for i in range(terms):
        k = k0 + i
        r[i + 1] = r[i] * (k - 1 - t) / (k + 2 + t)
    ks = np.arange(k0, k0 + terms)
    out = np.empty(len(phis))
    for start in range(0, len(phis), 400):
        out[start : start + 400] = np.cos(np.outer(phis[start : start + 400], ks)).dot(r[:terms])
    return out, r[terms] * (k0 + terms + 1 + t) / (2 * (1 + t))


def loss_bound(k0: int, t1: float, t2: float, mean_bound: float = 2.25) -> tuple[float, float]:
    """L as in the proof of Lemma 9 (with min H computed on a fine grid), and the largest directly computed value."""
    phis = np.linspace(0, np.pi, 6001)
    w = lambda t: (k0 + 1 + t) / (2 * (1 + t))  # noqa: E731
    values, rest = h_values(k0, t1, phis)
    need(abs(values[0] + rest - w(t1)) <= 2 * rest + 1e-9, "Lemma 9: the sum of r_k is not (K + 1 + t)/(2(1 + t))")
    need(np.all(np.abs(values[1:]) <= 1 / np.sin(phis[1:] / 2) + rest + 1e-9), "Lemma 9: |H| > 1/sin(phi/2)")
    cut = 2 * math.atan(6 / k0)
    near = -values[phis <= cut].min() + rest + 1e-6
    need(-values[phis > cut].min() <= math.sqrt(1 + (k0 / 6) ** 2), "Lemma 9: H beyond the grid")
    d_k0 = five_d(t1, k0)[k0]
    loss = 20 * d_k0 * (mean_bound + max(near, math.sqrt(1 + (k0 / 6) ** 2)) + 2 * (w(t1) - w(t2)))
    direct = 0.0
    for t in (t1, (t1 + t2) / 2, t2):
        values, rest = h_values(k0, t, phis)
        at = lambda deg: h_values(k0, t, np.array([math.radians(deg)]))[0][0]  # noqa: E731, B023
        mean = (at(108) + at(36)) / 2
        need(mean <= math.sqrt(5) + rest + 1e-9, "Lemma 9: the mean of H at the pentagon is above sqrt 5")
        need(np.all(np.abs(values - h_values(k0, t1, phis)[0]) <= w(t1) - w(t) + 2 * rest + 1e-9), "Lemma 9: |H_t - H_t1| > W(t1) - W(t)")
        direct = max(direct, 20 * five_d(t, k0)[k0] * (mean - values.min() + 2 * rest))
    return loss, direct


def five_configurations(rng: np.random.Generator, count: int, sizes: tuple[float, ...]):
    yield from configurations(5, rng, count, sizes)


def five_tail(a: np.ndarray, t: float, k0: int) -> float:
    """The sum over k >= k0 of d_k (|S_k|^2 - 25 [5 | k]), as Phi (from the energies) minus the terms below k0."""
    d = five_d(t, k0)
    power = np.abs(power_sums(points(a), k0)) ** 2
    head = (3 + t) / t * power[1] + power[2]
    for k in range(3, k0):
        head += (-1) ** k * d[k] * (power[k] - 25 * (k % 5 == 0))
    return phi_direct(a, 2, 1 + t) - head


def box_settled(a0: float, a1: float, c: complex, rad: float, k0: int, first: float, loss: float, high: np.ndarray, low: np.ndarray, shrink: float = 1.0) -> bool:
    """Is Phi > 0 for all configurations with |e_1| in [a0, a1] and |e_2 - c| <= rad? Floating point with a margin."""
    eps = 1e-11
    size = abs(c) + rad
    centre = [5 + 0j, 0j, -2 * c]
    err = [0.0, a1, a1 * a1 + 2 * rad]
    top = lambda k: min(5.0, abs(centre[k]) + err[k])  # noqa: E731
    value = first * a0 * a0 - loss + max(0.0, abs(centre[2]) - err[2]) ** 2
    for k in range(3, k0):
        if k == 3:
            mid = -c * centre[1] + 3 * c.conjugate()
            e = a1 * top(2) + size * err[1] + rad * abs(centre[1]) + 3 * rad
        elif k == 4:
            mid = -c * centre[2] + c.conjugate() * centre[1]
            e = a1 * top(3) + size * (err[2] + err[1]) + rad * (abs(centre[2]) + abs(centre[1])) + 4 * a1
        else:
            mid = -c * centre[k - 2] + c.conjugate() * centre[k - 3] + centre[k - 5]
            e = a1 * (top(k - 1) + top(k - 4)) + size * (err[k - 2] + err[k - 3]) + rad * (abs(centre[k - 2]) + abs(centre[k - 3])) + err[k - 5]
        centre.append(mid)
        err.append(shrink * e + eps)
        upper = top(k)
        lower = max(0.0, abs(mid) - err[k])
        if k % 5:
            value += low[k] * lower**2 if k % 2 == 0 else -high[k] * upper**2
        else:
            value += low[k] * (25 - upper**2) if k % 2 else -high[k] * (25 - lower**2)
    return value > 1e-9


def cover(t1: float, t2: float, rho: float, k0: int, loss: float) -> int:
    high, low = five_d(t1, k0) * (1 + 1e-12), five_d(t2, k0) * (1 - 1e-12)
    first = (3 + t2) / t2
    h = 0.1
    stack = [(0.0, 1.4, (2 * i + 1) * h, (2 * j + 1) * h, h, 0) for i in range(12) for j in range(8)]
    count = 0
    while stack:
        a0, a1, x, y, h, depth = stack.pop()
        if y - h > 0.727 * (x + h):
            continue
        rad = h * math.sqrt(2) * (1 + 1e-12)
        if a1 + math.hypot(x, y) + rad <= rho * (1 - 1e-12):
            continue
        count += 1
        if box_settled(a0, a1, complex(x, y), rad, k0, first, loss, high, low):
            continue
        need(depth < 40, f"Lemma 9: a box could not be settled for t from {t1} to {t2}")
        if a1 - a0 > h:
            mid = (a0 + a1) / 2
            stack += [(a0, mid, x, y, h, depth + 1), (mid, a1, x, y, h, depth + 1)]
        else:
            stack += [(a0, a1, x + i * h / 2, y + j * h / 2, h / 2, depth + 2) for i in (-1, 1) for j in (-1, 1)]
    return count


def part_e(rng: np.random.Generator, count: int, record: dict, all_slices: bool, mean_bound: float = 2.25, shrink: float = 1.0, loss_factor: float = 1.0) -> None:
    # the recursion for the power sums, and the region
    for a in five_configurations(rng, count, (0.01, 0.1, 0.5)):
        z = points(a)
        el = elementary(z)
        e1, e2 = el[1], el[2]
        s = power_sums(z, 30)
        mine = [5, e1, e1 * e1 - 2 * e2]
        mine.append(e1 * mine[2] - e2 * mine[1] + 3 * np.conj(e2))
        mine.append(e1 * mine[3] - e2 * mine[2] + np.conj(e2) * mine[1] - 4 * np.conj(e1))
        for k in range(5, 31):
            mine.append(e1 * mine[k - 1] - e2 * mine[k - 2] + np.conj(e2) * mine[k - 3] - np.conj(e1) * mine[k - 4] + mine[k - 5])
        need(np.allclose(mine, s, atol=1e-7), "N = 5: the recursion for S_k")
        q = 4 * abs(s[1]) ** 2 + abs(s[2]) ** 2
        if q < 7.4:
            need(abs(e1) < 1.37 and abs(e2) < 2.3, "N = 5: |e_1| or |e_2| outside the stated region")
    q_star = 25 * (sum(Fraction(1, comb(k + 1, 3)) for k in range(3, 3000) if in_b(5, 2, k)) + Fraction(3, 2 * comb(3000, 2)))
    need(q_star < Fraction(37, 5), "N = 5: Q* is not below 7.4")
    need(math.isclose((1 / math.sin(math.radians(54)) + 1 / math.sin(math.radians(18))) / 2, math.sqrt(5)), "sqrt 5")
    # the slices
    slices = record["five"]
    need(slices[0]["from"] == "0" and slices[-1]["to"] == "1", "the slices do not run from 0 to 1")
    need(all(x["to"] == y["from"] for x, y in zip(slices, slices[1:])), "the slices leave a gap")
    chosen = slices if all_slices else [slices[0], slices[9], slices[10], slices[-1]]
    total_boxes, worst = 0, 0.0
    for part in slices:
        t1, t2, rho, k0 = float(Fraction(part["from"])), float(Fraction(part["to"])), float(Fraction(part["rho"])), part["terms"]
        loss, direct = loss_bound(k0, t1, t2, mean_bound)
        need(direct <= loss, f"Lemma 9: L is below 20 (mean - min) for t from {t1} to {t2}")
        worst = max(worst, direct / loss)
        loss *= loss_factor
        # the tail of Phi from the definition
        for a in five_configurations(rng, count, (0.05, 0.3)):
            for t in (max(t1, 0.01), (t1 + t2) / 2, t2):
                tail = five_tail(a, t, k0)
                need(tail >= -loss - 1e-7, f"Lemma 9: the terms from K on lose more than L (t = {t})")
        # the enclosures of S_k, on configurations
        high, low = five_d(t1, k0), five_d(t2, k0)
        for a in five_configurations(rng, max(1, count // 2), (0.05, 0.2, 0.6)):
            z = points(a)
            el = elementary(z)
            e1, e2 = abs(el[1]), el[2]
            rad = float(rng.uniform(0.001, 0.05))
            c = e2 + rad * rng.uniform(0, 1) * np.exp(1j * rng.uniform(0, 2 * np.pi))
            a0, a1 = e1 * (1 - rng.uniform(0, 0.1)), e1 * (1 + rng.uniform(0, 0.1)) + 1e-12
            if box_settled(a0, a1, complex(c), rad, k0, (3 + t2) / t2, loss, high, low, shrink):
                for t in (max(t1, 0.01), t2):
                    need(phi_direct(a, 2, 1 + t) > -1e-7, "Lemma 9: a settled box contains a configuration with Phi <= 0")
            # the centres and radii themselves
            centre = [5 + 0j, 0j, -2 * c]
            err = [0.0, a1, a1 * a1 + 2 * rad]
            s = power_sums(z, k0)
            size = abs(c) + rad
            for k in range(3, k0):
                top = lambda i: min(5.0, abs(centre[i]) + err[i])  # noqa: E731
                if k == 3:
                    centre.append(-c * centre[1] + 3 * np.conj(c))
                    err.append(shrink * (a1 * top(2) + size * err[1] + 3 * rad))
                elif k == 4:
                    centre.append(-c * centre[2] + np.conj(c) * centre[1])
                    err.append(shrink * (a1 * top(3) + size * (err[2] + err[1]) + rad * abs(centre[2]) + 4 * a1))
                else:
                    centre.append(-c * centre[k - 2] + np.conj(c) * centre[k - 3] + centre[k - 5])
                    err.append(shrink * (a1 * (top(k - 1) + top(k - 4)) + size * (err[k - 2] + err[k - 3]) + rad * (abs(centre[k - 2]) + abs(centre[k - 3])) + err[k - 5]))
                need(abs(s[k] - centre[k]) <= err[k] + 1e-7, f"Lemma 9: S_{k} is outside its disk")
        if part in chosen:
            total_boxes += cover(t1, t2, rho, k0, loss)
    print(f"E: Lemma 9: L against 20 (mean - min): largest ratio {worst:.4f}; my boxes for {len(chosen)} of {len(slices)} slices: {total_boxes}")


def g2(y: float, t: float) -> float:
    """2 g'' by the formula of Lemma 7."""
    big = -math.log(y) if t == 0 else (1 - y**t) / t
    return (3 - 4 * y) + t * (2 - 2 * y) - big * ((1 - 2 * y) + t * (3 - 4 * y) + t * t * (2 - 2 * y))


def g(theta: float, t: float) -> float:
    y = math.cos(theta / 2) ** 2
    return y * math.log(y) if t == 0 else (y ** (1 + t) - y) / t


def part_f(rng: np.random.Generator, count: int, record: dict, ratio: float = (3 + math.sqrt(5)) / 2) -> None:
    for t in (0.0, 0.02, 0.2, 0.4, 0.9):
        for deg in (40, 72, 100, 144, 170):
            th, step = math.radians(deg), 1e-4
            numeric = (g(th + step, t) - 2 * g(th, t) + g(th - step, t)) / step**2
            need(abs(2 * numeric - g2(math.cos(th / 2) ** 2, t)) < 1e-5, f"Lemma 7: the formula for g'' at {deg} degrees, t = {t}")
    for part in record["five"]:
        t1, t2, rho, k0 = float(Fraction(part["from"])), float(Fraction(part["to"])), float(Fraction(part["rho"])), part["terms"]
        if part["near"] == "curvature":
            a = 0.8 * math.asin(rho)
            for t in np.linspace(t1, t2, 9):
                alpha = [min(g2(math.cos(th / 2) ** 2, t) for th in np.linspace(math.radians(deg) - a, math.radians(deg) + a, 201)) for deg in (72, 144)]
                need(alpha[0] > 0 and alpha[0] + ratio * min(alpha[1], 0) > 0, f"(6) fails at t = {t}, rho = {rho}")
        for a in five_configurations(rng, count, (0.002, 0.01, 0.03)):
            z = points(a)
            el = elementary(z)
            size = abs(el[1]) + abs(el[2])
            if not 1e-6 < size <= rho:
                continue
            angles = np.sort(np.angle(z) % (2 * np.pi))
            nearest = np.round(angles / (2 * np.pi / 5))
            delta = angles - nearest * 2 * np.pi / 5
            need(sorted(nearest % 5) == [0, 1, 2, 3, 4], "Lemma 7: two roots in one arc")
            need(np.all(np.abs(delta) <= 0.4 * math.asin(size) + 1e-9), "Lemma 7: a root is farther than (2/5) arcsin")
            order = np.argsort(nearest % 5)
            dl = delta[order]
            a1 = sum((dl[(i + 1) % 5] - dl[i]) ** 2 for i in range(5))
            a2 = sum((dl[(i + 2) % 5] - dl[i]) ** 2 for i in range(5))
            need(a2 <= ratio * a1 * (1 + 1e-9) + 1e-15, "Lemma 7: A_2 > ((3 + sqrt 5)/2) A_1")
            for t in (max(t1, 0.01), t2):
                need(phi_direct(a, 2, 1 + t) > 0, f"near the pentagon Phi <= 0 at t = {t}")
            if part["near"] == "power sums":
                # the inequality of Lemma 8: sum over B of |d_k(t1)| T_k <= d_1(t2) |e_1|^2 + |S_2|^2
                last = 4000
                d = five_d(t1, last + 1)
                power = np.abs(power_sums(z, last)) ** 2
                left = 25 * d[last + 1] * (last + 1 + 1 + t1) / (2 * (1 + t1))
                for k in range(3, last + 1):
                    if in_b(5, 2, k):
                        left += d[k] * (25 - power[k] if k % 5 == 0 else power[k])
                need(left <= (3 + t2) / t2 * power[1] + power[2], f"Lemma 8: the inequality fails for t from {t1} to {t2}")
    for t1 in (0.4, 0.7):
        s = 1 + t1
        d = five_d(t1, 200001)
        ks = np.arange(40, 200001)
        partial = float((d[40:200001] * (ks**2 - s * s)).sum())
        closed = d[40] * (40**2 - s * s) * (40 + s - 1) / (2 * (s - 1))
        rest = d[200001] * (200001**2 - s * s) * (200001 + s - 1) / (2 * (s - 1))
        need(abs(partial + rest - closed) < 1e-9 * closed, "Lemma 8: the closed form of the sum of |d_k|(k^2 - s^2)")


# ------------------------------------------------------------------ G


def part_g(rng: np.random.Generator, count: int, below: float = 0.02) -> None:
    for n in range(5, 10):
        m = n // 2
        base = ngon(n)
        for p in (2 * m - 2 + 0.02, 2 * m - 1.5, 2 * m - 1, 2 * m - 0.3, 2 * m - 0.01):
            e0 = energy(base, p)
            for a in configurations(n, rng, count, (0.003, 0.03, 0.1, 0.3, 1.0)):
                need(energy(a, p) > e0 - 1e-10, f"N = {n}, p = {p}: a configuration with less energy than the N-gon")
            # descent from random starts
            for _ in range(max(1, count // 4)):
                a = rng.uniform(0, np.pi, n)
                value, step = energy(a, p), 0.3
                while step > 1e-5:
                    trial = a + step * rng.normal(size=n)
                    new = energy(trial, p)
                    if new < value:
                        a, value = trial, new
                    else:
                        step *= 0.97
                need(value > e0 - 1e-9, f"N = {n}, p = {p}: descent went below the N-gon")
        # the Corollary: e_m = u, e_{N-m} = conj(u), the other e_k zero
        for u in (0.05, 0.02 * np.exp(0.7j) if n % 2 else 0.02):
            coefficients = np.zeros(n + 1, dtype=complex)
            coefficients[0], coefficients[n] = 1, (-1) ** n
            coefficients[m] = (-1) ** m * u
            coefficients[n - m] = (-1) ** (n - m) * np.conj(u)  # the same entry if N = 2m, where u is real
            z = np.roots(coefficients)
            need(np.allclose(np.abs(z), 1, atol=1e-9), "Corollary: the points are not on the circle")
            s = power_sums(z, m)
            need(np.allclose(s[1:m], 0, atol=1e-9) and abs(abs(s[m]) - m * abs(u)) < 1e-9, "Corollary: the power sums")
            a = np.angle(z) / 2
            need(abs(energy(a, 2 * m - 2) - energy(base, 2 * m - 2)) < 1e-9, "Corollary: the energies differ at p = 2m - 2")
            need(energy(a, 2 * m - 2 - below) < energy(base, 2 * m - 2 - below) - 1e-12, f"Corollary: no less energy just below 2m - 2 (N = {n})")
            need(energy(a, 2 * m - 2 + 0.02) > energy(base, 2 * m - 2 + 0.02), "Corollary: no more energy just above 2m - 2")


# ------------------------------------------------------------------ main


def run(more: bool) -> None:
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    rng = np.random.default_rng(20261226)
    count = 12 if more else 3
    part_a(rng, count)
    print("A: Lemma 1, (1), (2), the set B and Phi >= Q - (sum over B) hold")
    part_b(rng, 10 * count)
    print("B: Lemma 2 holds on configurations, N = 5 to 12")
    part_c(rng, 10 * count, record)
    print("C: Lemmas 3, 4, 5 hold")
    part_d(400 if more else 120)
    print("D: Lemma 6: the constants hold")
    part_e(rng, 4 * count, record, all_slices=more)
    part_f(rng, 10 * count, record)
    print("F: Lemmas 7 and 8: formulas and sampled inequalities hold")
    part_g(rng, 20 * count)
    print("G: no configuration below the N-gon for N = 5 to 9; the Corollary's configurations are below it just under 2m - 2")


def self_test() -> None:
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    coarse = json.loads(json.dumps(record))
    coarse["cuts"]["6"] = [coarse["cuts"]["6"][0], coarse["cuts"]["6"][-1]]
    large = json.loads(json.dumps(record))
    large["cuts"]["6"] = [large["cuts"]["6"][-1]]

    def fresh() -> np.random.Generator:
        return np.random.default_rng(7)

    wrong = [
        ("B with the parity exchanged", lambda: part_a(fresh(), 2, flip_b=True)),
        ("w_j = C(2m, m-j+1)", lambda: part_a(fresh(), 1, shift_w=1)),
        ("(5) with half of sigma", lambda: part_b(fresh(), 20, sigma_factor=0.5)),
        ("Lemma 4 with a wrong factor", lambda: part_c(fresh(), 1, record, n_top=6, wrong_sum=True)),
        ("N = 6 with only the first and the last cut point", lambda: part_c(fresh(), 1, coarse, n_top=6)),
        ("N = 6 with the last cut point alone", lambda: part_c(fresh(), 1, large, n_top=6)),
        ("Lemma 6 with 0.11 for the first term of kappa", lambda: part_d(41, ("0.11", "0.019", "0.004", "0.150"))),
        ("Lemma 9 with -5 in place of 9/4 for the mean", lambda: part_e(fresh(), 2, record, False, mean_bound=-5.0)),
        ("Lemma 9 with a tenth of the radii", lambda: part_e(fresh(), 6, record, False, shrink=0.1)),
        ("Lemma 7 with the ratio 1 in place of (3 + sqrt 5)/2", lambda: part_f(fresh(), 20, record, ratio=1.0)),
        ("the Corollary above 2m - 2 in place of below", lambda: part_g(fresh(), 1, below=-0.02)),
    ]
    for name, call in wrong:
        try:
            call()
        except Wrong as error:
            print(f"noticed: {name} ({error})")
        else:
            raise SystemExit(f"NOT noticed: {name}")
    print(f"self-test: {len(wrong)} wrong statements noticed")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--more", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    try:
        run(args.more)
    except Wrong as error:
        print(f"WRONG: {error}")
        return 1
    print("all parts hold")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
