"""Exact checks for the proof of Sun's Conjecture 3.10 for all q > 7 except (q, a0) = (11, 2).

Run from the repo root:
    python3 problems/sun_primitive_root_cycles/verify_proof.py          # proof.json
    python3 problems/sun_primitive_root_cycles/verify_proof.py PATH     # another record
    python3 problems/sun_primitive_root_cycles/verify_proof.py --all-cycles   # also check the
        cycles for the exceptional q above cycles.q_max (outside CI; about 3 minutes)

The proof is in PROOF.md. G(q, a0) has vertex set F_q^*, x ~ y iff x != y and a0 + xy is a
primitive element. The record (proof.json) gives the parameters of the argument; this script
checks, with int and Fraction arithmetic only:

  1. uniform: for every r = omega(q - 1) the inequalities of PROOF.md Part C hold for all
     q >= Q0 (rows r < R with the recorded sieve choice and lower bound n_lo for n = q - 1,
     and the constant chain for r >= R, R = 8);
  2. per_q: for every prime power 8 <= q < Q0 the exact criterion of PROOF.md Part D, run
     here, fails exactly for the recorded list of exceptional q (and works for all others);
  3. zero_shift: the explicit a0 = 0 exponent cycles of PROOF.md Part A, for all
     4 <= n <= N (even n) and 7 <= n <= N (odd n);
  4. cycles: for every exceptional q <= q_max and every a0 in F_q, a Hamilton cycle of
     G(q, a0) found by its own search and checked with direct field arithmetic, except the
     listed (11, 2), for which it checks N(2) = N(9) = {3, 8} (a forced 4-cycle) and runs an
     exhaustive search;
  5. evidence_only: the exceptional q above q_max are listed as resting on computation
     outside this script (not checked here).

It does not import verify.py, search.py or any other code in this folder.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import combinations
from math import gcd, isqrt
from pathlib import Path

RECORDED = Path(__file__).with_name("proof.json")
FIRST_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]


def factor(m: int) -> list[int]:
    out, d = [], 2
    while d * d <= m:
        if m % d == 0:
            out.append(d)
            while m % d == 0:
                m //= d
        d += 1
    if m > 1:
        out.append(m)
    return out


def prime_power(q: int) -> tuple[int, int] | None:
    if q < 2:
        return None
    ps = factor(q)
    if len(ps) != 1:
        return None
    k, t = 0, q
    while t > 1:
        t //= ps[0]
        k += 1
    return ps[0], k


def theta(primes) -> Fraction:
    t = Fraction(1)
    for p in primes:
        t *= Fraction(p - 1, p)
    return t


def ceil_sqrt(m: int) -> int:
    s = isqrt(m)
    return s if s * s == m else s + 1


# ---------------------------------------------------------------------------------------
# 1. Uniform argument for q >= Q0 (PROOF.md Part C)


def check_uniform(rec: dict) -> list[str]:
    q0, rows, big = rec["Q0"], rec["rows"], rec["r_large_from"]
    if not (type(q0) is int and q0 >= 9 and type(big) is int):
        return ["uniform: Q0 and r_large_from must be integers, Q0 >= 9"]
    if big != 8:
        return ["uniform: the constant chain is written for r >= 8 (r_large_from = 8)"]
    errors = []
    keys = sorted(int(r) for r in rows)
    if keys != list(range(1, big)):
        return [f"uniform: need one row for each r in 1..{big - 1}, got {keys}"]
    for r in range(1, big):
        row = rows[str(r)]
        s, n_lo = row["S_size"], row["n_lo"]
        if not (type(s) is int and type(n_lo) is int and (s == 0 or s == r - 2)):
            errors.append(f"uniform r={r}: S_size must be 0 (E = P) or r - 2 (|E| = 2)")
            continue
        primorial = 1
        for p in FIRST_PRIMES[:r]:
            primorial *= p
        # every q >= Q0 with omega(q - 1) = r has n = q - 1 >= max(Q0 - 1, primorial)
        if not n_lo <= max(q0 - 1, primorial):
            errors.append(f"uniform r={r}: n_lo = {n_lo} is not a valid lower bound for n")
            continue
        th_lo = theta(FIRST_PRIMES[:r])  # phi(n)/n >= th_lo
        if s == 0:  # E = P, S = {}: delta = theta(P), K = 2^r - 1
            delta_lo, k_hi = th_lo, Fraction(2**r - 1)
        else:  # E = two smallest primes of P, S = the other r - 2 (s = r - 2)
            d_lo = 1 - sum(Fraction(1, p) for p in FIRST_PRIMES[2:r])
            if d_lo <= 0:
                errors.append(f"uniform r={r}: Delta lower bound not positive")
                continue
            delta_lo = Fraction(1, 3) * d_lo  # theta(E) >= (1/2)(2/3)
            k_hi = 4 * (Fraction(s - 1, d_lo) + 2) - 1
        sq_hi = ceil_sqrt(n_lo + 1)  # sqrt(q)/n <= sq_hi/n_lo for n >= n_lo
        u0 = Fraction(k_hi * sq_hi + 1, n_lo)  # L/n
        c0 = Fraction(1, delta_lo * n_lo)  # 1/(delta n)
        if not c0 <= Fraction(1, 2):
            errors.append(f"uniform r={r}: c0 > 1/2")
            continue
        alpha0 = Fraction(u0 + c0, 1 + u0 - c0)  # alpha/n <= alpha0 by (C7)
        th1 = th_lo - Fraction(1, n_lo)  # (phi - 1)/n >= th1
        m = min((th1 - alpha0) * (1 - th1), Fraction(1 - alpha0, 2) ** 2)
        ok = th1 > alpha0 and (1 - c0) ** 2 > u0**2 and m * ((1 - c0) ** 2 - u0**2) > u0**2 * alpha0
        if not ok:
            errors.append(f"uniform r={r}: inequality of PROOF.md C1 fails")
    errors += check_large_r(q0)
    return errors


def check_large_r(q0: int) -> list[str]:
    """r >= 8: the constant chain of PROOF.md C3 (E = P, S = {})."""
    p8 = 1
    for p in FIRST_PRIMES[:8]:
        p8 *= p
    if p8 < q0 - 1:
        return ["uniform r>=8: Q0 - 1 exceeds the 8th primorial; chain not written for that"]
    g = [Fraction((p - 1) ** 2, 4 * p) for p in FIRST_PRIMES]
    # g increasing in p, g(p) > 1 from p = 7 on; so theta^2 n / 4^r >= prod_{p <= 19} g(p)
    if not all(g[i] < g[i + 1] for i in range(len(g) - 1)) or not g[8] > 1:
        return ["uniform r>=8: g(p) = (p-1)^2/(4p) not increasing or g(23) <= 1"]
    c = Fraction(1)
    for x in g[:8]:
        c *= x
    c3 = Fraction(43, 10)
    if not c > c3:
        return ["uniform r>=8: prod_{p<=19} (p-1)^2/(4p) <= 43/10"]
    qn = Fraction(p8 + 1, p8)  # q/n <= qn
    uth2 = Fraction(10, 43) * qn  # (L/phi)^2 <= 4^r q / (theta^2 n^2) < uth2
    ub = Fraction(isqrt(uth2.numerator * 10**12 // uth2.denominator) + 1, 10**6)
    u2 = Fraction(4**8, p8) * qn  # (L/n)^2 <= u2, as 4^r p8 <= 4^8 n
    tn = c3 * 4**8  # phi >= theta^2 n > tn, 1/theta < phi/tn, 1/phi < 1/tn
    cc = Fraction(1, tn)
    kap = Fraction(ub + cc, 1 - cc)  # alpha <= kap phi, k < kap phi
    low = (1 - kap - cc) * Fraction(1 - kap, 2)  # ab >= low phi n
    ok = ub**2 >= uth2 and kap + cc < 1 and low * ((1 - cc) ** 2 - u2) > u2 * kap
    return [] if ok else ["uniform r>=8: constant chain of PROOF.md C3 fails"]


# ---------------------------------------------------------------------------------------
# 2. Per-q criterion for 8 <= q < Q0 (PROOF.md Part D)


def criterion_holds(q: int, eps: int = 1) -> bool:
    """True if (C6)-(C10) have no solution, so G(q, a0) is Hamiltonian for every a0 != 0
    (eps = 1; eps = 0 is the version for non-primitive a0 only)."""
    n = q - 1
    primes = factor(n)
    phi = n
    for p in primes:
        phi = phi // p * (p - 1)
    deg = phi - 1 - eps
    sq = Fraction(isqrt(256 * q - 1) + 1, 16)  # >= sqrt(q)
    alpha_max = n
    best_r = None
    for size in range(len(primes) + 1):
        for s_set in combinations(primes, size):
            e_set = [p for p in primes if p not in s_set]
            big_delta = 1 - sum(Fraction(1, p) for p in s_set)
            if big_delta <= 0:
                continue
            delta = theta(e_set) * big_delta
            if s_set:
                k = 2 ** len(e_set) * (Fraction(len(s_set) - 1, big_delta) + 2) - 1
            else:
                k = Fraction(2 ** len(e_set) - 1)
            lam = k * sq + 1
            if delta * n <= 2:
                continue
            a_bound = Fraction(n * (1 + delta * lam), delta * n - eps + delta * lam)  # (C7)
            alpha_max = min(alpha_max, a_bound.numerator // a_bound.denominator)
            ratio = Fraction(delta * n - eps, delta * lam) ** 2  # (C8)
            if best_r is None or ratio > best_r:
                best_r = ratio
    uppers = []
    for size in range(len(primes) + 1):
        for e_set in combinations(primes, size):
            th = theta(e_set)
            le = (2 ** len(e_set) - 1) * sq + 1
            uppers.append((th, le))
            lb = Fraction(deg * n, th * (n + le))  # (C9): n - alpha >= lb
            alpha_max = min(alpha_max, n - (-((-lb.numerator) // lb.denominator)))
    kmax = alpha_max - 1
    lo, hi = max(1, deg + 1 - kmax), n // 2
    for a in range(lo, hi + 1):
        b = n - a - kmax
        if best_r is not None and b > 0 and best_r * a * b > (a + kmax) * (b + kmax):
            continue  # (C8) at k = kmax, hence at every k <= kmax
        m = a + kmax
        killed = False
        for th, le in uppers:  # (C10) with a + k <= m, b <= n - deg - 1, b + k = n - a
            gap = deg * n - th * m * n
            if gap > 0 and gap * gap * a > th * th * le * le * (n - deg - 1) * m * (n - a):
                killed = True
                break
        if not killed:
            return False
    return True


def check_per_q(rec: dict, q0: int) -> list[str]:
    lo, hi, listed = rec["lo"], rec["hi"], rec["exceptional"]
    if (lo, hi) != (8, q0 - 1):
        return [f"per_q: range must be [8, Q0 - 1] = [8, {q0 - 1}], got [{lo}, {hi}]"]
    if not all(type(x) is int for x in listed) or listed != sorted(set(listed)):
        return ["per_q: exceptional must be a sorted list of distinct integers"]
    found = [q for q in range(lo, hi + 1) if prime_power(q) and not criterion_holds(q)]
    if found != listed:
        miss, extra = sorted(set(found) - set(listed)), sorted(set(listed) - set(found))
        return [f"per_q: recomputed exceptional set differs: missing {miss}, extra {extra}"]
    return []


# ---------------------------------------------------------------------------------------
# 3. a0 = 0 (PROOF.md Part A): exponents x_0..x_{n-1} of a generator, adjacent sums units


def zero_shift_sequence(n: int) -> list[int]:
    if n % 2 == 0:
        return [(-k) % n if k % 2 == 0 else k for k in range(n)]
    y = [(1 + k // 2) % n if k % 2 == 0 else (-(k // 2)) % n for k in range(n)]
    return y[:4] + y[4:][::-1]


def check_zero_shift(n_hi: int) -> list[str]:
    if type(n_hi) is not int or n_hi < 8:
        return ["zero_shift: n_hi must be an integer >= 8"]
    for n in range(4, n_hi + 1):
        if n % 2 == 1 and n < 7:
            continue
        x = zero_shift_sequence(n)
        if sorted(x) != list(range(n)) or any(gcd(x[i] + x[(i + 1) % n], n) != 1 for i in range(n)):
            return [f"zero_shift: construction fails at n = {n}"]
    return []


# ---------------------------------------------------------------------------------------
# 4. Explicit cycles for exceptional q <= q_max


class GF:
    """F_q, q = p^k, elements coded 0..q-1 by base-p digits of a polynomial mod f, where f is
    the first monic degree-k polynomial (constant term first, digits in order) for which X has
    multiplicative order exactly q - 1; that makes F_p[X]/(f) a field (q - 1 units)."""

    def __init__(self, q: int) -> None:
        p, k = prime_power(q)
        self.q, self.p, self.k = q, p, k
        if k > 1:
            for low in range(1, q):
                self.f = [(low // p**i) % p for i in range(k)]
                if self._x_order() == q - 1:
                    break
            else:
                raise AssertionError("no primitive polynomial")
        n, rs = q - 1, factor(q - 1)
        self.prim = [False] * q
        for z in range(1, q):
            self.prim[z] = all(self.power(z, n // r) != 1 for r in rs)
        assert sum(self.prim) == sum(1 for j in range(n) if gcd(j, n) == 1)

    def _digits(self, a: int) -> list[int]:
        return [(a // self.p**i) % self.p for i in range(self.k)]

    def _code(self, ds: list[int]) -> int:
        return sum(d * self.p**i for i, d in enumerate(ds))

    def _x_order(self) -> int:
        x, order = 1, 0
        while True:
            x = self.mul(x, self.p)  # the code of X is p
            order += 1
            if x == 1 or order > self.q:
                return order

    def add(self, a: int, b: int) -> int:
        if self.k == 1:
            return (a + b) % self.q
        return self._code([(s + t) % self.p for s, t in zip(self._digits(a), self._digits(b))])

    def mul(self, a: int, b: int) -> int:
        if self.k == 1:
            return a * b % self.q
        p, k = self.p, self.k
        prod = [0] * (2 * k - 1)
        for i, s in enumerate(self._digits(a)):
            for j, t in enumerate(self._digits(b)):
                prod[i + j] = (prod[i + j] + s * t) % p
        for i in range(2 * k - 2, k - 1, -1):  # X^k = -f_low(X)
            c = prod[i]
            if c:
                prod[i] = 0
                for j in range(k):
                    prod[i - k + j] = (prod[i - k + j] - c * self.f[j]) % p
        return self._code(prod[:k])

    def power(self, a: int, e: int) -> int:
        r = 1
        while e:
            if e & 1:
                r = self.mul(r, a)
            a = self.mul(a, a)
            e >>= 1
        return r


class Rng:
    def __init__(self, seed: int) -> None:
        self.s = seed % (2**61 - 1) or 1

    def below(self, m: int) -> int:
        self.s = self.s * 48271 % (2**61 - 1)
        return self.s % m


def lowest_bit(m: int) -> int:
    return (m & -m).bit_length() - 1


def pick_bit(m: int, n: int, rng: Rng) -> int:
    shift = rng.below(n)
    hi = m >> shift
    return shift + lowest_bit(hi) if hi else lowest_bit(m)


def sum_graph_cycle(n: int, good: bytearray, seed: int, budget: int) -> list[int] | None:
    """Hamilton cycle by rotation-extension in the graph on Z/n with i ~ j iff i != j and
    good[(i + j) % n]. Returns the vertex order or None."""
    full = (1 << n) - 1
    base = 0
    for t in range(n):
        if good[t]:
            base |= 1 << t
    nbr = []
    for i in range(n):  # bit j set iff (i + j) % n in good, i.e. base rotated right by i
        m = ((base >> i) | (base << (n - i))) & full
        nbr.append(m & ~(1 << i))
    rng = Rng(seed)
    start = rng.below(n)
    path, pos, inside = [start], [-1] * n, 1 << start
    pos[start] = 0
    for _ in range(budget):
        end = path[-1]
        fresh = nbr[end] & ~inside & full
        if fresh:
            v = pick_bit(fresh, n, rng)
            pos[v] = len(path)
            path.append(v)
            inside |= 1 << v
            continue
        if len(path) == n and nbr[end] >> path[0] & 1:
            return path
        if len(path) < 3:
            return None
        piv = nbr[end] & inside & ~(1 << path[-2])
        if not piv or rng.below(10) == 0:
            path.reverse()
            for i, v in enumerate(path):
                pos[v] = i
            continue
        i = pos[pick_bit(piv, n, rng)]
        path[i + 1:] = path[i + 1:][::-1]
        for j in range(i + 1, len(path)):
            pos[path[j]] = j
    return None


def find_and_check_cycle(fld: GF, expo: list[int], a0: int) -> bool:
    q, n = fld.q, fld.q - 1
    good = bytearray(n)  # exponent t is good iff a0 + g^t is primitive
    for t in range(n):
        good[t] = fld.prim[fld.add(a0, expo[t])]
    for attempt in range(12):
        order = sum_graph_cycle(n, good, seed=q * 7919 + a0 * 104729 + attempt, budget=60 * n + 400)
        if order is not None:
            break
    else:
        return False
    cyc = [expo[i] for i in order]  # back to field elements; check with direct arithmetic
    if sorted(cyc) != list(range(1, q)):
        return False
    return all(fld.prim[fld.add(a0, fld.mul(cyc[i], cyc[(i + 1) % n]))] for i in range(n))


def no_cycle_11_2() -> list[str]:
    fld = GF(11)
    verts = list(range(1, 11))
    nb = {x: {y for y in verts if y != x and fld.prim[fld.add(2, fld.mul(x, y))]} for x in verts}
    if not nb[2] == nb[9] == {3, 8}:
        return ["cycles: N(2) = N(9) = {3, 8} fails in G(11, 2)"]
    path = [1]  # exhaustive search confirms no Hamilton cycle

    def extend(used: set) -> bool:
        if len(path) == 10:
            return path[0] in nb[path[-1]]
        for y in sorted(nb[path[-1]] - used):
            path.append(y)
            if extend(used | {y}):
                return True
            path.pop()
        return False

    return ["cycles: G(11, 2) has a Hamilton cycle"] if extend({1}) else []


def check_cycles(rec: dict, exceptional: list[int]) -> list[str]:
    q_max, no_cycle = rec["q_max"], rec["no_cycle"]
    if type(q_max) is not int or no_cycle != [[11, 2]]:
        return ["cycles: q_max must be an integer and no_cycle exactly [[11, 2]]"]
    errors = no_cycle_11_2()
    for q in [x for x in exceptional if x <= q_max]:
        fld = GF(q)
        n = q - 1
        gen = next(z for z in range(1, q) if fld.prim[z])
        expo, x = [0] * n, 1
        for t in range(n):
            expo[t] = x
            x = fld.mul(x, gen)
        logs = [-1] * q
        for t, z in enumerate(expo):
            logs[z] = t
        if x != 1 or logs.count(-1) != 1:
            return [f"cycles: generator check failed for q = {q}"]
        for a0 in range(q):
            if (q, a0) == (11, 2):
                continue
            if not find_and_check_cycle(fld, expo, a0):
                errors.append(f"cycles: no verified cycle for (q, a0) = ({q}, {a0})")
    return errors


# ---------------------------------------------------------------------------------------


def _no_reals(token: str) -> int:
    raise ValueError(f"non-integer number {token} in record")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    all_cycles = "--all-cycles" in args
    args = [a for a in args if a != "--all-cycles"]
    path = Path(args[0]) if args else RECORDED
    try:
        rec = json.loads(path.read_text(), parse_float=_no_reals)
        if all_cycles:
            rec["cycles"]["q_max"] = max(rec["per_q"]["exceptional"])
            rec["evidence_only"] = []
        q0 = rec["uniform"]["Q0"]
        errors = check_uniform(rec["uniform"])
        errors += check_zero_shift(rec["zero_shift"]["n_hi"])
        if not errors:
            errors += check_per_q(rec["per_q"], q0)
        exc = rec["per_q"]["exceptional"]
        q_max = rec["cycles"]["q_max"]
        if not errors and rec["evidence_only"] != [q for q in exc if q > q_max]:
            errors.append("evidence_only must list exactly the exceptional q above cycles.q_max")
        if not errors:
            errors += check_cycles(rec["cycles"], exc)
    except (OSError, ValueError, KeyError, TypeError) as exc_:
        print(f"verify_proof.py: malformed record {path}: {exc_}", file=sys.stderr)
        return 1
    for e in errors:
        print("verify_proof.py:", e, file=sys.stderr)
    if errors:
        return 1
    print(f"verify_proof.py: OK {path.name}: uniform for q >= {q0}; per-q criterion leaves "
          f"{len(exc)} exceptional q < {q0} (max {max(exc)}); a0 = 0 construction to n = "
          f"{rec['zero_shift']['n_hi']}; cycles for every a0 at exceptional q <= {q_max} except "
          f"(11, 2); not checked here: {rec['evidence_only']}")
    print(f"CLAIM: G(q, a0) has a Hamilton cycle for every a0 in F_q at each of the "
          f"{sum(q <= q_max for q in exc)} exceptional q <= {q_max} listed in proof.json, except (11, 2)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
