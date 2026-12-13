"""Digit sum of F_n = 2^(2^n) + 1 without building the full decimal string (OEIS A108301).

    python chunked.py N {A,B} [OUT.json]     # tools venv: needs gmpy2 (and numpy for A)

For n = 33 the decimal string of F_n has 2.6e9 digits; GMP's mpz_get_str and CPython's str
build it whole and need about 10 GB. Here F_n is cut into decimal blocks from the bottom up,
each block is split recursively, and only leaves of a few thousand digits are ever written
out as text. Peak memory is about three copies of F_n (one big division at a time).

Two methods with different splitting arithmetic and different leaf conversion:

A  top blocks of 2^(n-6) digits (2^27 at n = 33) peeled with gmpy2 divmod by 10^(2^(n-6));
   inside a block, divmod by 10^(2^j) down to leaves of 2^16 digits; leaves converted by GMP
   (gmpy2.digits) and counted with numpy.
B  top blocks of 6144 * 2^(n-18) digits (2^15 at n = 33); every split x = q*10^k + r is done as
   y = x >> k, (q, t) = divmod(y, 5^k), r = t*2^k + (x mod 2^k), i.e. division by an odd
   power of five; leaves of 6144 digits converted by CPython's own int -> str (not GMP) and
   counted with bytes.count.

Both report, besides a(n): the digit count, the histogram of digits 0..9, the sums of digits
in each position class mod 12 (position counted from the right, from 0), and the first and
last 40 digits, plus run time and peak resident memory (VmHWM). `invariants` checks these
exactly against F_n: sum(class_sums[c] * 10^c) == F_n mod (10^12 - 1) (this also gives
a(n) == F_n mod 9), last 40 digits == F_n mod 10^40, and the digit count and first 40 digits
against MPFR (correctly rounded log10 2, with a margin check). This is search-side evidence,
not verify.py: it imports gmpy2, numpy and MPFR.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import gmpy2
from gmpy2 import mpz

HEAD = 64
TAIL = 40


def vm(key: str) -> int:
    """VmHWM / VmRSS of this process in MiB."""
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith(key):
                return int(line.split()[1]) // 1024
    return -1


class Acc:
    """Accumulates digit statistics over padded leaves (strings of fixed length)."""

    def __init__(self) -> None:
        self.hist = [0] * 10
        self.cls = [0] * 12
        self.top = -1  # highest position holding a nonzero digit
        self.heads: dict[int, str] = {}  # leaf offset -> first HEAD chars of padded leaf
        self.tail = ""
        self.padded = 0  # total digits processed, leading zero padding included
        self.leaves = 0

    def note(self, s: str, off: int) -> None:
        """Bookkeeping common to both methods: s is the padded leaf, off its lowest position."""
        self.padded += len(s)
        self.width = len(s)  # every leaf of a run has the same width
        self.leaves += 1
        st = s.lstrip("0")
        if st:
            if off + len(st) - 1 > self.top:
                self.top = off + len(st) - 1
                self.tophead, self.topoff = st[:HEAD], off
            self.heads[off] = s[:HEAD]
        if off == 0:
            self.tail = s[-TAIL:]

    def result(self) -> dict:
        D = self.top + 1
        hist = list(self.hist)
        hist[0] -= self.padded - D  # drop the leading zero padding
        assert hist[0] >= 0 and sum(hist) == D
        a = sum(d * c for d, c in enumerate(hist))
        assert a == sum(self.cls)
        # first digits: the top nonzero leaf, then the leaves below it (absent = all zeros)
        head = ""
        if self.heads:
            o = self.topoff
            head = self.tophead
            while len(head) < TAIL and o - self.width >= 0:
                o -= self.width
                head += self.heads.get(o, "0" * HEAD)
        return {"digits": D, "a": a, "hist": hist, "class12": list(self.cls),
                "head": head[:TAIL], "tail": self.tail, "leaves": self.leaves}


# ---------------------------------------------------------------- method A
def method_a(n: int, leaf_j: int = 16) -> dict:
    import numpy as np

    acc = Acc()
    # top blocks of 2^(n-6) digits, about 1/19 of the digit count (2^27 at n = 33), so each
    # top division has a short divisor; memory scales like 2^n
    J = max(leaf_j, n - 6)
    P = [mpz(10)]
    for _ in range(J):
        P.append(P[-1] * P[-1])  # P[j] = 10^(2^j)
    PK = P[J]

    def leaf(x: mpz, j: int, off: int) -> None:
        width = 1 << j
        s = gmpy2.digits(x)
        if len(s) > width or s.startswith("-"):
            raise AssertionError(f"leaf overflow at {off}")
        s = s.zfill(width)
        acc.note(s, off)
        arr = np.frombuffer(s.encode(), dtype=np.uint8) - np.uint8(48)
        if int(arr.max()) > 9:
            raise AssertionError("non-digit")
        h = np.bincount(arr, minlength=10)
        for d in range(10):
            acc.hist[d] += int(h[d])
        rev = arr[::-1].astype(np.int64)
        p = (-width) % 12
        if p:
            rev = np.concatenate([rev, np.zeros(p, dtype=np.int64)])
        cs = rev.reshape(-1, 12).sum(axis=0)
        for c in range(12):
            acc.cls[(off + c) % 12] += int(cs[c])

    def rec(h: list, j: int, off: int) -> None:
        x = h.pop()
        if j <= leaf_j:
            leaf(x, j, off)
            return
        q, r = divmod(x, P[j - 1])
        del x
        hr, hq = [r], [q]
        del q, r
        rec(hr, j - 1, off)
        rec(hq, j - 1, off + (1 << (j - 1)))

    x = (mpz(1) << (1 << n)) + 1
    off = 0
    while x != 0:
        q, r = divmod(x, PK)
        x = q
        del q
        h = [r]
        del r
        rec(h, J, off)
        off += 1 << J
    return acc.result()


# ---------------------------------------------------------------- method B
def method_b(n: int, L: int = 6144) -> dict:
    assert L % 12 == 0
    acc = Acc()
    J = max(0, n - 18)  # top blocks of L * 2^(n-18) digits, about 1/13 of the digit count
    T = [mpz(5) ** L]
    for _ in range(J):
        T.append(T[-1] * T[-1])  # T[j] = 5^(L * 2^j)
    digs = [bytes([48 + d]) for d in range(10)]

    def leaf(x: mpz, off: int) -> None:
        s = str(int(x))  # CPython int -> str (longobject.c), not GMP
        if len(s) > L or s.startswith("-"):
            raise AssertionError(f"leaf overflow at {off}")
        s = s.zfill(L)
        acc.note(s, off)
        rb = s.encode()[::-1]
        cnt = [rb.count(digs[d]) for d in range(10)]
        if sum(cnt) != L:
            raise AssertionError("non-digit")
        for d in range(10):
            acc.hist[d] += cnt[d]
        for c in range(12):  # off is a multiple of L, hence of 12
            sub = rb[c::12]
            acc.cls[c] += sum(d * sub.count(digs[d]) for d in range(1, 10))

    def split(x: mpz, j: int) -> tuple[mpz, mpz]:
        """x = q * 10^k + r, k = L * 2^j, via division by 5^k."""
        k = L << j
        lo = gmpy2.f_mod_2exp(x, k)
        y = x >> k
        del x
        q, t = gmpy2.f_divmod(y, T[j])
        del y
        return q, (t << k) + lo

    def rec(h: list, j: int, off: int) -> None:
        x = h.pop()
        if j == 0:
            leaf(x, off)
            return
        q, r = split(x, j - 1)
        del x
        hr, hq = [r], [q]
        del q, r
        rec(hr, j - 1, off)
        rec(hq, j - 1, off + (L << (j - 1)))

    hx = [(mpz(1) << (1 << n)) + 1]
    off = 0
    while hx[0] != 0:
        q, r = split(hx.pop(), J)
        hx.append(q)
        del q
        h = [r]
        del r
        rec(h, J, off)
        off += L << J
    return acc.result()


# ---------------------------------------------------------------- exact invariants
def invariants(n: int, res: dict) -> dict:
    """Exact checks of a method's output against F_n (and MPFR for the top digits)."""
    N = 1 << n
    out = {}
    M = 10**12 - 1
    out["class12_mod_1e12m1"] = sum(c * 10**k for k, c in enumerate(res["class12"])) % M == (
        pow(2, N, M) + 1) % M
    out["a_mod_9"] = res["a"] % 9 == (pow(2, N, 9) + 1) % 9
    out["a_eq_class_sum"] = res["a"] == sum(res["class12"])
    out["a_eq_hist"] = res["a"] == sum(d * c for d, c in enumerate(res["hist"]))
    out["digits_eq_hist"] = res["digits"] == sum(res["hist"])
    t = min(TAIL, res["digits"])
    out["tail_mod_1e40"] = res["tail"][-t:] == str((pow(2, N, 10**TAIL) + 1) % 10**t).zfill(t)
    # MPFR: log10(2^N) = N*log10(2), correctly rounded at 512 bits; certify floor/digits by margin.
    ctx = gmpy2.get_context()
    ctx.precision = 512
    lg = gmpy2.mpfr(N) * gmpy2.log10(gmpy2.mpfr(2))  # N exact; two roundings, rel err < 2^-510
    D = int(gmpy2.floor(lg)) + 1
    frac = lg - gmpy2.floor(lg)
    margin_ok = gmpy2.mpfr("1e-100") < frac < 1 - gmpy2.mpfr("1e-100")
    out["digits_mpfr"] = margin_ok and D == res["digits"]
    if res["digits"] > TAIL:
        v = gmpy2.exp10(frac + (TAIL - 1))
        lead = int(gmpy2.floor(v))
        far = gmpy2.mpfr("1e-60") < v - lead < 1 - gmpy2.mpfr("1e-60")
        out["head_mpfr"] = far and str(lead) == res["head"]
    return out


def smallest_factor(m: int) -> int:
    if m % 2 == 0:
        return 2
    f = 3
    while f * f <= m:
        if m % f == 0:
            return f
        f += 2
    return m


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    n, meth = int(args[0]), args[1]
    out = Path(args[2]) if len(args) > 2 else None
    sys.set_int_max_str_digits(0)
    t0 = time.time()
    res = (method_a if meth == "A" else method_b)(n)
    res["seconds"] = round(time.time() - t0, 1)
    res["peak_mib"] = vm("VmHWM")
    res["n"] = n
    res["method"] = meth
    f = smallest_factor(res["a"])
    res["prime"] = f == res["a"]
    res["factor"] = f
    res["gmp"] = gmpy2.mp_version()
    res["gmpy2"] = gmpy2.version()
    res["invariants"] = inv = invariants(n, res)
    res["invariants_ok"] = all(inv.values())
    line = json.dumps(res)
    print(line, flush=True)
    if out is not None:
        with out.open("a") as fh:
            fh.write(line + "\n")
    return 0 if res["invariants_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
