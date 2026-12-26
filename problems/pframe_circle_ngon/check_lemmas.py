"""Test each numbered statement of PROOF.md on small cases, computing both sides from the definitions in STATEMENT.md.

Run from the repo root:
    uv run python problems/pframe_circle_ngon/check_lemmas.py              # about 15 s
    uv run python problems/pframe_circle_ngon/check_lemmas.py --self-test  # wrong variants must be noticed

Floating point with numpy: a test of the written proof against slips, not a part of it. Energies are sums of |cos|^p over pairs of
points. Fourier coefficients come from numerical integration, elementary symmetric functions from polynomial coefficients. Nothing
is imported from verify.py or search.py.
"""

from __future__ import annotations

import sys
from collections.abc import Callable
from math import asin, comb, cos, pi, sqrt

import numpy as np

SEED = 20261226
RNG = np.random.default_rng(SEED)
WRONG = ""  # name of the wrong variant under test


def variant(name: str, right: float, wrong: float) -> float:
    return wrong if name == WRONG else right


def energy(z: np.ndarray, p: float) -> float:
    """The p-frame energy of the lines with directions a_i, where z_i = exp(2 i a_i); all ordered pairs, the diagonal too."""
    a = np.angle(z) / 2
    return float((np.abs(np.cos(a[:, None] - a[None, :])) ** p).sum())


def ngon(n: int) -> np.ndarray:
    return np.exp(2j * pi * np.arange(n) / n)


def fourier(p: float, last: int) -> np.ndarray:
    """c_0, ..., c_last with |cos(x/2)|^p = c_0 + 2 (c_1 cos x + c_2 cos 2x + ...), by the trapezoid rule."""
    size = 1 << 18
    x = 2 * pi * np.arange(size) / size
    return np.fft.rfft(np.abs(np.cos(x / 2)) ** p).real[: last + 1] / size


def configurations(n: int, count: int) -> list[np.ndarray]:
    """Random points, points near the N-gon, and points with few distinct positions; rotated so that their product is 1."""
    out = []
    for i in range(count):
        if i % 3 == 0:
            a = RNG.uniform(0, 2 * pi, n)
        elif i % 3 == 1:
            a = 2 * pi * np.arange(n) / n + RNG.normal(
                0, 10 ** RNG.uniform(-2, 0) / 2, n
            )
        else:
            spots = int(RNG.integers(2, n))
            a = 2 * pi * RNG.integers(0, spots, n) / spots + RNG.normal(0, 0.05, n)
        a -= a.sum() / n
        out.append(np.exp(1j * a))
    return out


def power_sums(z: np.ndarray, last: int) -> np.ndarray:
    return np.array([(z**k).sum() for k in range(last + 1)])


def symmetric(z: np.ndarray) -> np.ndarray:
    """e_0, ..., e_N from the coefficients of prod (x - z_i)."""
    c = np.poly(z)
    return c * (-1.0) ** np.arange(len(c))


def close(a: complex, b: complex, eps: float = 1e-7) -> bool:
    return abs(a - b) <= eps * (1 + abs(a) + abs(b))


def in_b(n: int, k: int) -> bool:
    m = n // 2
    return k > m and ((k - m) % 2 == 0) == (k % n == 0)


def bound_d(m: int, k: int) -> float:
    return 1 / comb(k + m - 1, 2 * m - 1)


def lemma1() -> None:
    """The energy as a series in the power sums, the signs of the coefficients and their bounds."""
    for n in (5, 6, 7, 8, 9):
        m = n // 2
        for t in (0.03, 0.4, 0.97):
            p = 2 * (m - 1 + t)
            c = fourier(p, 3000)
            for z in configurations(n, 6):
                s = np.abs(power_sums(z, 3000)) ** 2
                base = np.where(np.arange(3001) % n == 0, float(n * n), 0.0)
                right = 2 * (c[1:] * (s - base)[1:]).sum()
                rest = (
                    4 * abs(c[3000]) * 3000 * n * n + 1e-7
                )  # more than the sum over k > 3000
                left = energy(z, p) - energy(ngon(n), p)
                assert abs(left - variant("series", 1, 1.01) * right) < rest, (n, p)
            for k in range(1, 12):
                ratio = c[k] / c[m]
                if k <= m:
                    assert (
                        ratio
                        >= variant("low", comb(2 * m, m - k), comb(2 * m, m - k) * 1.4)
                        - 1e-6
                    )
                else:
                    assert (-1) ** (k - m) * ratio > 0
                    assert (
                        abs(ratio)
                        <= variant("high", bound_d(m, k), 0.9 * bound_d(m, k)) + 1e-9
                    )


def lemma2() -> None:
    """Newton's identities as used, e_{N-k} = conj e_k, and the majorants."""
    for n in range(5, 12):
        m = n // 2
        for z in configurations(n, 9):
            s, e = power_sums(z, 4 * n), symmetric(z)
            assert close(e[n], 1)
            for k in range(1, n):
                assert close(e[n - k], np.conj(e[k]))
                total = sum((-1) ** (i - 1) * e[k - i] * s[i] for i in range(1, k + 1))
                assert close(k * e[k], total)
            for k in range(n + 1, 4 * n):
                total = sum((-1) ** (j - 1) * e[j] * s[k - j] for j in range(1, n + 1))
                assert close(s[k], total, 1e-6)
            major = [1.0]
            for k in range(1, m + 1):
                major.append(sum(abs(s[i]) * major[k - i] for i in range(1, k + 1)) / k)
                assert abs(e[k]) <= major[k] + 1e-9
            sigma = sum(abs(e[1:n]))
            assert sigma <= 2 * sum(major[1:]) + 1e-9
            for turns in range(1, 4):
                for r in range(-m, m + 1):
                    k = turns * n + r
                    if r:
                        assert (
                            abs(s[k])
                            <= abs(s[abs(r)])
                            + variant("turns", turns, 0.2) * n * sigma
                            + 1e-7
                        )
                    else:
                        assert n * n - abs(s[k]) ** 2 <= (turns * n * sigma) ** 2 + 1e-7
                        assert n - abs(s[k]) <= turns * n * sigma + 1e-7


def lemma3() -> None:
    """The inequality of (3): the sum over B is below Q. Tested for N >= 6 on configurations and on the worst ones found."""
    for n in range(6, 13):
        m = n // 2
        last = 30 * n
        ks = [k for k in range(m + 1, last) if in_b(n, k)]
        tail = n * n * (2 * m - 1) / ((2 * m - 2) * comb(last + m - 2, 2 * m - 2))
        worst = 0.0
        for z in configurations(n, 300):
            for _ in range(2):
                s = np.abs(power_sums(z, last)) ** 2
                q = sum(comb(2 * m, m - j) * s[j] for j in range(1, m + 1))
                total = sum(
                    bound_d(m, k) * (n * n - s[k] if k % n == 0 else s[k]) for k in ks
                )
                if q > 1e-4:
                    worst = max(worst, total / q)
                    assert (
                        total + min(tail, 0.05 * q) <= variant("main", 1, 0.05) * q
                    ), (n, total / q)
                z = z * np.exp(1j * RNG.normal(0, 0.1, n))
        assert worst < 0.75


def lemma4() -> None:
    """The closed sums used for the tails."""
    for r in (3, 5, 9):
        for a in (12, 20):
            direct = sum(1 / comb(x, r) for x in range(a, 20000))
            assert close(
                direct, r / ((r - 1) * comb(a - 1, r - 1)), 1e-6 if r > 3 else 1e-5
            )
            if r > 3:
                direct = sum(x * (x - 1) / comb(x, r) for x in range(a, 20000))
                assert close(
                    direct, r * (r - 1) * (r - 2) / ((r - 3) * comb(a - 3, r - 3)), 1e-3
                )
    for s in (1.1, 1.45, 1.9):
        d = [0.0, 0.0, 1.0]
        for k in range(2, 400000):
            d.append(d[-1] * (k - s) / (k + s + 1))
        arr = np.array(d)
        k = np.arange(len(arr))
        for start in (3, 40):
            assert close(
                arr[start:].sum(),
                variant("closed", 1, 1.01) * d[start] * (start + s) / (2 * s),
                1e-4,
            )
        if s > 1.4:
            right = d[40] * (1600 - s * s) * (40 + s - 1) / (2 * (s - 1))
            assert abs((arr[40:] * (k[40:] ** 2 - s * s)).sum() / right - 1) < 1e-3


def lemma6() -> None:
    """N >= 80: the numbers in the hand estimate, and T_k <= Q (1 + 6.16 n)^2 on configurations with Q <= 2m + 3."""
    for m in (40, 41, 60, 200):
        for n in (2 * m, 2 * m + 1):
            total = sum(bound_d(m, k) for k in range(m + 1, 12 * n) if in_b(n, k))
            assert n * n * total <= 2 * m + 3
        kappa = 1 + sum(m / ((m - i) * sqrt(comb(2 * m, i))) for i in range(1, m))
        assert kappa <= variant("kappa", 1.3, 1.1)
    for n in (80, 81):
        m = n // 2
        hits = 0
        for _ in range(60):
            # small e_m, e_{m-1}, e_{m-2}, the others zero: such a polynomial has all its roots on the unit circle (as in Lemma 7).
            # The power sums come from Newton's identities (tested in lemma2), since rounding in S_1 would be magnified by C(2m, m-1).
            e = np.zeros(n + 1, dtype=complex)
            e[0] = e[n] = 1
            for j, weight in ((m, 1), (m - 1, 9), (m - 2, 57)):
                e[j] = (
                    10 ** RNG.uniform(-3, 0)
                    * 9
                    / j
                    / weight
                    * np.exp(1j * RNG.uniform(0, 6))
                )
                e[n - j] = np.conj(e[j])
            if n == 2 * m:
                e[m] = e[m].real
            s = np.zeros(4 * n, dtype=complex)
            for k in range(1, 4 * n):
                s[k] = sum(
                    (-1) ** (j - 1) * e[j] * s[k - j]
                    for j in range(1, min(k, n + 1))
                    if e[j] != 0
                )
                if k <= n:
                    s[k] += (-1) ** (k - 1) * k * e[k]
            s = np.abs(s)
            q = sum(comb(2 * m, m - j) * s[j] ** 2 for j in range(1, m + 1))
            if not 1e-9 < q <= 2 * m + 3 or np.abs(e[1:n]).sum() >= 1:
                continue
            hits += 1
            for k in range(m + 1, 4 * n):
                turns = (k + m) // n
                value = n * n - s[k] ** 2 if k % n == 0 else s[k] ** 2
                assert value <= q * (1 + variant("6.16", 6.16, 1) * turns) ** 2 + 1e-6
        assert hits >= 10


def second_derivative(t: float, x: float, h: float = 1e-4) -> float:
    def g(u: float) -> float:
        y = cos(u / 2) ** 2
        return (y ** (1 + t) - y) / t

    return (g(x + h) - 2 * g(x) + g(x - h)) / (h * h)


def lemma7() -> None:
    """N = 5 near the pentagon: positions of the points, the formula for g'', and the inequality between the two sums of squares."""
    for _ in range(300):
        d = RNG.normal(0, 1, 5)
        one = ((np.roll(d, -1) - d) ** 2).sum()
        two = ((np.roll(d, -2) - d) ** 2).sum()
        assert two <= variant("ratio", (3 + sqrt(5)) / 2, 2.2) * one + 1e-9
    d = np.cos(2 * pi * np.arange(5) / 5)
    assert ((np.roll(d, -2) - d) ** 2).sum() > 2.6 * ((np.roll(d, -1) - d) ** 2).sum()
    seen = 0
    for _ in range(3000):
        a = 2 * pi * np.arange(5) / 5 + RNG.normal(0, 0.05, 5)
        z = np.exp(1j * (a - a.sum() / 5))
        e = np.abs(symmetric(z))
        rho = e[1] + e[2]
        if rho < 0.2:
            seen += 1
            away = np.abs(np.angle(z**5)) / 5
            assert away.max() <= variant("arc", 0.4, 0.2) * asin(rho) + 1e-9
            assert sorted(np.round(np.angle(z) / (2 * pi / 5)).astype(int) % 5) == [
                0,
                1,
                2,
                3,
                4,
            ]
    assert seen > 300
    for t in (0.01, 0.2, 0.4):
        for x in (1.0, 1.3, 2.3, 2.7):
            y = cos(x / 2) ** 2
            b = 1 - 2 * y + t * (3 - 4 * y) + t * t * (2 - 2 * y)
            m = (1 - y**t) / t
            right = (3 - 4 * y + t * (2 - 2 * y) - m * b) / 2
            assert abs(second_derivative(t, x) - right) < 1e-5 * variant("curve", 1, 0)


def phi(z: np.ndarray, t: float) -> float:
    """(E(z) - E(pentagon))/(2 c_2) for N = 5 and p = 2 + 2t."""
    p = 2 + 2 * t
    return (energy(z, p) - energy(ngon(5), p)) / (2 * fourier(p, 2)[2])


def lemma89() -> None:
    """N = 5: phi > 0 away from the pentagon, also in the limit t -> 0; and the bound for the tail of the series."""
    scale = {
        t: 2 * fourier(2 + 2 * t, 2)[2] for t in (0.001, 0.02, 0.1, 0.3, 0.6, 0.95)
    }
    for t, c in scale.items():
        p = 2 + 2 * t
        base = energy(ngon(5), p)
        worst = 9.0
        for z in configurations(5, 3000):
            s = np.abs(power_sums(z, 2))
            q = (3 + t) / t * s[1] ** 2 + s[2] ** 2
            if q > 1e-3:
                worst = min(worst, (energy(z, p) - base) / c / q)
        assert worst > variant("phi", 0.02, 0.7), (t, worst)
    for t in (0.0, 0.1, 0.5):
        for start in (20, 40):
            d = [1.0]
            for k in range(2, 4000):
                d.append(d[-1] * (k - 1 - t) / (k + 2 + t))
            k = np.arange(start, 4000)
            r = np.array(d)[start - 2 : 3998] / d[start - 2]
            x = np.linspace(1e-3, pi, 4001)
            h = (r[:, None] * np.cos(k[:, None] * x[None, :])).sum(axis=0)
            assert (np.abs(h) <= variant("abel", 1, 0.4) / np.sin(x / 2) + 1e-3).all()
            average = (np.interp(3 * pi / 5, x, h) + np.interp(pi / 5, x, h)) / 2
            assert average <= sqrt(5)
            assert -h.min() < 0.4 * start


def corollary() -> None:
    """Just below p = 2m - 2 the N-gon is not a minimum: a configuration with S_1 = ... = S_{m-1} = 0 has less energy."""
    for n in range(5, 12):
        m = n // 2
        # points with e_m = u, e_{N-m} = conj u and the other e_k zero: the roots of x^N + (-1)^m u x^{N-m} + ... + (-1)^N
        c = np.zeros(n + 1, dtype=complex)
        c[0], c[n] = 1, (-1) ** n
        c[m] += (-1) ** m * 0.3
        if n - m != m:
            c[n - m] += (-1) ** (n - m) * 0.3
        z = np.roots(c)
        assert np.abs(np.abs(z) - 1).max() < 1e-6
        z = z / np.abs(z)
        s = np.abs(power_sums(z, m))
        assert s[1:m].max(initial=0) < 1e-6 and s[m] > 0.5
        assert energy(z, 2 * m - 2 - 0.01) < energy(
            ngon(n), 2 * m - 2 - 0.01
        ) - 1e-7 * variant("below", 1, 1e7)
        assert energy(z, 2 * m - 2 + 0.01) > energy(ngon(n), 2 * m - 2 + 0.01) + 1e-7


PARTS = [lemma1, lemma2, lemma3, lemma4, lemma6, lemma7, lemma89, corollary]
VARIANTS = {
    "series": lemma1, "low": lemma1, "high": lemma1, "turns": lemma2, "main": lemma3, "closed": lemma4, "kappa": lemma6, "6.16": lemma6,
    "ratio": lemma7, "arc": lemma7, "curve": lemma7, "phi": lemma89, "abel": lemma89, "below": corollary,
}  # fmt: skip


def run(part: Callable[[], None]) -> None:
    """Each part has its own fixed random numbers, so that its outcome does not depend on what ran before."""
    global RNG
    RNG = np.random.default_rng(SEED)
    part()


def main(argv: list[str] | None = None) -> int:
    global WRONG
    args = sys.argv[1:] if argv is None else argv
    if "--self-test" in args:
        missed = []
        for name, part in VARIANTS.items():
            WRONG = name
            try:
                run(part)
                missed.append(name)
            except AssertionError:
                pass
            finally:
                WRONG = ""
        print(
            f"{len(VARIANTS) - len(missed)} of {len(VARIANTS)} wrong variants noticed",
            *missed,
        )
        return 1 if missed else 0
    for part in PARTS:
        run(part)
        print("ok:", (part.__doc__ or "").split("\n")[0])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
