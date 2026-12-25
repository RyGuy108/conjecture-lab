"""Reviewer's own checker and CNF encoder for octahedron_ramsey_k222.

Written from the definitions in problems/octahedron_ramsey_k222/STATEMENT.md only, before
reading the authors' verify scripts or encoders. Integers only. Imports nothing from
problems/.

Definition used. A copy of K_{2,2,2} in a graph G is a set of 6 distinct vertices with a
perfect matching M of that set (3 disjoint pairs) such that the 12 pairs of the 6-set that are
not in M are all edges of G. The 3 pairs of M are unconstrained (subgraph, not induced).

Commands (run from anywhere):
  paley                  both colour classes of the Paley colouring of K_29, two methods
  selftest               encoder against brute force on small cases
  cnf P K OUT            DIMACS CNF: K_30 colourings invariant under a permutation with K
                         cycles of length P (on 0..KP-1) and 30-KP fixed points, no
                         monochromatic copy
  ext OUT                DIMACS CNF: one-vertex extensions of the Paley colouring of K_29
  same P K THEIRS        is THEIRS (a DIMACS file) the same clause set as `cnf P K`, under
                         the variable map "orbits numbered by their least edge, edges (i,j),
                         i<j, in lexicographic order"?
  sameext THEIRS         the same for the extension CNF (variable v = edge {v-1, 29})
  circ N                 every circulant colouring of K_N (every set of red distances in
                         1..N//2): how many have no monochromatic copy
  types                  the cycle types of elements of prime order in Sym(30)
  search FILE [NODES]    solver-free check of a CNF of this shape (every clause all-positive or
                         all-negative): complete backtracking with unit propagation; prints
                         UNSAT, or a model, or gives up after NODES nodes
  swapclosed FILE        is the clause set closed under negating every literal (colour swap)?
  cube IN OUT LIT...     copy IN to OUT with the unit clauses LIT... appended

Cube argument used for (7,4), where one CaDiCaL run did not fit in 30 minutes: if F is closed
under negating every literal, then F and x1 is unsatisfiable iff F and -x1 is; so F is
unsatisfiable once F + (1) + (2) and F + (1) + (-2) both are.
"""

import sys
from itertools import combinations

N30 = 30

# the 15 pairs of positions of a 6-tuple, in a fixed order, and the 15 perfect matchings
PAIRS6 = [(a, b) for a in range(6) for b in range(a + 1, 6)]
PIDX = {p: i for i, p in enumerate(PAIRS6)}


def _matchings(items):
    if not items:
        yield []
        return
    a = items[0]
    for k in range(1, len(items)):
        b = items[k]
        rest = items[1:k] + items[k + 1:]
        for m in _matchings(rest):
            yield [(a, b)] + m


MATCHINGS6 = [tuple(PIDX[p] for p in m) for m in _matchings(list(range(6)))]
assert len(MATCHINGS6) == 15
# for each matching, the 12 position-pairs that must be edges
NONMATCH = [tuple(i for i in range(15) if i not in m) for m in MATCHINGS6]


# ---------------------------------------------------------------------------------------
# direct checks of a colouring
# ---------------------------------------------------------------------------------------

def has_copy_bruteforce(n, adj):
    """adj[i][j] in {0,1}: is there a copy of K_{2,2,2}? All 6-sets, all 15 matchings."""
    for six in combinations(range(n), 6):
        e = [adj[six[a]][six[b]] for a, b in PAIRS6]
        s = sum(e)
        if s < 12:
            continue
        for nm in NONMATCH:
            if all(e[i] for i in nm):
                return six
    return None


def count_copies_bruteforce(n, adj):
    c = 0
    for six in combinations(range(n), 6):
        e = [adj[six[a]][six[b]] for a, b in PAIRS6]
        if sum(e) < 12:
            continue
        for nm in NONMATCH:
            if all(e[i] for i in nm):
                c += 1
    return c


def has_copy_pairs(n, adj):
    """Second method. A copy exists iff there are two vertices a, a' (adjacent or not) and a
    4-cycle b c b' c' (as a subgraph) inside their common neighbourhood; such a 4-cycle exists
    iff two vertices b, b' of the common neighbourhood W have two common neighbours in W."""
    mask = [0] * n
    for i in range(n):
        for j in range(n):
            if i != j and adj[i][j]:
                mask[i] |= 1 << j
    for a in range(n):
        for a2 in range(a + 1, n):
            w = mask[a] & mask[a2]
            ws = [v for v in range(n) if (w >> v) & 1]
            for x in range(len(ws)):
                for y in range(x + 1, len(ws)):
                    b, b2 = ws[x], ws[y]
                    common = mask[b] & mask[b2] & w
                    if bin(common).count("1") >= 2:
                        return (a, a2, b, b2)
    return None


def paley29():
    sq = {(x * x) % 29 for x in range(1, 29)}
    red = [[1 if (i != j and (i - j) % 29 in sq) else 0 for j in range(29)] for i in range(29)]
    return red, sq


def complement(n, adj):
    return [[1 if (i != j and not adj[i][j]) else 0 for j in range(n)] for i in range(n)]


def cmd_paley():
    red, sq = paley29()
    assert len(sq) == 14 and (29 - 1) % 4 == 0
    for i in range(29):
        assert red[i][i] == 0
        for j in range(29):
            assert red[i][j] == red[j][i]
        assert sum(red[i]) == 14
    blue = complement(29, red)
    ok = True
    for name, g in (("red", red), ("blue", blue)):
        r1 = has_copy_pairs(29, g)
        r2 = has_copy_bruteforce(29, g)
        print(f"Paley(29) {name}: pair method -> {r1}; brute force over 6-sets -> {r2}")
        ok = ok and r1 is None and r2 is None
    print("OK: no monochromatic K_{2,2,2}; R >= 30" if ok else "FAIL")
    return 0 if ok else 1


# ---------------------------------------------------------------------------------------
# encoder
# ---------------------------------------------------------------------------------------

def perm_of_type(n, p, k):
    assert p >= 2 and k >= 1 and p * k <= n
    s = list(range(n))
    for c in range(k):
        for t in range(p):
            s[c * p + t] = c * p + (t + 1) % p
    return s


def edge_orbits(n, sigma):
    """orb[i][j] = orbit index (0-based) of the pair {i,j} under <sigma>; orbits numbered by
    their least pair (i<j) in lexicographic order. Returns (orb, list of orbits)."""
    orb = [[-1] * n for _ in range(n)]
    orbits = []
    for i in range(n):
        for j in range(i + 1, n):
            if orb[i][j] >= 0:
                continue
            idx = len(orbits)
            members = []
            a, b = i, j
            while orb[a][b] < 0:
                orb[a][b] = orb[b][a] = idx
                members.append((min(a, b), max(a, b)))
                a, b = sigma[a], sigma[b]
            orbits.append(members)
    return orb, orbits


def clause_masks(n, orb):
    """Set of clause supports, each as an int bitmask over orbit indices: one for every copy of
    K_{2,2,2} in K_n (every 6-set and each of its 15 matchings)."""
    bit = [[(1 << orb[i][j]) if i != j else 0 for j in range(n)] for i in range(n)]
    out = set()
    add = out.add
    for six in combinations(range(n), 6):
        a, b, c, d, e, f = six
        ba, bb, bc, bd, be = bit[a], bit[b], bit[c], bit[d], bit[e]
        m = (ba[b], ba[c], ba[d], ba[e], ba[f], bb[c], bb[d], bb[e], bb[f],
             bc[d], bc[e], bc[f], bd[e], bd[f], be[f])
        for nm in NONMATCH:
            x = 0
            for i in nm:
                x |= m[i]
            add(x)
    return out


def mask_vars(x):
    v = []
    i = 0
    while x:
        if x & 1:
            v.append(i + 1)
        x >>= 1
        i += 1
    return v


def write_cnf(path, nvars, masks, extra=()):
    """Each mask gives two clauses: not all red (all literals negative) and not all blue (all
    literals positive). Variable true = red. Sorted for a reproducible file."""
    ms = sorted(masks)
    with open(path, "w") as fh:
        fh.write(f"p cnf {nvars} {2 * len(ms) + len(extra)}\n")
        for x in ms:
            vs = mask_vars(x)
            fh.write(" ".join(str(-v) for v in vs) + " 0\n")
            fh.write(" ".join(str(v) for v in vs) + " 0\n")
        for cl in extra:
            fh.write(" ".join(str(v) for v in cl) + " 0\n")


def read_cnf(path):
    """Returns (nvars, declared clause count, list of clauses as tuples of ints)."""
    nv = nc = None
    cls = []
    cur = []
    with open(path) as fh:
        for line in fh:
            if line.startswith("c"):
                continue
            if line.startswith("p"):
                t = line.split()
                assert t[1] == "cnf"
                nv, nc = int(t[2]), int(t[3])
                continue
            for tok in line.split():
                v = int(tok)
                if v == 0:
                    cls.append(tuple(cur))
                    cur = []
                else:
                    cur.append(v)
    assert not cur, "unterminated clause"
    return nv, nc, cls


def cmd_cnf(p, k, out):
    sigma = perm_of_type(N30, p, k)
    orb, orbits = edge_orbits(N30, sigma)
    masks = clause_masks(N30, orb)
    write_cnf(out, len(orbits), masks)
    print(f"({p},{k}): {len(orbits)} orbit variables, {len(masks)} supports, {2 * len(masks)} clauses -> {out}")
    return 0


def compare(nv_mine, masks_mine, path):
    """Exact comparison of clause sets. Their file is read as a set of (sign, support) with
    sign in {+,-,mixed}. Reports clauses of theirs that are not copy clauses of mine
    (extra constraints, e.g. symmetry breaking) and copy clauses of mine that they lack."""
    nv, nc, cls = read_cnf(path)
    pos, neg, other = set(), set(), []
    dup_lits = 0
    for cl in cls:
        if len(set(cl)) != len(cl):
            dup_lits += 1
        if all(v > 0 for v in cl):
            x = 0
            for v in cl:
                x |= 1 << (v - 1)
            pos.add(x)
        elif all(v < 0 for v in cl):
            x = 0
            for v in cl:
                x |= 1 << (-v - 1)
            neg.add(x)
        else:
            other.append(cl)
    print(f"theirs: p cnf {nv} {nc}; clauses read {len(cls)}; distinct all-positive {len(pos)}, "
          f"all-negative {len(neg)}, mixed-sign {len(other)}, clauses with a repeated literal {dup_lits}")
    print(f"mine:   {nv_mine} variables, {len(masks_mine)} supports, {2 * len(masks_mine)} clauses")
    ok = True
    if nv != nv_mine:
        print(f"DIFF: variable count {nv} vs {nv_mine}")
        ok = False
    if nc != len(cls):
        print(f"DIFF: header says {nc} clauses, file has {len(cls)}")
        ok = False
    for name, s in (("positive", pos), ("negative", neg)):
        extra = s - masks_mine
        missing = masks_mine - s
        print(f"  {name}: theirs-not-mine {len(extra)}, mine-not-theirs {len(missing)}")
        if extra:
            ok = False
            print("   e.g. theirs-not-mine", [mask_vars(x) for x in sorted(extra)[:5]])
        if missing:
            # equivalent anyway if each missing clause is subsumed by a clause of theirs
            ssorted = sorted(s, key=lambda x: bin(x).count("1"))
            unsub = [x for x in missing if not any((y & x) == y for y in ssorted)]
            print(f"   of the missing, not subsumed by a clause of theirs: {len(unsub)}")
            if unsub:
                ok = False
                print("   e.g.", [mask_vars(x) for x in sorted(unsub)[:5]])
    if other:
        ok = False
        print("  mixed-sign clauses (not copy clauses), first few:", other[:10])
    print("SAME clause set (as sets, under the stated variable map)" if ok else "NOT THE SAME")
    return 0 if ok else 1


def cmd_same(p, k, theirs):
    sigma = perm_of_type(N30, p, k)
    orb, orbits = edge_orbits(N30, sigma)
    masks = clause_masks(N30, orb)
    return compare(len(orbits), masks, theirs)


# ---------------------------------------------------------------------------------------
# one-vertex extension of the Paley colouring of K_29
# ---------------------------------------------------------------------------------------

def ext_clauses_generic():
    """Vertex 29 is new; variable i+1 (i = 0..28) true iff the pair {i,29} is red. For every
    copy of K_{2,2,2} in K_30 that uses vertex 29: if all its pairs inside 0..28 are red, the
    pairs to 29 are not all red; the same for blue. Copies inside 0..28 give no clause (the
    Paley colouring has none, checked by `paley`)."""
    red, _ = paley29()
    neg, pos = set(), set()
    for five in combinations(range(29), 5):
        six = five + (29,)
        col = []
        var = []
        for a, b in PAIRS6:
            u, v = six[a], six[b]
            if v == 29:
                col.append(-1)
                var.append(u)
            else:
                col.append(red[u][v])
                var.append(-1)
        for nm in NONMATCH:
            fixed = [col[i] for i in nm if col[i] >= 0]
            x = 0
            for i in nm:
                if col[i] < 0:
                    x |= 1 << var[i]
            assert bin(x).count("1") == 4 and len(fixed) == 8
            if all(c == 1 for c in fixed):
                neg.add(x)
            if all(c == 0 for c in fixed):
                pos.add(x)
    return neg, pos


def ext_clauses_cycles():
    """Second derivation. A copy through 29 is {29,a'} plus a 4-cycle b c b' c' on 4 other
    vertices; the 4 pairs from 29 go to the 4-cycle. The fixed pairs are the 4 cycle edges and
    the 4 pairs from a' to the cycle."""
    red, _ = paley29()
    neg, pos = set(), set()
    for q in combinations(range(29), 4):
        w, x, y, z = q
        x4 = (1 << w) | (1 << x) | (1 << y) | (1 << z)
        # the three ways to split q into the two opposite pairs of a 4-cycle
        for (b, b2), (c, c2) in (((w, x), (y, z)), ((w, y), (x, z)), ((w, z), (x, y))):
            cyc = (red[b][c], red[b][c2], red[b2][c], red[b2][c2])
            if cyc == (1, 1, 1, 1) or cyc == (0, 0, 0, 0):
                colour = cyc[0]
                for a2 in range(29):
                    if a2 in q:
                        continue
                    if all(red[a2][v] == colour for v in q):
                        (neg if colour == 1 else pos).add(x4)
                        break
    return neg, pos


def cmd_ext(out):
    neg, pos = ext_clauses_generic()
    neg2, pos2 = ext_clauses_cycles()
    assert neg == neg2 and pos == pos2, "the two derivations of the extension clauses differ"
    with open(out, "w") as fh:
        fh.write(f"p cnf 29 {len(neg) + len(pos)}\n")
        for x in sorted(neg):
            fh.write(" ".join(str(-v) for v in mask_vars(x)) + " 0\n")
        for x in sorted(pos):
            fh.write(" ".join(str(v) for v in mask_vars(x)) + " 0\n")
    print(f"extension: 29 variables, {len(neg)} all-negative and {len(pos)} all-positive clauses "
          f"(two derivations agree) -> {out}")
    return 0


def cmd_sameext(theirs):
    neg, pos = ext_clauses_generic()
    nv, nc, cls = read_cnf(theirs)
    tneg, tpos, other = set(), set(), []
    for cl in cls:
        if all(v > 0 for v in cl):
            tpos.add(sum(1 << (v - 1) for v in set(cl)))
        elif all(v < 0 for v in cl):
            tneg.add(sum(1 << (-v - 1) for v in set(cl)))
        else:
            other.append(cl)
    print(f"theirs: p cnf {nv} {nc}; read {len(cls)}; all-negative {len(tneg)}, all-positive {len(tpos)}, "
          f"mixed {len(other)}")
    print(f"mine:   29 variables; all-negative {len(neg)}, all-positive {len(pos)}")
    ok = nv == 29 and nc == len(cls) and tneg == neg and tpos == pos and not other
    if not ok:
        print("  neg theirs-mine", len(tneg - neg), "mine-theirs", len(neg - tneg))
        print("  pos theirs-mine", len(tpos - pos), "mine-theirs", len(pos - tpos))
        print("  other:", other[:10])
        # unit or short extra clauses may be symmetry breaking; list them
        ex = [cl for cl in cls if len(cl) != 4]
        print("  clauses of length != 4:", ex[:10])
    print("SAME" if ok else "NOT THE SAME")
    return 0 if ok else 1


# ---------------------------------------------------------------------------------------
# self-test of the encoder on small cases, against the direct checkers
# ---------------------------------------------------------------------------------------

def _colouring_from_assignment(n, orb, bits):
    return [[(1 if i != j and (bits >> orb[i][j]) & 1 else 0) for j in range(n)] for i in range(n)]


def cmd_selftest():
    ok = True
    # (n, permutation) cases small enough to enumerate every invariant colouring
    cases = [
        (6, list(range(6))),                      # all 2^15 colourings of K_6
        (7, perm_of_type(7, 7, 1)),               # 2^3
        (8, perm_of_type(8, 2, 3)),               # 2^2-type with 2 fixed points
        (9, perm_of_type(9, 3, 3)),
        (10, perm_of_type(10, 5, 2)),             # 2^9
        (11, perm_of_type(11, 5, 2)),             # one fixed point
        (11, perm_of_type(11, 11, 1)),
        (12, perm_of_type(12, 3, 4)),             # 2^22 is too many; sampled below
    ]
    for n, sigma in cases:
        orb, orbits = edge_orbits(n, sigma)
        nv = len(orbits)
        # orbits really are the orbits: sizes sum to C(n,2), closed under sigma
        assert sum(len(o) for o in orbits) == n * (n - 1) // 2
        for i in range(n):
            for j in range(n):
                if i != j:
                    assert orb[i][j] == orb[sigma[i]][sigma[j]]
        masks = clause_masks(n, orb)
        if nv <= 15:
            assigns = range(1 << nv)
        else:
            # deterministic sample (linear congruential, integers only)
            s, assigns = 12345, []
            for _ in range(3000):
                s = (s * 6364136223846793005 + 1442695040888963407) % (1 << 64)
                assigns.append(s >> (64 - nv) if nv <= 64 else s)
        full = (1 << nv) - 1
        bad = 0
        nfree = 0
        for bits in assigns:
            # CNF satisfied iff no support is all-true (all red) or all-false (all blue)
            sat = all((x & bits) != x and (x & (full ^ bits)) != x for x in masks)
            red = _colouring_from_assignment(n, orb, bits)
            blue = complement(n, red)
            free1 = has_copy_pairs(n, red) is None and has_copy_pairs(n, blue) is None
            free2 = has_copy_bruteforce(n, red) is None and has_copy_bruteforce(n, blue) is None
            if not (sat == free1 == free2):
                bad += 1
            nfree += sat
        print(f"selftest n={n} sigma={sigma}: {nv} variables, {len(masks)} supports, "
              f"{len(assigns)} assignments, {nfree} satisfy, mismatches {bad}")
        ok = ok and bad == 0
    # the two direct methods agree on the copy count's zero-ness for random graphs on 9 vertices
    s = 99
    mism = 0
    for _ in range(300):
        adj = [[0] * 9 for _ in range(9)]
        for i in range(9):
            for j in range(i + 1, 9):
                s = (s * 6364136223846793005 + 1442695040888963407) % (1 << 64)
                # dense graphs so that copies are common
                if (s >> 40) % 10 < 8:
                    adj[i][j] = adj[j][i] = 1
        if (has_copy_pairs(9, adj) is None) != (has_copy_bruteforce(9, adj) is None):
            mism += 1
    print(f"selftest direct methods on 300 dense graphs on 9 vertices: mismatches {mism}")
    # K_{2,2,2} itself has exactly 1 copy; K_6 has 15; K_6 minus 2 disjoint edges has 1... (3 matchings
    # contain both missing edges: 1) ; K_6 minus a path of 2 edges has 0
    k6 = [[1 if i != j else 0 for j in range(6)] for i in range(6)]
    assert count_copies_bruteforce(6, k6) == 15
    o = [row[:] for row in k6]
    for a, b in ((0, 1), (2, 3), (4, 5)):
        o[a][b] = o[b][a] = 0
    assert count_copies_bruteforce(6, o) == 1 and has_copy_pairs(6, o) is not None
    o2 = [row[:] for row in k6]
    for a, b in ((0, 1), (1, 2)):
        o2[a][b] = o2[b][a] = 0
    assert count_copies_bruteforce(6, o2) == 0 and has_copy_pairs(6, o2) is None
    o3 = [row[:] for row in o]
    o3[0][2] = o3[2][0] = 0
    assert count_copies_bruteforce(6, o3) == 0 and has_copy_pairs(6, o3) is None
    ok = ok and mism == 0
    print("selftest OK" if ok else "selftest FAIL")
    return 0 if ok else 1


# ---------------------------------------------------------------------------------------
# circulant screens (claim part 3) and the list of cycle types (the group-theory step)
# ---------------------------------------------------------------------------------------

def circulant_has_copy(n, dset):
    """Graph on Z_n, i ~ j iff the distance min(|i-j|, n-|i-j|) is in dset. Translations are
    automorphisms, so if a copy exists then one exists whose part {a,a'} has a = 0."""
    row = 0
    for d in dset:
        row |= 1 << d
        row |= 1 << (n - d)
    full = (1 << n) - 1
    mask = [((row << i) | (row >> (n - i))) & full for i in range(n)]
    for a2 in range(1, n):
        w = mask[0] & mask[a2]
        ws = [v for v in range(n) if (w >> v) & 1]
        for x in range(len(ws)):
            mx = mask[ws[x]] & w
            for y in range(x + 1, len(ws)):
                c = mx & mask[ws[y]]
                if c & (c - 1):
                    return True
    return False


def cmd_circ(n):
    h = n // 2
    dists = list(range(1, h + 1))
    free = []
    # cross-check of the translation shortcut against the general pair method, on a sample
    s = 4242
    for _ in range(40):
        s = (s * 6364136223846793005 + 1442695040888963407) % (1 << 64)
        bits = s >> (64 - h)
        dset = [d for d in dists if (bits >> (d - 1)) & 1]
        adj = [[1 if i != j and min((i - j) % n, (j - i) % n) in dset else 0 for j in range(n)]
               for i in range(n)]
        assert circulant_has_copy(n, dset) == (has_copy_pairs(n, adj) is not None)
    for bits in range(1 << h):
        red = [d for d in dists if (bits >> (d - 1)) & 1]
        if circulant_has_copy(n, red):
            continue
        blue = [d for d in dists if not (bits >> (d - 1)) & 1]
        if circulant_has_copy(n, blue):
            continue
        free.append(red)
    print(f"circulants on Z_{n}: {1 << h} sets of red distances, {len(free)} with no monochromatic "
          f"K_{{2,2,2}}: {free}")
    if n == 29:
        sq = sorted({min((x * x) % 29, 29 - (x * x) % 29) for x in range(1, 29)})
        non = [d for d in dists if d not in sq]
        print("  Paley distances", sq, "complement", non, "-> exactly these two:",
              sorted(free) == sorted([sq, non]))
    return 0


def cmd_types():
    """An element of prime order p of Sym(30) is a product of k >= 1 disjoint p-cycles, kp <= 30."""
    screened = {(29, 1), (23, 1), (19, 1), (17, 1), (13, 1), (13, 2), (11, 1), (11, 2), (7, 1),
                (7, 2), (7, 3), (7, 4), (5, 5), (5, 4), (5, 3), (5, 2)}
    primes = [p for p in range(2, 31) if all(p % d for d in range(2, p))]
    for p in primes:
        ks = list(range(1, 30 // p + 1))
        missing = [k for k in ks if (p, k) not in screened]
        print(f"p = {p}: k = 1..{30 // p}; not screened: {missing if missing else 'none'}")
    assert all((p, k) in screened for p in primes if p >= 7 for k in range(1, 30 // p + 1))
    assert not any(p > 30 for p, _ in screened)
    print("every type p^k 1^(30-kp) with p >= 7 prime is screened; primes above 30 do not divide 30!")
    return 0


# ---------------------------------------------------------------------------------------
# a small complete search, to confirm the smallest refutations without a SAT solver
# ---------------------------------------------------------------------------------------

def cmd_search(path, limit):
    """Clauses are read as supports: an all-negative clause with support x is violated iff every
    variable of x is true, an all-positive one iff every variable of x is false. Backtracking
    over the variables in order of first appearance, with unit propagation to a fixed point at
    every node. Complete: prints UNSAT only when every branch ended in a violated clause."""
    nv, nc, cls = read_cnf(path)
    neg, pos = set(), set()
    for cl in cls:
        if all(v > 0 for v in cl):
            pos.add(sum(1 << (v - 1) for v in set(cl)))
        elif all(v < 0 for v in cl):
            neg.add(sum(1 << (-v - 1) for v in set(cl)))
        else:
            print("mixed-sign clause: not handled")
            return 2
    neg = sorted(neg)
    pos = sorted(pos)
    full = (1 << nv) - 1
    nodes = [0]

    def propagate(t, f):
        """t, f: masks of the variables set true / false. Returns (t, f) or None on conflict."""
        while True:
            changed = False
            for x in neg:          # not all of x true
                r = x & ~t         # variables of x not yet true
                if r == 0:
                    return None
                if r & (r - 1) == 0 and not (r & f):
                    f |= r         # the last one must be false
                    changed = True
            for x in pos:          # not all of x false
                r = x & ~f
                if r == 0:
                    return None
                if r & (r - 1) == 0 and not (r & t):
                    t |= r
                    changed = True
            if not changed:
                return t, f

    def solve(t, f):
        nodes[0] += 1
        if nodes[0] > limit:
            raise OverflowError
        st = propagate(t, f)
        if st is None:
            return None
        t, f = st
        free = full & ~(t | f)
        if free == 0:
            return t
        b = free & (-free)        # lowest unassigned variable
        r = solve(t | b, f)
        if r is not None:
            return r
        return solve(t, f | b)

    sys.setrecursionlimit(10000)
    try:
        r = solve(0, 0)
    except OverflowError:
        print(f"{path}: gave up after {limit} nodes (no answer)")
        return 3
    if r is None:
        print(f"{path}: UNSAT by complete search, {nodes[0]} nodes, {nv} variables, "
              f"{len(neg) + len(pos)} distinct clauses")
        return 0
    # a model: check it against every clause before printing
    assert all(x & ~r for x in neg) and all(x & r for x in pos)
    print(f"{path}: SAT, model (true variables) {mask_vars(r)}, {nodes[0]} nodes")
    return 1


def cmd_swapclosed(path):
    nv, nc, cls = read_cnf(path)
    as_set = {tuple(sorted(cl)) for cl in cls}
    ok = all(tuple(sorted(-v for v in cl)) in as_set for cl in as_set)
    print(f"{path}: {len(as_set)} distinct clauses; closed under negating every literal: {ok}")
    return 0 if ok else 1


def cmd_cube(src, dst, lits):
    with open(src) as fh, open(dst, "w") as out:
        hdr = fh.readline().split()
        assert hdr[:2] == ["p", "cnf"]
        out.write(f"p cnf {hdr[2]} {int(hdr[3]) + len(lits)}\n")
        for line in fh:
            out.write(line)
        for v in lits:
            assert v != 0 and abs(v) <= int(hdr[2])
            out.write(f"{v} 0\n")
    print(f"{dst}: {src} plus unit clauses {lits}")
    return 0


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    c = argv[1]
    if c == "paley":
        return cmd_paley()
    if c == "selftest":
        return cmd_selftest()
    if c == "cnf":
        return cmd_cnf(int(argv[2]), int(argv[3]), argv[4])
    if c == "ext":
        return cmd_ext(argv[2])
    if c == "same":
        return cmd_same(int(argv[2]), int(argv[3]), argv[4])
    if c == "sameext":
        return cmd_sameext(argv[2])
    if c == "circ":
        return cmd_circ(int(argv[2]))
    if c == "types":
        return cmd_types()
    if c == "swapclosed":
        return cmd_swapclosed(argv[2])
    if c == "cube":
        return cmd_cube(argv[2], argv[3], [int(x) for x in argv[4:]])
    if c == "search":
        return cmd_search(argv[2], int(argv[3]) if len(argv) > 3 else 1000000)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
