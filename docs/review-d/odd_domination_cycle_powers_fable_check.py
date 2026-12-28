"""Independent check of problems/odd_domination_cycle_powers/PROOF.md (Theorems A to D, Lemmas 1 to 3).

Nothing is imported from the repository.  Standard library only.  Exact arithmetic only: Python ints,
bit masks and arithmetic mod 2.  Every object is built from the definitions of STATEMENT.md:

  * C_n^k: residues mod n, two joined if their distance round the cycle is 1..k; G(n, k) is its complement.
  * D is odd dominating if every closed neighbourhood meets D in an odd number of vertices.
  * a CODS is an odd dominating set that induces a connected graph.
  * the recurrence q(j) + q(j+k) + q(j+k+1) = q(j+2k+1) mod 2.

Run:  cd <repo> && PYTHONDONTWRITEBYTECODE=1 uv run python <this file>
The only file read is problems/odd_domination_cycle_powers/result.json (as data), if it is there.
Prints the number of checks and failures; exit code 1 on any failure.
"""

from __future__ import annotations

import json
import random
import sys
import time
from math import gcd
from pathlib import Path

BRUTE_N = 20        # all 2^n vertex sets are listed for n <= BRUTE_N
LA_N = 64           # linear algebra over F_2 (own code) for n <= LA_N
ENUM_DIM = 18       # an affine solution space is listed in full if its dimension is at most this
C_NAMED_N = 120     # the sets named in the proof of Theorem C are tested for n <= C_NAMED_N
C_EXC_N = 240       # the exceptional pairs of Theorem C are listed in full for n <= C_EXC_N


class Tally:
    def __init__(self, name: str, quiet: bool = False) -> None:
        self.name, self.checks, self.fails, self.quiet, self.shown = name, 0, 0, quiet, 0

    def ok(self, cond: bool, label: str) -> bool:
        self.checks += 1
        if not cond:
            self.fails += 1
            if not self.quiet and self.shown < 12:
                self.shown += 1
                print(f"  FAIL [{self.name}] {label}")
        return bool(cond)


# ---------------------------------------------------------------- basic objects, from the definitions

def v2(m: int) -> int:
    c = 0
    while m % 2 == 0:
        m //= 2
        c += 1
    return c


def cdist(u: int, v: int, n: int) -> int:
    a = (u - v) % n
    return min(a, n - a)


def power_open(n: int, k: int) -> list[int]:
    """Open neighbourhoods in C_n^k (distance 1..k)."""
    return [sum(1 << w for w in range(n) if w != v and 1 <= cdist(v, w, n) <= k) for v in range(n)]


def comp_open_slow(n: int, k: int) -> list[int]:
    """Open neighbourhoods in G(n, k), the complement of C_n^k: different vertices not joined in C_n^k."""
    return [sum(1 << w for w in range(n) if w != v and not 1 <= cdist(v, w, n) <= k) for v in range(n)]


def rot(mask: int, r: int, n: int) -> int:
    r %= n
    full = (1 << n) - 1
    return ((mask << r) | (mask >> (n - r))) & full


def comp_open(n: int, k: int) -> list[int]:
    """Same as comp_open_slow, by rotating the neighbourhood of 0 (compared with the slow one for n <= 40 in the run)."""
    base = sum(1 << w for w in range(1, n) if not 1 <= cdist(0, w, n) <= k)
    return [rot(base, v, n) for v in range(n)]


def is_ods(near: list[int], D: int) -> bool:
    return all(((m | 1 << v) & D).bit_count() & 1 for v, m in enumerate(near))


def all_ods(near: list[int]) -> list[int]:
    closed = [m | 1 << v for v, m in enumerate(near)]
    return [D for D in range(1 << len(near)) if all((c & D).bit_count() & 1 for c in closed)]


def components(near: list[int], D: int) -> int:
    count, rest = 0, D
    while rest:
        seed = rest & -rest
        comp = frontier = seed
        while frontier:
            v = frontier.bit_length() - 1
            frontier &= ~(1 << v)
            new = near[v] & D & ~comp
            comp |= new
            frontier |= new
        rest &= ~comp
        count += 1
    return count


def connected(near: list[int], D: int) -> bool:
    return D > 0 and components(near, D) == 1


def complement_graph(near: list[int]) -> list[int]:
    n = len(near)
    full = (1 << n) - 1
    return [full & ~m & ~(1 << v) for v, m in enumerate(near)]


def graph_from_edges(n: int, edges) -> list[int]:
    near = [0] * n
    for a, b in edges:
        assert a != b
        near[a] |= 1 << b
        near[b] |= 1 << a
    return near


def least_ods_brute(near: list[int]) -> int:
    return min(D.bit_count() for D in all_ods(near))


# ---------------------------------------------------------------- polynomials over F_2 as ints

def pmul(a: int, b: int) -> int:
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        b >>= 1
    return r


def pdivmod(a: int, b: int) -> tuple[int, int]:
    q, db = 0, b.bit_length()
    while a.bit_length() >= db:
        sh = a.bit_length() - db
        q |= 1 << sh
        a ^= b << sh
    return q, a


def pgcd(a: int, b: int) -> int:
    while b:
        a, b = b, pdivmod(a, b)[1]
    return a


def red(a: int, n: int) -> int:
    """Reduce modulo x^n + 1."""
    mask, r = (1 << n) - 1, 0
    while a:
        r ^= a & mask
        a >>= n
    return r


def cmul(a: int, b: int, n: int) -> int:
    return red(pmul(a, b), n)


def mult(f: int, p: int) -> int:
    """Largest j with p^j | f, for f != 0."""
    j = 0
    while True:
        q, r = pdivmod(f, p)
        if r:
            return j
        f, j = q, j + 1


def exact_div(a: int, b: int) -> int:
    q, r = pdivmod(a, b)
    assert r == 0, "division is not exact"
    return q


_CYCLO: dict[int, int] = {}


def cyclo(delta: int) -> int:
    """Product of (x - z) over the roots of unity z of exact odd order delta, over F_2."""
    if delta not in _CYCLO:
        f = (1 << delta) | 1
        for sub in range(1, delta):
            if delta % sub == 0:
                f = exact_div(f, cyclo(sub))
        _CYCLO[delta] = f
    return _CYCLO[delta]


def divisors(m: int) -> list[int]:
    return [x for x in range(1, m + 1) if m % x == 0]


# ---------------------------------------------------------------- linear algebra over F_2

def gf2_solve(rows: list[int], rhs: list[int], nvars: int) -> tuple[int | None, list[int]]:
    """Solve rows * x = rhs. Returns (one solution or None, basis of the kernel)."""
    low_mask = (1 << nvars) - 1
    pivots: list[tuple[int, int]] = []
    consistent = True
    for r0, b in zip(rows, rhs):
        r = r0 | (b << nvars)
        for col, pr in pivots:
            if r >> col & 1:
                r ^= pr
        low = r & low_mask
        if low == 0:
            if r >> nvars & 1:
                consistent = False
            continue
        col = low.bit_length() - 1
        pivots = [(c, pr ^ r if pr >> col & 1 else pr) for c, pr in pivots]
        pivots.append((col, r))
    pivcols = {c for c, _ in pivots}
    x0 = 0
    for c, pr in pivots:
        if pr >> nvars & 1:
            x0 |= 1 << c
    basis = []
    for f in range(nvars):
        if f in pivcols:
            continue
        vec = 1 << f
        for c, pr in pivots:
            if pr >> f & 1:
                vec |= 1 << c
        basis.append(vec)
    return (x0 if consistent else None), basis


def rank(vectors: list[int]) -> int:
    piv: list[int] = []
    for v in vectors:
        for p in piv:
            v = min(v, v ^ p)
        if v:
            piv.append(v)
    return len(piv)


def span_iter(x0: int, basis: list[int]):
    """All x0 + span(basis), by a Gray code."""
    cur = x0
    yield cur
    for i in range(1, 1 << len(basis)):
        cur ^= basis[(i & -i).bit_length() - 1]
        yield cur


def matvec(rows: list[int], x: int) -> int:
    return sum(((r & x).bit_count() & 1) << i for i, r in enumerate(rows))


# ---------------------------------------------------------------- the notation of PROOF.md

def params(n: int, k: int) -> tuple[int, int, int, int, int, int]:
    K = k if k % 2 == 0 else k + 1
    L = k + 1 if k % 2 == 0 else k
    return K, L, gcd(n, K), gcd(n, L), v2(n), v2(K)


def poly_A(k: int) -> int:
    return exact_div(pmul(1 | 1 << k, 1 | 1 << (k + 1)), 3)


def poly_J(n: int) -> int:
    return (1 << n) - 1


def periodic_classes(n: int, p: int) -> list[int]:
    return [sum(1 << v for v in range(n) if v % p == r) for r in range(p)]


def is_periodic(S: int, p: int, n: int) -> bool:
    return rot(S, p, n) == S


def D0_proof(n: int, e: int) -> int:
    return sum(1 << v for v in range(n) if v % (2 * e) < e)


def D0_wrong(n: int, e: int) -> int:  # deliberately wrong: off by one
    return sum(1 << v for v in range(n) if v % (2 * e) <= e)


def least_proof(n: int, k: int) -> int:
    """Theorem A, n >= 2k + 2."""
    K, L, e, d, s, t = params(n, k)
    if s <= t:
        return n // max(d, e) if n % 2 else n // e
    return n // 2


def least_wrong_min(n: int, k: int) -> int:  # deliberately wrong: min in place of max
    K, L, e, d, s, t = params(n, k)
    if s <= t:
        return n // min(d, e) if n % 2 else n // e
    return n // 2


def least_wrong_strict(n: int, k: int) -> int:  # deliberately wrong: v2(n) < v2(K) in place of <=
    K, L, e, d, s, t = params(n, k)
    if s < t:
        return n // max(d, e) if n % 2 else n // e
    return n // 2


def exception_proof(n: int, k: int) -> bool:
    """Theorem C: True if G(n, k), n >= 2k + 3, is said to have NO connected odd dominating set."""
    return n % 8 == 0 and n >= 16 and k in (n // 2 - 2, n // 2 - 3) and (n, k) != (24, 9)


def exception_wrong_no24(n: int, k: int) -> bool:  # deliberately wrong: (24, 9) not taken out
    return n % 8 == 0 and n >= 16 and k in (n // 2 - 2, n // 2 - 3)


def exception_wrong_8(n: int, k: int) -> bool:  # deliberately wrong: n >= 8 in place of n >= 16
    return n % 8 == 0 and n >= 8 and k in (n // 2 - 2, n // 2 - 3) and (n, k) != (24, 9)


def period_proof(k: int) -> int:
    return 2 * k * (k + 1)


def period_wrong(k: int) -> int:  # deliberately wrong: the factor 2 is left out
    return k * (k + 1)


PATTERNS_PROOF = [
    "110011001100", "001100110011",
    "010111101000", "101000010111",
    "100001011110", "011110100001",
    "111010000101", "000101111010",
]
PATTERNS_WRONG = [*PATTERNS_PROOF[:2], "010111001000", *PATTERNS_PROOF[3:]]  # one bit changed


def pattern_mask(pattern: str, n: int) -> int:
    return sum(1 << v for v in range(n) if pattern[v % len(pattern)] == "1")


# ================================================================ section 1

def check_section1(T: Tally, rhs_shift: int = 1) -> None:
    for n in range(3, 41):
        for k in range(1, n):
            if 2 * k + 1 > n:
                continue
            # the neighbourhood of 0 in the cycle power is x^(-k) A, and has 2k different residues
            nb0 = power_open(n, k)[0]
            T.ok(nb0.bit_count() == 2 * k, f"n={n} k={k}: 2k different residues")
            A = poly_A(k)
            T.ok(red(A << (n - k % n), n) == nb0 or red(pmul(A, 1 << ((-k) % n)), n) == nb0, f"n={n} k={k}: nbhd = x^-k A")
            # (x + ... + x^k)(1 + x^(-k-1)) = x^(-k) A
            left = cmul(sum(1 << i for i in range(1, k + 1)), 1 | 1 << ((-k - 1) % n), n)
            T.ok(left == nb0 == cmul(A, 1 << ((-k) % n), n), f"n={n} k={k}: product formula")
            if n <= 40:
                T.ok(comp_open(n, k) == comp_open_slow(n, k), f"n={n} k={k}: rotation shortcut")
    for n in range(3, 13):
        J = poly_J(n)
        for S in range(1 << n):
            if n <= 10:
                T.ok(cmul(S, J, n) == (J if S.bit_count() & 1 else 0), f"n={n}: S J = |S| J")
        for k in range(1, n):
            if 2 * k + 1 > n:
                continue
            near = comp_open_slow(n, k)
            A = poly_A(k)
            bad = 0
            for D in range(1 << n):
                want = J if (D.bit_count() + rhs_shift) & 1 else 0
                if is_ods(near, D) != (cmul(D, A, n) == want):
                    bad += 1
            T.ok(bad == 0, f"n={n} k={k}: formula (1) for all {1 << n} sets ({bad} disagree)")


# ================================================================ section 2

def check_section2(T: Tally) -> None:
    # the two criteria used for elements of R, on all polynomials of degree < 2n for small n
    for n in range(2, 8):
        s = v2(n)
        m = n >> s
        J = poly_J(n)
        for f in range(1, 1 << (2 * n)):
            mm = {dl: mult(f, cyclo(dl)) for dl in divisors(m)}
            T.ok((red(f, n) == 0) == all(x >= 2 ** s for x in mm.values()), f"n={n} f={f}: zero criterion")
            is_j = all(mm[dl] >= 2 ** s for dl in mm if dl > 1) and mm[1] == 2 ** s - 1
            T.ok((red(f, n) == J) == is_j, f"n={n} f={f}: J criterion")
    for n in range(4, LA_N + 1):
        s = v2(n)
        m = n >> s
        J = poly_J(n)
        xn1 = (1 << n) | 1
        T.ok(xn1 == pmul_pow((1 << m) | 1, 2 ** s), f"n={n}: x^n+1 = (x^m+1)^(2^s)")
        T.ok(pgcd((1 << m) | 1, m_derivative((1 << m) | 1)) == 1, f"n={n}: x^m+1 has different roots")
        for dl in divisors(m):
            T.ok(mult(J, cyclo(dl)) == (2 ** s - 1 if dl == 1 else 2 ** s), f"n={n}: o_z(J), order {dl}")
        for k in range(1, (n - 2) // 2 + 1):
            K, L, e, d, s, t = params(n, k)
            tag = f"n={n} k={k}"
            T.ok(d % 2 == 1 and gcd(d, e) == 1 and t >= 1 and v2(e) == min(s, t), f"{tag}: d odd, gcd(d,e)=1, t>=1, v2(e)")
            A = poly_A(k)
            B = exact_div(pmul(1 | 1 << d, 1 | 1 << e), 3)
            T.ok(mult(A, 3) == 2 ** t, f"{tag}: o_1(A) = 2^t")
            for dl in divisors(m):
                p = cyclo(dl)
                # multiplicities in 1 + x^K and 1 + x^L
                T.ok(mult(1 | 1 << K, p) == (2 ** t if e % dl == 0 else 0), f"{tag}: mult in 1+x^K, order {dl}")
                T.ok(mult(1 | 1 << L, p) == (1 if d % dl == 0 else 0), f"{tag}: mult in 1+x^L, order {dl}")
                T.ok(not (dl > 1 and e % dl == 0 and d % dl == 0), f"{tag}: only 1 is a root of both")
                if dl == 1 or e % dl == 0:
                    wantA, wantB = 2 ** t, 2 ** min(s, t)
                elif d % dl == 0:
                    wantA, wantB = 1, 1
                else:
                    wantA, wantB = 0, 0
                oa, ob = mult(A, p), mult(B, p)
                T.ok(oa == wantA, f"{tag}: o_z(A), order {dl}: {oa} != {wantA}")
                T.ok(ob == wantB, f"{tag}: o_z(B), order {dl}: {ob} != {wantB}")
                T.ok(min(oa, 2 ** s) == min(ob, 2 ** s) and ob <= 2 ** s, f"{tag}: min(o_z(A),2^s) = min(o_z(B),2^s), o_z(B) <= 2^s")
            T.ok(pdivmod(xn1, B)[1] == 0, f"{tag}: B divides x^n+1")
            T.ok(B.bit_length() - 1 == d + e - 1, f"{tag}: deg B = d+e-1")
            T.ok(pgcd(A, xn1) == B, f"{tag}: gcd(A, x^n+1) = B")
            # (2): the kernel of A in R, by linear algebra from the definition of the product in R
            rowsA = [0] * n
            rowsB = [0] * n
            for j in range(n):
                colA, colB = cmul(1 << j, A, n), cmul(1 << j, B, n)
                for v in range(n):
                    if colA >> v & 1:
                        rowsA[v] |= 1 << j
                    if colB >> v & 1:
                        rowsB[v] |= 1 << j
            _, kerA = gf2_solve(rowsA, [0] * n, n)
            _, kerB = gf2_solve(rowsB, [0] * n, n)
            gens_d, gens_e = periodic_classes(n, d), periodic_classes(n, e)
            T.ok(len(kerA) == d + e - 1, f"{tag}: dim ker A = {len(kerA)} != d+e-1")
            T.ok(rank(kerA + kerB) == len(kerA) == len(kerB), f"{tag}: SA=0 iff SB=0")
            T.ok(all(cmul(g, A, n) == 0 for g in gens_d + gens_e), f"{tag}: periodic sets are solutions")
            T.ok(all(cmul(g, 1 | 1 << d, n) == 0 for g in gens_d), f"{tag}: d-periodic means S(1+x^d)=0")
            T.ok(rank(gens_d + gens_e) == d + e - 1 == rank(gens_d + gens_e + kerA), f"{tag}: (2) span of periodic sets = kernel")
            T.ok(rank(gens_d) == d and rank(gens_e) == e, f"{tag}: dimensions d and e")
            if n <= 14:
                sol = {S for S in range(1 << n) if cmul(S, A, n) == 0}
                fam = {P ^ Q for P in span_iter(0, gens_d) for Q in span_iter(0, gens_e)}
                T.ok(sol == fam, f"{tag}: (2) by listing all S")
                both = [S for S in range(1 << n) if is_periodic(S, d, n) and is_periodic(S, e, n)]
                T.ok(both == [0, (1 << n) - 1], f"{tag}: both periods means empty or everything")
                T.ok({S for S in range(1 << n) if is_periodic(S, d, n)} == set(span_iter(0, gens_d)), f"{tag}: d-periodic sets")


def pmul_pow(a: int, j: int) -> int:
    r = 1
    for _ in range(j):
        r = pmul(r, a)
    return r


def m_derivative(f: int) -> int:
    """Formal derivative over F_2."""
    r, i = 0, 1
    while f >> i:
        if i % 2 == 1 and f >> i & 1:
            r |= 1 << (i - 1)
        i += 1
    return r


# ================================================================ section 3, Theorem A

BRUTE: dict[tuple[int, int], list[int]] = {}


def brute(n: int, k: int) -> list[int]:
    if (n, k) not in BRUTE:
        BRUTE[(n, k)] = all_ods(comp_open_slow(n, k) if n <= 14 else comp_open(n, k))
    return BRUTE[(n, k)]


def family(n: int, k: int, d0=D0_proof) -> set[int]:
    """The sets of Theorem A, built from its words."""
    K, L, e, d, s, t = params(n, k)
    gens_d, gens_e = periodic_classes(n, d), periodic_classes(n, e)
    if s <= t:
        return {P ^ Q for P in span_iter(0, gens_d) for Q in span_iter(0, gens_e) if (P ^ Q).bit_count() & 1}
    base = d0(n, e)
    return {base ^ P ^ Q for P in span_iter(0, gens_d) for Q in span_iter(0, gens_e)}


def check_theorem_A_brute(T: Tally, least=least_proof, d0=D0_proof, top: int = BRUTE_N) -> None:
    for n in range(4, top + 1):
        for k in range(1, (n - 2) // 2 + 1):
            K, L, e, d, s, t = params(n, k)
            tag = f"n={n} k={k}"
            sets = brute(n, k)
            T.ok(len(sets) >= 1, f"{tag}: an odd dominating set exists")
            T.ok(set(sets) == family(n, k, d0), f"{tag}: all odd dominating sets = the family of Theorem A")
            g = min(D.bit_count() for D in sets)
            T.ok(g == least(n, k), f"{tag}: least size {g}, formula {least(n, k)}")
            if s <= t:
                T.ok(all(D.bit_count() & 1 for D in sets), f"{tag}: (i) all sizes odd")
            else:
                T.ok(all(D.bit_count() == n // 2 for D in sets), f"{tag}: (ii) all sizes n/2")


def check_theorem_A_details(T: Tally, d0=D0_proof) -> None:
    for n in range(4, LA_N + 1):
        J = poly_J(n)
        for k in range(1, (n - 2) // 2 + 1):
            K, L, e, d, s, t = params(n, k)
            tag = f"n={n} k={k}"
            A = poly_A(k)
            B = exact_div(pmul(1 | 1 << d, 1 | 1 << e), 3)
            near = comp_open(n, k)
            gens_d, gens_e = periodic_classes(n, d), periodic_classes(n, e)
            rows = [m | 1 << v for v, m in enumerate(near)]
            x0, ker = gf2_solve(rows, [1] * n, n)
            T.ok(x0 is not None and is_ods(near, x0), f"{tag}: a solution exists")
            if x0 is None:
                continue
            T.ok(all(is_ods(near, x0 ^ b) for b in ker), f"{tag}: solution space")
            span_dim = rank(gens_d + gens_e)
            if s <= t:
                # (i): the sets are the odd-size members of span(periodic sets)
                T.ok(n // (d * e) * d * e == n and (n // (d * e)) % 2 == 1, f"{tag}: n/(de) is odd")
                T.ok(len(ker) == d + e - 2, f"{tag}: (i) dimension {len(ker)} != d+e-2")
                T.ok(rank(gens_d + gens_e + ker + [x0]) == span_dim, f"{tag}: (i) solutions lie in the span")
                T.ok(all(b.bit_count() % 2 == 0 for b in ker) and x0.bit_count() % 2 == 1, f"{tag}: (i) odd sizes")
                # sizes: |P + Q| = w n/(de)
                if d + e <= 12:
                    okw = True
                    for pa in range(1 << d):
                        P = sum(gens_d[i] for i in range(d) if pa >> i & 1)
                        for qb in range(1 << e):
                            Q = sum(gens_e[i] for i in range(e) if qb >> i & 1)
                            a, b = pa.bit_count(), qb.bit_count()
                            w = a * (e - b) + b * (d - a)
                            okw &= (P ^ Q).bit_count() == w * (n // (d * e))
                            okw &= ((P ^ Q).bit_count() % 2 == 1) == ((a * e + b * d) % 2 == 1)
                    T.ok(okw, f"{tag}: |P+Q| = w n/(de), and odd iff ae+bd odd")
                    wmin = min(a * (e - b) + b * (d - a) for a in range(d + 1) for b in range(e + 1) if (a * e + b * d) % 2)
                    T.ok(wmin == (d if n % 2 == 0 else min(d, e)), f"{tag}: least w")
            else:
                T.ok(n % (2 * e) == 0 and v2(e) == t, f"{tag}: 2e divides n")
                D0 = d0(n, e)
                T.ok(cmul(D0, 1 | 1 << e, n) == J, f"{tag}: D_0 (1+x^e) = J")
                T.ok(cmul(D0, B, n) == J, f"{tag}: D_0 B = J")
                T.ok(cmul(D0, A, n) == J, f"{tag}: D_0 A = J")
                T.ok(cmul(J, exact_div(1 | 1 << d, 3), n) == J, f"{tag}: J (1+x^d)/(1+x) = J")
                T.ok(is_ods(near, D0), f"{tag}: D_0 is odd dominating")
                T.ok(len(ker) == d + e - 1, f"{tag}: (ii) dimension {len(ker)} != d+e-1")
                T.ok(rank(gens_d + gens_e + ker) == span_dim == d + e - 1, f"{tag}: (ii) kernel = span")
                T.ok(rank(gens_d + gens_e + [x0 ^ D0]) == span_dim, f"{tag}: (ii) solutions = D_0 + span")
                C, r = pdivmod(1 | 1 << (d * e), B)
                T.ok(r == 0 and C.bit_count() % 2 == 1, f"{tag}: 1+x^(de) = C B with C(1) = 1")
                T.ok(mult(1 | 1 << (d * e), 3) == 2 ** t == mult(B, 3), f"{tag}: multiplicity of 1 in 1+x^(de) and B")
                T.ok(2 ** s - 1 - 2 ** t >= 1, f"{tag}: 2^s-1-2^t >= 1")
            if len(ker) <= ENUM_DIM:
                sizes = set()
                okj = True
                for D in span_iter(x0, ker):
                    sizes.add(D.bit_count())
                    if s > t:
                        okj &= cmul(D, 1 | 1 << (d * e), n) == J and mult(D, 3) == 2 ** s - 1 - 2 ** t
                T.ok(min(sizes) == least_proof(n, k), f"{tag}: least size {min(sizes)} (linear algebra), formula {least_proof(n, k)}")
                if s > t:
                    T.ok(sizes == {n // 2}, f"{tag}: (ii) all sizes n/2")
                    T.ok(okj, f"{tag}: (ii) D(1+x^(de)) = J and o_1(D) = 2^s-1-2^t")
                else:
                    T.ok(all(x % 2 for x in sizes), f"{tag}: (i) sizes odd")
            elif n == 2 * k + 2:
                # too many sets to list, but G(2k+2, k) is a perfect matching: v is joined to v + n/2 only
                T.ok(all(m == 1 << ((v + n // 2) % n) for v, m in enumerate(near)), f"{tag}: perfect matching")
                # so D is odd dominating iff it has exactly one of v, v + n/2 for each v: every such set has n/2 elements
                T.ok(len(ker) == n // 2 and all(b & rot(b, n // 2, n) == b and b.bit_count() % 2 == 0 for b in ker) and x0 & rot(x0, n // 2, n) == 0,
                     f"{tag}: matching: solutions pick one end of each edge")
                T.ok(least_proof(n, k) == n // 2 == x0.bit_count(), f"{tag}: matching: least size n/2")
            else:
                SKIPPED.append((n, k, len(ker)))


SKIPPED: list[tuple[int, int, int]] = []


def check_corollary(T: Tally) -> None:
    """[CKG], Conjecture 1, for odd n, all k >= 1 (also n <= 2k + 1, where the graph has no edges)."""
    for n in range(3, 20, 2):
        for k in range(1, n + 2):
            if n >= 2 * k + 2:
                g = min(D.bit_count() for D in brute(n, k))
            else:
                near = comp_open_slow(n, k)
                T.ok(all(m == 0 for m in near), f"n={n} k={k}: no edges")
                g = least_ods_brute(near) if n <= 15 else n
                T.ok(g == n, f"n={n} k={k}: g = n without edges")
            bound_num = max(n // (k + 1), -(-n // gcd(n, k * (k + 1))))
            T.ok(n % gcd(n, k * (k + 1)) == 0 and g >= bound_num, f"n={n} k={k}: g={g} >= {bound_num}")
    for n in range(21, LA_N + 1, 2):
        for k in range(1, (n - 2) // 2 + 1):
            near = comp_open(n, k)
            x0, ker = gf2_solve([m | 1 << v for v, m in enumerate(near)], [1] * n, n)
            if x0 is None or len(ker) > ENUM_DIM:
                continue
            g = min(D.bit_count() for D in span_iter(x0, ker))
            T.ok(g >= max(n // (k + 1), n // gcd(n, k * (k + 1))), f"n={n} k={k}: Conjecture 1")
    for n in range(2, 15):  # n <= 2k + 1, any parity: no edges, g = n
        for k in range(1, n + 2):
            if n <= 2 * k + 1:
                near = comp_open_slow(n, k)
                T.ok(all(m == 0 for m in near) and all_ods(near) == [(1 << n) - 1], f"n={n} k={k}: no edges, only all vertices")
    # the remark after Theorem A
    T.ok(is_ods(comp_open_slow(12, 3), 1 | 1 << 4 | 1 << 8), "{0,4,8} is odd dominating in G(12,3)")
    T.ok((1 | 1 << 4 | 1 << 8).bit_count() % 2 == 1, "{0,4,8} has odd size")


def check_known_values(T: Tally) -> None:
    """Theorem A against values printed in the sources (read in the PDFs): [CK] Theorems 3, 4; [CKG] Fact 11, Theorem 12."""
    for n in range(4, 200):
        if n >= 4:
            T.ok(least_proof(n, 1) == (n // 2 if n % 2 == 0 else n), f"[CK] Thm 3, n={n}")
        if n >= 6:
            want = n if n % 6 in (1, 5) else n // 2 if n % 2 == 0 else n // 3
            T.ok(least_proof(n, 2) == want, f"[CK] Thm 4, n={n}")
        if n >= 8 and n % 24 != 0:  # Fact 11 does not list n = 0 mod 24
            r = n % 24
            want = n // 3 if r in (3, 9, 15, 21) else n if n % 2 else n // 4 if r in (4, 12, 20) else n // 2
            T.ok(least_proof(n, 3) == want, f"[CKG] Fact 11, n={n}")
    for mexp in range(2, 9):
        n = 2 ** mexp
        for k in range(1, (n - 2) // 2 + 1):
            T.ok(least_proof(n, k) == n // 2, f"[CKG] Thm 12, n={n} k={k}")


# ================================================================ section 4, Theorem C

def named_set(n: int, k: int) -> int | None:
    """The set the proof of Theorem C names for (n, k); None in case (b3)."""
    K, L, e, d, s, t = params(n, k)
    if n % 2:
        return (1 << n) - 1
    if s <= t:
        return sum(1 << v for v in range(n) if v % e != 0)
    N, c = n // (2 * e), (n - 2 * K) // (2 * e)
    if c >= 2 or N == 2:
        return D0_proof(n, e)
    if e >= 4:
        C = {0, e + 1, *range(2, e)}
        return sum(1 << v for v in range(n) if v % (2 * e) in C)
    return None


def exists_connected(n: int, k: int, near: list[int]) -> bool | None:
    """Truth, without the theorem: list all odd dominating sets if they are few, else try the named set."""
    if n <= BRUTE_N:
        return any(connected(near, D) for D in brute(n, k))
    x0, ker = gf2_solve([m | 1 << v for v, m in enumerate(near)], [1] * n, n)
    assert x0 is not None
    if len(ker) <= 12:
        return any(connected(near, D) for D in span_iter(x0, ker))
    D = named_set(n, k)
    if D is not None and is_ods(near, D) and connected(near, D):
        return True
    return None


def check_theorem_C(T: Tally, exception=exception_proof, top: int = C_NAMED_N, quiet_steps: bool = False) -> None:
    undetermined = 0
    for n in range(5, top + 1):
        for k in range(1, (n - 3) // 2 + 1):
            near = comp_open(n, k)
            truth = exists_connected(n, k, near)
            if truth is None:
                undetermined += 1
                continue
            T.ok(truth == (not exception(n, k)), f"n={n} k={k}: connected odd dominating set exists: {truth}, theorem: {not exception(n, k)}")
    T.ok(undetermined == 0, f"{undetermined} pairs undetermined")
    if quiet_steps:
        return
    # the exceptional pairs for larger n: all odd dominating sets are listed (there are 4 or 16)
    for n in range(16, C_EXC_N + 1, 8):
        for k in (n // 2 - 2, n // 2 - 3):
            near = comp_open(n, k)
            x0, ker = gf2_solve([m | 1 << v for v, m in enumerate(near)], [1] * n, n)
            T.ok(x0 is not None and len(ker) <= 4, f"n={n} k={k}: few sets")
            truth = any(connected(near, D) for D in span_iter(x0, ker))
            T.ok(truth == (not exception(n, k)), f"n={n} k={k}: exceptional pair, connected set exists: {truth}")


def check_theorem_C_steps(T: Tally, patterns=PATTERNS_PROOF) -> None:
    for n in range(5, C_NAMED_N + 1):
        for k in range(1, (n - 3) // 2 + 1):
            K, L, e, d, s, t = params(n, k)
            tag = f"n={n} k={k}"
            near = comp_open(n, k)
            adj = lambda a, b: bool(near[a % n] >> (b % n) & 1)  # noqa: E731
            diffs = {j for j in range(1, n) if near[0] >> j & 1}
            T.ok(diffs == set(range(k + 1, n - k)), f"{tag}: differences of edges")
            D = named_set(n, k)
            if n % 2:
                T.ok(all(m.bit_count() % 2 == 0 for m in near), f"{tag}: degrees even")
                T.ok(is_ods(near, D) and connected(near, D), f"{tag}: n odd, all vertices")
                T.ok({k + 1, k + 2} <= diffs, f"{tag}: differences k+1, k+2")
                continue
            T.ok(n >= 2 * k + 4 and {k + 1, k + 2, k + 3} <= diffs, f"{tag}: differences k+1..k+3")
            if s <= t:  # (a)
                T.ok(is_periodic(D, e, n) and D.bit_count() == (n // e) * (e - 1) and D.bit_count() % 2 == 1, f"{tag}: (a) D e-periodic of odd size")
                T.ok(is_ods(near, D) and connected(near, D), f"{tag}: (a) D odd dominating and connected")
                inD = lambda v: bool(D >> (v % n) & 1)  # noqa: E731
                if e > 2:
                    for v in range(n):
                        if inD(v) and inD(v + 1):
                            both = [x for x in (v + k + 2, v - k - 1) if adj(x, v) and adj(x, v + 1)]
                            T.ok(len(both) == 2 and any(inD(x) for x in both), f"{tag}: (a) common neighbour of {v}, {v + 1}")
                        if v % e == 0:
                            T.ok(inD(v - 1) and inD(v + 1), f"{tag}: (a) v-1, v+1 in D")
                            T.ok(all(inD(x) and adj(x, v - 1) and adj(x, v + 1) for x in (v + k + 2, v - k - 2)), f"{tag}: (a) step over {v}")
                else:
                    T.ok(D == sum(1 << v for v in range(1, n, 2)), f"{tag}: (a) e=2, odd residues")
                    rng = [j for j in range(k + 3, n - k) if j % 2 == 0]
                    T.ok(len(rng) >= 1, f"{tag}: (a) e=2, an even j in k+3..n-k-1")
                    for j in range(0, n, 2):
                        both = all(adj(v + j, v) and adj(v + j, v + 2) for v in range(1, n, 2))
                        T.ok(both == (k + 3 <= j <= n - k - 1), f"{tag}: (a) e=2, j={j}")
                    T.ok(not (n == 2 * k + 4 and k % 2 == 0), f"{tag}: (a) n = 2k+4 with k even does not occur")
                continue
            # (b)
            N, m, c = n // (2 * e), (K // e - 1) // 2, (n - 2 * K) // (2 * e)
            T.ok(v2(e) == t and n % (2 * e) == 0 and (K // e) % 2 == 1 and K == e + 2 * e * m, f"{tag}: (b) K = e + 2em")
            T.ok((n - 2 * K) % (2 * e) == 0 and c >= 1 and N == 2 * m + 1 + c, f"{tag}: (b) N = 2m+1+c")
            T.ok(set(range(K + 1, n - K)) <= diffs, f"{tag}: (b) differences K+1..n-K-1")
            D0 = D0_proof(n, e)
            block = lambda i: [2 * e * (i % N) + a for a in range(e)]  # noqa: E731
            T.ok(sum(1 << v for i in range(N) for v in block(i)) == D0, f"{tag}: (b1) blocks")
            okb = all(adj(x, y) for i in range(N) for j in range(1, c + 1) for x in block(i) for y in block(i + m + j))
            T.ok(okb, f"{tag}: (b1) T_i joined to T_(i+m+1..i+m+c)")
            if c >= 2 or N == 2:
                T.ok(is_ods(near, D0) and connected(near, D0), f"{tag}: (b1) D_0 connected")
                continue
            T.ok(c == 1 and N >= 4 and n == 2 * K + 2 * e and N == 2 * m + 2, f"{tag}: left over: c=1, N>=4")
            if e >= 4:  # (b2)
                C = [0, e + 1, *range(2, e)]
                T.ok(sorted(x % e for x in C) == list(range(e)), f"{tag}: (b2) C has one of each pair")
                T.ok(is_periodic(D ^ D0, e, n), f"{tag}: (b2) D + D_0 is e-periodic")
                T.ok(is_ods(near, D) and connected(near, D), f"{tag}: (b2) D odd dominating and connected")
                okj = True
                for c1 in C:
                    for c2 in C:
                        diff = c2 - c1
                        okj &= diff not in (e, -e)
                        u = 0 if diff > e else 1 if abs(diff) < e else 2
                        r = diff - e + 2 * e * u
                        okj &= 1 <= r <= 2 * e - 1 and (c1 + K + r - c2) % (2 * e) == 0
                        okj &= [rr for rr in range(1, 2 * e) if (c1 + K + rr - c2) % (2 * e) == 0] == [r]
                        okj &= all(adj(c1 + 2 * e * i, c2 + 2 * e * (i + m + u)) for i in range(N))
                T.ok(okj and 2 * (m + 1) == N, f"{tag}: (b2) (c,i) joined to (c',i+m+u)")
                continue
            # (b3)
            T.ok(e == 2 and K == n // 2 - 2 and n % 8 == 0 and n >= 16 and k in (K, K - 1) and t == 1, f"{tag}: (b3) shape")
    # converse of (b3), and the eight patterns
    for n in range(16, C_EXC_N + 1, 8):
        for k in (n // 2 - 2, n // 2 - 3):
            K, L, e, d, s, t = params(n, k)
            tag = f"n={n} k={k}"
            T.ok(t == 1 and s > t and e == 2 and n == 2 * K + 2 * e and n // (2 * e) >= 4, f"{tag}: (b3) converse")
            near = comp_open(n, k)
            diffs = {j for j in range(1, n) if near[0] >> j & 1}
            x0, ker = gf2_solve([m | 1 << v for v, m in enumerate(near)], [1] * n, n)
            sets = list(span_iter(x0, ker))
            h = n // 2
            reach = 1 if k == K else 2
            T.ok(diffs == set(range(h - reach, h + reach + 1)), f"{tag}: differences n/2-{reach}..n/2+{reach}")
            T.ok(d == (1 if k == K or n % 3 else 3), f"{tag}: d = {d}")
            rots = {rot(D0_proof(n, e), j, n) for j in range(4)}
            for D in sets:
                T.ok(rot(D, h, n) == D, f"{tag}: D contains v + n/2 with v")
                # D modulo n/2, joined at distance <= reach
                q = D & ((1 << h) - 1)
                qnear = [sum(1 << w for w in range(h) if w != v and cdist(v, w, h) <= reach) for v in range(h)]
                comps = components(near, D)
                T.ok(comps == components(qnear, q), f"{tag}: components of D and of D mod n/2")
                gaps = circular_gaps(q, h)
                T.ok(gaps >= 1 and comps == gaps, f"{tag}: components = gaps of at least two zeros")
                if d == 1:
                    T.ok(D in rots and comps == n // 8, f"{tag}: rotation of 1100, n/8 components")
                else:
                    T.ok(is_periodic(D, 12, n), f"{tag}: 12-periodic")
                    T.ok(comps == (n // 8 if D in rots else n // 24), f"{tag}: components {comps}")
                    T.ok(comps >= n // 24, f"{tag}: at least n/24 components")
            if d == 1:
                T.ok(len(sets) == 4 and set(sets) == rots, f"{tag}: the four rotations")
            else:
                T.ok(len(sets) == 16, f"{tag}: 16 sets")
                T.ok(n % 24 == 0 and h % 12 == 0, f"{tag}: 24 divides n")
                qs = [0, sum(1 << v for v in range(0, n, 2)), sum(1 << v for v in range(1, n, 2)), (1 << n) - 1]
                T.ok({rot(D0_proof(n, e), j, n) for j in range(4)} == {D0_proof(n, e) ^ q for q in qs}, f"{tag}: Q gives rotations of D_0")
                from_patterns = {pattern_mask(p, n) ^ q for p in patterns for q in qs}
                T.ok(from_patterns == set(sets), f"{tag}: the eight patterns with Q give all odd dominating sets")
    # the eight patterns themselves, from their description
    d0 = "110011001100"
    T.ok(d0 == "".join("1" if v % 4 < 2 else "0" for v in range(12)), "D_0 pattern")
    described = []
    xor = lambda a, b: "".join("1" if x != y else "0" for x, y in zip(a, b))  # noqa: E731
    co = lambda a: xor(a, "1" * 12)  # noqa: E731
    described += [d0, co(d0)]
    for shift in range(3):
        P = "".join("1" if v % 3 == shift else "0" for v in range(12))
        described += [xor(d0, P), co(xor(d0, P))]
    T.ok(described == list(patterns), f"the eight patterns as described: {described}")
    for i, p in enumerate(patterns):
        T.ok(circular_gaps(int(p[::-1], 2), 12) == (3 if i < 2 else 1), f"pattern {p}: gaps of at least two zeros")
    T.ok(len({frozenset(v % 3 for v in range(12) if (int(p[::-1], 2) ^ int(d0[::-1], 2)) >> v & 1) for p in patterns}) == 8, "eight different 3-periodic P")


def circular_gaps(q: int, h: int) -> int:
    """Number of maximal circular runs of at least two zeros in a 0-1 word of length h (q != 0)."""
    if q == 0:
        return 0
    start = next(v for v in range(h) if q >> v & 1)
    gaps, run = 0, 0
    for i in range(1, h + 1):
        v = (start + i) % h
        if q >> v & 1:
            if run >= 2:
                gaps += 1
            run = 0
        else:
            run += 1
    return gaps


# ================================================================ section 5, Theorem B

def adj_rows(near: list[int]) -> list[int]:
    return list(near)


def nullity(rows: list[int], n: int) -> int:
    return len(gf2_solve(rows, [0] * len(rows), n)[1])


def kernel_set(rows: list[int], n: int) -> set[int]:
    return set(span_iter(0, gf2_solve(rows, [0] * len(rows), n)[1]))


def lemma1_hyp(near: list[int]) -> bool:
    h = len(near)
    full = (1 << h) - 1
    return (
        h % 2 == 1
        and all(m.bit_count() % 2 == 0 for m in near)
        and nullity([m | 1 << v for v, m in enumerate(near)], h) == 0
        and kernel_set(near, h) == {0, full}
    )


def even_graphs(h: int):
    """All graphs on h labelled vertices with all degrees even."""
    pairs = [(a, b) for a in range(h - 1) for b in range(a + 1, h - 1)]
    for code in range(1 << len(pairs)):
        near = [0] * h
        for i, (a, b) in enumerate(pairs):
            if code >> i & 1:
                near[a] |= 1 << b
                near[b] |= 1 << a
        for a in range(h - 1):
            if near[a].bit_count() % 2:
                near[a] |= 1 << (h - 1)
                near[h - 1] |= 1 << a
        yield near


def add_twin(near: list[int], u: int) -> list[int]:
    """A new vertex w joined to u and to all neighbours of u."""
    h = len(near)
    out = list(near) + [near[u] | 1 << u]
    for v in range(h):
        if out[h] >> v & 1:
            out[v] |= 1 << h
    return out


def comb(near: list[int], x: int, y: int, c: int, r: int) -> list[int]:
    """Replace the edge xy by a path x, s_1..s_r, y; add l_i joined to s_i; join all s_i and l_i to c."""
    h = len(near)
    assert near[x] >> y & 1 and c not in (x, y) and r % 2 == 0
    if r == 0:
        return list(near)
    edges = [(a, b) for a in range(h) for b in range(a + 1, h) if near[a] >> b & 1 and {a, b} != {x, y}]
    s = [h + 2 * i for i in range(r)]
    leaf = [h + 2 * i + 1 for i in range(r)]
    path = [x, *s, y]
    edges += list(zip(path, path[1:]))
    for si, li in zip(s, leaf):
        edges += [(si, li), (si, c), (li, c)]
    return graph_from_edges(h + 2 * r, edges)


def h_star(near: list[int], x: int, y: int, c: int) -> list[int]:
    """Delete xy and change whether c is joined to x, and to y."""
    out = list(near)
    for a, b in ((x, y), (c, x), (c, y)):
        out[a] ^= 1 << b
        out[b] ^= 1 << a
    return out


def cycle(m: int) -> list[int]:
    return graph_from_edges(m, [(i, (i + 1) % m) for i in range(m)])


def F(r: int) -> list[int]:
    return comb(cycle(5), 2, 3, 0, r)


def Gr(r: int) -> list[int]:
    return comb(cycle(7), 5, 6, 3, r)


def check_lemma_1_2(T: Tally) -> None:
    for h in (3, 5, 7):
        count = 0
        for idx, near in enumerate(even_graphs(h)):
            if not lemma1_hyp(near):
                continue
            count += 1
            full = (1 << h) - 1
            co = complement_graph(near)
            T.ok(all_ods(near) == [full] and all_ods(co) == [full], f"Lemma 1, order {h}, graph {idx}")
            if h == 7 and count % 9:
                continue
            for u in range(h):
                ys = [y for y in range(1 << h) if not y >> u & 1 and matvec(near, y) == full ^ (1 << u)]
                T.ok(len(ys) == 1, f"Lemma 2, order {h}, graph {idx}, u={u}: y exists and is unique")
                G = add_twin(near, u)
                T.ok((G[u] | 1 << u) == (G[h] | 1 << h), f"Lemma 2: equal closed neighbourhoods")
                full2 = (1 << (h + 1)) - 1
                T.ok(sorted(all_ods(G)) == sorted([full2 ^ (1 << u), full2 ^ (1 << h)]), f"Lemma 2, order {h}, graph {idx}, u={u}: sets of G")
                T.ok(nullity(G, h + 1) == 0, f"Lemma 2: A(G) nonsingular")
                sets = all_ods(complement_graph(G))
                T.ok(len(sets) == 1 and sets[0].bit_count() == ys[0].bit_count() + 2, f"Lemma 2, order {h}, graph {idx}, u={u}: g(co-G) = |y|+2")
                T.ok(len(sets) == 1 and sets[0] == ys[0] | 1 << u | 1 << h, f"Lemma 2: D = y with u and w")
        T.ok(count >= (0 if h == 3 else 1), f"order {h}: {count} graphs meet the conditions of Lemma 1")
        print(f"    Lemma 1: order {h}: {count} labelled graphs meet its conditions")


def check_lemma_3(T: Tally) -> None:
    rng = random.Random(20261227)
    trials = 0
    while trials < 3000:
        h = rng.randrange(3, 9)
        if trials % 2:
            near = graph_from_edges(h, [(a, b) for a in range(h) for b in range(a + 1, h) if rng.getrandbits(1)])
        else:
            near = next(g for i, g in enumerate(even_graphs_random(h, rng)))
        edges = [(a, b) for a in range(h) for b in range(a + 1, h) if near[a] >> b & 1]
        if not edges:
            continue
        x, y = edges[rng.randrange(len(edges))]
        if rng.getrandbits(1):
            x, y = y, x
        c = rng.choice([v for v in range(h) if v not in (x, y)])
        r = rng.choice([0, 2, 2, 4, 6])
        trials += 1
        big = comb(near, x, y, c, r)
        n2 = len(big)
        tag = f"Lemma 3, trial {trials} (order {h}, r={r})"
        T.ok(n2 == h + 2 * r, f"{tag}: order")
        if all(m.bit_count() % 2 == 0 for m in near):
            T.ok(all(m.bit_count() % 2 == 0 for m in big), f"{tag}: degrees stay even")
        if r:
            T.ok(all(big[h + 2 * i].bit_count() == 4 and big[h + 2 * i + 1].bit_count() == 2 for i in range(r)), f"{tag}: degrees 4 and 2")
            T.ok(big[c].bit_count() == near[c].bit_count() + 2 * r and big[x].bit_count() == near[x].bit_count() and big[y].bit_count() == near[y].bit_count(), f"{tag}: degrees of c, x, y")
        n_small = nullity([m | 1 << v for v, m in enumerate(near)], h)
        n_big = nullity([m | 1 << v for v, m in enumerate(big)], n2)
        T.ok((n_small == 0) == (n_big == 0), f"{tag}: A+I nonsingular together")
        T.ok(n_small == n_big, f"{tag}: kernels of A+I have the same dimension")
        if r >= 2:
            ker_big = kernel_set(big, n2)
            restricted = {z & ((1 << h) - 1) for z in ker_big}
            T.ok(restricted == kernel_set(h_star(near, x, y, c), h), f"{tag}: kernel of A(comb) restricted = kernel of A(H*)")
            T.ok(len(restricted) == len(ker_big), f"{tag}: restriction one-to-one")
        else:
            T.ok(big == near, f"{tag}: r = 0 gives H")


def even_graphs_random(h: int, rng: random.Random):
    near = [0] * h
    for a in range(h - 1):
        for b in range(a + 1, h - 1):
            if rng.getrandbits(1):
                near[a] |= 1 << b
                near[b] |= 1 << a
    for a in range(h - 1):
        if near[a].bit_count() % 2:
            near[a] |= 1 << (h - 1)
            near[h - 1] |= 1 << a
    yield near


def edge_set(near: list[int]) -> set[tuple[int, int]]:
    return {(a, b) for a in range(len(near)) for b in range(a + 1, len(near)) if near[a] >> b & 1}


def check_theorem_B(T: Tally, left_out_F=(0, 1, 4), left_out_G=(0, 3, 4), top_r: int = 40) -> None:
    # the base cycles
    for m in range(3, 40):
        near = cycle(m)
        nonsing = nullity([x | 1 << v for v, x in enumerate(near)], m) == 0
        T.ok(nonsing == (m % 3 != 0), f"A(C_{m}) + I nonsingular iff 3 does not divide m")
        if m % 2:
            T.ok(kernel_set(near, m) == {0, (1 << m) - 1}, f"kernel of A(C_{m}) for odd m")
    # H* for C_5 and C_7
    s5 = h_star(cycle(5), 2, 3, 0)
    T.ok(edge_set(s5) == {(0, 1), (1, 2), (3, 4), (0, 4), (0, 2), (0, 3)}, "H* for C_5")
    T.ok(kernel_set(s5, 5) == {0, 31}, "kernel of A(H*) for C_5")
    s7 = h_star(cycle(7), 5, 6, 3)
    T.ok(edge_set(s7) == {(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 6), (3, 5), (3, 6)}, "H* for C_7")
    T.ok(kernel_set(s7, 7) == {0, 127}, "kernel of A(H*) for C_7")
    orders = set()
    for r in range(0, top_r + 1, 2):
        for name, near, left in (("F", F(r), left_out_F), ("G", Gr(r), left_out_G)):
            h = len(near)
            orders.add(h)
            full = (1 << h) - 1
            tag = f"{name}_{r} (order {h})"
            T.ok(h == (5 if name == "F" else 7) + 2 * r, f"{tag}: order")
            T.ok(lemma1_hyp(near), f"{tag}: conditions of Lemma 1")
            co = complement_graph(near)
            # unique odd dominating set, all vertices, in the graph and in its complement
            for label, g in (("graph", near), ("complement", co)):
                rows = [m | 1 << v for v, m in enumerate(g)]
                x0, ker = gf2_solve(rows, [1] * h, h)
                T.ok(x0 == full and ker == [] and is_ods(g, full), f"{tag}: {label}: only all vertices (linear algebra)")
                if h <= 17:
                    T.ok(all_ods(g) == [full], f"{tag}: {label}: only all vertices (all sets listed)")
            # the vector y
            y = full
            for v in left:
                y ^= 1 << v
            T.ok(matvec(near, y) == full ^ 1 and not y & 1 and y.bit_count() == h - 3, f"{tag}: A y = 1 + e_0, y_0 = 0, |y| = h-3")
            # the graph with a twin of 0
            G = add_twin(near, 0)
            n = h + 1
            fulln = (1 << n) - 1
            x0, ker = gf2_solve([m | 1 << v for v, m in enumerate(G)], [1] * n, n)
            setsG = sorted(span_iter(x0, ker))
            T.ok(setsG == sorted([fulln ^ 1, fulln ^ (1 << h)]), f"{tag}+twin: sets of G")
            coG = complement_graph(G)
            x1, ker1 = gf2_solve([m | 1 << v for v, m in enumerate(coG)], [1] * n, n)
            T.ok(ker1 == [] and x1 is not None and is_ods(coG, x1) and x1.bit_count() == h - 1, f"{tag}+twin: complement has one set, of size h-1")
            T.ok(x1 == (y | 1 | 1 << h), f"{tag}+twin: that set is y with 0 and w")
            T.ok(min(D.bit_count() for D in setsG) + x1.bit_count() == 2 * n - 3, f"{tag}+twin: sum 2n-3")
            if n <= 18:
                T.ok(least_ods_brute(G) == h and least_ods_brute(coG) == h - 1, f"{tag}+twin: least sizes with all sets listed")
    T.ok(set(range(5, 5 + 2 * top_r + 1, 2)) <= orders, "all odd orders from 5 on occur")


def max_sums(T: Tally) -> dict[int, int]:
    """Largest g(G) + g(co-G) over all graphs with n vertices, n <= 6, all sets listed."""
    out = {}
    for n in range(1, 7):
        pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
        subsets = sorted(range(1, 1 << n), key=lambda D: D.bit_count())
        best = 0

        def g(near: list[int]) -> int:
            closed = [m | 1 << v for v, m in enumerate(near)]
            for D in subsets:
                if all((c & D).bit_count() & 1 for c in closed):
                    return D.bit_count()
            raise AssertionError("no odd dominating set")

        for code in range(1 << max(len(pairs) - 1, 0)):  # a graph or its complement has the first pair as a non-edge
            near = [0] * n
            for i, (a, b) in enumerate(pairs[1:]):
                if code >> i & 1:
                    near[a] |= 1 << b
                    near[b] |= 1 << a
            best = max(best, g(near) + g(complement_graph(near)))
        out[n] = best
    T.ok(out[5] == 10, f"largest sum for n=5 is {out[5]}, Theorem B says 2n = 10 is reached")
    T.ok(out[6] == 9, f"largest sum for n=6 is {out[6]}, Theorem B with [CK] says 2n-3 = 9")
    T.ok(all(out[n] <= 2 * n for n in out), "sum at most 2n")
    return out


# ================================================================ section 6, Theorem D

def step(state: int, k: int) -> int:
    """Window q(j..j+2k) -> q(j+1..j+2k+1), with q(j+2k+1) = q(j) + q(j+k) + q(j+k+1)."""
    new = (state ^ state >> k ^ state >> (k + 1)) & 1
    return state >> 1 | new << (2 * k)


def orbit_length(state: int, k: int) -> int:
    cur, length = step(state, k), 1
    while cur != state:
        cur, length = step(cur, k), length + 1
    return length


def check_theorem_D(T: Tally, period=period_proof, top_all: int = 9, top_impulse: int = 60) -> None:
    for k in range(1, top_impulse + 1):
        K, L = (k, k + 1) if k % 2 == 0 else (k + 1, k)
        t = v2(K)
        f = 1 | 1 << k | 1 << (k + 1) | 1 << (2 * k + 1)
        tag = f"k={k}"
        T.ok(f == pmul(1 | 1 << k, 1 | 1 << (k + 1)) == pmul(1 | 1 << K, 1 | 1 << L), f"{tag}: f = (1+x^k)(1+x^(k+1))")
        T.ok(mult(f, 3) == 2 ** t + 1, f"{tag}: multiplicity of 1 in f")
        Kodd = K >> t
        if k <= 30:
            for dl in sorted(set(divisors(Kodd)) | set(divisors(L))):
                if dl == 1:
                    continue
                want = 2 ** t if Kodd % dl == 0 else 1
                T.ok(mult(f, cyclo(dl)) == want and not (Kodd % dl == 0 and L % dl == 0), f"{tag}: multiplicity of roots of order {dl} in f")
                T.ok(mult(1 | 1 << (2 * K * L), cyclo(dl)) == 2 ** (t + 1), f"{tag}: multiplicity 2^(t+1) in 1+x^(2KL)")
        P = period(k)
        T.ok(pdivmod(1 | 1 << P, f)[1] == 0, f"{tag}: f divides 1 + x^{P}")
        if k <= 30:
            least_N = next(N for N in range(1, 2 * k * (k + 1) + 1) if pdivmod(1 | 1 << N, f)[1] == 0)
            T.ok(least_N == P, f"{tag}: least N with f | 1+x^N is {least_N}, stated {P}")
        # the sequence that starts with 1 and 2k zeros
        length = orbit_length(1, k)
        T.ok(length == P, f"{tag}: least period of the sequence 1,0,...,0 is {length}, stated {P}")
        if k <= 30:
            # not said in the proof, used for 'least period = least N with f | 1 + x^N': the shifts of this sequence span all solutions
            states, cur = [], 1
            for _ in range(length):
                states.append(cur)
                cur = step(cur, k)
            T.ok(rank(states) == 2 * k + 1, f"{tag}: the shifts of 1,0,...,0 span all {2 * k + 1}-windows")
        if k <= 12:
            # is it an odd dominating set of G(n, k) with n = 2k(k+1)?  (needed for 'largest period of such a set')
            n = 2 * k * (k + 1)
            seq, state = [], 1
            for _ in range(n):
                seq.append(state & 1)
                state = step(state, k)
            D = sum(1 << j for j, bit in enumerate(seq) if bit)
            near = comp_open(n, k)
            T.ok(state == 1 and is_ods(near, D), f"{tag}: the sequence 1,0,...,0 is an odd dominating set of G({n},{k})")
            T.ok(min(p for p in range(1, n + 1) if rot(D, p, n) == D) == n, f"{tag}: that set has least period n = 2k(k+1)")
    for k in range(1, top_all + 1):
        P = period(k)
        unseen = bytearray([1]) * (1 << (2 * k + 1))
        top, okdiv = 0, True
        for start in range(1 << (2 * k + 1)):
            if not unseen[start]:
                continue
            cur, length = start, 0
            while True:
                unseen[cur] = 0
                cur, length = step(cur, k), length + 1
                if cur == start:
                    break
            top = max(top, length)
            okdiv &= P % length == 0
        T.ok(okdiv, f"k={k}: every period divides {P} (all {1 << (2 * k + 1)} starts)")
        T.ok(top == P, f"k={k}: largest period {top}, stated {P}")
    # odd dominating sets are such sequences ([CK], formula (b)), and their periods
    for (n, k), sets in sorted(BRUTE.items()):
        okb = True
        for D in sets:
            q = lambda j: D >> (j % n) & 1  # noqa: E731
            okb &= all((q(j) + q(j + k) + q(j + k + 1) + q(j + 2 * k + 1)) % 2 == 0 for j in range(n))
            p = min(p for p in range(1, n + 1) if rot(D, p, n) == D)
            okb &= period_proof(k) % p == 0
        T.ok(okb, f"n={n} k={k}: all odd dominating sets satisfy the recurrence and have a period dividing 2k(k+1)")


# ================================================================ result.json, as data

def check_record(T: Tally, path: Path) -> None:
    if not path.exists():
        print(f"    {path} not found: record not compared")
        return
    record = json.loads(path.read_text())
    for e in record["powers"]:
        n, k = e["n"], e["k"]
        near = comp_open_slow(n, k)
        sets = all_ods(near)
        T.ok(min(D.bit_count() for D in sets) == e["least"], f"record: G({n},{k}) least")
        T.ok(any(connected(near, D) for D in sets) == e["connected"], f"record: G({n},{k}) connected")
        g = min(D.bit_count() for D in sets)
        some_least_connected = any(connected(near, D) for D in sets if D.bit_count() == g)
        if some_least_connected != e["connected"]:
            NOTES.append(f"G({n},{k}): some odd dominating set is connected: {e['connected']}; some LEAST one is connected: {some_least_connected}")
        T.ok(e["least"] == least_proof(n, k), f"record: G({n},{k}) least = Theorem A")
        if n >= 2 * k + 3:
            T.ok(e["connected"] == (not exception_proof(n, k)), f"record: G({n},{k}) connected = Theorem C")
    want = [(n, k) for n in range(4, 17) for k in range(1, (n - 2) // 2 + 1)]
    T.ok([(e["n"], e["k"]) for e in record["powers"]] == want, "record: powers has every (n, k) with 2k+2 <= n <= 16")
    for e in record["pairs"]:
        n = e["n"]
        near = graph_from_edges(n, e["edges"])
        T.ok(least_ods_brute(near) == e["least"], f"record: pair of order {n}, graph")
        T.ok(least_ods_brute(complement_graph(near)) == e["least_complement"], f"record: pair of order {n}, complement")
        T.ok(e["least"] + e["least_complement"] == (2 * n if n % 2 else 2 * n - 3), f"record: pair of order {n}, sum")
        # is it the graph of section 5, as numbered there?
        if n % 2:
            mine = F((n - 5) // 2) if n % 4 == 1 else Gr((n - 7) // 2)
        else:
            h = n - 1
            mine = add_twin(F((h - 5) // 2) if h % 4 == 1 else Gr((h - 7) // 2), 0)
        T.ok(edge_set(mine) == {tuple(x) for x in e["edges"]}, f"record: pair of order {n} is the graph of section 5")
    T.ok([e["n"] for e in record["pairs"]] == list(range(5, 14)), "record: pairs has orders 5..13")
    for k, p in enumerate(record["periods"], 1):
        top = max(orbit_length(s, k) for s in range(1 << (2 * k + 1)))
        T.ok(top == p, f"record: period for k={k}")
    T.ok(len(record["periods"]) == 5, "record: periods for k = 1..5")


NOTES: list[str] = []


# ================================================================ run

def main() -> int:
    t0 = time.perf_counter()
    tallies: list[Tally] = []

    def run(name: str, fn, *args, **kwargs) -> Tally:
        T = Tally(name)
        t1 = time.perf_counter()
        fn(T, *args, **kwargs)
        tallies.append(T)
        print(f"{name}: {T.checks} checks, {T.fails} failures, {int(time.perf_counter() - t1)} s")
        return T

    run("section 1, formula (1)", check_section1)
    run("section 2, multiplicities and (2)", check_section2)
    run(f"Theorem A, all sets listed, n <= {BRUTE_N}", check_theorem_A_brute)
    run(f"Theorem A, steps and linear algebra, n <= {LA_N}", check_theorem_A_details)
    print(f"    least size not computed (solution space too large to list) for {len(SKIPPED)} pairs (n, k, dim): {SKIPPED[:8]}{' ...' if len(SKIPPED) > 8 else ''}")
    run("Corollary (Conjecture 1) and remark", check_corollary)
    run("Theorem A against values printed in the sources", check_known_values)
    run(f"Theorem C, statement, n <= {C_NAMED_N} (exceptional pairs to {C_EXC_N})", check_theorem_C)
    run(f"Theorem C, steps of the proof, n <= {C_NAMED_N}", check_theorem_C_steps)
    run("Lemmas 1 and 2, all even graphs of order 3, 5, 7", check_lemma_1_2)
    run("Lemma 3, 3000 random graphs", check_lemma_3)
    run("Theorem B, the graphs F_r, G_r and their twins", check_theorem_B)
    Tm = Tally("largest sums, all graphs, n <= 6")
    sums = max_sums(Tm)
    tallies.append(Tm)
    print(f"{Tm.name}: {Tm.checks} checks, {Tm.fails} failures; largest sums by order: {sums}")
    for n in (2, 4):
        if sums[n] > 2 * n - 3:
            NOTES.append(f"largest g(G) + g(co-G) over all graphs of order {n} is {sums[n]} > 2n - 3 = {2 * n - 3}: the bound of [CK], Theorem 11 (2), as printed 'for n even', fails for n = {n} (Theorem B is stated for n >= 6 only)")
    run("Theorem D", check_theorem_D)
    run("result.json as data", check_record, Path("problems/odd_domination_cycle_powers/result.json"))

    # deliberately wrong variants: each must be noticed
    print("wrong variants (each must give failures):")
    variants = [
        ("formula (1) with |D| in place of |D|+1", lambda T: check_section1(T, rhs_shift=0)),
        ("Theorem A: n/min(d,e) for odd n", lambda T: check_theorem_A_brute(T, least=least_wrong_min, top=16)),
        ("Theorem A: v2(n) < v2(K) in place of <=", lambda T: check_theorem_A_brute(T, least=least_wrong_strict, top=16)),
        ("Theorem A (ii): D_0 = {v mod 2e <= e}", lambda T: check_theorem_A_brute(T, d0=D0_wrong, top=16)),
        ("Theorem C: (24, 9) not taken out", lambda T: check_theorem_C(T, exception=exception_wrong_no24, top=26, quiet_steps=True)),
        ("Theorem C: n >= 8 in place of n >= 16", lambda T: check_theorem_C(T, exception=exception_wrong_8, top=12, quiet_steps=True)),
        ("Theorem C: one bit changed in the third pattern", lambda T: check_theorem_C_steps_patterns_only(T, PATTERNS_WRONG)),
        ("Theorem B: y leaves out {0,1,2} in F_r", lambda T: check_theorem_B(T, left_out_F=(0, 1, 2), top_r=4)),
        ("Theorem D: period k(k+1)", lambda T: check_theorem_D(T, period=period_wrong, top_all=4, top_impulse=6)),
    ]
    Tv = Tally("wrong variants noticed")
    for name, fn in variants:
        W = Tally(name, quiet=True)
        fn(W)
        Tv.ok(W.fails > 0, f"variant not noticed: {name}")
        print(f"    {'noticed' if W.fails else 'NOT NOTICED'}: {name} ({W.fails} of {W.checks} checks fail)")
    tallies.append(Tv)

    for note in NOTES:
        print(f"NOTE: {note}")
    checks = sum(T.checks for T in tallies)
    fails = sum(T.fails for T in tallies)
    print(f"TOTAL: {checks} checks, {fails} failures, {int(time.perf_counter() - t0)} s")
    return 1 if fails else 0


def check_theorem_C_steps_patterns_only(T: Tally, patterns) -> None:
    """The part of check_theorem_C_steps that uses the eight patterns, for n = 24 and 48."""
    for n in (24, 48):
        k = n // 2 - 3
        near = comp_open(n, k)
        x0, ker = gf2_solve([m | 1 << v for v, m in enumerate(near)], [1] * n, n)
        qs = [0, sum(1 << v for v in range(0, n, 2)), sum(1 << v for v in range(1, n, 2)), (1 << n) - 1]
        T.ok({pattern_mask(p, n) ^ q for p in patterns for q in qs} == set(span_iter(x0, ker)), f"n={n}: patterns")
    for i, p in enumerate(patterns):
        T.ok(circular_gaps(int(p[::-1], 2), 12) == (3 if i < 2 else 1), f"pattern {p}: gaps")


if __name__ == "__main__":
    raise SystemExit(main())
