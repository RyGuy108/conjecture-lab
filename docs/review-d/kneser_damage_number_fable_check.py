"""Reviewer's checks for problems/kneser_damage_number (account D, model claude-fable-5-2, 2026-12-26).

    uv run python docs/review-d/kneser_damage_number_fable_check.py              # about 5 minutes
    uv run python docs/review-d/kneser_damage_number_fable_check.py --more       # larger matrices and graphs as well
    uv run python docs/review-d/kneser_damage_number_fable_check.py --self-test  # the checks reject altered input

Everything is computed from the definitions in STATEMENT.md and in sections 1 to 4 and 7 of PROOF.md. Nothing is
imported from problems/. Parts A to E use none of the formulas of sections 5 and 6 of PROOF.md; part F compares
those of section 5 with the definitions.

  A  The game itself, from its rules, in the C program next to this file: dmg(KG(5,2)), dmg(KG(6,2)), and with --more
     dmg(KG(7,2)).
  B  Lemma 1: the cop's answer, for every state, every robber move and every choice of X', is a legal move and the
     new differences are nested in the old ones.
  C  The smallest family as in the proof of Lemma 2 (for each member R a cop position C other than R such that every
     neighbour of R is in the family, unless it is C or next to C), by a search of all smaller families; and that
     the vertices with exactly one of two points form such a family.
  D  Lemma 4 and (4.5): the numbers theta_i from the weights (4.3), exactly; D > 0 and 0 < X <= (n-2)/(2(m-1)); the
     two sums that the text gives for D and XD; X for even d; X = 43/65 for k = 3, m = 6; and (7.2).
  E  Theorem 5 from the definition: the matrix S of (4.1) is built entry by entry. S 1 = 0 exactly. S is positive
     semidefinite: exactly (elimination in integers) for the small cases, by floating-point eigenvalues for the
     larger ones (those are evidence, not proof). The same for the second matrix of section 7 with k = 2.
  F  Section 5, exactly: the test functions phi_1, phi_2, chi are built as vectors and the matrices E, N, B, K_r are
     applied to them; the results are compared with (5.3) to (5.6), with the lines on A_(k+1) and on B_i, and (5.7)
     with (5.6) as numbers, the values r = i-1 and r = i-2 included. Then S itself is applied: S phi_1 and S psi lie
     in the span of phi_1 and psi, the 2 x 2 matrix there is positive semidefinite, with determinant 0 exactly for
     i = 1 and i = 2; chi and, for i = k+1, phi_2 are eigenvectors with eigenvalues >= 0; and the dimensions of the
     components add up to the number of pairs.
  G  Theorem B: for n = 2k+1 every eigenvalue of KG(n, k) is one of (-1)^i (k+1-i), 0 <= i <= k (the product of
     the matrices A - eigenvalue is 0, in integers), each member of a closed family has at most one neighbour
     outside its star, and the smallest closed family is not below C(2k+1, k)/2.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from fractions import Fraction
from itertools import combinations
from math import comb, factorial, lcm

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


class Failed(Exception):
    pass


def need(ok: bool, message: str) -> None:
    if not ok:
        raise Failed(message)


def ksets(n: int, k: int) -> list[int]:
    return [sum(1 << x for x in s) for s in combinations(range(n), k)]


# ---------------------------------------------------------------- A: the game

def game_values(cases: list[tuple[int, int]]) -> dict[tuple[int, int], int]:
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        exe = os.path.join(tmp, "game")
        subprocess.run(["cc", "-O3", "-o", exe, os.path.join(HERE, "kneser_damage_number_fable_game.c")], check=True)
        for n, k in cases:
            done = subprocess.run([exe, str(n), str(k)], capture_output=True, text=True)
            need(done.returncode == 0, f"the game program failed on ({n}, {k}): {done.stdout} {done.stderr}")
            out[n, k] = int(done.stdout.split("damage number ")[1].split(";")[0])
    return out


# ---------------------------------------------------------------- B: Lemma 1

def lemma1(n: int, k: int, spoil: bool = False) -> int:
    """All states (R, C) with R, C distinct and not disjoint, all robber moves, all choices of X'. Returns the count."""
    vertices = ksets(n, k)
    full = (1 << n) - 1
    count = 0
    for cop in vertices:
        for robber in vertices:
            if robber == cop or not robber & cop:
                continue
            x, y = robber & ~cop, cop & ~robber
            need(1 <= x.bit_count() == y.bit_count() <= k - 1, "sizes of the differences")
            for new in vertices:
                if new & robber:
                    continue  # not a move
                hit = new & cop
                if not hit:
                    continue  # the cop moves onto the robber
                need(hit & ~y == 0, "Y' is not inside Y")
                pool = [1 << j for j in range(n) if (x if not spoil else full & ~cop & ~new) >> j & 1]
                for chosen in combinations(pool, hit.bit_count()):
                    xp = sum(chosen)
                    answer = (new & ~hit) | xp
                    need(answer.bit_count() == k and not answer & cop, "the cop's answer is not a move")
                    need(new & ~answer == hit and answer & ~new == xp, "the new differences are not (Y', X')")
                    need(xp & ~x == 0 and xp != 0 and hit != 0, "the new differences are not nested")
                    need(answer & new != 0 and answer != new, "the new state is not of the same kind")
                    count += 1
    return count


def exactly_one(n: int, k: int) -> int:
    return sum(((v & 1) != (v >> 1 & 1)) for v in ksets(n, k))


# ---------------------------------------------------------------- C: closed families

def options(n: int, k: int) -> tuple[list[int], list[list[int]]]:
    vertices = ksets(n, k)
    where = {v: j for j, v in enumerate(vertices)}
    result = []
    for robber in vertices:
        next_to = [f for f in vertices if not f & robber]
        forced = set()
        for cop in vertices:
            if cop != robber:
                forced.add(sum(1 << where[f] for f in next_to if f != cop and f & cop))
        result.append([a for a in forced if not any(b != a and b & ~a == 0 for b in forced)])
    return vertices, result


def is_closed(family: int, opts: list[list[int]]) -> bool:
    return family != 0 and all(
        any(o & ~family == 0 for o in opts[r]) for r in range(len(opts)) if family >> r & 1
    )


def smallest_closed(n: int, k: int, limit: int) -> int:
    """The least size of a closed family, or `limit` if there is none with fewer than `limit` members."""
    _, opts = options(n, k)
    best = limit
    seen: set[int] = set()

    def grow(family: int) -> None:
        nonlocal best
        if family.bit_count() >= best or family in seen:
            return
        seen.add(family)
        pick = None
        rest = family
        while rest:
            r = (rest & -rest).bit_length() - 1
            rest &= rest - 1
            if any(o & ~family == 0 for o in opts[r]):
                continue
            larger = {family | o for o in opts[r]}
            larger = [f for f in larger if f.bit_count() < best]
            if not larger:
                return
            if pick is None or len(larger) < len(pick):
                pick = larger
        if pick is None:
            best = family.bit_count()
            return
        for f in sorted(pick, key=int.bit_count):
            grow(f)

    grow(1)  # all vertices are alike, so the family may be taken to contain the first one
    return best


def extremal_is_closed(n: int, k: int) -> bool:
    vertices, opts = options(n, k)
    family = sum(1 << j for j, v in enumerate(vertices) if (v & 1) != (v >> 1 & 1))
    return is_closed(family, opts) and family.bit_count() == 2 * comb(n - 2, k - 1)


# ---------------------------------------------------------------- D: the numbers of section 4

def falling(x: int, i: int) -> int:
    out = 1
    for j in range(i):
        out *= x - j
    return out


def weights(k: int, m: int, t: int) -> list[Fraction]:
    d = m - k
    a = d + 1 - t
    need(t >= 1 and a > 0, "t and A")
    out = []
    for e in range(k + 1):
        if e > t:
            out.append(Fraction(0))
            continue
        rising = 1
        for j in range(e):
            rising *= a + j
        out.append(Fraction(comb(t, e) * factorial(m + e), factorial(k - e) * factorial(e) * rising))
    total = sum(out)
    return [w / total for w in out]


def kernel_weights(k: int, m: int) -> list[Fraction]:
    d = m - k
    if d % 2 == 0:
        return weights(k, m, d // 2)
    low, high = weights(k, m, (d - 1) // 2), weights(k, m, (d + 1) // 2)
    return [((d + 1) * a + (d - 1) * b) / (2 * d) for a, b in zip(low, high)]


def theta(k: int, m: int, i: int, pi: list[Fraction]) -> Fraction:
    if i > k:
        return Fraction(0)
    return sum(
        (pi[e] * Fraction(falling(k - e, i) * falling(m, i), falling(k, i) * falling(m + e, i)) for e in range(k + 1)),
        Fraction(0),
    )


def kernel_m(k: int, m: int, pi: list[Fraction]) -> list[Fraction]:
    return [
        sum((pi[e] * Fraction(comb(j, k - e), comb(k, e) * comb(m + e, e)) for e in range(k + 1)), Fraction(0))
        for j in range(k)
    ]


def d_and_x(k: int, m: int, pi: list[Fraction]) -> tuple[Fraction, Fraction]:
    n = m + k
    d = m - k
    u = k * k - k * m + m * m - k - m
    t1, t2, t3 = (theta(k, m, i, pi) for i in (1, 2, 3))
    big_d = (
        Fraction(k * m * (m - 1), n * (n - 1) * (n - 2))
        + Fraction((m - 1) * u, n * (n - 2) * (n - 3)) * t1
        - Fraction((m - 1) * u, (n - 1) * (n - 2) * (n - 4)) * t2
        - (Fraction((k - 2) * (m - 1) * (m - 2), (n - 2) * (n - 3) * (n - 4)) * t3 if k > 2 else 0)
    )
    xd = Fraction(k * m, n * (n - 1)) - Fraction(k * d, n * (n - 2)) * t1 - Fraction(k * (k - 1), (n - 1) * (n - 2)) * t2
    return big_d, xd / big_d


def section4_numbers(kmax: int, dmax: int) -> tuple[int, list[tuple[int, int]]]:
    """Lemma 4, (4.5) and (7.2) on a grid. Returns the number of pairs and the pairs with k >= 3 where (7.2) is tight."""
    pairs = 0
    tight = []
    for k in range(2, kmax + 1):
        for d in range(2, dmax + 1):
            m, n = k + d, 2 * k + d
            pi = kernel_weights(k, m)
            need(sum(pi) == 1 and all(p >= 0 for p in pi), "the weights")
            for i in range(k + 1):
                if d % 2 == 0:
                    lam = Fraction(1)
                else:
                    lam = Fraction((d + 1) * (n + 1) ** 2 + (d - 1) * (n + 1 - 2 * i) ** 2, 2 * d * (n + 1) * (n + 1 - 2 * i))
                need(theta(k, m, i, pi) == lam * Fraction(falling(k, i), falling(m, i)), f"Lemma 4 at k={k} d={d} i={i}")
            big_d, x = d_and_x(k, m, pi)
            need(big_d > 0 and 0 < x <= Fraction(n - 2, 2 * (m - 1)), f"(a) at k={k} d={d}")
            mm = kernel_m(k, m, pi)
            need(all(v >= 0 for v in mm), "M(j) >= 0")
            need(big_d == sum(mm[j] * comb(k - 2, j - 1) * comb(m - 1, k - j) for j in range(1, k)), f"D as a sum, k={k} d={d}")
            need(x * big_d == sum(mm[j] * comb(k, j) * comb(m - 2, k - j - 1) for j in range(k)), f"XD as a sum, k={k} d={d}")
            if d % 2 == 0:
                need(
                    x == Fraction((n - 4) * (k * k + m * m - 2 * m), 2 * (m - 1) * (k * k - k + m * m - 3 * m)),
                    f"X for even d, k={k} d={d}",
                )
            if d == 2:
                need(big_d == Fraction(1, k + 2) and x == Fraction(k, k + 1) and pi[1] == Fraction(k * (k + 3), (k + 1) * (k + 2)), "d = 2")
            if k >= 3 and m >= 2 * k:
                left = (1 - Fraction(1, k)) * (2 - 2 * x)
                right = 2 * (2 - x) / comb(m - 2, k - 1)
                need(left >= right, f"(7.2) fails at k={k} m={m}")
                if left - right < Fraction(1, 10):
                    tight.append((k, m))
            pairs += 1
    pi = kernel_weights(3, 6)
    need(d_and_x(3, 6, pi)[1] == Fraction(43, 65), "X = 43/65 for k = 3, m = 6")
    return pairs, tight


# ---------------------------------------------------------------- E: the matrix S

def coefficients(k: int, m: int, second: bool = False, spoil: Fraction = Fraction(0)) -> dict[str, object]:
    """The numbers of (4.1). second = the matrix of section 7 for k = 2. spoil is added to X (self-test only)."""
    n, d = m + k, m - k
    c, b, s = comb(n - 2, k - 1), comb(m - 2, k - 1), comb(m - 1, k - 1)
    if second:
        need(k == 2, "the second matrix is for k = 2")
        mm, big_d, x = [Fraction(0), Fraction(1)], Fraction(m - 1), Fraction(2, m - 1)
    else:
        pi = kernel_weights(k, m)
        mm = kernel_m(k, m, pi)
        big_d, x = d_and_x(k, m, pi)
    x += spoil
    need(big_d > 0 and x < 1 and all(v >= 0 for v in mm), "D > 0, X < 1, M >= 0")
    mu = c * (2 - x) / b
    return {
        "I": -2 * c + 2 * mu * s,
        "E": -mu,
        "N": -Fraction(c * d, (m - 1) * b),
        "B": 2 * c * (k - 1) * (2 - x) / d,
        "P": [-(c / big_d) * v for v in mm],
        "c": c,
    }


def pieces(n: int, k: int):
    """The index set and the 0/1 matrices of section 4, as functions that build one matrix at a time."""
    m = n - k
    sets = ksets(n, k)
    rm = np.array([r for r in sets for y in range(n) if not r >> y & 1], dtype=np.int64)
    yb = np.array([1 << y for r in sets for y in range(n) if not r >> y & 1], dtype=np.int64)
    need(len(rm) == m * comb(n, k), "the number of pairs")
    pop = np.array([v.bit_count() for v in range(1 << n)], dtype=np.int8)
    meet = rm[:, None] & rm[None, :]
    disjoint = meet == 0
    y_in_f = (yb[:, None] & rm[None, :]) != 0  # the label of the row lies in the set of the column
    z_in_r = (rm[:, None] & yb[None, :]) != 0  # the label of the column lies in the set of the row
    other = yb[:, None] != yb[None, :]
    common = pop[meet]
    return {
        "size": len(rm),
        "sets": [(r, y) for r in sets for y in range(n) if not r >> y & 1],
        "E": lambda: disjoint * (y_in_f.astype(np.int64) + z_in_r.astype(np.int64)),
        "N": lambda: (disjoint & ~y_in_f & ~z_in_r & other).astype(np.int64),
        "B": lambda: ((rm[:, None] == rm[None, :]) & other).astype(np.int64),
        "P": lambda j: (y_in_f & ~z_in_r & (common == j)).astype(np.int64),
    }


def assemble(n: int, k: int, coef: dict[str, object], kind):
    """S of (4.1) with entries of the given kind (float, or object for exact integers after scaling)."""
    parts = pieces(n, k)
    size = parts["size"]
    values = [coef["I"], coef["E"], coef["N"], coef["B"], *coef["P"]]
    scale = lcm(*(Fraction(v).denominator for v in values)) if kind is object else 1
    conv = (lambda v: int(Fraction(v) * scale)) if kind is object else float
    s = np.full((size, size), conv(1), dtype=kind)
    row_sum = [Fraction(size)] * size

    def add(value, matrix, transposed=False):
        nonlocal s
        if value == 0:
            return
        s += conv(value) * matrix.astype(kind)
        sums = matrix.sum(axis=0 if transposed else 1)
        for j in range(size):
            row_sum[j] += Fraction(value) * int(sums[j])

    add(coef["I"], np.eye(size, dtype=np.int64))
    add(coef["E"], parts["E"]())
    add(coef["N"], parts["N"]())
    add(coef["B"], parts["B"]())
    for j, value in enumerate(coef["P"]):
        p = parts["P"](j)
        add(value, p)
        add(value, p.T, transposed=True)
    return s, row_sum, scale


def psd_exact(matrix) -> tuple[bool, int]:
    """Is the symmetric integer matrix positive semidefinite? Elimination without fractions; returns also the rank.

    After each step the entries are the minors of the pivots chosen so far with one more row and column, so they are
    a positive multiple of the Schur complement. A zero on the diagonal of a positive semidefinite matrix needs a
    zero row, and then that index plays no part in the rest.
    """
    a = np.array(matrix, dtype=object)
    size = len(a)
    need(all(a[i, j] == a[j, i] for i in range(size) for j in range(i)), "the matrix is not symmetric")
    active = np.ones(size, dtype=bool)
    before, rank = 1, 0
    for i in range(size):
        active[i] = False
        rest = np.nonzero(active)[0]
        pivot = a[i, i]
        if pivot < 0:
            return False, rank
        if pivot == 0:
            if any(a[i, j] != 0 for j in rest):
                return False, rank
            continue
        rank += 1
        if len(rest):
            row = a[i, rest]
            block = a[np.ix_(rest, rest)] * pivot - np.multiply.outer(row, row)
            a[np.ix_(rest, rest)] = block // before  # the division is exact
        before = pivot
    return True, rank


def theorem5(n: int, k: int, exact: bool, second: bool = False) -> str:
    m = n - k
    coef = coefficients(k, m, second)
    start = time.time()
    s, row_sum, _ = assemble(n, k, coef, object if exact else float)
    need(all(v == 0 for v in row_sum), f"S 1 = 0 fails for ({n}, {k})")
    size = len(s)
    name = f"({n},{k}){' second matrix' if second else ''}: {size} pairs, S 1 = 0 exactly"
    if exact:
        good, rank = psd_exact(s)
        need(good, f"S is not positive semidefinite for ({n}, {k})")
        return f"{name}; positive semidefinite, exactly; kernel {size - rank}, C(n,2) = {comb(n, 2)}; {time.time() - start:.0f} s"
    need(float(np.abs(s - s.T).max()) == 0, "the matrix is not symmetric")
    values = np.linalg.eigvalsh(s / coef["c"])
    top = float(values[-1])
    need(float(values[0]) > -1e-9 * top, f"S has the eigenvalue {values[0]} for ({n}, {k})")
    zero = int((values < 1e-9 * top).sum())
    distinct = 1 + int((np.diff(values) > 1e-7 * top).sum())
    need(distinct <= 3 * k + 2, f"{distinct} distinct eigenvalues, more than the 3k+2 components allow")
    return (
        f"{name}; eigenvalues of S/c from {values[0]:.2e} to {top:.4f} (floating point), {zero} of them zero, "
        f"C(n,2) = {comb(n, 2)}, {distinct} distinct (at most {3 * k + 2}); {time.time() - start:.0f} s"
    )


# ---------------------------------------------------------------- F: section 5 against the definitions

def binom(a: int, b: int) -> int:
    return comb(a, b) if 0 <= b <= a else 0


def product_of_differences(pairs: list[tuple[int, int]], subset: int) -> int:
    out = 1
    for a, b in pairs:
        out *= (subset >> a & 1) - (subset >> b & 1)
    return out


def derivative(pairs: list[tuple[int, int]], z: int, subset: int) -> int:
    """The derivative by x_z of the product of the differences x_a - x_b, at the indicator vector of the subset."""
    for j, (a, b) in enumerate(pairs):
        if z in (a, b):
            return (1 if z == a else -1) * product_of_differences(pairs[:j] + pairs[j + 1 :], subset)
    return 0


def dimension(shape: tuple[int, ...]) -> int:
    """The number of standard tableaux, by the hook length formula."""
    shape = tuple(x for x in shape if x > 0)
    hooks = 1
    for row, length in enumerate(shape):
        for col in range(length):
            below = sum(1 for other in shape[row + 1 :] if other > col)
            hooks *= length - col - 1 + below + 1
    return factorial(sum(shape)) // hooks


def section5(n: int, k: int, second: bool = False, collect: list | None = None) -> str:
    """collect, if given, receives (i, S_11, S_12/rho, S_22) of S/c on A_i and (i, value) on B_i, from the definition."""
    m, d = n - k, n - 2 * k
    parts = pieces(n, k)
    size, index = parts["size"], parts["sets"]
    e_mat, n_mat, b_mat = parts["E"](), parts["N"](), parts["B"]()
    p_mats = [parts["P"](j) for j in range(k)]
    k_mats = [sum(binom(j, r) * p_mats[j] for j in range(k)) for r in range(k + 1)]
    coef = coefficients(k, m, second)
    c = coef["c"]

    def vec(function) -> np.ndarray:
        return np.array([function(r, y) for r, y in index], dtype=np.int64)

    def apply_s(v: np.ndarray) -> list[Fraction]:
        out = [Fraction(int(v.sum()))] * size
        terms = [(coef["I"], v), (coef["E"], e_mat @ v), (coef["N"], n_mat @ v), (coef["B"], b_mat @ v)]
        for j, value in enumerate(coef["P"]):
            if value != 0:
                terms.append((value, p_mats[j] @ v + p_mats[j].T @ v))
        return [out[t] + sum(value * int(w[t]) for value, w in terms) for t in range(size)]

    def dot(a, b) -> Fraction:
        return sum((Fraction(x) * Fraction(int(y)) for x, y in zip(a, b)), Fraction(0))

    def same(a, b) -> bool:
        return all(int(x) == int(y) for x, y in zip(a, b))

    total = 1
    checked = 0
    for i in range(1, k + 2):
        pairs = [(2 * j, 2 * j + 1) for j in range(i)]
        sigma = (-1) ** i
        h = binom(m - 1 - i, k - i)
        f1 = vec(lambda r, y: product_of_differences(pairs, r))
        f2 = vec(lambda r, y: derivative(pairs, y, r))
        tag = f"({n},{k}) i={i}"
        # (5.3)
        nu = 2**i * binom(n - 2 * i, k - i)
        need(int(f1 @ f1) == m * nu and int(f1 @ f2) == -i * nu, f"(5.3) norms {tag}")
        need(int(f2 @ f2) * (k - i + 1) == i * nu * (n - 2 * i + 1) if i <= k else int(f2 @ f2) > 0, f"(5.3) phi_2 {tag}")
        # (5.4), (5.5)
        need(same(e_mat @ f1, sigma * (m * binom(m - 1 - i, k - i - 1) + k * binom(m - i, k - i)) * f1 - sigma * m * h * f2), f"E phi_1 {tag}")
        need(same(e_mat @ f2, -i * sigma * (binom(m - 1 - i, k - i - 1) + binom(m - i + 1, k - i + 1)) * f1 + i * sigma * h * f2), f"E phi_2 {tag}")
        need(same(n_mat @ f1, sigma * (d - 1) * h * (f1 + f2)), f"N phi_1 {tag}")
        need(same(n_mat @ f2, sigma * i * binom(m - 1 - i, k - i + 1) * (f1 + f2)), f"N phi_2 {tag}")
        need(same(b_mat @ f1, (m - 1) * f1) and same(b_mat @ f2, -i * f1 - f2), f"B {tag}")
        # (5.6)
        def big_l(r: int) -> np.ndarray:
            return binom(n - r - 1 - i, k - r - 1) * (binom(k - i, r - i) * f1 + binom(k - i + 1, r - i + 1) * f2)

        for r in range(k + 1):
            need(same(k_mats[r] @ f1, (d + r) * big_l(r) + (r + 1) * big_l(r + 1)), f"K_{r} phi_1 {tag}")
            want = -binom(n - r - 1 - i, k - r - 1) * (
                i * binom(k - i + 1, r - i + 1) * f1 + (i * binom(k - i + 1, r - i + 1) + (i - 1) * binom(k - i + 1, r - i + 2)) * f2
            )
            need(same(k_mats[r] @ f2, want), f"K_{r} phi_2 {tag}")
            checked += 2
        if i == k + 1:
            need(not f1.any() and f2.any(), f"phi_1 = 0 for {tag}")
            need(not (e_mat @ f2).any() and same(n_mat @ f2, sigma * (k + 1) * f2), f"A_(k+1): E and N {tag}")
            for r in range(k + 1):
                need(same(k_mats[r] @ f2, (-k if r == k - 1 else 0) * f2), f"A_(k+1): K_{r} {tag}")
            image = apply_s(f2)
            value = dot(image, f2) / int(f2 @ f2)
            need(all(image[t] == value * int(f2[t]) for t in range(size)) and value > 0, f"S on A_(k+1) {tag}")
            if not second:
                pi = kernel_weights(k, m)
                big_d, x = d_and_x(k, m, pi)
                formula = 2 - 2 * x - sigma * Fraction((k + 1) * d, (m - 1) * binom(m - 2, k - 1)) + 2 * pi[1] / ((m + 1) * big_d)
                need(value == c * formula, f"the value on A_(k+1) {tag}")
            total += dimension((n - k - 1, k + 1))
            continue
        # the two copies of (n-i, i): S on the span of phi_1 and psi, with m psi = m phi_2 + i phi_1
        g2 = m * f2 + i * f1
        need(int(f1 @ g2) == 0, f"phi_1 and psi are orthogonal {tag}")
        norm1, norm2 = int(f1 @ f1), int(g2 @ g2)
        rho2 = Fraction(norm2, norm1 * m * m)
        need(rho2 == Fraction(i * (m - i) * (n - i + 1), m * m * (k - i + 1)), f"(5.3) rho {tag}")
        image1, image2 = apply_s(f1), apply_s(g2)
        a11, a21 = dot(image1, f1) / norm1, dot(image1, g2) / norm2
        a12, a22 = dot(image2, f1) / norm1, dot(image2, g2) / norm2
        need(all(image1[t] == a11 * int(f1[t]) + a21 * int(g2[t]) for t in range(size)), f"S phi_1 leaves the span {tag}")
        need(all(image2[t] == a12 * int(f1[t]) + a22 * int(g2[t]) for t in range(size)), f"S psi leaves the span {tag}")
        need(a12 * norm1 == a21 * norm2, f"S is not symmetric on the span {tag}")
        det = a11 * a22 - a12 * a21
        need(a11 > 0 and a22 >= 0 and det >= 0, f"S is not positive semidefinite on A_{i}, {tag}")
        need((det == 0) == (i <= 2), f"the determinant on A_{i} is {det}, {tag}")
        if collect is not None:
            collect.append((i, a11 / c, m * a21 / c, a22 / c))
        total += 2 * dimension((n - i, i))
        # B_i
        a, b, cc = n - 3, n - 2, n - 1
        rest = pairs[: i - 1]
        w = {cc: [(a, b)] + rest, a: [(b, cc)] + rest, b: [(cc, a)] + rest}
        chi = vec(lambda r, y: product_of_differences(w[y], r) if y in w else 0)
        need(chi.any() and not (e_mat @ chi).any() and not (n_mat @ chi).any() and same(b_mat @ chi, -chi), f"E, N, B on chi {tag}")
        for r in range(k + 1):
            need(same(k_mats[r] @ chi, binom(n - r - 2 - i, k - r - 1) * binom(k - i, r - i + 1) * chi), f"K_{r} chi {tag}")
        image = apply_s(chi)
        value = dot(image, chi) / int(chi @ chi)
        need(all(image[t] == value * int(chi[t]) for t in range(size)) and value >= 0, f"S on B_{i}, {tag}")
        if collect is not None:
            collect.append((i, value / c))
        total += dimension((n - i - 1, i, 1))
    need(total == size, f"the dimensions add up to {total}, not {size}")
    return f"({n},{k}){' second matrix' if second else ''}: (5.3) to (5.6), A_(k+1), B_i, the 2 x 2 matrices of S; {checked} images of K_r; dimensions add up to {size}"


def formula_57(kmax: int, dmax: int) -> int:
    """(5.7) with its conventions against (5.6), as numbers."""
    count = 0
    for k in range(2, kmax + 1):
        for d in range(2, dmax + 1):
            m, n = k + d, 2 * k + d
            for i in range(1, k + 1):
                for r in range(k + 1):
                    g = n - i - r
                    # Theta_i(r) / ((r-i+1)(r-i+2)) = (r)_(i-2) (m)_i / ((k)_i (n-r)_i), with (r)_(-1) = 1/(r+1)
                    lead = Fraction(falling(r, i - 2)) if i >= 2 else Fraction(1, r + 1)
                    front = lead * Fraction(falling(m, i), falling(k, i) * falling(n - r, i)) * Fraction(k - r, g * (g - 1))
                    a11 = (d + r) * (r - i + 1) * (r - i + 2) * (g - 1) + (r + 1) * (r - i + 2) * (k - r) * (k - r - 1)
                    a12 = -i * (k - i + 1) * (r - i + 2) * (g - 1)
                    a21 = (k - i + 1) * ((d + r) * (r - i + 2) * (g - 1) + (r + 1) * (k - r) * (k - r - 1))
                    a22 = -(k - i + 1) * (g - 1) * (i * (r - i + 2) + (i - 1) * (k - r))
                    scale = comb(k, r) * comb(n - r, k - r)

                    def big_l(s: int) -> tuple[int, int]:
                        f = binom(n - s - 1 - i, k - s - 1)
                        return f * binom(k - i, s - i), f * binom(k - i + 1, s - i + 1)

                    one = tuple((d + r) * x + (r + 1) * y for x, y in zip(big_l(r), big_l(r + 1)))
                    f = binom(n - r - 1 - i, k - r - 1)
                    two = (-f * i * binom(k - i + 1, r - i + 1), -f * (i * binom(k - i + 1, r - i + 1) + (i - 1) * binom(k - i + 1, r - i + 2)))
                    need((front * a11 * scale, front * a21 * scale) == one, f"(5.7), phi_1, k={k} d={d} i={i} r={r}")
                    need((front * a12 * scale, front * a22 * scale) == two, f"(5.7), phi_2, k={k} d={d} i={i} r={r}")
                    count += 1
    return count


# ---------------------------------------------------------------- G: Theorem B

def theorem_b(k: int) -> str:
    n = 2 * k + 1
    vertices = ksets(n, k)
    size = len(vertices)
    masks = np.array(vertices, dtype=np.int64)
    adjacency = ((masks[:, None] & masks[None, :]) == 0).astype(np.int64)
    need(all(int(x) == k + 1 for x in adjacency.sum(axis=1)), "the degree is not k+1")
    need((2 * k + 2) ** (k + 1) < 2**62, "the entries of the product may not fit into 64 bits")  # row sums of |factor| <= 2k+2
    product = np.eye(size, dtype=np.int64)
    for i in range(k + 1):
        product = product @ (adjacency - (-1) ** i * (k + 1 - i) * np.eye(size, dtype=np.int64))
    need(not product.any(), f"KG({n},{k}) has an eigenvalue outside the list")
    values = sorted(((-1) ** i * (k + 1 - i) for i in range(k + 1)), reverse=True)
    need(values[0] == k + 1 and values[1] == k - 1, "the two largest numbers of the list")
    for r in vertices[:1]:  # all vertices are alike
        for y in range(n):
            if not r >> y & 1:
                star = [f for f in vertices if not f & r and f >> y & 1]
                need(len(star) == k and sum(1 for f in vertices if not f & r) == k + 1, "the star and the neighbours")
    return f"KG({n},{k}): {size} vertices, degree {k + 1}, every eigenvalue is in the list, the second largest number of the list is {k - 1}"


# ---------------------------------------------------------------- the runs

def run(more: bool) -> None:
    start = time.time()
    games = [(5, 2), (6, 2)] + ([(7, 2)] if more else [])
    for (n, k), value in game_values(games).items():
        want = 5 if (n, k) == (5, 2) else 2 * comb(n - 2, k - 1)
        need(value == want, f"the game on KG({n},{k}) has the value {value}, not {want}")
        print(f"A  game from the rules: dmg(KG({n},{k})) = {value}")

    for n, k in [(5, 2), (6, 2), (7, 2), (8, 2), (7, 3), (8, 3), (9, 3), (9, 4), (10, 4)] + ([(11, 5)] if more else []):
        count = lemma1(n, k)
        need(exactly_one(n, k) == 2 * comb(n - 2, k - 1), "the number of vertices with exactly one of two points")
        print(f"B  Lemma 1 on KG({n},{k}): {count} answers of the cop, all legal and nested")

    families = [(5, 2, 5), (6, 2, 8), (7, 2, 10), (8, 2, 12), (9, 2, 14), (10, 2, 16), (7, 3, 20), (8, 3, 30), (9, 3, 42)]
    if more:
        families += [(11, 2, 18), (12, 2, 20), (10, 3, 56)]
    for n, k, want in families:
        t = time.time()
        need(smallest_closed(n, k, want) == want, f"a closed family with fewer than {want} vertices in KG({n},{k})")
        if (n, k) == (5, 2):
            need(smallest_closed(n, k, 7) == 5, "the smallest closed family of the Petersen graph")
        else:
            need(want == 2 * comb(n - 2, k - 1) and extremal_is_closed(n, k), "the extremal family is not closed")
        need(2 * want >= comb(n, k) or n != 2 * k + 1, "Theorem B")
        print(f"C  KG({n},{k}): no closed family with fewer than {want} members, and one with {want}; {time.time() - t:.0f} s")

    kmax, dmax = (16, 30) if more else (12, 20)
    pairs, tight = section4_numbers(kmax, dmax)
    print(f"D  Lemma 4, (4.5), (a), the sums for D and XD, (7.2): {pairs} pairs (k, d), k <= {kmax}, d <= {dmax}; "
          f"(7.2) holds with less than 1/10 to spare only at (k, m) = {tight}")
    for m in range(4, 40):
        x, b = Fraction(2, m - 1), m - 2
        need((Fraction(1, 2) * (2 - 2 * x) >= 2 * (2 - x) / b) == (m >= 7), "(7.2) for the second matrix, k = 2")
    print("D  (7.2) for the second matrix with k = 2 holds exactly for m >= 7")

    exact = [(6, 2), (7, 2), (8, 2), (9, 2), (8, 3)]
    floating = [(10, 2), (11, 2), (12, 2), (9, 3), (10, 3), (11, 3), (10, 4), (11, 4), (12, 4)]
    if more:
        exact += [(9, 3)]
        floating += [(13, 3), (13, 4), (12, 5), (13, 5)]
    for n, k in exact:
        print("E  " + theorem5(n, k, True))
    for n, k in floating:
        print("E  " + theorem5(n, k, False))
    for n in (6, 7, 8, 9):
        print("E  " + theorem5(n, 2, True, second=True))
    for n in (10, 11, 12, 13, 14):
        print("E  " + theorem5(n, 2, False, second=True))
    print(f"F  (5.7) against (5.6): {formula_57(9, 9)} cases (k, d, i, r), k <= 9, d <= 9")
    for n, k in [(6, 2), (7, 2), (8, 2), (9, 2), (8, 3), (9, 3), (10, 3), (10, 4)] + ([(11, 4), (12, 5)] if more else []):
        print("F  " + section5(n, k))
    for n in (6, 7, 9, 10):
        print("F  " + section5(n, 2, second=True))
    for k in (2, 3, 4, 5) + ((6,) if more else ()):
        print("G  " + theorem_b(k))
    print(f"ALL CHECKS PASSED in {time.time() - start:.0f} s")


def self_test() -> None:
    cases = []

    def expect_failure(name, action):
        try:
            action()
        except Failed as error:
            cases.append(f"rejected as it should be: {name} ({str(error)[:60]})")
        else:
            raise Failed(f"self-test: {name} was accepted")

    def psd_cases():
        import random

        rng = random.Random(5)
        need(psd_exact([[1, 2], [2, 1]])[0] is False and psd_exact([[0, 1], [1, 0]])[0] is False, "indefinite 2 x 2")
        need(psd_exact([[1, 1], [1, 1]]) == (True, 1) and psd_exact([[0, 0], [0, 3]]) == (True, 1), "singular 2 x 2")
        for trial in range(40):
            rows, cols = rng.randint(1, 6), rng.randint(1, 6)
            g = [[rng.randint(-3, 3) for _ in range(cols)] for _ in range(rows)]
            gram = [[sum(g[i][t] * g[j][t] for t in range(cols)) for j in range(rows)] for i in range(rows)]
            rank = int(np.linalg.matrix_rank(np.array(gram, dtype=float)))
            need(psd_exact(gram) == (True, rank), "a Gram matrix")
            j = rng.randrange(rows)
            gram[j][j] -= 1 + sum(g[j][t] ** 2 for t in range(cols))
            need(psd_exact(gram)[0] is False, "a Gram matrix with a negative diagonal entry")

    psd_cases()
    cases.append("the exact test agrees on 40 Gram matrices and rejects 42 matrices that are not positive semidefinite")
    expect_failure("Lemma 1 with X' taken outside X", lambda: lemma1(6, 2, spoil=True))
    expect_failure("Petersen graph, claimed 6", lambda: need(smallest_closed(5, 2, 6) == 6, "a closed family with 5 members"))
    expect_failure("KG(6,2), claimed 9", lambda: need(smallest_closed(6, 2, 9) == 9, "a closed family with 8 members"))
    expect_failure("KG(7,3), claimed 21", lambda: need(smallest_closed(7, 3, 21) == 21, "a closed family with 20 members"))

    def spoiled(n, k, amount, second=False):
        coef = coefficients(k, n - k, second, spoil=amount)
        s, row_sum, _ = assemble(n, k, coef, object)
        need(all(v == 0 for v in row_sum), "S 1 = 0 fails")
        need(psd_exact(s)[0], "S is not positive semidefinite")

    expect_failure("X + 1/100 in KG(6,2)", lambda: spoiled(6, 2, Fraction(1, 100)))
    expect_failure("X - 1/100 in KG(7,2)", lambda: spoiled(7, 2, Fraction(-1, 100)))
    expect_failure("X + 1/1000 in the second matrix, KG(7,2)", lambda: spoiled(7, 2, Fraction(1, 1000), True))

    def no_row_sum(n, k, amount):
        coef = coefficients(k, n - k, spoil=amount)
        s, _, _ = assemble(n, k, coef, object)
        need(psd_exact(s)[0], "S is not positive semidefinite")

    expect_failure("X + 1/100 in KG(6,2), sign test alone", lambda: no_row_sum(6, 2, Fraction(1, 100)))
    expect_failure("X - 1/100 in KG(6,2), sign test alone", lambda: no_row_sum(6, 2, Fraction(-1, 100)))
    for line in cases:
        print(line)
    print(f"SELF-TEST PASSED: {len(cases)} cases")


if __name__ == "__main__":
    try:
        if "--self-test" in sys.argv[1:]:
            self_test()
        else:
            run("--more" in sys.argv[1:])
    except Failed as error:
        print(f"FAILED: {error}")
        sys.exit(1)
