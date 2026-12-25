"""Separate check of BR_8(K_{3,3}, K_{4,4}) = 52 (account D, claude-fable-5-2, 2026-12-24).

Written from STATEMENT.md and the docstring of problems/m_bipartite_ramsey/verify_k8_exact.py (the proof under
review). It loads nothing from problems/ except the recorded JSON as data. Integers only.

    python3 docs/review-d/m_bipartite_ramsey_fable_k8.py lower [PATH]     the recorded colouring of K_{8,51}
    python3 docs/review-d/m_bipartite_ramsey_fable_k8.py moves [SEED] [RUNS]
    python3 docs/review-d/m_bipartite_ramsey_fable_k8.py cnf M N MODE OUT

A column is the set R of its red rows. A colouring of K_{M,N} is a multiset of N subsets of an M-set, and it is
good iff every 3-set T of rows lies in at most 2 of the R (no red K_{3,3}) and every (M-4)-set P of rows contains
at most 3 of the R (no blue K_{4,4}: P is the complement of four rows).

lower   checks the recorded matrix from the definition: every 3 rows have at most 2 common red columns and
        every 4 rows at most 3 common blue columns.
moves   tests step 1 of the proof (the exchange argument) on random good multisets of subsets of an 8-set of
        every size 0..8: as long as a size is not 3 or 4 it applies a move (E), (S) or (L) exactly as the proof
        states it, and checks after every move that the multiset is still good, has the same number of sets and
        a smaller F = sum (2|R| - 7)^2, and that at least one move always applies.
cnf     writes a CNF that is satisfiable iff K_{M,N} has a good colouring. MODE all: one multiplicity per subset
        of the rows (no use of step 1). MODE mid (M = 8 only): multiplicities only for the 3-sets and the 4-sets,
        which is enough by step 1. A multiplicity z in 0..3 is three variables z>=1, z>=2, z>=3 with
        z>=2 -> z>=1 and z>=3 -> z>=2. "At most k of these" and "at least N of all" are counters written here.
        Unsatisfiable for N = 52 and satisfiable for N = 51 means BR_8 = 52; a solver's answer is evidence
        unless its proof is checked.
"""

import json
import random
import sys
from itertools import combinations


def good(m, sets):
    for t in combinations(range(m), 3):
        tm = sum(1 << i for i in t)
        if sum(1 for r in sets if r & tm == tm) > 2:
            return False
    for p in combinations(range(m), m - 4):
        pm = sum(1 << i for i in p)
        if sum(1 for r in sets if r & ~pm == 0) > 3:
            return False
    return True


def cmd_lower(path):
    d = json.load(open(path))
    red, n = d["red"], d["value"] - 1
    assert d["m"] == 8 and len(red) == 8 and all(len(r) == n and set(r) <= {"0", "1"} for r in red)
    worst_red = max(sum(1 for b in range(n) if all(red[a][b] == "1" for a in t)) for t in combinations(range(8), 3))
    worst_blue = max(sum(1 for b in range(n) if all(red[a][b] == "0" for a in q)) for q in combinations(range(8), 4))
    cols = [sum(1 << a for a in range(8) if red[a][b] == "1") for b in range(n)]
    sizes = sorted(bin(c).count("1") for c in cols)
    print(f"K_(8,{n}): most common red columns of 3 rows = {worst_red}, most common blue columns of 4 rows = {worst_blue}")
    print(f"as a multiset of red-row sets it is good: {good(8, cols)}; sizes of the sets: "
          + ", ".join(f"{s}: {sizes.count(s)}" for s in sorted(set(sizes))))
    ok = worst_red <= 2 and worst_blue <= 3 and good(8, cols)
    print(f"{'OK' if ok else 'FAIL'}: BR_8(K_(3,3), K_(4,4)) >= {n + 1}" if ok else "FAIL")
    return 0 if ok else 1


def size(r):
    return bin(r).count("1")


def one_move(sets):
    """Apply one move of step 1 to a good multiset (list of 8-bit masks). Returns the name of the move."""
    full = 255
    for a, r in enumerate(sets):
        for b, r2 in enumerate(sets):
            if a != b and r & r2 == r and size(r2) >= size(r) + 2:          # (E): R < R', sizes differ by 2 or more
                i = next(i for i in range(8) if r2 >> i & 1 and not r >> i & 1)
                sets[a], sets[b] = r | 1 << i, r2 & ~(1 << i)
                return "E"
    for a, r in enumerate(sets):
        if size(r) <= 2:                                                     # (S)
            assert all(size(q) <= size(r) + 1 for q in sets if q & r == r)
            for t in combinations(range(8), 3):
                tm = sum(1 << i for i in t)
                if tm & r == r and sum(1 for q in sets if q & tm == tm) <= 1:
                    sets[a] = tm
                    return "S"
            raise AssertionError("(S): no 3-set above R lies in at most one set")
        if size(r) >= 5:                                                     # (L)
            assert all(size(q) >= size(r) - 1 for q in sets if q & ~r & full == 0)
            p = sum(1 << i for i in [i for i in range(8) if r >> i & 1][:4])
            assert sum(1 for q in sets if q & ~p & full == 0) <= 2
            sets[a] = p
            return "L"
    return None


def cmd_moves(seed, runs):
    rng = random.Random(seed)
    stats, longest, most = {"E": 0, "S": 0, "L": 0}, 0, 0
    for run in range(runs):
        weights = [rng.random() ** 2 for _ in range(9)]                      # a random taste for each size
        pool = [r for r in range(256)]
        sets = []
        for _ in range(rng.randrange(20, 400)):
            r = rng.choices(pool, weights=[weights[size(r)] for r in pool])[0]
            if good(8, sets + [r]):
                sets.append(r)
        n, steps = len(sets), 0
        most = max(most, n)
        while any(size(r) not in (3, 4) for r in sets):
            before = sum((2 * size(r) - 7) ** 2 for r in sets)
            name = one_move(sets)
            assert name is not None, "no move applies"
            assert len(sets) == n and good(8, sets), f"move {name} broke the colouring"
            assert sum((2 * size(r) - 7) ** 2 for r in sets) < before, f"move {name} did not lower F"
            stats[name] += 1
            steps += 1
        longest = max(longest, steps)
    print(f"{runs} random good multisets (up to {most} sets): moves E {stats['E']}, S {stats['S']}, L {stats['L']}; "
          f"longest run {longest} moves; every move kept the colouring good and lowered F")
    return 0


class Cnf:
    def __init__(self):
        self.n, self.clauses = 0, []

    def new(self):
        self.n += 1
        return self.n

    def at_most(self, lits, k):
        """At most k of lits are true: c[j] says that at least j+1 of the literals read so far are true."""
        if len(lits) <= k:
            return
        if k == 0:
            self.clauses.extend([-x] for x in lits)
            return
        prev = []
        for x in lits:
            cur = [self.new() for _ in range(min(k, len(prev) + 1))]
            self.clauses.append([-x, cur[0]])
            for j, p in enumerate(prev):
                self.clauses.append([-p, cur[j]])
                if j + 1 < len(cur):
                    self.clauses.append([-x, -p, cur[j + 1]])
            if len(prev) == k:
                self.clauses.append([-x, -prev[k - 1]])
            prev = cur

    def at_least(self, lits, k):
        """At least k of lits are true: c[j] true implies that at least j+1 of the literals read so far are true."""
        prev = []
        for x in lits:
            cur = [self.new() for _ in range(min(k, len(prev) + 1))]
            for j, c in enumerate(cur):
                below = prev[j - 1] if j else None                           # at least j among the earlier ones
                same = prev[j] if j < len(prev) else None                    # at least j+1 among the earlier ones
                first = [-c] + ([same] if same else [])
                self.clauses.append(first + [x])
                if j:
                    self.clauses.append(first + [below])
            prev = cur
        assert len(prev) == k, "fewer literals than k"
        self.clauses.append([prev[k - 1]])


def cmd_cnf(m, n, mode, out):
    assert mode in ("all", "mid") and (mode == "all" or m == 8)
    subsets = [r for r in range(1 << m) if mode == "all" or size(r) in (3, 4)]
    f = Cnf()
    bits = {}
    for r in subsets:
        bits[r] = [f.new() for _ in range(3)]
    for r in subsets:
        f.clauses.append([-bits[r][1], bits[r][0]])
        f.clauses.append([-bits[r][2], bits[r][1]])
    for t in combinations(range(m), 3):
        tm = sum(1 << i for i in t)
        f.at_most([b for r in subsets if r & tm == tm for b in bits[r]], 2)
    for p in combinations(range(m), m - 4):
        pm = sum(1 << i for i in p)
        f.at_most([b for r in subsets if r & ~pm == 0 for b in bits[r]], 3)
    f.at_least([b for r in subsets for b in bits[r]], n)
    with open(out, "w") as fh:
        fh.write(f"p cnf {f.n} {len(f.clauses)}\n")
        for c in f.clauses:
            fh.write(" ".join(map(str, c)) + " 0\n")
    print(f"K_({m},{n}), {mode}: {len(subsets)} sets, {f.n} variables, {len(f.clauses)} clauses -> {out}")
    return 0


def main(a):
    if a and a[0] == "lower":
        return cmd_lower(a[1] if len(a) > 1 else "problems/m_bipartite_ramsey/k8_exact.json")
    if a and a[0] == "moves":
        return cmd_moves(int(a[1]) if len(a) > 1 else 1, int(a[2]) if len(a) > 2 else 300)
    if a and a[0] == "cnf":
        return cmd_cnf(int(a[1]), int(a[2]), a[3], a[4])
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
