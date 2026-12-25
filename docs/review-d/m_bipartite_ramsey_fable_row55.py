"""Separate check of the record for BR_m(K_{2,2}, K_{5,5}), m = 10..16 (account D, claude-fable-5-2, 2026-12-24).

Written from STATEMENT.md and the docstring of problems/m_bipartite_ramsey/verify_row55.py (the text under
review), not from its code. It loads nothing from problems/ except row55.json as data. Integers only.

    python3 docs/review-d/m_bipartite_ramsey_fable_row55.py witnesses [PATH]
    python3 docs/review-d/m_bipartite_ramsey_fable_row55.py hashes [PATH]
    python3 docs/review-d/m_bipartite_ramsey_fable_row55.py greatest
    python3 docs/review-d/m_bipartite_ramsey_fable_row55.py sound

witnesses  every recorded colouring, from the definition: no two rows with two common red columns, and no t
           rows with t common blue columns (all t-subsets of the rows).
hashes     builds the CNF of every "unsat" entry from the written description A to D alone and compares its
           numbers of variables and clauses and its SHA-256 with the record. Equal hashes mean that the
           recorded formulas are exactly what the description says.
greatest   the symmetry argument, on every 0/1 matrix of several small shapes: among the matrices got by
           permuting rows and columns in which row 0 has the most ones, take the greatest in row-major order
           (found by trying every pair of permutations); check that its rows do not increase, its columns do
           not increase, and row 0 is ones followed by zeros.
sound      for several small (m, n, t): for every good colouring (all of them for the shapes marked all or
           good, random ones otherwise, at most 400 different greatest matrices each), that greatest matrix,
           with the auxiliary variables set as the argument says, satisfies every clause of the CNF built
           here. So a good colouring gives a satisfying assignment, which is what "unsatisfiable means
           forced" needs. For the shapes marked all it also checks that every matrix which satisfies the
           clauses with those values is a good colouring.
"""

import hashlib
import json
import sys
from itertools import combinations, permutations, product


def good(rows, t):
    m, n = len(rows), len(rows[0])
    for p, q in combinations(range(m), 2):
        if sum(1 for b in range(n) if rows[p][b] and rows[q][b]) >= 2:
            return False
    for rs in combinations(range(m), t):
        if sum(1 for b in range(n) if not any(rows[a][b] for a in rs)) >= t:
            return False
    return True


def cmd_witnesses(path):
    data = json.load(open(path))
    ok = True
    for w in data["witnesses"]:
        rows = [[int(c) for c in r] for r in w["red"]]
        fine = (len(rows) == w["m"] and all(len(r) == w["n"] for r in rows) and w["s"] == 2 and good(rows, w["t"]))
        # a second way for the red part: no pair of columns occurs twice among the rows' red sets
        seen, twice = set(), False
        for r in rows:
            for pair in combinations([b for b, v in enumerate(r) if v], 2):
                twice |= pair in seen
                seen.add(pair)
        fine &= not twice
        ok &= fine
        print(f"{w['id']}: K_({w['m']},{w['n']}), t = {w['t']}, red edges {sum(map(sum, rows))}: {'good' if fine else 'NOT good'}")
    return 0 if ok else 1


class Formula:
    """The CNF of the description. `meaning[v]` is a function of the matrix that gives the value which the
    argument assigns to the auxiliary variable v."""

    def __init__(self, m, n, t):
        self.m, self.n, self.t = m, n, t
        self.used, self.clauses, self.meaning = m * n, [], {}
        v = lambda a, b: a * n + b + 1                                        # noqa: E731
        # A
        for a in range(m):
            for a2 in range(a + 1, m):
                for b in range(n):
                    for b2 in range(b + 1, n):
                        self.clauses.append([-v(a, b), -v(a, b2), -v(a2, b), -v(a2, b2)])
        # B
        for rs in combinations(range(m), t):
            y = []
            for b in range(n):
                y.append(self.fresh(lambda x, rs=rs, b=b: not any(x[a][b] for a in rs)))
                self.clauses.append([v(a, b) for a in rs] + [y[b]])
            blue = lambda x, rs=rs, i=0: sum(1 for b in range(i + 1) if not any(x[a][b] for a in rs))  # noqa: E731
            s = {}
            for i in range(n - 1):
                for j in range(t - 1):
                    s[i, j] = self.fresh(lambda x, i=i, j=j, blue=blue: blue(x, i=i) >= j + 1)
                self.clauses.append([-y[i], s[i, 0]])
                if i > 0:
                    self.clauses.append([-s[i - 1, 0], s[i, 0]])
                    for j in range(1, t - 1):
                        self.clauses.append([-y[i], -s[i - 1, j - 1], s[i, j]])
                        self.clauses.append([-s[i - 1, j], s[i, j]])
                    self.clauses.append([-y[i], -s[i - 1, t - 2]])
            self.clauses.append([-y[n - 1], -s[n - 2, t - 2]])
        # C
        for a in range(1, m):
            d = {}
            for i in range(n):
                for j in range(i + 1):
                    d[i, j] = self.fresh(lambda x, a=a, i=i, j=j: sum(x[a][: i + 1]) >= j + 1)
                for j in range(i + 1):
                    if j == 0:
                        self.clauses.append([-v(a, i), d[i, 0]])
                    else:
                        self.clauses.append([-v(a, i), -d[i - 1, j - 1], d[i, j]])
                    if j < i:
                        self.clauses.append([-d[i - 1, j], d[i, j]])
            for j in range(n):
                self.clauses.append([-d[n - 1, j], v(0, j)])
        # D
        lines = [[(a, b) for b in range(n)] for a in range(m)]
        for kind in (lines, [list(c) for c in zip(*lines)]):
            for u, w in zip(kind, kind[1:]):
                guard = []
                for i in range(len(u)):
                    ui, wi = v(*u[i]), v(*w[i])
                    self.clauses.append(guard + [ui, -wi])
                    if i < len(u) - 1:
                        e = self.fresh(lambda x, u=u, w=w, i=i: all(x[p][q] == x[r][s_] for (p, q), (r, s_) in zip(u[: i + 1], w[: i + 1])))
                        self.clauses.append(guard + [ui, wi, e])
                        self.clauses.append(guard + [-ui, -wi, e])
                        guard = [-e]

    def fresh(self, meaning):
        self.used += 1
        self.meaning[self.used] = meaning
        return self.used

    def text(self):
        return (f"p cnf {self.used} {len(self.clauses)}\n" + "\n".join(" ".join(map(str, c)) + " 0" for c in self.clauses) + "\n").encode("ascii")

    def satisfied_by(self, x):
        """Does the matrix x, with every auxiliary variable set to its meaning, satisfy every clause?"""
        n = self.n
        val = [None] + [bool(x[a][b]) for a in range(self.m) for b in range(n)]
        val += [bool(self.meaning[i](x)) for i in range(self.m * n + 1, self.used + 1)]
        return all(any(val[lit] if lit > 0 else not val[-lit] for lit in c) for c in self.clauses)


def cmd_hashes(path):
    data = json.load(open(path))
    ok = True
    for e in data["unsat"]:
        f = Formula(e["m"], e["n"], e["t"])
        digest = hashlib.sha256(f.text()).hexdigest()
        same = (f.used, len(f.clauses), digest) == (e["cnf_vars"], e["cnf_clauses"], e["cnf_sha256"])
        ok &= same
        print(f"{e['id']}: K_({e['m']},{e['n']}), t = {e['t']}: {f.used} variables, {len(f.clauses)} clauses, sha256 {digest[:16]}... "
              f"{'equal to the record' if same else 'NOT the record'}")
    return 0 if ok else 1


def greatest(x):
    """The matrix of the argument, by trying every permutation of the rows and of the columns."""
    m, n = len(x), len(x[0])
    most = max(map(sum, x))
    best = None
    for rp in permutations(range(m)):
        if sum(x[rp[0]]) != most:
            continue
        for cp in permutations(range(n)):
            cand = tuple(tuple(x[a][b] for b in cp) for a in rp)
            if best is None or cand > best:
                best = cand
    return best


def shape_ok(g):
    m, n = len(g), len(g[0])
    cols = list(zip(*g))
    d = sum(g[0])
    return (all(g[a] >= g[a + 1] for a in range(m - 1)) and all(cols[b] >= cols[b + 1] for b in range(n - 1))
            and g[0] == (1,) * d + (0,) * (n - d) and d == max(map(sum, g)))


def cmd_greatest():
    for m, n in ((2, 2), (2, 3), (3, 2), (2, 5), (5, 2), (3, 3), (3, 4), (4, 3), (4, 4)):
        bad = count = 0
        for bits in product((0, 1), repeat=m * n):
            x = [bits[a * n:(a + 1) * n] for a in range(m)]
            count += 1
            bad += not shape_ok(greatest(x))
        print(f"{m} x {n}: {count} matrices, the greatest one fails the three properties in {bad}")
        if bad:
            return 1
    return 0


def cmd_sound():
    import random
    rng = random.Random(55)
    for m, n, t, mode in ((3, 3, 3, "all"), (3, 4, 3, "all"), (4, 3, 3, "all"), (4, 4, 3, "good"), (4, 4, 4, "good"),
                          (4, 5, 4, "random"), (5, 4, 3, "random"), (5, 5, 5, "random"), (5, 6, 4, "random")):
        f = Formula(m, n, t)
        goods = fails = sat = sat_bad = 0
        seen = set()
        if mode == "random":
            source = (tuple(rng.random() < rng.choice((0.2, 0.35, 0.5)) for _ in range(m * n)) for _ in range(4000))
        else:
            source = product((0, 1), repeat=m * n)
        for bits in source:
            x = [tuple(int(v) for v in bits[a * n:(a + 1) * n]) for a in range(m)]
            is_good = good(x, t)
            if mode == "all" and f.satisfied_by(x):
                sat += 1
                sat_bad += not is_good
            if is_good and len(seen) < 400:
                goods += 1
                g = greatest(x)
                if g not in seen:
                    seen.add(g)
                    fails += not f.satisfied_by(g)
        extra = f"; {sat} matrices satisfy all clauses, {sat_bad} of them not good" if mode == "all" else ""
        print(f"K_({m},{n}), t = {t} ({mode}): {goods} good colourings used, {len(seen)} different greatest matrices, "
              f"{fails} of them fail a clause{extra}")
        if fails or sat_bad:
            return 1
    return 0


def main(a):
    path = a[1] if len(a) > 1 else "problems/m_bipartite_ramsey/row55.json"
    if a and a[0] == "witnesses":
        return cmd_witnesses(path)
    if a and a[0] == "hashes":
        return cmd_hashes(path)
    if a and a[0] == "greatest":
        return cmd_greatest()
    if a and a[0] == "sound":
        return cmd_sound()
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
