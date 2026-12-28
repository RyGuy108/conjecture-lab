"""Referee's own checks for problems/tournament_singular_values (written independently; imports nothing from the folder).

Part I   exhaustive: all labelled tournaments n <= 7 (exact characteristic polynomials of M M^T, int64, cross-checked with sympy),
         n = 8 through all one-vertex extensions of the 456 classes of order 7.
Part II  every numbered formula of PROOF.md from the definitions.
Part III random / hill-climbing for larger n.
"""

from __future__ import annotations

import itertools
import math
import random
import sys
import time
from fractions import Fraction

import mpmath as mp
import numpy as np
import sympy as sp

T0 = time.time()
FAILS: list[str] = []


def report(name: str, ok: bool, detail: str = "") -> None:
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""), flush=True)
    if not ok:
        FAILS.append(name)


# ---------------------------------------------------------------- basics
def pair_list(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]


def mats_from_codes(codes, n):
    """bit b of the code = 1: i -> j for the b-th pair i < j (forward); 0: j -> i (back arc)."""
    m = np.zeros((len(codes), n, n), dtype=np.int64)
    for b, (i, j) in enumerate(pair_list(n)):
        bit = (codes >> b) & 1
        m[:, i, j] = bit
        m[:, j, i] = 1 - bit
    return m


def codes_from_mats(m):
    n = m.shape[1]
    c = np.zeros(len(m), dtype=np.int64)
    for b, (i, j) in enumerate(pair_list(n)):
        c |= m[:, i, j].astype(np.int64) << b
    return c


def esym_batch(m):
    """e_0..e_n of the eigenvalues of M M^T: power sums by matrix powers, then Newton's identities (exact, int64)."""
    n = m.shape[1]
    a = m @ m.transpose(0, 2, 1)
    cnt = len(m)
    p = np.zeros((cnt, n + 1), dtype=np.int64)
    b = a.copy()
    for k in range(1, n + 1):
        p[:, k] = np.trace(b, axis1=1, axis2=2)
        if k < n:
            b = b @ a
    assert np.abs(p).max() < 2**45
    e = np.zeros((cnt, n + 1), dtype=np.int64)
    e[:, 0] = 1
    for k in range(1, n + 1):
        acc = np.zeros(cnt, dtype=np.int64)
        for i in range(1, k + 1):
            acc += (1 if i % 2 else -1) * e[:, k - i] * p[:, i]
        assert np.all(acc % k == 0)
        e[:, k] = acc // k
    return e


def strong_batch(m):
    n = m.shape[1]
    r = m + np.eye(n, dtype=np.int64)
    k = 1
    while k < n - 1:
        r = ((r @ r) > 0).astype(np.int64)
        k *= 2
    return r.all(axis=(1, 2))


def is_strong(m):
    return bool(strong_batch(np.asarray(m, dtype=np.int64)[None])[0])


def U(n):
    return np.triu(np.ones((n, n), dtype=np.int64), 1)


def S(n):
    m = U(n)
    m[0, n - 1] = 0
    m[n - 1, 0] = 1
    return m


def tour_from_back(n, back):
    m = U(n)
    for i, j in back:
        m[i, j] = 0
        m[j, i] = 1
    return m


def sympy_esym(m):
    n = len(m)
    a = sp.Matrix(m.tolist())
    cp = (a * a.T).charpoly().all_coeffs()
    return [int((-1) ** k * cp[k]) for k in range(n + 1)]


def top_root_float(e):
    n = len(e) - 1
    co = [(-1) ** k * int(e[k]) for k in range(n + 1)]
    return float(np.max(np.roots(co).real))


def poly_of(e):
    x = sp.Symbol("x")
    n = len(e) - 1
    return sp.Poly(sum((-1) ** k * int(e[k]) * x ** (n - k) for k in range(n + 1)), x)


def sv_from_matrix(m):
    return np.linalg.svd(np.asarray(m, dtype=float), compute_uv=False)


P_LOW = [0.5, 1.0, 1.5]
P_HIGH = [2.5, 3.0, 3.9, 4.0]
P_REMARK = [5.0, 6.0, 8.0, 12.0]


def analyse(n, e_all, strong, rep_of_poly, is_copy_s, is_copy_u, label):
    """e_all: (N, n+1) exact; strong: bool; rep_of_poly: function row-index -> matrix; is_copy_*: bool arrays."""
    eu = np.array(sympy_esym(U(n)), dtype=np.int64)
    es = np.array(sympy_esym(S(n)), dtype=np.int64)
    # ---- Theorem 3 (stronger, coefficientwise form) and equality
    ge = (e_all >= eu).all(axis=1)
    eq = (e_all == eu).all(axis=1)
    report(f"{label}: e_k(M) >= e_k(U_n) for every tournament and k (gives Theorem 3 for all y > 0)", bool(ge.all()), f"{len(e_all)} tournaments")
    report(f"{label}: e(M) = e(U_n) exactly for the copies of U_n", bool((eq == is_copy_u).all()), f"{int(eq.sum())} with equal polynomial, {int(is_copy_u.sum())} copies of U_n")
    # ---- distinct polynomials
    uniq, first, inv = np.unique(e_all, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    strong_poly = np.zeros(len(uniq), dtype=bool)
    np.logical_or.at(strong_poly, inv, strong)
    weak_poly = np.zeros(len(uniq), dtype=bool)
    np.logical_or.at(weak_poly, inv, ~strong)
    tops = np.array([top_root_float(u) for u in uniq])
    # (1.1): sigma_1(M) <= sigma_1(U_n), all tournaments
    iu = int(np.flatnonzero((uniq == eu).all(axis=1))[0])
    order_all = np.argsort(-tops)
    b11 = Fraction(float((tops[order_all[0]] + tops[order_all[1]]) / 2)).limit_denominator(10**6) if len(uniq) > 1 else None
    ok11 = order_all[0] == iu and (b11 is None or (poly_of(uniq[iu]).count_roots(b11, None) >= 1 and all(poly_of(uniq[k]).count_roots(b11, None) == 0 for k in order_all[1:6])))
    report(f"{label}: (1.1) sigma_1 largest for U_n among all tournaments (exact root count for the top 6 polynomials)", bool(ok11), f"sigma_1(U_n)^2 = {tops[iu]:.9f}")
    # ---- Theorem 1
    if n >= 3:
        cand = np.flatnonzero(strong_poly)
        o = cand[np.argsort(-tops[cand])]
        i_s = int(np.flatnonzero((uniq == es).all(axis=1))[0])
        if len(o) == 1:
            ok = o[0] == i_s
            gap = float("nan")
            exact = True
            b = None
        else:
            gap = tops[o[0]] - tops[o[1]]
            b = Fraction(float((tops[o[0]] + tops[o[1]]) / 2)).limit_denominator(10**7)
            exact = poly_of(uniq[i_s]).count_roots(b, None) >= 1
            others = [k for k in cand if k != i_s]
            exact = exact and all(poly_of(uniq[k]).count_roots(b, None) == 0 for k in others)
            ok = o[0] == i_s
        with_ps = strong & (inv == i_s)
        same_set = bool((with_ps == (is_copy_s & strong)).all()) and bool((is_copy_s <= strong).all())
        report(
            f"{label}: Theorem 1: among strongly connected tournaments the largest sigma_1 is that of S_n, attained exactly by the copies of S_n (exact Sturm counts at b = {b})",
            bool(ok and exact and same_set),
            f"sigma_1(S_n)^2 = {tops[i_s]:.9f}, runner-up {tops[o[1]] if len(o) > 1 else float('nan'):.9f}, gap {gap:.3e}, strong polys {len(cand)}, maximisers {int(with_ps.sum())}, copies of S_n {int(is_copy_s.sum())}",
        )
    # ---- trace norm and N_p by distinct polynomial (float64 svd of a representative)
    svs = np.array([np.sort(sv_from_matrix(rep_of_poly(int(f))))[::-1] for f in first])
    svs[svs < 1e-9] = 0.0
    tn = svs.sum(axis=1)
    o = np.argsort(tn)
    ok = o[0] == iu and (len(o) == 1 or tn[o[1]] - tn[o[0]] > 1e-7)
    report(f"{label}: trace norm least exactly for the polynomial of U_n", bool(ok), f"||U_n||_tr = {tn[iu]:.9f}, next {tn[o[1]] if len(o) > 1 else float('nan'):.9f}, distinct polynomials {len(uniq)}")
    worst = {}
    okc = True
    for p in P_LOW:
        v = (svs**p).sum(axis=1)
        d = np.delete(v - v[iu], iu)
        worst[p] = d.min() if len(d) else float("nan")
        okc = okc and (len(d) == 0 or d.min() > 1e-9)
    for p in P_HIGH:
        v = (svs**p).sum(axis=1)
        d = np.delete(v[iu] - v, iu)
        worst[p] = d.min() if len(d) else float("nan")
        okc = okc and (len(d) == 0 or d.min() > (1e-9 if p < 4 else -1e-7))
    report(f"{label}: Corollary, N_p for p in {P_LOW} (>=, strict) and {P_HIGH} (<=, strict for p < 4)", bool(okc), "least margin over the other polynomials: " + ", ".join(f"p={p}: {worst[p]:.4g}" for p in worst))
    rem = {}
    for p in P_REMARK:
        v = (svs**p).sum(axis=1)
        d = np.delete(v[iu] - v, iu)
        rem[p] = d.min() if len(d) else float("nan")
    print(f"       (remark 8, not proved in PROOF.md) N_p(U_n) - N_p(M), least over the other polynomials: " + ", ".join(f"p={p:g}: {rem[p]:.4g}" for p in rem))
    # majorisation remark
    sq = svs**2
    cs = np.cumsum(sq, axis=1)
    maj_fail = int(((cs > cs[iu] + 1e-9).any(axis=1)).sum())
    print(f"       (remark 8) polynomials whose squared singular values are NOT weakly majorised by those of U_n: {maj_fail}")
    return uniq, first


# ---------------------------------------------------------------- Part I
def part_one():
    reps_by_n = {}
    for n in range(2, 8):
        t = time.time()
        npairs = n * (n - 1) // 2
        total = 1 << npairs
        e_all = np.zeros((total, n + 1), dtype=np.int64)
        strong = np.zeros(total, dtype=bool)
        chunk = 1 << 16
        for lo in range(0, total, chunk):
            codes = np.arange(lo, min(total, lo + chunk), dtype=np.int64)
            m = mats_from_codes(codes, n)
            e_all[lo : lo + len(codes)] = esym_batch(m)
            strong[lo : lo + len(codes)] = strong_batch(m)
        # cross-check of the batched exact polynomial with sympy on a sample
        rng = np.random.default_rng(n)
        sample = rng.integers(0, total, size=25)
        ok = all(sympy_esym(mats_from_codes(np.array([c]), n)[0]) == e_all[c].tolist() for c in sample)
        report(f"n={n}: batched characteristic polynomial equals sympy's on 25 random tournaments", ok)
        # orbits
        perms = np.array(list(itertools.permutations(range(n))))

        def orbit(mat):
            mp_ = mat[perms[:, :, None], perms[:, None, :]]
            return np.unique(codes_from_mats(mp_))

        seen = np.zeros(total, dtype=bool)
        reps = []
        sizes = []
        for c in range(total):
            if not seen[c]:
                orb = orbit(mats_from_codes(np.array([c], dtype=np.int64), n)[0])
                seen[orb] = True
                reps.append(c)
                sizes.append(len(orb))
        expect = {2: 1, 3: 2, 4: 4, 5: 12, 6: 56, 7: 456}[n]
        report(f"n={n}: number of isomorphism classes (orbit marking) = {expect} and orbit sizes sum to 2^{npairs}", len(reps) == expect and sum(sizes) == total)
        reps_by_n[n] = mats_from_codes(np.array(reps, dtype=np.int64), n)
        cs = np.zeros(total, dtype=bool)
        cs[orbit(S(n))] = True
        cu = np.zeros(total, dtype=bool)
        cu[orbit(U(n))] = True
        scores_sorted = np.sort(mats_from_codes(np.arange(min(total, 1 << 15), dtype=np.int64), n).sum(axis=2), axis=1)
        report(f"n={n}: copies of U_n = tournaments with scores 0..n-1 (first 2^15 codes); count n!", bool(((scores_sorted == np.arange(n)).all(axis=1) == cu[: len(scores_sorted)]).all()) and int(cu.sum()) == math.factorial(n))
        print(f"       strongly connected labelled tournaments: {int(strong.sum())}; copies of S_n: {int(cs.sum())} (n! = {math.factorial(n)})")
        uniq, first = analyse(n, e_all, strong, lambda idx, n=n: mats_from_codes(np.array([idx], dtype=np.int64), n)[0], cs, cu, f"n={n} all {total} labelled")
        if n <= 6:
            # trace norm straight from the definition for every labelled tournament
            allm = mats_from_codes(np.arange(total, dtype=np.int64), n).astype(float)
            sv = np.linalg.svd(allm, compute_uv=False)
            tn = sv.sum(axis=1)
            tu = sv_from_matrix(U(n)).sum()
            okt = bool((tn >= tu - 1e-10).all()) and bool(((np.abs(tn - tu) < 1e-8) == cu).all())
            s1 = sv[:, 0]
            s_s = sv_from_matrix(S(n))[0]
            oks = n < 3 or (bool((s1[strong] <= s_s + 1e-10).all()) and bool((((np.abs(s1 - s_s) < 1e-8) & strong) == cs).all()))
            report(f"n={n}: (floating point, every labelled tournament) trace norm >= that of U_n with equality only for copies; sigma_1 <= sigma_1(S_n) on strong ones with equality only for copies", okt and oks)
        print(f"       n={n} done in {time.time() - t:.1f} s", flush=True)
    # ---- n = 8 through extensions of the 456 classes of order 7
    t = time.time()
    n = 8
    reps7 = reps_by_n[7]
    beats = np.array(list(itertools.product((0, 1), repeat=7)), dtype=np.int64)
    ext = np.zeros((len(reps7) * len(beats), 8, 8), dtype=np.int64)
    ext[:, :7, :7] = np.repeat(reps7, len(beats), axis=0)
    bb = np.tile(beats, (len(reps7), 1))
    ext[:, 7, :7] = bb
    ext[:, :7, 7] = 1 - bb
    assert np.all(ext + ext.transpose(0, 2, 1) == 1 - np.eye(8, dtype=np.int64))
    e_all = esym_batch(ext)
    strong = strong_batch(ext)
    rng = np.random.default_rng(8)
    ok = all(sympy_esym(ext[c]) == e_all[c].tolist() for c in rng.integers(0, len(ext), size=15))
    report("n=8: batched characteristic polynomial equals sympy's on 15 random tournaments", ok)
    perms8 = np.array(list(itertools.permutations(range(8))))

    def canon(mat):
        mp_ = mat[perms8[:, :, None], perms8[:, None, :]]
        return int(codes_from_mats(mp_).min())

    es = np.array(sympy_esym(S(8)), dtype=np.int64)
    eu = np.array(sympy_esym(U(8)), dtype=np.int64)
    cand_s = np.flatnonzero((e_all == es).all(axis=1))
    cand_u = np.flatnonzero((e_all == eu).all(axis=1))
    cs = np.zeros(len(ext), dtype=bool)
    cu = np.zeros(len(ext), dtype=bool)
    c_s, c_u = canon(S(8)), canon(U(8))
    for i in cand_s:
        cs[i] = canon(ext[i]) == c_s
    for i in cand_u:
        cu[i] = canon(ext[i]) == c_u
    print(f"       n=8: {len(ext)} extensions; with the polynomial of S_8: {len(cand_s)} (isomorphic to S_8: {int(cs.sum())}); with that of U_8: {len(cand_u)} (transitive: {int(cu.sum())})")
    analyse(8, e_all, strong, lambda idx: ext[idx], cs, cu, "n=8 (58368 extensions of the 456 classes of order 7)")
    print(f"       n=8 done in {time.time() - t:.1f} s", flush=True)
    return reps_by_n


# ---------------------------------------------------------------- Part II: formulas
def perron_pair(m, iters=20000):
    """nonnegative unit x, y with M x = s y, M^T y = s x (power method from the vector of ones, mp precision)."""
    n = len(m)
    mm = mp.matrix(m.tolist())
    x = mp.matrix([1] * n)
    for _ in range(iters):
        x2 = mm.T * (mm * x)
        x2 = x2 / mp.norm(x2)
        if mp.norm(x2 - x) < mp.mpf(10) ** (-mp.mp.dps + 5):
            x = x2
            break
        x = x2
    y = mm * x
    s = mp.norm(y)
    return s, [x[i] for i in range(n)], [y[i] / s for i in range(n)]


def section_1(reps_by_n):
    mp.mp.dps = 30
    # (1.1) the argument: order by angle, compare y^T N x with y^T U x
    ok = True
    rng = random.Random(1)
    for n in (4, 5, 6, 7):
        reps = reps_by_n[n]
        for m in reps[:: max(1, len(reps) // 40)]:
            a = np.asarray(m, dtype=float)
            x = np.ones(n)
            for _ in range(3000):
                x = a.T @ (a @ x)
                x /= np.linalg.norm(x)
            y = a @ x
            s = np.linalg.norm(y)
            y /= s
            ok = ok and abs(s - sv_from_matrix(m)[0]) < 1e-8 and x.min() >= 0 and y.min() >= 0
            order = sorted(range(n), key=lambda i: math.atan2(x[i], y[i]))
            xs, ys = x[order], y[order]
            br = np.array([[ys[i] * xs[j] - xs[i] * ys[j] for j in range(n)] for i in range(n)])
            ok = ok and all(br[i, j] >= -1e-12 for i in range(n) for j in range(i + 1, n))
            mo = a[np.ix_(order, order)]
            lhs = ys @ mo @ xs
            rhs = ys @ U(n) @ xs
            ok = ok and abs(lhs - s) < 1e-8 and lhs <= rhs + 1e-12 and rhs <= sv_from_matrix(U(n))[0] + 1e-12
    report("(1.1) argument: s_1(N) = y^T N x <= y^T U x <= s_1(U) with the vertices in the order of the angles (sampled classes n = 4..7)", ok)
    # s_1(N) >= (n-1)/2
    ok = all(sv_from_matrix(m)[0] >= (n - 1) / 2 - 1e-12 for n in (3, 4, 5, 6) for m in reps_by_n[n])
    report("set-up: s_1(N) >= (n-1)/2 for all classes n = 3..6", ok)
    # (1.2)
    ok = True
    for n in range(4, 41):
        s_n = S(n)
        ok = ok and s_n[n - 1].sum() == 1 and s_n[:, 0].sum() == 1 and s_n[n - 1, 0] == 1
        b = s_n[: n - 1, 1:]
        btb = b.T @ b
        reach = ((btb > 0) | np.eye(n - 1, dtype=bool)).astype(np.int64)
        for _ in range(7):
            reach = ((reach @ reach) > 0).astype(np.int64)
        ok = ok and bool(reach.all())
        sb = sv_from_matrix(b)[0]
        ss = sv_from_matrix(s_n)[0]
        su = sv_from_matrix(U(n - 1))[0]
        ok = ok and abs(sb - ss) < 1e-10 and su < ss - 1e-9 and ss > 1
        # the transitive tournament on 2..n sits inside B
        sub = s_n[1:, 1:]
        ok = ok and (sub == U(n - 1)).all()
    report("(1.2) n = 4..40: row n and column 1 of S_n, B^T B irreducible, s_1(B) = s_1(S_n) > s_1(U_(n-1)), s_1(S_n) > 1", ok)
    b3 = S(3)[:2, 1:]
    print(f"       n = 3: B^T B = {(b3.T @ b3).tolist()} is reducible (the proof treats n = 3 apart); s_1(U_2) = 1 = s_1(S_3), so (1.2) is false for n = 3 as the text implies")
    # (1.3)-(1.5) and sections 2-4 at the true extremal vectors: y^T N x over ALL strong labelled N is >= s only for N = S_n
    ok = True
    info = []
    for n in (4, 5, 6, 7):
        s, x, y = perron_pair(S(n))
        xf = np.array([float(v) for v in x])
        yf = np.array([float(v) for v in y])
        ok = ok and all(not (abs(xf[i]) < 1e-15 and abs(yf[i]) < 1e-15) for i in range(n))  # (1.3)
        total = 1 << (n * (n - 1) // 2)
        best = -1.0
        count_ge = 0
        argbest = -1
        for lo in range(0, total, 1 << 16):
            codes = np.arange(lo, min(total, lo + (1 << 16)), dtype=np.int64)
            val = np.zeros(len(codes))
            for b_, (i, j) in enumerate(pair_list(n)):
                bit = ((codes >> b_) & 1).astype(float)
                val += bit * yf[i] * xf[j] + (1 - bit) * yf[j] * xf[i]
            st = strong_batch(mats_from_codes(codes, n))
            val[~st] = -1
            k = int(val.argmax())
            if val[k] > best:
                best, argbest = float(val[k]), int(codes[k])
            count_ge += int((val >= float(s) - 1e-9).sum())
        ok = ok and count_ge == 1 and argbest == int(codes_from_mats(S(n)[None])[0]) and abs(best - float(s)) < 1e-12
        info.append(f"n={n}: {count_ge}")
    report("(1.4) at the true extremal vectors x, y of S_n: among all strong labelled N, y^T N x >= s only for N = S_n itself (n = 4..7)", ok, "; ".join(info))
    # (1.5): turning any arc of S_n with [i,j] = 0 -- there is none, [i,j] > 0 for all i < j
    ok = True
    for n in range(4, 21):
        s, x, y = perron_pair(S(n))
        ok = ok and all(y[i] * x[j] - x[i] * y[j] > mp.mpf(10) ** -20 for i in range(n) for j in range(i + 1, n))
    report("section 4 / (1.5): for S_n, n = 4..20, [i,j] > 0 for all i < j (30 digits)", ok)


def chains(n):
    for size in range(0, n - 1):
        for mid in itertools.combinations(range(1, n - 1), size):
            yield (0, *mid, n - 1)


def section_2():
    # y^T M_F x = T - cost(F), and (2.1) exhaustively over all strong F for given vectors
    rng = random.Random(2)
    ok_formula, ok21 = True, True
    cases = 0
    for n, reps in ((4, 150), (5, 150), (6, 150), (7, 12)):
        pl = pair_list(n)
        total = 1 << len(pl)
        codes = np.arange(total, dtype=np.int64)
        strong = np.concatenate([strong_batch(mats_from_codes(codes[lo : lo + (1 << 16)], n)) for lo in range(0, total, 1 << 16)])
        chain_codes = [int(codes_from_mats(tour_from_back(n, list(zip(c, c[1:])))[None])[0]) for c in chains(n)]
        ok21 = ok21 and all(strong[c] for c in chain_codes)
        for _ in range(reps):
            kind = rng.random()
            v = []
            while len(v) < n:
                w = (rng.randint(0, 5), rng.randint(0, 5)) if kind < 0.7 else (rng.randint(0, 2), rng.randint(0, 2))
                if w != (0, 0):
                    v.append(w)  # w = (y_i, x_i)
            v.sort(key=lambda w: Fraction(w[1], w[0] + w[1]))
            br = {(i, j): v[i][0] * v[j][1] - v[i][1] * v[j][0] for i, j in pl}
            ok21 = ok21 and all(val >= 0 for val in br.values())
            cost = np.zeros(total, dtype=np.int64)
            for b_, (i, j) in enumerate(pl):
                cost += (1 - ((codes >> b_) & 1)) * br[(i, j)]
            tsum = sum(v[i][0] * v[j][1] for i, j in pl)
            # formula check on 30 random codes
            for c in rng.sample(range(total), 30):
                m = mats_from_codes(np.array([c], dtype=np.int64), n)[0]
                val = sum(v[i][0] * int(m[i, j]) * v[j][1] for i in range(n) for j in range(n))
                ok_formula = ok_formula and val == tsum - int(cost[c])
            min_chain = min(int(cost[c]) for c in chain_codes)
            ok21 = ok21 and int(cost[strong].min()) == min_chain
            cases += 1
    report("section 2: y^T M_F x = T - cost(F) (exact, random F)", ok_formula)
    report("(2.1) statement, exhaustive over ALL strong F for n = 4..7 and random integer vectors with ties: some chain has cost <= cost(F)", ok21, f"{cases} vector sets")
    # the exchange inequality on all quadruples, and the algorithm of the proof with its invariants
    ok_ex, ok_alg, steps = True, True, 0
    for _ in range(4000):
        n = rng.randint(4, 12)
        v = []
        while len(v) < n:
            w = (rng.randint(0, 7), rng.randint(0, 7))
            if w != (0, 0):
                v.append(w)
        v.sort(key=lambda w: Fraction(w[1], w[0] + w[1]))

        def br(i, j):
            return v[i][0] * v[j][1] - v[i][1] * v[j][0]

        for a1, a2, b1, b2 in itertools.combinations(range(n), 4):
            ok_ex = ok_ex and (br(a1, a2) - br(a1, b1) <= 0 or br(b1, b2) - br(a2, b2) <= 0)
        # random strong tournament
        while True:
            back = [p for p in pair_list(n) if rng.random() < rng.choice((0.15, 0.5))]
            if is_strong(tour_from_back(n, back)):
                break
        covers = lambda f: all(any(a <= k < b for a, b in f) for k in range(n - 1))
        ok_alg = ok_alg and covers(back)
        small = list(back)
        rng.shuffle(small)
        for p in list(small):
            rest = [q for q in small if q != p]
            if covers(rest):
                small = rest
        small.sort()
        cost_f = sum(br(i, j) for i, j in back)

        def props(f):
            m_ = len(f)
            return (
                covers(f)
                and all(f[r][0] < f[r + 1][0] and f[r][1] < f[r + 1][1] and f[r + 1][0] <= f[r][1] for r in range(m_ - 1))
                and all(f[r][1] < f[r + 2][0] for r in range(m_ - 2))
                and f[0][0] == 0
                and f[-1][1] == n - 1
                and all(a < b for a, b in f)
            )

        overlaps = lambda f: sum(1 for r in range(len(f) - 1) if f[r + 1][0] < f[r][1])
        ok_alg = ok_alg and props(small)
        cur = list(small)
        while overlaps(cur):
            r = rng.choice([r for r in range(len(cur) - 1) if cur[r + 1][0] < cur[r][1]])  # any overlapping pair, not only the first
            (a1, b1), (a2, b2) = cur[r], cur[r + 1]
            d1 = br(a1, a2) - br(a1, b1)
            d2 = br(b1, b2) - br(a2, b2)
            ok_alg = ok_alg and min(d1, d2) <= 0
            before = (overlaps(cur), sum(br(i, j) for i, j in cur))
            if d1 <= d2:
                cur[r] = (a1, a2)
            else:
                cur[r + 1] = (b1, b2)
            ok_alg = ok_alg and props(cur) and overlaps(cur) == before[0] - 1 and sum(br(i, j) for i, j in cur) <= before[1]
            steps += 1
        ok_alg = ok_alg and all(cur[r + 1][0] == cur[r][1] for r in range(len(cur) - 1)) and sum(br(i, j) for i, j in cur) <= cost_f
    report("(2.1) exchange inequality on every quadruple a1 < a2 < b1 < b2 (exact)", ok_ex)
    report("(2.1) the procedure of the proof: properties of the minimal cover, each replacement keeps them, one overlap less, ends in a chain of cost <= cost(F)", ok_alg, f"{steps} replacements")
    # chains are irreducible
    ok = all(is_strong(tour_from_back(n, list(zip(c, c[1:])))) for n in range(3, 11) for c in chains(n))
    report("section 2: M_G irreducible for every chain, n = 3..10", ok)


def a_b_sets(chain, r):
    p, k, q = chain[r - 1], chain[r], chain[r + 1]
    a = list(range(p + 1, k)) + ([chain[r - 2]] if r - 2 >= 0 else [])
    b = list(range(k + 1, q)) + ([chain[r + 2]] if r + 2 < len(chain) else [])
    return a, b


def section_3_4():
    rng = random.Random(3)
    ok_pq, ok_max, ok_diff, ok_cycle, n_cases = True, True, True, True, 0
    for n in range(4, 9):
        all_chains = [c for c in chains(n) if len(c) >= 3]
        picks = all_chains if n <= 6 else rng.sample(all_chains, 25)
        for chain in picks:
            for r in range(1, len(chain) - 1):
                p, k, q = chain[r - 1], chain[r], chain[r + 1]
                g = list(zip(chain, chain[1:]))
                g2 = [pr for pr in g if k not in pr] + [(p, q)]
                m1, m2 = tour_from_back(n, g), tour_from_back(n, g2)
                ok_cycle = ok_cycle and m1[k, p] == 1 and m1[q, k] == 1 and m1[p, q] == 1 and m2[p, k] == 1 and m2[k, q] == 1 and m2[q, p] == 1
                chain2 = tuple(c for c in chain if c != k)
                ok_cycle = ok_cycle and (m2 == tour_from_back(n, list(zip(chain2, chain2[1:])))).all() and is_strong(m2)
                x = [sp.Rational(rng.randint(0, 9), rng.randint(1, 4)) for _ in range(n)]
                y = [sp.Rational(rng.randint(0, 9), rng.randint(1, 4)) for _ in range(n)]
                s = 1 + sp.Rational(rng.randint(1, 40), 9)
                three = [p, k, q]
                rest = [i for i in range(n) if i not in three]
                a, b = a_b_sets(chain, r)
                e_val = sum(y[i] * x[j] - x[i] * y[j] for i in a for j in b)
                maxima = []
                pqs = []
                for m in (m1, m2):
                    pv = [sum(int(m[u, j]) * x[j] for j in rest) for u in three]
                    qv = [sum(y[i] * int(m[i, u]) for i in rest) for u in three]
                    pqs.append((pv, qv))
                    c0 = 2 * sum(y[i] * int(m[i, j]) * x[j] for i in rest for j in rest) - s * sum(x[i] ** 2 + y[i] ** 2 for i in rest)
                    cm = sp.Matrix(3, 3, lambda i, j: int(m[three[i], three[j]]))
                    h = sp.Matrix(sp.BlockMatrix([[sp.zeros(3), cm], [cm.T, sp.zeros(3)]]))
                    ok_max = ok_max and h * h == sp.eye(6)
                    w = sp.Matrix(pv + qv)
                    quad = s * sp.eye(6) - h
                    z = quad.LUsolve(w)  # critical point of c0 + 2 z.w - z^T (sI - H) z
                    val = c0 + 2 * (z.T * w)[0] - (z.T * quad * z)[0]
                    formula = c0 + (s * sum(t * t for t in pv + qv) + 2 * (sp.Matrix(pv).T * cm * sp.Matrix(qv))[0]) / (s * s - 1)
                    ok_max = ok_max and sp.simplify(val - formula) == 0 and all(mnr > 0 for mnr in [quad[:i, :i].det() for i in range(1, 7)])
                    # value from the definition of Phi at the critical point
                    xx, yy = list(x), list(y)
                    for t in range(3):
                        yy[three[t]] = z[t]
                        xx[three[t]] = z[3 + t]
                    phi = 2 * sum(yy[i] * int(m[i, j]) * xx[j] for i in range(n) for j in range(n)) - s * sum(xx[i] ** 2 + yy[i] ** 2 for i in range(n))
                    ok_max = ok_max and sp.simplify(phi - val) == 0
                    maxima.append(val)
                (pv, qv), (pv2, qv2) = pqs
                ok_pq = ok_pq and pv == pv2 and qv == qv2
                ok_pq = ok_pq and pv[1] - pv[2] == sum(x[j] for j in b) and pv[0] - pv[1] == sum(x[i] for i in a)
                ok_pq = ok_pq and qv[1] - qv[0] == sum(y[i] for i in a) and qv[2] - qv[1] == sum(y[j] for j in b)
                e1 = (pv[0] * qv[1] + pv[1] * qv[2] + pv[2] * qv[0]) - (pv[1] * qv[0] + pv[2] * qv[1] + pv[0] * qv[2])
                ok_pq = ok_pq and e1 == (pv[1] - pv[2]) * (qv[1] - qv[0]) - (pv[0] - pv[1]) * (qv[2] - qv[1]) and e1 == e_val
                ok_pq = ok_pq and all(i < k < j for i in a for j in b)
                ok_diff = ok_diff and sp.simplify(maxima[1] - maxima[0] - 2 * e_val / (s * s - 1)) == 0
                n_cases += 1
    report("section 3: the 3-cycle k -> p, q -> k, p -> q; turning it gives the chain without k, irreducible", ok_cycle)
    report("(3.1) P and Q: same for both tournaments; the four differences are the sums over A and B (p', q' included); E' = E; A < k < B", ok_pq, f"{n_cases} (chain, k) cases, n = 4..8, exact")
    report("(3.1) H^2 = I, sI - H positive definite, maximum = c + (s(|P|^2+|Q|^2) + 2 P^T C Q)/(s^2-1), checked against Phi from its definition", ok_max)
    report("(3.1) max Phi for M_G' minus max Phi for M_G = 2E/(s^2-1) for arbitrary x, y and s > 1 (exact)", ok_diff)
    # (3.2)
    ok32, cnt, one_n, outside_break = True, 0, 0, 0
    for n in range(4, 12):
        for chain in chains(n):
            if len(chain) < 3:
                continue
            g = list(zip(chain, chain[1:]))
            m = tour_from_back(n, g)
            for r in range(1, len(chain) - 1):
                a, b = a_b_sets(chain, r)
                for i in a:
                    for j in b:
                        ok32 = ok32 and m[i, j] == 1
                        m2 = m.copy()
                        m2[i, j], m2[j, i] = 0, 1
                        ok32 = ok32 and is_strong(m2)
                        cnt += 1
                        if i == 0 and j == n - 1:
                            one_n += 1
                            k = chain[r]
                            ok32 = ok32 and chain[r - 2] == 0 and chain[r + 2] == n - 1 and m2[0, k] == 1 and m2[k, n - 1] == 1
            if n <= 8:
                for i, j in pair_list(n):
                    if m[i, j] == 1:
                        m2 = m.copy()
                        m2[i, j], m2[j, i] = 0, 1
                        outside_break += 0 if is_strong(m2) else 1
    report("(3.2) every chain n = 4..11, every k, every i in A, j in B: i -> j, and the tournament with this arc turned is irreducible (i = 1, j = n included)", ok32, f"{cnt} turned arcs, {one_n} of them the arc 1 -> n; for comparison {outside_break} forward arcs of chains (n <= 8) do break irreducibility when turned")
    # section 4
    ok4 = True
    for n in range(4, 12):
        s_n = S(n)
        special = {(0, n - 1), (0, 1, n - 1), (0, n - 2, n - 1), (0, 1, n - 2, n - 1)}
        for chain in chains(n):
            good = all((not a) or (not b) for r in range(1, len(chain) - 1) for a, b in [a_b_sets(chain, r)])
            ok4 = ok4 and good == (chain in special)
            if good:
                order = list(range(n))
                if 1 in chain:
                    order[0], order[1] = 1, 0
                if n - 2 in chain:
                    order[n - 2], order[n - 1] = n - 1, n - 2
                m = tour_from_back(n, list(zip(chain, chain[1:])))
                ok4 = ok4 and (m[np.ix_(order, order)] == s_n).all()
    report("section 4: the chains with A or B empty for every k are exactly the four listed, and each M_G is a copy of S_n by the stated renumbering (n = 4..11)", ok4)
    # equality part
    mp.mp.dps = 30
    ok_eq = True
    for n in list(range(4, 26)) + [40]:
        s_n = S(n)
        s, x, y = perron_pair(s_n)
        tol = mp.mpf(10) ** -18
        ok_eq = ok_eq and abs(x[0]) < tol and abs(y[n - 1]) < tol and min(x[1:]) > tol and min(y[: n - 1]) > tol
        ok_eq = ok_eq and all(abs(s * x[j] - sum(y[:j])) < tol for j in range(1, n - 1)) and all(abs(s * y[j] - sum(x[j + 1 :])) < tol for j in range(1, n - 1))
        ok_eq = ok_eq and all(x[j + 1] > x[j] for j in range(1, n - 2)) and all(y[j + 1] < y[j] for j in range(1, n - 2))
        ang = [mp.atan2(x[i], y[i]) for i in range(n)]
        ok_eq = ok_eq and all(ang[i + 1] - ang[i] > tol for i in range(n - 1))
        ok_eq = ok_eq and all(abs(y[j] - x[n - 1 - j]) < tol for j in range(n))
        ev = np.sort(np.linalg.eigvalsh((s_n.T @ s_n).astype(float)))[::-1]
        ok_eq = ok_eq and ev[0] - ev[1] > 1e-6 and ev[0] > 1 + 1e-6  # the pair is unique
        rev = s_n.T[::-1, ::-1]
        ok_eq = ok_eq and (rev == s_n).all()
    report("section 4, equality: for S_n (n = 4..25, 40) x_1 = y_n = 0, the rest positive, the two sum formulas, strictly increasing angles, simple largest eigenvalue; Part B: reversal symmetry, y_j = x_(n+1-j)", ok_eq)


def section_theorem2():
    mp.mp.dps = 40
    ok, oku = True, True
    worst = mp.mpf(0)
    for n in list(range(4, 31)) + [50, 80]:
        c = 2 * n - 5
        lhs = lambda t, c=c: mp.tan(mp.pi / 4 - c * t / 4)
        rhs = lambda t: mp.sin(t) / (mp.cos(t) + 2 * mp.sin(t / 2))
        d = lambda t: lhs(t) - rhs(t)
        hi = mp.pi / c
        grid = [hi * k / 2001 for k in range(1, 2001)]
        vals = [d(t) for t in grid]
        changes = sum(1 for u, v in zip(vals, vals[1:]) if (u > 0) != (v > 0))
        mono = all(v < u for u, v in zip(vals, vals[1:]))
        lmono = all(lhs(t2) < lhs(t1) for t1, t2 in zip(grid, grid[1:])) and all(rhs(t2) > rhs(t1) for t1, t2 in zip(grid, grid[1:]))
        oku = oku and changes == 1 and mono and lmono and vals[0] > 0 and vals[-1] < 0
        t = mp.findroot(d, (hi * mp.mpf("0.01"), hi * mp.mpf("0.99")), solver="anderson", tol=mp.mpf(10) ** -35, maxsteps=200)
        ok = ok and 0 < t < hi
        s_formula = 1 / (2 * mp.sin(t / 2))
        s_n = S(n)
        if n <= 14:
            ev = mp.eigsy(mp.matrix((s_n.T @ s_n).tolist()), eigvals_only=True)
            s_def = mp.sqrt(max(ev))
            err = abs(s_def - s_formula)
            ok = ok and err < mp.mpf(10) ** -25
        else:
            s_def = sv_from_matrix(s_n)[0]
            err = abs(mp.mpf(float(s_def)) - s_formula)
            ok = ok and err < mp.mpf(10) ** -10
        worst = max(worst, err if n <= 14 else 0)
        # the vectors of the proof
        f = ((n + mp.mpf(1) / 2) * t - mp.pi / 2) / 2
        x = [mp.mpf(0)] * (n + 1)
        y = [mp.mpf(0)] * (n + 1)
        for j in range(2, n):
            x[j] = mp.sin((j - mp.mpf(1) / 2) * t - f)
            y[j] = mp.cos(j * t - f)
        x[n] = s_formula * x[2]
        y[1] = x[n]
        tol = mp.mpf(10) ** -28
        ok = ok and all(abs(y[j] - x[n + 1 - j]) < tol for j in range(1, n + 1)) and all(x[j] > 0 for j in range(2, n + 1))
        w = mp.pi / 4 - c * t / 4
        ok = ok and abs(x[2] - mp.sin(w)) < tol and w > 0 and (mp.pi / 4 + (2 * n - 7) * t / 4) < mp.pi / 2
        sx = [sum(int(s_n[i, j]) * x[j + 1] for j in range(n)) for i in range(n)]
        sty = [sum(int(s_n[i, j]) * y[i + 1] for i in range(n)) for j in range(n)]
        ok = ok and all(abs(sx[i] - s_formula * y[i + 1]) < tol for i in range(n)) and all(abs(sty[j] - s_formula * x[j + 1]) < tol for j in range(n))
        # the three displayed equations
        ok = ok and abs(s_formula * x[2] - y[1]) < tol and all(abs(s_formula * (x[j + 1] - x[j]) - y[j]) < tol for j in range(2, n - 1))
        ok = ok and abs(s_formula * (x[n] - x[n - 1]) - (y[n - 1] - y[1])) < tol and abs((y[n - 1] - y[1]) - (x[2] - x[n])) < tol
        ok = ok and abs((s_formula**2 + s_formula - 1) * x[2] - s_formula * y[2]) < tol
    report("Theorem 2 (n = 4..30, 50, 80): 1/(2 sin(t/2)) = s_1(S_n) from the definition (eigenvalues at 40 digits for n <= 14, floating point above); the vectors of the proof solve S x = s y, S^T y = s x and are positive; all displayed equations", ok, f"largest error {mp.nstr(worst, 3)}")
    report("Theorem 2: on (0, pi/(2n-5)) the left side falls, the right side grows, exactly one sign change (grid of 2000 points)", oku)
    # derivative of the right side: sign of 1 - 2 z^3
    z = sp.Symbol("z", positive=True)
    rz = 2 * z * sp.sqrt(1 - z**2) / (1 + 2 * z - 2 * z**2)
    der = sp.simplify(sp.diff(rz, z) * sp.sqrt(1 - z**2) * (1 + 2 * z - 2 * z**2) ** 2 / 2)
    report("Theorem 2: d/dz [2z sqrt(1-z^2)/(1+2z-2z^2)] has the sign of 1 - 2 z^3 (symbolic)", sp.simplify(der - (1 - 2 * z**3)) == 0, f"numerator = {sp.expand(der)}")
    tt = sp.Symbol("t")
    zz = sp.sin(tt / 2)
    idn = sp.simplify(sp.cos(tt / 2) / (1 / (2 * zz) + 1 - zz) - sp.sin(tt) / (sp.cos(tt) + 2 * zz))
    report("Theorem 2: cos(t/2)/(s + 1 - 1/(2s)) = sin t/(cos t + 2 sin(t/2)) with s = 1/(2 sin(t/2)) (symbolic)", idn == 0)
    # n = 3 (outside the theorem)
    t3 = mp.pi / 3
    print(f"       n = 3 (not claimed): t = pi/3 gives 1/(2 sin(t/2)) = {mp.nstr(1 / (2 * mp.sin(t3 / 2)), 8)} = s_1(S_3) = 1 and solves the equation: residual {mp.nstr(mp.tan(mp.pi / 4 - t3 / 4) - mp.sin(t3) / (mp.cos(t3) + 2 * mp.sin(t3 / 2)), 3)}")
    # singular values of U_n
    oks = True
    for n in range(2, 41):
        sv = np.sort(sv_from_matrix(U(n)))[::-1]
        pred = np.sort([0.0] + [1 / (2 * math.sin((2 * k - 1) * math.pi / (4 * n - 2))) for k in range(1, n)])[::-1]
        oks = oks and np.abs(sv - pred).max() < 1e-9
    report("singular values of U_n are 0 and 1/(2 sin((2k-1) pi/(4n-2))), k = 1..n-1 (n = 2..40, floating point)", bool(oks))


def w_minus_log(w):
    """w - log(1 + w) without cancellation for small w."""
    if w < mp.mpf(10) ** -6:
        return w * w / 2 - w**3 / 3 + w**4 / 4 - w**5 / 5 + w**6 / 6
    return w - mp.log1p(w)


def pfaffian(k, idx):
    if not idx:
        return 1
    first, rest = idx[0], idx[1:]
    return sum((-1) ** r * k[first][j] * pfaffian(k, rest[:r] + rest[r + 1 :]) for r, j in enumerate(rest))


def section_5_6_7(reps_by_n):
    rng = random.Random(5)
    ok_id, ok_51, ok_parts, ok_schur, ok_pf, ok_odd, ok_u, ok_ge, ok_eq, ok_3c = True, True, True, True, True, True, True, True, True, True
    n_m = 0
    for n in range(2, 8):
        reps = list(reps_by_n[n])
        if n == 7:
            reps = [reps[i] for i in sorted(rng.sample(range(len(reps)), 40))] + [S(7)]
        reps = reps + [U(n)]
        for m in reps:
            n_m += 1
            mi = [[int(v) for v in row] for row in m]
            transitive = sorted(sum(row) for row in mi) == list(range(n))
            M = sp.Matrix(mi)
            K = M - M.T
            J = sp.ones(n, n)
            e = sp.ones(n, 1)
            u = K * e
            ok_id = ok_id and M == (J - sp.eye(n) + K) / 2 and K * J == u * e.T and J * K == -e * u.T
            ok_id = ok_id and 4 * M * M.T == sp.eye(n) - K * K + (n - 2) * e * e.T + u * e.T + e * u.T
            khat = [[int(K[i, j]) for j in range(n)] + [1] for i in range(n)] + [[-1] * n + [0]]
            kl = [[int(K[i, j]) for j in range(n)] for i in range(n)]
            even = [0] * (n + 1)
            odd = [0] * (n + 1)
            for size in range(n + 1):
                for sub in itertools.combinations(range(n), size):
                    if size % 2 == 0:
                        pf = pfaffian(kl, sub)
                        ok_pf = ok_pf and pf * pf == sp.Matrix([[kl[i][j] for j in sub] for i in sub]).det() if size else ok_pf
                        even[size] += pf * pf
                    else:
                        idx = (*sub, n)
                        pf = pfaffian(khat, idx)
                        if size <= 5:
                            ok_pf = ok_pf and pf * pf == sp.Matrix([[khat[i][j] for j in idx] for i in idx]).det()
                        odd[size] += pf * pf
                        # odd principal minors of K vanish
                    ok_odd = ok_odd and pf % 2 == 1
                    if transitive:
                        ok_u = ok_u and pf * pf == 1
                    if (m == U(n)).all():
                        ok_u = ok_u and pf == 1
            # 3-cycles
            for i, j, h in itertools.permutations(range(n), 3):
                if mi[i][j] and mi[j][h] and mi[h][i]:
                    ok_3c = ok_3c and kl[i][j] - kl[i][h] + kl[j][h] == 3 and pfaffian(khat, tuple(sorted((i, j, h))) + (n,)) ** 2 == 9
            binom_even = [math.comb(n, sz) if sz % 2 == 0 else 0 for sz in range(n + 1)]
            binom_odd = [math.comb(n, sz) if sz % 2 == 1 else 0 for sz in range(n + 1)]
            ok_ge = ok_ge and all(x >= y for x, y in zip(even, binom_even)) and all(x >= y for x, y in zip(odd, binom_odd))
            ok_eq = ok_eq and ((even == binom_even and odd == binom_odd) == transitive) and ((odd == binom_odd) == transitive)
            a_values = [sp.Rational(3, 2), sp.Rational(2), sp.Rational(7, 3), sp.Rational(5), sp.Rational(11, 10)] + [sp.Rational(k) for k in range(6, 6 + n)]
            if n >= 6:
                a_values = a_values[: 3 if n == 7 else 5]
            for a in a_values:
                A1 = a * sp.eye(n) + K
                f = A1.det()
                zsol = A1.LUsolve(e)
                g = f * (e.T * zsol)[0]
                R = (a * a * sp.eye(n) - K * K).inv()
                r = (e.T * R * e)[0]
                ok_parts = ok_parts and (a * a * sp.eye(n) - K * K).det() == f * f and (e.T * R * u)[0] == 0 and (u.T * R * u)[0] == n - a * a * r and g == a * r * f
                ok_parts = ok_parts and R * K == K * R and R.T == R and A1.inv() == (a * sp.eye(n) - K) * R
                yv = (a * a - 1) / 4
                lhs = (4 * yv * sp.eye(n) + 4 * M * M.T).det()
                ok_51 = ok_51 and lhs == f * f * (1 - 2 * r + a * a * r * r) and lhs == f * f - (2 / a) * f * g + g * g
                dg = sp.diag(*([a] * n + [0]))
                gh = (sp.Matrix(khat) + dg).det()
                ok_schur = ok_schur and gh == g
                ok_pf = ok_pf and f == sum(even[sz] * a ** (n - sz) for sz in range(n + 1)) and g == sum(odd[sz] * a ** (n - sz) for sz in range(n + 1))
                P, Q = (a + 1) ** n, (a - 1) ** n
                fu, gu = (P + Q) / 2, (P - Q) / 2
                ok_ge = ok_ge and f >= fu and g >= gu
                if transitive:
                    ok_u = ok_u and f == fu and g == gu
                else:
                    ok_eq = ok_eq and g > gu
                # Theorem 3 at this y from the definition
                Um = sp.Matrix(U(n).tolist())
                du = (4 * yv * sp.eye(n) + 4 * Um * Um.T).det()
                ok_51 = ok_51 and du == fu * fu - (2 / a) * fu * gu + gu * gu and lhs >= du and ((lhs == du) == transitive)
    report("section 5: M = (J - I + K)/2, KJ = u e^T, JK = -e u^T, the formula for 4 M M^T (all classes n <= 6, 41 of order 7, and U_n)", ok_id, f"{n_m} tournaments")
    report("(5.1) proof steps: det(a^2 I - K^2) = f^2, e^T R u = 0, u^T R u = n - a^2 r, g = a r f, (aI+K)^(-1) = (aI-K) R (exact, rational a > 1)", ok_parts)
    report("(5.1) det(4yI + 4MM^T) = f^2 (1 - 2r + a^2 r^2) = f^2 - (2/a) f g + g^2 from the definitions; Theorem 3 with its equality case at these y", ok_51)
    report("section 6: g(a) = det(K^ + diag(a,...,a,0))", ok_schur)
    report("section 6: expansions of f and g by squared Pfaffians (Pfaffians from the definition; Pf^2 = det checked)", ok_pf)
    report("section 6: every such Pfaffian is odd", ok_odd)
    report("section 6: for U_n all Pfaffians are 1, f_U = (P+Q)/2, g_U = (P-Q)/2", ok_u)
    report("section 6: f >= f_U and g >= g_U (coefficientwise and at the tested a)", ok_ge)
    report("section 7, equality: coefficients of f and g equal those of U_n only for transitive tournaments; a 3-cycle has Pfaffian 3 (square 9)", ok_eq and ok_3c)
    # section 7 derivative formulas, symbolic
    a = sp.Symbol("a", positive=True)
    ok7 = True
    for n in range(2, 13):
        P, Q = (a + 1) ** n, (a - 1) ** n
        fu, gu = (P + Q) / 2, (P - Q) / 2
        f_, g_ = sp.symbols("f g")
        h = f_**2 - 2 * f_ * g_ / a + g_**2
        hf = sp.diff(h, f_).subs({f_: fu, g_: gu})
        hg = sp.diff(h, g_).subs({f_: fu, g_: gu})
        ok7 = ok7 and sp.expand(a * hf - ((a - 1) * P + (a + 1) * Q)) == 0 and sp.expand(a * hf - 2 * (a * fu - gu)) == 0
        ok7 = ok7 and sp.expand(a * hg - ((a - 1) * P - (a + 1) * Q)) == 0 and sp.expand(a * hg - (a**2 - 1) * ((a + 1) ** (n - 1) - (a - 1) ** (n - 1))) == 0
        ok7 = ok7 and sp.expand(sum(sp.binomial(n, k) * a ** (n - k) for k in range(0, n + 1, 2)) - fu) == 0 and sp.expand(sum(sp.binomial(n, k) * a ** (n - k) for k in range(1, n + 1, 2)) - gu) == 0
    hess = sp.Matrix([[2, -2 / a], [-2 / a, 2]])
    report("section 7: both derivative formulas and the closed forms of f_U, g_U (symbolic, n = 2..12); Hessian of h has determinant 4 - 4/a^2 > 0 for a > 1", ok7 and sp.simplify(hess.det() - (4 - 4 / a**2)) == 0)
    print("       n = 1: a h_g = 0 at (f_U, g_U); the theorem is stated for n >= 2 only")
    # Corollary: the two integral formulas
    mp.mp.dps = 25
    okc = True
    worst = mp.mpf(0)
    for p in (0.5, 1.0, 1.5, 1.9, 0.1):
        q = mp.mpf(p) / 2
        closed = mp.pi / (q * mp.sin(mp.pi * q))  # integral of log(1+w) w^(-1-q) over w > 0
        for z in (0.3, 1.0, 7.0):
            val = mp.quad(lambda u, z=z, q=q: mp.log1p(z * mp.exp(u)) * mp.exp(-q * u), mp.linspace(-800, 800, 161))
            err = abs(val / mp.mpf(z) ** q - closed)
            worst = max(worst, err / closed)
            okc = okc and closed > 0 and err / closed < mp.mpf(10) ** -8
    for p in (2.5, 3.0, 3.5, 2.1, 3.9):
        q = mp.mpf(p) / 2
        closed = -mp.pi / (q * mp.sin(mp.pi * q))  # integral of (w - log(1+w)) w^(-1-q) over w > 0
        for z in (0.3, 1.0, 7.0):
            val = mp.quad(lambda u, z=z, q=q: w_minus_log(z * mp.exp(u)) * mp.exp(-q * u), mp.linspace(-800, 800, 161))
            err = abs(val / mp.mpf(z) ** q - closed)
            worst = max(worst, err / closed)
            okc = okc and closed > 0 and err / closed < mp.mpf(10) ** -8
    print(f"       integral formulas: largest relative error against pi/(q sin(pi q)) resp. -pi/(q sin(pi q)), q = p/2: {mp.nstr(worst, 3)}")
    report("Corollary: the two integral formulas for z^(p/2), positive constants (quadrature after v = e^u; p = 0.1, 0.5, 1, 1.5, 1.9 and 2.1, 2.5, 3, 3.5, 3.9; z = 0.3, 1, 7)", bool(okc))


# ---------------------------------------------------------------- Part III
def bareiss_det(a):
    m = [row[:] for row in a]
    n = len(m)
    sign, prev = 1, 1
    for k in range(n - 1):
        if m[k][k] == 0:
            sw = next((i for i in range(k + 1, n) if m[i][k] != 0), None)
            if sw is None:
                return 0
            m[k], m[sw] = m[sw], m[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                m[i][j] = (m[i][j] * m[k][k] - m[i][k] * m[k][j]) // prev
        prev = m[k][k]
    return sign * m[-1][-1]


def random_tournament(n, rng, bias=0.5):
    m = np.zeros((n, n), dtype=np.int64)
    perm = rng.permutation(n)
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < bias:
                m[perm[i], perm[j]] = 1
            else:
                m[perm[j], perm[i]] = 1
    return m


def part_three():
    rng = np.random.default_rng(12345)
    # exact Theorem 3 for random tournaments, y = p/q
    ok, cnt, ok_coeff = True, 0, True
    for n in range(9, 15):
        um = U(n)
        au = (um @ um.T).tolist()
        for _ in range(60):
            m = random_tournament(n, rng, bias=rng.choice([0.5, 0.8, 0.95]))
            a = (m @ m.T).tolist()
            trans = sorted(m.sum(axis=1).tolist()) == list(range(n))
            for p, q in ((1, 1), (1, 50), (37, 1), (1, 3)):
                dm = bareiss_det([[q * a[i][j] + (p if i == j else 0) for j in range(n)] for i in range(n)])
                du = bareiss_det([[q * au[i][j] + (p if i == j else 0) for j in range(n)] for i in range(n)])
                ok = ok and (dm > du or (trans and dm == du))
                cnt += 1
    report("Theorem 3, exact integers, random tournaments n = 9..14 (near-transitive ones included), y = 1, 1/50, 37, 1/3", ok, f"{cnt} determinant pairs")
    # Corollary / trace norm and (1.1) for random larger tournaments (floating point)
    ok = True
    for n in range(9, 31, 3):
        su = sv_from_matrix(U(n))
        for _ in range(200):
            m = random_tournament(n, rng, bias=rng.choice([0.5, 0.8, 0.97]))
            trans = sorted(m.sum(axis=1).tolist()) == list(range(n))
            sv = sv_from_matrix(m)
            if trans:
                continue
            ok = ok and all((sv**p).sum() > (su**p).sum() + 1e-9 for p in P_LOW) and all((sv**p).sum() < (su**p).sum() - 1e-9 for p in (2.5, 3.0, 3.9)) and sv[0] < su[0] + 1e-12
    report("Corollary (p = 0.5, 1, 1.5, 2.5, 3, 3.9) and (1.1), random non-transitive tournaments n = 9, 12, ..., 30 (floating point)", ok)
    # hill climbing
    for n in (9, 10, 12, 14):
        s_target = sv_from_matrix(S(n))[0]
        t_target = sv_from_matrix(U(n)).sum()
        best_s, hit_s, best_t, hit_t, exceed = 0.0, 0, 1e9, 0, False
        runs = 40 if n <= 12 else 20
        for run in range(runs):
            # spectral norm, strongly connected, steepest ascent over single arcs then pairs of arcs sharing a vertex
            while True:
                m = random_tournament(n, rng, bias=rng.choice([0.5, 0.85]))
                if is_strong(m):
                    break
            cur = sv_from_matrix(m)[0]
            while True:
                cand = []
                for i, j in pair_list(n):
                    m2 = m.copy()
                    m2[i, j], m2[j, i] = m[j, i], m[i, j]
                    cand.append(m2)
                cand = np.array(cand)
                st = strong_batch(cand)
                vals = np.linalg.svd(cand.astype(float), compute_uv=False)[:, 0]
                vals[~st] = -1
                k = int(vals.argmax())
                if vals[k] > cur + 1e-12:
                    m, cur = cand[k], float(vals[k])
                else:
                    break
            best_s = max(best_s, cur)
            exceed = exceed or cur > s_target + 1e-10
            if abs(cur - s_target) < 1e-9:
                # must be a copy of S_n: scores and the unique arc structure via its polynomial
                hit_s += 1
                uu, _, vt = np.linalg.svd(m.astype(float))
                order = np.argsort(np.arctan2(np.abs(vt[0]), np.abs(uu[:, 0])))
                exceed = exceed or not (m[np.ix_(order, order)] == S(n)).all()
            # trace norm, steepest descent
            m = random_tournament(n, rng)
            cur = sv_from_matrix(m).sum()
            while True:
                cand = []
                for i, j in pair_list(n):
                    m2 = m.copy()
                    m2[i, j], m2[j, i] = m[j, i], m[i, j]
                    cand.append(m2)
                cand = np.array(cand)
                vals = np.linalg.svd(cand.astype(float), compute_uv=False).sum(axis=1)
                k = int(vals.argmin())
                if vals[k] < cur - 1e-12:
                    m, cur = cand[k], float(vals[k])
                else:
                    break
            best_t = min(best_t, cur)
            exceed = exceed or cur < t_target - 1e-10
            if abs(cur - t_target) < 1e-9:
                hit_t += 1
                exceed = exceed or sorted(m.sum(axis=1).tolist()) != list(range(n))
        report(
            f"hill climbing n = {n} ({runs} starts each): no strong tournament above s_1(S_n), none below the trace norm of U_n",
            not exceed,
            f"best s_1 {best_s:.9f} vs S_n {s_target:.9f} (reached {hit_s}x); least trace norm {best_t:.9f} vs U_n {t_target:.9f} (reached {hit_t}x)",
        )


def main():
    t = time.time()
    reps_by_n = part_one()
    print(f"--- Part I: {time.time() - t:.1f} s", flush=True)
    t = time.time()
    section_1(reps_by_n)
    section_2()
    section_3_4()
    section_theorem2()
    section_5_6_7(reps_by_n)
    print(f"--- Part II: {time.time() - t:.1f} s", flush=True)
    t = time.time()
    part_three()
    print(f"--- Part III: {time.time() - t:.1f} s", flush=True)
    print(f"TOTAL {time.time() - T0:.1f} s; failures: {len(FAILS)}")
    for f in FAILS:
        print("   FAILED:", f)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
