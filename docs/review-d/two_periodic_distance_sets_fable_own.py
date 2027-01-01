"""Reviewer's own check of problems/two_periodic_distance_sets (PROOF.md at commit 0bf9b789).

Imports nothing from problems/. Integer arithmetic only (Python ints, numpy unsigned ints).

    python two_periodic_distance_sets_fable_own.py [NMAX] [RECORD]

NMAX (default 24): all subsets of [n] are listed for n <= NMAX.
RECORD (optional): path of the folder's result.json, compared as data with the sets found here.

Parts
  A  the operator from the definition: the graph on the 2^n vectors, its distances, the new set
     (all pairs of vertices for n <= 7, from the zero vector for n <= 11)
  B  the triple criterion of PROOF.md section 1 against real vectors (n <= 16)
  C  all sets of period 1 and 2, the conjecture, and the Proposition, for all n <= NMAX
  D  steps (1) to (7), (14a), (14b) of the proof as statements on sets, all R with n <= 13; steps (8), (9) for all R with n <= 16
  E  the inequalities of steps (7) to (14b) on all numbers, n <= 40
  F  the source's own statements (Propositions 3, 4, 5, Theorem 4, the printed Definition 2)
  W  wrong variants, each of which must be noticed

Prints a count of checks; exits 1 on any failure.
"""

from __future__ import annotations

import json
import sys
import time

import numpy as np

CHECKS = 0
FAILS: list[str] = []


def ok(cond: bool, what: str) -> bool:
    global CHECKS
    CHECKS += 1
    if not cond and len(FAILS) < 40:
        FAILS.append(what)
    return bool(cond)


def elems(mask: int) -> list[int]:
    """Bit i-1 stands for the number i."""
    return [i + 1 for i in range(mask.bit_length()) if mask >> i & 1]


def to_mask(numbers) -> int:
    m = 0
    for i in numbers:
        m |= 1 << (i - 1)
    return m


# ---------------------------------------------------------------- A: the graph itself


def operator_all_pairs(n: int, variant: str = "") -> list[int] | None:
    """T(X) for every X, from the graph on all 2^n vectors, looking at every pair of vertices.

    Returns None if for some X a Hamming distance occurs both among pairs at graph distance <= 2 and among pairs further apart
    (then T would not be well defined as the statement reads it).
    """
    size = 1 << n
    weight = [v.bit_count() for v in range(size)]
    out = []
    for xmask in range(1 << n):
        steps = [z for z in range(1, size) if xmask >> (weight[z] - 1) & 1]
        adj = [0] * size
        for u in range(size):
            a = 0
            for z in steps:
                a |= 1 << (u ^ z)
            adj[u] = a
        far_mask = 0
        near_mask = 0
        for u in range(size):
            ball = adj[u] | 1 << u
            if variant != "distance more than 1":
                for z in steps:
                    ball |= adj[u ^ z]
            for v in range(size):
                if v == u:
                    continue
                d = weight[u ^ v]
                if ball >> v & 1:
                    near_mask |= 1 << (d - 1)
                else:
                    far_mask |= 1 << (d - 1)
        if far_mask & near_mask:
            return None
        out.append(far_mask)
    return out


def operator_from_zero(n: int) -> tuple[list[int], list[int]]:
    """T(X) and the eccentricity of the zero vector in the graph of X (0 if some vertex is not reached), for every X.

    Uses that adding a fixed vector is an automorphism of every such graph, so the zero vector sees everything.
    """
    size = 1 << n
    weight = [v.bit_count() for v in range(size)]
    sphere = [[0] * size for _ in range(n + 1)]  # sphere[k][z]: bitmask of the vertices at Hamming distance k from z
    for z in range(size):
        for v in range(size):
            sphere[weight[z ^ v]][z] |= 1 << v
    t_of = []
    ecc = []
    everything = (1 << size) - 1
    for xmask in range(1 << n):
        ks = elems(xmask)
        adj0 = 0
        for k in ks:
            adj0 |= sphere[k][0]
        ball = 1 | adj0
        level = adj0
        # second step
        nxt = 0
        z = 0
        rest = level
        while rest:
            low = rest & -rest
            z = low.bit_length() - 1
            for k in ks:
                nxt |= sphere[k][z]
            rest ^= low
        ball2 = ball | nxt
        far = 0
        rest = everything & ~ball2
        while rest:
            low = rest & -rest
            far |= 1 << (weight[low.bit_length() - 1] - 1)
            rest ^= low
        t_of.append(far)
        # eccentricity: go on with the search (only needed for part F, n <= 9)
        if n <= 9:
            seen = ball2
            frontier = nxt & ~ball
            depth = 2 if frontier else (1 if adj0 else 0)
            while frontier:
                new = 0
                rest = frontier
                while rest:
                    low = rest & -rest
                    zz = low.bit_length() - 1
                    for k in ks:
                        new |= sphere[k][zz]
                    rest ^= low
                frontier = new & ~seen
                seen |= frontier
                if frontier:
                    depth += 1
            ecc.append(depth if seen == everything else 0)
    return t_of, ecc


# ---------------------------------------------------------------- B: triples


def pair_table_from_vectors(n: int) -> list[list[int]]:
    """tab[a][b]: mask of all c >= 1 such that some vectors of weights a and b add up (mod 2) to one of weight c."""
    tab = [[0] * (n + 1) for _ in range(n + 1)]
    for a in range(1, n + 1):
        p = (1 << a) - 1  # any vector of weight a will do: permuting coordinates keeps weights
        for q in range(1, 1 << n):
            c = (p ^ q).bit_count()
            if c:
                tab[a][q.bit_count()] |= 1 << (c - 1)
    return tab


def good(i: int, j: int, k: int, n: int, variant: str = "") -> bool:
    """PROOF.md section 1: even sum, sum at most 2n, each at most the sum of the other two."""
    if (i + j + k) % 2:
        return False
    if variant != "no bound 2n" and i + j + k > 2 * n:
        return False
    return i <= j + k and j <= i + k and k <= i + j


def pair_table_from_formula(n: int, variant: str = "") -> list[list[int]]:
    tab = [[0] * (n + 1) for _ in range(n + 1)]
    for a in range(1, n + 1):
        for b in range(1, n + 1):
            if variant == "a = b not allowed" and a == b:
                continue
            m = 0
            for c in range(1, n + 1):
                if good(a, b, c, n, variant):
                    m |= 1 << (c - 1)
            tab[a][b] = m
    return tab


def source_square(n: int, s: list[int]) -> int:
    """S^(n,2) as printed in the source, p. 22: |j-k| <= i <= min(j+k, 2n-j-k), i = j+k mod 2."""
    m = 0
    for j in s:
        for k in s:
            for i in range(1, n + 1):
                if abs(j - k) <= i <= min(j + k, 2 * n - j - k) and (i - j - k) % 2 == 0:
                    m |= 1 << (i - 1)
    return m


# ---------------------------------------------------------------- C: all sets


def operator_all_sets(n: int, tab: list[list[int]]) -> np.ndarray:
    """T(X) for all X as a numpy array, from X^2 = union over a <= b in X of tab[a][b]."""
    dtype = np.uint32
    total = 1 << n
    full = dtype(total - 1)
    out = np.empty(total, dtype=dtype)
    chunk = 1 << min(n, 18)
    for start in range(0, total, chunk):
        idx = np.arange(start, start + chunk, dtype=dtype)
        bits = [None] + [(idx >> dtype(a - 1)) & dtype(1) for a in range(1, n + 1)]
        near = idx.copy()
        for a in range(1, n + 1):
            for b in range(a, n + 1):
                if tab[a][b]:
                    near |= (bits[a] & bits[b]) * dtype(tab[a][b])
        out[start : start + chunk] = full & ~near
    return out


def part_c(n: int, t: np.ndarray, record, variant: str = "") -> dict:
    dtype = np.uint32
    total = 1 << n
    idx = np.arange(total, dtype=dtype)
    full = total - 1
    even = dtype(to_mask(range(2, n + 1, 2)))
    odd = dtype(to_mask(range(1, n + 1, 2)))
    tt = t[t]
    info = {}
    info["period1"] = int(np.count_nonzero(t == idx))
    ok(info["period1"] == 0, f"n={n}: a set with T(S) = S")
    ok(int(t[0]) == full and int(t[full]) == 0, f"n={n}: T does not exchange the empty set and [n]")
    ok(not np.any(t & idx), f"n={n}: T(S) meets S")
    fixed = np.flatnonzero(tt == idx)
    fixed = fixed[(fixed != 0) & (fixed != full)]
    info["fixed"] = int(fixed.size)
    bad_parity = even if variant != "no odd number" else odd
    with_even = fixed[(fixed.astype(dtype) & bad_parity) != 0]
    info["fixed_with_even"] = int(with_even.size)
    ok(with_even.size == 0, f"n={n}: fixed point with a number of the excluded parity, e.g. {elems(int(with_even[0])) if with_even.size else ''}")
    # the orbit partner is a fixed point too, and different
    ok(bool(np.all(np.isin(t[fixed], fixed))), f"n={n}: T of a fixed point is not one")
    if record is not None and n <= len(record):
        mine = sorted(elems(int(m)) for m in fixed)
        ok(mine == record[n - 1], f"n={n}: the record differs from the sets found here")
    # Proposition: R nonempty, S = T(R), R inside T(S), S has an even number  =>  least even number of R u S is in R
    r = idx
    s = t
    hyp = (r != 0) & ((s & even) != 0)
    if variant != "Proposition without R in T(S)":
        hyp &= (r & ~tt) == 0
    er = r & even
    es = s & even
    low_r = er & (~er + dtype(1))
    low_s = es & (~es + dtype(1))
    concl = (er != 0) & (low_r < low_s)
    if variant == "Proposition, least even in S":
        concl = ~concl
    viol = np.flatnonzero(hyp & ~concl)
    info["prop_instances"] = int(np.count_nonzero(hyp))
    ok(viol.size == 0, f"n={n}: Proposition fails, e.g. R={elems(int(viol[0])) if viol.size else ''}")
    # steps (5) and (6) on the same instances: R has an even and an odd number
    hyp6 = (r != 0) & ((r & ~tt) == 0)
    ok(not np.any(hyp6 & ((s & even) != 0) & (er == 0)), f"n={n}: step (5) fails")
    ok(not np.any(hyp6 & (er != 0) & ((r & odd) == 0)), f"n={n}: step (6) fails")
    info["fixed_sets"] = fixed
    return info


# ---------------------------------------------------------------- D: steps on sets


def part_d(n: int, t, tab, used: dict, variant: str = "") -> None:
    full = (1 << n) - 1

    def g(a, b, c):
        return tab[a][b] >> (c - 1) & 1

    for rmask in range(1, full + 1):
        smask = int(t[rmask])
        cmask = full & ~(rmask | smask)
        R, S, C = elems(rmask), elems(smask), elems(cmask)
        Rs, Ss, Cs = set(R), set(S), set(C)
        # (1), first half, and (2)
        ok(not rmask & smask and not any(g(a, b, s) for a in R for b in R for s in S), f"n={n} R={R}: step (1), triples (r, r', s)")
        ok(all(any(g(a, b, c) for a in R for b in R) for c in C), f"n={n} R={R}: step (2)")
        used["(1),(2)"] += 1
        inside = not rmask & ~int(t[smask])  # R inside T(S)
        if inside:
            ok(not any(g(a, b, r) for a in S for b in S for r in R), f"n={n} R={R}: step (1), triples (s, s', r)")
            ok(all(z in Cs for r in R for s in S for z in range(1, n + 1) if g(r, s, z)), f"n={n} R={R}: step (3)")
            ok(all(abs(r - s) in Cs for r in R for s in S), f"n={n} R={R}: step (4)")
            used["(3),(4)"] += 1 if S else 0
        evens_r = [v for v in R if v % 2 == 0]
        y = min(evens_r) if evens_r else None
        xs = [v for v in S if v % 2 == (1 if variant == "(7) for odd x" else 0)]
        for x in xs:
            small = [v for v in R if 2 * v < x]
            large = [v for v in R if 2 * v > 2 * n - x]
            # (7): uses only the first half of (1)
            ok(len(small) + len(large) == len(R), f"n={n} R={R} x={x}: step (7)")
            used["(7)"] += 1
            ok(not small or not large or max(small) < min(large), f"n={n} R={R} x={x}: small below large")
            if variant == "(7) for odd x":
                continue
            # (14a): uses (7), (2) and 2x < n
            if 2 * x < n or (variant == "(14a) without 2x < n" and x < n):
                ok(n - x in Ss, f"n={n} R={R} x={x}: step (14a)")
                used["(14a)"] += 1
                # (14b): a large r in R with the parity of n makes (x, n-x, r) good, so r is not in T(S)
                for r in large:
                    if (r - n) % 2 == (1 if variant == "(14b) wrong parity" else 0):
                        ok(g(x, n - x, r) and not int(t[smask]) >> (r - 1) & 1, f"n={n} R={R} x={x} r={r}: step (14b)")
                        used["(14b)"] += 1


def part_d89(n: int, tab, used: dict, variant: str = "") -> None:
    """Steps (8) and (9) as statements on R alone, for all R.

    They use only: every number of R is small or large for x (step (7)), every even number of R is above x, and c lies in R^2
    (step (2)). No R with S = T(R), x in S and n <= 13 reaches them, so x runs over all even numbers, whether or not x is in T(R).
    """
    def g(a, b, c):
        return tab[a][b] >> (c - 1) & 1

    even_mask = to_mask(range(2, n + 1, 2))
    for x in range(2, n + 1, 2):
        middle = to_mask(v for v in range(1, n + 1) if not (2 * v < x or 2 * v > 2 * n - x))
        low_even = to_mask(range(2, x + 1, 2))
        for rmask in range(1, 1 << n):
            if rmask & middle or rmask & low_even or not rmask & even_mask:
                continue
            R = elems(rmask)
            y = min(v for v in R if v % 2 == 0)
            small = [v for v in R if 2 * v < x]
            large = [v for v in R if 2 * v > 2 * n - x]
            small_odd = [v for v in small if v % 2]
            large_odd = [v for v in large if v % 2]
            if small_odd:
                a = max(small_odd)
                c = x - a
                for r1 in R:
                    for tt in R:
                        if g(r1, tt, c) and (r1 % 2 or variant == "(8) r1 even"):
                            bound = 2 * n - (2 if variant == "(8) bound 2n - 2" else 0)
                            ok(tt % 2 == 0 and tt >= y and r1 in large and r1 + y + x - a <= bound, f"n={n} R={R} x={x}: step (8)")
                            used["(8)"] += 1
            if large_odd:
                b = min(large_odd)
                c = 2 * n - x - b
                ok(1 <= c < n and c % 2 == 1 and g(x, b, c), f"n={n} R={R} x={x}: step (9), the number c")
                for r1 in R:
                    for tt in R:
                        if g(r1, tt, c) and r1 % 2:
                            ok(tt % 2 == 0 and tt >= y and r1 in (small if variant != "(9) r1 large" else large), f"n={n} R={R} x={x}: step (9)")
                            used["(9)"] += 1


# ---------------------------------------------------------------- E: steps on numbers


def part_e(nmax: int, used: dict, variant: str = "") -> None:
    for n in range(2, nmax + 1):
        for x in range(2, n + 1, 2):
            def small(v):
                return 2 * v < x

            def large(v):
                return 2 * v > 2 * n - x

            both = [v for v in range(1, n + 1) if small(v) and large(v)]
            sm = [v for v in range(1, n + 1) if small(v)]
            lg = [v for v in range(1, n + 1) if large(v)]
            ok(not both and (not sm or not lg or max(sm) < min(lg)), f"n={n} x={x}: small and large")
            # (7): (t, t, x) is good exactly for the t that are neither small nor large
            for v in range(1, n + 1):
                ok(good(v, v, x, n) == (not small(v) and not large(v)), f"n={n} x={x} t={v}: step (7)")
            used["(7)"] += 1
            # (14a)
            if 2 * x < n or (variant == "(14a) without 2x < n" and x < n):
                m = n - x
                ok(1 <= m <= n and not small(m) and not large(m), f"n={n} x={x}: step (14a), n - x is small or large")
                either = sm + lg
                ok(not any(good(u, v, m, n) for u in either for v in either), f"n={n} x={x}: step (14a), a good triple (t, t', n-x)")
                used["(14a)"] += 1
            for y in range(x + 2, n + 1, 2):
                ok(not small(y), f"n={n} x={x} y={y}: y small")
                if not large(y):
                    continue  # excluded by (7)
                sm_odd = [v for v in sm if v % 2]
                lg_odd = [v for v in lg if v % 2]
                evens = [v for v in range(y, n + 1, 2)]  # the even numbers R may hold
                # (8)
                for a in sm_odd:
                    c = x - a
                    ok(1 <= c <= n and c % 2 == 1 and good(a, x, c, n), f"n={n} x={x} a={a}: step (8), c")
                    for r1 in sm_odd + lg_odd:
                        for t in evens:
                            if good(r1, t, c, n):
                                ok(not (small(r1) and r1 <= a), f"n={n} x={x} y={y} a={a} r1={r1} t={t}: step (8), r1 small")
                                if large(r1):
                                    bound = 2 * n - (2 if variant == "(8) bound 2n - 2" else 0)
                                    ok(r1 + y + x - a <= bound, f"n={n} x={x} y={y} a={a} r1={r1} t={t}: step (8), bound")
                                    used["(8)"] += 1
                # (9)
                for b in lg_odd:
                    c = 2 * n - x - b
                    ok(1 <= c < n and c % 2 == 1 and good(x, b, c, n), f"n={n} x={x} b={b}: step (9), c")
                    for r1 in lg_odd:
                        if r1 >= b:
                            ok(not any(good(r1, t, c, n) for t in evens), f"n={n} x={x} y={y} b={b} r1={r1}: step (9)")
                            used["(9)"] += 1
                # (11) to (14b)
                for a in sm_odd:
                    for b in lg_odd:
                        if b + y + x - a > 2 * n:
                            continue  # (*)
                        ok(a < b, "a < b")
                        if good(a, b, x, n):
                            continue  # forbidden by (1)
                        cases = (a + b + x > 2 * n, x > a + b, b > a + x)
                        ok(any(cases), f"n={n} x={x} y={y} a={a} b={b}: step (11), no case")
                        ok(not cases[0] and not cases[1], f"n={n} x={x} y={y} a={a} b={b}: steps (12), (13)")
                        ok(y < 2 * n - 2 * x, f"n={n} x={x} y={y} a={a} b={b}: step (14), y < 2n - 2x")
                        used["(11)-(13)"] += 1
                        if good(x, x, y, n) and variant != "(14) with (x, x, y) good":
                            continue  # forbidden by (1)
                        ok(2 * x < y < 2 * n - 2 * x and 2 * x < n, f"n={n} x={x} y={y} a={a} b={b}: step (14)")
                        used["(14)"] += 1
                        r = y if (y - n) % 2 == 0 else b
                        if variant == "(14b) wrong parity":
                            r = b if (y - n) % 2 == 0 else y
                        ok(1 <= n - x <= n and good(x, n - x, r, n), f"n={n} x={x} y={y} a={a} b={b}: step (14b)")
                        used["(14b)"] += 1


# ---------------------------------------------------------------- driver


def expect_noticed(name: str, run) -> str:
    """Run a wrong variant; it must add at least one failure. The failures it adds are then removed again."""
    global CHECKS
    before_checks, before = CHECKS, len(FAILS)
    saved = list(FAILS)
    FAILS.clear()
    run()
    noticed = bool(FAILS)
    example = FAILS[0] if FAILS else ""
    FAILS.clear()
    FAILS.extend(saved)
    CHECKS = before_checks
    ok(noticed, f"wrong variant not noticed: {name}")
    return f"  {'noticed' if noticed else 'NOT NOTICED'}: {name}" + (f"  [{example}]" if example else "")


def main() -> int:
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    record = json.loads(open(sys.argv[2]).read()) if len(sys.argv) > 2 else None
    t0 = time.time()

    # --- A
    graph_t: dict[int, list[int]] = {}
    for n in range(1, 8):
        res = operator_all_pairs(n)
        ok(res is not None, f"n={n}: T is not well defined on Hamming distances")
        graph_t[n] = res
    ecc: dict[int, list[int]] = {}
    for n in range(1, 12):
        res, e = operator_from_zero(n)
        if n in graph_t:
            ok(res == graph_t[n], f"n={n}: operator from the zero vector differs from the one over all pairs")
        graph_t[n] = res
        if e:
            ecc[n] = e
    print(f"A  operator from the graph: all pairs n <= 7, from the zero vector n <= 11   [{time.time() - t0:.1f} s]")

    # --- B
    tabs: dict[int, list[list[int]]] = {}
    for n in range(1, max(nmax, 16) + 1):
        formula = pair_table_from_formula(n)
        if n <= 16:
            ok(pair_table_from_vectors(n) == formula, f"n={n}: good triples differ from the weights of real vectors")
        tabs[n] = formula
        if n <= 9:
            ok(all(source_square(n, elems(m)) == _square(n, m, formula) for m in range(1 << n)), f"n={n}: S^(n,2) of the source differs")
    print(f"B  good triples = weights of sums of real vectors, n <= 16; S^(n,2) as printed in the source, n <= 9   [{time.time() - t0:.1f} s]")

    # --- C
    counts = []
    t_arr: dict[int, np.ndarray] = {}
    fixed_sets: dict[int, np.ndarray] = {}
    prop_total = 0
    for n in range(1, nmax + 1):
        t = operator_all_sets(n, tabs[n])
        if n in graph_t:
            ok(t.tolist() == graph_t[n], f"n={n}: T from triples differs from T from the graph")
        info = part_c(n, t, record)
        counts.append(info["fixed"])
        prop_total += info["prop_instances"]
        fixed_sets[n] = info["fixed_sets"]
        if n <= 16:
            t_arr[n] = t
        print(f"   n={n:2d}: period 1: {info['period1']}, fixed points (period 2): {info['fixed']}, with an even number: {info['fixed_with_even']}, "
              f"Proposition instances: {info['prop_instances']}   [{time.time() - t0:.1f} s]", flush=True)
    print(f"C  all subsets for n <= {nmax}: counts {counts}; Proposition instances {prop_total}")
    if record is not None:
        print(f"   record compared for n <= {len(record)}")

    # --- D
    used_d = dict.fromkeys(("(1),(2)", "(3),(4)", "(7)", "(8)", "(9)", "(14a)", "(14b)"), 0)
    for n in range(1, 14):
        part_d(n, t_arr[n], pair_table_from_vectors(n), used_d)
    for n in range(1, 17):
        part_d89(n, pair_table_from_vectors(n), used_d)
    ok(min(used_d.values()) >= 10, f"steps on sets: too few examples {used_d}")
    print(f"D  steps on sets, all R with n <= 13 (steps (8), (9): n <= 16): examples {used_d}   [{time.time() - t0:.1f} s]")

    # --- E
    used_e = dict.fromkeys(("(7)", "(8)", "(9)", "(11)-(13)", "(14)", "(14a)", "(14b)"), 0)
    part_e(40, used_e)
    ok(min(used_e.values()) >= 10, f"steps on numbers: too few examples {used_e}")
    print(f"E  steps on numbers, n <= 40: examples {used_e}   [{time.time() - t0:.1f} s]")

    # --- F: the source
    f_count = 0
    for n in range(1, min(nmax, 16) + 1):
        fs = {int(m) for m in fixed_sets[n]}
        t = t_arr[n]
        full = (1 << n) - 1
        even = to_mask(range(2, n + 1, 2))
        odd = to_mask(range(1, n + 1, 2))
        # p. 27: none for n <= 4 and n = 8, some otherwise
        ok((len(fs) == 0) == (n <= 4 or n == 8), f"n={n}: source says fixed points exist exactly for n >= 5, n != 8")
        # Proposition 3, with |n - 2k| <= 1 (printed: >= 1, which fails for n = 7, k = 5)
        for k in range(3, n + 1, 2):
            if abs(n - 2 * k) <= 1:
                ok(to_mask([k]) in fs and to_mask([k - 2, k + 2]) in fs, f"n={n} k={k}: source Proposition 3")
                ok(to_mask([k - 2]) not in fs and to_mask([k + 2]) not in fs, f"n={n} k={k}: source Proposition 3, minimal")
                f_count += 1
        # Proposition 5
        if n % 4 == 0 and n // 4 >= 3:
            k = n // 4
            ok(to_mask([2 * k - 1, 2 * k + 1]) in fs and to_mask([2 * k - 3, 2 * k + 3]) in fs, f"n={n}: source Proposition 5")
            f_count += 1
        # Proposition 4, and Theorem 4 for sets of odd numbers
        for m in range(1, full):
            if m & ~even == 0 or even & ~m == 0:
                ok(m not in fs, f"n={n}: source Proposition 4")
            if m & ~odd == 0 and n <= 13:
                sq1 = _square(n, m, tabs[n])
                sq2 = _square(n, odd & ~m, tabs[n])
                ok((m in fs) == (sq1 == even and sq2 == even), f"n={n} S={elems(m)}: source Theorem 4")
        f_count += 1
    # Definition 2 as printed in the copy on the journal's site: "diam(G_n(S)) = 3"
    literal_even = None
    for n in range(1, 10):
        fs = {int(m) for m in fixed_sets[n]}
        full = (1 << n) - 1
        even = to_mask(range(2, n + 1, 2))
        diam3 = {m for m in range(1, full) if ecc[n][m] == 3}
        ok(fs <= diam3, f"n={n}: a fixed point whose graph does not have diameter 3")
        ok(fs == {m for m in diam3 if ecc[n][int(t_arr[n][m])] == 3 and not m & even}, f"n={n}: fixed points are not the odd sets with both diameters 3")
        with_even = sorted(m for m in diam3 if m & even)
        if with_even and literal_even is None:
            literal_even = (n, elems(with_even[0]), len(with_even))
    ok(literal_even is not None and literal_even[0] == 5, "the printed reading diam = 3 was expected to allow even numbers from n = 5 on")
    # the source says (p. 27) that there is no fixed point for n <= 4; read literally, {1} would be one for n = 3 (the 3-cube)
    ok(ecc[3][to_mask([1])] == 3 and not fixed_sets[3].size, "n=3: {1} was expected to have diameter 3 and not to be a fixed point")
    # Proposition 3 as printed has |n - 2k| >= 1; that fails for n = 7, k = 5
    ok(to_mask([5]) not in {int(m) for m in fixed_sets[7]} and abs(7 - 2 * 5) >= 1, "n=7: {5} was expected not to be a fixed point")
    print(f"F  source: Propositions 3 (with <=), 4, 5, Theorem 4, n <= 16 ({f_count} groups). Printed Definition 2 read literally (diameter 3 only): "
          f"first set with an even number at n={literal_even[0]}: {literal_even[1]} ({literal_even[2]} such sets there); "
          f"n=3: {{1}} has diameter 3 but T(T({{1}})) = {elems(int(t_arr[3][int(t_arr[3][1])]))}; Proposition 3 as printed (>= 1) fails for n=7, k=5   [{time.time() - t0:.1f} s]")

    # --- W: wrong variants
    print("W  wrong variants (each must be noticed):")
    lines = []

    def w_graph(variant):
        def run():
            for n in range(1, 7):
                ok(operator_all_pairs(n, variant) == graph_t[n], f"n={n}: operator differs")
        return run

    def w_table(variant):
        def run():
            for n in range(1, 10):
                ok(operator_all_sets(n, pair_table_from_formula(n, variant)).tolist() == graph_t[n], f"n={n}: T from triples differs from the graph")
        return run

    def w_c(variant, upto=12):
        def run():
            for n in range(1, upto + 1):
                part_c(n, operator_all_sets(n, tabs[n]), None, variant)
        return run

    def w_d(variant):
        def run():
            u = dict.fromkeys(used_d, 0)
            for n in range(1, 14):
                if variant.startswith(("(8)", "(9)")):
                    part_d89(n, pair_table_from_vectors(n), u, variant)
                else:
                    part_d(n, t_arr[n], pair_table_from_vectors(n), u, variant)
        return run

    def w_e(variant):
        def run():
            part_e(20, dict.fromkeys(used_e, 0), variant)
        return run

    def w_count():
        ok(counts[8] == 13, "n=9: 13 fixed points claimed")

    for name, run in [
        ("operator 'distance more than 1'", w_graph("distance more than 1")),
        ("good triples without the bound i + j + k <= 2n", w_table("no bound 2n")),
        ("X^2 without a = b", w_table("a = b not allowed")),
        ("fixed points contain no odd number", w_c("no odd number")),
        ("Proposition without the hypothesis R inside T(S)", w_c("Proposition without R in T(S)")),
        ("Proposition with 'lies in S'", w_c("Proposition, least even in S")),
        ("13 fixed points for n = 9", w_count),
        ("step (7) for an odd x", w_d("(7) for odd x")),
        ("step (14a) without 2x < n, on sets", w_d("(14a) without 2x < n")),
        ("step (14b) with r of the other parity, on sets", w_d("(14b) wrong parity")),
        ("step (8) with the bound 2n - 2, on sets", w_d("(8) bound 2n - 2")),
        ("step (8) with r1 the even one, on sets", w_d("(8) r1 even")),
        ("step (9) with r1 large, on sets", w_d("(9) r1 large")),
        ("step (8) with the bound 2n - 2, on numbers", w_e("(8) bound 2n - 2")),
        ("step (14a) without 2x < n, on numbers", w_e("(14a) without 2x < n")),
        ("step (14) when (x, x, y) may be good", w_e("(14) with (x, x, y) good")),
        ("step (14b) with r of the other parity, on numbers", w_e("(14b) wrong parity")),
    ]:
        line = expect_noticed(name, run)
        lines.append(line)
        print(line)

    print(f"\nchecks: {CHECKS}, failures: {len(FAILS)}, time {time.time() - t0:.1f} s")
    for f in FAILS:
        print("FAIL:", f)
    return 1 if FAILS else 0


def _square(n: int, mask: int, tab) -> int:
    xs = elems(mask)
    m = 0
    for a in xs:
        for b in xs:
            m |= tab[a][b]
    return m


if __name__ == "__main__":
    raise SystemExit(main())
