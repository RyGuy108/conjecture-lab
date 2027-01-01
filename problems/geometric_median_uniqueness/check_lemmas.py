"""Test the steps of PROOF.md on examples, from the definitions.

Run from the repo root: uv run python problems/geometric_median_uniqueness/check_lemmas.py [--self-test]

This proves nothing; it looks for mistakes. --self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import math
import sys
from collections.abc import Callable
from fractions import Fraction
from itertools import combinations, permutations

import numpy as np

Array = np.ndarray
TINY = 1e-9


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def length(x: Array) -> Array:
    return np.sqrt((x * x).sum(-1))


def sphere(rng: np.random.Generator, count: int, d: int) -> Array:
    u = rng.normal(size=(count, d))
    return u / length(u)[:, None]


def field(p: Array) -> Array:
    """G(p) = chi sum_i a_i p_i, from the definitions of s_jk, chi and a_i, by loops."""
    n = len(p)
    chi = 1.0
    for j, k in combinations(range(n), 2):
        chi *= ((p[j] @ p[j]) * (p[k] @ p[k]) - (p[j] @ p[k]) ** 2) ** 2
    out = np.zeros(p.shape[1])
    for i in range(n):
        out += sum((p[i] @ p[j]) ** 2 for j in range(n)) * p[i]
    return chi * out


def derivatives(p: Array) -> list[Array]:
    """The matrices B_i, by central differences."""
    h = 1e-6
    out = []
    for i in range(len(p)):
        b = np.zeros((p.shape[1],) * 2)
        for c in range(p.shape[1]):
            step = np.zeros_like(p)
            step[i, c] = h
            b[:, c] = (field(p + step) - field(p - step)) / (2 * h)
        out.append(b)
    return out


def smooth(y: Array, lam: float) -> Array:
    return y / np.sqrt((y * y).sum(-1) + lam * lam)[..., None]


def force(z: Array, x: Array, lam: float, eps: float) -> Array:
    """f(x) of section 3."""
    p = smooth(z - x, lam)
    return p.sum(0) + eps * field(p)


def solve(z: Array, lam: float, eps: float, start: Array, c: Array | float = 0.0) -> Array | None:
    """A zero of f(x) - c near a start, by Newton steps with halving, first for larger lambda."""
    x = start.copy()
    steps = [lam * 10**k for k in range(6, 0, -1) if lam * 10**k < 1] + [lam]
    for now in steps:
        for _ in range(80):
            value = force(z, x, now, eps) - c
            size = float(length(value))
            if size < 1e-12:
                break
            jac = np.zeros((len(x),) * 2)
            h = 1e-5 * max(now, 1e-6)
            for i in range(len(x)):
                e = np.zeros(len(x))
                e[i] = h
                jac[:, i] = (force(z, x + e, now, eps) - force(z, x - e, now, eps)) / (2 * h)
            move = np.linalg.lstsq(jac, -value, rcond=None)[0]
            part = 1.0
            while part > 1e-12 and float(length(force(z, x + part * move, now, eps) - c)) >= size:
                part /= 2
            if part <= 1e-12:
                break
            x = x + part * move
    return x if float(length(force(z, x, lam, eps) - c)) < 1e-7 else None


def median_by_descent(z: Array) -> Array:
    """The geometric median of a small profile: the best ideal point, or the limit of Weiszfeld's iteration from the centroid."""
    total = lambda x: float(length(z - x).sum())
    x = z.mean(0) + 1e-3
    for _ in range(20000):
        w = 1 / np.maximum(length(z - x), 1e-14)
        new = w @ z / w.sum()
        if float(length(new - x)) < 1e-14:
            break
        x = new
    best = min(z, key=total)
    return best if total(best) <= total(x) + 1e-12 else x


def in_subdifferential(p: Array, y: Array, others: Array) -> bool:
    """p is in D(y) if |w| >= |y| + p.(w - y) for all w; tested for the given w and for multiples of p, y and 0."""
    far = np.vstack([others, others * 100, p[None] * 100, y[None] * 2, 0 * y[None]])
    return bool(np.all(length(far) >= length(y) + (far - y) @ p - 1e-9))


def section_1(change: str = "") -> None:
    """The axioms, collinear profiles and majorities for the rule (2)."""
    rng = np.random.default_rng(1)
    for _ in range(150):
        n, d = int(rng.integers(3, 8)), int(rng.integers(2, 5))
        p = sphere(rng, n, d) * rng.choice([1.0, 0.7], (n, 1))
        q = np.linalg.qr(rng.normal(size=(d, d)))[0]
        need(bool(np.allclose(field(p @ q.T), q @ field(p), atol=1e-12)), "F commutes with isometries")
        need(bool(np.allclose(field(p[rng.permutation(n)]), field(p), atol=1e-12)), "F is symmetric")
        # Maskin monotonicity: p_i in D(z_i - x) stays in D(z'_i - x) when z'_i is on the segment from z_i to x
        y, others = rng.normal(size=d), rng.normal(size=(50, d))
        unit = y / length(y)
        need(in_subdifferential(unit, y, others), "D(y)")
        for t in (0.0, 0.3, 1.0):
            moved = t * y if change != "past x" else (t - 0.5) * y
            need(in_subdifferential(unit, moved, others), "D(y) on the segment")
        inner = 0.6 * sphere(rng, 1, d)[0]
        need(in_subdifferential(inner, 0 * y, others) and not in_subdifferential(inner, y, others), "D(0) is the ball")
    for _ in range(300):
        # collinear profiles on a line of whole numbers: the rule by chi = 0, GM by the sum of the distances
        n = int(rng.integers(3, 8))
        z = np.sort(rng.integers(0, 5, n))
        for x in range(-1, 6):
            away = [1 if t > x else -1 for t in z if t != x]
            here = n - len(away)
            chosen = abs(sum(away)) <= here if change != "strict" else abs(sum(away)) < here
            need(chosen == (abs(z - x).sum() == min(abs(z - w).sum() for w in range(-1, 6))), "collinear profiles")
    for _ in range(100):
        n, d = int(rng.integers(3, 9)), int(rng.integers(2, 4))
        m = n // 2 + 1
        others = sphere(rng, n - m, d)
        same = -others.sum(0) / m
        p = np.vstack([others, [same] * m])
        need(float(length(same)) < 1 and float(length(field(p))) < 1e-15 and float(length(p.sum(0))) < TINY, "majorities")


def section_2(change: str = "") -> None:
    """Lemma 1, with the K that its proof uses at the given p."""
    rng = np.random.default_rng(2)
    smallest = math.inf
    for case in range(1500):
        n, d = int(rng.integers(3, 7)), int(rng.integers(2, 5))
        p = sphere(rng, n, d) * (1 if case % 3 else rng.random((n, 1)) ** 0.3)
        if case % 4 == 1:  # two nearly parallel vectors
            p[1] = rng.choice([1, -1]) * p[0] + rng.choice([0.3, 0.03]) * rng.normal(size=d)
            p[1] /= max(1, float(length(p[1])))
        b = derivatives(p)
        s = np.array([[(p[j] @ p[j]) * (p[k] @ p[k]) - (p[j] @ p[k]) ** 2 for k in range(n)] for j in range(n)])
        pairs = [s[j, k] for j, k in combinations(range(n), 2)]
        need(max(pairs) <= 1 + TINY and min(pairs) >= -TINY, "0 <= s <= 1")
        big = max(np.linalg.norm(m, 2) for m in b)
        need(big <= 60 * min(pairs) + 1e-7, "(3) with a moderate constant")
        if min(pairs) < 1e-6:
            continue
        constant = max(1.0, big / min(pairs))
        eps = 1 / (16 * n * constant)
        t = 10.0 ** rng.uniform(-4, 4, n)
        order = np.argsort(-t)
        first, second = order[0], order[1]
        eye = np.eye(d)
        a = [eye - np.outer(v, v) for v in p]
        total = sum(ti * ai for ti, ai in zip(t, a, strict=True))
        m = sum(ti * (eye + eps * bi) @ ai for ti, bi, ai in zip(t, b, a, strict=True))
        inv = np.linalg.inv(eye + eps * b[first])
        s12 = s[first, second]
        need(np.linalg.det(inv) > 0 and np.linalg.norm(inv, 2) <= 2, "N")
        bound = s12 * t[second] / (4 if change != "smaller error" else 4e5)
        need(np.linalg.norm(inv @ m - total, 2) <= bound + 1e-8 * t[first], "(4)")
        low = np.linalg.eigvalsh(total)[0]
        need(low >= s12 * t[second] * (0.5 if change != "larger bound" else 1.5) - 1e-8 * t[first], "(5)")
        both = inv @ m
        gap = np.linalg.eigvalsh((both + both.T) / 2 - total / 2)[0]
        need(gap >= -1e-8 * t[first], "Lemma 1")
        smallest = min(smallest, low / (s12 * t[second]))
    need(smallest < 1.3, "(5) is nearly attained up to a small factor")


def section_3(change: str = "") -> None:
    """Lemma 2: -Df = M, and one solution from many starts."""
    rng = np.random.default_rng(3)
    for _ in range(40):
        n, d = int(rng.integers(3, 7)), int(rng.integers(2, 4))
        z, x, lam, eps = rng.normal(size=(n, d)), rng.normal(size=d), float(rng.uniform(0.05, 1)), 0.01
        p = smooth(z - x, lam)
        t = 1 / np.sqrt(((z - x) ** 2).sum(1) + lam * lam)
        eye = np.eye(d)
        m = sum(ti * (eye + eps * b) @ (eye - np.outer(v, v) * (change != "no projection")) for ti, b, v in zip(t, derivatives(p), p, strict=True))
        h = 1e-5
        df = np.column_stack([(force(z, x + h * e, lam, eps) - force(z, x - h * e, lam, eps)) / (2 * h) for e in eye])
        need(bool(np.allclose(-df, m, atol=1e-6)), "-Df = M")
    for case in range(30):
        n, d = 5 + case % 2, 2 + case % 3 // 2
        z = rng.normal(size=(n, d))
        if case % 5 == 4:
            z[:, 1:] = 0  # a collinear profile
        c = sphere(rng, 1, d)[0] * rng.uniform(0, 0.9)
        found = [solve(z, 0.1, 1 / 200, 3 * rng.normal(size=d), c) for _ in range(5)]
        need(all(x is not None for x in found), "a solution from every start")
        need(max(float(length(x - found[0])) for x in found) < 1e-6, "Lemma 2, one solution")
        far = sphere(rng, 1, d)[0] * 1e4
        need(float(-force(z, far, 0.1, 1 / 200) @ far) / 1e4 > n - 0.01, "the field far away")


def section_4(change: str = "") -> None:
    """Lemma 3 through its statement: the same outcome from several starts, and Maskin monotonicity of this outcome."""
    rng = np.random.default_rng(4)
    for _ in range(200):  # the points z_i^lambda
        d, lam = int(rng.integers(2, 5)), float(rng.uniform(0.001, 0.99))
        q = (1 - lam) * sphere(rng, 1, d)[0] * rng.choice([1, 0.5])
        y = lam * q / math.sqrt(1 - q @ q)
        need(bool(np.allclose(smooth(y, lam), q)) and float(length(y)) <= math.sqrt(lam / (2 - lam)) + TINY, "z_i^lambda")
    lam, eps = 1e-7, 1 / 200

    def outcome(z: Array, start: Array) -> Array | None:
        if change != "weights by distance":
            return solve(z, lam, eps, start)
        # a rule that is not Maskin monotonic: the weight of agent i grows with the distance
        x = start.copy()
        for _ in range(3000):
            w = (1 + length(z - x)) / np.maximum(length(z - x), 1e-9)
            x = w @ z / w.sum()
        return x

    tested = 0
    for case in range(30):
        n, d = 5 + case % 3, 2 + case % 2
        z = rng.normal(size=(n, d))
        found = [outcome(z, z.mean(0) + k * rng.normal(size=d)) for k in (0, 1, 1)]
        found = [x for x in found if x is not None]
        if len(found) < 2:
            continue
        x = found[0]
        need(max(float(length(y - x)) for y in found) < 1e-5, "Lemma 3, one outcome")
        if min(length(z - x)) < 1e-2:
            continue
        t = rng.choice([0.2, 0.6, 1.0], n)
        t[0] = 0.0 if case % 2 else 0.5  # sometimes one agent moves to the outcome
        again = outcome(x + t[:, None] * (z - x), x + 0.1 * rng.normal(size=d))
        if again is not None:
            need(float(length(again - x)) < 1e-4, "Maskin monotonicity of the outcome")
            tested += 1
    need(tested >= 12, "enough examples")


def circle(angles: Array) -> Array:
    return np.stack([np.cos(angles), np.sin(angles)], 1)


def section_5(change: str = "") -> None:
    """Lemmas 4 and 5, and the five vectors with cosines 1, 1/4 and -3/4."""
    rng = np.random.default_rng(5)
    factor = 0.25 if change != "factor" else 0.5
    for n in range(5 if change != "four agents" else 4, 14):
        m, b = n // 2, n % 2
        for _ in range(20):
            while True:
                c = rng.uniform(-1, 1, m)
                c[-1] = -b / 2 - c[:-1].sum()
                if abs(c[-1]) < 1:
                    break
            t = np.arccos(c)
            angles = np.concatenate([t, -t, [0.0] * b])
            u = circle(angles)
            s = {k: np.exp(1j * k * angles).sum() for k in (1, 2, 3)}
            need(abs(s[1]) < 1e-9 and float(length(u.sum(0))) < 1e-9, "S_1 = 0")
            need(abs(s[2] - (b - 2 * m + 4 * (c**2).sum())) < 1e-9 and abs(s[3] - (4 * b + 8 * (c**3).sum())) < 1e-9, "S_2 and S_3")
            weighted = ((u @ u.T) ** 2).sum(1) @ u
            need(abs(complex(*weighted) - factor * s[3] * s[2].conjugate()) < 1e-9, "Lemma 4")
            need(abs(s[2]) > 1e-9 and abs(s[3]) > 1e-9, "S_2 and S_3 are not 0 at a random point")
    t = np.arccos([0.25, -0.75])
    five = circle(np.concatenate([[0.0], t, -t]))
    need(float(length(median_by_descent(five))) < 1e-7, "the geometric median of the example")
    forced = field(five)
    need(abs(forced[0] - -5.51661107799e-7) < 1e-15 and abs(forced[1]) < 1e-18, "F at 0 for the example")
    if not change:
        for eps in (1 / 200, 1000.0, 1e5):
            x = solve(five, 1e-4, eps, np.array([0.01, 0.0]))
            need(x is not None and x[0] < 0, "the outcome of the example")
            print(f"  outcome for cosines 1, 1/4, -3/4 and eps = {eps:g}: ({x[0]:.3e}, 0), geometric median 0")


def section_6(change: str = "") -> None:
    """Theorem 2: the symmetry of four unit vectors with sum 0, the set Omega, and sigma_k."""
    rng = np.random.default_rng(6)
    swaps = [(1, 0, 3, 2), (2, 3, 0, 1), (3, 2, 1, 0)]
    for _ in range(300):
        d = int(rng.integers(2, 6))
        u1, u2 = sphere(rng, 2, d)
        half = -(u1 + u2) / 2
        w = rng.normal(size=d)
        w -= (w @ half) / (half @ half) * half
        w *= float(length(u1 - u2)) / 2 / float(length(w))
        u = np.array([u1, u2, half + w, half - w])
        need(bool(np.allclose(length(u), 1)) and float(length(u.sum(0))) < TINY, "four unit vectors with sum 0")
        gram = u @ u.T
        basis = np.linalg.svd(u)[2]
        rank = int((np.linalg.svd(u)[1] > 1e-9).sum())
        plane = basis[:rank].T @ basis[:rank]  # the projection to the span V
        conditions = [np.eye(d) - (2 * plane - np.eye(d))]
        for s in swaps if change != "one permutation" else swaps[:1]:
            need(bool(np.allclose(gram[np.ix_(s, s)], gram)), "the Gram matrix is kept")
            g = np.linalg.lstsq(u, u[list(s)], rcond=None)[0].T + np.eye(d) - plane
            need(bool(np.allclose(u @ g.T, u[list(s)], atol=1e-7)) and bool(np.allclose(g @ g.T, np.eye(d), atol=1e-7)), "the isometry g_s")
            conditions.append(np.eye(d) - g)
        need(np.linalg.matrix_rank(np.vstack(conditions), tol=1e-7) == d, "only 0 is fixed")
        need(float(length(field(u))) < 1e-12, "for four agents the rule balances where the geometric median does")
    for _ in range(200):
        d = 2 if rng.random() < 0.7 else 3
        v = sphere(rng, 4, d)
        r = rng.uniform(0.05, 1, 4)
        on_line = rng.random() < 0.5 and d == 2
        if on_line:  # put the other two points on the line through the first two, if the line is met at a distance in (0, 1]
            form = np.linalg.solve(v[:2], 1 / r[:2])
            r[2:] = 1 / (v[2:] @ form)
            if min(r) <= 0 or max(r) > 20:
                continue
        points = r[:, None] * v
        collinear = np.linalg.matrix_rank(points[1:] - points[0], tol=1e-7) == 1
        conditions = []
        for k in (2, 3):
            coefficients = np.linalg.lstsq(v[:2].T, v[k], rcond=None)[0]
            inside = float(length(v[:2].T @ coefficients - v[k])) < 1e-9
            values = 1 / r if change != "r instead of 1/r" else r
            conditions.append(inside and abs(coefficients @ values[:2] - values[k]) < 1e-7)
        need(collinear == all(conditions), "when Z_r is collinear")
        need(collinear or not on_line, "the test of the line")
        k = int(rng.integers(0, 4))
        r = np.full(4, 1e-7)
        r[k] = 1
        points = r[:, None] * v
        sigma = sum((points[j] - points[k]) / length(points[j] - points[k]) for j in range(4) if j != k)
        need(float(length(sigma + 3 * v[k])) < 1e-5, "sigma_k tends to -3 v_k")
    for _ in range(40):  # exactly one of the alternatives for the geometric median
        z = rng.normal(size=(4, 2))
        small = []
        for k in range(4):
            sigma = sum((z[j] - z[k]) / length(z[j] - z[k]) for j in range(4) if j != k)
            small.append(float(length(sigma)) < 1)
        g = median_by_descent(z)
        at = [float(length(g - y)) < 1e-9 for y in z]
        need(small == at and sum(small) <= 1, "sigma_k and the geometric median")


def section_7(change: str = "") -> None:
    """Theorem 3: the moves are allowed, the profiles are symmetric, and the two outcomes differ."""
    def allowed(before: list[Fraction], after: list[Fraction], x: Fraction) -> bool:
        """Whether, after renaming, every agent moved on the segment from the old place to x. For points on a line sorting finds the names."""
        pairs = zip(sorted(before), sorted(after), strict=True)
        return all(min(a, x) <= b <= max(a, x) for a, b in pairs)

    def symmetric(z: list[Fraction], centre: Fraction) -> bool:
        return sorted(2 * centre - t for t in z) == sorted(z)

    rng = np.random.default_rng(7)
    zero = Fraction(0)
    for _ in range(300):
        n = 2 * int(rng.integers(1, 6)) + 1
        k = int(rng.integers((n + 1) // 2, n + 1)) if change != "a minority" else (n - 1) // 2
        x = Fraction(int(rng.integers(-5, 6)))
        right = [x + Fraction(int(t), 7) for t in rng.integers(1, 30, k)]
        left = [x - Fraction(int(t), 7) for t in rng.integers(0, 30, n - k)]
        s = min(right) - x
        two = [x] * (n - k) + [x + s] * k
        need(allowed(left + right, two, x), "the move to x and x + s")
        need(2 * k - n >= 1, "2k - n >= 1")
        three = [zero] * (n - k) + [s] * (2 * k - n) + [2 * s] * (n - k)
        need(len(three) == n and symmetric(three, s), "the symmetric profile")
        four = [zero] * (n - k) + [s] * k
        need(allowed(three, four, s) and sorted(t - x for t in two) == four and s != 0, "two outcomes for one profile")
    for half in range(1, 6):
        one = Fraction(1)
        last = [zero] * half + [one] * half
        for c in (zero, one):
            first = [c - 1] * half + [c + 1] * half
            need(symmetric(first, c) and allowed(first, last, c), "even n: the outcome c")
    # the smallest case of (a) once more by all renamings instead of sorting
    before, after = [zero, Fraction(1), Fraction(2)], [zero, Fraction(1), Fraction(1)]
    need(any(all(min(a, 1) <= b <= max(a, 1) for a, b in zip(before, q, strict=True)) for q in permutations(after)), "three agents")


SECTIONS: dict[str, tuple[Callable[..., None], list[str]]] = {
    "section 1": (section_1, ["past x", "strict"]),
    "section 2": (section_2, ["smaller error", "larger bound"]),
    "section 3": (section_3, ["no projection"]),
    "section 4": (section_4, ["weights by distance"]),
    "section 5": (section_5, ["factor", "four agents"]),
    "section 6": (section_6, ["one permutation", "r instead of 1/r"]),
    "section 7": (section_7, ["a minority"]),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {error}")
                else:
                    print(f"FAIL: the wrong variant {change!r} of {name} was not noticed")
                    return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"FAIL {name}: {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
