"""Independently re-check the claimed result for A245211 / A245212 (see RESULT.md).

Run from the repo root:
    python3 problems/a245211_divisor_moments/verify.py            # the recorded result
    python3 problems/a245211_divisor_moments/verify.py PATH       # another input, e.g. a control

Re-checks, from the definitions and with integer arithmetic only:
 1. sieve: for 1 <= n <= sieve_N, the sets {n: A245211(n) = n}, {n: A245212(n) = sigma(n)} and
    {n: A245212(n) = 0} equal the recorded ones, and the checksum sum(F + 3 tau + 7 sigma) mod 2^64
    equals the recorded one (the same checksum the C sieve prints, tying the two together).
 2. tree: every n with 4 <= tau(n) <= tree_max_tau, omega(n) >= 2 and F(n) = n (tau(n) + 1) is in
    the recorded solution list (exhaustive search with rigorous bounds, re-implemented here).
 3. omega2: the same for omega(n) = 2 and tau(n) <= omega2_max_tau.
 4. lemma: the finite case analysis of Lemma 2 (RESULT.md).
Exit 0 only if every check agrees with the input file.
"""

from __future__ import annotations

import itertools
import json
import sys
from math import gcd, isqrt
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MASK = (1 << 64) - 1
KEYS = {"sieve_N", "sieve_q1", "sieve_q2", "sieve_q3", "sieve_checksum",
        "tree_max_tau", "omega2_max_tau", "q1_solutions", "c_sieve_runs"}


def strong_probable_prime(n: int) -> bool:
    # A 'composite' answer is a proof (Miller-Rabin witness); 'prime' only lets the search go on.
    if n < 2:
        return False
    small = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41]
    if n in small:
        return True
    if any(n % q == 0 for q in small):
        return False
    d = n - 1
    s = 0
    while d % 2 == 0:
        d, s = d // 2, s + 1
    for a in small:
        y = pow(a, d, n)
        if y == 1 or y == n - 1:
            continue
        ok = False
        for _ in range(s - 1):
            y = y * y % n
            if y == n - 1:
                ok = True
                break
        if not ok:
            return False
    return True


def bigF(p: int, e: int) -> int:
    total, pw = 0, 1
    for j in range(e + 1):
        total += (j + 1) * pw
        pw *= p
    return total


# ---- 1. direct sieve from the definitions -------------------------------------------------
def sieve_check(N: int):
    tau = [0] * (N + 1)
    sig = [0] * (N + 1)
    for d in range(1, N + 1):
        for m in range(d, N + 1, d):
            tau[m] += 1
            sig[m] += d
    F = [0] * (N + 1)
    for d in range(1, N + 1):
        w = d * tau[d]
        for m in range(d, N + 1, d):
            F[m] += w
    q1, q2, q3, chk = [], [], [], 0
    for n in range(1, N + 1):
        a = F[n] - n * tau[n]           # A245211(n)
        b = n * tau[n] - a              # A245212(n)
        chk = (chk + F[n] + 3 * tau[n] + 7 * sig[n]) & MASK
        if a == n:
            q1.append(n)
        if b == sig[n] and n & (n - 1):
            q2.append(n)
        if b == 0:
            q3.append(n)
    return q1, q2, q3, chk


# ---- 2/3. exhaustive tree over exponent patterns -----------------------------------------
def patterns(T: int, max_k: int):
    """All ordered exponent tuples with prod(e+1) = T and 2 <= length <= max_k."""
    def multisets(t, lo):
        if t == 1:
            yield []
            return
        for f in range(lo, t + 1):
            if t % f == 0:
                for rest in multisets(t // f, f):
                    yield [f - 1] + rest
    out = set()
    for ms in multisets(T, 2):
        if 2 <= len(ms) <= max_k:
            out.update(itertools.permutations(ms))
    return sorted(out)


def search_pattern(T: int, ex, found: list) -> None:
    """Primes p_1 < ... < p_k with exponents ex and prod h(p_i, e_i) = (T+1)/T,
    h(p, e) = F(p^e) / ((e+1) p^e).  Target kept as num/den."""
    k = len(ex)

    def go(i, num, den, low, chosen):
        e = ex[i]
        # h(p,e) >= 1 + e/((e+1)p): need e*den <= p*(e+1)*(num-den)
        gap = (e + 1) * (num - den)
        if i == k - 1:
            # h(p,e) = num/den forces e*den/gap <= p < e*den/gap + 1
            p = -((-e * den) // gap)
            if p >= low and p * gap < e * den + gap:
                if bigF(p, e) * den == num * (e + 1) * p ** e:
                    found.append(tuple(chosen + [(p, e)]))
            return
        p = max(low, (e * den) // gap)
        while True:
            # upper bound: h(p,e) * prod_{later r} (1 + r/((r+1)p)) must exceed num/den
            fp = bigF(p, e)
            gp = (e + 1) * p ** e
            top, bot = fp, gp
            for r in ex[i + 1:]:
                top *= (r + 1) * p + r
                bot *= (r + 1) * p
            if top * den <= num * bot:
                return
            if fp * den < num * gp and strong_probable_prime(p):
                nn, dd = num * gp, den * fp
                g = gcd(nn, dd)
                go(i + 1, nn // g, dd // g, p + 1, chosen + [(p, e)])
            p += 1

    go(0, T + 1, T, 2, [])


def tree_solutions(max_tau: int, max_k: int) -> list:
    found: list = []
    for T in range(4, max_tau + 1):
        for ex in patterns(T, max_k):
            search_pattern(T, ex, found)
    # keep only closures made of primes (all earlier factors were already prime-tested)
    sols = []
    for c in found:
        if all(strong_probable_prime(p) for p, _ in c):
            sols.append(sorted([p, e] for p, e in c))
    return sorted(sols)


def n_of(sol) -> int:
    n = 1
    for p, e in sol:
        n *= p ** e
    return n


# ---- 4. Lemma 2 finite cases --------------------------------------------------------------
def lemma2_cases() -> bool:
    # a = 1 (n = p q): u = p - 2 divides 5, p > 2, q = (v p - 1)/2 with uv = 5, p < q prime
    sols = []
    for u in (1, 5):
        p, v = u + 2, 5 // u
        if (v * p - 1) % 2 == 0:
            q = (v * p - 1) // 2
            if q > p and strong_probable_prime(p) and strong_probable_prime(q):
                sols.append(p * q)
    if sols != [21]:
        return False
    # a = 2: u = p^2 - 4p - 2 in {1, 7}: p^2 - 4p - (2+u) = 0 needs 16 + 4(2+u) a square
    for u in (1, 7):
        disc = 16 + 4 * (2 + u)
        if isqrt(disc) ** 2 == disc:
            return False
    # a >= 3: (2a+1)^2 > a(2a+3) (sample; the inequality 2a^2 + a + 1 > 0 is algebraic)
    if any((2 * a + 1) ** 2 <= a * (2 * a + 3) for a in range(3, 2000)):
        return False
    # 3 | n case: n = 3q forces 7(2q+1) = 15q, so q = 7
    return [q for q in range(5, 1000) if 7 * (2 * q + 1) == 15 * q] == [7]


def is_int(x) -> bool:
    return type(x) is int


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        print(f"FAIL: cannot read {path}: {exc}")
        return 1
    if not isinstance(data, dict) or set(data) != KEYS:
        print("FAIL: wrong keys")
        return 1
    for k in ("sieve_N", "sieve_checksum", "tree_max_tau", "omega2_max_tau"):
        if not is_int(data[k]) or data[k] < 1:
            print(f"FAIL: {k} must be a positive int")
            return 1
    for k in ("sieve_q1", "sieve_q2", "sieve_q3"):
        if not isinstance(data[k], list) or not all(is_int(x) for x in data[k]):
            print(f"FAIL: {k} must be a list of ints")
            return 1
    sols = data["q1_solutions"]
    if not isinstance(sols, list) or not all(
            isinstance(s, list) and all(isinstance(pe, list) and len(pe) == 2 and all(is_int(x) for x in pe)
                                        for pe in s) for s in sols):
        print("FAIL: q1_solutions malformed")
        return 1

    q1, q2, q3, chk = sieve_check(data["sieve_N"])
    if [q1, q2, q3, chk] != [data["sieve_q1"], data["sieve_q2"], data["sieve_q3"], data["sieve_checksum"]]:
        print(f"FAIL: sieve to {data['sieve_N']} gives Q1 {q1} Q2 {q2} Q3 {q3} checksum {chk}")
        return 1
    print(f"sieve n <= {data['sieve_N']}: Q1 {q1}, Q2 (non powers of 2) {q2}, Q3 {q3}, checksum ok")

    t = tree_solutions(data["tree_max_tau"], 64)
    if t != sorted(sols):
        print(f"FAIL: tree tau <= {data['tree_max_tau']} gives {t}")
        return 1
    print(f"tree: Q1 solutions with tau(n) <= {data['tree_max_tau']}: {[n_of(s) for s in t]}")

    t2 = tree_solutions(data["omega2_max_tau"], 2)
    expect2 = sorted(s for s in sols if len(s) == 2)
    if t2 != expect2:
        print(f"FAIL: omega=2 tau <= {data['omega2_max_tau']} gives {t2}")
        return 1
    print(f"omega2: Q1 solutions with omega(n) = 2, tau(n) <= {data['omega2_max_tau']}: {[n_of(s) for s in t2]}")

    if not lemma2_cases():
        print("FAIL: Lemma 2 case analysis")
        return 1
    print("lemma 2 finite cases ok")

    runs = data["c_sieve_runs"]  # unverified evidence: only format and contiguity checked
    if not isinstance(runs, list) or not runs:
        print("FAIL: c_sieve_runs")
        return 1
    hi = 0
    for r in runs:
        if not isinstance(r, dict) or set(r) != {"lo", "hi", "q1", "q2", "q3", "checksum"} \
                or not all(is_int(r[x]) for x in ("lo", "hi", "checksum")) or r["lo"] != hi + 1 or r["hi"] < r["lo"]:
            print("FAIL: c_sieve_runs malformed or not contiguous")
            return 1
        # The claim says 21 is the only hit. A recorded run that lists any other hit contradicts it,
        # whatever its checksum says (the checksum itself cannot be recomputed here).
        if r["q1"] != ([21] if r["lo"] <= 21 <= r["hi"] else []) or r["q2"] != [] or r["q3"] != []:
            print("FAIL: c_sieve_runs: a recorded run lists a hit other than 21")
            return 1
        hi = r["hi"]
    print(f"C sieve record covers 1..{hi} (not recomputed here)")
    print("OK")
    if q1 == [21] and q2 == [] and q3 == []:
        print(f"CLAIM: A245211(n) = n only for n = {q1[0]}, A245212(n) = sigma(n) only for powers of 2 "
              f"and A245212(n) = 0 never, for every n up to {data['sieve_N']}")
    if [n_of(s) for s in t] == [21]:
        print(f"CLAIM: the only fixed point of A245211 with at least two distinct primes is {n_of(t[0])}, "
              f"for tau(n) up to {data['tree_max_tau']}")
    if [n_of(s) for s in t2] == [21]:
        print(f"CLAIM: the only fixed point of A245211 with exactly two distinct primes is {n_of(t2[0])}, "
              f"for tau(n) up to {data['omega2_max_tau']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
