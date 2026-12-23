"""Reviewer's separate checker for hankel_square_cube_det (account D review).

Own code: nothing is imported from problems/. Exact integer arithmetic only (Python ints; the
optional C helper next to this file works modulo a prime below 2^31 in 64-bit integers).

Run from the repo root:
    python3 docs/review-d/hankel_square_cube_det_check.py [PATH] [--bfile B] [--pymax M] [--full]
                                                          [--bm-prime Q]

PATH is a record in the format of problems/hankel_square_cube_det/result.json (default: that
file). The matrices are A_n(i,j) = [i + j is a k-th power], i, j = 1..n, k = 2 (square), 3 (cube).

Checks, none of which uses the method of the repository's verify.py unless said so:

 1. Lemma, finite content. For EVERY sequence s of length 2n-1 over F_q (small q, n) the linear
    complexity L(s_0..s_{2n-2}) is computed from the definition (smallest L for which the linear
    system for the taps is solvable, by elimination), and "L = n" is compared with
    "det (s_{i+j})_{0<=i,j<n} != 0" by elimination. The same loop compares my own
    Berlekamp-Massey profile with the definition at every prefix length, and counts the
    nonsingular Hankel matrices (known count q^(2n-2) (q-1)).
 2. Exact determinants over Z for every n <= EXACT (400): det A_n is computed modulo the Mersenne
    prime 2^1279 - 1 by plain elimination; Hadamard's inequality (det^2 <= product of the row
    sums of a 0/1 matrix) is checked to give |det| < P/2, so the symmetric residue IS det A_n.
    The zero set for n <= EXACT must equal the claimed one; the square values must equal the OEIS
    data embedded below (60 terms) and, with --bfile, all 400 terms of the OEIS b-file.
 3. Every claimed zero: the recorded integer kernel vector is re-checked exactly with my own code.
 4. EXACT < n <= pymax (default 700): det A_n != 0 mod 2^31 - 1 by plain elimination in Python
    (Schur complement after a nonsingular leading block, no pivoting needed afterwards).
 5. --full: the same plain elimination in C for every n up to the record's N (both families,
    P = 2^31 - 1), cross-checked against the Python residues for n <= EXACT. This re-derives the
    recorded range with no Hankel lemma and no Berlekamp-Massey.
 6. --bm-prime Q: my own Berlekamp-Massey over F_Q for the whole range (same method as the
    repository, different code and a different prime), as a second nonzero residue.

Exit 0 only if every check that was run agrees with the record.
"""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import time
from bisect import bisect_left, bisect_right
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parent.parent / "problems" / "hankel_square_cube_det" / "result.json"
CSRC = HERE / "hankel_square_cube_det_check.c"
FAM = {"square": 2, "cube": 3}
EXACT = 400
P31 = 2**31 - 1
PBIG = 2**1279 - 1  # Mersenne prime M1279 (Robinson 1952); only "odd and > 2|det|" is used below
# OEIS A228624, DATA lines %S %T %U as downloaded 2026-12-22 (a(1)..a(60)).
OEIS_DATA = [0, 0, -1, 0, 1, 0, 0, 1, 1, 1, 0, -1, 1, 0, 0, -1, 2, 3, -3, -1, 0, 1, -1, -2, -5, 13,
             -7, -7, -6, 1, 8, -1, -17, 25, 13, -12, 11, 12, -11, -12, -4, 1, 1, -66, -60, -26, -13,
             40, -67, -1, 82, 81, -49, -32, 68, 103, -222, 503, -39, -134]


def power_set(k: int, maxv: int) -> set[int]:
    out, c = set(), 0
    while c**k <= maxv:
        out.add(c**k)
        c += 1
    return out


def matrix(n: int, k: int, pw: set[int]) -> list[list[int]]:
    return [[1 if (i + j) in pw else 0 for j in range(1, n + 1)] for i in range(1, n + 1)]


def det_mod(A: list[list[int]], p: int) -> int:
    """Determinant mod prime p, elimination with row pivoting."""
    M = [row[:] for row in A]
    n = len(M)
    det = 1
    for c in range(n):
        piv = next((r for r in range(c, n) if M[r][c] % p), None)
        if piv is None:
            return 0
        if piv != c:
            M[c], M[piv] = M[piv], M[c]
            det = -det
        pv = M[c][c] % p
        det = det * pv % p
        inv = pow(pv, -1, p)
        prow = M[c]
        for r in range(c + 1, n):
            f = M[r][c] * inv % p
            if f:
                row = M[r]
                M[r] = row[: c + 1] + [(a - f * b) % p for a, b in zip(row[c + 1:], prow[c + 1:])]
    return det % p


def block_dets(N: int, k: int, pw: set[int], p: int, k0: int) -> tuple[dict[int, int], int | None]:
    """det A_n mod p for k0 <= n <= N by one elimination of A_N: columns < k0 are eliminated with
    row pivoting inside the leading k0 x k0 block (possible iff det A_k0 != 0 mod p), columns
    >= k0 with the diagonal pivot only. Returns ({n: det}, first n with a zero pivot or None)."""
    M = matrix(N, k, pw)
    det = 1
    out: dict[int, int] = {}
    for c in range(N):
        if c < k0:
            piv = next((r for r in range(c, k0) if M[r][c]), None)
            if piv is None:
                raise ValueError(f"A_{k0} is singular mod p")
            if piv != c:
                M[c], M[piv] = M[piv], M[c]
                det = -det
        elif M[c][c] == 0:
            return out, c + 1
        pv = M[c][c]
        det = det * pv % p
        if c + 1 >= k0:
            out[c + 1] = det
        inv = pow(pv, -1, p)
        prow = M[c][c + 1:]
        for r in range(c + 1, N):
            f = M[r][c]
            if f:
                f = f * inv % p
                row = M[r]
                M[r] = row[: c + 1] + [(a - f * b) % p for a, b in zip(row[c + 1:], prow)]
    return out, None


def all_dets(N: int, k: int, pw: set[int], p: int, hint: int = 1) -> list[int]:
    """[det A_0 = 1, det A_1, ..., det A_N] mod p. Orders below `hint` are done one at a time;
    from `hint` on, the first order with a nonzero determinant starts block_dets, and a zero
    pivot there falls back to single determinants again. `hint` changes the running time only:
    the result is right whatever zeros occur."""
    dets = [1] + [0] * N
    n = 1
    full = matrix(N, k, pw)
    while n <= N:
        d = det_mod([row[:n] for row in full[:n]], p)
        dets[n] = d
        if d == 0 or n < hint:
            n += 1
            continue
        got, stop = block_dets(N, k, pw, p, n)
        for m, v in got.items():
            dets[m] = v
        if stop is None:
            return dets
        dets[stop] = 0
        n = stop + 1
    return dets


def hadamard_ok(n: int, k: int, pw: set[int], p: int) -> bool:
    """True iff 4 * prod(row sums of A_n) < p^2, which gives |det A_n| < p/2 (Hadamard: det^2 <=
    product of squared row norms; a 0/1 row has squared norm = its row sum). A zero row gives
    det = 0 and the test is then trivially true."""
    pws = sorted(pw)
    prod_ = 1
    for i in range(1, n + 1):
        prod_ *= bisect_right(pws, i + n) - bisect_right(pws, i)  # powers in [i+1, i+n]
    return 4 * prod_ < p * p


def kernel_exact(n: int, x: list, k: int, pw_sorted: list[int]) -> bool:
    if not isinstance(x, list) or len(x) != n or any(type(v) is not int for v in x) or not any(x):
        return False
    for i in range(1, n + 1):
        t = 0
        for c in pw_sorted:
            j = c - i
            if j > n:
                break
            if j >= 1:
                t += x[j - 1]
        if t != 0:
            return False
    return True


# ---- lemma: finite content ------------------------------------------------------------------
def solvable(rows: list[list[int]], rhs: list[int], q: int) -> bool:
    """Is rows * c = rhs solvable over F_q? (elimination on the augmented matrix)"""
    M = [r[:] + [b] for r, b in zip(rows, rhs)]
    ncol = len(rows[0]) if rows else 0
    r = 0
    for c in range(ncol):
        piv = next((i for i in range(r, len(M)) if M[i][c] % q), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = pow(M[r][c], -1, q)
        M[r] = [v * inv % q for v in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c] % q:
                f = M[i][c]
                M[i] = [(a - f * b) % q for a, b in zip(M[i], M[r])]
        r += 1
    return all(any(v % q for v in row[:-1]) or row[-1] % q == 0 for row in M)


def lin_complexity(s: list[int], q: int) -> int:
    """From the definition: least L >= 0 with taps c_1..c_L such that
    s_j + sum_{u=1..L} c_u s_{j-u} = 0 for all L <= j < len(s)."""
    k = len(s)
    for L in range(k + 1):
        if L == 0:
            ok = all(v % q == 0 for v in s)
        elif L >= k:
            ok = True  # no index j with L <= j < k: nothing to satisfy
        else:
            rows = [[s[j - u] for u in range(1, L + 1)] for j in range(L, k)]
            ok = solvable(rows, [(-s[j]) % q for j in range(L, k)], q)
        if ok:
            return L
    raise AssertionError


def bm_profile(s: list[int], q: int) -> list[int]:
    """My own Berlekamp-Massey; returns [L_0, L_1, ..., L_len(s)]."""
    C, B, L, m, b = [1], [1], 0, 1, 1
    prof = [0]
    for t, st in enumerate(s):
        d = sum(C[i] * s[t - i] for i in range(min(L, len(C) - 1) + 1)) % q
        if d:
            coef = d * pow(b, -1, q) % q
            T = C + [0] * (len(B) + m - len(C))
            for i, bi in enumerate(B):
                T[i + m] = (T[i + m] - coef * bi) % q
            if 2 * L <= t:
                B, b, L, m = C, d, t + 1 - L, 1
            else:
                m += 1
            C = T
        else:
            m += 1
        prof.append(L)
    return prof


def lemma_finite() -> list[str]:
    errs = []
    for q, nmax in ((2, 6), (3, 4), (5, 3), (7, 3)):
        for n in range(1, nmax + 1):
            nonsing = 0
            for s in product(range(q), repeat=2 * n - 1):
                s = list(s)
                H = [[s[i + j] for j in range(n)] for i in range(n)]
                ns = det_mod(H, q) != 0
                nonsing += ns
                prof = [lin_complexity(s[:k], q) for k in range(len(s) + 1)]
                if ns != (prof[-1] == n):
                    errs.append(f"lemma fails: q={q} n={n} s={s}")
                if bm_profile(s, q) != prof:
                    errs.append(f"BM != definition: q={q} n={n} s={s}")
            if nonsing != q ** (2 * n - 2) * (q - 1):
                errs.append(f"count of nonsingular Hankel matrices: q={q} n={n}: {nonsing}")
    return errs


def bm_singular_sparse(k: int, N: int, q: int, pw: set[int]) -> set[int]:
    """{n <= N : L(s_0..s_{2n-2}) != n} for s_t = [t+2 is a k-th power], my own BM (dense C,
    discrepancy summed over the positions of the ones only)."""
    M = 2 * N - 1
    ones = sorted(v - 2 for v in pw if 2 <= v <= M + 1)
    isone = [0] * M
    for u in ones:
        isone[u] = 1
    C, B, L, m, b = [1], [1], 0, 1, 1
    prof = [0] * (M + 1)
    for t in range(M):
        lo = bisect_left(ones, t - L)
        d = 0
        lc = len(C)
        while lo < len(ones) and ones[lo] <= t:
            i = t - ones[lo]
            if i < lc:
                d += C[i]
            lo += 1
        d %= q
        if d:
            coef = d * pow(b, -1, q) % q
            T = C + [0] * (len(B) + m - len(C))
            for i, bi in enumerate(B):
                if bi:
                    T[i + m] = (T[i + m] - coef * bi) % q
            if 2 * L <= t:
                B, b, L, m = C, d, t + 1 - L, 1
            else:
                m += 1
            C = T
        else:
            m += 1
        prof[t + 1] = L
    return {n for n in range(1, N + 1) if prof[2 * n - 1] != n}


def run_c(k: int, N: int, k0: int) -> tuple[int, dict[int, int], str]:
    exe = Path(tempfile.gettempdir()) / "hankel_square_cube_det_check_bin"
    if not exe.exists() or exe.stat().st_mtime < CSRC.stat().st_mtime:
        subprocess.run(["cc", "-O2", "-o", str(exe), str(CSRC)], check=True)
    r = subprocess.run([str(exe), str(k), str(N), str(k0), str(P31)], capture_output=True, text=True)
    dets = {}
    for line in r.stdout.split("\n"):
        w = line.split()
        if w and w[0] in ("D", "K0"):
            dets[int(w[1])] = int(w[2])
    return r.returncode, dets, r.stdout


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    full = "--full" in args
    if full:
        args.remove("--full")

    def opt(name: str, default):
        if name in args:
            i = args.index(name)
            v = args[i + 1]
            del args[i:i + 2]
            return v
        return default

    bfile = opt("--bfile", None)
    pymax = int(opt("--pymax", 700))
    bm_prime = opt("--bm-prime", None)
    path = Path(args[0]) if args else DEFAULT

    def no_float(text: str):
        raise ValueError(f"float {text} in input")

    try:
        data = json.loads(path.read_text(), parse_float=no_float)
        fams = data["families"]
        assert set(data) == {"families"} and set(fams) == set(FAM)
    except Exception as e:  # noqa: BLE001
        print(f"FAIL: cannot use {path}: {e!r}")
        return 1

    errs: list[str] = []
    t0 = time.time()
    le = lemma_finite()
    errs += le
    print(f"1. lemma on all sequences over F_2 (n<=6), F_3 (n<=4), F_5, F_7 (n<=3): "
          f"{'ok' if not le else 'FAIL'}; BM = definition; Hankel counts ok  [{time.time() - t0:.0f}s]")

    for name, k in FAM.items():
        f = fams[name]
        try:
            N, primes, zeros, kernels = f["N"], f["primes"], f["zeros"], f["kernels"]
            assert set(f) == {"N", "primes", "zeros", "kernels"}
            assert type(N) is int and N >= 1
            assert isinstance(zeros, list) and all(type(z) is int and 1 <= z <= N for z in zeros)
            assert zeros == sorted(set(zeros))
            assert isinstance(kernels, dict) and sorted(kernels) == sorted(str(z) for z in zeros)
            assert isinstance(primes, list) and primes and all(type(p) is int for p in primes)
        except Exception as e:  # noqa: BLE001
            errs.append(f"{name}: malformed record ({e!r})")
            continue
        if primes != [P31]:
            errs.append(f"{name}: this checker only re-derives the record for primes == [2^31-1], got {primes}")
        zset = set(zeros)
        pw = power_set(k, 2 * N + 2)
        pws = sorted(pw)
        t0 = time.time()

        # 3. kernel vectors
        badk = [z for z in zeros if not kernel_exact(z, kernels[str(z)], k, pws)]
        if badk:
            errs.append(f"{name}: kernel vector fails exactly for n in {badk[:8]}")
        print(f"{name}: 3. kernel vectors exact for {len(zeros) - len(badk)} of {len(zeros)} claimed zeros")

        # 2. exact determinants n <= EXACT
        E = min(N, EXACT)
        big = all_dets(E, k, pw, PBIG, hint=max([z for z in zeros if z <= E], default=0) + 1)
        exact = [0] * (E + 1)
        for n in range(1, E + 1):
            if not hadamard_ok(n, k, pw, PBIG):
                errs.append(f"{name}: Hadamard bound too large at n = {n}")
            exact[n] = big[n] if big[n] <= PBIG // 2 else big[n] - PBIG
        z_exact = {n for n in range(1, E + 1) if exact[n] == 0}
        if z_exact != {z for z in zset if z <= E}:
            errs.append(f"{name}: exact zero set n <= {E} differs: mine-not-claimed "
                        f"{sorted(z_exact - zset)[:8]}, claimed-not-mine {sorted(z for z in zset - z_exact if z <= E)[:8]}")
        print(f"{name}: 2. exact det for n <= {E}: {len(z_exact)} zeros, largest {max(z_exact) if z_exact else None}"
              f"  [{time.time() - t0:.0f}s]")
        if k == 2:
            cmp_n = min(E, len(OEIS_DATA))
            if exact[1:cmp_n + 1] != OEIS_DATA[:cmp_n]:
                errs.append("square: exact values differ from the embedded OEIS data")
            else:
                print(f"square: exact values a(1..{cmp_n}) equal the OEIS data lines")
            if bfile:
                bf = {}
                for line in Path(bfile).read_text().split("\n"):
                    w = line.split()
                    if len(w) == 2 and not line.startswith("#"):
                        bf[int(w[0])] = int(w[1])
                diff = [n for n in range(1, E + 1) if bf.get(n) != exact[n]]
                if diff or len(bf) < E:
                    errs.append(f"square: b-file differs at n = {diff[:8]} (b-file has {len(bf)} terms)")
                else:
                    print(f"square: exact values a(1..{E}) equal the b-file ({len(bf)} terms)")

        # 4. EXACT < n <= pymax, plain elimination mod 2^31 - 1
        k0 = max(z_exact) + 1 if z_exact else 1
        res31: dict[int, int] = {}
        top = min(N, pymax)
        if top > E:
            t0 = time.time()
            res31, stop = block_dets(top, k, pw, P31, k0)
            if stop is not None:
                errs.append(f"{name}: det = 0 mod 2^31-1 at n = {stop} (plain elimination)")
            if any((exact[n] - res31[n]) % P31 for n in range(k0, E + 1) if n in res31):
                errs.append(f"{name}: residues mod 2^31-1 disagree with the exact values")
            claimed_in = [z for z in zset if k0 <= z <= top]
            if claimed_in:
                errs.append(f"{name}: claimed zeros {claimed_in[:8]} have det != 0 mod 2^31-1")
            print(f"{name}: 4. det != 0 mod 2^31-1 for all {k0} <= n <= {top} (Python, plain elimination)"
                  f"  [{time.time() - t0:.0f}s]")
        late = [z for z in zset if z > E and str(z) in kernels and z not in badk]
        if late:
            print(f"{name}: note: claimed zeros beyond {E} with an exact kernel vector: {late[:8]}")

        # 5. full range in C
        if full:
            t0 = time.time()
            rc, cd, out = run_c(k, N, k0)
            tail = [ln for ln in out.split("\n") if ln and not ln.startswith("D ")]
            if rc != 0 or f"ALLNONZERO {k0 + 1} {N}" not in out:
                errs.append(f"{name}: C elimination did not confirm the range (rc {rc}): {tail[-2:]}")
            bad = [n for n in range(k0, E + 1) if n in cd and (exact[n] - cd[n]) % P31]
            missing = [n for n in range(k0 + 1, E + 1) if n not in cd]
            if bad or missing:
                errs.append(f"{name}: C residues disagree with exact values at {bad[:5]} / missing {missing[:5]}")
            if [z for z in zset if z > k0]:
                errs.append(f"{name}: record claims zeros above {k0}, C run found none up to {N}")
            print(f"{name}: 5. C plain elimination: {tail}  [{time.time() - t0:.0f}s]")
        else:
            print(f"{name}: 5. range {top} < n <= {N} NOT re-derived in this run (use --full)")

        # 6. own BM with another prime
        if bm_prime:
            q = int(bm_prime)
            if q != 2**61 - 1 and (q < 2 or q >= 2**40 or any(q % d == 0 for d in range(2, math.isqrt(q) + 1))):
                errs.append("--bm-prime: use 2^61-1 (Mersenne prime) or a prime below 2^40 (trial division)")
                continue
            t0 = time.time()
            sing = bm_singular_sparse(k, N, q, pw)
            if sing != zset:
                errs.append(f"{name}: own BM mod {q}: singular set differs: {sorted(sing ^ zset)[:8]}")
            print(f"{name}: 6. own BM mod {q}: singular set for n <= {N} equals the claimed zeros: {sing == zset}"
                  f"  [{time.time() - t0:.0f}s]")

    for e in errs:
        print("FAIL:", e)
    print("CHECK", "FAILED" if errs else "PASSED", f"({path})")
    return 1 if errs else 0


if __name__ == "__main__":
    raise SystemExit(main())
