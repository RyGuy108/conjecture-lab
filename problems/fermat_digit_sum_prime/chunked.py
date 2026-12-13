"""Digit sum of F_n = 2^(2^n) + 1 without building the full decimal string (OEIS A108301).

    python chunked.py N {A,B} [OUT.json]     # tools venv: needs gmpy2 (and numpy for A)
    python chunked.py N {A,B} OUT.json split SPOOL_DIR   # never builds F_n (used for n = 34)
    python chunked.py N {A,B} OUT.json split3 WORK_DIR   # three parts, resumable (n = 35)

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
def engine_a(acc: Acc, J: int, leaf_j: int = 16):
    """Method A's block machinery: returns peel(x, off, nblocks) which cuts x into decimal
    blocks of 2^J digits from the bottom (gmpy2 divmod by 10^(2^J)), splits each block by
    divmod with 10^(2^j) down to leaves of 2^leaf_j digits (GMP gmpy2.digits, numpy counts).
    With nblocks=None it stops when the rest is 0; otherwise it peels exactly nblocks blocks
    (leading zero blocks included) and returns the rest (the part above them)."""
    import numpy as np

    J = max(J, leaf_j)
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

    def peel(hx: list, off: int, nblocks: int | None = None) -> mpz:
        """hx = [x] (the list is emptied so the caller holds no reference)."""
        x = hx.pop()
        i = 0
        while (x != 0) if nblocks is None else (i < nblocks):
            q, r = divmod(x, PK)
            x = q
            del q
            h = [r]
            del r
            rec(h, J, off)
            off += 1 << J
            i += 1
        return x

    peel.block = 1 << J
    return peel


def method_a(n: int, leaf_j: int = 16) -> dict:
    acc = Acc()
    # top blocks of 2^(n-6) digits, about 1/19 of the digit count (2^27 at n = 33), so each
    # top division has a short divisor; memory scales like 2^n
    peel = engine_a(acc, n - 6, leaf_j)
    peel([(mpz(1) << (1 << n)) + 1], 0)
    return acc.result()


# ---------------------------------------------------------------- method B
def engine_b(acc: Acc, J: int, L: int = 6144):
    """Method B's block machinery: peel(hx, off, nblocks) cuts x into blocks of L * 2^J digits
    from the bottom; every split x = q*10^k + r is done as y = x >> k, (q, t) = divmod(y, 5^k),
    r = t*2^k + (x mod 2^k); leaves of L digits by CPython int -> str, bytes.count."""
    assert L % 12 == 0
    sys.set_int_max_str_digits(0)  # leaves use CPython int -> str
    J = max(0, J)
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

    def peel(hx: list, off: int, nblocks: int | None = None) -> mpz:
        if off % L:
            raise AssertionError("offset must be a multiple of the leaf size")
        i = 0
        while (hx[0] != 0) if nblocks is None else (i < nblocks):
            q, r = split(hx.pop(), J)
            hx.append(q)
            del q
            h = [r]
            del r
            rec(h, J, off)
            off += L << J
            i += 1
        return hx.pop()

    peel.block = L << J
    return peel


def method_b(n: int, L: int = 6144) -> dict:
    acc = Acc()
    # top blocks of L * 2^(n-18) digits, about 1/13 of the digit count
    peel = engine_b(acc, n - 18, L)
    peel([(mpz(1) << (1 << n)) + 1], 0)
    return acc.result()


# ---------------------------------------------------------------- split without F_n (n = 34)
def power_quotient_spool(a: int, d: mpz, s: int, path: Path) -> tuple[mpz, int]:
    """Long division of the implicit power 2^a by d (odd, > 1) in quotient chunks of s bits.

    2^a itself is never built: with a = a0 + m*s, 2^a0 < d, the remainder starts at 2^a0 and
    each step is (q_i, R) = divmod(R << s, d), q_i < 2^s. The chunks q_0 .. q_{m-1} (most
    significant first) are written to `path` as s/8-byte big-endian words, so the file is
    floor(2^a / d) in big-endian bytes. Returns (2^a mod d, m)."""
    assert s % 8 == 0 and d > 1 and d % 2 == 1
    db = d.bit_length()
    m = max(0, -(-(a - (db - 1)) // s))
    a0 = a - m * s
    assert a0 >= 0 and (mpz(1) << a0) < d
    R = mpz(1) << a0
    nb = s // 8
    with path.open("wb") as fh:
        for _ in range(m):
            y = R << s
            del R
            q, R = gmpy2.f_divmod(y, d)
            del y
            if q.bit_length() > s or q < 0:
                raise AssertionError("quotient chunk overflow")
            fh.write(int(q).to_bytes(nb, "big"))
            del q
    return R, m


def load_spool(path: Path, piece: int = 1 << 24) -> mpz:
    """The number stored big-endian in path. Leading zero bytes (the three-part split's top
    spool starts with whole zero chunks) are skipped before reading, and the bytes go
    straight to an mpz, so at most the significant bytes and one mpz are live."""
    size = path.stat().st_size
    with path.open("rb") as fh:
        start = 0
        while start < size:
            buf = fh.read(min(piece, size - start))
            nz = len(buf) - len(buf.lstrip(b"\0"))
            del buf
            start += nz
            if nz < piece:
                break
        fh.seek(start)
        b = fh.read()
    y = mpz.from_bytes(b, "big")
    del b
    return y


def method_split(n: int, meth: str, spool_dir: Path) -> dict:
    """F_n = H * 10^k + L without building F_n: with E = 2^n,
    L = 2^k * (2^(E-k) mod 5^k) + 1 and H = floor(2^(E-k) / 5^k) (since 10^k = 2^k 5^k and
    2^E = 2^k * 2^(E-k)); both come from one long division of the implicit power 2^(E-k) by
    5^k (power_quotient_spool). L (exactly k digits, leading zeros included) is processed first
    with method A or B's block machinery, then H is reloaded from the spool file and processed
    at offset k. Block size, split point k and chunk size differ between A and B:
      A: blocks of 2^(n-7) digits, k = 19 * 2^(n-7), chunks of 2^(n-5) bits;
      B: blocks of 6144 * 2^(n-19) digits, k = 13 blocks, chunks of 3 * 2^(n-7) bits.
    (B first used 3 * 2^(n-6)-bit chunks; peak memory 758 MiB at n = 31 extrapolated above
    6 GB at n = 34, so the chunk was halved: the division's FFT scratch grows with the chunk.)"""
    acc = Acc()
    E = 1 << n
    if meth == "A":
        peel = engine_a(acc, n - 7)
        k = 19 * peel.block
        s = 1 << (n - 5)
    else:
        peel = engine_b(acc, n - 19)
        k = 13 * peel.block
        s = 3 << (n - 7)
    s = max(s, 64)
    stats = {"split_k": k, "chunk_bits": s}
    t0 = time.time()
    d = mpz(5) ** k
    spool = spool_dir / f"H_{n}_{meth}.bin"
    R, m = power_quotient_spool(E - k, d, s, spool)
    del d
    stats["chunks"] = m
    stats["t_division"] = round(time.time() - t0, 1)
    stats["mib_after_division"] = vm("VmHWM")
    low = [(R << k) + 1]
    del R
    rest = peel(low, 0, k // peel.block)
    if rest != 0:
        raise AssertionError("low part has more than k digits")
    del rest, low
    stats["mib_after_low"] = vm("VmHWM")
    hh = [load_spool(spool)]
    spool.unlink()
    peel(hh, k)
    res = acc.result()
    res["split"] = stats
    return res


# ---------------------------------------------------------------- three-part split (n = 35)
def read_bits(fh, nb: int, lo: int, hi: int) -> mpz:
    """Bits [lo, hi) of the number stored big-endian in the open file fh (nb bytes)."""
    hi = min(hi, 8 * nb)
    if lo >= hi:
        return mpz(0)
    b0 = nb - 1 - (hi - 1) // 8  # first byte (big-endian) holding bit hi-1
    b1 = nb - 1 - lo // 8  # last byte holding bit lo
    fh.seek(b0)
    raw = fh.read(b1 - b0 + 1)
    v = mpz.from_bytes(raw, "big")
    del raw
    return gmpy2.f_mod_2exp(v >> (lo % 8), hi - lo)


def stream_split_spool(src: Path, k: int, d: mpz, s: int, dst: Path) -> tuple[mpz, int]:
    """x = the number in src (big-endian bytes). Splits x = q * 10^k + r with d = 5^k, as in
    method B's split: y = x >> k, (q, t) = divmod(y, 5^k), r = t * 2^k + (x mod 2^k).
    x is never loaded: y is read from the file top-down in s-bit chunks (long division with a
    remainder < d, like power_quotient_spool), and the quotient chunks (most significant
    first, s/8-byte big-endian words) are written to dst. Returns (r, number of chunks)."""
    assert s % 8 == 0 and d > 1 and d % 2 == 1 and d.bit_length() > s
    nb = src.stat().st_size
    ny = max(0, 8 * nb - k)
    m = -(-ny // s)
    wb = s // 8
    R = mpz(0)
    with src.open("rb") as fh, dst.open("wb") as out:
        low = read_bits(fh, nb, 0, k)
        for i in range(m):
            lo = (m - 1 - i) * s + k
            c = read_bits(fh, nb, lo, lo + s)
            # (R * 2^s + c) = q * d + (R' + c) with c < 2^s < d: divide R * 2^s first and
            # add c afterwards (at most one correction), so that no third copy of the
            # remainder is live next to GMP's division scratch
            y = R << s
            del R
            q, R = gmpy2.f_divmod(y, d)
            del y
            R = R + c
            del c
            if R >= d:
                R = R - d
                q = q + 1
            if q.bit_length() > s or q < 0:
                raise AssertionError("quotient chunk overflow")
            out.write(q.to_bytes(wb, "big"))
            del q
    r = (R << k) + low
    return r, m


def _save(path: Path, obj) -> None:
    import pickle

    tmp = path.with_name(path.name + ".tmp")
    with tmp.open("wb") as fh:
        pickle.dump(obj, fh, protocol=pickle.HIGHEST_PROTOCOL)
    tmp.replace(path)


def _load(path: Path):
    import pickle

    with path.open("rb") as fh:
        return pickle.load(fh)


def _save_mpz(path: Path, x: mpz) -> None:
    tmp = path.with_name(path.name + ".tmp")
    b = gmpy2.to_binary(x)
    tmp.write_bytes(b)
    del b
    tmp.replace(path)


def _load_mpz(path: Path) -> mpz:
    b = path.read_bytes()
    x = gmpy2.from_binary(b)
    del b
    return x


def split3_params(n: int, meth: str):
    """Block engine, the two cut points (in blocks) and the chunk size of each method.
      A: blocks of 2^(n-7) digits, cuts after 13 and 26 blocks (of about 38.5),
         chunks of 2^(n-6) bits;
      B: blocks of 6144 * 2^(n-19) digits, cuts after 9 and 17 blocks (of about 25.7),
         chunks of 3 * 2^(n-8) bits."""
    if meth == "A":
        return (lambda acc: engine_a(acc, n - 7)), (13, 26), max(64, 1 << (n - 6))
    return (lambda acc: engine_b(acc, n - 19)), (9, 17), max(64, (3 << max(0, n - 8)) // 8 * 8)


def method_split3(n: int, meth: str, work: Path) -> dict:
    """F_n = H * 10^k2 + M * 10^k1 + L without building F_n or any number larger than about a
    third of it (for n = 35, where the two-part split would need about 7.6 GB):
      1. long division of the implicit power 2^(E-k1) by 5^k1 (power_quotient_spool):
         Q1 = floor(F_n / 10^k1) = floor(2^(E-k1) / 5^k1) is spooled to disk and
         L = 2^k1 * (2^(E-k1) mod 5^k1) + 1 (exactly k1 digits);
      2. L is processed (block machinery of method A or B) at offset 0;
      3. Q1 is split as Q1 = H * 10^(k2-k1) + M by a streamed long division of Q1 >> (k2-k1)
         (read from the spool file) by 5^(k2-k1) (stream_split_spool); H is spooled;
      4. M (exactly k2-k1 digits) is processed at offset k1, then H at offset k2.
    Every stage leaves its outputs (spool files, the next piece, the pickled accumulator) in
    `work`, so an interrupted run resumes after the last finished stage."""
    work.mkdir(parents=True, exist_ok=True)
    state_p = work / "state.pkl"
    mk_engine, cuts, s = split3_params(n, meth)
    acc = Acc()
    peel = mk_engine(acc)
    blk = peel.block
    k1, k2 = cuts[0] * blk, cuts[1] * blk
    if state_p.exists():
        st = _load(state_p)
        if (st["n"], st["meth"]) != (n, meth):
            raise AssertionError("work directory belongs to another run")
        acc.__dict__.update(st["acc"])
    else:
        st = {"n": n, "meth": meth, "done": [], "stats": {"k1": k1, "k2": k2, "chunk_bits": s}}
    stats = st["stats"]

    def checkpoint(stage: str, t0: float) -> None:
        stats[stage] = {"seconds": round(time.time() - t0, 1), "peak_mib": vm("VmHWM"),
                        "peak_virtual_mib": vm("VmPeak")}
        st["done"].append(stage)
        st["acc"] = dict(acc.__dict__)
        _save(state_p, st)

    q1, q2 = work / "Q1.bin", work / "Q2.bin"
    p0, p1 = work / "P0.bin", work / "P1.bin"
    E = 1 << n
    if "div1" not in st["done"]:
        t0 = time.time()
        d = mpz(5) ** k1
        R, m = power_quotient_spool(E - k1, d, s, q1)
        del d
        stats["div1_chunks"] = m
        x = (R << k1) + 1
        del R
        _save_mpz(p0, x)
        del x
        checkpoint("div1", t0)
    if "low" not in st["done"]:
        t0 = time.time()
        h = [_load_mpz(p0)]
        rest = peel(h, 0, cuts[0])
        if rest != 0:
            raise AssertionError("low part has more than k1 digits")
        del rest, h
        checkpoint("low", t0)
        p0.unlink()
    if "div2" not in st["done"]:
        t0 = time.time()
        d = mpz(5) ** (k2 - k1)
        x, m = stream_split_spool(q1, k2 - k1, d, s, q2)
        del d
        stats["div2_chunks"] = m
        _save_mpz(p1, x)
        del x
        checkpoint("div2", t0)
        q1.unlink()
    if "mid" not in st["done"]:
        t0 = time.time()
        h = [_load_mpz(p1)]
        rest = peel(h, k1, cuts[1] - cuts[0])
        if rest != 0:
            raise AssertionError("middle part has more than k2-k1 digits")
        del rest, h
        checkpoint("mid", t0)
        p1.unlink()
    if "high" not in st["done"]:
        t0 = time.time()
        h = [load_spool(q2)]
        peel(h, k2)
        checkpoint("high", t0)
        q2.unlink()
    res = acc.result()
    res["split3"] = stats
    return res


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
    if len(args) > 3 and args[3] == "split":
        spool_dir = Path(args[4]) if len(args) > 4 else Path(".")
        res = method_split(n, meth, spool_dir)
        meth = meth + "-split"
    elif len(args) > 3 and args[3] == "split3":
        res = method_split3(n, meth, Path(args[4]))
        meth = meth + "-split3"
    else:
        res = (method_a if meth == "A" else method_b)(n)
    res["seconds"] = round(time.time() - t0, 1)
    res["peak_mib"] = vm("VmHWM")
    res["peak_virtual_mib"] = vm("VmPeak")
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
