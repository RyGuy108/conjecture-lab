"""Independently re-check the recorded result for OEIS A067599 fixed points.

Run from the repo root:
    uv run python problems/a067599_fixed_point/verify.py            # the recorded result
    uv run python problems/a067599_fixed_point/verify.py PATH       # another input, e.g. a control

The record (JSON) has M, LMAX, exhaustive_bound and a list of witnesses {m, P, e}.
For each witness, n = m*P^e is rebuilt, every prime is proved (trial division up to 10^6,
deterministic Miller-Rabin below 3317044064679887385961981, nothing above), and a(n) = n is
checked from the definition. If the record has no witness, the claimed empty range is re-derived:
for every 2 <= m <= M (largest-prime-factor sieve, written separately from search.py) there is no
prime P > maxprime(m) with
    e = 1 , len(P) <= LMAX : P*(m - 10) = a(m)*10^(len(P)+1) + 1  (every such P must be proved
                             composite by a Miller-Rabin base, at any size)
    e >= 2               : m*P^e = a(m)*10^(len(P)+len(e)) + P*10^len(e) + e
and no fixed point of the form P^e (m = 1). Exact integer arithmetic only.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
BASES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41]
DET_LIMIT = 3317044064679887385961981
MAX_M = 10**7


def ndigits(x: int) -> int:
    k = 1
    while x >= 10:
        x //= 10
        k += 1
    return k


def prime_proved(n: int) -> bool:
    """True only if n is proved prime; False if composite or not provable here."""
    if n < 2:
        return False
    if n < 10**12:
        d = 2
        while d * d <= n:
            if n % d == 0:
                return False
            d += 1
        return True
    if n >= DET_LIMIT:
        return False
    for b in BASES:
        if n % b == 0:
            return False
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for b in BASES:
        x = pow(b, d, n)
        if x == 1 or x == n - 1:
            continue
        ok = False
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                ok = True
                break
        if not ok:
            return False
    return True


def composite_proved(n: int) -> bool:
    """True only if a small factor or a failing Miller-Rabin base proves n composite."""
    for b in BASES:
        if n % b == 0:
            return n != b
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for b in BASES:
        x = pow(b, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return True
    return False


def concat(x: int, y: int) -> int:
    return x * 10 ** ndigits(y) + y


def encode_from(pairs: list[tuple[int, int]]) -> int:
    v = 0
    for p, e in sorted(pairs):
        v = concat(concat(v, p), e)
    return v


def check_witness(w: dict) -> bool:
    if set(w) != {"m", "P", "e"} or not all(type(w[k]) is int for k in w):
        return False
    m, P, e = w["m"], w["P"], w["e"]
    if m < 1 or e < 1 or not prime_proved(P):
        return False
    # factor m by trial division (witness m are small)
    pairs = []
    r = m
    d = 2
    while d * d <= r:
        if r % d == 0:
            k = 0
            while r % d == 0:
                r //= d
                k += 1
            pairs.append((d, k))
        d += 1
    if r > 1:
        if not prime_proved(r):
            return False
        pairs.append((r, 1))
    if any(p >= P for p, _ in pairs):
        return False
    pairs.append((P, e))
    n = m * P**e
    return n >= 2 and encode_from(pairs) == n


def lpf_sieve(n: int) -> list[int]:
    lpf = [0] * (n + 1)
    for p in range(2, n + 1):
        if lpf[p] == 0:
            for j in range(p, n + 1, p):
                lpf[j] = p
    return lpf


def iroot(x: int, k: int) -> int:
    """floor(x^(1/k)) for x >= 0, k >= 1, by integer Newton iteration."""
    if x < 2:
        return x
    r = 1 << ((x.bit_length() + k - 1) // k)
    while True:
        s = ((k - 1) * r + x // r ** (k - 1)) // k
        if s >= r:
            break
        r = s
    while r**k > x:
        r -= 1
    while (r + 1) ** k <= x:
        r += 1
    return r


def no_solution_ge2(m: int, c: int, q: int, e: int) -> bool:
    le = ndigits(e)
    pl = 10**le
    L = 1
    while True:
        T = c * 10 ** (L + le) + e
        low = 10 ** (L - 1)
        # h(P) = m*P^e - P*pl - T is negative on [0, root) and positive after it
        if m * low**e - low * pl - T > 0:
            return True  # root < 10^(L-1); the same holds for every larger L
        top = 10**L - 1
        if m * top**e - top * pl - T >= 0:
            # root in [10^(L-1), 10^L): find it by the fixed point P = root_e((T + P*pl)/m)
            P = iroot(T // m, e)
            while True:
                nxt = iroot((T + P * pl) // m, e)
                if nxt == P:
                    break
                P = nxt
            for cand in (P, P + 1):
                if m * cand**e - cand * pl - T == 0 and cand > q and ndigits(cand) == L:
                    if prime_proved(cand):
                        return False
        L += 1


def check_empty(M: int, lmax: int) -> tuple[int, int] | None:
    """None if there is a fixed point in the range. Otherwise the two counts of the record: the pairs (m, L) with a whole
    P of L digits above the primes of m (e = 1), and the pairs (m, e) with e >= 2 that were examined."""
    e1 = e2 = 0
    # m = 1: P^e = P*10^len(e) + e forces P | e; for e >= 15, 2^e > e*(10e + 1) >= RHS.
    for e in range(1, 15):
        for P in range(2, e + 1):
            if P**e == P * 10 ** ndigits(e) + e:
                return None
    lpf = lpf_sieve(M)
    for m in range(2, M + 1):
        pairs = []
        r = m
        while r > 1:
            p = lpf[r]
            k = 0
            while r % p == 0:
                r //= p
                k += 1
            pairs.append((p, k))
        q = pairs[0][0]
        c = encode_from(pairs)
        D = m - 10
        # len(P) = L needs c*10^(L+1) + 1 < D*10^L and >= D*10^(L-1): 10c < D <= 100c + 1
        if 10 * c < D <= 100 * c + 1:
            cm = c % D
            for L in range(1, lmax + 1):
                if (cm * pow(10, L + 1, D) + 1) % D == 0:
                    P = (c * 10 ** (L + 1) + 1) // D
                    if ndigits(P) == L and P > q:
                        e1 += 1
                        if not composite_proved(P):
                            return None
        e = 2
        # m*P^e <= (10c + 2)*P*10^len(e), P >= q+1, 10^len(e) <= 10e
        while m * (q + 1) ** (e - 1) <= (10 * c + 2) * 10 * e:
            e2 += 1
            if not no_solution_ge2(m, c, q, e):
                return None
            e += 1
    return e1, e2


def no_duplicates(pairs: list[tuple[str, object]]) -> dict:
    """a JSON object with no key given twice"""
    out = dict(pairs)
    if len(out) != len(pairs):
        raise ValueError("a key is given twice")
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rec = json.loads(path.read_text(), object_pairs_hook=no_duplicates)
    except (OSError, ValueError) as exc:
        print(f"verify.py: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    keys = {"M", "LMAX", "exhaustive_bound", "witnesses", "e1_candidates", "e2_pairs"}
    if not isinstance(rec, dict) or set(rec) != keys:
        print("verify.py: wrong keys", file=sys.stderr)
        return 1
    M, lmax, ex = rec["M"], rec["LMAX"], rec["exhaustive_bound"]
    counts = rec["e1_candidates"], rec["e2_pairs"]
    if not all(type(v) is int for v in (M, lmax, ex, *counts)) or not isinstance(rec["witnesses"], list):
        print("verify.py: bad types", file=sys.stderr)
        return 1
    if rec["witnesses"]:
        ok = all(isinstance(w, dict) and check_witness(w) for w in rec["witnesses"])
        print("verify.py: witnesses", "OK" if ok else "FAILED")
        return 0 if ok else 1
    if not (2 <= M <= MAX_M and 1 <= lmax <= 1000 and ex == 3 * M):
        print("verify.py: bounds out of range", file=sys.stderr)
        return 1
    found = check_empty(M, lmax)
    if found is None:
        print("verify.py: a fixed point exists in the claimed empty range", file=sys.stderr)
        return 1
    if found != counts:
        print(f"verify.py: e1_candidates and e2_pairs are {found}, not {counts}", file=sys.stderr)
        return 1
    print(f"verify.py: OK, no fixed point n = m*P^e with m <= {M} (e = 1: len(P) <= {lmax}); "
          f"no fixed point n <= {ex}")
    print("CLAIM: A067599: no fixed point a(n) = n of the form n = m*P^e (P the largest prime of n), "
          f"with e >= 2 and P below {DET_LIMIT} or with e = 1 and P of at most {lmax} digits, "
          f"for every m up to {M}")
    print(f"CLAIM: A067599: no n with a(n) = n, for every n from 2 up to {ex}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
