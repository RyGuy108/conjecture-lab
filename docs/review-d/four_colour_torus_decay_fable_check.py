"""Reviewer's checks for problems/four_colour_torus_decay (account D, 2026-12-25).

Written from PROOF.md and PROOF_POTTS.md only. Nothing is imported from problems/, and the folder's own programs
were not read before this file was written.

Modes
  exact    The four large counts of PROOF.md, Section 1, and Z(W,8), Z(W,16) for W = 2..7, computed with full 0/1
           transfer matrices (no symmetry) modulo 13 primes below 2^19 and put together by the Chinese remainder
           theorem; products are done in double precision, where every intermediate integer is below 2^53 and so
           exact. Then, in exact fractions: the seed, the table of Section 2, the five cases of the proof of
           Theorem A, the inequalities of Lemmas 7 and 8, and the constants of Sections 3 and 4. For the Potts
           file: the three tables from the seeds of Lemma 5, and every inequality the proof of Theorem A and of
           Lemma 9 asks of them. The transfer-matrix formulas (0.1) and (1.1) are compared with a count of all
           colourings of small tori, at integer weights.
  spectra  Floating point. Eigenvalues of T_W for the widths in reach: simple largest eigenvalue and the ratios
           of Theorem A, for proper 4-colourings and for the Potts weights at several w.
  potts    Floating point. Lemma 5 of PROOF_POTTS.md at single weights w: q_(N_0), p_(N_0) and the inequality
           for small widths, from traces computed with one starting state per orbit (Lemma 1).
  records  Floating point. The polynomials in the five Potts records of the folder (data only), at five weights
           each, against the same traces.

Exit code 0 if no statement failed.
"""

from __future__ import annotations

import itertools
import math
import os
import sys
import time
from fractions import Fraction as Fr

import numpy as np

FAILS: list[str] = []
COUNT = 0


def ok(cond: bool, what: str) -> None:
    global COUNT
    COUNT += 1
    if not cond:
        FAILS.append(what)
        print("FAIL:", what)


# --------------------------------------------------------------------------------------------------------------
# exact counts for proper 4-colourings, by the Chinese remainder theorem

PRIMES: list[int] = []


def primes_below(limit: int, count: int) -> list[int]:
    out = []
    n = limit - 1
    while len(out) < count:
        if n % 2 and all(n % d for d in range(3, math.isqrt(n) + 1, 2)):
            out.append(n)
        n -= 1
    return out


def proper_words(length: int, cyclic: bool) -> np.ndarray:
    """All proper colourings of the cycle or path with `length` vertices, colours 0..3, one per row."""
    words = np.array(list(itertools.product(range(4), repeat=length)), dtype=np.int8)
    keep = np.ones(len(words), dtype=bool)
    for i in range(length - 1):
        keep &= words[:, i] != words[:, i + 1]
    if cyclic and length > 2:
        keep &= words[:, 0] != words[:, length - 1]
    return words[keep]


def row_matrix(words: np.ndarray) -> np.ndarray:
    """T(s,t) = 1 if s_i != t_i for all i, else 0."""
    n = len(words)
    t = np.ones((n, n), dtype=bool)
    for i in range(words.shape[1]):
        t &= words[:, i][:, None] != words[:, i][None, :]
    return t.astype(np.float64)


def trace_of_power(t: np.ndarray, power: int) -> int:
    """tr t^power for a symmetric 0/1 matrix, power = 2^j >= 2, exact, by the Chinese remainder theorem."""
    assert power >= 2 and power & (power - 1) == 0
    assert len(t) < 2**13  # so sums of products of residues below 2^19 stay below 2^51
    residues = []
    for p in PRIMES:
        m = t.copy()
        e = 1
        while 2 * e < power:
            m = np.mod(m @ m, p)
            e *= 2
        # tr m^2 = sum of squares of entries, as m is symmetric
        total = 0
        mi = m.astype(np.int64)
        for row in mi:
            total += int(np.sum(row * row) % p)
        residues.append(total % p)
    # Chinese remainder theorem
    x, mod = 0, 1
    for r, p in zip(residues, PRIMES):
        k = ((r - x) * pow(mod, -1, p)) % p
        x += mod * k
        mod *= p
    assert x < mod
    return x


PRINTED = {
    "Z_8_8": 424518796977565508499204,
    "Z_8_16": 161485832045949677571622409088047299983902219364,
    "N_5": 16093427036586048393372508629924,
    "N_7": 9957281160574025947553252961665493116682036,
}


def brute_torus(n: int, m: int, q: int, w: int) -> int:
    """Total weight of all colourings of C_n x C_m from the definition; a cycle of length 2 is a double edge."""
    sites = n * m
    words = np.array(list(itertools.product(range(q), repeat=sites)), dtype=np.int8).reshape(-1, n, m)
    equal = np.zeros(len(words), dtype=np.int64)
    for i in range(n):
        for j in range(m):
            equal += words[:, i, j] == words[:, (i + 1) % n, j]
            equal += words[:, i, j] == words[:, i, (j + 1) % m]
    if w == 0:
        return int(np.sum(equal == 0))
    return int(sum(int(c) * w**int(e) for e, c in zip(*np.unique(equal, return_counts=True))))


def dense_potts_T2(q: int, width: int, w: int) -> np.ndarray:
    """D B, an integer matrix with the same traces of powers as T_W = D^(1/2) B D^(1/2)."""
    words = np.array(list(itertools.product(range(q), repeat=width)), dtype=np.int64)
    e = np.zeros(len(words), dtype=np.int64)
    for i in range(width):
        e += words[:, i] == words[:, (i + 1) % width]
    same = np.zeros((len(words), len(words)), dtype=np.int64)
    for i in range(width):
        same += words[:, i][:, None] == words[:, i][None, :]
    d = np.array([w ** int(k) for k in e], dtype=object)
    b = np.array([[w ** int(k) for k in row] for row in same], dtype=object)
    return d[:, None] * b


def roundup(x: Fr, digits: int = 12) -> Fr:
    scale = 10**digits
    return Fr(-((-x.numerator * scale) // x.denominator), scale)


def f(u: Fr) -> Fr:
    return u * u / (2 * (1 - u) ** 2)


def chain(q0: Fr, p0: Fr, n0: int, stop_at: Fr | None, levels: int | None) -> list[tuple[int, Fr, Fr]]:
    """Upper bounds from Lemma 4, each rounded up to 12 decimals."""
    out = [(n0, q0, p0)]
    while True:
        n, q, _ = out[-1]
        if stop_at is not None and q <= stop_at:
            break
        if levels is not None and len(out) == levels:
            break
        assert f(q) < 1
        p2 = roundup(f(q))
        q2 = roundup(f(1 - (1 - f(q)) * (1 - q) ** 2))
        out.append((2 * n, q2, p2))
    return out


E_LO, E_HI = Fr(27182, 10000), Fr(27183, 10000)


def mode_exact() -> None:
    global PRIMES
    PRIMES = primes_below(2**19, 13)
    t0 = time.time()

    # (0.1) and (1.1) against the definition, small tori, integer weights
    for q, n, m in [(4, 2, 2), (4, 2, 3), (4, 3, 2), (4, 3, 3), (4, 2, 4), (4, 4, 2), (3, 3, 4), (3, 4, 3), (3, 2, 5),
                    (3, 2, 2), (2, 4, 4), (2, 2, 6), (5, 2, 3), (5, 3, 2)]:
        for w in (0, 1, 2, 3):
            direct = brute_torus(n, m, q, w)
            t = dense_potts_T2(q, m, w)
            acc = t
            for _ in range(n - 1):
                acc = acc.dot(t)
            ok(direct == int(sum(acc[i, i] for i in range(len(t)))),
               f"(1.1) Z({n},{m}) = tr T_{m}^{n}, q={q}, w={w}")
            if w == 0 and q == 4 and m >= 2:
                words = proper_words(m, True)
                tm = row_matrix(words).astype(np.int64)
                ok(direct == int(np.trace(np.linalg.matrix_power(tm, n))), f"(0.1) Z({n},{m}) proper, q=4")
            ok(direct == brute_torus(m, n, q, w), f"Z({n},{m}) = Z({m},{n}), q={q}, w={w}")

    counts: dict[str, int] = {}
    small = {}
    for width in range(2, 9):
        tm = row_matrix(proper_words(width, True))
        z8, z16 = trace_of_power(tm, 8), trace_of_power(tm, 16)
        small[width] = (z8, z16)
        print(f"W={width}: {len(tm)} states, Z(W,8)={z8}, Z(W,16)={z16}  [{time.time() - t0:.0f} s]", flush=True)
    counts["Z_8_8"], counts["Z_8_16"] = small[8]
    for h in (5, 7):
        mh = row_matrix(proper_words(h, False))
        counts[f"N_{h}"] = trace_of_power(mh, 16)
        print(f"N_{h} = {counts[f'N_{h}']}  ({len(mh)} states)  [{time.time() - t0:.0f} s]", flush=True)
    for key, val in PRINTED.items():
        ok(counts[key] == val, f"{key} as printed in PROOF.md")
    # small cross-checks of the two readings in (1.1): N_h = <1, T_16^(h-1) 1> is out of reach, so on C_4, C_6
    for cyc in (4, 6):
        tc = row_matrix(proper_words(cyc, True)).astype(object)
        for h in (2, 3, 4):
            mh = row_matrix(proper_words(h, False)).astype(object)
            left = np.linalg.matrix_power(mh, cyc).trace()
            vec = np.ones(len(tc), dtype=object)
            for _ in range(h - 1):
                vec = tc.dot(vec)
            ok(int(left) == int(vec.sum()), f"(1.1) on C_{cyc} x P_{h}")

    z88, z816, n5, n7 = (counts[k] for k in ("Z_8_8", "Z_8_16", "N_5", "N_7"))
    g = Fr(n7, n5)
    q8_exact_bound = 1 - g**8 / Fr(z816) ** 2
    p8_exact = 1 - Fr(z816, z88**2)
    ok(q8_exact_bound < Fr(17649, 100000), "seed: q_8 < 0.17649")
    ok(p8_exact < Fr(10394, 100000), "seed: p_8 < 0.10394")
    ok(0 < p8_exact and 0 < q8_exact_bound, "seed bounds positive")
    print(f"seed: q_8 <= {float(q8_exact_bound):.12f}, p_8 = {float(p8_exact):.12f}")
    tab = chain(roundup(q8_exact_bound), roundup(p8_exact), 8, None, 5)
    printed_q = ["0.176490", "0.129652", "0.056090", "0.007733", "0.00012290"]
    printed_p = ["0.103933", "0.022966", "0.011096", "0.001766", "0.00003037"]
    for (n, q, p), sq, sp in zip(tab, printed_q, printed_p):
        for name, val, s in (("q", q, sq), ("p", p, sp)):
            unit = Fr(1, 10 ** len(s.split(".")[1]))
            ok(val <= Fr(s) and Fr(s) - val < unit, f"table: {name}_{n} = {s} is the value rounded up")
        print(f"N={n}: q_N <= {float(q):.12f}, p_N <= {float(p):.12f}")
    qb = {n: q for n, q, _ in tab}
    pb = {n: p for n, _, p in tab}

    def gap(u: Fr, n: int, rho: Fr, what: str, printed: str | None = None) -> None:
        ok(u < Fr(1, 2), what + ": u < 1/2")
        ratio = u / (1 - u)
        ok(ratio <= rho**n, what + f": u/(1-u) <= {rho}^{n}")
        if printed is not None:
            r = Fr(printed)
            ok(r**n >= ratio > (r - Fr(1, 10000)) ** n, what + f": printed ratio {printed}")

    r_all, r_even = Fr(24, 25), Fr(47, 50)
    # case 1
    for width in range(2, 9):
        z8, z16 = small[width]
        gap(1 - Fr(z16, z8 * z8), 8, r_even if width % 2 == 0 else r_all, f"Theorem A case 1, W={width}")
    # case 2
    for n, pr in zip((8, 16, 32, 64, 128), ("0.9199", "0.9054", "0.9253", "0.9325", "0.9351")):
        gap(1 - (1 - qb[n]) * (1 - pb[n]) ** 2, n, r_even, f"Theorem A case 2, N={n}", pr)
    # case 3
    s = Fr(z816) / g**4 - 1
    t = p8_exact / (1 - p8_exact)
    ok(0 <= s < 1 and 0 <= t < 1, "(2.2): s, t < 1")
    for k, pr in ((1, "0.9537"), (2, "0.9238")):
        gap(1 - (1 - qb[8]) ** k * (1 - s**k) / (1 + t**k) ** 2, 8, r_all, f"Theorem A case 3, k={k}", pr)
    # case 4
    for n, pr in zip((32, 64, 128), ("0.9574", "0.9472", "0.9423")):
        ok(qb[n] < Fr(1, 2) and pb[n] < Fr(1, 2), f"Lemma 6 hypothesis, N={n}")
        gap(1 - (1 - qb[n]) * (1 - 2 * qb[n]) * (1 - pb[n]) ** 4, n, r_all, f"Theorem A case 4, N={n}", pr)
    # case 5 and Lemma 7
    y = Fr(21, 10) * qb[128]
    ok(y < Fr(26, 100000), "y < 2.6e-4")
    ok(qb[128] <= Fr(1, 1000), "q_128 <= 1/1000")
    ok(pb[128] <= y, "p_128 <= y")
    ok(y <= r_even**128, "y <= 0.94^128")
    ok(y <= r_all**128 and 2 * y * y <= r_all**256, "y <= 0.96^128 and 2y^2 <= 0.96^256")
    ok(Fr(1, 1) / Fr(21, 10) + Fr(24, 100) <= Fr(72, 100) and 3 / Fr(21, 10) + Fr(48, 100) <= Fr(191, 100),
       "case 5: 0.477 + 0.24 <= 0.72 and 1.43 + 0.48 <= 1.91")
    ok(Fr(72, 100) / (1 - Fr(72, 100) * y * y) <= 1 and Fr(191, 100) / (1 - Fr(191, 100) * y * y) <= 2,
       "case 5: the two bounds of u/(1-u)")
    # Lemma 7, the three elementary bounds on [0, 1/1000], at the right end and on a grid (all are monotone there)
    for i in range(0, 1001):
        u = Fr(i, 1000000)
        inner = 1 - (1 - f(u)) * (1 - u) ** 2
        ok(inner <= 2 * u and f(2 * u) <= Fr(21, 10) * u * u and f(u) <= Fr(51, 100) * u * u, f"Lemma 7 at u={u}")
    ok(Fr(51, 100) / Fr(441, 100) <= Fr(12, 100), "0.51/4.41 <= 0.12")
    # Lemma 8
    ok(y**25 * Fr(11, 4) ** 192 <= 1 and E_HI < Fr(11, 4), "Lemma 8: y <= exp(-7.68)")
    ok(Fr(768, 100) / 128 == Fr(6, 100), "7.68/128 = 0.06")
    ok(E_HI**32 <= Fr(100, 23) ** 25, "Lemma 8 (i): 23 <= 100 exp(-1.28)")
    ok(E_HI**32 < 4**25 and E_LO**32 > 3**25, "exp(1.28) is between 3 and 4")
    ok(6**25 <= Fr(4, 100) ** 25 * E_LO**128, "Lemma 8 (ii): 6 exp(-5.12) < 0.04")
    ok(6 / (1 - Fr(4, 100)) <= 7, "6/(1 - 0.04) <= 7")
    ok(r_all**25 * E_HI <= 1, "log 0.96 < -0.04")
    # Sections 3 and 4
    ok(E_LO**10 > 22000 and 22000 >= 2 * 4000, "(3.3) at n = 4000")
    ok(E_LO**40 > 4000 and E_LO**30 > 4000, "W <= exp(W/100) and W <= exp(3W/400) at W = 4000")
    ok(100 < Fr(1, 2) * E_LO**40, "Lemma 9: e < 1/2")
    ok(100 * 100 < E_LO**10 * 1, "S_m(s_2) <= 100 exp(-10) < 1")
    ok(100 * 10**10 < E_LO**30, "100 exp(-30) < 1e-10")
    ok(4 * (6 + 400) <= 1700 and 1700 + 2400 <= 4100 and 4100 < 2 * E_LO**20, "constants 1700, 4100 < C(r)")
    # 1600/(1 - exp(-3/400)) <= 215000: enough that exp(-3/400) <= 1 - 1600/215000, i.e. exp(3/400) >= 215000/213400
    ok(1 + Fr(3, 400) >= Fr(215000, 213400), "sum of the series <= 215000")
    ok(800 + 215000 <= 220000 and 220000 <= 10 * E_LO**10, "2.2e5 exp(-10) <= 10")

    # ---- Potts file
    cases = {
        4: dict(n0=8, qh=Fr(1765, 10000), ph=Fr(104, 1000), re=Fr(94, 100), r=Fr(96, 100), a=Fr(1, 100), K=128,
                tq=[".1765", ".1297", ".0562", ".00775", ".000124"], tp=[".104", ".0230", ".0111", ".00177", ".0000305"]),
        5: dict(n0=6, qh=Fr(67, 1000), ph=Fr(37, 1000), re=Fr(74, 100), r=Fr(77, 100), a=Fr(1, 100), K=24,
                tq=[".067", ".0116", ".000277"], tp=[".037", ".00258", ".0000679"]),
        3: dict(n0=8, qh=Fr(193, 1000), ph=Fr(116, 1000), re=Fr(97, 100), r=Fr(973, 1000), a=Fr(1, 125), K=256,
                tq=[".193", ".169", ".114", ".0404", ".00377", ".0000288"],
                tp=[".116", ".0286", ".0206", ".00826", ".000883", ".00000714"]),
    }
    shorter = {
        "4 upper": dict(n0=6, qh=Fr(17, 100), ph=Fr(98, 1000), re=Fr(91, 100), r=Fr(94, 100), K=96),
        "3 upper": dict(n0=6, qh=Fr(185, 1000), ph=Fr(108, 1000), re=Fr(94, 100), r=Fr(96, 100), K=96),
    }

    def potts_case(name: str, c: dict) -> None:
        tabp = chain(c["qh"], c["ph"], c["n0"], Fr(1, 1000), None)
        top = tabp[-1][0]
        ok(top == c["K"], f"Potts {name}: the level K is {c['K']} (found {top})")
        if "tq" in c:
            ok(len(tabp) == len(c["tq"]), f"Potts {name}: number of levels in the table")
            for (n, q, p), sq, sp in zip(tabp, c["tq"], c["tp"]):
                for nm, val, s_ in (("q", q, sq), ("p", p, sp)):
                    unit = Fr(1, 10 ** (len(s_) - 1))
                    ok(val <= Fr("0" + s_) and Fr("0" + s_) - val < unit, f"Potts {name} table: {nm}_{n} = {s_}")
        qd = {n: q for n, q, _ in tabp}
        pd = {n: p for n, _, p in tabp}
        # extend p one level above K for x at N = K
        pd[2 * top] = roundup(f(qd[top]))
        for n in qd:
            ok(qd[n] < Fr(1, 2) and pd[n] < Fr(1, 2), f"Potts {name}: q_N, p_N < 1/2, N={n}")
            gap(1 - (1 - qd[n]) * (1 - pd[n]) ** 2, n, c["re"], f"Potts {name} Theorem A case 2 (even), N={n}")
            x = 1 - c["qh"] if n == c["n0"] else (1 - qd[n]) * (1 - pd[2 * n])
            s_ = (1 / x - 1) / 2
            ok(0 < x <= 1 and s_ < 1, f"Potts {name} Lemma 7(b) hypotheses, N={n}")
            gap(1 - x * (1 - s_) * (1 - pd[n]) ** 2, n, c["r"], f"Potts {name} Theorem A case 2 (all), N={n}")
        yy = Fr(21, 10) * qd[top]
        ok(pd[top] <= yy, f"Potts {name}: p_K <= y")
        ok(yy <= c["re"] ** top, f"Potts {name}: y <= rho_e^K")
        ok(yy <= c["r"] ** top and 2 * yy * yy <= c["r"] ** (2 * top), f"Potts {name}: y <= rho^K, 2y^2 <= rho^(2K)")
        ok(yy * yy < Fr(1, 100000), f"Potts {name}: y^2 < 1e-5")
        ok(c["re"] <= c["r"], f"Potts {name}: rho_e <= rho")
        if "a" in c:
            a = c["a"]
            inv = int(1 / a)
            # y <= exp(-4aK): y^inv * (11/4)^(4K) <= 1
            ok(yy**inv * Fr(11, 4) ** (4 * top) <= 1, f"Potts {name}: y <= exp(-4aK)")
            # rho <= exp(-2a): rho^inv * (11/4)^2 <= 1
            ok(c["r"] ** inv * Fr(11, 4) ** 2 <= 1, f"Potts {name}: rho <= exp(-2a)")
            # Lemma 9 (i): exp(aK) < 8 when K > log(2)/a can occur
            if name != "5":
                ok(E_HI ** (top) < Fr(8) ** inv, f"Potts {name}: exp(aK) < 8")
            else:
                ok(Fr(2) ** inv > E_HI**top, "Potts 5: k >= log(2)/a > K, so case (i) does not occur")
            ok(top >= 2 * c["n0"] and top >= 24, f"Potts {name}: K >= 2 N_0 and K >= 24")
            # Lemma 10 and Theorem B constants
            n_min = 40 * inv
            ok(E_LO**10 > 22000 and 22000 > 2 * n_min, f"Potts {name}: (3.3) at n = 40/a")
            ok(4 * (6 + 1 + 1 + 2) == 40 and 40 + 24 == 64 and 64 < 2 * E_LO**20, f"Potts {name}: 40, 64 < C(r)")
            ok(1 - Fr(3, 4) * a + Fr(9, 32) * a * a <= 1 - a / 2, f"Potts {name}: 1 - exp(-3a/4) >= a/2")
            ok(32 * inv + 8 <= 4008 and 4008 < E_LO**10, f"Potts {name}: (32/a + 8) exp(-10) <= 1")

    for qq, c in cases.items():
        potts_case(str(qq), c)
    for name, c in shorter.items():
        potts_case(name, c)
    print(f"exact: {COUNT} statements, {len(FAILS)} failures, {time.time() - t0:.0f} s")


# --------------------------------------------------------------------------------------------------------------
# floating point: Potts transfer matrices


def potts_T(q: int, width: int, w: float, cyclic: bool = True) -> np.ndarray:
    words = np.array(list(itertools.product(range(q), repeat=width)), dtype=np.int8)
    e = np.zeros(len(words), dtype=np.int64)
    for i in range(width if cyclic else width - 1):
        e += words[:, i] == words[:, (i + 1) % width]
    same = np.zeros((len(words), len(words)), dtype=np.int16)
    for i in range(width):
        same += words[:, i][:, None] == words[:, i][None, :]
    powers = np.array([1.0] + [w**k for k in range(1, 2 * width + 1)])
    d = np.sqrt(powers[e])
    return d[:, None] * powers[same] * d[None, :]


def mode_spectra() -> None:
    t0 = time.time()
    print("proper 4-colourings: W, second/first, bound")
    for width in range(2, 9):
        tm = row_matrix(proper_words(width, True))
        ev = np.sort(np.abs(np.linalg.eigvalsh(tm)))[::-1]
        bound = 0.94 if width % 2 == 0 else 0.96
        ok(ev[1] < ev[0] * (1 - 1e-9), f"proper, W={width}: largest eigenvalue simple")
        ok(ev[1] / ev[0] <= bound, f"proper, W={width}: ratio {ev[1] / ev[0]:.4f} <= {bound}")
        # Lemma 8 at the least k allowed for this width
        k = max(1, math.ceil(100 * math.log(width)))
        ok(float(np.sum((ev[1:] / ev[0]) ** k)) <= 100 * math.exp(-k / 100), f"Lemma 8, W={width}, k={k}")
        print(f"  {width}  {ev[1] / ev[0]:.6f}  {bound}")
    table = {4: (0.94, 0.96, [0.0, 1 / 16, 3 / 32, 0.25, 0.5, 0.75, 1.0], 6),
             5: (0.74, 0.77, [0.0, 0.125, 0.25, 0.5, 0.75, 1.0], 5),
             3: (0.97, 0.973, [61 / 256, 19 / 64, 0.4, 0.5, 0.75, 1.0], 8)}
    for q, (re, r, ws, wmax) in table.items():
        worst = {0: 0.0, 1: 0.0}
        for w in ws:
            for width in range(2, wmax + 1):
                ev = np.sort(np.abs(np.linalg.eigvalsh(potts_T(q, width, w))))[::-1]
                bound = re if width % 2 == 0 else r
                ok(ev[1] < ev[0] * (1 - 1e-9), f"Potts q={q}, w={w:.4f}, W={width}: simple")
                ok(ev[1] / ev[0] <= bound, f"Potts q={q}, w={w:.4f}, W={width}: ratio {ev[1] / ev[0]:.4f} <= {bound}")
                worst[width % 2] = max(worst[width % 2], ev[1] / ev[0])
        print(f"Potts q={q}: largest ratio, even widths {worst[0]:.4f} (bound {re}), odd widths {worst[1]:.4f} (bound {r})"
              f"  [{time.time() - t0:.0f} s]", flush=True)
    print(f"spectra: {COUNT} statements, {len(FAILS)} failures, {time.time() - t0:.0f} s")


class Orbits:
    """One starting word per orbit of the colour permutations with the symmetries of the cycle or path."""

    def __init__(self, q: int, length: int, cyclic: bool):
        self.q, self.length, self.cyclic = q, length, cyclic
        n = q**length
        idx = np.arange(n, dtype=np.int64)
        digits = np.stack([(idx // q ** (length - 1 - i)) % q for i in range(length)], axis=1)
        self.digits = digits
        if cyclic:
            maps = [[(s * i + r) % length for i in range(length)] for r in range(length) for s in (1, -1)]
        else:
            maps = [list(range(length)), list(range(length - 1, -1, -1))]
        weights = q ** np.arange(length - 1, -1, -1, dtype=np.int64)
        canon = idx.copy()
        for pos in maps:
            moved = digits[:, pos]
            for perm in itertools.permutations(range(q)):
                image = np.array(perm, dtype=np.int64)[moved] @ weights
                np.minimum(canon, image, out=canon)
        self.reps = np.nonzero(canon == idx)[0]
        self.sizes = np.bincount(canon, minlength=n)[self.reps]
        assert int(self.sizes.sum()) == n
        e = np.zeros(n, dtype=np.int64)
        for i in range(length if cyclic else length - 1):
            e += digits[:, i] == digits[:, (i + 1) % length]
        self.e = e

    def traces(self, w: float, half_powers: list[int]) -> dict[int, float]:
        """tr T^(2k) for each k in half_powers, as the sum over orbits of |O| |T^k e_s|^2."""
        q, length = self.q, self.length
        n = q**length
        powers = np.array([w**k if k else 1.0 for k in range(length + 1)])
        dh = np.sqrt(powers[self.e])
        x = np.zeros((len(self.reps), n))
        x[np.arange(len(self.reps)), self.reps] = 1.0
        shape = (len(self.reps),) + (q,) * length
        out = {}
        for k in range(1, max(half_powers) + 1):
            x *= dh
            xv = x.reshape(shape)
            for axis in range(1, length + 1):
                xv = xv.sum(axis=axis, keepdims=True) + (w - 1.0) * xv
            x = xv.reshape(len(self.reps), n) * dh
            if k in half_powers:
                out[k] = float(np.sum(self.sizes * np.einsum("ij,ij->i", x, x)))
        return out


def mode_potts() -> None:
    t0 = time.time()
    # the orbit method against full matrices
    for q, length, cyclic in [(3, 4, True), (4, 3, True), (3, 5, False), (4, 4, False), (5, 3, True), (3, 2, True)]:
        orb = Orbits(q, length, cyclic)
        for w in (0.0, 0.3, 1.0):
            tm = potts_T(q, length, w, cyclic)
            got = orb.traces(w, [1, 2, 3])
            for k in (1, 2, 3):
                want = float(np.trace(np.linalg.matrix_power(tm, 2 * k)))
                ok(abs(got[k] - want) <= 1e-9 * abs(want), f"orbit method, q={q}, length={length}, w={w}, k={k}")
    cases = {
        4: dict(n0=8, h=7, qh=0.1765, ph=0.104, re=0.94, r=0.96, ws=[0.0, 1 / 32, 1 / 16, 3 / 32, 0.25, 0.5, 0.75, 1.0]),
        5: dict(n0=6, h=5, qh=0.067, ph=0.037, re=0.74, r=0.77, ws=[0.0, 1 / 16, 0.125, 0.25, 0.5, 0.75, 1.0]),
        3: dict(n0=8, h=9, qh=0.193, ph=0.116, re=0.97, r=0.973, ws=[61 / 256, 0.25, 19 / 64, 0.4, 0.5, 0.75, 1.0]),
    }
    for q, c in cases.items():
        n0, h = c["n0"], c["h"]
        cyc = Orbits(q, n0, True)
        p_hi = Orbits(q, h, False)
        p_lo = Orbits(q, h - 2, False)
        small = {width: Orbits(q, width, True) for width in range(2, n0)}
        print(f"q={q}: orbits {len(cyc.reps)} (C_{n0}), {len(p_hi.reps)} (P_{h}), {len(p_lo.reps)} (P_{h - 2})"
              f"  [{time.time() - t0:.0f} s]", flush=True)
        for w in c["ws"]:
            z = cyc.traces(w, [n0 // 2, n0])
            z_nn, z_n2n = z[n0 // 2], z[n0]
            nh = p_hi.traces(w, [n0])[n0]          # tr M_h^(2 N_0): colourings of C_(2 N_0) x P_h
            nl = p_lo.traces(w, [n0])[n0]
            q_bound = 1 - (nh / nl) ** n0 / z_n2n**2
            p_val = 1 - z_n2n / z_nn**2
            ok(q_bound <= c["qh"] + 1e-9, f"Lemma 5, q={q}, w={w:.5f}: q bound {q_bound:.6f} <= {c['qh']}")
            ok(p_val <= c["ph"] + 1e-9, f"Lemma 5, q={q}, w={w:.5f}: p {p_val:.6f} <= {c['ph']}")
            ok(q_bound > -1e-9 and p_val > -1e-9, f"Lemma 5, q={q}, w={w:.5f}: both are >= 0")
            worst = 0.0
            for width, orb in small.items():
                zz = orb.traces(w, [n0 // 2, n0])
                gpow = (c["re"] if width % 2 == 0 else c["r"]) ** n0
                lhs, rhs = zz[n0] * (1 + gpow), zz[n0 // 2] ** 2
                ok(lhs >= rhs * (1 - 1e-9), f"Lemma 5, q={q}, w={w:.5f}, W={width}: Z(2N_0,W)(1+g^N_0) >= Z(N_0,W)^2")
                worst = max(worst, (rhs / zz[n0] - 1) / gpow)
            print(f"  w={w:.5f}: q_N0 <= {q_bound:.6f}, p_N0 = {p_val:.6f}, small widths use {worst:.3f} of the margin"
                  f"  [{time.time() - t0:.0f} s]", flush=True)
            if q == 4 and w == 0.0:
                ok(abs(z_nn - PRINTED["Z_8_8"]) <= 1e-9 * z_nn, "Z(8,8) at w = 0 against the exact count")
                ok(abs(z_n2n - PRINTED["Z_8_16"]) <= 1e-9 * z_n2n, "Z(8,16) at w = 0 against the exact count")
                ok(abs(nh - PRINTED["N_7"]) <= 1e-9 * nh and abs(nl - PRINTED["N_5"]) <= 1e-9 * nl,
                   "N_7, N_5 at w = 0 against the exact counts")
    print(f"potts: {COUNT} statements, {len(FAILS)} failures, {time.time() - t0:.0f} s")


def mode_records() -> None:
    """The recorded polynomials of the five Potts records, at sample w, against traces from the definition.

    Only the data files are read (no code of the folder). A polynomial that agrees at a few points is not shown
    to be right; this is a test of the records in the ranges where CI recomputes only three values.
    """
    import gzip
    import json

    t0 = time.time()
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "problems", "four_colour_torus_decay")

    def at(poly: list[int], w: Fr) -> float:
        v = Fr(0)
        for c in reversed(poly):
            v = v * w + c
        return float(v)

    for name in ("q5", "q4_upper", "q3_upper", "q4", "q3"):
        with gzip.open(os.path.join(folder, f"potts_{name}.json.gz"), "rt") as handle:
            rec = json.load(handle)
        q, n0, h = rec["q"], rec["seed"], rec["height"]
        w0 = Fr(*rec["w0"])
        ws = [w0, w0 + (1 - w0) * Fr(1, 37), w0 + (1 - w0) * Fr(3, 29), w0 + (1 - w0) * Fr(5, 13), Fr(1)]
        for width in range(2, n0 + 1):
            orb = Orbits(q, width, True)
            for w in ws:
                got = orb.traces(float(w), [n0 // 2, n0])
                for length, k in ((n0, n0 // 2), (2 * n0, n0)):
                    want = at(rec["ring"][str(width)][str(length)], w)
                    ok(abs(got[k] - want) <= 1e-9 * want, f"record {name}: Z({width},{length}) at w = {w}")
        for height in (h - 2, h):
            orb = Orbits(q, height, False)
            for w in ws:
                got = orb.traces(float(w), [n0])[n0]
                want = at(rec["path"][str(height)], w)
                ok(abs(got - want) <= 1e-9 * want, f"record {name}: N_{height} at w = {w}")
        print(f"record {name}: q = {q}, seed {n0}, heights {h - 2} and {h}, {len(ws)} values of w from {w0}"
              f"  [{time.time() - t0:.0f} s]", flush=True)
    print(f"records: {COUNT} statements, {len(FAILS)} failures, {time.time() - t0:.0f} s")


def main(argv: list[str]) -> int:
    modes = {"exact": mode_exact, "spectra": mode_spectra, "potts": mode_potts, "records": mode_records}
    if len(argv) != 2 or argv[1] not in modes:
        print("usage: four_colour_torus_decay_fable_check.py exact|spectra|potts|records")
        return 2
    modes[argv[1]]()
    for line in FAILS:
        print("FAILED:", line)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
