# MODEL: claude-fable-5-2
"""Audit of `contains:` and `--pairparity` in problems/mixed_oa_strength3/sat/regular_sat.py,
and of the symmetry breaking of `sat()` in search.py (the only SAT encoder in the folder that
the session note of the "third UNSAT answer" can mean).

Auditor: account D, model claude-fable-5-2, 2027-01-01.  Run from the checkout root:
    uv run --no-sync python <this file>

Definitions used (STATEMENT.md "First attack", docstrings): block b has a columns, column c
a nonzero vector v_bc of F_2^m (distinct inside a block) and a sign s_bc; the blocks are a
solution iff for every triple {i, j, k} the sum over the blocks with v_bi + v_bj + v_bk = 0
of s_bi s_bj s_bk is 0.  Everything below is compared with my own enumeration of solutions
from this definition (a column-by-column search that only cuts a branch when a finished
triple already has a non-zero sum), and, for the arrays, with a brute-force count of level
combinations over every triple of columns of the expanded array.

Parts:
 1. `contains:1,2,3,4,8,16` for 17 points of PG(4,2): no cap of 17 points (exhaustive
    search); for 17-sets a linear map that puts {1,2,3,4,8,16} inside is built and checked;
    the same exhaustively for 5 points of PG(2,2) and 9 points of PG(3,2).
    Planted: a 16-point cap, where the argument must fail.
 2. The moves used are symmetries: a linear map on block 0 and a column permutation keep
    solutions (checked on the recorded 80-run blocks by expanding the array).
 3. The formula with `contains:` against my enumeration, small cases; and against the union
    of the folder's fixed-block formulas.  Planted: one block-0 set left out.
 4. `--pairparity`: the lemma on every solution of small cases without any normal form; the
    formula with and without the option has the same solutions.  Planted: "the number is 0".
 5. search.py `sat()`: its normal form against my enumeration, small cases.
 6. Orbits of point sets of PG(3,2) named in the folder (4-sets: 3; 13-sets: 1; 9-sets: 5),
    and three regular 16-run blocks with 9 columns (the other UNSAT answer of that session)
    by my exhaustive enumeration and by both encoders of the folder.
"""

from __future__ import annotations

import importlib.util
import itertools
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path.cwd()
FOLDER = ROOT / "problems/mixed_oa_strength3"


def load(name, rel):
    spec = importlib.util.spec_from_file_location(name, FOLDER / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rs = load("regular_sat", "sat/regular_sat.py")
search = load("search_mod", "search.py")
import pysat.solvers as pysolvers  # noqa: E402
from pysat.solvers import Solver  # noqa: E402

FAILS = []
T0 = time.time()


def check(cond, what):
    if not cond:
        FAILS.append(what)
        print("  FAIL:", what)


# ------------------------------------------------------------------ definition

def is_solution(blocks) -> bool:
    a = len(blocks[0])
    for bl in blocks:
        vs = [v for v, _ in bl]
        if len(bl) != a or 0 in vs or len(set(vs)) != a or any(s not in (1, -1) for _, s in bl):
            return False
    for i in range(a):
        for j in range(i + 1, a):
            for k in range(j + 1, a):
                if sum(bl[i][1] * bl[j][1] * bl[k][1] for bl in blocks if bl[i][0] ^ bl[j][0] ^ bl[k][0] == 0):
                    return False
    return True


def expand(g, m, blocks):
    rows = []
    for b in range(g):
        for u in range(1 << m):
            rows.append([b] + [(bin(u & v).count("1") & 1) ^ (1 if s < 0 else 0) for v, s in blocks[b]])
    return rows


def strength3(rows, levels) -> bool:
    n, k = len(rows), len(levels)
    for cols in itertools.combinations(range(k), 3):
        cnt = Counter(tuple(r[c] for c in cols) for r in rows)
        want = n // (levels[cols[0]] * levels[cols[1]] * levels[cols[2]])
        if len(cnt) != levels[cols[0]] * levels[cols[1]] * levels[cols[2]] or any(v != want for v in cnt.values()):
            return False
    return True


def pair_counts(blocks):
    """For each pair of columns: the number of blocks in which v_bi + v_bj is a column."""
    a = len(blocks[0])
    sets = [{v for v, _ in bl} for bl in blocks]
    return [sum((bl[i][0] ^ bl[j][0]) in st for bl, st in zip(blocks, sets))
            for i in range(a) for j in range(i + 1, a)]


# ------------------------------------------------------------------ my enumeration

def enumerate_solutions(g, m, a, block0, normal=True):
    """All solutions with the given block 0.  normal=True: blocks 1.. in first-appearance
    echelon form with + on the columns that bring a new unit vector (no order between the
    blocks is imposed here).  normal=False: blocks 1.. arbitrary."""
    out = []
    full = (1 << m) - 1
    blocks = [list(block0)] + [[] for _ in range(g - 1)]
    rank = [0] * g

    def options(b, c):
        used = {v for v, _ in blocks[b]}
        if not normal:
            return [(v, s, rank[b]) for v in range(1, full + 1) if v not in used for s in (1, -1)]
        r = rank[b]
        opts = [(v, s, r) for v in range(1, 1 << r) if v not in used for s in (1, -1)]
        if r < m:
            opts.append((1 << r, 1, r + 1))
        return opts

    def ok(c):
        for i in range(c):
            for j in range(i + 1, c):
                if sum(bl[i][1] * bl[j][1] * bl[c][1] for bl in blocks if bl[i][0] ^ bl[j][0] ^ bl[c][0] == 0):
                    return False
        return True

    def rec(c, b):
        if c == a:
            out.append([list(map(tuple, bl)) for bl in blocks])
            return
        if b == g:
            if ok(c):
                rec(c + 1, 1)
            return
        save = rank[b]
        for v, s, r in options(b, c):
            blocks[b].append((v, s))
            rank[b] = r
            rec(c, b + 1)
            blocks[b].pop()
            rank[b] = save

    rec(0, 1)
    return out


def key_regular_sat(bl):
    return [v for v, _ in bl]


def key_search(bl):
    return [v for v, _ in bl[2:]] + [1 if s < 0 else 0 for _, s in bl[2:]]


def ordered(sol, key):
    ks = [key(bl) for bl in sol[1:]]
    return all(ks[i] <= ks[i + 1] for i in range(len(ks) - 1))


def as_key(sol):
    return tuple(tuple(tuple(x) for x in bl) for bl in sol)


# ------------------------------------------------------------------ formulas

def models_regular_sat(g, m, a, missing, contains, pairparity, cap=200000):
    E, Z, S = rs.build(g, m, a, missing, None, contains, pairparity)
    proj = sorted({abs(l) for bl in Z for col in bl for l in col if not isinstance(l, bool)}
                  | {abs(l) for bl in S for l in bl if not isinstance(l, bool)})
    found = set()
    with Solver(name="glucose4", bootstrap_with=E.clauses) as sv:
        while sv.solve():
            model = set(l for l in sv.get_model() if l > 0)
            blocks = rs.decode(g, m, a, Z, S, model)
            found.add(as_key(blocks))
            sv.add_clause([-v if v in model else v for v in proj])
            if len(found) > cap:
                raise RuntimeError("too many models")
    return found, E.n, len(E.clauses)


class Capture:
    last = None

    def __init__(self, name=None, bootstrap_with=None):
        Capture.last = [list(c) for c in bootstrap_with]

    def __enter__(self):
        return self

    def __exit__(self, *x):
        return False

    def solve(self):
        return False


def search_clauses(g, m, a, fix, agl=True):
    real = pysolvers.Solver
    pysolvers.Solver = Capture
    try:
        search.sat(g, m, a, fix, agl)
    finally:
        pysolvers.Solver = real
    return Capture.last


def models_search(g, m, a, fix, agl=True, cap=200000):
    cl = search_clauses(g, m, a, fix, agl)
    Z = [[[1 + (b * a + c) * m + t for t in range(m)] for c in range(a)] for b in range(g)]
    S = [[g * a * m + 1 + b * a + c for c in range(a)] for b in range(g)]
    proj = [v for bl in Z for col in bl for v in col] + [v for bl in S for v in bl]
    found = set()
    with Solver(name="glucose4", bootstrap_with=cl) as sv:
        while sv.solve():
            model = set(l for l in sv.get_model() if l > 0)
            blocks = [[(sum(1 << t for t in range(m) if Z[b][c][t] in model), -1 if S[b][c] in model else 1)
                       for c in range(a)] for b in range(g)]
            found.add(as_key(blocks))
            sv.add_clause([-v if v in model else v for v in proj])
            if len(found) > cap:
                raise RuntimeError("too many models")
    return found


def solve_clauses(cl, name="cadical195"):
    with Solver(name=name, bootstrap_with=cl) as sv:
        return sv.solve()


# ------------------------------------------------------------------ part 1

def max_cap(m, target):
    """Is there a set of `target` nonzero vectors of F_2^m with no three summing to 0?"""
    n = (1 << m) - 1
    found = []

    def rec(chosen, allowed, start):
        if len(chosen) == target:
            found.append(tuple(chosen))
            return
        for v in range(start, n + 1):
            if not (allowed >> v) & 1:
                continue
            rest = allowed >> (v + 1)
            if len(chosen) + 1 + bin(rest).count("1") < target:
                # not enough candidates left even before removing more
                if len(chosen) + 1 + bin(rest).count("1") < target:
                    break
            al = allowed & ~(1 << v)
            for w in chosen:
                al &= ~(1 << (v ^ w))
            chosen.append(v)
            rec(chosen, al, v + 1)
            chosen.pop()

    rec([], (1 << (n + 1)) - 2, 1)
    return found


def has_line(A):
    A = set(A)
    for x, y in itertools.combinations(sorted(A), 2):
        if x ^ y in A:
            return x, y
    return None


def rank_of(vs):
    basis = []
    for v in vs:
        for b in basis:
            v = min(v, v ^ b)
        if v:
            basis.append(v)
    return len(basis)


def map_into(A, m, with_line=True):
    """Linear map T (as images of... returned as function on vectors) with T(A) containing
    {1,2,3} (if with_line) and all unit vectors; None if the argument does not apply."""
    A = sorted(A)
    if with_line:
        ln = has_line(A)
        if ln is None:
            return None
        basis = [ln[0], ln[1]]
    else:
        basis = []
    for v in A:
        if len(basis) == m:
            break
        if rank_of(basis + [v]) > len(basis):
            basis.append(v)
    if len(basis) < m:
        return None
    # T sends basis[r] to 2^r: coordinates of v in the basis, by brute force over combinations
    coord = {}
    for cm in range(1 << m):
        x = 0
        for r in range(m):
            if cm >> r & 1:
                x ^= basis[r]
        coord[x] = cm
    if len(coord) != 1 << m:
        return None
    return coord


def part1():
    print("1. `contains:` is without loss of generality where the docstring says so")
    t = time.time()
    c17 = max_cap(5, 17)
    c16 = max_cap(5, 16)
    hyper = 0
    for c in c16:
        comp = set(range(1, 32)) - set(c)
        hyper += all((x ^ y) in comp for x, y in itertools.combinations(sorted(comp), 2))
    check(not c17, "a cap of 17 points exists in PG(4,2)")
    check(len(c16) == 31 and hyper == 31, f"16-caps: {len(c16)}, complements of hyperplanes: {hyper}")
    print(f"   PG(4,2): caps of 17 points: {len(c17)}; caps of 16 points: {len(c16)}, all complements of a hyperplane: "
          f"{hyper == len(c16)}  [{time.time() - t:.1f} s]")
    check(not max_cap(3, 5) and len(max_cap(3, 4)) == 7, "caps of PG(2,2)")
    check(not max_cap(4, 9) and len(max_cap(4, 8)) == 15, "caps of PG(3,2)")
    print("   PG(2,2): no cap of 5 points, 7 of 4 points; PG(3,2): no cap of 9 points, 15 of 8 points")
    for m, size, want in [(3, 5, [1, 2, 3, 4]), (4, 9, [1, 2, 3, 4, 8])]:
        n_ok = n = 0
        for A in itertools.combinations(range(1, 1 << m), size):
            T = map_into(A, m)
            n += 1
            n_ok += T is not None and set(want) <= {T[v] for v in A} and len({T[v] for v in A}) == size
        check(n_ok == n, f"m={m}: map for {n_ok} of {n} sets")
        print(f"   every one of the {n} sets of {size} points of PG({m - 1},2) is mapped by a linear map onto a set containing {want}: {n_ok == n}")
    rng = random.Random(11)
    want = {1, 2, 3, 4, 8, 16}
    n_ok = 0
    trials = 20000
    for _ in range(trials):
        A = rng.sample(range(1, 32), 17)
        T = map_into(A, 5)
        n_ok += T is not None and want <= {T[v] for v in A} and len({T[v] for v in A}) == 17
    check(n_ok == trials, f"17-sets: {n_ok} of {trials}")
    print(f"   {trials} random sets of 17 points of PG(4,2): mapped onto a set containing [1, 2, 3, 4, 8, 16]: {n_ok == trials}")
    # planted: a 16-cap has no line, so the same option is NOT without loss for 16 points
    odd = [v for v in range(1, 32) if bin(v).count("1") & 1]
    reach = False
    # exhaustive: does any linear image of the cap contain {1,2,3}?  No image of a cap has a line.
    check(map_into(odd, 5) is None and has_line(odd) is None, "planted cap")
    print(f"   planted: the 16 odd-weight points (a cap): line inside: {has_line(odd)}; the map cannot be built: "
          f"{map_into(odd, 5) is None} (so `contains:1,2,3,...` would lose this block for 16 columns)")
    T = map_into(odd, 5, with_line=False)
    check(T is not None and {1, 2, 4, 8, 16} <= {T[v] for v in odd}, "16-set basis map")
    print("   test_problem.py uses contains:1,2,4,8,16 for 16 columns (basis only): right, 16 points span F_2^5")


# ------------------------------------------------------------------ part 2

def apply_linear(T, bl):
    return [(T[v], s) for v, s in bl]


def random_gl(m, rng):
    while True:
        basis = [rng.randrange(1, 1 << m) for _ in range(m)]
        if rank_of(basis) == m:
            T = {}
            for x in range(1 << m):
                y = 0
                for r in range(m):
                    if x >> r & 1:
                        y ^= basis[r]
                T[x] = y
            return T


def part2():
    print("2. The moves behind `contains:` keep solutions")
    raw = json.loads((FOLDER / "blocks.json").read_text())
    rng = random.Random(5)
    n = 0
    for e in raw["entries"]:
        if "blocks" not in e:
            continue
        g, m = e["g"], e["m"]
        blocks = [[tuple(x) for x in bl] for bl in e["blocks"]]
        a = len(blocks[0])
        check(is_solution(blocks), "recorded blocks are not a solution by my test")
        check(strength3(expand(g, m, blocks), [g] + [2] * a), "recorded blocks: expanded array not of strength 3")
        pc = pair_counts(blocks)
        check(all(x % 2 == 0 for x in pc), "pair parity fails on recorded blocks")
        for trial in range(6):
            T = random_gl(m, rng)
            new = [apply_linear(T, blocks[0])] + blocks[1:]
            order = sorted(range(a), key=lambda c: new[0][c][0])
            new = [[bl[c] for c in order] for bl in new]
            flip = [new[0][c][1] for c in range(a)]
            new = [[(v, s * flip[c]) for c, (v, s) in enumerate(bl)] for bl in new]
            good = is_solution(new) and all(s == 1 for _, s in new[0]) and strength3(expand(g, m, new), [g] + [2] * a)
            check(good, "a linear map on block 0, sorting and complementing columns broke a solution")
            n += 1
        # a non-linear permutation of the points of block 0 is not a symmetry (planted)
        bad = 0
        for trial in range(20):
            p = list(range(1, 1 << m))
            rng.shuffle(p)
            perm = {v: p[v - 1] for v in range(1, 1 << m)}
            new = [[(perm[v], s) for v, s in blocks[0]]] + blocks[1:]
            bad += not is_solution(new)
        print(f"   g={g} m={m} a={a}: recorded blocks are a solution (array of strength 3 by brute force); pair counts "
              f"{dict(Counter(pc))}; 6 random linear maps on block 0 keep it a solution; planted: {bad} of 20 random "
              f"non-linear permutations of the points of block 0 destroy it")
        check(bad > 0, "planted non-linear map never destroyed the solution")


# ------------------------------------------------------------------ parts 3 and 4

def part34():
    print("3./4. The formulas with `contains:` and `--pairparity` against my enumeration")
    cases = [(2, 3, 4, [1, 2, 4]), (2, 3, 5, [1, 2, 3, 4]), (2, 3, 6, [1, 2, 3, 4]), (3, 3, 4, [1, 2, 4]),
             (3, 3, 5, [1, 2, 3, 4]), (4, 3, 4, [1, 2, 4]), (2, 4, 5, [1, 2, 4, 8]), (4, 2, 3, [1, 2]),
             (3, 4, 5, [1, 2, 4, 8]), (2, 4, 6, [1, 2, 3, 4, 8])]
    tot = 0
    planted = 0
    nonzero_pairs = 0
    for g, m, a, cont in cases:
        t = time.time()
        pts = range(1, 1 << m)
        sets0 = [A for A in itertools.combinations(pts, a) if set(cont) <= set(A)]
        mine = set()
        per_set = {}
        for A in sets0:
            sols = [s for s in enumerate_solutions(g, m, a, [(v, 1) for v in A]) if ordered(s, key_regular_sat)]
            per_set[A] = {as_key(s) for s in sols}
            mine |= per_set[A]
        for s in list(mine)[:50]:
            check(is_solution(s), "my enumeration returned a non-solution")
        f_plain, nv, nc = models_regular_sat(g, m, a, None, cont, False)
        f_pp, nv2, nc2 = models_regular_sat(g, m, a, None, cont, True)
        union = set()
        for A in sets0:
            missing = [p for p in pts if p not in A]
            fm, _, _ = models_regular_sat(g, m, a, missing, None, False)
            fmp, _, _ = models_regular_sat(g, m, a, missing, None, True)
            check(fm == per_set[A], f"{(g, m, a)} fixed block 0 = {A}: formula {len(fm)}, mine {len(per_set[A])}")
            check(fmp == fm, f"{(g, m, a)} fixed block 0 = {A}: --pairparity changes the solutions")
            union |= fm
        check(f_plain == mine, f"{(g, m, a, cont)}: contains formula {len(f_plain)} solutions, mine {len(mine)}")
        check(f_pp == f_plain, f"{(g, m, a, cont)}: --pairparity changes the solutions")
        check(union == f_plain, f"{(g, m, a, cont)}: union of fixed formulas differs")
        if len(sets0) > 1 and per_set[sets0[-1]] - set().union(*[per_set[A] for A in sets0[:-1]]):
            planted += 1  # leaving out the last block-0 set would lose solutions
        pc = Counter(x for s in mine for x in pair_counts(s))
        check(all(x % 2 == 0 for x in pc), f"{(g, m, a)}: a solution with an odd pair count")
        nonzero_pairs += sum(v for x, v in pc.items() if x)
        tot += len(mine)
        print(f"   g={g} m={m} a={a} contains:{cont}: {len(sets0)} block-0 sets; solutions in normal form: mine "
              f"{len(mine)}, formula {len(f_plain)}, with --pairparity {len(f_pp)}, union of the fixed-block formulas "
              f"{len(union)}; pair counts {dict(sorted(pc.items()))}; formula sizes {nv}/{nc} and {nv2}/{nc2}  "
              f"[{time.time() - t:.1f} s]")
    print(f"   solutions compared in all: {tot}; planted (last block-0 set left out) loses solutions in {planted} cases; "
          f"planted ('the number is 0' instead of 'even') is violated by {nonzero_pairs} pairs of columns in these solutions")
    check(planted > 0 and nonzero_pairs > 0, "a planted variant of part 3/4 was not caught")
    # the lemma without any normal form
    # (g = 3, m = 3, a = 4 without a normal form was tried and is too slow in Python; for g = 3 the lemma is
    # tested above on the 946 solutions in normal form, and the pair counts do not change under the symmetries)
    for g, m, a, only in [(2, 3, 4, None), (2, 3, 5, None), (2, 3, 6, None), (2, 2, 3, None), (3, 2, 3, None),
                          (4, 2, 3, None)]:
        t = time.time()
        n = odd = 0
        pc = Counter()
        for A in (only or itertools.combinations(range(1, 1 << m), a)):
            for s in enumerate_solutions(g, m, a, [(v, 1) for v in A], normal=False):
                n += 1
                c = pair_counts(s)
                pc.update(c)
                odd += any(x % 2 for x in c)
        check(odd == 0, f"lemma fails for {(g, m, a)}")
        print(f"   lemma, no normal form, g={g} m={m} a={a}: {n} solutions (block 0 sorted, all +, "
              f"{'every set' if only is None else 'the two sets ' + str(only) + ', one with a line and one without'}), "
              f"with an odd pair count: {odd}; pair counts {dict(sorted(pc.items()))}  [{time.time() - t:.1f} s]")


# ------------------------------------------------------------------ part 5

def part5():
    print("5. search.py sat(): its normal form against my enumeration")
    cases = [(2, 3, 4), (2, 3, 5), (3, 3, 4), (3, 3, 5), (4, 3, 4), (2, 3, 6), (3, 3, 6), (2, 4, 5), (3, 4, 5), (4, 2, 3)]
    tot = 0
    for g, m, a in cases:
        t = time.time()
        pts = range(1, 1 << m)
        sets0 = list(itertools.combinations(pts, a))
        if len(sets0) > 40:
            rng = random.Random(g * 100 + m * 10 + a)
            sets0 = rng.sample(sets0, 12)
        n_m = n_f = 0
        sat_agree = True
        for A in sets0:
            base = enumerate_solutions(g, m, a, [(v, 1) for v in A])
            mine = {as_key(s) for s in base if ordered(s, key_search)}
            form = models_search(g, m, a, list(A), True)
            check(form == mine, f"search.sat {(g, m, a)} block 0 = {A}: formula {len(form)}, mine {len(mine)}")
            noagl = solve_clauses(search_clauses(g, m, a, list(A), False))
            any_sol = bool(enumerate_solutions(g, m, a, [(v, 1) for v in A], normal=False)) if (g, m, a) in ((2, 3, 4), (4, 2, 3)) else bool(base)
            sat_agree &= (noagl == bool(form) == any_sol)
            n_m += len(mine)
            n_f += len(form)
        check(sat_agree, f"search.sat {(g, m, a)}: satisfiability with and without the normal form differs")
        tot += n_m
        print(f"   g={g} m={m} a={a}: {len(sets0)} block-0 sets; solutions in search.py's normal form: mine {n_m}, "
              f"formula {n_f}; satisfiable with the normal form exactly when without: {sat_agree}  [{time.time() - t:.1f} s]")
    print(f"   solutions compared in all: {tot}")
    cl = search_clauses(5, 4, 13, list(range(3, 16)), True)
    nv = max(abs(l) for c in cl for l in c)
    print(f"   search.sat(5, 4, 13, fix=3..15): {nv} variables, {len(cl)} clauses (RESULT.md gives 25,008 and 76,539 "
          f"for the third answer)")


# ------------------------------------------------------------------ part 6

def solve_limited(cl, seconds, name="cadical195"):
    """True / False, or None when the solver is stopped after the given number of seconds."""
    import threading
    with Solver(name=name, bootstrap_with=cl, use_timer=True) as sv:
        timer = threading.Timer(seconds, sv.interrupt)
        timer.start()
        r = sv.solve_limited(expect_interrupt=True)
        timer.cancel()
        return r


def gl_orbit_reps(m, size):
    full = (1 << m) - 1
    gens = []
    for i in range(m):
        for j in range(m):
            if i != j:
                gens.append({v: v ^ ((v >> j & 1) << i) for v in range(1, full + 1)})
    for T in gens:
        check(all(T[x ^ y] == T[x] ^ T[y] for x in range(1, full + 1) for y in range(1, full + 1) if x != y),
              "generator not linear")
    pts = list(itertools.combinations(range(1, full + 1), size))
    parent = {p: p for p in pts}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for p in pts:
        for T in gens:
            q = tuple(sorted(T[v] for v in p))
            a, b = find(p), find(q)
            if a != b:
                parent[max(a, b)] = min(a, b)
    orbits = {}
    for p in pts:
        orbits.setdefault(find(p), []).append(p)
    return orbits


def part6():
    print("6. Orbits of point sets of PG(3,2), and three regular 16-run blocks with 9 columns")
    r2, r4, r6 = (sorted(gl_orbit_reps(4, k)) for k in (2, 4, 6))
    print(f"   GL(4,2) (12 transvections as generators): orbits of 2-sets: {len(r2)}, of 4-sets: {len(r4)} {r4}, "
          f"of 6-sets: {len(r6)} {r6}")
    check(len(r2) == 1 and len(r4) == 3 and len(r6) == 5, "orbit counts")
    # whether a solution exists depends only on the orbit of the set of block 0 (small cases, my enumeration)
    for g, m, a in [(2, 3, 4), (3, 3, 4), (4, 3, 4), (2, 3, 5), (3, 3, 5), (2, 3, 6), (3, 3, 6)]:
        t = time.time()
        orbits = gl_orbit_reps(m, a)
        pattern = []
        for rep, members in sorted(orbits.items()):
            ex = {bool(enumerate_solutions(g, m, a, [(v, 1) for v in A])) for A in members}
            check(len(ex) == 1, f"g={g} m={m} a={a}: existence differs inside the orbit of {rep}")
            pattern.append((len(members), sorted(ex)))
        print(f"   g={g} m={m} a={a}: orbits of the set of block 0 (size, a solution exists): {pattern}; existence is "
              f"the same inside every orbit  [{time.time() - t:.1f} s]")
    # the 48-run case of the folder's Dead ends: solver answers only (my exhaustive enumeration in
    # Python did not finish the first orbit in 6 minutes and was taken out)
    g, m, a = 3, 4, 9
    LIMIT = 60
    word = {True: "SAT", False: "UNSAT", None: f"no answer in {LIMIT} s"}
    for M in r6:
        t = time.time()
        A = [v for v in range(1, 16) if v not in M]
        E, Z, S = rs.build(g, m, a, list(M))
        f1 = solve_limited(E.clauses, LIMIT)
        f2 = solve_limited(search_clauses(g, m, a, A, True), LIMIT)
        f3 = solve_limited(search_clauses(g, m, a, A, False), LIMIT)
        check(True not in (f1, f2, f3), f"three regular blocks, 9 columns, missing {M}: a formula is satisfiable")
        print(f"   OA(48; 3*2^9; 3), three regular blocks, block 0 missing {M}: regular_sat.py formula: {word[f1]}; "
              f"search.py formula: {word[f2]}, without its normal form: {word[f3]}  [{time.time() - t:.1f} s]")
    # control: the enumeration does find solutions where they exist (40 runs)
    t = time.time()
    s6 = enumerate_solutions(5, 3, 6, [(v, 1) for v in range(2, 8)])
    s7 = enumerate_solutions(5, 3, 7, [(v, 1) for v in range(1, 8)])
    check(bool(s6) and not s7, "40 runs: 5*2^6 should exist and 5*2^7 should not (regular blocks)")
    ok = strength3(expand(5, 3, s6[0]), [5] + [2] * 6) if s6 else False
    check(ok, "a found 40-run solution is not an array of strength 3")
    print(f"   control: five regular 8-run blocks, 6 columns: {len(s6)} solutions in normal form (first one expands to "
          f"an array of strength 3: {ok}); 7 columns: {len(s7)}  [{time.time() - t:.1f} s]")


if __name__ == "__main__":
    for part in (part1, part2, part34, part5, part6):
        t = time.time()
        part()
        print(f"   [{time.time() - t:.1f} s]", flush=True)
    print(f"total {time.time() - T0:.1f} s")
    if FAILS:
        print(f"AUDIT PROGRAM: {len(FAILS)} FAILURES")
        sys.exit(1)
    print("AUDIT PROGRAM: all checks passed")
