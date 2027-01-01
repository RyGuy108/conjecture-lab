# MODEL: claude-fable-5-2
"""Audit of two things in problems/kneser_damage_number:
  (A) the sentence under "Dead ends" in RESULT.md: for n = 2k+1, if the sum over the undamaged
      vertices F of delta_F (delta_F - 2) is >= 0, the target follows from the eigenvalues;
      and the condition fails for the Petersen graph;
  (B) offci/closed_family.cpp.

Auditor: account D, model claude-fable-5-2, 2027-01-01.  Run:
    python3 <this file> OUTDIR
OUTDIR holds two compiled programs:
    kneser_damage_number_audit_fable_own   (cc -O3, from ..._own.c; my own search)
    closed_family_folder_copy               (g++ -O3, the folder's closed_family.cpp, unchanged)
Integers only.

(A) Re-derivation (in AUDIT_kneser_damage_number.md).  Here, from the definitions:
  A1. KG(2k+1, k), k = 2, 3, 4: the adjacency matrix A satisfies
      prod_{i=0..k} (A - (-1)^i (k+1-i) I) = 0 and (A + k)(A - (k-1)) (A - (k+1)) ... exact;
      so the eigenvalues other than k+1 lie in [-k, k-1].
  A2. The inequality used, for EVERY vertex set U (u = |U|, V vertices, x its indicator):
          |Ax|^2 + x'Ax - k(k-1) u  <=  2 (2k+1) u^2 / V
      exactly, on all 1024 sets of the Petersen graph and on random sets for k = 3, 4.
  A3. For every family D of the Petersen graph in which each member has at most one neighbour
      outside (= closed, all near): S = sum over F outside D of delta_F (delta_F - 2);
      "S >= 0 implies |D| >= 2 C(2k-1, k-1) = 6"; the families with 5 members have S < 0.
      The same implication on closed families of KG(7,3) and KG(9,4) made by closing random
      seeds.  Planted: with (delta_F - 1) in place of (delta_F - 2) the implication is false.
(B) The smallest closed family by my own search (no symmetry) against closed_family.cpp for
    every B, where both finish; planted wrong variants of the search.
"""

from __future__ import annotations

import itertools
import random
import subprocess
import sys
import time
from math import comb

OUT = sys.argv[1]
FAILS = []
T0 = time.time()


def check(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL:", what)


def kneser(n, k):
    verts = [frozenset(c) for c in itertools.combinations(range(n), k)]
    idx = {v: i for i, v in enumerate(verts)}
    nbr = [[j for j, w in enumerate(verts) if not (v & w)] for v in verts]
    return verts, idx, nbr


def matmul(A, B):
    n = len(A)
    Bt = list(zip(*B))
    return [[sum(a * b for a, b in zip(row, col)) for col in Bt] for row in A]


def part_a1():
    print("A1. Eigenvalues of KG(2k+1, k), exactly")
    for k in (2, 3, 4):
        verts, idx, nbr = kneser(2 * k + 1, k)
        V = len(verts)
        A = [[0] * V for _ in range(V)]
        for i in range(V):
            for j in nbr[i]:
                A[i][j] = 1
        check(all(len(x) == k + 1 for x in nbr), "degree")
        eig = [(-1) ** i * (k + 1 - i) for i in range(k + 1)]
        P = [[int(i == j) for j in range(V)] for i in range(V)]
        for lam in eig:
            M = [[A[i][j] - (lam if i == j else 0) for j in range(V)] for i in range(V)]
            P = matmul(P, M)
        zero = all(x == 0 for row in P for x in row)
        # no proper sub-product vanishes on the all-ones vector's complement: not needed; only the range matters
        check(zero, f"k={k}: the product over the stated eigenvalues is not 0")
        print(f"   k={k}: V={V}, degree {k + 1}; prod (A - lambda) over lambda = {eig} is the zero matrix: {zero}; "
              f"so every eigenvalue is one of these, and those other than {k + 1} lie in [{-k}, {k - 1}]"
              f" (the eigenvalue {k + 1} is simple: the graph is connected)")


def quantities(nbr, U):
    """u, e (edges between U and its complement), sum of delta^2 over U, sum of rho^2 over the complement,
    where delta_F = neighbours outside U (F in U) and rho_R = neighbours in U (R outside U)."""
    inU = set(U)
    e = s2 = r2 = 0
    for v in range(len(nbr)):
        c = sum(w in inU for w in nbr[v])
        if v in inU:
            d = len(nbr[v]) - c
            e += d
            s2 += d * d
        else:
            r2 += c * c
    return len(inU), e, s2, r2


def spectral_ok(k, V, nbr, U):
    """|Ax|^2 + x'Ax - k(k-1)u <= 2(2k+1)u^2/V, times V, in integers."""
    u, e, s2, r2 = quantities(nbr, U)
    # (Ax)_F = (k+1) - delta_F on U, rho_R outside
    ax2 = u * (k + 1) ** 2 - 2 * (k + 1) * e + s2 + r2
    xax = (k + 1) * u - e
    return V * (ax2 + xax - k * (k - 1) * u) <= 2 * (2 * k + 1) * u * u


def part_a2():
    print("A2. The inequality from the eigenvalues, for every vertex set")
    rng = random.Random(3)
    for k in (2, 3, 4):
        verts, idx, nbr = kneser(2 * k + 1, k)
        V = len(verts)
        if k == 2:
            sets = [[i for i in range(V) if mask >> i & 1] for mask in range(1 << V)]
        else:
            sets = [rng.sample(range(V), rng.randint(0, V)) for _ in range(20000)]
            # structured sets too: stars and unions of stars
            for p in range(2 * k + 1):
                sets.append([i for i, v in enumerate(verts) if p in v])
                for q in range(p):
                    sets.append([i for i, v in enumerate(verts) if (p in v) != (q in v)])
                    sets.append([i for i, v in enumerate(verts) if (p in v) == (q in v)])
        bad = sum(not spectral_ok(k, V, nbr, U) for U in sets)
        tight = 0
        for U in sets:
            u, e, s2, r2 = quantities(nbr, U)
            ax2 = u * (k + 1) ** 2 - 2 * (k + 1) * e + s2 + r2
            tight += V * (ax2 + (k + 1) * u - e - k * (k - 1) * u) == 2 * (2 * k + 1) * u * u
        check(bad == 0, f"k={k}: the inequality fails on {bad} sets")
        print(f"   k={k}: {len(sets)} sets ({'all' if k == 2 else 'random and structured'}): fails on {bad}; equality on {tight}")
    # planted: with the range [-k, k-2] (wrong second eigenvalue) the matching inequality must fail somewhere
    k = 2
    verts, idx, nbr = kneser(5, 2)
    V = 10
    bad = 0
    for mask in range(1 << V):
        U = [i for i in range(V) if mask >> i & 1]
        u, e, s2, r2 = quantities(nbr, U)
        ax2 = u * (k + 1) ** 2 - 2 * (k + 1) * e + s2 + r2
        xax = (k + 1) * u - e
        # (A + k)(k-2 - A) >= 0 off the constants would give |Ax|^2 + 2 x'Ax - k(k-2) u <= [(k+1)^2 + 2(k+1) - k(k-2)] u^2/V
        bad += V * (ax2 + 2 * xax - k * (k - 2) * u) > ((k + 1) ** 2 + 2 * (k + 1) - k * (k - 2)) * u * u
    print(f"   planted (second eigenvalue taken as k-2 instead of k-1): the matching inequality fails on {bad} sets of the Petersen graph")
    check(bad > 0, "planted wrong eigenvalue not caught")


def is_closed(nbr, D):
    inD = set(D)
    return bool(inD) and all(sum(w not in inD for w in nbr[v]) <= 1 for v in inD)


def is_closed_by_stars(verts, idx, n, k, D):
    """The definition of closed_family.cpp and Lemma 2: each R in D has y outside R with the star of (R, y) in D."""
    inD = set(D)
    if not inD:
        return False
    for r in inD:
        R = verts[r]
        ok = False
        for y in range(n):
            if y in R:
                continue
            if all(idx[F] in inD for F in verts if y in F and not (F & R)):
                ok = True
                break
        if not ok:
            return False
    return True


def S_of(nbr, D, c=2):
    inD = set(D)
    tot = 0
    for v in range(len(nbr)):
        if v not in inD:
            d = sum(w in inD for w in nbr[v])
            tot += d * (d - c)
    return tot


def part_a3():
    print("A3. The sentence on sum delta_F (delta_F - 2), on closed families")
    k = 2
    verts, idx, nbr = kneser(5, 2)
    V = 10
    target = 2 * comb(2 * k - 1, k - 1)
    by_size = {}
    viol = viol1 = 0
    both = 0
    for mask in range(1, 1 << V):
        D = [i for i in range(V) if mask >> i & 1]
        c1 = is_closed(nbr, D)
        c2 = is_closed_by_stars(verts, idx, 5, 2, D)
        check(c1 == c2, "the two definitions of closed differ (Petersen)")
        if not c1:
            continue
        both += 1
        s = S_of(nbr, D)
        by_size.setdefault(len(D), []).append(s)
        viol += s >= 0 and len(D) < target
        viol1 += S_of(nbr, D, 1) >= 0 and len(D) < target
    check(viol == 0, "the implication fails on the Petersen graph")
    check(viol1 > 0, "planted (delta - 1) not caught")
    print(f"   Petersen graph: {both} closed families among the 1023 nonempty sets; target {target}; by size: "
          + "; ".join(f"{sz}: {len(v)} families, S in {sorted(set(v))}" for sz, v in sorted(by_size.items())))
    print(f"   'S >= 0 implies |D| >= {target}': violated by {viol} families; every family with fewer than {target} members has S < 0: "
          f"{all(s < 0 for sz, v in by_size.items() if sz < target for s in v)}")
    print(f"   planted (delta_F - 1 in place of delta_F - 2): 'implication' violated by {viol1} families")
    rng = random.Random(9)
    for k in (3, 4):
        n = 2 * k + 1
        verts, idx, nbr = kneser(n, k)
        V = len(verts)
        target = 2 * comb(2 * k - 1, k - 1)
        fams = set()
        for trial in range(4000 if k == 3 else 1500):
            D = set(rng.sample(range(V), rng.randint(1, 3)))
            # close: give each member with two or more neighbours outside a random label
            changed = True
            while changed:
                changed = False
                for r in sorted(D):
                    out = [w for w in nbr[r] if w not in D]
                    if len(out) > 1:
                        keep = rng.choice(out)
                        D |= {w for w in out if w != keep}
                        changed = True
            fams.add(frozenset(D))
        # the extremal family
        fams.add(frozenset(i for i, v in enumerate(verts) if (0 in v) != (1 in v)))
        viol = 0
        sizes = {}
        for D in fams:
            check(is_closed(nbr, D) and is_closed_by_stars(verts, idx, n, k, D), "closure produced a family that is not closed")
            s = S_of(nbr, D)
            viol += s >= 0 and len(D) < target
            sizes.setdefault(len(D), set()).add(s >= 0)
            check(len(D) >= (V + 1) // 2, "a closed family below V/2 (Theorem B)")
        check(viol == 0, f"k={k}: the implication fails")
        ext = frozenset(i for i, v in enumerate(verts) if (0 in v) != (1 in v))
        print(f"   KG({n},{k}): {len(fams)} distinct closed families from random seeds, sizes {min(sizes)} to {max(sizes)} "
              f"(target {target}, V = {V}); implication violated by {viol}; smallest size with S >= 0: "
              f"{min(sz for sz, v in sizes.items() if True in v)}; extremal family (exactly one of two points): "
              f"size {len(ext)}, S = {S_of(nbr, ext)}")
    return


def run(exe, *args, limit=None):
    t = time.time()
    try:
        r = subprocess.run([exe, *map(str, args)], capture_output=True, text=True, timeout=limit)
    except subprocess.TimeoutExpired:
        return None, time.time() - t
    return r.stdout.strip(), time.time() - t


def part_b():
    print("B. closed_family.cpp against my own search")
    own = OUT + "/kneser_damage_number_audit_fable_own"
    theirs = OUT + "/closed_family_folder_copy"
    # brute force from the definition for the Petersen graph
    verts, idx, nbr = kneser(5, 2)
    best = min(bin(mask).count("1") for mask in range(1, 1 << 10)
               if is_closed_by_stars(verts, idx, 5, 2, [i for i in range(10) if mask >> i & 1]))
    print(f"   Petersen graph, all 1023 sets by the definition: smallest closed family has {best} members")
    check(best == 5, "Petersen minimum")
    planted = {"p": 0, "q": 0, "o": 0}
    for n, k, lo, hi, expect in [(5, 2, 1, 10, 5), (7, 3, 10, 24, 20), (8, 3, 22, 34, 30)]:
        verts, idx, nbr = kneser(n, k)
        rows = []
        first = {}
        for B in range(lo, hi + 1):
            a, ta = run(own, n, k, B, "a")
            s, ts = run(own, n, k, B, "s")
            t, tt = run(theirs, n, k, B)
            ea, es = a.startswith("exists"), s.startswith("exists")
            et = ": exists" in t
            check(ea == es == et, f"({n},{k}) B={B}: mine without symmetry {ea}, mine with the two starts {es}, closed_family.cpp {et}")
            check(ea == (B >= expect), f"({n},{k}) B={B}: answer {ea}, expected threshold {expect}")
            if ea:
                fam = [int(x) for x in a.split("\n")[0].split(":")[1].split()]
                D = [idx[frozenset(i for i in range(n) if m >> i & 1)] for m in fam]
                check(len(D) <= B and is_closed_by_stars(verts, idx, n, k, D), f"({n},{k}) B={B}: my family is not closed")
            for mode in planted:
                w, _ = run(own, n, k, B, mode)
                if w.startswith("exists") != ea:
                    planted[mode] += 1
            rows.append((B, ea, a.split("nodes ")[1], s.split("nodes ")[1], t.split(", ")[-1], round(ta, 1), round(tt, 1)))
        thr = min(B for B, ea, *_ in rows if ea)
        print(f"   ({n},{k}): B = {lo}..{hi}: the three programs agree for every B; smallest B with a family: {thr} "
              f"(2 C(n-2,k-1) = {2 * comb(n - 2, k - 1)})")
        for B, ea, na, ns, nt, ta, tt in rows:
            if B in (thr - 1, thr):
                print(f"      B={B}: {'exists' if ea else 'none'}; nodes: mine without symmetry {na} ({ta} s), mine with the two "
                      f"starts {ns}, closed_family.cpp {nt} ({tt} s)")
    print(f"   planted: answers that differ from the right one: only the start with label 0: {planted['p']}; only the start "
          f"with label 2k: {planted['q']}; bound B - 1: {planted['o']}")
    check(planted["o"] > 0, "planted off-by-one not caught")
    check(planted["p"] + planted["q"] > 0, "dropping one of the two starts never changed an answer")
    # (9,4): the recorded row that finishes.  closed_family.cpp prints no family, so the answer
    # "exists" is checked against the family "exactly one of two points", built from the definition.
    t, tt = run(theirs, 9, 4, 70)
    verts, idx, nbr = kneser(9, 4)
    ext = [i for i, v in enumerate(verts) if (0 in v) != (1 in v)]
    check(": exists" in t and is_closed_by_stars(verts, idx, 9, 4, ext) and len(ext) == 70, "(9,4) B=70")
    print(f"   (9,4) B=70: closed_family.cpp: {t} ({tt:.1f} s); the family 'exactly one of two points' has {len(ext)} "
          f"members and is closed by the definition")
    # my own search and the folder's program below the threshold, each stopped after LIMIT seconds
    LIMIT = 150
    s, ts = run(own, 9, 4, 70, "s", limit=LIMIT)
    print(f"   (9,4) B=70, mine with the two starts: "
          f"{'not finished in %d s (stopped)' % LIMIT if s is None else s.split(chr(10))[0][:12] + '... (%.1f s)' % ts}")
    if s is not None:
        check(s.startswith("exists"), "(9,4) B=70, mine")
    for B in (62, 69):
        t, tt = run(theirs, 9, 4, B, limit=LIMIT)
        print(f"   (9,4) B={B}: closed_family.cpp: {'not finished in %d s (stopped)' % LIMIT if t is None else t + ' (%.1f s)' % tt}")
        if t is not None:
            check(": none" in t, f"(9,4) B={B}")


if __name__ == "__main__":
    for part in (part_a1, part_a2, part_a3, part_b):
        t = time.time()
        part()
        print(f"   [{time.time() - t:.1f} s]", flush=True)
    print(f"total {time.time() - T0:.1f} s")
    if FAILS:
        print(f"AUDIT PROGRAM: {len(FAILS)} FAILURES")
        sys.exit(1)
    print("AUDIT PROGRAM: all checks passed")
