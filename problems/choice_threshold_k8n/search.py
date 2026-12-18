"""Search and certificates for t_2(6), the least n with K_{8,n} not 6-choosable.

Run from the repo root (needs HiGHS for the linear and integer programs):
    uv run --with highspy python problems/choice_threshold_k8n/search.py

Covering formulation (arXiv:2612.00371, Lemma 2.1): an assignment of 6-lists F = (L_1..L_8) to
the small side of K_{8,n} has no proper colouring together with large-side lists C_1..C_n iff
every minimal hitting set (MHS) of F contains some C_j. So t_2(6) = min over admissible F
(every MHS has size >= 6) of cov(F), the least number of 6-sets meeting that condition, and
cov(F) >= 6^6 W(F) with W(F) = sum over MHS T of 6^-|T| (Theorem 2.2 there).

By Theorems 7.3 and 7.6 of arXiv:2612.00371 (stated for every l >= 3), a family attaining
t_2(6) has exactly one non-trivial intersection component, of type C (two lists A, D over
pairwise disjoint lists), T (a centre over a triangle and disjoint lists) or S (at most 5
lists, the rest isolated, and then cov = 6^6 W(component)). This script:

  * type C: enumerates all 13,957 incidence configurations (u_i, v_i, g_i) for the six other
    lists plus the common outside multiplicity j, with a <= b, evaluates 6^8 W by the closed
    form (18) of the paper, and keeps those with 6^6 W < 21038 (6 survive);
  * for each survivor solves the covering LP and turns its dual into integer weights y_T on
    the MHS of size > 6, so that cov >= h_6 + ceil(sum y / max load) (the paper's certificate
    inequality, Sec. 5.1);
  * type T: enumerates all 13,510 configurations and evaluates 6^6 W by identity (25);
  * type S: enumerates all 1,122,945 five-list support vectors and evaluates 6^6 W;
  * builds the canonical family F_0 and an optimal completion with 21038 lists (ILP).

With the argument `extremal` it writes extremal.json.gz instead: 21038-list completions for
the two other certified families whose bound is exactly 21038 (one from the LP optimum, which
is 0/1 there; one from a direct construction around its isolated block). Together with F_0
these are all the extremal families up to isomorphism.

Writes result.json (the K_{8,21038} assignment and the sweep summaries) and
certificates.json.gz (the six type-C families and their integer weights).
"""

from __future__ import annotations

import gzip
import itertools
import json
import math
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
L = 6
TARGET = 21038  # U_2(6) = N(6,2) + 6 * 4^4 = 19502 + 1536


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
    """F_0: six disjoint blocks B_i = {6i..6i+5} and two disjoint transversal centres."""
    blocks = [[6 * i + k for k in range(L)] for i in range(L)]
    return blocks + [[6 * i + c for i in range(L)] for c in range(2)]


def family_c(trip: tuple[tuple[int, int, int], ...], j: int) -> list[list[int]]:
    """Type C: lists A, D and six disjoint lists B_i with |A∩B_i|=u, |D∩B_i|=v, |A∩D∩B_i|=g."""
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
    """All (trip, j): multisets of 6 triples with sum u <= sum v <= 6, then j."""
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
    """6^8 W for type C, eq. (18) of arXiv:2612.00371 scaled by 6^8."""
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
    return L ** 8 - L * a * pa - L * b * pd + c * p0 + L * e


def configs_t():
    """Type T: triangle pair multiplicities n12>=n13>=n23>=1, the centre's share of each of the
    six triangle colour classes, j outside private centre colours, and d_1..d_4 centre colours in
    the four disjoint lists (a multiset)."""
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
                        for d in itertools.combinations_with_replacement(range(rest + 1), 4):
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


# ---------------------------------------------------------------- LP / ILP
def _covering_model(lists):
    hs = mhs(lists)
    h6 = sum(1 for t in hs if len(t) == L)
    big = sorted((tuple(sorted(t)) for t in hs if len(t) > L))
    col: dict = {}
    rows = []
    for t in big:
        rows.append([col.setdefault(c, len(col)) for c in itertools.combinations(t, L)])
    return h6, big, col, rows


def _highs(rows, ncol, integer, upper):
    import highspy
    import numpy as np
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    if not integer:
        h.setOptionValue("solver", "ipm")
    h.addVars(ncol, np.zeros(ncol), np.full(ncol, upper))
    h.changeColsCost(ncol, np.arange(ncol, dtype=np.int32), np.ones(ncol))
    starts, idx = [], []
    for r in rows:
        starts.append(len(idx)); idx += r
    nr = len(rows)
    h.addRows(nr, np.ones(nr), np.full(nr, highspy.kHighsInf), len(idx),
              np.array(starts, dtype=np.int32), np.array(idx, dtype=np.int32), np.ones(len(idx)))
    if integer:
        h.changeColsIntegrality(ncol, np.arange(ncol, dtype=np.int32),
                                np.array([highspy.HighsVarType.kInteger] * ncol))
    h.run()
    return h


def certificate(lists, scale=10 ** 6):
    import highspy
    h6, big, col, rows = _covering_model(lists)
    h = _highs(rows, len(col), False, highspy.kHighsInf)
    y = [max(0, int(math.floor(v * scale))) for v in h.getSolution().row_dual]
    load: dict = {}
    for t, w in zip(big, y):
        if w:
            for c in itertools.combinations(t, L):
                load[c] = load.get(c, 0) + w
    lam = max(load.values())
    total = sum(y)
    return {"h6": h6, "capacity": lam, "total": total, "bound": h6 + -(-total // lam),
            "weights": [list(t) + [w] for t, w in zip(big, y) if w]}


def completion(lists):
    h6, big, col, rows = _covering_model(lists)
    h = _highs(rows, len(col), True, 1.0)
    x = h.getSolution().col_value
    keys = list(col)
    chosen = [list(keys[i]) for i in range(len(keys)) if x[i] > 0.5]
    forced = sorted(sorted(t) for t in mhs(lists) if len(t) == L)
    return forced + sorted(chosen)


def completion_lp(lists):
    """An optimal completion read off the covering LP, when its optimum is already 0/1."""
    import highspy
    h6, big, col, rows = _covering_model(lists)
    h = _highs(rows, len(col), False, highspy.kHighsInf)
    x = h.getSolution().col_value
    if any(1e-6 < v < 1 - 1e-6 for v in x):
        return None
    keys = list(col)
    chosen = {keys[i] for i in range(len(keys)) if x[i] > 0.5}
    if not all(any(c in chosen for c in r_cols) for r_cols in
               ([keys[i] for i in r] for r in rows)):
        return None
    forced = sorted(sorted(t) for t in mhs(lists) if len(t) == L)
    return forced + sorted(sorted(c) for c in chosen)


def completion_isolated(lists):
    """Completion of a type C family with one isolated block B: every MHS is T + {b}, b in B,
    with T an MHS of the other seven lists. Take T itself when |T| = 6, and when |T| = 7
    (a transversal avoiding both centres plus the two outside colours) drop the colour of
    one fixed block, which covers a line of 4 such T at once."""
    iso = [i for i, x in enumerate(lists)
           if all(not set(x) & set(y) for k, y in enumerate(lists) if k != i)]
    core = [x for i, x in enumerate(lists) if i != iso[0]]
    block = lists[iso[0]]
    rest = [x for x in core if sum(bool(set(x) & set(y)) for y in core) == 3]  # blocks meet A, D, self
    hs = mhs(core)
    out = [sorted(t | {b}) for t in hs if len(t) == L - 1 for b in block]
    out += [sorted(t) for t in hs if len(t) == L]
    out += sorted({tuple(sorted(t - set(rest[0]))) for t in hs if len(t) == L + 1})
    return sorted(list(x) for x in out)


def extremal() -> int:
    """Write extremal.json.gz: an optimal completion with 21038 lists for every certified
    type C family whose certified bound is exactly 21038, other than F_0 (in result.json)."""
    with gzip.open(HERE / "certificates.json.gz", "rt") as f:
        certs = json.load(f)["families"]
    out = []
    for c in certs:
        if c["bound"] != TARGET or all(list(x) == [1, 1, 0] for x in c["trip"]):  # F_0 is in result.json
            continue
        fam = c["lists"]
        large = completion_lp(fam) or completion_isolated(fam)
        print(f"  {c['trip']} j={c['j']}: h6 = {c['h6']}, completion with {len(large)} lists")
        assert len(large) == TARGET
        out.append({"trip": c["trip"], "j": c["j"], "small_side": fam, "large_side": large})
    with gzip.open(HERE / "extremal.json.gz", "wt") as f:
        json.dump({"target": TARGET, "families": out}, f, separators=(",", ":"))
    return 0


def main() -> int:
    cfgs = list(configs_c())
    surv = [(t, j, w) for t, j in cfgs if (w := weight_c(t, j)) < TARGET * L * L]
    print(f"type C: {len(cfgs)} configurations, {len(surv)} with 6^6 W < {TARGET}")
    certs = []
    for trip, j, w in surv:
        fam = family_c(trip, j)
        cert = certificate(fam)
        print(f"  {trip} j={j}: 6^6 W = {Fraction(w, 36)}, certified cov >= {cert['bound']}")
        assert cert["bound"] >= TARGET
        certs.append({"trip": [list(x) for x in trip], "j": j, "lists": fam, **cert})
    nt, (bt, at) = sweep_t()
    print(f"type T: {nt} configurations, min 6^6 W = {bt} ({float(bt):.2f}) at {at}")
    ns, bs, args, ncov = sweep_s()
    print(f"type S: {ns} support vectors ({ncov} minimal covers), min 6^6 W = {bs} at {args}")
    small = canonical()
    large = completion(small)
    print(f"canonical completion: {len(large)} lists")
    with gzip.open(HERE / "certificates.json.gz", "wt") as f:
        json.dump({"target": TARGET, "families": certs}, f, separators=(",", ":"))
    (HERE / "result.json").write_text(json.dumps({
        "description": "6-list assignment on K_{8,21038} with no proper colouring (small_side: the 8 "
                       "lists of the canonical family F_0; large_side: 21038 lists), and the lower-bound "
                       "sweeps for t_2(6) >= 21038 over the three types of arXiv:2612.00371 Thm 7.6.",
        "list_size": L, "n": len(large), "small_side": small, "large_side": large,
        "type_c": {"configurations": len(cfgs), "survivors": len(surv),
                   "survivor_bounds": [c["bound"] for c in certs]},
        "type_t": {"configurations": nt, "min_scaled_weight": [bt.numerator, bt.denominator]},
        "type_s": {"vectors": ns, "min_scaled_weight": bs},
    }, separators=(",", ":")) + "\n")
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(extremal() if sys.argv[1:] == ["extremal"] else main())
