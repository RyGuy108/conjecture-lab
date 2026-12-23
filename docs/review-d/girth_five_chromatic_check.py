#!/usr/bin/env python3
"""Reviewer's separate check for problems/girth_five_chromatic (account D, 2026-12-22).

Own code, exact integer arithmetic, nothing imported from problems/.  It re-checks the finite,
computable part of the claim

    n_6(5) <= 721,392  (X^{41,113})      n_7(5) <= 6,004,380  (X^{37,229})

with methods that differ from the repository's verify.py (2x2 matrices mod q, parent-tracking BFS):

  M1  hypotheses of LPS (Combinatorica 8 (1988) 261-277, Sections 1-2): p, q unequal primes, both
      1 mod 4; Legendre symbol (p/q) by the Jacobi reciprocity algorithm AND by an explicit square
      root of p mod q (the repository uses Euler's criterion).
  M2  order q(q^2-1)/2 and degree p+1.
  M3  generators as integer quaternions of norm p (a0 > 0 odd, a1, a2, a3 even), counted against
      Jacobi's p+1, closed under conjugation; the graph is built in the quaternion algebra over F_q
      modulo scalars, NOT with matrices.  The script checks that LPS's map (2.1)
      a0 + a1 i + a2 j + a3 k  ->  [[a0 + i a1, a2 + i a3], [-a2 + i a3, a0 - i a1]]
      is a ring isomorphism H(F_q) -> M_2(F_q) (multiplicative on the basis, nonzero determinant of
      the coordinate map), so both models give the same Cayley graph.
  M4  girth >= g by counting reduced words: girth >= 2D+1 iff the reduced words of length <= D take
      1 + (p+1)(p^D - 1)/(p - 1) different values; girth >= 2D+2 iff moreover no reduced word of
      length D+1 takes a value in that ball.  (No parent pointers, no non-tree-edge logic.)
  M5  girth by a norm equation (LPS, proof of Theorem 3.4, with Lemma 3.1 / Corollary 3.2):
      girth(X^{p,q}) = min { t >= 1 : p^t = a0^2 + 4 q^2 (b1^2 + b2^2 + b3^2), (b1,b2,b3) != 0 }.
      Three-square representations are found by exhaustive search (no theorem used for the two
      witnesses).  The solution at t = girth is factored into a reduced word of length t in the
      generators, and that word is multiplied out again mod q: an explicit cycle of length exactly t
      with pairwise different vertices.  So M4 gives girth >= g and M5 gives the exact girth.
  M6  connectivity, two ways: (a) the ball of radius 3 has more than q(q-1)/2 elements, the largest
      order of a proper subgroup of PSL(2,q) for a prime q >= 13 (Dickson's classification; cited
      from memory, NOT opened in this review); (b) `--full P Q` walks the whole graph (slow in
      Python; the companion girth_five_chromatic_full.c does it in seconds).
  M7  the chromatic bound as an integer statement.  For a k-regular graph on n vertices with least
      eigenvalue m < 0 an independent set A has |A| <= n(-m)/(k - m) (ratio bound; five-line proof
      in the review draft), so chi >= n/alpha >= 1 + k/(-m).  With LPS Theorem 4.1 (every eigenvalue
      other than k = p+1 has absolute value <= 2 sqrt p in the non-bipartite case) this gives
      chi >= 1 + (p+1)/(2 sqrt p), i.e. chi >= the least integer c with 4p(c-1)^2 >= (p+1)^2.
      The script prints that c, and also the least integer c' with 4p c'^2 >= (p+1)^2, which is what
      LPS's own inequality (ii)(d) / (5.9), chi >= (p+1)/(2 sqrt p), gives.  For p = 37 and 41:
      c = 5 but c' = 4, so the claim needs Hoffman's bound, not LPS's stated chromatic bound.

Usage (from the repository root):
    python3 docs/review-d/girth_five_chromatic_check.py                 # recorded result.json
    python3 docs/review-d/girth_five_chromatic_check.py PATH            # another record (near miss)
    python3 docs/review-d/girth_five_chromatic_check.py --selftest      # cross-validate M4/M5/BFS on small cases
    python3 docs/review-d/girth_five_chromatic_check.py --scan          # smallest orders by the same method
    python3 docs/review-d/girth_five_chromatic_check.py --full 41 113   # whole-graph walk (minutes)
Exit code 0 only if every witness passes every check.
"""

from __future__ import annotations

import json
import sys
from math import isqrt
from pathlib import Path

DEFAULT = Path(__file__).resolve().parents[2] / "problems" / "girth_five_chromatic" / "result.json"
FIELDS = ("g", "k", "p", "q", "order", "degree")


# ---------------------------------------------------------------- arithmetic helpers
def prime(n: int) -> bool:
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    f = 5
    while f * f <= n:
        if n % f == 0 or n % (f + 2) == 0:
            return False
        f += 6
    return True


def jacobi(a: int, n: int) -> int:
    """Jacobi symbol (a/n), n odd positive, by quadratic reciprocity."""
    assert n > 0 and n % 2 == 1
    a %= n
    s = 1
    while a:
        while a % 2 == 0:
            a //= 2
            if n % 8 in (3, 5):
                s = -s
        a, n = n, a
        if a % 4 == 3 and n % 4 == 3:
            s = -s
        a %= n
    return s if n == 1 else 0


def has_sqrt(a: int, q: int) -> bool:
    a %= q
    return any(x * x % q == a for x in range(1, q))


def three_squares(m: int):
    """Some (b1, b2, b3) with b1^2 + b2^2 + b3^2 = m, or None.  Exhaustive."""
    for b1 in range(isqrt(m) + 1):
        r = m - b1 * b1
        for b2 in range(b1, isqrt(r) + 1):
            s = r - b2 * b2
            if s < b2 * b2:
                break
            b3 = isqrt(s)
            if b3 * b3 == s:
                return (b1, b2, b3)
    return None


def legendre_three_square(m: int) -> bool:
    """m >= 0 is a sum of three squares iff m is not 4^a (8b + 7) (Legendre).  Used only by --scan."""
    if m == 0:
        return True
    while m % 4 == 0:
        m //= 4
    return m % 8 != 7


# ---------------------------------------------------------------- quaternions
def qmul(x, y):
    a0, a1, a2, a3 = x
    b0, b1, b2, b3 = y
    return (a0 * b0 - a1 * b1 - a2 * b2 - a3 * b3,
            a0 * b1 + a1 * b0 + a2 * b3 - a3 * b2,
            a0 * b2 - a1 * b3 + a2 * b0 + a3 * b1,
            a0 * b3 + a1 * b2 - a2 * b1 + a3 * b0)


def conj(x):
    return (x[0], -x[1], -x[2], -x[3])


def norm(x) -> int:
    return sum(t * t for t in x)


def lps_generators(p: int):
    """Integer quaternions of norm p with a0 > 0 odd and a1, a2, a3 even."""
    two = {}                                   # r -> list of (even, even) with squares summing to r
    lim = isqrt(p)
    ev = [e for e in range(-lim, lim + 1) if e % 2 == 0]
    for x in ev:
        for y in ev:
            two.setdefault(x * x + y * y, []).append((x, y))
    out = []
    for a0 in range(1, lim + 1, 2):
        for a1 in ev:
            r = p - a0 * a0 - a1 * a1
            for a2, a3 in two.get(r, ()):
                out.append((a0, a1, a2, a3))
    return out


class Proj:
    """H(F_q)^* modulo scalars; classes are 4-tuples whose first nonzero entry is 1."""

    def __init__(self, q: int):
        self.q = q
        self.inv = [0] * q
        for x in range(1, q):
            self.inv[x] = pow(x, q - 2, q)

    def cls(self, x):
        q = self.q
        x = tuple(t % q for t in x)
        for t in x:
            if t:
                u = self.inv[t]
                return tuple(v * u % q for v in x)
        raise ValueError("zero quaternion")

    def mul(self, x, y):
        return self.cls(qmul(x, y))


def matrix_model_agrees(q: int) -> bool:
    """LPS (2.1) is a ring isomorphism H(F_q) -> M_2(F_q)."""
    i = next(x for x in range(1, q) if (x * x + 1) % q == 0)

    def mat(a):
        return ((a[0] + i * a[1]) % q, (a[2] + i * a[3]) % q, (-a[2] + i * a[3]) % q, (a[0] - i * a[1]) % q)

    def mm(x, y):
        return ((x[0] * y[0] + x[1] * y[2]) % q, (x[0] * y[1] + x[1] * y[3]) % q,
                (x[2] * y[0] + x[3] * y[2]) % q, (x[2] * y[1] + x[3] * y[3]) % q)

    basis = [(1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)]
    for u in basis:
        for v in basis:
            if mat(tuple(t % q for t in qmul(u, v))) != mm(mat(u), mat(v)):
                return False
    if mat(basis[0]) != (1, 0, 0, 1):
        return False
    # determinant of the 4x4 coordinate map (rows: images of 1, i, j, k) by Gaussian elimination mod q
    rows = [list(mat(u)) for u in basis]
    det = 1
    for c in range(4):
        piv = next((r for r in range(c, 4) if rows[r][c] % q), None)
        if piv is None:
            return False
        if piv != c:
            rows[c], rows[piv] = rows[piv], rows[c]
            det = -det
        det = det * rows[c][c] % q
        ic = pow(rows[c][c], q - 2, q)
        for r in range(c + 1, 4):
            f = rows[r][c] * ic % q
            rows[r] = [(a - f * b) % q for a, b in zip(rows[r], rows[c])]
    return det % q != 0


# ---------------------------------------------------------------- M4: reduced-word count
def word_girth_at_least(p: int, q: int, g: int):
    """(ok, message, ball_sizes).  ok iff girth(X^{p,q}) >= g, for g >= 3, by reduced-word counting."""
    G = Proj(q)
    gens = lps_generators(p)
    if len(gens) != p + 1:
        return False, f"{len(gens)} quaternions of norm p, expected {p + 1}", []
    if any(conj(s) not in gens for s in gens):
        return False, "generator set not closed under conjugation", []
    cl = [G.cls(s) for s in gens]
    e = G.cls((1, 0, 0, 0))
    if len(set(cl)) != p + 1 or e in cl:
        return False, "generators are not p+1 different non-identity elements of PGL(2,q)", []
    back = [gens.index(conj(s)) for s in gens]          # index of the inverse generator
    if any(G.mul(cl[j], cl[back[j]]) != e for j in range(p + 1)):
        return False, "conjugate is not the inverse", []
    D = (g - 1) // 2                                       # g = 2D+1 or 2D+2
    seen = {e}
    level = [(e, -1)]
    sizes = [1]
    for d in range(1, D + 1):
        nxt = []
        for x, last in level:
            for j in range(p + 1):
                if last >= 0 and j == back[last]:
                    continue
                y = G.mul(x, cl[j])
                if y in seen:
                    return False, f"two reduced words of length <= {d} agree: a cycle of length <= {2 * d}", sizes
                seen.add(y)
                nxt.append((y, j))
        level = nxt
        sizes.append(len(seen))
    tree = 1 + sum((p + 1) * p ** (d - 1) for d in range(1, D + 1))
    if len(seen) != tree:
        return False, "ball is not a tree", sizes
    if g % 2 == 0:
        for x, last in level:
            for j in range(p + 1):
                if last >= 0 and j == back[last]:
                    continue
                if G.mul(x, cl[j]) in seen:
                    return False, f"a reduced word of length {D + 1} lands in the ball of radius {D}: a cycle of length <= {2 * D + 1}", sizes
    return True, f"reduced words of length <= {D} give {tree} different elements" + (
        f"; no word of length {D + 1} returns to that ball" if g % 2 == 0 else ""), sizes


def ball_size(p: int, q: int, radius: int) -> int:
    G = Proj(q)
    cl = [G.cls(s) for s in lps_generators(p)]
    seen = {G.cls((1, 0, 0, 0))}
    layer = list(seen)
    for _ in range(radius):
        nxt = []
        for x in layer:
            for s in cl:
                y = G.mul(x, s)
                if y not in seen:
                    seen.add(y)
                    nxt.append(y)
        layer = nxt
    return len(seen)


# ---------------------------------------------------------------- M5: norm equation
def norm_girth(p: int, q: int, tmax: int = 40):
    """(t, a0, (b1,b2,b3)) for the least t >= 1 with p^t = a0^2 + 4q^2(b1^2+b2^2+b3^2), b != 0."""
    M = 4 * q * q
    for t in range(1, tmax + 1):
        P = p ** t
        a0 = 1
        while a0 * a0 < P:
            d = P - a0 * a0
            if d % M == 0:
                b = three_squares(d // M)
                if b is not None:
                    return t, a0, b
            a0 += 2
    return None


def roots_mod_q2(P: int, q: int):
    """All x mod q^2 with x^2 = P mod q^2 (q odd prime not dividing P)."""
    out = []
    for r in range(1, q):
        if (r * r - P) % q == 0:
            s = ((P - r * r) // q) * pow(2 * r, q - 2, q) % q
            x = (r + q * s) % (q * q)
            assert (x * x - P) % (q * q) == 0
            out.append(x)
    return out


def norm_girth_fast(p: int, q: int, tmax: int = 40) -> int | None:
    """Same minimum as norm_girth, using square roots mod q^2 and Legendre's three-square theorem."""
    M = 4 * q * q
    for t in range(1, tmax + 1):
        P = p ** t
        top = isqrt(P)
        for r in roots_mod_q2(P, q):
            a0 = r
            while a0 <= top:
                d = P - a0 * a0
                if a0 % 2 == 1 and d > 0 and d % M == 0 and legendre_three_square(d // M):
                    return t
                a0 += q * q
    return None


def factor_into_word(alpha, p: int, gens):
    """alpha integral, norm p^t, a0 odd, a1..a3 even, not divisible by p: the generators s_1..s_t with
    alpha = +- s_1 s_2 ... s_t (LPS Lemma 3.1), found by peeling left factors."""
    word = []
    cur = alpha
    while norm(cur) > 1:
        hit = None
        for s in gens:
            c = qmul(conj(s), cur)
            if all(t % p == 0 for t in c):
                if hit is not None:
                    raise ValueError("left factor not unique")
                hit = (s, tuple(t // p for t in c))
        if hit is None:
            raise ValueError("no left factor")
        word.append(hit[0])
        cur = hit[1]
    if cur not in ((1, 0, 0, 0), (-1, 0, 0, 0)):
        raise ValueError("did not end at a unit +-1")
    return word


def explicit_cycle(p: int, q: int, t: int, a0: int, b) -> tuple[bool, str]:
    """Turn a solution of the norm equation into a closed reduced word of length t and re-check it."""
    gens = lps_generators(p)
    G = Proj(q)
    e = G.cls((1, 0, 0, 0))
    # some sign pattern / order of (b1,b2,b3) is as good as any other: each is a solution
    alpha = (a0, 2 * q * b[0], 2 * q * b[1], 2 * q * b[2])
    if norm(alpha) != p ** t:
        return False, "norm identity fails"
    if all(x % p == 0 for x in alpha):
        return False, "solution divisible by p"
    word = factor_into_word(alpha, p, gens)
    if len(word) != t:
        return False, "word length differs from t"
    if any(word[j + 1] == conj(word[j]) for j in range(t - 1)) or word[0] == conj(word[-1]):
        return False, "word is not cyclically reduced"
    prod = (1, 0, 0, 0)
    for s in word:
        prod = qmul(prod, s)
    if prod != alpha and prod != tuple(-x for x in alpha):
        return False, "word does not multiply back to the solution"
    x = e
    visited = [e]
    for s in word:
        x = G.mul(x, s)
        visited.append(x)
    if x != e:
        return False, "word is not the identity in PGL(2,q)"
    if len(set(visited[:-1])) != t:
        return False, "closed walk repeats a vertex"
    return True, "word " + " ".join(str(s) for s in word)


# ---------------------------------------------------------------- M7: integer chromatic bounds
def hoffman_integer(p: int) -> int:
    """Least integer c >= 1 with c >= 1 + (p+1)/(2 sqrt p), i.e. 4p(c-1)^2 >= (p+1)^2."""
    c = 1
    while 4 * p * (c - 1) ** 2 < (p + 1) ** 2:
        c += 1
    return c


def lps_stated_integer(p: int) -> int:
    """Least integer c with c >= (p+1)/(2 sqrt p): LPS (ii)(d) and (5.9), without the '+1'."""
    c = 0
    while 4 * p * c * c < (p + 1) ** 2:
        c += 1
    return c


# ---------------------------------------------------------------- witness check
def check(w) -> list[str]:
    if not isinstance(w, dict) or set(w) != set(FIELDS) or any(type(w[f]) is not int for f in FIELDS):
        return [f"record must have exactly the integer fields {FIELDS}"]
    g, k, p, q, order, degree = (w[f] for f in FIELDS)
    bad = []
    if k != 5:
        bad.append("k must be 5")
    if g < 3:
        bad.append("g must be at least 3")
    if not (prime(p) and prime(q)) or p == q or p % 4 != 1 or q % 4 != 1:
        return bad + ["p and q must be unequal primes congruent to 1 mod 4 (LPS Section 2)"]
    j = jacobi(p, q)
    if (j == 1) != has_sqrt(p, q):
        return bad + ["internal: Jacobi symbol and square-root search disagree"]
    if j != 1:
        bad.append("(p/q) = -1: X^{p,q} is the bipartite graph on PGL(2,q), chromatic number 2")
    if order != q * (q * q - 1) // 2:
        bad.append(f"order is not q(q^2-1)/2 = {q * (q * q - 1) // 2}")
    if degree != p + 1:
        bad.append(f"degree is not p+1 = {p + 1}")
    c = hoffman_integer(p)
    if c < k:
        bad.append(f"Hoffman with |lambda_min| <= 2 sqrt p gives only chi >= {c}")
    if not matrix_model_agrees(q):
        bad.append("quaternion and matrix models differ")
    if bad:
        return bad
    ok, msg, sizes = word_girth_at_least(p, q, g)
    if not ok:
        return [f"girth < {g}: {msg}"]
    sol = norm_girth(p, q)
    if sol is None:
        return ["norm equation: no solution found"]
    t, a0, b = sol
    if t < g:
        return [f"norm equation gives girth {t} < {g}"]
    okc, cmsg = explicit_cycle(p, q, t, a0, b)
    if not okc:
        return [f"explicit cycle check failed: {cmsg}"]
    b3 = ball_size(p, q, 3)
    conn = b3 > q * (q - 1) // 2 and q >= 13
    print(f"  X^({p},{q}): (p/q) = {j}; order {order}; degree {degree}; girth >= {g} [{msg}]")
    print(f"    ball sizes {sizes}; norm equation: girth = {t} exactly, "
          f"{p}^{t} = {a0}^2 + 4*{q}^2*({b[0]}^2+{b[1]}^2+{b[2]}^2); {cmsg}")
    print(f"    ball of radius 3 has {b3} elements, q(q-1)/2 = {q * (q - 1) // 2}: "
          f"{'generates PSL(2,q) by Dickson' if conn else 'connectivity NOT shown this way'}")
    print(f"    chromatic: Hoffman integer bound {c}; LPS (ii)(d) alone gives {lps_stated_integer(p)}")
    if not conn:
        return ["connectivity not established by the ball-size argument"]
    return []


# ---------------------------------------------------------------- modes
def full_walk(p: int, q: int) -> int:
    """Whole component of the identity: size, layers, exact girth, an odd cycle if any."""
    G = Proj(q)
    cl = [G.cls(s) for s in lps_generators(p)]
    e = G.cls((1, 0, 0, 0))
    depth = {e: 0}
    layer = [e]
    d = 0
    layers = [1]
    while layer:
        nxt = []
        for x in layer:
            for s in cl:
                y = G.mul(x, s)
                if y not in depth:
                    depth[y] = d + 1
                    nxt.append(y)
        layer = nxt
        d += 1
        if nxt:
            layers.append(len(nxt))
    girth = None
    odd = False
    for x, dx in depth.items():
        up = same = 0
        for s in cl:
            dy = depth[G.mul(x, s)]
            if dy == dx - 1:
                up += 1
            elif dy == dx:
                same += 1
        if same:
            odd = True
        for cand in ((2 * dx) if up >= 2 else None, (2 * dx + 1) if same else None):
            if cand is not None and (girth is None or cand < girth):
                girth = cand
    exp = q * (q * q - 1) // 2
    print(f"full walk X^({p},{q}): reached {len(depth)} (|PSL(2,q)| = {exp}), layers {layers}, "
          f"girth {girth}, odd cycle {'yes' if odd else 'no'}")
    return 0 if len(depth) == exp else 1


def bfs_girth_small(p: int, q: int):
    """Exact girth and component size by a plain walk, for the self-test (small q only)."""
    G = Proj(q)
    cl = [G.cls(s) for s in lps_generators(p)]
    if len(set(cl)) != p + 1:
        return None, None
    e = G.cls((1, 0, 0, 0))
    depth = {e: 0}
    layer = [e]
    d = 0
    while layer:
        nxt = []
        for x in layer:
            for s in cl:
                y = G.mul(x, s)
                if y not in depth:
                    depth[y] = d + 1
                    nxt.append(y)
        layer = nxt
        d += 1
    girth = None
    for x, dx in depth.items():
        up = same = 0
        for s in cl:
            dy = depth[G.mul(x, s)]
            up += dy == dx - 1
            same += dy == dx
        for cand in ((2 * dx) if up >= 2 else None, (2 * dx + 1) if same else None):
            if cand is not None and (girth is None or cand < girth):
                girth = cand
    return girth, len(depth)


def selftest() -> int:
    bad = 0
    for m in range(0, 4000):
        if (three_squares(m) is not None) != legendre_three_square(m):
            print("three-square test disagrees at", m)
            bad += 1
    for p in (5, 13, 17, 29, 37, 41):
        if len(lps_generators(p)) != p + 1:
            print("generator count wrong for", p)
            bad += 1
    rows = []
    for p in (5, 13, 17, 29):
        for q in (13, 17, 29, 37):
            if p == q:
                continue
            j = jacobi(p, q)
            if (j == 1) != has_sqrt(p, q) or (j == 1) != (pow(p, (q - 1) // 2, q) == 1):
                print("Legendre disagreement", p, q)
                bad += 1
            girth, size = bfs_girth_small(p, q)
            if girth is None:
                rows.append((p, q, j, "generators collide mod q"))
                continue
            exp = q * (q * q - 1) // (2 if j == 1 else 1)
            ns = norm_girth(p, q)
            nf = norm_girth_fast(p, q)
            wg = max(g for g in range(3, girth + 2) if word_girth_at_least(p, q, g)[0]) if girth >= 3 else None
            ok = size == exp and ns is not None and ns[0] == girth == nf and wg == girth
            if ok:
                ok = explicit_cycle(p, q, ns[0], ns[1], ns[2])[0]
            rows.append((p, q, j, f"size {size} girth: walk {girth}, norm {ns[0] if ns else None}, "
                                  f"fast {nf}, words {wg} {'ok' if ok else 'MISMATCH'}"))
            bad += not ok
    for r in rows:
        print("  selftest", *r)
    print("SELFTEST", "OK" if not bad else f"FAILED ({bad})")
    return 1 if bad else 0


def scan() -> int:
    """Smallest order q(q^2-1)/2 with chi >= 5 by Hoffman and girth >= g, over ALL admissible (p, q).

    Finite because a (p+1)-regular graph of girth >= 6 has at least 2(1 + p + p^2) vertices and one
    of girth >= 7 at least 1 + (p+1)(1 + p + p^2) (Moore bounds)."""
    for g, cap, moore in ((6, 721392, lambda p: 2 * (1 + p + p * p)),
                          (7, 6004380, lambda p: 1 + (p + 1) * (1 + p + p * p))):
        for label, qok in (("LPS hypotheses (q = 1 mod 4)", lambda q: q % 4 == 1),
                           ("q any odd prime (outside LPS 1988; needs Davidoff-Sarnak-Valette)", lambda q: True)):
            hits = []
            q = 3
            while q * (q * q - 1) // 2 <= cap:
                if prime(q) and qok(q):
                    n = q * (q * q - 1) // 2
                    p = 5
                    while moore(p) <= n:
                        if prime(p) and p % 4 == 1 and p != q and hoffman_integer(p) >= 5 and jacobi(p, q) == 1:
                            t = norm_girth_fast(p, q)
                            if t is not None and t >= g:
                                hits.append((n, p, q, t))
                        p += 4
                q += 2
            hits.sort()
            print(f"girth >= {g}, order <= {cap}, {label}: {len(hits)} pair(s)")
            for n, p, q, t in hits[:12]:
                print(f"    order {n}  p = {p}  q = {q}  girth {t}")
    return 0


def main(argv: list[str]) -> int:
    if argv and argv[0] == "--selftest":
        return selftest()
    if argv and argv[0] == "--scan":
        return scan()
    if argv and argv[0] == "--full":
        return full_walk(int(argv[1]), int(argv[2]))
    path = Path(argv[0]) if argv else DEFAULT

    def no_float(s):
        raise ValueError("float in record")

    try:
        data = json.loads(path.read_text(), parse_float=no_float, parse_constant=no_float)
        ws = data["witnesses"]
        if not isinstance(ws, list) or not ws:
            raise ValueError("no witnesses")
    except Exception as exc:  # noqa: BLE001
        print(f"REJECT {path}: unreadable record ({exc!r})")
        return 1
    rc = 0
    for w in ws:
        errs = check(w)
        if errs:
            rc = 1
            print(f"REJECT {w}: " + "; ".join(errs))
        else:
            print(f"ACCEPT n_{w['g']}(5) <= {w['order']} via X^({w['p']},{w['q']}), given LPS Theorem 4.1")
    return rc


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
