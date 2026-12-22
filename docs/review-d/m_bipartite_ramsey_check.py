"""Account D's independent check of problems/m_bipartite_ramsey (review of 2026-12-22).

Run from the repo root:
    python3 docs/review-d/m_bipartite_ramsey_check.py            # parts A, B, C
    python3 docs/review-d/m_bipartite_ramsey_check.py small      # part D (needs cadical)
    python3 docs/review-d/m_bipartite_ramsey_check.py dump DIR   # write the 20 CNFs to DIR

Written from the definition in STATEMENT.md and the CNF specification in the docstring of
verify_unsat.py; it imports nothing from problems/. Integer arithmetic only.

A. Every witness in result.json is a good colouring. Unlike verify.py (which walks
   k-subsets of rows and counts columns) this walks k-subsets of COLUMNS, ANDs their
   column masks over the rows and requires fewer than k common rows; for the small
   witnesses it also tests every k x k submatrix entry by entry.
B. From the witnesses and unsat.json entries alone, using only monotonicity and the
   row/column symmetry, derive for each (s, t, m) the best lower and upper bound on the
   least n with K_{m,n} forced, and compare with (i) result.json's values and (ii) the
   items of the claim in status.toml, transcribed below as CLAIM.
C. Rebuild every CNF of unsat.json with this file's own generator and compare variable
   count, clause count and SHA-256. (This shows the hashed CNF is the specified one; it
   does not check any LRAT proof.)
E. `ilp [MAXM] [SECONDS] [MINM] [OUTDIR]` (needs scipy, e.g. `uv run --with scipy python ... ilp`; floating
   point, so EVIDENCE only, not proof): a different formulation with no SAT solver and no
   symmetry breaking. A colouring of K_{m,n} is a multiset of n columns, each one of the
   2^m red/blue patterns; it is good iff every s-set of rows is all red in at most s-1
   columns and every t-set all blue in at most t-1. So BR_m - 1 is the optimum of the
   integer program: maximise sum_p x_p over integers x_p >= 0 (p a pattern) subject to
   those C(m,s) + C(m,t) inequalities. Solved with HiGHS for each claimed m <= MAXM; the
   colouring HiGHS returns is re-checked exactly by part A's test (and saved to OUTDIR).
F. For every claimed item, the upper bound that the elementary column-counting argument
   gives on its own (exact rational weights; see counting_bound), to show which upper
   bounds need no SAT run.
D. `small`: exact exhaustive search (no SAT, integers only) of the largest good K_{m,n}
   for five small (m, s, t), compared with CaDiCaL on this file's CNF at n and n+1; and for
   all small (m, n, s, t) and all four encodings, CaDiCaL's answer on the
   symmetry-broken CNF equals the brute-force answer "does K_{m,n} have a good
   colouring?" (evidence that the encoding neither loses solutions nor is vacuous).
"""

import hashlib
import itertools
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROB = ROOT / "problems" / "m_bipartite_ramsey"

# The claim in status.toml, transcribed by hand: (s, t, m) -> (lower, upper) on BR_m.
CLAIM = {}
for _m in (9, 10, 11, 12):
    CLAIM[(3, 3, _m)] = (23, 23)
for _m in (13, 14, 15, 16):
    CLAIM[(3, 3, _m)] = (17, 17)
CLAIM[(2, 5, 9)] = (25, 25)
CLAIM[(2, 5, 10)] = (21, 22)
CLAIM[(3, 4, 6)] = (86, 86)
CLAIM[(3, 4, 7)] = (74, 74)
CLAIM[(3, 4, 8)] = (51, 60)
for _m, _v in ((4, 15), (5, 12), (6, 12), (7, 9), (8, 9)):
    CLAIM[(2, 3, _m)] = (_v, _v)
for _m, _v in ((5, 41), (6, 41), (7, 29), (8, 29)):
    CLAIM[(3, 3, _m)] = (_v, _v)
for _m, _v in ((5, 26), (6, 22), (7, 22), (8, 16), (9, 14), (10, 14), (11, 14), (12, 14),
               (13, 14)):
    CLAIM[(2, 4, _m)] = (_v, _v)
for _m, _v in ((6, 40), (7, 30), (8, 30)):
    CLAIM[(2, 5, _m)] = (_v, _v)
for _m, _v in ((7, 57), (8, 45)):
    CLAIM[(2, 6, _m)] = (_v, _v)


# Found during this review by the integer program of part E (HiGHS), then checked exactly
# by part A's test and by verify.py's check_witness: a good colouring of K_{8,51} for
# (K_{3,3}, K_{4,4}), one column more than the repo's K_{8,50}. So BR_8(K_{3,3}, K_{4,4}) >= 52.
EXTRA_W8_51_34 = {"id": "D_W8_51_34", "m": 8, "n": 51, "s": 3, "t": 4, "red": [
    "110110010011001110101100100001100100101100001001000",
    "111101001000100101000101010101011010000100110100000",
    "011100100110011011010010001000101001010010001100000",
    "110011111110000000110001000110011000110001000011000",
    "001111100001111000001111000010000111110000100000101",
    "000000011111111000000000111110000000001111100000011",
    "000000000000000111111111111110000000000000011111111",
    "000000000000000000000000000001111111111111111111111"]}


def no_float(text):
    raise ValueError("float in input: " + text)


def load(name):
    return json.loads((PROB / name).read_text(), parse_float=no_float)


# ---------------------------------------------------------------- part A
def mono_copy(rows, m, n, k, colour):
    """Return a monochromatic K_{k,k} of the given colour ('1' red, '0' blue) or None."""
    if k > m or k > n:
        return None
    colmask = []
    for b in range(n):
        v = 0
        for a in range(m):
            if rows[a][b] == colour:
                v |= 1 << a
        colmask.append(v)
    for cols in itertools.combinations(range(n), k):
        v = colmask[cols[0]]
        for b in cols[1:]:
            v &= colmask[b]
            if not v:
                break
        if v and bin(v).count("1") >= k:
            return cols
    return None


def mono_copy_naive(rows, m, n, k, colour):
    for R in itertools.combinations(range(m), k):
        for C in itertools.combinations(range(n), k):
            if all(rows[a][b] == colour for a in R for b in C):
                return R, C
    return None


def good(w):
    m, n, s, t, rows = w["m"], w["n"], w["s"], w["t"], w["red"]
    assert all(type(x) is int and x >= 1 for x in (m, n, s, t)), w["id"]
    assert isinstance(rows, list) and len(rows) == m, w["id"]
    assert all(isinstance(r, str) and len(r) == n and set(r) <= {"0", "1"} for r in rows), w["id"]
    if mono_copy(rows, m, n, s, "1") is not None:
        return False
    if mono_copy(rows, m, n, t, "0") is not None:
        return False
    return True


# ---------------------------------------------------------------- part C generator
def build_cnf(m, n, s, t, enc):
    """Clauses of the CNF specified in verify_unsat.py's docstring; returns (nvars, clauses)."""
    top = [m * n]
    out = []

    def new():
        top[0] += 1
        return top[0]

    def x(a, b):
        return a * n + b + 1

    for k, sign, mode in ((s, -1, enc[0]), (t, +1, enc[1])):
        if k > m or k > n:
            continue
        for R in itertools.combinations(range(m), k):
            if mode == "d":
                for C in itertools.combinations(range(n), k):
                    out.append([sign * x(a, b) for a in R for b in C])
            elif mode == "c":
                ys = []
                for b in range(n):
                    y = new()
                    ys.append(y)
                    out.append([sign * x(a, b) for a in R] + [y])
                cap = k - 1
                if n > cap:
                    reg = [[new() for _ in range(cap)] for _ in range(n - 1)]
                    out.append([-ys[0], reg[0][0]])
                    out.extend([-reg[0][j]] for j in range(1, cap))
                    for i in range(1, n - 1):
                        out.append([-ys[i], reg[i][0]])
                        out.append([-reg[i - 1][0], reg[i][0]])
                        for j in range(1, cap):
                            out.append([-ys[i], -reg[i - 1][j - 1], reg[i][j]])
                            out.append([-reg[i - 1][j], reg[i][j]])
                        out.append([-ys[i], -reg[i - 1][cap - 1]])
                    out.append([-ys[n - 1], -reg[n - 2][cap - 1]])
            else:
                raise ValueError(mode)

    def lex_le(u, v):
        eq = None
        for i in range(len(u)):
            pre = [] if eq is None else [-eq]
            out.append(pre + [-u[i], v[i]])
            if i + 1 < len(u):
                e = new()
                if eq is not None:
                    out.append([-e, eq])
                out.append([-e, -u[i], v[i]])
                out.append([-e, u[i], -v[i]])
                out.append(pre + [u[i], v[i], e])
                out.append(pre + [-u[i], -v[i], e])
                eq = e

    for a in range(m - 1):
        lex_le([x(a, b) for b in range(n)], [x(a + 1, b) for b in range(n)])
    for b in range(n - 1):
        lex_le([x(a, b) for a in range(m)], [x(a, b + 1) for a in range(m)])
    return top[0], out


def cnf_bytes(nv, clauses):
    parts = ["p cnf %d %d\n" % (nv, len(clauses))]
    for c in clauses:
        parts.append(" ".join(map(str, c)) + " 0\n")
    return "".join(parts).encode("ascii")


# ---------------------------------------------------------------- part D
def exists_good(m, n, s, t):
    for bits in range(1 << (m * n)):
        rows = [format((bits >> (a * n)) & ((1 << n) - 1), "0%db" % n) for a in range(m)]
        if mono_copy_naive(rows, m, n, s, "1") is None and \
                mono_copy_naive(rows, m, n, t, "0") is None:
            return True
    return False


def cadical_sat(data):
    with tempfile.NamedTemporaryFile(suffix=".cnf") as fh:
        fh.write(data)
        fh.flush()
        rc = subprocess.run(["cadical", "-q", fh.name], stdout=subprocess.DEVNULL).returncode
    assert rc in (10, 20), rc
    return rc == 10


def max_columns(m, s, t):
    """Exact, by exhaustive search with integers only: the largest n such that K_{m,n} has a
    good colouring, i.e. the largest multiset of column patterns (subsets of the m rows =
    the red rows) in which every s-set of rows lies in at most s-1 patterns and every t-set
    of rows misses at most t-1 patterns. Requires m >= s + t - 1 (otherwise unbounded).
    Patterns are taken in non-decreasing order (a multiset has one such ordering)."""
    assert m >= s + t - 1
    cons = [(sum(1 << a for a in A), col, k - 1) for k, col in ((s, 1), (t, 0))
            for A in itertools.combinations(range(m), k)]
    hits = [[i for i, (mask, col, _) in enumerate(cons) if (p & mask) == (mask if col else 0)]
            for p in range(1 << m)]
    assert all(hits)  # every pattern uses some constraint, so the search is finite
    left = [c[2] for c in cons]
    best = [0]

    def rec(p0, count):
        if count > best[0]:
            best[0] = count
        for p in range(p0, 1 << m):
            if all(left[i] for i in hits[p]):
                for i in hits[p]:
                    left[i] -= 1
                rec(p, count + 1)
                for i in hits[p]:
                    left[i] += 1

    rec(0, 0)
    return best[0]


def counting_bound(m, s, t):
    """Exact elementary upper bound on n for a good colouring of K_{m,n} (m >= s+t-1).
    A column with r red rows makes C(r,s) row s-sets all red and C(m-r,t) row t-sets all
    blue; each s-set may be all red in at most s-1 columns and each t-set all blue in at
    most t-1. So for any rationals lam, mu >= 0 with lam*C(r,s) + mu*C(m-r,t) >= 1 for all
    r in 0..m:   n <= lam*(s-1)*C(m,s) + mu*(t-1)*C(m,t).
    Returns (floor of the best such bound over the candidate (lam, mu), lam, mu); every
    candidate is re-checked against all r, so the returned bound is proved whatever the
    candidate list is."""
    from fractions import Fraction as Fr
    from math import comb
    A = [(comb(r, s), comb(m - r, t)) for r in range(m + 1)]
    assert all(a or b for a, b in A)
    cands = []
    for (a1, b1) in A:
        for (a2, b2) in A:
            det = a1 * b2 - a2 * b1
            if det:
                cands.append((Fr(b2 - b1, det), Fr(a1 - a2, det)))
    best = None
    for lam, mu in cands:
        if lam < 0 or mu < 0 or any(lam * a + mu * b < 1 for a, b in A):
            continue
        val = lam * (s - 1) * comb(m, s) + mu * (t - 1) * comb(m, t)
        if best is None or val < best[0]:
            best = (val, lam, mu)
    return best[0].numerator // best[0].denominator, best[1], best[2]


def part_d():
    cases = 0
    for (m, s, t, published) in ((3, 2, 2, None), (4, 2, 2, None), (5, 2, 2, None),
                                 (4, 2, 3, 15), (5, 2, 3, 12)):
        nmax = max_columns(m, s, t)
        assert published is None or published == nmax + 1
        assert nmax <= counting_bound(m, s, t)[0]
        for enc in ("dd", "dc", "cd", "cc"):
            for n, want in ((nmax, True), (nmax + 1, False)):
                nv, cl = build_cnf(m, n, s, t, enc)
                assert cadical_sat(cnf_bytes(nv, cl)) == want, (m, n, s, t, enc)
                cases += 1
        print("D: exhaustive search (no SAT): largest good K_{%d,n} for (K_%d%d, K_%d%d) is "
              "n = %d; CNF SAT at n, UNSAT at n+1 in all four encodings" % (m, s, s, t, t, nmax),
              flush=True)
    for s, t in ((2, 2), (2, 3), (3, 2), (3, 3)):
        for m in range(1, 6):
            for n in range(1, 6):
                if m * n > 16:
                    continue
                truth = exists_good(m, n, s, t)
                for enc in ("dd", "dc", "cd", "cc"):
                    nv, cl = build_cnf(m, n, s, t, enc)
                    got = cadical_sat(cnf_bytes(nv, cl))
                    assert got == truth, (m, n, s, t, enc, got, truth)
                    cases += 1
    print("D: %d small CNFs agree with brute force (SAT iff a good colouring exists)" % cases)


# ---------------------------------------------------------------- part E (evidence)
def part_e(maxm, seconds, minm=1, args_out=()):
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp
    from scipy.sparse import lil_matrix

    for (s, t, m) in sorted(CLAIM, key=lambda k: (k[2], k)):
        if m > maxm or m < minm:
            continue
        pats = range(1 << m)
        cons = [(k, A, col) for k, col in ((s, 1), (t, 0))
                for A in itertools.combinations(range(m), k)]
        M = lil_matrix((len(cons), 1 << m))
        ub = np.zeros(len(cons))
        for i, (k, A, col) in enumerate(cons):
            mask = sum(1 << a for a in A)
            for p in pats:
                if (p & mask) == (mask if col else 0):
                    M[i, p] = 1
            ub[i] = k - 1
        r = milp(c=-np.ones(1 << m), constraints=LinearConstraint(M.tocsr(), -np.inf, ub),
                 integrality=np.ones(1 << m), bounds=Bounds(0, np.inf),
                 options={"time_limit": seconds})
        lo, up = CLAIM[(s, t, m)]
        best = None if r.x is None else int(round(-r.fun))
        dual = getattr(r, "mip_dual_bound", None)
        if r.x is not None:  # exact re-check of the colouring HiGHS found
            cols = [p for p in pats for _ in range(int(round(r.x[p])))]
            rows = ["".join("1" if (p >> a) & 1 else "0" for p in cols) for a in range(m)]
            w = {"id": "ilp", "m": m, "n": len(cols), "s": s, "t": t, "red": rows}
            assert len(cols) == best and good(w), "ILP solution is not a good colouring"
            if len(args_out) > 0:
                Path(args_out[0]).joinpath("ilp_W%d_%d_%d%d.json" % (m, best, s, t)).write_text(
                    json.dumps(w))
        print("E: m=%d (K_%d%d, K_%d%d): HiGHS status %d, best n found %s, bound on n %s;"
              " claim says max good n in [%d, %d]" % (m, s, s, t, t, r.status, best,
                                                    None if dual is None else -dual,
                                                    lo - 1, up - 1), flush=True)


# ---------------------------------------------------------------- main
def main():
    args = sys.argv[1:]
    unsat = load("unsat.json")["unsat"]
    if args[:1] == ["small"]:
        part_d()
        return 0
    if args[:1] == ["ilp"]:
        part_e(int(args[1]) if len(args) > 1 else 8, int(args[2]) if len(args) > 2 else 120,
               int(args[3]) if len(args) > 3 else 1, args[4:5])
        return 0
    if args[:1] == ["dump"]:
        d = Path(args[1])
        for e in unsat:
            nv, cl = build_cnf(e["m"], e["n"], e["s"], e["t"], e["encoding"])
            d.joinpath(e["id"] + ".cnf").write_bytes(cnf_bytes(nv, cl))
        return 0

    res = load("result.json")
    wit = res["witnesses"]
    ok = True

    # A
    for w in wit:
        g = good(w)
        if w["m"] * w["n"] <= 200 or (w["m"] <= 9 and w["n"] <= 30):
            rows = w["red"]
            g2 = mono_copy_naive(rows, w["m"], w["n"], w["s"], "1") is None and \
                mono_copy_naive(rows, w["m"], w["n"], w["t"], "0") is None
            assert g == g2, w["id"]
        print("A: %-12s K_{%d,%d} for (K_%d%d, K_%d%d): %s"
              % (w["id"], w["m"], w["n"], w["s"], w["s"], w["t"], w["t"],
                 "good" if g else "NOT GOOD"))
        ok &= g
    assert len({w["id"] for w in wit}) == len(wit)
    extra = good(EXTRA_W8_51_34)
    print("A: review's own K_{8,51} for (K_33, K_44): %s  (so BR_8(K_33, K_44) >= 52; "
          "with part F: 52 <= BR_8 <= 57)" % ("good" if extra else "NOT GOOD"))
    ok &= extra

    # C
    for e in unsat:
        nv, cl = build_cnf(e["m"], e["n"], e["s"], e["t"], e["encoding"])
        h = hashlib.sha256(cnf_bytes(nv, cl)).hexdigest()
        same = (nv, len(cl), h) == (e["cnf_vars"], e["cnf_clauses"], e["cnf_sha256"])
        print("C: %-10s own CNF %d vars %d clauses: %s"
              % (e["id"], nv, len(cl), "matches unsat.json" if same else "DIFFERS"))
        ok &= same

    # B.  good[(s,t)] = set of (m, n) with a recorded good colouring; forced likewise.
    # A good colouring of K_{m,n} transposes to one of K_{n,m} for the same (s, t), and
    # restricts to any K_{m',n'} with m' <= m, n' <= n; forcing goes the other way.
    goodset, forced = {}, {}
    for w in wit:
        goodset.setdefault((w["s"], w["t"]), set()).update({(w["m"], w["n"]), (w["n"], w["m"])})
    for e in unsat:
        forced.setdefault((e["s"], e["t"]), set()).update({(e["m"], e["n"]), (e["n"], e["m"])})

    def bounds(s, t, m):
        lo = 1 + max([n for (mm, n) in goodset.get((s, t), ()) if mm >= m], default=0)
        up = min([n for (mm, n) in forced.get((s, t), ()) if mm <= m], default=None)
        return lo, up

    for key in sorted(CLAIM):
        s, t, m = key
        got = bounds(s, t, m)
        same = got == CLAIM[key]
        print("B: BR_%d(K_%d%d, K_%d%d): records give %s <= BR <= %s; claim %s: %s"
              % (m, s, s, t, t, got[0], got[1], CLAIM[key], "same" if same else "DIFFERENT"))
        ok &= same
        ok &= got[0] >= m  # so the "least n >= m" convention gives the same number
    for v in res["values"]:
        key = (v["s"], v["t"], v["m"])
        if bounds(*key) != (v["value"], v["value"]) or CLAIM.get(key) != (v["value"],) * 2:
            print("B: result.json value", v, "not derivable / not in claim")
            ok = False
    print("B: %d result.json values all derivable and all in the claim" % len(res["values"]))
    # anything the records give beyond the claim (other m for the same pairs)
    for (s, t) in sorted(goodset):
        for m in range(1, 30):
            if (s, t, m) not in CLAIM:
                lo, up = bounds(s, t, m)
                if up is not None and lo > 1:
                    print("B: (unclaimed) least n forcing K_{%d,n} for (K_%d%d, K_%d%d): "
                          "%d..%d" % (m, s, s, t, t, lo, up))
    # F. what the elementary counting bound alone gives for each claimed item
    for key in sorted(CLAIM):
        s, t, m = key
        cb, lam, mu = counting_bound(m, s, t)
        up = CLAIM[key][1]
        note = "equals the claimed upper bound" if cb + 1 == up else (
            "BEATS the claimed upper bound %d" % up if cb + 1 < up else "weaker than claimed %d" % up)
        print("F: BR_%d(K_%d%d, K_%d%d) <= %d by counting (lam=%s, mu=%s): %s"
              % (m, s, s, t, t, cb + 1, lam, mu, note))
        ok &= CLAIM[key][0] <= cb + 1
    print("ALL OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
