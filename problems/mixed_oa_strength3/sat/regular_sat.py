"""DIMACS encoder and decoder for regular-block OA(g * 2^m; g * 2^a; 3) with full symmetry
breaking (no python-sat needed; any DIMACS solver, e.g. CaDiCaL 1.7.3).

    python3 regular_sat.py encode G M A MISSING OUT.cnf [UNITS.json] [--pairparity]
    python3 regular_sat.py decode G M A MISSING MODEL.txt [--pairparity]  # prints blocks JSON
    python3 regular_sat.py canon G M A MISSING BLOCKS.json IDX # canonical form of a solution

MISSING is the comma-separated complement of block 0's point set in F_2^m \\ {0} (block 0 has
exactly A points, columns in increasing point order, all signs +). "-" means no point missing
(A = 2^m - 1). MISSING may instead be "contains:P1,P2,..": block 0 is then any strictly
increasing sequence of A points that contains P1, P2, .. (all signs +); for example
contains:1,2,3,4,8,16 is WLOG for m = 5, A = 17 (a 17-set of PG(4, 2) holds a line, as caps
have at most 16 points, and spans F_2^5; send a line {x, y, x + y} and a basis {x, y, z1, z2,
z3} inside the set to {1, 2, 3} and the unit vectors, then sort the columns).
--pairparity adds the implied clauses of regular_bound.py's lemma: for every pair of columns,
the number of blocks in which v_bi + v_bj is a column is even. UNITS.json, if given, is a blocks list whose blocks 1.. are added as unit
clauses (to check that a known solution in canonical form satisfies the CNF).

Model (see STATEMENT.md, "First attack"): block b, row u in F_2^m, column c has two-level
entry <u, v_bc> + e_bc with v_bc distinct and nonzero in each block. Strength 3 holds iff for
every triple {i, j, k} of two-level columns the blocks in which v_bi + v_bj + v_bk = 0 carry
signs s_bi s_bj s_bk (s = (-1)^e) summing to 0.

Symmetry breaking, each WLOG given the previous ones:
  (i)   block 0's point set is a fixed orbit representative (the caller's MISSING), columns
        in increasing point order (a permutation of the columns);
  (ii)  block 0 has all signs + (complement columns of the whole array);
  (iii) every block b >= 1 is in first-appearance echelon form: reading its columns in
        order, each v_bc either lies in the span of the unit vectors met so far, or is the
        next unit vector 2^r (a change of basis of F_2^m applied to block b alone; it keeps
        every line and sign, and each orbit of ordered vector sequences has exactly one such
        form, because the first-appearance basis is sent to the unit vectors);
  (iv)  in every block b >= 1 the columns carrying a newly met unit vector have sign +
        (translate block b's rows by w: s_bc -> s_bc (-1)^<w, v_bc> keeps every line sign);
  (v)   blocks 1..g-1 are in non-decreasing lexicographic order of their vector sequences
        (column 0 first, each vector most significant bit first; permuting blocks 1..g-1
        keeps (iii) and (iv)).
"""

from __future__ import annotations

import itertools
import json
import sys


class Enc:
    def __init__(self) -> None:
        self.n = 0
        self.clauses: list[list[int]] = []
        self.memo: dict = {}

    def new(self) -> int:
        self.n += 1
        return self.n

    def add(self, cl) -> None:
        cl = list(cl)
        if any(l is True for l in cl):
            return
        cl = [l for l in cl if l is not False]
        assert cl, "empty clause"
        self.clauses.append(cl)

    @staticmethod
    def neg(l):
        if l is True:
            return False
        if l is False:
            return True
        return -l

    def xor(self, a, b):
        if isinstance(a, bool) and isinstance(b, bool):
            return a != b
        if isinstance(a, bool):
            return self.neg(b) if a else b
        if isinstance(b, bool):
            return self.neg(a) if b else a
        if a == b:
            return False
        if a == -b:
            return True
        key = ("x", min(abs(a), abs(b)), max(abs(a), abs(b)))
        flip = (a < 0) != (b < 0)
        if key not in self.memo:
            z = self.new()
            u, v = abs(a), abs(b)
            self.clauses += [[-z, u, v], [-z, -u, -v], [z, -u, v], [z, u, -v]]
            self.memo[key] = z
        z = self.memo[key]
        return -z if flip else z


def lex(E: Enc, xs, ys, strict: bool) -> None:
    """xs <=_lex ys (or <_lex when strict), most significant position first."""
    eq = True
    for x, y in zip(xs, ys):
        E.add([E.neg(eq), E.neg(x), y])  # eq -> x <= y
        nxt = E.new()
        d = E.xor(x, y)  # d true iff x != y
        E.add([E.neg(eq), d, nxt])
        if eq is not True:
            E.add([-nxt, eq])
        E.add([-nxt, E.neg(d)])
        eq = nxt
    if strict:
        E.add([E.neg(eq)])


def build(g: int, m: int, a: int, missing, units=None, contains=None, pairparity=False):
    """Block 0 is the complement of MISSING (columns in increasing order), or, when
    CONTAINS is given, any strictly increasing sequence of a points containing CONTAINS."""
    P = (1 << m) - 1
    E = Enc()
    # Z[b][c][t]: bit t of v_bc; S[b][c]: sign bit (True = minus)
    if contains is None:
        pts0 = [p for p in range(1, P + 1) if p not in missing]
        assert len(pts0) == a, (len(pts0), a)
        Z = [[[bool(p >> t & 1) for t in range(m)] for p in pts0]]
    else:
        Z = [[[E.new() for t in range(m)] for c in range(a)]]
        E.add(Z[0][0])
        for c in range(a - 1):
            lex(E, list(reversed(Z[0][c])), list(reversed(Z[0][c + 1])), strict=True)
        for p in contains:
            hits = []
            for c in range(a):
                h = E.new()
                for t in range(m):
                    E.add([-h, Z[0][c][t] if p >> t & 1 else -Z[0][c][t]])
                hits.append(h)
            E.add(hits)
    S = [[False] * a]
    for b in range(1, g):
        Z.append([[E.new() for t in range(m)] for c in range(a)])
        S.append([E.new() for c in range(a)])
    for b in range(1, g):
        for c in range(a):
            E.add(Z[b][c])  # nonzero
        for c, d in itertools.combinations(range(a), 2):
            E.add([E.xor(Z[b][c][t], Z[b][d][t]) for t in range(m)])  # distinct
        # (iii) echelon form; R[c][k] = rank after column c is >= k (k = 0..m)
        R = [[True] + [E.new() for k in range(m)] for c in range(a)]
        # column 0 is the unit vector 1
        for t in range(m):
            E.add([Z[b][0][t]] if t == 0 else [-Z[b][0][t]])
        E.add([R[0][1]])
        for k in range(2, m + 1):
            E.add([-R[0][k]])
        E.add([-S[b][0]])  # (iv) for column 0
        for c in range(1, a):
            for t in range(m):
                z = Z[b][c][t]
                E.add([-z, R[c - 1][t]])  # bit t only if rank >= t
                for t2 in range(m):
                    if t2 != t:
                        E.add([-z, R[c - 1][t + 1], -Z[b][c][t2]])  # new vector is exactly 2^t
                E.add([-z, R[c - 1][t + 1], -S[b][c]])  # (iv)
            for k in range(1, m + 1):
                # R[c][k] <-> R[c-1][k] or bit k-1 of v_bc
                E.add([-R[c - 1][k], R[c][k]])
                E.add([-Z[b][c][k - 1], R[c][k]])
                E.add([-R[c][k], R[c - 1][k], Z[b][c][k - 1]])
    # (v) lex order of blocks 1..g-1
    for b in range(1, g - 1):
        xs = [Z[b][c][t] for c in range(a) for t in reversed(range(m))]
        ys = [Z[b + 1][c][t] for c in range(a) for t in reversed(range(m))]
        lex(E, xs, ys, strict=False)
    # cancellation per triple
    LN = {}  # (b, frozenset{i,j,k}) -> line literal or bool
    for i, j, k in itertools.combinations(range(a), 3):
        fixed = 0  # signed contribution of constant blocks
        nfixed_lines = 0
        var = []  # (ln, sg) for variable blocks
        for b in range(g):
            e = [E.xor(E.xor(Z[b][i][t], Z[b][j][t]), Z[b][k][t]) for t in range(m)]
            tri = frozenset((i, j, k))
            if all(isinstance(x, bool) for x in e):
                LN[b, tri] = not any(e)
                if not any(e):
                    nfixed_lines += 1
                    fixed += -1 if (S[b][i] ^ S[b][j] ^ S[b][k]) else 1
                continue
            if any(x is True for x in e):
                LN[b, tri] = False
                continue
            ln = E.new()
            LN[b, tri] = ln
            E.add([ln] + e)
            for x in e:
                E.add([-ln, E.neg(x)])
            sg = E.xor(E.xor(S[b][i], S[b][j]), S[b][k])
            var.append((ln, sg))
        nv = len(var)
        for r in range(nv + 1):
            for Sset in itertools.combinations(range(nv), r):
                base = [-var[q][0] for q in Sset] + [var[q][0] for q in range(nv) if q not in Sset]
                if (r + nfixed_lines) % 2:
                    E.add(base)
                    continue
                for signs in itertools.product((False, True), repeat=r):
                    tot = fixed + sum(-1 if s else 1 for s in signs)
                    if tot:
                        cl = list(base)
                        for q, s in zip(Sset, signs):
                            sg = var[q][1]
                            cl.append(E.neg(sg) if s else sg)
                        E.add(cl)
    if pairparity:
        # implied: for each pair, the number of blocks in which its third point is a
        # column is even (sum over k of the even line counts; regular_bound.py's lemma)
        for i, j in itertools.combinations(range(a), 2):
            cs, const = [], 0
            for b in range(g):
                lits = [LN[b, frozenset((i, j, k))] for k in range(a) if k not in (i, j)]
                if any(l is True for l in lits):
                    const ^= 1
                    continue
                lits = [l for l in lits if l is not False]
                if not lits:
                    continue
                cb = E.new()
                E.add([-cb] + lits)
                for l in lits:
                    E.add([-l, cb])
                cs.append(cb)
            for pat in itertools.product((False, True), repeat=len(cs)):
                if (sum(pat) + const) % 2:
                    E.add([-c if v else c for c, v in zip(cs, pat)])
    if units is not None:
        for b in range(1, g):
            for c, (v, s) in enumerate(units[b]):
                for t in range(m):
                    E.add([Z[b][c][t]] if v >> t & 1 else [-Z[b][c][t]])
                E.add([S[b][c]] if s < 0 else [-S[b][c]])
    return E, Z, S


def decode(g, m, a, Z, S, model: set[int]):
    def val(l):
        if isinstance(l, bool):
            return l
        return (l in model) if l > 0 else (-l not in model)

    return [
        [[sum(1 << t for t in range(m) if val(Z[b][c][t])), -1 if val(S[b][c]) else 1] for c in range(a)]
        for b in range(g)
    ]


def j_ok(blocks) -> bool:
    a = len(blocks[0])
    for bl in blocks:
        vs = [v for v, _ in bl]
        if 0 in vs or len(set(vs)) != a:
            return False
    for i, j, k in itertools.combinations(range(a), 3):
        tot = sum(bl[i][1] * bl[j][1] * bl[k][1] for bl in blocks if bl[i][0] ^ bl[j][0] ^ bl[k][0] == 0)
        if tot:
            return False
    return True


def _comb(basis, cm):
    x = 0
    for r, v in enumerate(basis):
        if cm >> r & 1:
            x ^= v
    return x


def canon(m: int, blocks):
    """Canonical form (i)-(v) of a solution whose block 0 is already all + with columns in
    increasing point order."""
    assert all(s == 1 for _, s in blocks[0])
    assert [v for v, _ in blocks[0]] == sorted(v for v, _ in blocks[0])
    out = [blocks[0]]
    for bl in blocks[1:]:
        basis = []  # first-appearance basis, original coordinates
        newbl = []
        for v, s in bl:
            coord = next(
                (cm for cm in range(1 << len(basis))
                 if v == _comb(basis, cm)), None)
            if coord is None:
                basis.append(v)
                coord = 1 << (len(basis) - 1)
            newbl.append([coord, s])
        # translation: make unit-vector columns positive
        w = 0
        seen = 0
        for c, (v, s) in enumerate(newbl):
            if v & (v - 1) == 0 and not seen & v:
                seen |= v
                if s < 0:
                    w |= v
        newbl = [[v, s * (-1 if bin(v & w).count("1") & 1 else 1)] for v, s in newbl]
        out.append(newbl)
    out[1:] = sorted(out[1:], key=lambda bl: [v for v, _ in bl])
    return out


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) < 6:
        print(__doc__)
        return 2
    cmd = args[0]
    g, m, a = map(int, args[1:4])
    flags = [x for x in args if x.startswith("--")]
    args = [x for x in args if not x.startswith("--")]
    pairparity = "--pairparity" in flags
    contains = None
    if args[4].startswith("contains:"):
        missing, contains = None, [int(x) for x in args[4][9:].split(",")]
    else:
        missing = [] if args[4] == "-" else [int(x) for x in args[4].split(",")]
    if cmd == "encode":
        units = json.load(open(args[6])) if len(args) > 6 else None
        E, Z, S = build(g, m, a, missing, units, contains, pairparity)
        with open(args[5], "w") as f:
            f.write(f"p cnf {E.n} {len(E.clauses)}\n")
            for cl in E.clauses:
                f.write(" ".join(map(str, cl)) + " 0\n")
        print(f"wrote {args[5]}: {E.n} variables, {len(E.clauses)} clauses")
        return 0
    if cmd == "decode":
        E, Z, S = build(g, m, a, missing, None, contains, pairparity)
        model = set()
        status = None
        for line in open(args[5]):
            if line.startswith("s "):
                status = line.split()[1]
            if line.startswith("v "):
                model.update(int(x) for x in line.split()[1:] if int(x) > 0)
        if status != "SATISFIABLE":
            print(status or "no answer")
            return 1
        blocks = decode(g, m, a, Z, S, model)
        assert j_ok(blocks), "decoded blocks fail the criterion"
        print(json.dumps(blocks))
        return 0
    if cmd == "canon":
        entry = json.load(open(args[5]))["entries"][int(args[6])]
        print(json.dumps(canon(m, entry["blocks"])))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
