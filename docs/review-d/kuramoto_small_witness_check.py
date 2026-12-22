"""Independent check of the kuramoto_small_witness claim (review by account D).

Exact integer / Fraction arithmetic only. Does not import or follow verify.py.

  python3 docs/review-d/kuramoto_small_witness_check.py            # everything
  python3 docs/review-d/kuramoto_small_witness_check.py --brute 24 # also brute force over groups

Method
  * cosines: pi from the Bailey-Borwein-Plouffe series, Taylor with interval rounding.
  * witnesses: explicit graph; torque zero tested exactly in Z[x]/Phi_L(x); stability by an
    interval LDL^T of the Laplacian with vertex 0 deleted (no characters are used). Since
    H 1 = 0, that matrix is positive definite iff H >= 0 with kernel exactly span(1).
  * least orders: only the eigenvalue at chi itself is needed. For a class vector (N, k), put
    every class with cos >= 0 at its maximum (WLOG) and fill the negative classes cheapest
    first while the chi eigenvalue stays positive. This bounds |C| from above for every
    abelian group of order N.
  * circulants: evaluates Theorem 1 of Yoneda, Tatsukawa, Teramae (arXiv:2104.05954).
"""

from __future__ import annotations

import itertools
import json
import sys
from fractions import Fraction
from math import gcd
from pathlib import Path

P = 320
ONE = 1 << P
ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "problems" / "kuramoto_small_witness" / "result.json"


# ------------------------------------------------------------ cosine enclosures
def _pi_bounds() -> tuple[int, int]:
    total, terms = 0, P // 4 + 8
    for i in range(terms):
        s = 16**i
        for a, b in ((4, 8 * i + 1), (-2, 8 * i + 4), (-1, 8 * i + 5), (-1, 8 * i + 6)):
            total += (a * ONE) // (b * s)
    slack = 4 * terms + 16  # one ulp per floored term, plus the tail
    return total - slack, total + slack


PI = _pi_bounds()
_COS: dict[Fraction, tuple[int, int]] = {}


def cos2pi(q: Fraction) -> tuple[int, int]:
    """Integers lo <= 2^P cos(2 pi q) <= hi; exact when cos is 0, +-1, +-1/2."""
    q %= 1
    q = min(q, 1 - q)  # q in [0, 1/2]
    exact = {Fraction(0): ONE, Fraction(1, 4): 0, Fraction(1, 2): -ONE,
             Fraction(1, 6): ONE // 2, Fraction(1, 3): -(ONE // 2)}
    if q in exact:
        return exact[q], exact[q]
    if q not in _COS:
        sign = 1
        r = q
        if r > Fraction(1, 4):
            r, sign = Fraction(1, 2) - r, -1
        xlo = 2 * r.numerator * PI[0] // r.denominator
        xhi = -(-2 * r.numerator * PI[1] // r.denominator)  # 0 < x < pi/2
        x2lo, x2hi = (xlo * xlo) >> P, -(-(xhi * xhi) >> P)
        tlo = thi = ONE
        slo = shi = ONE
        n = 0
        while thi > 1:
            n += 1
            d = (2 * n - 1) * (2 * n)
            tlo = ((tlo * x2lo) >> P) // d
            thi = -(-(-(-(thi * x2hi) >> P)) // d)
            if n % 2:
                slo, shi = slo - thi, shi - tlo
            else:
                slo, shi = slo + tlo, shi + thi
        slo, shi = slo - 2, shi + 2  # alternating tail below the last term
        _COS[q] = (slo, shi) if sign > 0 else (-shi, -slo)
    return _COS[q]


# ------------------------------------------------------------ exact torque
def cyclotomic(n: int, memo={}) -> list[int]:
    """Coefficients (low first) of Phi_n."""
    if n not in memo:
        poly = [-1] + [0] * (n - 1) + [1]
        for d in range(1, n):
            if n % d == 0:
                den = cyclotomic(d)
                quo = [0] * (len(poly) - len(den) + 1)
                rem = poly[:]
                for i in range(len(quo) - 1, -1, -1):
                    quo[i] = rem[i + len(den) - 1]
                    for j, c in enumerate(den):
                        rem[i + j] -= quo[i] * c
                assert not any(rem)
                poly = quo
        memo[n] = poly
    return memo[n]


def is_zero_at_root(coeffs: list[int], n: int) -> bool:
    phi = cyclotomic(n)
    rem = coeffs[:]
    for i in range(len(rem) - len(phi), -1, -1):
        f = rem[i + len(phi) - 1]
        if f:
            for j, c in enumerate(phi):
                rem[i + j] -= f * c
    return not any(rem)


# ------------------------------------------------------------ witnesses
def positive_definite_grounded(adj: list[set[int]], ph: list[int], L: int) -> Fraction:
    """Interval LDL^T of H without row/column 0. Returns the least pivot lower bound."""
    n = len(adj) - 1
    cos = [cos2pi(Fraction(d, L)) for d in range(L)]
    A = [[(0, 0)] * (i + 1) for i in range(n)]
    for u in range(1, n + 1):
        lo = hi = 0
        for v in adj[u]:
            c = cos[(ph[v] - ph[u]) % L]
            lo, hi = lo + c[0], hi + c[1]
            if 1 <= v < u:
                A[u - 1][v - 1] = (-c[1], -c[0])
        A[u - 1][u - 1] = (lo, hi)
    least = None
    for k in range(n):
        dlo, dhi = A[k][k]
        if dlo <= 0:
            return Fraction(dlo, ONE)
        least = dlo if least is None else min(least, dlo)
        col = [A[i][k] for i in range(k + 1, n)]
        for a, i in enumerate(range(k + 1, n)):
            xlo, xhi = col[a]
            if xlo == 0 and xhi == 0:
                continue
            row = A[i]
            for b in range(a + 1):
                ylo, yhi = col[b]
                pr = (xlo * ylo, xlo * yhi, xhi * ylo, xhi * yhi)
                lo_n, hi_n = min(pr), max(pr)
                if lo_n == 0 and hi_n == 0:
                    continue
                qlo = lo_n // (dhi if lo_n >= 0 else dlo)
                qhi = -(-hi_n // (dlo if hi_n >= 0 else dhi))
                j = k + 1 + b
                row[j] = (row[j][0] - qhi, row[j][1] - qlo)
    return Fraction(least, ONE)


def check_witness(name: str, ns: list[int], conn: list[tuple[int, ...]], chi: list[int],
                  threshold: Fraction, mu_claimed: Fraction | None = None) -> bool:
    elts = list(itertools.product(*[range(n) for n in ns]))
    pos = {e: i for i, e in enumerate(elts)}
    N = len(elts)
    adj = [set() for _ in range(N)]
    for i, x in enumerate(elts):
        for g in conn:
            j = pos[tuple((a + b) % n for a, b, n in zip(x, g, ns))]
            assert j != i, "loop"
            adj[i].add(j)
    assert all(i in adj[j] for i in range(N) for j in adj[i]), "not undirected"
    delta = min(map(len, adj))
    mu = Fraction(delta, N - 1)
    assert mu > threshold, f"mu {mu} not > {threshold}"
    assert mu_claimed is None or mu == mu_claimed, f"mu {mu} != {mu_claimed}"
    L = 1
    for n in ns:
        L = L * n // gcd(L, n)
    ph = [sum(a * v * (L // n) for a, v, n in zip(chi, x, ns)) % L for x in elts]
    assert len(set(ph)) > 1, "synchronized"
    for u in range(N):
        poly = [0] * L  # 2i * torque as a polynomial in exp(2 pi i / L)
        for v in adj[u]:
            d = (ph[v] - ph[u]) % L
            poly[d] += 1
            poly[-d % L] -= 1
        assert is_zero_at_root(poly, L), f"nonzero torque at {u}"
    piv = positive_definite_grounded(adj, ph, L)
    assert piv > 0, f"{name}: not certified stable (pivot {piv.numerator * 10**6 // piv.denominator}e-6)"
    print(f"OK {name}: N={N} delta={delta} mu={mu} > {threshold}; classes={len(set(ph))}; "
          f"torque exactly 0; grounded Laplacian PD (least pivot >= {piv.numerator * 10**6 // piv.denominator}e-6)")
    return True


def witnesses_from_claim() -> None:
    # built from the prose description, not from the data file
    S = [(t, i) for t in range(22) for i in range(2)
         if (t == 0 and i == 1) or (t % 22 in set(range(1, 8)) | set(range(15, 22)))]
    check_witness("N=44 (claim text)", [22, 2], S, [1, 0], Fraction(2, 3), Fraction(29, 43))
    C = [(x,) for x in range(1, 195) if x % 13 not in (5, 6, 7, 8) and x not in (17, 178)]
    check_witness("N=195 (claim text)", [195], C, [15], Fraction(17, 25), Fraction(66, 97))
    rec = json.loads(RECORD.read_text())["witnesses"]
    for w in rec:
        if "group" in w:
            ns, conn, chi, N = w["group"], [tuple(g) for g in w["conn"]], w["chi"], 1
        else:
            ns, chi = [w["n"], w["m"]], [w["q"], 0]
            conn = [(0, i) for i in range(1, w["m"])] + [(t, i) for t in w["S"] for i in range(w["m"])]
        th = Fraction(w["threshold"]["num"], w["threshold"]["den"])
        if ns == [2, 2, 52]:
            L = 52
            ph = lambda g: sum(a * v * (L // n) for a, v, n in zip(chi, g, ns)) % L  # noqa: E731
            missing = [g for g in itertools.product(range(2), range(2), range(52))
                       if any(g) and g not in set(conn)]
            by_class: dict[int, int] = {}
            for g in missing:
                by_class[ph(g) * 13 // 52] = by_class.get(ph(g) * 13 // 52, 0) + 1
            print("   N=208 removed elements per phase class (of 13):", dict(sorted(by_class.items())))
            check_witness("N=208 (result.json)", ns, conn, chi, Fraction(681, 1000), Fraction(47, 69))
        else:
            check_witness(f"result.json {ns}", ns, conn, chi, th)
    conn195 = {tuple(g) for w in rec if w.get("group") == [195] for g in w["conn"]}
    assert conn195 == set(C), "result.json N=195 differs from the claim's description"


# ------------------------------------------------------------ least orders
def best_degree(N: int, k: int) -> int:
    """Upper bound (attained at chi) on |C| with positive chi eigenvalue, all groups of order N."""
    m = N // k
    deg = budget_hi = 0
    pairs: list[tuple[int, int, int]] = []  # (cost per unit lower bound, number of units, step)
    single: tuple[int, int] | None = None
    for t in range(k // 2 + 1):
        mult = 1 if t == 0 or 2 * t == k else 2
        cap = m - 1 if t == 0 else m
        lo, hi = cos2pi(Fraction(t, k))
        if 4 * t <= k:  # cos >= 0
            deg += mult * cap
            if t and 4 * t < k:
                budget_hi += mult * cap * hi * (ONE - lo)
        else:
            cost = (-hi) * (ONE - hi)  # lower bound of -c(1-c) >= 0
            if mult == 1:
                single = (cost, cap)
            else:
                pairs.append((cost, cap, 2))
    pairs.sort()
    best = -1
    for s in range((single[1] if single else 0) + 1):
        left = budget_hi - (s * single[0] if single else 0)
        if left <= 0:  # chi eigenvalue cannot be positive
            break
        got = deg + s
        for cost, cap, step in pairs:
            take = min(cap, (left - 1) // (step * cost))
            got += step * take
            left -= step * take * cost
            if take < cap:
                break
        best = max(best, got)
    return best


def least_orders() -> None:
    for r, expect in ((Fraction(2, 3), 44), (Fraction(17, 25), 195), (Fraction(681, 1000), 208)):
        hits = []
        for N in range(2, expect + 1):
            T = r.numerator * (N - 1) // r.denominator + 1
            hits += [(N, k) for k in range(2, N + 1) if N % k == 0 and best_degree(N, k) >= T]
        assert hits and min(N for N, _ in hits) == expect, (r, hits[:5])
        print(f"OK mu > {r}: chi-eigenvalue bound excludes every (N,k) with N < {expect}; at {expect}: {hits}")


def yoneda(N: int, nt: int) -> Fraction | None:
    """mu^(N,p) of Theorem 1 (arXiv:2104.05954) for N/gcd(N,p) = nt."""
    if nt < 5:
        return None
    m = N // nt
    s = [(0, 0)]
    k = 0
    while True:
        k += 1
        lo, hi = cos2pi(Fraction(k, nt))
        pr = [lo * (lo - ONE), lo * (hi - ONE), hi * (lo - ONE), hi * (hi - ONE)]
        lo_n, hi_n = (0, 0) if lo == hi == 0 else (min(pr), max(pr))
        s.append((s[-1][0] + lo_n, s[-1][1] + hi_n))
        if s[k][0] >= 0:
            break
        assert s[k][1] < 0, "sign of s_k not resolved"
    a, (blo, bhi) = s[k - 1], s[k]
    cands = {(m * x) // (y - x) for x in a for y in (blo, bhi)}
    assert len(cands) == 1, "floor not resolved"
    return Fraction(m * (2 * k - 1) - 3 - 2 * cands.pop(), N - 1)


def circulant_table() -> None:
    for r in (Fraction(2, 3), Fraction(17, 25), Fraction(681, 1000)):
        for N in range(5, 400):
            vals = [(v, nt) for nt in range(5, N + 1) if N % nt == 0 and (v := yoneda(N, nt)) is not None]
            top = max(vals, default=(Fraction(0), 0))
            if top[0] > r:
                print(f"Yoneda Thm 1: least circulant order with mu > {r} is N={N}, mu={top[0]} (N~={top[1]})")
                break


# ------------------------------------------------------------ brute force over groups
def abelian_groups(N: int, prev: int = 1) -> list[list[int]]:
    if N == 1:
        return [[]]
    return [[d] + rest for d in range(2, N + 1) if N % d == 0 and d % prev == 0
            for rest in abelian_groups(N // d, d)]


def brute(limit: int) -> None:
    """All groups, all chi, all symmetric C with N <= limit: |C| of a strictly stable state
    never exceeds best_degree. Character eigenvalues with enclosures."""
    checked = 0
    for N in range(3, limit + 1):
        for ns in abelian_groups(N):
            elts = list(itertools.product(*[range(n) for n in ns]))
            L = ns[-1]
            pair = lambda a, b: sum(x * y * (L // n) for x, y, n in zip(a, b, ns)) % L  # noqa: E731
            neg = lambda g: tuple((-a) % n for a, n in zip(g, ns))  # noqa: E731
            orbits = sorted({tuple(sorted({g, neg(g)})) for g in elts if any(g)})
            cos = [cos2pi(Fraction(d, L)) for d in range(L)]
            for chi in elts:
                if not any(chi) or neg(chi) < chi:
                    continue
                k = len({pair(chi, x) for x in elts})
                bound = best_degree(N, k)
                for size in range(len(orbits), 0, -1):
                    for sub in itertools.combinations(orbits, size):
                        C = [g for o in sub for g in o]
                        if len(C) <= bound:
                            continue
                        checked += 1
                        stable = True
                        for psi in elts[1:]:
                            hi_sum = 0
                            for g in C:
                                c, x = cos[pair(chi, g)], cos[pair(psi, g)]
                                a = (ONE - x[1], ONE - x[0])
                                hi_sum += max(c[0] * a[0], c[0] * a[1], c[1] * a[0], c[1] * a[1])
                            if hi_sum <= (len(C) << (P + 40)):  # <= 0 up to rounding
                                stable = False
                                break
                        assert not stable, (ns, chi, C, bound)
    print(f"OK brute force N <= {limit}: {checked} connection sets above the bound, none strictly stable")


if __name__ == "__main__":
    witnesses_from_claim()
    least_orders()
    circulant_table()
    if "--brute" in sys.argv:
        brute(int(sys.argv[sys.argv.index("--brute") + 1]))
