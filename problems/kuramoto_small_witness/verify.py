"""Exactly re-check a Kuramoto witness given as a twisted state on a clique blow-up of a circulant.

Run from the repo root:
    python3 problems/kuramoto_small_witness/verify.py            # the recorded result
    python3 problems/kuramoto_small_witness/verify.py PATH       # another input, e.g. a control

Spec (JSON, integers only): n, m, q, S (connection set, a subset of Z_n), threshold {num, den}.
Graph G: vertices (j, i), j in Z_n, i in Z_m; (j,i) ~ (j',i') iff (j = j' and i != i') or
(j' - j) mod n in S. Phases theta_(j,i) = 2 pi q j / n.

Checks (exact integer/Fraction arithmetic only):
  1. S = -S mod n, 0 not in S, so G is a simple undirected graph; rebuilt explicitly.
  2. mu = delta/(N-1) > num/den, with delta counted from the rebuilt adjacency.
  3. Equilibrium: at every vertex the neighbours, grouped by offset t = j' - j, satisfy
     count(t) = count(-t), and sin(2 pi q t/n) = -sin(2 pi q (-t)/n); so the torque is exactly 0.
  4. Not synchronized: q j / n is not an integer for j = 1.
  5. Strict stability: G is the Cayley graph of Z_n x Z_m with connection set Conn, and the
     Hessian is H = sum_{g in Conn} c_g (I - P_g), c_g = cos(2 pi q t_g / n). Characters
     (p, r) diagonalize it with eigenvalue lambda(p,r) = sum_g c_g (1 - cos 2pi(p t/n + r u/m)).
     Every lambda(p,r), (p,r) != (0,0), gets a rigorous positive lower bound from fixed-point
     cosine enclosures with explicit error bounds. The trivial character gives the rotation
     kernel span(1). Hence H >= 0 with kernel exactly span(1).

Second spec kind (Cayley graph on a finite abelian group, few phase classes), integers only:
  group [n_1..n_r] (A = Z_n1 x ... x Z_nr), chi [a_1..a_r], conn (list of elements of A),
  threshold {num, den}. G = Cay(A, conn): x ~ y iff y - x in conn. Phases
  theta_x = 2 pi sum_i a_i x_i / n_i (a homomorphism A -> R/2piZ; its order is the number of
  phase classes). Same checks: conn symmetric without 0, graph rebuilt, mu > r exactly,
  torque 0 by pairing g with -g (sin odd), nontrivial phases, and every nontrivial character
  psi_p(x) = exp(2 pi i sum p_i x_i/n_i) of A gives a Hessian eigenvalue
  sum_{g in conn} cos(theta_g) (1 - cos(2 pi sum p_i g_i/n_i)) certified > 0 by the same
  fixed-point cosine enclosures (table of L-th roots, L = lcm(n_i)).

Third spec kind (nonexistence in a family), integers only: family "homomorphic_cayley", N_min,
N_max, threshold. Claim: no witness Cay(A, C) with phases 2 pi chi(x) (A any finite abelian
group of order N, chi: A -> R/Z a homomorphism of order k >= 2, C = -C, 0 not in C) has
mu > r for N_min <= N <= N_max. Proof checked here: k divides N, and the characters chi^j,
j = 1..k/2, are nontrivial, with Hessian eigenvalue lambda_j = sum_t n_t c_t (1 - c_{jt}),
c_t = cos(2 pi t/k), n_t = |C cap chi^{-1}(t/k)| (so n_t = n_{-t}, n_t <= N/k, n_0 <= N/k - 1,
sum n_t = |C| = delta). For every N and every k | N, a depth-first search over the counts of
the classes with c_t < 0 (classes with c_t >= 0 are set to their maximum, which raises every
lambda_j and delta) shows that every vector with sum >= floor(r (N-1)) + 1 has some
lambda_j <= 0: each branch is closed by an upper bound on lambda_j minus a fractional-knapsack
lower bound on the penalty of the units still needed, all in fixed-point integers with the
cosine enclosures above (exact zeros when 4t = k or jt = 0 mod k). One surviving vector fails.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from math import gcd
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
BITS = 160
ONE = 1 << BITS


def fail(msg: str) -> int:
    print(f"FAIL: {msg}")
    return 1


def pi_fixed() -> tuple[int, int]:
    """Return (P, err) with |pi * 2^BITS - P| <= err, via Machin's formula."""

    def arctan_inv(k: int) -> tuple[int, int]:
        # arctan(1/k) = sum (-1)^j / ((2j+1) k^(2j+1)); each term floored (error < 1 each)
        total, j, err = 0, 0, 0
        power = ONE // k  # floor(2^BITS / k)
        err += 1
        while True:
            term = power // (2 * j + 1)
            if term == 0:
                break
            total += term if j % 2 == 0 else -term
            err += 2  # floor of power and of the division
            power = power // (k * k)
            j += 1
        return total, 4 * (err + 2)  # tail < 1 ulp (alternating series); x4 slack

    a, ea = arctan_inv(5)
    b, eb = arctan_inv(239)
    return 16 * a - 4 * b, 16 * ea + 4 * eb


def cos_table_int(L: int) -> list[tuple[int, int]]:
    """Integers lo <= cos(2 pi k / L) * 2^BITS <= hi, k = 0..L-1."""
    P, ep = pi_fixed()
    out = []
    for k in range(L):
        kk = min(k, L - k)  # cos is even and 2pi-periodic; x = 2 pi kk / L in [0, pi]
        X = (2 * kk * P) // L  # approx x * 2^BITS
        ex = (2 * kk * ep) // L + 2  # |x*2^BITS - X|
        # Taylor series of cos at X / 2^BITS with floored integer ops
        total, term, j, err = ONE, ONE, 0, 0
        while True:
            term = (term * X) // ONE
            term = (term * X) // ONE
            term = term // ((2 * j + 1) * (2 * j + 2))
            err += 3
            if term == 0:
                break
            total += -term if j % 2 == 0 else term
            j += 1
        # Each floored step errs by < 1 ulp; an earlier error is carried into later terms times
        # x^2/((2i+1)(2i+2)) products, all bounded by the largest term magnitude (< 5 for x <= pi).
        # Once the computed term is 0 the true tail is a few ulps. Generous total bound:
        err = 1000 * (j + 2)
        # |d cos/dx| <= 1, so the argument error adds at most ex ulps
        err += ex
        out.append((total - err, total + err))
    return out


def cos_table(L: int) -> list[tuple[Fraction, Fraction]]:
    """Rigorous enclosures [lo, hi] of cos(2 pi k / L), k = 0..L-1."""
    return [(Fraction(lo, ONE), Fraction(hi, ONE)) for lo, hi in cos_table_int(L)]


def _reject_inexact(text: str):
    raise ValueError(f"inexact number {text} in spec")


def load(path: Path) -> dict:
    return json.loads(path.read_text(), parse_float=_reject_inexact)


def check(spec: dict) -> int:
    for key in ("n", "m", "q", "S", "threshold"):
        if key not in spec:
            return fail(f"missing {key}")
    n, m, q = spec["n"], spec["m"], spec["q"]
    if not all(type(v) is int for v in (n, m, q)) or n < 2 or m < 1:
        return fail("n, m, q must be integers with n >= 2, m >= 1")
    S = spec["S"]
    if not all(type(t) is int for t in S):
        return fail("S must hold integers")
    S = [t % n for t in S]
    if len(set(S)) != len(S):
        return fail("S has repeated offsets")
    Sset = set(S)
    if 0 in Sset:
        return fail("0 in S (loop)")
    if any((-t) % n not in Sset for t in Sset):
        return fail("S is not symmetric, G would not be undirected")
    num, den = spec["threshold"]["num"], spec["threshold"]["den"]
    if not (type(num) is int and type(den) is int and den > 0):
        return fail("bad threshold")
    r = Fraction(num, den)

    # 1. rebuild the graph explicitly
    N = n * m
    idx = lambda j, i: j * m + i  # noqa: E731
    adj = [set() for _ in range(N)]
    for j in range(n):
        for i in range(m):
            u = idx(j, i)
            for i2 in range(m):
                if i2 != i:
                    adj[u].add(idx(j, i2))
            for t in Sset:
                for i2 in range(m):
                    adj[u].add(idx((j + t) % n, i2))
    for u in range(N):
        if u in adj[u]:
            return fail("loop")
        for v in adj[u]:
            if u not in adj[v]:
                return fail("asymmetric adjacency")
    # 2. connectivity mu
    delta = min(len(a) for a in adj)
    mu = Fraction(delta, N - 1)
    if not mu > r:
        return fail(f"mu = {delta}/{N - 1} is not > {r}")
    # 3. exact equilibrium: pair offsets t and -t; sin(2 pi q t/n) is odd in t
    for u in range(N):
        j = u // m
        count = [0] * n
        for v in adj[u]:
            count[(v // m - j) % n] += 1
        for t in range(n):
            if (2 * q * t) % n == 0:
                continue  # sin(2 pi q t / n) = sin(k pi) = 0 exactly
            if count[t] != count[(-t) % n]:
                return fail(f"torque at vertex {u} not balanced (offset {t})")
    # 4. not synchronized
    if (q % n) == 0:
        return fail("q = 0 mod n: synchronized state")
    # 5. strict stability via characters of Z_n x Z_m
    L = n * m
    cosv = cos_table(L)
    conn = [(0, u) for u in range(1, m)] + [(t, u) for t in sorted(Sset) for u in range(m)]
    # every vertex has degree len(conn); check the Cayley description matches the rebuilt graph
    if any(len(a) != len(conn) for a in adj):
        return fail("graph is not regular with the stated connection set")
    worst = None
    for p in range(n):
        for rr in range(m):
            if p == 0 and rr == 0:
                continue
            lo = Fraction(0)
            for t, u in conn:
                clo, chi = cosv[(q * t * m) % L]
                ylo, yhi = cosv[(p * t * m + rr * u * n) % L]
                a_lo, a_hi = 1 - yhi, 1 - ylo  # 1 - cos(...) enclosure
                lo += min(clo * a_lo, clo * a_hi, chi * a_lo, chi * a_hi)
            if not lo > 0:
                return fail(f"eigenvalue for character ({p},{rr}) not certified positive (lower bound {lo.numerator * 10**9 // lo.denominator}e-9)")
            if worst is None or lo < worst:
                worst = lo
    print(
        f"OK: N={N}, delta={delta}, mu={delta}/{N - 1} > {r}; exact equilibrium; "
        f"nonsynchronous; min nontrivial Hessian eigenvalue >= {worst.numerator * 10**6 // worst.denominator}e-6"
    )
    return 0


def check_cayley(spec: dict) -> int:
    for key in ("group", "chi", "conn", "threshold"):
        if key not in spec:
            return fail(f"missing {key}")
    ns, chi, conn = spec["group"], spec["chi"], spec["conn"]
    if not ns or not all(type(v) is int and v >= 2 for v in ns):
        return fail("group must be a list of integers >= 2")
    r_ = len(ns)
    if len(chi) != r_ or not all(type(v) is int for v in chi):
        return fail("chi must hold one integer per factor")
    if not all(isinstance(g, list) and len(g) == r_ and all(type(v) is int for v in g) for g in conn):
        return fail("conn must hold integer vectors of the group's rank")
    num, den = spec["threshold"]["num"], spec["threshold"]["den"]
    if not (type(num) is int and type(den) is int and den > 0):
        return fail("bad threshold")
    r = Fraction(num, den)
    L = 1
    for n in ns:
        L = L * n // gcd(L, n)
    w = [L // n for n in ns]
    elts = [()]
    for n in ns:
        elts = [e + (v,) for e in elts for v in range(n)]
    N = len(elts)
    norm = lambda g: tuple(v % n for v, n in zip(g, ns))  # noqa: E731
    add = lambda x, g: tuple((a + b) % n for a, b, n in zip(x, g, ns))  # noqa: E731
    neg = lambda g: tuple((-a) % n for a, n in zip(g, ns))  # noqa: E731
    C = [norm(g) for g in conn]
    Cset = set(C)
    if len(Cset) != len(C):
        return fail("conn has repeated elements")
    zero = tuple(0 for _ in ns)
    if zero in Cset:
        return fail("0 in conn (loop)")
    if any(neg(g) not in Cset for g in Cset):
        return fail("conn is not symmetric, G would not be undirected")
    phase = lambda x: sum(a * v * wi for a, v, wi in zip(chi, x, w)) % L  # noqa: E731  (theta = 2 pi phase / L)
    # 1. rebuild the graph explicitly
    pos = {x: i for i, x in enumerate(elts)}
    adj = [set() for _ in range(N)]
    for x in elts:
        for g in Cset:
            adj[pos[x]].add(pos[add(x, g)])
    for u in range(N):
        if u in adj[u]:
            return fail("loop")
        for v in adj[u]:
            if u not in adj[v]:
                return fail("asymmetric adjacency")
    # 2. mu
    delta = min(len(a) for a in adj)
    mu = Fraction(delta, N - 1)
    if not mu > r:
        return fail(f"mu = {delta}/{N - 1} is not > {r}")
    # 3. exact equilibrium: at each vertex group neighbours by phase difference d (mod L);
    #    sin(2 pi d / L) is odd in d, so equal counts of d and -d give torque exactly 0
    for x in elts:
        cnt: dict[int, int] = {}
        px = phase(x)
        for v in adj[pos[x]]:
            d = (phase(elts[v]) - px) % L
            cnt[d] = cnt.get(d, 0) + 1
        for d, k in cnt.items():
            if (2 * d) % L == 0:
                continue  # sin(0) = sin(pi) = 0
            if cnt.get((-d) % L, 0) != k:
                return fail(f"torque at vertex {x} not balanced (phase offset {d}/{L})")
    # 4. not synchronized
    if all(phase(x) == 0 for x in elts):
        return fail("all phases equal: synchronized state")
    k_classes = len({phase(x) for x in elts})
    # 5. strict stability via characters of A
    cosv = cos_table(L)
    worst = None
    for p in elts:
        if p == zero:
            continue
        lo = Fraction(0)
        for g in C:
            clo, chi_ = cosv[phase(g)]
            ylo, yhi = cosv[sum(a * b * wi for a, b, wi in zip(p, g, w)) % L]
            a_lo, a_hi = 1 - yhi, 1 - ylo
            lo += min(clo * a_lo, clo * a_hi, chi_ * a_lo, chi_ * a_hi)
        if not lo > 0:
            return fail(f"eigenvalue for character {p} not certified positive (lower bound {lo.numerator * 10**9 // lo.denominator}e-9)")
        if worst is None or lo < worst:
            worst = lo
    print(
        f"OK: Cayley graph on Z_{' x Z_'.join(map(str, ns))}, N={N}, {k_classes} phase classes, delta={delta}, "
        f"mu={delta}/{N - 1} > {r}; exact equilibrium; nonsynchronous; "
        f"min nontrivial Hessian eigenvalue >= {worst.numerator * 10**6 // worst.denominator}e-6"
    )
    return 0


def check_none(spec: dict) -> int:
    """No homomorphic Cayley witness of order N_min..N_max with mu > r (see module docstring)."""
    lo_N, hi_N = spec.get("N_min"), spec.get("N_max")
    if not isinstance(spec.get("threshold"), dict) or not {"num", "den"} <= set(spec["threshold"]):
        return fail("missing threshold")
    if spec.get("family") != "homomorphic_cayley":
        return fail("unknown family")
    if not (type(lo_N) is int and type(hi_N) is int and 2 <= lo_N <= hi_N):
        return fail("need integers 2 <= N_min <= N_max")
    num, den = spec["threshold"]["num"], spec["threshold"]["den"]
    if not (type(num) is int and type(den) is int and den > 0):
        return fail("bad threshold")
    r = Fraction(num, den)
    nodes = 0
    for N in range(lo_N, hi_N + 1):
        T = (r * (N - 1)).numerator // (r * (N - 1)).denominator + 1  # least |C| with |C|/(N-1) > r
        for k in range(2, N + 1):
            if N % k:
                continue
            ok, nd = _counts_refuted(N, k, T)
            nodes += nd
            if not ok:
                return fail(f"N={N}, k={k}: a class-count vector survives; cannot certify nonexistence")
    print(
        f"OK: no homomorphic Cayley witness with mu > {r} for {lo_N} <= N <= {hi_N} "
        f"(every abelian group, every chi of order k >= 2; {nodes} count nodes refuted exactly)"
    )
    return 0


def _counts_refuted(N: int, k: int, T: int) -> tuple[bool, int]:
    """True iff every class-count vector with sum >= T has some lambda_j <= 0 (rigorously)."""
    m = N // k
    cs = cos_table_int(k)
    H = k // 2
    mult = [1 if t == 0 or 2 * t == k else 2 for t in range(H + 1)]
    cap = [m - 1 if t == 0 else m for t in range(H + 1)]

    def c_hi(t):  # upper bound of cos(2 pi t/k) * 2^BITS, exact 0 when cos is exactly 0
        return 0 if 4 * t == k else cs[t][1]

    def one_minus(u):  # (lo, hi) of (1 - cos(2 pi u/k)) * 2^BITS, exact 0 when u = 0 mod k
        if u % k == 0:
            return 0, 0
        return max(0, ONE - cs[u % k][1]), ONE - cs[u % k][0]

    fixed = [t for t in range(H + 1) if 4 * t <= k]  # cos >= 0 exactly: raising n_t raises every lambda_j
    free = [t for t in range(H + 1) if 4 * t > k]  # cos < 0 exactly
    Js = range(1, H + 1)
    lam = []  # upper bounds of lambda_j * 2^(2 BITS) with fixed classes at their maximum
    for j in Js:
        tot = 0
        for t in fixed:
            ch = c_hi(t)
            if ch <= 0:
                continue
            tot += mult[t] * cap[t] * ch * one_minus(j * t)[1]
        lam.append(tot)
    pen = []  # pen[a][t]: lower bound of -mult*cos*(1-cos) * 2^(2 BITS) >= 0
    for j in Js:
        row = {}
        for t in free:
            negc_lo = max(0, -cs[t][1])
            row[t] = mult[t] * negc_lo * one_minus(j * t)[0]
        pen.append(row)
    deg0 = sum(mult[t] * cap[t] for t in fixed)
    nodes = 0

    def refuted(i, lam_cur, deg):
        nonlocal nodes
        nodes += 1
        need = T - deg
        if need > sum(mult[t] * cap[t] for t in free[i:]):
            return True
        for a in range(len(lam_cur)):
            # fractional knapsack lower bound on the penalty of `need` more units from free[i:]
            items = sorted(free[i:], key=lambda t: Fraction(pen[a][t], mult[t]))
            p, rest = 0, need
            for t in items:
                if rest <= 0:
                    break
                x = min(rest, mult[t] * cap[t])
                p += (x * pen[a][t]) // mult[t]
                rest -= x
            if lam_cur[a] - p <= 0:
                return True
        if need <= 0 or i == len(free):
            return False  # a surviving count vector: cannot refute
        t = free[i]
        for v in range(cap[t], -1, -1):
            if not refuted(i + 1, [lam_cur[a] - v * pen[a][t] for a in range(len(lam_cur))], deg + mult[t] * v):
                return False
        return True

    return refuted(0, lam, deg0), nodes


def check_any(spec: dict) -> int:
    if not isinstance(spec, dict):
        return fail("spec must be an object")
    if "family" in spec:
        return check_none(spec)
    return check_cayley(spec) if "group" in spec else check(spec)


def claim_line(spec: dict) -> str:
    """The statement a spec that has passed its check establishes."""
    r = Fraction(spec["threshold"]["num"], spec["threshold"]["den"])
    if "family" in spec:
        if spec["N_min"] != 2:  # a range that does not start at 2 bounds no least order
            return f"CLAIM: no homomorphic Cayley witness with mu > {r} for {spec['N_min']} <= N <= {spec['N_max']}"
        return f"CLAIM: N_hom({r}) >= {spec['N_max'] + 1}"
    if "group" in spec:
        order = 1
        for v in spec["group"]:
            order *= v
        degree = len(spec["conn"])
    else:
        order = spec["n"] * spec["m"]
        degree = spec["m"] - 1 + len(spec["S"]) * spec["m"]
    return (f"CLAIM: a Cayley graph on a finite abelian group of order {order} and degree {degree} "
            f"(mu = {Fraction(degree, order - 1)} > {r}) has a strictly stable unsynchronized homomorphic state")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        spec = load(path)
    except (ValueError, OSError) as exc:
        return fail(f"cannot read {path}: {exc}")
    if isinstance(spec, dict) and "witnesses" in spec:
        if not spec["witnesses"]:
            return fail("the record holds no witness")
        rc = 0
        for w in spec["witnesses"] + spec.get("nonexistence", []):
            rc |= check_any(w)
        if rc == 0:
            for w in spec["witnesses"] + spec.get("nonexistence", []):
                print(claim_line(w))
        return rc
    rc = check_any(spec)
    if rc == 0:
        print(claim_line(spec))
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
