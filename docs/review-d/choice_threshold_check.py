"""Reviewer's separate check of problems/choice_threshold_k8n (t_2(6) = 21038) and
problems/choice_threshold_k9n (t_2(7) = 363671).

Written by account D for the review of 2026-12-22 from arXiv:2612.00371 (Allagan, Bobga,
Pereyra, Ngwane, Gao) and the two STATEMENT.md files. It imports nothing from problems/ and
shares no code with the verify scripts there. Run from the repo root:

    uv run python docs/review-d/choice_threshold_check.py --l 6     # about 10 minutes
    uv run python docs/review-d/choice_threshold_check.py --l 7     # about an hour, 3 GB of memory
    ... --quick      smaller samples, no type S sweep, graphs to 6 vertices only

With l lists of size l on the large side and m = l + 2 lists on the small side, it checks, in
integers throughout (numpy int64/uint64 arrays where the sets are large; every value fits):

1. Theorem 7.3 at this l (Table 3): the bounds L_b, L_c, L_d of Lemma 7.1 for families whose
   deficit is not concentrated in one component, times l^l, exceed the target. The star and
   triangle formulas of Lemma 7.1 are compared with brute-force weights on lists of size 4.
2. Lemma 7.4: every connected graph on at most 7 vertices with matching number at most 2 has
   a vertex cover of size at most 2 (C), or a vertex whose removal leaves a triangle and
   isolated vertices (T), or at most 5 vertices (S). All graphs, by brute force; larger orders
   are left to the proof (Tutte-Berge), which the review re-derives.
3. Type C: my own enumeration of the configurations and my own integer form of eq. (18),
   compared with brute-force weights on a sample; the configurations with l^l W <= target.
4. The certificates: configuration read back from the lists, minimal hitting sets recomputed,
   the load of every l-set, and the bound recomputed and compared with the stored one.
5. The three target-size assignments: every colouring of the small side contains a
   large-side list (no hitting-set theory: all choice functions, by their colour sets).
6. Type T: my own enumeration, w and v from minimal covers by supports, identity (25) compared
   with brute force on a sample; the minimum of l^l W.
7. Type S: my own enumeration of 5-list support vectors; the minimum of l^l W.
"""

from __future__ import annotations

import gzip
import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SETUP = {
    6: dict(folder="choice_threshold_k8n", target=21038, table3=[205, 11, 16],
            assignment="result.json", hkey="h6"),
    7: dict(folder="choice_threshold_k9n", target=363671, table3=[211, 15, 18],
            assignment="assignment.json.gz", hkey="h7"),
}
L = M = TARGET = 0
PROB = ROOT
ONE = np.uint64(1)


def load(path):
    if path.name.endswith(".gz"):
        with gzip.open(path, "rt") as f:
            return json.load(f)
    return json.loads(path.read_text())


# ------------------------------------------------------------------ brute force
def colour_sets(lists):
    """Sorted array of the distinct colour sets (bitmasks) used by the choice functions."""
    colours = sorted({c for x in lists for c in x})
    assert len(colours) <= 63
    pos = {c: i for i, c in enumerate(colours)}
    masks = [np.uint64(sum(1 << pos[c] for c in x)) for x in lists]
    images = np.zeros(1, dtype=np.uint64)
    for x in lists:
        bits = np.array([1 << pos[c] for c in x], dtype=np.uint64)
        images = np.unique((images[:, None] | bits[None, :]).ravel())
    return images, masks, pos


def minimal_hitting_sets(lists):
    """Minimal hitting sets as bitmasks: colour sets of choice functions that pass the
    private-list test (each colour of T is the only colour of T in some list)."""
    images, masks, pos = colour_sets(lists)
    alone = np.zeros_like(images)
    for m in masks:
        hit = images & m
        alone |= np.where(hit & (hit - ONE) == 0, hit, np.uint64(0))
    return images[alone == images], masks, pos


def brute_scaled(lists, s, power):
    """s^power * sum over minimal hitting sets of s^-|T|, an integer when power >= len(lists)."""
    if any(len(x) == 0 for x in lists):
        return 0
    hs, _, _ = minimal_hitting_sets(lists)
    sizes = np.bitwise_count(hs)
    total = Fraction(0)
    for k, n in zip(*np.unique(sizes, return_counts=True)):
        total += Fraction(int(n) * s ** power, s ** int(k))
    return total


# ------------------------------------------------------------------ 1. Theorem 7.3
def sigma(r):
    return 1 - Fraction(r, r + 1) ** (r + 1)


def check_concentration(expected_row):
    u = Fraction(TARGET, L ** L)
    lb = min(Fraction(11, 16), sigma(L + 1))
    lc = Fraction(11, 16) * min(Fraction(11, 16), sigma(L - 2))
    ld = min(sigma(i) * sigma(L - i) for i in range(1, L))
    row = [int((x - u) * 1000) for x in (lb, lc, ld)]
    assert row == expected_row, row
    least = min(Fraction(1), lb, lc, ld) * L ** L
    assert least > TARGET
    s = 4
    worst_star = {}
    for r in (1, 2, 3):
        for sizes in itertools.product(range(1, s + 1), repeat=r):
            if sum(sizes) > s:
                continue
            nxt = itertools.count()
            centre, leaves = [], []
            for k in sizes:
                shared = [next(nxt) for _ in range(k)]
                centre += shared
                leaves.append(shared + [next(nxt) for _ in range(s - k)])
            centre += [next(nxt) for _ in range(s - len(centre))]
            w = brute_scaled([centre] + leaves, s, 0)
            z = Fraction(sum(sizes), s)
            prod = Fraction(1)
            for k in sizes:
                prod *= 1 - Fraction(k, s)
            assert w == 1 - z * prod
            assert w >= sigma(r)
            worst_star[r] = min(worst_star.get(r, w), w)
    worst_tri = None
    for x, y, zz in itertools.product(range(1, s + 1), repeat=3):
        if x + y > s or x + zz > s or y + zz > s:
            continue
        nxt = itertools.count()
        a, b, c = [], [], []
        for k, (p, q) in ((x, (a, b)), (y, (a, c)), (zz, (b, c))):
            cols = [next(nxt) for _ in range(k)]
            p += cols
            q += cols
        for lst in (a, b, c):
            lst += [next(nxt) for _ in range(s - len(lst))]
        w = brute_scaled([a, b, c], s, 0)
        X, Y, Z = Fraction(x, s), Fraction(y, s), Fraction(zz, s)
        assert w == X + Y + Z - X * Y - X * Z - Y * Z + (1 - X - Y) * (1 - X - Z) * (1 - Y - Z)
        assert w >= Fraction(11, 16)
        worst_tri = w if worst_tri is None else min(worst_tri, w)
    # The identity behind the triangle bound: with u, v, w the private fractions,
    # 4 W = 3 + (w - u - v + 2uv)^2 - 4 u(1-u) v(1-v). Both sides are polynomials of degree at
    # most 4 in each of X, Y, Z, so agreement on a 5 x 5 x 5 grid proves it; then W >= 11/16
    # because 0 <= u, v <= 1 gives u(1-u) v(1-v) <= 1/16.
    grid = [Fraction(k, 7) for k in range(5)]
    for X, Y, Z in itertools.product(grid, repeat=3):
        uu, vv, ww = 1 - X - Y, 1 - X - Z, 1 - Y - Z
        lhs = 4 * (X + Y + Z - X * Y - X * Z - Y * Z + uu * vv * ww)
        assert lhs == 3 + (ww - uu - vv + 2 * uu * vv) ** 2 - 4 * uu * (1 - uu) * vv * (1 - vv)
    return row, least, worst_star, worst_tri


# ------------------------------------------------------------------ 2. Lemma 7.4
def has_three_disjoint_edges(edges):
    for a in range(len(edges)):
        i, j = edges[a]
        for b in range(a + 1, len(edges)):
            k, l = edges[b]
            if k in (i, j) or l in (i, j):
                continue
            for c in range(b + 1, len(edges)):
                p, q = edges[c]
                if p not in (i, j, k, l) and q not in (i, j, k, l):
                    return True
    return False


def check_lemma_7_4(nmax):
    counts = {}
    for n in range(2, nmax + 1):
        pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
        seen = 0
        for code in range(1 << len(pairs)):
            edges = [pairs[k] for k in range(len(pairs)) if code >> k & 1]
            adj = [0] * n
            for i, j in edges:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
            if 0 in adj:
                continue
            reach, frontier = 1, 1
            while frontier:
                new = 0
                for v in range(n):
                    if frontier >> v & 1:
                        new |= adj[v]
                frontier = new & ~reach
                reach |= new
            if reach != (1 << n) - 1:
                continue
            if has_three_disjoint_edges(edges):
                continue
            seen += 1
            if n <= 5:
                continue
            if any(all(i in (a, b) or j in (a, b) for i, j in edges) for a in range(n) for b in range(a, n)):
                continue
            type_t = False
            for a in range(n):
                left = [(i, j) for i, j in edges if a not in (i, j)]
                verts = {v for e in left for v in e}
                if len(left) == 3 and len(verts) == 3:
                    type_t = True
                    break
            assert type_t, (n, code)
        counts[n] = seen
    return counts


# ------------------------------------------------------------------ 3. type C
def type_c_configurations():
    kinds = [(u, v, g) for u in range(L + 1) for v in range(L + 1) for g in range(min(u, v) + 1)
             if u + v - g <= L]
    out = []

    def go(start, chosen, a, b):
        if len(chosen) == L:
            for j in range(L - max(a, b) + 1):
                out.append((tuple(chosen), j))
            return
        for k in range(start, len(kinds)):
            u, v, _ = kinds[k]
            if a + u <= L and b + v <= L:
                go(k, chosen + [kinds[k]], a + u, b + v)

    go(0, [], 0, 0)
    return out


def type_c_scaled(combo, j):
    """l^(l+2) W as an integer, from the case analysis behind eq. (18) (see the review)."""
    a = sum(k[0] for k in combo)
    b = sum(k[1] for k in combo)
    pa = pd = p0 = 1
    rho = []
    for u, v, g in combo:
        pa *= L - u
        pd *= L - v
        rho.append(L - u - v + g)
        p0 *= rho[-1]
    e = 0
    for i, (u, v, g) in enumerate(combo):
        t = (u - g) * (v - g)
        for h, r in enumerate(rho):
            if h != i:
                t *= r
        e += t
    c = L * (a + b - L + j) + (L - a - j) * (L - b - j)
    return L ** (L + 2) - L * a * pa - L * b * pd + c * p0 + L * e


def build_type_c(combo, j):
    nxt = itertools.count()
    a, d, blocks = [], [], []
    for u, v, g in combo:
        blk = [next(nxt) for _ in range(L)]
        a += blk[:u]
        d += blk[:g] + blk[u:u + v - g]
        blocks.append(blk)
    common = [next(nxt) for _ in range(j)]
    a += common
    d += common
    a += [next(nxt) for _ in range(L - len(a))]
    d += [next(nxt) for _ in range(L - len(d))]
    return blocks + [a, d]


def canon(combo, j):
    one = tuple(sorted(tuple(k) for k in combo))
    two = tuple(sorted((v, u, g) for u, v, g in combo))
    return min(one, two), j


def read_configurations(lists):
    """Every (combo, j) under which the family is two lists over pairwise disjoint ones."""
    sets = [frozenset(x) for x in lists]
    out = set()
    for ia, id_ in itertools.combinations(range(len(sets)), 2):
        blocks = [s for k, s in enumerate(sets) if k not in (ia, id_)]
        if any(x & y for x, y in itertools.combinations(blocks, 2)):
            continue
        a, d = sets[ia], sets[id_]
        union = frozenset().union(*blocks)
        combo = [(len(a & b), len(d & b), len(a & d & b)) for b in blocks]
        out.add(canon(combo, len((a & d) - union)))
    return out


def check_type_c(sample_step):
    cfgs = type_c_configurations()
    classes = {}
    graph_core_min = None
    for combo, j in cfgs:
        val = type_c_scaled(combo, j)
        classes.setdefault(canon(combo, j), val)
        # colours in at most two lists and a component on at most 6 lists (Remark 4.6)
        if j == 0 and all(g == 0 for _, _, g in combo) and sum(1 for k in combo if k[:2] == (0, 0)) >= M - 6:
            graph_core_min = val if graph_core_min is None else min(graph_core_min, val)
    limit = TARGET * L * L
    low = sorted((val, key) for key, val in classes.items() if val <= limit)
    rest = min(val for val in classes.values() if val > limit)
    keys = sorted(classes)
    sample = keys[::sample_step] + [key for _, key in low]
    for combo, j in sample:
        lists = build_type_c(combo, j)
        assert all(len(set(x)) == L for x in lists)
        assert brute_scaled(lists, L, L + 2) == type_c_scaled(combo, j), (combo, j)
    return len(cfgs), len(classes), low, Fraction(rest, L * L), len(sample), Fraction(graph_core_min, L * L)


# ------------------------------------------------------------------ 4. certificates
def drop_to_size(sets, weights, pos_count):
    """All subsets obtained by deleting one colour from each set: (subsets, weights)."""
    subs, wts = [], []
    for b in range(pos_count):
        bit = np.uint64(1 << b)
        sel = (sets & bit) != 0
        subs.append(sets[sel] ^ bit)
        wts.append(weights[sel])
    return np.concatenate(subs), np.concatenate(wts)


def check_certificates(low_keys, hkey):
    certs = load(PROB / "certificates.json.gz")["families"]
    found = {}
    for cert in certs:
        lists = cert["lists"]
        assert len(lists) == M and all(len(x) == L and len(set(x)) == L for x in lists)
        stated = canon([tuple(x) for x in cert["trip"]], cert["j"])
        assert stated in read_configurations(lists), stated
        hs, masks, pos = minimal_hitting_sets(lists)
        size = np.bitwise_count(hs).astype(np.int64)
        sizes = {int(k): int(n) for k, n in zip(*np.unique(size, return_counts=True))}
        assert min(sizes) == L
        h = sizes[L]
        weight = np.zeros(len(hs), dtype=np.int64)
        if "patterns" in cert:
            # weights are given per signature: how many colours of T lie in each class of
            # colours with the same set of lists
            patterns = [tuple(p) for p in cert["patterns"]]
            assert len(set(patterns)) == len(patterns)
            class_mask = [0] * len(patterns)
            for c, i in pos.items():
                p = tuple(k for k, x in enumerate(lists) if c in x)
                class_mask[patterns.index(p)] |= 1 << i
            sig = np.stack([np.bitwise_count(hs & np.uint64(cm)) for cm in class_mask], axis=1)
            table = {}
            for s, w in cert["weights"]:
                assert isinstance(w, int) and not isinstance(w, bool) and w > 0
                assert len(s) == len(patterns) and sum(s) > L and tuple(s) not in table
                table[tuple(s)] = w
            uniq, inverse = np.unique(sig, axis=0, return_inverse=True)
            per = np.array([table.get(tuple(int(x) for x in row), 0) for row in uniq], dtype=np.int64)
            weight = per[inverse.ravel()]
            assert not np.any(weight[size == L])
        else:
            index = {int(t): i for i, t in enumerate(hs)}
            for row in cert["weights"]:
                *cols, w = row
                assert isinstance(w, int) and not isinstance(w, bool) and w > 0
                i = index[sum(1 << pos[c] for c in cols)]
                assert size[i] > L and weight[i] == 0
                weight[i] = w
        total = int(weight.sum())
        npos = len(pos)
        parts_s, parts_w = [], []
        for k in sorted(sizes):
            if k == L:
                continue
            sel = (size == k) & (weight > 0)
            s, w = hs[sel], weight[sel]
            assert k - L in (1, 2)
            for _ in range(k - L):
                s, w = drop_to_size(s, w, npos)
            order = np.argsort(s, kind="stable")
            s, w = s[order], w[order]
            u, start = np.unique(s, return_index=True)
            sums = np.add.reduceat(w, start)
            if k - L == 2:
                # deleting two colours in either order gives every (T, subset) pair twice
                assert not np.any(sums % 2)
                sums //= 2
            parts_s.append(u)
            parts_w.append(sums)
        s = np.concatenate(parts_s)
        w = np.concatenate(parts_w)
        order = np.argsort(s, kind="stable")
        s, w = s[order], w[order]
        u, start = np.unique(s, return_index=True)
        loads = np.add.reduceat(w, start)
        cap = int(loads.max())
        assert cap <= cert["capacity"], (cap, cert["capacity"])
        bound = h + -(-total // cert["capacity"])
        assert cert[hkey] == h and cert["total"] == total and cert["bound"] == bound, (h, total, bound)
        assert bound >= TARGET
        found[stated] = (h, sizes, total, cap, cert["capacity"], bound, len(u))
    assert set(found) == set(low_keys), (sorted(found), sorted(low_keys))
    return found


# ------------------------------------------------------------------ 5. the assignments
def check_assignment(small, large):
    assert len(small) == M and all(len(x) == L and len(set(x)) == L for x in small)
    assert len(large) == TARGET and all(len(x) == L and len(set(x)) == L for x in large)
    images, _, pos = colour_sets(small)
    npos = len(pos)
    big = np.unique(np.array([sum(1 << pos[c] for c in x) for x in large if all(c in pos for c in x)],
                             dtype=np.uint64))
    assert np.all(np.bitwise_count(big) == L)

    def member(values, table):
        idx = np.searchsorted(table, values)
        idx[idx == len(table)] = 0
        return table[idx] == values

    def supersets(table):
        """All sets one colour larger than a member of table."""
        out = []
        for b in range(npos):
            bit = np.uint64(1 << b)
            out.append(table[(table & bit) == 0] | bit)
        return np.unique(np.concatenate(out))

    size = np.bitwise_count(images)
    by_size = {int(k): int(n) for k, n in zip(*np.unique(size, return_counts=True))}
    assert min(by_size) >= L and max(by_size) <= M
    assert M == L + 2
    exact = images[size == L]
    assert bool(member(exact, big).all()), "a colouring using l colours is not a large-side list"
    one_more = supersets(big)  # the (l+1)-sets that contain a large-side list
    part = images[size == L + 1]
    assert bool(member(part, one_more).all()), "a colouring using l+1 colours contains no large-side list"
    # an (l+2)-set contains a large-side list iff deleting one of its colours leaves a set of one_more
    part = images[size == L + 2]
    ok = np.zeros(len(part), dtype=bool)
    for b in range(npos):
        bit = np.uint64(1 << b)
        sel = np.nonzero(((part & bit) != 0) & ~ok)[0]
        if len(sel):
            ok[sel] = member(part[sel] ^ bit, one_more)
    assert bool(ok.all()), "a colouring using l+2 colours contains no large-side list"
    return len(big), by_size


# ------------------------------------------------------------------ 6. type T
def minimal_covers(supports, target):
    """Inclusion-minimal sets of distinct supports whose union contains target."""
    sup = [s & target for s in supports]
    out = set()

    def go(chosen, covered):
        if covered == target:
            out.add(frozenset(chosen))
            return
        need = min(target - covered)
        for k, s in enumerate(sup):
            if need in s and k not in chosen:
                go(chosen | {k}, covered | s)

    go(frozenset(), frozenset())
    good = []
    for cover in out:
        if all(sup[k] - frozenset().union(*(sup[x] for x in cover if x != k)) for k in cover):
            good.append(tuple(sorted(cover)))
    return good


T_SUPPORTS = [frozenset(s) for s in ((0, 1), (0, 2), (1, 2), (0,), (1,), (2,),
                                     (0, 1, 3), (0, 2, 3), (1, 2, 3), (0, 3), (1, 3), (2, 3), (3,))]
T_COVERS_W = minimal_covers(T_SUPPORTS[:6], frozenset({0, 1, 2}))
T_COVERS_V = minimal_covers(T_SUPPORTS, frozenset({0, 1, 2, 3}))


def type_t_weights(sizes, split, j):
    """(l^3 w, l^4 v): the triangle alone, and with the part of the centre outside the leaves."""
    w = 0
    for cover in T_COVERS_W:
        t = L ** (3 - len(cover))
        for k in cover:
            t *= sizes[k]
        w += t
    mult = [sizes[k] - split[k] for k in range(6)] + list(split) + [j]
    v = 0
    for cover in T_COVERS_V:
        t = L ** (4 - len(cover))
        for k in cover:
            t *= mult[k]
        v += t
    return w, v


def build_type_t(sizes, split, j, d):
    nxt = itertools.count()
    tri = [[], [], []]
    centre = []
    for k in range(6):
        cols = [next(nxt) for _ in range(sizes[k])]
        for i in T_SUPPORTS[k]:
            tri[i] += cols
        centre += cols[sizes[k] - split[k]:]
    centre += [next(nxt) for _ in range(j)]
    leaves = []
    for di in d:
        leaf = [next(nxt) for _ in range(L)]
        centre += leaf[L - di:]
        leaves.append(leaf)
    return leaves + tri + [centre]


def partitions(total, parts, cap):
    if parts == 0:
        if total == 0:
            yield ()
        return
    for first in range(min(total, cap), -1, -1):
        for rest in partitions(total - first, parts - 1, first):
            yield (first,) + rest


def check_type_t(sample_step):
    best = None
    count = 0
    brute = 0
    for n12 in range(1, L + 1):
        for n13 in range(1, n12 + 1):
            for n23 in range(1, n13 + 1):
                if n12 + n13 > L:
                    continue
                sizes = (n12, n13, n23, L - n12 - n13, L - n12 - n23, L - n13 - n23)
                for split in itertools.product(*(range(k + 1) for k in sizes)):
                    t = sum(split)
                    if t > L:
                        continue
                    for j in range(L - t + 1):
                        w, v = type_t_weights(sizes, split, j)
                        for d in partitions(L - t - j, M - 4, L):
                            prod = 1
                            for di in d:
                                prod *= L - di
                            # l^(l+2) W = l^(l-1) w* + (v* - l w*) prod(l - d_i), identity (25)
                            val = L ** (L - 1) * w + (v - L * w) * prod
                            if count % sample_step == 0:
                                lists = build_type_t(sizes, split, j, d)
                                assert all(len(set(x)) == L for x in lists)
                                assert brute_scaled(lists, L, L + 2) == val, (sizes, split, j, d)
                                brute += 1
                            count += 1
                            if best is None or val < best[0]:
                                best = (val, sizes, split, j, d)
    return count, best, brute


# ------------------------------------------------------------------ 7. type S
def check_type_s():
    full = frozenset(range(5))
    singles = [frozenset({i}) for i in range(5)]
    pairs = [frozenset(p) for p in itertools.combinations(range(5), 2)]
    triples = [frozenset(t) for t in itertools.combinations(range(5), 3)]
    supports = singles + pairs + triples
    covers = minimal_covers(supports, full)
    variable = pairs + triples
    # two positive supports must not cover all five lists (the core needs tau >= 3)
    clash = [[k for k, t in enumerate(variable) if k != i and (s | t) == full] for i, s in enumerate(variable)]
    rows = []
    mult = [0] * len(variable)
    left = [L] * 5

    def place(i):
        if i == len(variable):
            rows.append(left + mult)
            return
        place(i + 1)
        if any(mult[k] for k in clash[i]):
            return
        s = variable[i]
        top = min(left[x] for x in s)
        for m in range(1, top + 1):
            mult[i] = m
            for x in s:
                left[x] -= m
            place(i + 1)
            for x in s:
                left[x] += m
        mult[i] = 0

    place(0)
    arr = np.array(rows, dtype=np.int64)
    total = np.zeros(len(rows), dtype=np.int64)
    used = 0
    for cover in covers:
        if len(cover) < 3:
            a, b = cover
            assert not np.any((arr[:, a] > 0) & (arr[:, b] > 0))
            continue
        term = np.full(len(rows), L ** (L - len(cover)), dtype=np.int64)
        for k in cover:
            term *= arr[:, k]
        total += term
        used += 1
    best = int(total.min())
    hits = np.nonzero(total == best)[0]
    checked = 0
    for idx in list(range(0, len(rows), max(1, len(rows) // 40))) + [int(hits[0])]:
        row = rows[idx]
        nxt = itertools.count()
        lists = [[] for _ in range(5)]
        for k, s in enumerate(supports):
            for _ in range(row[k]):
                c = next(nxt)
                for x in s:
                    lists[x].append(c)
        assert all(len(x) == L for x in lists)
        assert brute_scaled(lists, L, L) == int(total[idx]), row
        checked += 1
    return len(rows), best, len(hits), rows[int(hits[0])], used, checked


# ------------------------------------------------------------------ driver
def main(argv):
    global L, M, TARGET, PROB
    quick = "--quick" in argv
    L = int(argv[argv.index("--l") + 1]) if "--l" in argv else 6
    setup = SETUP[L]
    M, TARGET, PROB = L + 2, setup["target"], ROOT / "problems" / setup["folder"]
    assert TARGET == L ** L - 2 * (L - 1) ** L + (L - 2) ** L + L * (L - 2) ** (L - 2)
    say = lambda *a: print(*a, flush=True)

    row, least, worst_star, worst_tri = check_concentration(setup["table3"])
    say(f"1. Table 3 row l = {L}: {row}; least l^l * bound for a deficit not concentrated in one component = "
        f"{float(least):.1f} > {TARGET}; brute force on lists of size 4: stars "
        f"{dict((r, str(w)) for r, w in worst_star.items())}, triangle minimum {worst_tri}")
    counts = check_lemma_7_4(6 if quick else 7)
    say(f"2. Lemma 7.4: connected graphs with matching number <= 2, by order: {counts}; "
        f"every one of order > 5 has type C or T")
    n, classes, low, rest, sampled, core = check_type_c((1499 if quick else 293) * (4 if L == 7 else 1))
    say(f"3. type C: {n} configurations with sum u <= l and sum v <= l, {classes} up to swapping the two lists; "
        f"{len(low)} with l^l W <= {TARGET}; the next value is {float(rest):.2f}; eq. (18) = brute force on {sampled}; "
        f"minimum over cores with colours in at most two lists on at most 6 lists: {core}")
    for val, (combo, j) in low:
        say(f"     l^l W = {float(Fraction(val, L * L)):.2f}  {combo} j={j}")
    found = check_certificates([key for _, key in low], setup["hkey"])
    tied = []
    for key, (h, sizes, total, cap, stored_cap, bound, nsets) in sorted(found.items()):
        say(f"4. certificate {key[0]} j={key[1]}: h_l = {h}, sizes {dict(sorted(sizes.items()))}, total {total}, "
            f"largest load {cap} over {nsets} l-sets (stated capacity {stored_cap}), bound {bound}")
        if bound == TARGET:
            tied.append(key)
    assert len(tied) == 3 and all(b[5] > TARGET for k, b in found.items() if k not in tied)
    record = load(PROB / setup["assignment"])
    extremal = load(PROB / "extremal.json.gz")["families"]
    seen = set()
    for name, small, large in [(setup["assignment"], record["small_side"], record["large_side"])] + \
            [("extremal.json.gz", e["small_side"], e["large_side"]) for e in extremal]:
        keys = read_configurations(small) & set(tied)
        assert len(keys) == 1, keys
        seen |= keys
        nbig, by_size = check_assignment(small, large)
        say(f"5. {name} {sorted(keys)[0][0]}: {nbig} distinct large-side lists; every colouring of the small side "
            f"contains one (distinct colour sets by size: {dict(sorted(by_size.items()))})")
    assert seen == set(tied)
    count, best, brute = check_type_t((4001 if quick else 797) * (4 if L == 7 else 1))
    say(f"6. type T: {count} configurations; min l^l W = {Fraction(best[0], L * L)} at {best[1:]}; "
        f"identity (25) = brute force on {brute}")
    assert Fraction(best[0], L * L) > TARGET
    if not quick:
        n, best_s, nbest, where, used, checked = check_type_s()
        say(f"7. type S: {n} support vectors; min l^l W = {best_s}, attained by {nbest} labelled vectors, e.g. "
            f"{where}; {used} minimal covers; brute force agrees on {checked}")
        assert best_s > TARGET
    say("ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
