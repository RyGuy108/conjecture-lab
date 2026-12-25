"""Gluing (PROOF_LOWFIELD.md, section 5):

(a) the T columns cover the triangle in every slab, and their alpha patches overlap;
(b) the P tiles cover the triangle, and the H tiles cover the corner V;
(c) alpha_0 of every P patch lies strictly inside the interval of every T column that the patch meets or touches;
(d) every tube box of X lies in every T column that it meets in positive volume (boxes at h = HX: for all h in [HX,TOP]).

Box ends are exact dyadic numbers and are compared exactly. Comparisons of alpha are in doubles with a required margin 1e-9,
far above their rounding error (< 1e-13). Usage: glue.py [folder with T, P, X [X slab ...]]
"""

import sys
from fractions import Fraction as F

import numpy as np
from recs import S, pslab, tslab, xslab
from slabs import HX, TOP

MARG = 1e-9
PHLO = F(1618033988, 10**9)
assert PHLO * PHLO < PHLO + 1  # rational lower bound of phi
out = lambda u, w: (F(u) + F(w)) * PHLO + F(u) > 1  # u phi^2 + w phi = (u+w) phi + u


def covers(tiles, lu, hu, lw, hw):
    """Do the closed boxes (uc,ur,wc,wr) cover [lu,hu]x[lw,hw] minus the outside of the triangle? Raster over all distinct ends."""
    t = np.array(tiles)
    us = np.unique(np.r_[t[:, 0] - t[:, 1], t[:, 0] + t[:, 1], lu, hu])
    ws = np.unique(np.r_[t[:, 2] - t[:, 3], t[:, 2] + t[:, 3], lw, hw])
    c = np.zeros((len(us), len(ws)), bool)
    for u, ur, w, wr in t:
        c[
            np.searchsorted(us, u - ur) : np.searchsorted(us, u + ur),
            np.searchsorted(ws, w - wr) : np.searchsorted(ws, w + wr),
        ] = True
    n = 0
    for i in range(len(us) - 1):
        for j in range(len(ws) - 1):
            if us[i] >= lu and us[i + 1] <= hu and ws[j] >= lw and ws[j + 1] <= hw:
                n += 1
                if not c[i, j] and not out(us[i], ws[j]):
                    return False
    return n > 0


def inside(b, al, gl, dv, Tc, marg, touch=False):
    """Box b=(hc,uc,wc,hr,ur,wr), alpha=al+gl.(x-c)/r +- dv. Returns the least distance to the ends of the intervals of all
    columns that meet the box in a set of positive volume (these closed columns already cover the part of the box over the
    triangle, PROOF_LOWFIELD.md, section 5); for degenerate boxes, and with touch=True, of all columns that touch it."""
    c = np.array(b[:3])
    r = np.array(b[3:6])
    C = Tc[:, [0, 2, 4]]
    Q = Tc[:, [1, 3, 5]]
    I_ = np.maximum(C - Q, c - r)
    J = np.minimum(C + Q, c + r)
    s = ((J > I_) if (r > 1e-12).all() and not touch else (J >= I_)).all(1)
    assert s.any()
    C, Q, I_, J, g, lo, hi = C[s], Q[s], I_[s], J[s], Tc[s, 6:9], Tc[s, 9], Tc[s, 10]
    m = (I_ + J) / 2
    h = (J - I_) / 2
    gt = g / Q
    gp = np.divide(gl, r, out=np.zeros(3), where=r > 0)
    d = al + ((m - c) * gp).sum(1) - ((m - C) * gt).sum(1)
    sp = (np.abs(gt - gp) * h).sum(1) + dv
    return min((hi - d - sp).min(), (d - sp - lo).min()), s.sum()


def main(base=None, xs=None):
    Ts = []
    for k, (a, b, *_) in enumerate(S["T"]):
        C, A = tslab(k, base)
        assert (C[:, 0] - C[:, 1] == float(a)).all() and (C[:, 0] + C[:, 1] == float(b)).all()
        assert covers(C[:, 2:6], 0, 49 / 128, 0, 5 / 8), ("T cover", k)
        for c, al in zip(C, A):
            al = [(F(x), F(q)) for x, q in al]
            assert (
                al
                and all(x + q >= y - p for (x, q), (y, p) in zip(al, al[1:]))
                and F(c[9]) >= al[0][0] - al[0][1]
                and F(c[10]) <= al[-1][0] + al[-1][1]
                and c[9] < c[10]
            )
        Ts.append(C)
    Ta = np.concatenate(Ts)
    print(f"T: slabs {len(Ts)} columns {len(Ta)} cover the triangle, patches overlap; h range {S['T'][0][0]} {S['T'][-1][1]}")
    w = 9
    n = 0
    np_ = 0
    for k, (a, b, mode, VA) in enumerate(S["P"]):
        Q, f = pslab(k, base)
        lo, hi = (-float(b), float(b)) if mode == "z" else (float(a), float(b))
        assert (
            (Q[:, 0] - Q[:, 1] == lo).all()
            and (Q[:, 0] + Q[:, 1] == hi).all()
            and f[0] - f[1] == lo
            and f[0] + f[1] == hi
        )
        t = np.c_[Q[:, 2], Q[:, 3] / 1.5, Q[:, 4], Q[:, 5] / 1.5]
        assert (t[:, 1] * 1.5 == Q[:, 3]).all() and (t[:, 3] * 1.5 == Q[:, 5]).all()
        H = Q[:, 6] == 1
        VA = float(VA)
        assert (
            covers(t, 0, 49 / 128, 0, 5 / 8)
            and covers(t[H], 49 / 128 - VA, 49 / 128, 0, VA)
            and (t[H][:, 0] - t[H][:, 1] >= 49 / 128 - VA).all()
            and (t[H][:, 2] + t[H][:, 3] <= VA).all()
        )
        e3 = [(x[0] - x[1] <= f[2] and x[0] + x[1] >= f[3] and x[2] - x[3] <= 0) for x in t[H]]
        assert any(e3)
        for q in Q:
            d, m = inside((q[0], q[2], q[4], q[1], q[3], q[5]), q[7], q[8:11], q[11], Ta, MARG, True)
            w = min(w, d)
            n += m
            np_ += 1
        d, m = inside((f[0], (f[2] + f[3]) / 2, 0.0, f[1], 1e-15, 0.0), f[4], np.array([f[5], 0, 0]), f[6], Ta, MARG)
        w = min(w, d)
        n += m
    print(f"P: slabs {len(S['P'])} patches {np_} cover; pairs with T columns {n}, distance of alpha_0 from the ends >= {w:.6f}")
    assert w > MARG
    # used in Lemma L7: at h = 0 the point alpha = 4|e| lies in the interval of every T column of the first slab, and
    # alpha_0 > 1 everywhere on the P patches
    w0 = 9
    for c in Ts[0]:
        e = np.hypot(1, np.hypot(c[2], c[4]))
        r2 = c[3] ** 2 + c[5] ** 2
        mid = (c[9] + c[10]) / 2 - c[6]
        d = abs(4 * e - mid) + abs(4 * c[2] * c[3] / e - c[7]) + abs(4 * c[4] * c[5] / e - c[8]) + 2 * r2
        w0 = min(w0, (c[10] - c[9]) / 2 - d)  # 4|e| is linear up to 2|de|^2
    amin = min((q[7] - abs(q[8:11]).sum() - q[11]) for k in range(len(S["P"])) for q in pslab(k, base)[0])
    print(f"h=0: 4|e| inside the T intervals by {w0:.6f}; least alpha_0 {amin:.6f}")
    assert w0 > MARG and amin > 1
    w = 9
    n = 0
    nb = 0
    xs = list(range(len(S["X"]))) if xs is None else xs
    for k in xs:
        a, b, mode, _ = S["X"][k]
        hd, o, lam = xslab(k, base)
        assert hd[0] == float(a) and hd[1] == float(b) and (hd[2] == (0.0036 if mode == "cut" else 0))
        X = o["T"]
        T = Ta[(Ta[:, 0] - Ta[:, 1] <= float(b)) & (Ta[:, 0] + Ta[:, 1] >= float(a))]
        if mode == "cut":
            T = Ta[Ta[:, 0] + Ta[:, 1] > float(HX)]
            c, r = (float(HX) + float(TOP)) / 2, (float(TOP) - float(HX)) / 2
            assert c - r == float(HX) and c + r == float(TOP)
        ws = 9
        for q in X:
            h, hr = (q[0], q[4]) if mode != "cut" else (c, r)
            if mode == "cut" and q[0] + q[4] < float(HX):
                continue
            d, m = inside((h, q[1], q[2], hr, q[5], q[6]), q[3], np.zeros(3), q[7], T, MARG)
            ws = min(ws, d)
            n += m
        w = min(w, ws)
        nb += len(X)
        if ws <= MARG:
            print("X slab", k, "NOT covered", ws)
    print(f"X: slabs {len(xs)} tube boxes {nb} pairs {n}, distance from the ends of the T intervals >= {w:.6f}")
    assert w > MARG
    print("GLUE OK")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None, [int(k) for k in sys.argv[2:]] or None)
