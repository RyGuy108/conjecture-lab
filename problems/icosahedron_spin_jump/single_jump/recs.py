"""Readers for the records of t.cpp, p.cpp and x.cpp.

All box data are dyadic numbers stored exactly in doubles; the bisection arithmetic below is exact (asserted). `base` is the
folder with the subfolders T, P, X; the default records/ holds T and P only (run.py makes X, 20 MB, in its work folder).
"""

import gzip
import os
import struct

import numpy as np
from slabs import S  # noqa: F401  (used by the scripts that import this one)

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "records")


def xslab(k, base=None):
    """Replays the bisection of X slab k. Returns the header, {code: array of boxes (c0..c3,r0..r3)}, and lam (n,12) for
    the 'O' boxes. Asserts that the record is a complete tree."""
    b = gzip.open(f"{base or R}/X/{k}.bin.gz").read()
    h0, h1, cut, dT, nc, n1, n2 = struct.unpack("4d3q", b[:56])
    code = b[56 : 56 + nc]
    raw = np.frombuffer(b[56 + nc :], np.uint8)
    assert len(raw) == 2 * n1 + 4 * n2 and n1 % 12 == 0 and n2 % 12 == 0

    def dec(raw, n, by):
        x = sum(raw[n * j : n * (j + 1)].astype(np.int64) << (8 * j) for j in range(by))
        x = np.where(x >= 1 << (8 * by - 1), x - (1 << (8 * by)), x)
        return x.reshape(12, n // 12).T

    l16, l32 = dec(raw[: 2 * n1], n1, 2) / 2.0**10, dec(raw[2 * n1 :], n2, 4) / 2.0**20
    U, W = 49 / 128, 5 / 8
    hc, hr = (h0 + h1) / 2, (h1 - h0) / 2
    st = [
        (hc, U / 8 * (2 * a + 1), W / 8 * (2 * c + 1), 0.375 * (2 * j + 1), hr, U / 8, W / 8, 0.375)
        for a in range(4)
        for c in range(4)
        for j in range(12)
    ]
    out = {c: [] for c in b"SATOQ"}
    for c in code:
        x = st.pop()
        if c in out:
            out[c].append(x)
        else:
            d = c - 48
            assert 0 <= d < 4
            r = x[4 + d] / 2
            lo = list(x)
            lo[4 + d] = r
            hi = list(lo)
            lo[d] = x[d] - r
            hi[d] = x[d] + r
            assert hi[d] - lo[d] == 2 * r and (hi[d] - r) - x[d] == 0
            st.append(tuple(lo))
            st.append(tuple(hi))
    assert not st
    out = {chr(c): np.array(v, float).reshape(-1, 8) for c, v in out.items()}
    assert len(out["O"]) == len(l16) and len(out["Q"]) == len(l32)
    out["O"] = np.concatenate([out["O"], out.pop("Q")])
    lam = np.concatenate([l16, l32])
    for v in out.values():  # exactness: every coordinate is an integer multiple of 2^-46 below 2^4
        s = v * 2.0**46
        assert (s == np.round(s)).all()
    return (h0, h1, cut, dT), out, lam


def tslab(k, base=None):
    C, A, n = [], [], []
    for l in gzip.open(f"{base or R}/T/{k}.txt.gz", "rt"):
        t = l.split()
        if t[0] == "C":
            C.append(list(map(float, t[1:12])))
            A.append([])
            n.append(int(t[12]))
        elif t[0] == "A":
            A[-1].append((float(t[1]), float(t[2])))
        else:
            assert t[0] == "END" and int(t[1]) == len(C) and n == [len(x) for x in A]
    assert t[0] == "END"
    return np.array(C), A  # hc hr uc ur wc wr gh gu gw lo hi


def pslab(k, base=None):
    Pn = []
    F = None
    for l in gzip.open(f"{base or R}/P/{k}.txt.gz", "rt"):
        t = l.split()
        if t[0] == "F":
            F = list(map(float, t[1:]))
        elif t[0] == "P":
            Pn.append(list(map(float, t[1:])))
        else:
            assert t[0] == "END" and int(t[1]) == len(Pn)
    assert t[0] == "END"
    return np.array(Pn), F  # hc hr uc ur wc wr H a gh gu gw dev ;  F: hc hr u3lo u3hi a gh dev
