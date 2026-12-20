"""Search and certificates for t_2(7), the least n with K_{9,n} not 7-choosable.

Run from the repo root (needs HiGHS for the linear programs):
    uv run --with highspy python problems/choice_threshold_k9n/search.py

Covering formulation (arXiv:2612.00371, Lemma 2.1): an assignment of 7-lists F = (L_1..L_9) to
the small side of K_{9,n} has no proper colouring together with large-side lists C_1..C_n iff
every minimal hitting set (MHS) of F contains some C_j. So t_2(7) = min over admissible F
(every MHS has size >= 7) of cov(F), the least number of 7-sets meeting that condition, and
cov(F) >= 7^7 W(F) with W(F) = sum over MHS T of 7^-|T| (Theorem 2.2 there).

By Theorems 7.3 and 7.6 of arXiv:2612.00371 (stated for every l >= 3), a family attaining
t_2(7) has exactly one non-trivial intersection component, of type C (two lists A, D over
pairwise disjoint lists), T (a centre over a triangle and disjoint lists) or S (at most 5
lists, the rest isolated, and then cov = 7^7 W(component)). This script is the l = 6 search of
choice_threshold_k8n with L = 7, except for the certificates and the completion:

  * type C: enumerates all 56,720 incidence configurations (u_i, v_i, g_i) for the seven other
    lists plus the common outside multiplicity j, with a <= b, evaluates 7^9 W by the closed
    form (18) of the paper, and keeps those with 7^7 W < 363671 (6 survive);
  * for each survivor, a covering LP reduced by symmetry: colours with the same membership
    pattern (set of lists containing them) are interchangeable, so the LP dual may be taken
    constant on each class-count signature of the MHS of size > 7. The LP over signatures is
    solved and rounded down to integer weights y_sig; then cov >= h_7 + ceil(Y / capacity),
    Y = sum over MHS T of size > 7 of y_sig(T), capacity = the largest load of a 7-set;
  * type T: enumerates all 43,834 configurations and evaluates 7^7 W by identity (25);
  * type S: enumerates all 3,829,325 five-list support vectors and evaluates 7^7 W;
  * builds the canonical family F_0 and an explicit completion with 363671 lists: the 341,796
    forced transversals plus, for each block i, the sets {a_i, d_i} together with one
    non-centre colour of every block other than i and i+1 (mod 7).

Writes assignment.json.gz (the K_{9,363671} assignment), result.json (the small side and the
sweep summaries) and certificates.json.gz (the six type-C families and their signature weights).
"""

from __future__ import annotations

import gzip
import itertools
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
L = 7
TARGET = 363671  # U_2(7) = N(7,2) + 7 * 5^5 = 341796 + 21875


# ---------------------------------------------------------------- minimal hitting sets
def mhs(lists: list[list[int]]) -> list[frozenset[int]]:
    cols = sorted({c for x in lists for c in x})
    idx = {c: i for i, c in enumerate(cols)}
    masks = [sum(1 << idx[c] for c in x) for x in lists]
    out: set[int] = set()
    stack = [(0, 0)]
    while stack:
        i, t = stack.pop()
        while i < len(masks) and masks[i] & t:
            i += 1
        if i == len(masks):
            s, ok = t, True
            while s and ok:
                c = s & -s
                s ^= c
                ok = any((m & t) == c for m in masks)
            if ok:
                out.add(t)
            continue
        r = masks[i]
        while r:
            c = r & -r
            r ^= c
            stack.append((i + 1, t | c))
    return [frozenset(cols[b] for b in range(len(cols)) if t >> b & 1) for t in out]


def weight(lists: list[list[int]]) -> Fraction:
    if any(len(x) == 0 for x in lists):
        return Fraction(0)
    return sum((Fraction(1, L ** len(t)) for t in mhs(lists)), Fraction(0))


# ---------------------------------------------------------------- families
def canonical() -> list[list[int]]:
    """F_0: seven disjoint blocks B_i = {7i..7i+6} and two disjoint transversal centres."""
    blocks = [[L * i + k for k in range(L)] for i in range(L)]
    return blocks + [[L * i + c for i in range(L)] for c in range(2)]


def family_c(trip: tuple[tuple[int, int, int], ...], j: int) -> list[list[int]]:
    """Type C: lists A, D and seven disjoint lists B_i with |A∩B_i|=u, |D∩B_i|=v, |A∩D∩B_i|=g."""
    nxt = itertools.count()
    a: list[int] = []
    d: list[int] = []
    bs = []
    for u, v, g in trip:
        b = []
        for _ in range(g):
            c = next(nxt); a.append(c); d.append(c); b.append(c)
        for _ in range(u - g):
            c = next(nxt); a.append(c); b.append(c)
        for _ in range(v - g):
            c = next(nxt); d.append(c); b.append(c)
        while len(b) < L:
            b.append(next(nxt))
        bs.append(b)
    for _ in range(j):
        c = next(nxt); a.append(c); d.append(c)
    while len(a) < L:
        a.append(next(nxt))
    while len(d) < L:
        d.append(next(nxt))
    return [a, d] + bs


TRIPLES = [(u, v, g) for u in range(L + 1) for v in range(L + 1)
           for g in range(min(u, v) + 1) if u + v - g <= L]


def configs_c():
    """All (trip, j): multisets of 7 triples with sum u <= sum v <= 7, then j."""
    def rec(start, left, ra, rb, acc):
        if left == 0:
            a, b = L - ra, L - rb
            if a <= b:
                for j in range(min(ra, rb) + 1):
                    yield tuple(acc), j
            return
        for k in range(start, len(TRIPLES)):
            u, v, g = TRIPLES[k]
            if u <= ra and v <= rb:
                acc.append(TRIPLES[k])
                yield from rec(k, left - 1, ra - u, rb - v, acc)
                acc.pop()
    yield from rec(0, L, L, L, [])


def weight_c(trip, j) -> int:
    """7^9 W for type C, eq. (18) of arXiv:2612.00371 scaled by 7^9."""
    a = sum(t[0] for t in trip)
    b = sum(t[1] for t in trip)
    pa = pd = p0 = 1
    for u, v, g in trip:
        pa *= L - u; pd *= L - v; p0 *= L - u - v + g
    e = 0
    for i, (u, v, g) in enumerate(trip):
        pr = (u - g) * (v - g)
        for h, (uu, vv, gg) in enumerate(trip):
            if h != i:
                pr *= L - uu - vv + gg
        e += pr
    c = L * (a + b - L + j) + (L - a - j) * (L - b - j)
    return L ** (L + 2) - L * a * pa - L * b * pd + c * p0 + L * e


def configs_t():
    """Type T: triangle pair multiplicities n12>=n13>=n23>=1, the centre's share of each of the
    six triangle colour classes, j outside private centre colours, and d_1..d_5 centre colours in
    the five disjoint lists (a multiset)."""
    for n12 in range(1, L + 1):
        for n13 in range(1, n12 + 1):
            for n23 in range(1, n13 + 1):
                if n12 + n13 > L or n12 + n23 > L or n13 + n23 > L:
                    continue
                sizes = [n12, n13, n23, L - n12 - n13, L - n12 - n23, L - n13 - n23]
                for split in itertools.product(*[range(n + 1) for n in sizes]):
                    t = sum(split)
                    if t > L:
                        continue
                    for j in range(L - t + 1):
                        rest = L - t - j
                        for d in itertools.combinations_with_replacement(range(rest + 1), L - 2):
                            if sum(d) == rest:
                                yield (n12, n13, n23), split, j, d


def core_t(ns, split, j):
    n12, n13, n23 = ns
    classes = [(n12, (0, 1)), (n13, (0, 2)), (n23, (1, 2)),
               (L - n12 - n13, (0,)), (L - n12 - n23, (1,)), (L - n13 - n23, (2,))]
    nxt = itertools.count()
    x: list[list[int]] = [[], [], []]
    a: list[int] = []
    for (n, sup), ina in zip(classes, split):
        for k in range(n):
            c = next(nxt)
            for i in sup:
                x[i].append(c)
            if k < ina:
                a.append(c)
    for _ in range(j):
        a.append(next(nxt))
    return x, a, nxt


def family_t(ns, split, j, d):
    x, a, nxt = core_t(ns, split, j)
    a = list(a)
    leaves = []
    for di in d:
        b = [next(nxt) for _ in range(L)]
        a += b[:di]
        leaves.append(b)
    return x + [a] + leaves


def sweep_t():
    cache: dict = {}
    best = None
    n = 0
    for ns, split, j, d in configs_t():
        key = (ns, split, j)
        if key not in cache:
            x, a, _ = core_t(ns, split, j)
            cache[key] = (weight(x), weight(x + [a]))
        w, v = cache[key]
        p = Fraction(1)
        for di in d:
            p *= Fraction(L - di, L)
        val = (w + (v - w) * p) * L ** L
        n += 1
        if best is None or val < best[0]:
            best = (val, (ns, split, j, d))
    return n, best


# ---------------------------------------------------------------- type S
def sweep_s():
    import numpy as np
    sup = [1 << x for x in range(5)]
    sup += [(1 << a) | (1 << b) for a, b in itertools.combinations(range(5), 2)]
    sup += [(1 << a) | (1 << b) | (1 << c) for a, b, c in itertools.combinations(range(5), 3)]
    covers = []
    for k in range(1, 6):
        for p in itertools.combinations(range(25), k):
            u = 0
            for s in p:
                u |= sup[s]
            if u != 31:
                continue
            if all(sup[s] & ~sum_or([sup[t] for t in p if t != s]) for s in p):
                covers.append(p)
    vecs = []
    z = [0] * 25
    deg = [0] * 5

    # triples first (indices 15..24) so the pair rule can see them, then pairs
    order = list(range(15, 25)) + list(range(5, 15))

    def rec2(k):
        if k == len(order):
            vecs.append([L - deg[x] for x in range(5)] + z[5:])
            return
        i = order[k]
        s = sup[i]
        mx = min(L - deg[x] for x in range(5) if s >> x & 1)
        if i >= 15 and any(z[t] > 0 and bin(sup[t] & s).count("1") == 1 for t in range(15, i)):
            mx = 0
        if i < 15 and any(z[t] > 0 and sup[t] == 31 & ~s for t in range(15, 25)):
            mx = 0
        for val in range(mx + 1):
            z[i] = val
            for x in range(5):
                if s >> x & 1:
                    deg[x] += val
            rec2(k + 1)
            for x in range(5):
                if s >> x & 1:
                    deg[x] -= val
        z[i] = 0

    rec2(0)
    zz = np.array(vecs, dtype=np.int64)
    tot = np.zeros(len(zz), dtype=np.int64)
    for p in covers:
        term = np.full(len(zz), L ** (L - len(p)), dtype=np.int64)
        for s in p:
            term *= zz[:, s]
        tot += term
    i = int(np.argmin(tot))
    return len(zz), int(tot[i]), zz[i].tolist(), len(covers)


def sum_or(xs):
    u = 0
    for x in xs:
        u |= x
    return u


# ---------------------------------------------------------------- certificates
def signature_certificate(lists, scale=10 ** 6):
    """Integer weights per class-count signature of the MHS of size > L, from the reduced LP."""
    import highspy
    import numpy as np
    cols = sorted({c for x in lists for c in x})
    pat = {c: tuple(i for i, x in enumerate(lists) if c in x) for c in cols}
    pats = sorted(set(pat.values()))
    pidx = {p: k for k, p in enumerate(pats)}
    size = [0] * len(pats)
    for c in cols:
        size[pidx[pat[c]]] += 1
    count: dict = {}
    for t in mhs(lists):
        v = [0] * len(pats)
        for c in t:
            v[pidx[pat[c]]] += 1
        count[tuple(v)] = count.get(tuple(v), 0) + 1
    for tau, m in count.items():  # each signature is one full orbit of the class permutations
        assert m == math.prod(math.comb(a, b) for a, b in zip(size, tau))
    hl = sum(m for tau, m in count.items() if sum(tau) == L)
    big = sorted(tau for tau in count if sum(tau) > L)
    sub: dict = {}  # 7-set signature -> {index of big signature: number of its MHS above one such 7-set}
    for ti, tau in enumerate(big):
        pos = [k for k in range(len(tau)) for _ in range(tau[k])]
        for drop in set(itertools.combinations(pos, sum(tau) - L)):
            sg = list(tau)
            for k in drop:
                sg[k] -= 1
            sg = tuple(sg)
            sub.setdefault(sg, {})[ti] = math.prod(math.comb(a - b, t - b) for a, b, t in zip(size, sg, tau))
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    nv = len(big)
    h.addVars(nv, np.zeros(nv), np.full(nv, highspy.kHighsInf))
    h.changeColsCost(nv, np.arange(nv, dtype=np.int32), -np.array([count[t] for t in big], dtype=float))
    starts, idx, val = [], [], []
    for sg in sorted(sub):
        starts.append(len(idx))
        for ti, n in sub[sg].items():
            idx.append(ti)
            val.append(float(n))
    nr = len(sub)
    h.addRows(nr, np.full(nr, -highspy.kHighsInf), np.ones(nr), len(idx),
              np.array(starts, dtype=np.int32), np.array(idx, dtype=np.int32), np.array(val))
    h.run()
    y = [max(0, int(math.floor(v * scale))) for v in h.getSolution().col_value]
    cap = max(sum(y[ti] * n for ti, n in row.items()) for row in sub.values())
    total = sum(y[ti] * count[big[ti]] for ti in range(nv))
    return {"patterns": [list(p) for p in pats], "class_sizes": size, "h7": hl,
            "capacity": cap, "total": total, "bound": hl + -(-total // cap),
            "weights": [[list(big[ti]), y[ti]] for ti in range(nv) if y[ti]]}


def completion(lists):
    """The forced 7-sets of F_0 and 7 * 5^5 further 7-sets, one in every MHS of size 8.

    An MHS of size 8 of F_0 is {a_i, d_i} (the two centre colours of block i) plus one
    non-centre colour x_h of every other block h. For fixed i these form the grid [5]^6; the
    lines in direction h = i + 1 (mod 7) partition it, and each line is the set of MHS
    containing {a_i, d_i} plus the x_h of the five blocks other than i and i + 1."""
    forced = sorted(sorted(t) for t in mhs(lists) if len(t) == L)
    extra = []
    for i in range(L):
        skip = (i + 1) % L
        others = [h for h in range(L) if h not in (i, skip)]
        for xs in itertools.product(range(2, L), repeat=len(others)):
            extra.append(sorted([L * i, L * i + 1] + [L * h + x for h, x in zip(others, xs)]))
    return forced + sorted(extra)


def completion_one_off(lists):
    """Completion of (0,1,0),(1,1,0)^6: A misses block 0 and has an outside colour x instead.

    Its MHS of size 8 are of two kinds. (I) {a_i, d_i} (i = 1..6) plus a non-centre colour of
    every other block: 6 * 6 * 5^5 sets; dropping the block-0 colour leaves 6 * 5^5 7-sets, each
    in 6 of them. (II) x plus a transversal of the seven blocks with no A-colour and at least
    one D-colour: 7 * 6^6 - 6 * 5^6 sets. Drop the block-0 colour when blocks 1..6 already hold a
    D-colour (6^6 - 5^6 7-sets, each in 7 MHS); otherwise the transversal is d_0 plus non-centre
    colours of blocks 1..6, and dropping the block-1 colour leaves 5^5 7-sets, each in 5 MHS."""
    a, d = set(lists[0]), set(lists[1])
    blocks = [set(x) for x in lists[2:]]
    (x,) = a - set().union(*blocks)
    cen_a = {i: min(a & b) for i, b in enumerate(blocks) if a & b}
    cen_d = {i: min(d & b) for i, b in enumerate(blocks)}
    assert sorted(cen_a) == list(range(1, L))
    other = [sorted(b - a - d) for b in blocks]
    forced = sorted(sorted(t) for t in mhs(lists) if len(t) == L)
    extra = []
    for i in range(1, L):
        rest = [h for h in range(1, L) if h != i]
        for xs in itertools.product(*(other[h] for h in rest)):
            extra.append(sorted([cen_a[i], cen_d[i], *xs]))
    for xs in itertools.product(*([cen_d[h]] + other[h] for h in range(1, L))):
        if any(c in d for c in xs):
            extra.append(sorted([x, *xs]))
    for xs in itertools.product(*(other[h] for h in range(2, L))):
        extra.append(sorted([x, cen_d[0], *xs]))
    return forced + sorted(extra)


def completion_isolated(lists):
    """Completion of (0,0,0),(1,1,0)^6: one block B is isolated, so every MHS is T + {b} with b
    in B and T an MHS of the other eight lists. Take T + {b} when |T| = 6, T itself when
    |T| = 7, and when |T| = 8 (a non-centre transversal of the six other blocks plus the two
    outside colours) drop the colour of one fixed block, covering a line of 5 such T at once."""
    iso = [i for i, x in enumerate(lists)
           if all(not set(x) & set(y) for k, y in enumerate(lists) if k != i)]
    core = [x for i, x in enumerate(lists) if i != iso[0]]
    block = lists[iso[0]]
    rest = [x for x in core if sum(bool(set(x) & set(y)) for y in core) == 3]  # blocks meet A, D, self
    hs = mhs(core)
    out = [sorted(t | {b}) for t in hs if len(t) == L - 1 for b in block]
    out += [sorted(t) for t in hs if len(t) == L]
    out += sorted({tuple(sorted(t - set(rest[0]))) for t in hs if len(t) == L + 1})
    assert all(len(t) in (L - 1, L, L + 1) for t in hs)
    return sorted(list(x) for x in out)


def extremal() -> int:
    """Write extremal.json.gz: a 363671-list completion for each certified type C family whose
    certified bound is exactly 363671, other than F_0 (in assignment.json.gz)."""
    with gzip.open(HERE / "certificates.json.gz", "rt") as f:
        certs = json.load(f)["families"]
    out = []
    for c in certs:
        if c["bound"] != TARGET or all(list(x) == [1, 1, 0] for x in c["trip"]):
            continue
        fam = c["lists"]
        isolated = any(list(x) == [0, 0, 0] for x in c["trip"])
        large = completion_isolated(fam) if isolated else completion_one_off(fam)
        print(f"  {c['trip']} j={c['j']}: h7 = {c['h7']}, completion with {len(large)} lists")
        assert len(large) == TARGET and len({tuple(x) for x in large}) == TARGET
        out.append({"trip": c["trip"], "j": c["j"], "small_side": fam, "large_side": large})
    with gzip.open(HERE / "extremal.json.gz", "wt") as f:
        json.dump({"target": TARGET, "families": out}, f, separators=(",", ":"))
    return 0


def main() -> int:
    cfgs = list(configs_c())
    surv = [(t, j, w) for t, j in cfgs if (w := weight_c(t, j)) < TARGET * L * L]
    print(f"type C: {len(cfgs)} configurations, {len(surv)} with 7^7 W < {TARGET}")
    certs = []
    for trip, j, w in surv:
        fam = family_c(trip, j)
        cert = signature_certificate(fam)
        print(f"  {trip} j={j}: 7^7 W = {Fraction(w, L * L)}, certified cov >= {cert['bound']}")
        assert cert["bound"] >= TARGET
        certs.append({"trip": [list(x) for x in trip], "j": j, "lists": fam, **cert})
    nt, (bt, at) = sweep_t()
    print(f"type T: {nt} configurations, min 7^7 W = {bt} ({float(bt):.2f}) at {at}")
    ns, bs, args, ncov = sweep_s()
    print(f"type S: {ns} support vectors ({ncov} minimal covers), min 7^7 W = {bs} at {args}")
    small = canonical()
    large = completion(small)
    print(f"canonical completion: {len(large)} lists")
    with gzip.open(HERE / "certificates.json.gz", "wt") as f:
        json.dump({"target": TARGET, "families": certs}, f, separators=(",", ":"))
    with gzip.open(HERE / "assignment.json.gz", "wt") as f:
        json.dump({"check": "upper", "list_size": L, "n": len(large), "small_side": small,
                   "large_side": large}, f, separators=(",", ":"))
    (HERE / "result.json").write_text(json.dumps({
        "description": "t_2(7) = 363671. assignment.json.gz holds a 7-list assignment on K_{9,363671} with "
                       "no proper colouring (small side: the 9 lists of the canonical family F_0, repeated "
                       "here; large side: 363671 lists). The rest summarises the lower-bound sweeps for "
                       "t_2(7) >= 363671 over the three types of arXiv:2612.00371 Thm 7.6.",
        "list_size": L, "n": len(large), "small_side": small,
        "type_c": {"configurations": len(cfgs), "survivors": len(surv),
                   "survivor_bounds": [c["bound"] for c in certs]},
        "type_t": {"configurations": nt, "min_scaled_weight": [bt.numerator, bt.denominator]},
        "type_s": {"vectors": ns, "min_scaled_weight": bs},
    }, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(extremal() if sys.argv[1:] == ["extremal"] else main())
