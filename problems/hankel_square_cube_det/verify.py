"""Independently re-check the finite range for Sun's A228624 determinant conjectures.

Run from the repo root:
    python3 problems/hankel_square_cube_det/verify.py            # the recorded result
    python3 problems/hankel_square_cube_det/verify.py PATH       # another input, e.g. a control

S_n(i,j) = [i+j is a square], C_n(i,j) = [i+j is a cube], i, j = 1..n (OEIS A228624, one-based).
For each family the input gives N, a list of primes and the claimed zero set Z with an integer
kernel vector for each z in Z. This script, using only Python ints:

1. checks each p is prime (trial division) and that every kernel vector x is a nonzero integer
   vector with S_z x = 0 (resp. C_z x = 0) exactly, so det = 0 for every z in Z;
2. for each p, runs Berlekamp-Massey over F_p on s_t = [t+2 is a k-th power], t = 0..2N-2, and
   marks n singular mod p when L(s_0..s_{2n-2}) != n. Lemma (proof in RESULT.md): the n x n
   Hankel matrix (s_{i+j})_{0<=i,j<n} over a field is nonsingular iff L(s_0..s_{2n-2}) = n;
3. requires the set of n <= N singular mod every listed prime to equal Z exactly: then every
   n <= N outside Z has det != 0 mod some p, hence over Z;
4. cross-checks step 2 without the lemma: for n <= SMALL it computes det mod the first prime
   by direct Gaussian elimination and compares.

Exit 0 only if all checks pass.
"""

from __future__ import annotations

import json
from bisect import bisect_left
import math
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
FAMILIES = {"square": 2, "cube": 3}
SMALL = 120  # direct-elimination cross-check range


def is_power(v: int, k: int) -> bool:
    if v < 0:
        return False
    if k == 2:
        r = math.isqrt(v)
        return r * r == v
    r = _icbrt(v)
    return r * r * r == v


def _icbrt(v: int) -> int:
    lo, hi = 0, 1
    while hi ** 3 <= v:
        hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid ** 3 <= v:
            lo = mid
        else:
            hi = mid
    return lo


def is_prime(p: int) -> bool:
    if p < 2:
        return False
    d = 2
    while d * d <= p:
        if p % d == 0:
            return False
        d += 1
    return True


def entry(i: int, j: int, k: int) -> int:
    """One-based entry of the n x n matrix: 1 iff i + j is a k-th power."""
    return 1 if is_power(i + j, k) else 0


def kernel_ok(n: int, x: list, k: int) -> bool:
    if len(x) != n or any(type(v) is not int for v in x) or all(v == 0 for v in x):
        return False
    for i in range(1, n + 1):
        if sum(x[j - 1] for j in range(1, n + 1) if is_power(i + j, k)) != 0:
            return False
    return True


def bm_singular(k: int, N: int, p: int) -> set[int]:
    """Berlekamp-Massey over F_p; returns {n <= N : L(s_0..s_{2n-2}) != n}."""
    M = 2 * N - 1
    s = [1 if is_power(t + 2, k) else 0 for t in range(M)]
    ones = [t for t in range(M) if s[t]]
    C = [1]
    B = [1]
    L, m, b = 0, 1, 1
    prof = [0] * (M + 1)
    for t in range(M):
        # d = sum_{i=0..L} C[i] s[t-i] = sum over u in ones with t-L <= u <= t of C[t-u]
        d = 0
        q = bisect_left(ones, t - L)
        while q < len(ones) and ones[q] <= t:
            d += C[t - ones[q]]
            q += 1
        d %= p
        if d == 0:
            m += 1
        else:
            coef = d * pow(b, p - 2, p) % p
            need = len(B) + m
            Cn = C + [0] * (need - len(C)) if need > len(C) else C[:]
            for i, bi in enumerate(B):
                if bi:
                    Cn[i + m] = (Cn[i + m] - coef * bi) % p
            if 2 * L <= t:
                B, b, L, m = C, d, t + 1 - L, 1
            else:
                m += 1
            C = Cn
        # deg C <= L throughout (Massey); keep C at length exactly L + 1
        if len(C) < L + 1:
            C = C + [0] * (L + 1 - len(C))
        elif len(C) > L + 1:
            C = C[: L + 1]
        prof[t + 1] = L
    return {n for n in range(1, N + 1) if prof[2 * n - 1] != n}


def det_zero_mod_p(n: int, k: int, p: int) -> bool:
    A = [[entry(i, j, k) for j in range(1, n + 1)] for i in range(1, n + 1)]
    for c in range(n):
        piv = next((r for r in range(c, n) if A[r][c] % p), None)
        if piv is None:
            return True
        A[c], A[piv] = A[piv], A[c]
        inv = pow(A[c][c], p - 2, p)
        for r in range(c + 1, n):
            f = A[r][c] * inv % p
            if f:
                A[r] = [(a - f * b) % p for a, b in zip(A[r], A[c])]
    return False


def check(data: dict) -> list[str]:
    errs: list[str] = []
    if set(data) != {"families"}:
        return ["top-level keys must be exactly {'families'}"]
    fams = data["families"]
    if set(fams) != set(FAMILIES):
        return ["families must be exactly square and cube"]
    for name, k in FAMILIES.items():
        f = fams[name]
        if set(f) != {"N", "primes", "zeros", "kernels"}:
            errs.append(f"{name}: keys must be N, primes, zeros, kernels")
            continue
        N, primes, zeros, kernels = f["N"], f["primes"], f["zeros"], f["kernels"]
        if type(N) is not int or N < 1:
            errs.append(f"{name}: bad N")
            continue
        if not primes or any(type(p) is not int or not is_prime(p) for p in primes):
            errs.append(f"{name}: primes must be a nonempty list of primes")
            continue
        if any(type(z) is not int or not 1 <= z <= N for z in zeros) or zeros != sorted(set(zeros)):
            errs.append(f"{name}: zeros must be sorted distinct ints in 1..N")
            continue
        if sorted(kernels) != sorted(str(z) for z in zeros):
            errs.append(f"{name}: kernels must be given exactly for the zeros")
            continue
        for z in zeros:
            if not kernel_ok(z, kernels[str(z)], k):
                errs.append(f"{name}: kernel vector for n = {z} fails")
        inter = None
        for p in primes:
            sing = bm_singular(k, N, p)
            inter = sing if inter is None else inter & sing
            if p == primes[0]:
                for n in range(1, min(N, SMALL) + 1):
                    if (n in sing) != det_zero_mod_p(n, k, p):
                        errs.append(f"{name}: BM and elimination disagree at n = {n}, p = {p}")
                        break
        if inter != set(zeros):
            extra = sorted(inter - set(zeros))[:5]
            missing = sorted(set(zeros) - inter)[:5]
            errs.append(f"{name}: singular-mod-every-prime set != zeros (unexplained {extra}, nonzero-claimed {missing})")
        else:
            print(f"{name}: det != 0 for all n <= {N} except the {len(zeros)} zeros (max {max(zeros) if zeros else None}); primes {primes}")
    return errs


def _no_float(text: str) -> int:
    raise ValueError(f"float {text} in input")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        data = json.loads(path.read_text(), parse_float=_no_float)
    except (OSError, ValueError) as e:
        print(f"verify.py: cannot read {path}: {e}", file=sys.stderr)
        return 1
    errs = check(data)
    for e in errs:
        print("FAIL:", e, file=sys.stderr)
    if not errs:
        sq, cu = data["families"]["square"], data["families"]["cube"]
        print(f"CLAIM: det [i+j is a square], i, j = 1..n, is 0 exactly for n in "
              f"{{{', '.join(map(str, sq['zeros']))}}} among all n from 1 to {sq['N']}")
        print(f"CLAIM: det [i+j is a cube], i, j = 1..n, is 0 for exactly {len(cu['zeros'])} values of n, "
              f"the largest {max(cu['zeros'], default=None)}, among all n from 1 to {cu['N']}")
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
