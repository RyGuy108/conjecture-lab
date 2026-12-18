"""Re-check the recorded counts of OEIS A402762: degree-n polynomials f with all coefficients
in {-1, 1} such that |f(z)| >= 1 for every z with |z| = 1.

Run from the repo root:
    uv run python problems/a402762_unimodular_pm1/verify.py            # the recorded result
    uv run python problems/a402762_unimodular_pm1/verify.py PATH       # another input, e.g. a control

The record holds, for each n >= 1, the values computed by two programs (program B runs only
for odd n). This script checks that: the record has the right shape and every value is a
non-negative int divisible by 4; the programs agree on every n; the published terms a(1..30)
equal OEIS A402762 (hard-coded below, read 2026-12-18); every term beyond them has values from
two programs; and a(0..LIMIT) equal a recount by a third method written here.

The recount is exact and uses no floating point. For f = sum e_k z^k with e_k = +-1 and
autocorrelations c_k = sum_i e_i e_(i+k), on |z| = 1 we have |f(z)|^2 = f(z) f(1/z) =
c_0 + sum_k c_k (z^k + z^-k) (the self-reciprocal Laurent polynomial f(z) f(1/z)), so with
z = e^(it) and x = cos t,
    G(x) = |f|^2 - 1 = (c_0 - 1) + 2 sum_(k>=1) c_k T_k(x)
is an integer polynomial (T_k the Chebyshev polynomials), and |f| >= 1 on the circle iff
G >= 0 on [-1, 1]. That is decided exactly: the distinct roots of G in (-1, 1) (roots of the
squarefree part G / gcd(G, G')) are isolated by bisection with Sturm sequences over Fraction,
and G is evaluated at a rational point in every gap between consecutive roots and at both
ends. All 2^(n+1) sign vectors are tested, with no symmetry reduction.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
# OEIS A402762, a(0..30), read 2026-12-18 (S. Manyama, Nov 26 2026; keywords nonn,hard,more).
OEIS = [2, 0, 4, 0, 12, 8, 28, 16, 108, 56, 324, 416, 964, 784, 3960, 3984, 11236, 14168,
        37516, 49040, 142932, 160504, 473800, 756560, 1700192, 2296008, 6417748, 8923760,
        22277120, 34096192, 81464764]
LIMIT = 10

Poly = list  # coefficients (int or Fraction), lowest degree first


def trim(p: Poly) -> Poly:
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def is_zero(p: Poly) -> bool:
    return len(p) == 1 and p[0] == 0


def evaluate(p: Poly, x: Fraction) -> Fraction:
    s = Fraction(0)
    for a in reversed(p):
        s = s * x + a
    return s


def derivative(p: Poly) -> Poly:
    return trim([i * p[i] for i in range(1, len(p))]) if len(p) > 1 else [0]


def poly_divmod(a: Poly, b: Poly) -> tuple[Poly, Poly]:
    r = [Fraction(x) for x in trim(a)]
    b = [Fraction(x) for x in trim(b)]
    q = [Fraction(0)] * max(1, len(r) - len(b) + 1)
    while len(r) >= len(b) and not is_zero(r):
        c = r[-1] * Fraction(b[-1].denominator, b[-1].numerator)
        d = len(r) - len(b)
        q[d] = c
        for i in range(len(b)):
            r[i + d] -= c * b[i]
        r = trim(r[:-1]) if len(r) > 1 else [Fraction(0)]
    return trim(q), trim(r)


def poly_gcd(a: Poly, b: Poly) -> Poly:
    a, b = trim(a), trim(b)
    while not is_zero(b):
        a, b = b, poly_divmod(a, b)[1]
    return a


def sturm_chain(p: Poly) -> list[Poly]:
    chain = [p, derivative(p)]
    while len(chain[-1]) > 1:
        r = poly_divmod(chain[-2], chain[-1])[1]
        if is_zero(r):
            break
        chain.append([-x for x in r])
    return chain


def sign_changes(chain: list[Poly], x: Fraction) -> int:
    vals = [v for v in (evaluate(p, x) for p in chain) if v != 0]
    return sum(1 for i in range(1, len(vals)) if (vals[i] > 0) != (vals[i - 1] > 0))


def chebyshev(nmax: int) -> list[Poly]:
    t = [[1], [0, 1]]
    for k in range(2, nmax + 1):
        a = [0] + [2 * x for x in t[k - 1]]
        b = t[k - 2] + [0] * (len(a) - len(t[k - 2]))
        t.append([x - y for x, y in zip(a, b)])
    return t


def g_poly(e: list[int], cheb: list[Poly]) -> Poly:
    """G(cos t) = |f(e^(it))|^2 - 1 as an integer polynomial in x = cos t."""
    n = len(e) - 1
    c = [sum(e[i] * e[i + k] for i in range(n + 1 - k)) for k in range(n + 1)]
    g = [0] * (n + 1)
    g[0] += c[0] - 1
    for k in range(1, n + 1):
        for i, a in enumerate(cheb[k]):
            g[i] += 2 * c[k] * a
    return trim(g)


def nonnegative_on_interval(g: Poly) -> bool:
    """Exact test of g(x) >= 0 for all x in [-1, 1]."""
    if is_zero(g):
        return True
    lo, hi = Fraction(-1), Fraction(1)
    if evaluate(g, lo) < 0 or evaluate(g, hi) < 0:
        return False
    if len(g) == 1:
        return g[0] > 0
    s = poly_divmod(g, poly_gcd(g, derivative(g)))[0]  # squarefree part, same distinct roots
    for r in (lo, hi):  # remove the roots +-1 so the interval ends are not roots of s
        while len(s) > 1 and evaluate(s, r) == 0:
            s = poly_divmod(s, [-r, 1])[0]
    if len(s) == 1:  # no root in (-1, 1): the sign of g there is constant
        return evaluate(g, Fraction(0)) >= 0
    chain = sturm_chain(s)

    def count(a: Fraction, b: Fraction) -> int:  # distinct roots of s in (a, b); a, b not roots
        return sign_changes(chain, a) - sign_changes(chain, b)

    def split(a: Fraction, b: Fraction) -> Fraction:  # a point of (a, b) that is not a root of s
        k = 2
        while True:
            m = a + (b - a) * Fraction(1, k)
            if evaluate(s, m) != 0:
                return m
            k += 1

    boxes: list[tuple[Fraction, Fraction]] = []  # disjoint, sorted, exactly one root each

    def isolate(a: Fraction, b: Fraction) -> None:
        k = count(a, b)
        if k == 0:
            return
        if k == 1:
            boxes.append((a, b))
            return
        m = split(a, b)
        isolate(a, m)
        isolate(m, b)

    isolate(lo, hi)
    # One sample in each component of (-1, 1) minus the roots: g has constant sign there.
    samples = [b for _, b in boxes[:-1]]  # b_i lies strictly between root i and root i+1
    if not boxes:
        samples.append(Fraction(0))
    else:
        a, b = boxes[0]  # a point of (-1, first root)
        while True:
            m = split(a, b)
            if count(a, m) == 0:
                samples.append(m)
                break
            b = m
        a, b = boxes[-1]  # a point of (last root, 1)
        while True:
            m = split(a, b)
            if count(m, b) == 0:
                samples.append(m)
                break
            a = m
    return all(evaluate(g, x) >= 0 for x in samples)


def count_polys(n: int, cheb: list[Poly]) -> int:
    total = 0
    for mask in range(1 << (n + 1)):
        e = [1 if (mask >> k) & 1 else -1 for k in range(n + 1)]
        f1 = sum(e)
        fm1 = sum(e[k] if k % 2 == 0 else -e[k] for k in range(n + 1))
        if f1 * f1 < 1 or fm1 * fm1 < 1:  # |f(1)| < 1 or |f(-1)| < 1 (exact shortcut)
            continue
        if nonnegative_on_interval(g_poly(e, cheb)):
            total += 1
    return total


def recount(nmax: int) -> list[int]:
    cheb = chebyshev(max(nmax, 1))
    return [count_polys(n, cheb) for n in range(nmax + 1)]


def fail(msg: str) -> int:
    print(f"verify.py: FAIL: {msg}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as e:
        return fail(f"cannot read {path}: {e}")
    terms = data.get("terms") if isinstance(data, dict) else None
    if not isinstance(terms, list) or len(terms) < len(OEIS):
        return fail(f"record needs a list 'terms' (n = 1, 2, ...) extending the published a(1..{len(OEIS) - 1})")
    for i, t in enumerate(terms):
        n = i + 1
        if not isinstance(t, dict) or t.get("n") != n:
            return fail(f"term for n = {n} missing or out of order")
        vals = t.get("values")
        if not isinstance(vals, list) or not vals:
            return fail(f"a({n}) has no values")
        for v in vals:
            if type(v) is not int or v < 0 or v % 4 != 0:
                return fail(f"a({n}) value {v!r} is not a non-negative int divisible by 4")
        if len(set(vals)) != 1:
            return fail(f"a({n}) programs disagree: {vals}")
        if n < len(OEIS):
            if vals[0] != OEIS[n]:
                return fail(f"a({n}) = {vals[0]} differs from OEIS {OEIS[n]}")
        elif len(vals) < 2:
            return fail(f"new term a({n}) needs values from two programs")
    counts = recount(LIMIT)
    for n, c in enumerate(counts):
        if c != OEIS[n]:
            return fail(f"exact recount a({n}) = {c} differs from OEIS {OEIS[n]}")
        if n >= 1 and terms[n - 1]["values"][0] != c:
            return fail(f"a({n}) recorded {terms[n - 1]['values'][0]}, exact recount gives {c}")
    new = {t["n"]: t["values"][0] for t in terms[len(OEIS) - 1:]}
    print(f"A402762: exact recount n<={LIMIT} ok, OEIS terms ok, new terms {new} agree across programs")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
