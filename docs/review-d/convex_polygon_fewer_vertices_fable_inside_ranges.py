"""CV1 program 2: Lemma 3 and the estimates of sections 3 and 4 of PROOF.md.

Exact (fractions):
  - all extreme points of R = {x >= 0, x_i + x_(i+1) <= 1, sum x = k} have entries 0 and 1, for 3 <= n <= 8 and 1 <= k < n/2
    (every choice of n - 1 tight inequalities is solved); for n even and k = n/2 a point with entries 1/2... is NOT excluded (shows k < n/2 is needed);
  - weak duality as used: t_i = max(s, lambda - y_(i-1) - y_i) has mu >= k lambda - sum y (brute force over all sets);
  - s > 1/8, 0 < 1 - (k-1) eps(n-1) < 1 and G(1) > 0 for all n <= 1200 and all k >= 2 with 24 k <= 7 n;
  - the ten extra pairs of section 4 pass the conditions; n = N_k - 1 fails G(1) >= 0 for k = 2..12.
Floating point (evidence): a search for t with t_i >= s, mu >= k and sum t^(1/3) < n (the statement of Case 2), for pairs at the edge of the range.
"""

from __future__ import annotations

import itertools
import math
import random
import sys
from fractions import Fraction as F

from convex_polygon_fewer_vertices_fable_common import eps_bounds

random.seed(7)
FAIL = []


def check(cond: bool, what: str) -> None:
    if not cond:
        FAIL.append(what)
        print("FAIL:", what)


def solve(rows, rhs):
    """Gauss elimination with fractions; returns the unique solution or None."""
    n = len(rows[0])
    m = [list(map(F, r)) + [F(b)] for r, b in zip(rows, rhs)]
    piv_row = 0
    for col in range(n):
        piv = next((r for r in range(piv_row, len(m)) if m[r][col] != 0), None)
        if piv is None:
            return None
        m[piv_row], m[piv] = m[piv], m[piv_row]
        inv = 1 / m[piv_row][col]
        m[piv_row] = [v * inv for v in m[piv_row]]
        for r in range(len(m)):
            if r != piv_row and m[r][col] != 0:
                fac = m[r][col]
                m[r] = [a - fac * b for a, b in zip(m[r], m[piv_row])]
        piv_row += 1
    if any(row[-1] != 0 for row in m[piv_row:]):
        return None
    return [m[i][-1] for i in range(n)]


def extreme_points(n: int, k: int):
    """All extreme points of R: solutions of sum x = k with n - 1 of the 2n inequalities tight, that are feasible."""
    ineq = []  # (row, rhs) meaning row.x = rhs when tight
    for i in range(n):
        row = [0] * n
        row[i] = 1
        ineq.append((row, 0))
    for i in range(n):
        row = [0] * n
        row[i] += 1
        row[(i + 1) % n] += 1
        ineq.append((row, 1))
    found = set()
    for choice in itertools.combinations(range(2 * n), n - 1):
        rows = [[1] * n] + [ineq[c][0] for c in choice]
        rhs = [k] + [ineq[c][1] for c in choice]
        x = solve(rows, rhs)
        if x is None:
            continue
        if all(v >= 0 for v in x) and all(x[i] + x[(i + 1) % n] <= 1 for i in range(n)):
            found.add(tuple(x))
    return found


def independent_sets(n: int, k: int):
    for comb in itertools.combinations(range(n), k):
        s = set(comb)
        if all((i + 1) % n not in s for i in comb):
            yield comb


def lemma3() -> None:
    total = 0
    for n in range(3, 9):
        for k in range(1, n):
            if 2 * k >= n:
                continue
            pts = extreme_points(n, k)
            total += len(pts)
            check(all(all(v in (0, 1) for v in x) for x in pts), f"Lemma 3: an extreme point with a fraction, n = {n}, k = {k}")
            check(len(pts) == sum(1 for _ in independent_sets(n, k)), f"Lemma 3: extreme points are not exactly the sets, n = {n}, k = {k}")
    print(f"exact: Lemma 3, all extreme points of R have entries 0, 1 for 3 <= n <= 8, 1 <= k < n/2 ({total} points)")
    half = extreme_points(6, 3)
    print(f"  (for comparison n = 6, k = 3 = n/2: {len(half)} extreme points, entries {sorted({v for x in half for v in x})})")
    half = extreme_points(5, 2)
    check(all(all(v in (0, 1) for v in x) for x in half), "n = 5, k = 2")
    # weak duality in the form used in Case 2
    cases = 0
    for _ in range(400):
        n = random.randint(5, 11)
        k = random.randint(1, (n - 1) // 2)
        lam = F(random.randint(100, 300), 100)
        s = F(random.randint(1, 90), 100)
        y = [F(random.randint(0, 40), 100) if random.random() < 0.5 else F(0) for _ in range(n)]
        t = [max(s, lam - y[i - 1] - y[i]) for i in range(n)]
        mu = min(sum(t[i] for i in I) for I in independent_sets(n, k))
        check(mu >= k * lam - sum(y), "weak duality")
        cases += 1
    print(f"exact: weak duality on {cases} random cases (brute force over all sets of k non-adjacent indices)")


def s_bounds(n: int, k: int):
    """Enclosure of s = (k eps(n) - (k-1) eps(n-1))/(eps(n) (1 - (k-1) eps(n-1))); None if a sign is not decided."""
    now, before = eps_bounds(n), eps_bounds(n - 1)
    den_lo = now[0] * (1 - (k - 1) * before[1])
    den_hi = now[1] * (1 - (k - 1) * before[0])
    num_lo = k * now[0] - (k - 1) * before[1]
    num_hi = k * now[1] - (k - 1) * before[0]
    if den_lo <= 0:
        return None
    lo = num_lo / den_hi if num_lo >= 0 else num_lo / den_lo
    hi = num_hi / den_lo if num_hi >= 0 else num_hi / den_hi
    return lo, hi


def cube_root_bounds(x: F):
    """Fractions lo <= x^(1/3) <= hi with hi - lo = 10^-15, x > 0."""
    scale = 10**15
    target = x * scale**3
    lo, hi = 0, 4 * scale
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid**3 <= target:
            lo = mid
        else:
            hi = mid
    return F(lo, scale), F(hi, scale)


def section3_and_4() -> None:
    pairs = 0
    least_s = None
    least_g = None
    for n in range(7, 1201):
        for k in range(2, n):
            if 24 * k > 7 * n:
                break
            sb = s_bounds(n, k)
            check(sb is not None, f"denominator not positive at ({n}, {k})")
            if sb is None:
                continue
            lo, hi = sb
            check(lo > F(1, 8), f"s > 1/8 fails at ({n}, {k})")
            before = eps_bounds(n - 1)
            check(0 < 1 - (k - 1) * before[1] and (k - 1) * before[0] > 0, "denominator between 0 and 1")
            check((k - 1) * before[1] <= F(7, 24), f"(k-1) eps(n-1) <= 7/24 fails at ({n}, {k})")
            a = cube_root_bounds(lo)[0]
            g1 = n * (1 + a + a * a) - 6 * k
            check(g1 > 0, f"G(1) > 0 fails at ({n}, {k})")
            check(hi < 1, f"s < 1 expected (else Case 1 would contradict Lemma 5) at ({n}, {k})")
            if least_s is None or lo < least_s[0]:
                least_s = (lo, n, k)
            if least_g is None or g1 / n < least_g[0]:
                least_g = (g1 / n, n, k)
            pairs += 1
    print(f"exact: s > 1/8, (k-1) eps(n-1) <= 7/24 and G(1) > 0 for the {pairs} pairs with 7 <= n <= 1200, k >= 2, 24k <= 7n")
    print(f"  least s: {float(least_s[0]):.6f} at (n, k) = ({least_s[1]}, {least_s[2]}); least G(1)/n: {float(least_g[0]):.6f} at ({least_g[1]}, {least_g[2]})")
    # the claimed first orders
    N = [4, 6, 10, 13, 17, 20, 24, 27, 30, 34, 37, 41]
    extra = []
    for k in range(2, 13):
        n = N[k - 1]
        while 7 * n < 24 * k:
            extra.append((n, k))
            n += 1
    check(extra == [(6, 2), (10, 3), (13, 4), (17, 5), (20, 6), (27, 8), (30, 9), (34, 10), (37, 11), (41, 12)], "the ten extra pairs")
    for n, k in extra:
        check(n - 1 >= N[k - 2], f"({n - 1}, {k - 1}) is covered")
        check(2 * k < n and 3 * k <= n and n >= 6, f"2k < n, k <= n/3 at ({n}, {k})")
        lo, hi = s_bounds(n, k)
        before = eps_bounds(n - 1)
        check(0 < 1 - (k - 1) * before[1] <= 1, "denominator")
        check(lo > 0, "s > 0")
        a = cube_root_bounds(lo)[0]
        check(n * (1 + a + a * a) >= 6 * k, f"G(1) >= 0 at extra pair ({n}, {k})")
        print(f"  extra pair ({n}, {k}): s in [{float(lo):.6f}, {float(hi):.6f}], G(1) >= {float(n * (1 + a + a * a) - 6 * k):.4f}")
    # N_k - 1 fails
    for k in range(2, 13):
        n = N[k - 1] - 1
        sb = s_bounds(n, k)
        if sb is None or sb[1] <= 0:
            fails = True
            why = "s <= 0 or denominator"
        else:
            a_hi = cube_root_bounds(sb[1])[1]
            fails = n * (1 + a_hi + a_hi * a_hi) < 6 * k
            why = f"G(1) <= {float(n * (1 + a_hi + a_hi * a_hi) - 6 * k):.4f}"
        check(fails or 2 * k >= n, f"n = N_k - 1 = {n}, k = {k} does not fail the conditions")
        print(f"  n = N_k - 1: ({n}, {k}) fails ({why})")
    # also: no smaller n passes, for k = 2..12 (so N_k is the least n with all n' >= n passing)
    for k in range(2, 13):
        for n in range(max(2 * k + 1, 6), N[k - 1]):
            sb = s_bounds(n, k)
            if sb is None or sb[0] <= 0:
                continue
            a = cube_root_bounds(sb[0])[0]
            if n * (1 + a + a * a) >= 6 * k:
                print(f"  note: ({n}, {k}) below N_k passes G(1) >= 0 (the induction would still need ({n - 1}, {k - 1}))")


def case2_search() -> None:
    """Try to find lambda >= 1, y >= 0 with sum y = k (lambda - 1), t_i = max(s, lambda - y_(i-1) - y_i) and sum t^(1/3) < n."""

    def s_float(n, k):
        e = lambda x: 4 / x * math.sin(math.pi / x) ** 2
        return (k * e(n) - (k - 1) * e(n - 1)) / (e(n) * (1 - (k - 1) * e(n - 1)))

    def value(n, s, lam, y):
        return sum(max(s, lam - y[i - 1] - y[i]) ** (1 / 3) for i in range(n)) - n

    claimed = [(7, 2), (6, 2), (8, 2), (11, 3), (10, 3), (14, 4), (13, 4), (17, 5), (24, 7), (27, 8), (41, 12), (48, 14)]
    outside = [(5, 2), (9, 3), (12, 4), (16, 5), (23, 7)]
    for group, name in ((claimed, "in the claimed range"), (outside, "n = N_k - 1 (not claimed)")):
        for n, k in group:
            s = s_float(n, k)
            best = float("inf")
            for trial in range(60):
                lam = 1 + random.random() ** 2 * 2
                w = [random.random() ** random.choice([1, 4, 12]) if random.random() < random.choice([0.2, 0.6, 1.0]) else 0.0 for _ in range(n)]
                if trial % 5 == 0:  # structured start: weight on every second edge
                    w = [1.0 if i % 2 == 0 and i < n - 1 else 0.0 for i in range(n)]
                tot = sum(w) or 1.0
                y = [v / tot * k * (lam - 1) for v in w]
                cur = value(n, s, lam, y)
                step = 0.3
                for it in range(1500):
                    lam2 = max(1.0, lam + random.gauss(0, step * 0.3))
                    w2 = [max(0.0, v + (random.gauss(0, step) if random.random() < 0.3 else 0.0)) for v in (y if lam > 1 else w)]
                    tot = sum(w2)
                    if tot <= 0:
                        continue
                    y2 = [v / tot * k * (lam2 - 1) for v in w2]
                    v2 = value(n, s, lam2, y2)
                    if v2 < cur:
                        lam, y, cur = lam2, y2, v2
                    if it % 300 == 299:
                        step *= 0.5
                best = min(best, cur)
            if group is claimed:
                check(best >= -1e-9, f"Case 2 fails numerically at ({n}, {k}): sum t^(1/3) - n = {best}")
            print(f"  float: ({n}, {k}) {name}: s = {s:.4f}, least value of sum t^(1/3) - n found = {best:+.6f}")


if __name__ == "__main__":
    lemma3()
    section3_and_4()
    case2_search()
    print("FAIL" if FAIL else "OK")
    sys.exit(1 if FAIL else 0)
