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
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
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


def cos_table(L: int) -> list[tuple[Fraction, Fraction]]:
    """Rigorous enclosures [lo, hi] of cos(2 pi k / L), k = 0..L-1."""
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
        out.append((Fraction(total - err, ONE), Fraction(total + err, ONE)))
    return out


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


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        spec = load(path)
    except (ValueError, OSError) as exc:
        return fail(f"cannot read {path}: {exc}")
    if isinstance(spec, dict) and "witnesses" in spec:
        rc = 0
        for w in spec["witnesses"]:
            rc |= check(w)
        return rc
    return check(spec)


if __name__ == "__main__":
    raise SystemExit(main())
