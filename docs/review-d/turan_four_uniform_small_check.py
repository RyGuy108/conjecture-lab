"""Independent review checker (account D) for turan_four_uniform_small.

Method: mark, for every block, all of its k-supersets (bitmasks) and count the marked sets;
T(n,k,4) <= b holds iff the count is C(n,k). Cross-checked through the complementary covering
design C(n, n-4, n-k). Also checks the bound arithmetic, the minimality of each family, the
matched-table families regenerated with the search tools (optional arguments), and the
structural statements the paper draft makes about the k = 7 families. Integers only.

    python3 docs/review-d/turan_four_uniform_small_check.py [--paper] [n:k:blocks.txt ...]
"""
import json, sys
from itertools import combinations, product
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parents[2] / "problems" / "turan_four_uniform_small"

def ceil(a, b): return -(-a // b)

def mask(s): return sum(1 << (x - 1) for x in s)

def covered(n, k, blocks):
    """Number of blocks inside each covered k-set, by going up from the blocks."""
    cnt = {}
    for B in blocks:
        b = mask(B)
        rest = [1 << i for i in range(n) if not b >> i & 1]
        for ext in combinations(rest, k - 4):
            s = b | sum(ext)
            cnt[s] = cnt.get(s, 0) + 1
    return cnt

def check(n, k, blocks):
    assert all(len(set(B)) == 4 and all(type(x) is int and 1 <= x <= n for x in B) for B in blocks)
    assert len({mask(B) for B in blocks}) == len(blocks), "repeated block"
    cnt = covered(n, k, blocks)
    return comb(n, k) - len(cnt), cnt

def covering_dual(n, k, blocks):
    """Complements (size n-4) cover every (n-k)-subset."""
    V = range(1, n + 1)
    hit = set()
    for B in blocks:
        hit.update(combinations([x for x in V if x not in B], n - k))
    return comb(n, n - k) - len(hit)

def main():
    args = sys.argv[1:]
    paper = "--paper" in args
    args = [a for a in args if a != "--paper"]
    data = json.loads((HERE / "result.json").read_text())["upper_bounds"]
    fam = {}
    expected = {(16,7):107,(17,7):140,(18,7):180,(19,7):228,(20,7):285,
                (17,6):298,(18,6):388,(19,6):493,(20,6):634}
    assert {(e["n"], e["k"]): len(e["blocks"]) for e in data} == expected
    for e in data:
        n, k, bl = e["n"], e["k"], e["blocks"]
        fam[n, k] = [tuple(sorted(b)) for b in bl]
        unc, cnt = check(n, k, fam[n, k])
        dual = covering_dual(n, k, fam[n, k])
        # every block is needed: it is the only block in some k-set
        single = [s for s, c in cnt.items() if c == 1]
        needed = sum(1 for B in fam[n, k] if any(s & mask(B) == mask(B) for s in single))
        print(f"T({n},{k},4) <= {len(bl)}: uncovered {unc}, covering-dual uncovered {dual}, "
              f"essential blocks {needed}/{len(bl)}")
        assert unc == 0 and dual == 0
    # arithmetic
    def chain(n0, v, up):
        out = []
        for n in range(n0 + 1, up + 1):
            v = ceil(n * v, n - 4); out.append(v)
        return out
    assert chain(12, 26, 16)[0] == 38 and [ceil(13*26,9), ceil(14*38,10), ceil(15*54,11), ceil(16*74,12)] == [38,54,74,99]
    assert chain(16, 99, 20) == [130,168,213,267]
    assert chain(14, 56, 20) == [77,103,135,174,221,277]
    assert chain(16, 190, 20) == [249,321,407,509]
    assert [(n-4)*b//n for n,b in ((17,139),(18,179),(19,227),(20,284))] == [106,139,179,227]
    assert [(n-4)*b//n for n,b in ((17,140),(18,180),(19,228),(20,285))] == [107,140,180,228]
    assert 11*220//15 == 161 and 10*161//14 == 115
    print("arithmetic (KNS chains, vertex deletion): OK")
    for spec in args:
        n, k, path = spec.split(":", 2)
        bl = [tuple(map(int, l.split())) for l in Path(path).read_text().splitlines() if l.strip()]
        unc, _ = check(int(n), int(k), bl)
        print(f"regenerated T({n},{k},4): {len(bl)} blocks, uncovered {unc} ({path})")
    if paper:
        paper_checks(fam)

# ---------------- statements of the paper draft ----------------

def degrees(n, bl, r):
    d = {c: 0 for c in combinations(range(1, n + 1), r)}
    for B in bl:
        for c in combinations(B, r):
            d[c] += 1
    return d

def hist(vals):
    h = {}
    for v in vals: h[v] = h.get(v, 0) + 1
    return dict(sorted(h.items()))

def isos(n, A, B, limit=None):
    """All bijections 1..n mapping block family A onto B (backtracking), up to limit."""
    if len(A) != len(B): return []
    def inv(F):
        d2 = degrees(n, F, 2)
        return {v: (sum(v in b for b in F), tuple(sorted(c for p, c in d2.items() if v in p)))
                for v in range(1, n + 1)}, d2
    ia, pa = inv(A); ib, pb = inv(B)
    if sorted(ia.values()) != sorted(ib.values()): return []
    Bm = {mask(b) for b in B}
    triA = {frozenset(t): (set(b) - set(t)).pop() for b in A for t in combinations(b, 3)}
    triB = {frozenset(t): (set(b) - set(t)).pop() for b in B for t in combinations(b, 3)}
    out = []
    def assign(m, used, v, w):
        stack = [(v, w)]
        while stack:
            v, w = stack.pop()
            if v in m:
                if m[v] != w: return False
                continue
            if w in used or ia[v] != ib[w]: return False
            for u, x in m.items():
                if pa[tuple(sorted((u, v)))] != pb[tuple(sorted((x, w)))]: return False
            m[v] = w; used.add(w)
            for u, z in combinations([u for u in m if u != v], 2):
                t = frozenset((u, z, v))
                if t in triA:
                    it = frozenset((m[u], m[z], w))
                    if it not in triB: return False
                    q = triA[t]
                    if q in m:
                        if m[q] != triB[it]: return False
                    else: stack.append((q, triB[it]))
        for b in A:
            if all(x in m for x in b) and mask([m[x] for x in b]) not in Bm: return False
        return True
    def rec(m, used):
        if limit and len(out) >= limit: return
        if len(m) == n:
            out.append(dict(m)); return
        free = [v for v in range(1, n + 1) if v not in m]
        # prefer a point lying in a block with many mapped points
        v = max(free, key=lambda v: sum(sum(x in m for x in b) ** 2 for b in A if v in b))
        for w in range(1, n + 1):
            m2, u2 = dict(m), set(used)
            if w not in u2 and assign(m2, u2, v, w):
                rec(m2, u2)
    rec({}, set())
    return out

def delete(n, bl, Z):
    rest = [v for v in range(1, n + 1) if v not in Z]
    r = {v: i + 1 for i, v in enumerate(rest)}
    return [tuple(sorted(r[x] for x in b)) for b in bl if not set(b) & set(Z)]

def paper_checks(fam):
    F = fam[16, 7]
    print("-- n=16: vertex degrees", hist(degrees(16, F, 1).values()),
          "pair codegrees", hist(degrees(16, F, 2).values()),
          "triple", hist(degrees(16, F, 3).values()))
    _, cnt = check(16, 7, F)
    print("   7-sets by number of blocks", hist(cnt.values()))
    six = comb(16, 6) - len(covered(16, 6, F))
    five = comb(16, 7) - len(cnt)
    print("   block-free 6-sets", six, "; max pairwise block intersection",
          max(len(set(a) & set(b)) for a, b in combinations(F, 2)))
    print("   automorphisms", len(isos(16, F, F, limit=10)))
    z24 = any(tuple(sorted(((x - 1) ^ t) + 1 for x in b)) not in set(F) for t in range(1, 16) for b in F)
    print("   not invariant under Z_2^4 translations (given labelling):", z24)
    for n in (17, 18, 19, 20):
        G = fam[n, 7]
        print(f"-- n={n}: degrees", hist(degrees(n, G, 1).values()), "codegrees",
              hist(degrees(n, G, 2).values()), "max triple", max(degrees(n, G, 3).values()),
              "density*10^4", len(G) * 10000 // comb(n, 4))
    S = fam[20, 7]
    assert set(degrees(20, S, 3).values()) == {1}
    print("n=20 is an SQS(20)")
    print("228 = stored SQS minus point 20:", sorted(delete(20, S, {20})) == sorted(fam[19, 7]))
    print("180 = stored SQS minus 19,20:", sorted(delete(20, S, {19, 20})) == sorted(fam[18, 7]))
    link = [tuple(x for x in b if x != 20) for b in S if 20 in b]
    print("blocks through 20:", len(link), "STS(19):",
          sorted(p for t in link for p in combinations(t, 2)) == list(combinations(range(1, 20), 2)))
    aut = isos(20, S, S)
    print("automorphisms of SQS(20):", len(aut), "transitive:", len({a[1] for a in aut}) == 20)
    # invariant pair partitions and the quotient
    parts = set()
    for y in range(2, 21):
        orb = {frozenset((a[1], a[y])) for a in aut}
        if len(orb) == 10 and len(set().union(*orb)) == 20:
            parts.add(frozenset(orb))
    text = """0124 0139 0156 0178 0237 0259 0268 0346 0358 0457 0489 0679 1238 1257 1269
    1345 1367 1468 1479 1589 2349 2356 2458 2467 2789 3478 3579 3689 4569 5678"""
    Q = [tuple(sorted(int(c) + 1 for c in w)) for w in text.split()]
    assert len(Q) == 30 and set(degrees(10, Q, 3).values()) == {1}
    print("printed SQS(10) is an SQS(10); invariant pair partitions:", len(parts))
    pt = lambda x, i: 2 * (x - 1) + i + 1
    def D(eps):
        bl = [tuple(sorted((pt(x,0), pt(x,1), pt(y,0), pt(y,1)))) for x, y in combinations(range(1,11), 2)]
        for q, e in zip(Q, eps):
            bl += [tuple(sorted(pt(x, f) for x, f in zip(q, fs))) for fs in product((0,1), repeat=4) if sum(fs) % 2 == e]
        return bl
    triangles = []
    for B in Q:
        t = [i for i, q in enumerate(Q) if not set(q) & set(B)]
        assert len(t) == 3
        triangles.append(tuple(t))
    D0 = D([0] * 30)
    assert len(D0) == 285 and set(degrees(20, D0, 3).values()) == {1} and check(20, 7, D0)[0] == 0
    print("D(0): SQS(20), no block-free 7-set; automorphisms", len(isos(20, D0, D0)),
          "; isomorphic to stored:", bool(isos(20, D0, S, limit=1)))
    # find epsilon for the stored family with the printed quotient
    found = set()
    for part in parts:
        fibres = [sorted(p) for p in part]
        lab = {v: i + 1 for i, f in enumerate(fibres) for v in f}
        quo = sorted({tuple(sorted(lab[v] for v in b)) for b in S if len({lab[v] for v in b}) == 4})
        for phi in isos(10, quo, Q):
            f2 = {phi[i + 1]: f for i, f in enumerate(fibres)}
            back = {f2[x][i]: (x, i) for x in f2 for i in (0, 1)}
            eps = []
            for q in Q:
                par = {sum(back[v][1] for v in b) % 2 for b in S if sorted(back[v][0] for v in b) == list(q)}
                assert len(par) == 1
                eps.append(par.pop())
            if tuple(eps) in found:
                continue
            # relabelling inside fibres changes epsilon by the coboundary of the flip vector
            for flips in product((0, 1), repeat=10):
                found.add(tuple((e + sum(flips[x - 1] for x in q)) % 2 for e, q in zip(eps, Q)))
    ok = [e for e in found if all((e[a] + e[b] + e[c]) % 2 == 0 for a, b, c in triangles)]
    print("epsilons realising the stored family:", len(found), "weights", hist(sum(e) for e in found),
          "all satisfy triangle condition:", len(ok) == len(found))
    # necessity: for each 7-set Y, rank 4 and the only dependency is a triangle
    good = 0
    for Y in combinations(range(1, 11), 7):
        ins = [i for i, q in enumerate(Q) if set(q) <= set(Y)]
        deps = [c for r in range(1, len(ins) + 1) for c in combinations(ins, r)
                if not any(sum(x in Q[i] for i in c) % 2 for x in Y)]
        good += len(ins) == 5 and len(deps) == 1 and deps[0] in triangles
    print("7-subsets Y with 5 blocks and single triangle dependency:", good, "of 120")
    # deletion lemma on both SQS(20)
    for name, X in (("stored", S), ("D(0)", D0)):
        bm = [mask(b) for b in X]; Bs = set(bm)
        for s, want in ((1,228), (2,180), (3,140)):
            assert {sum(1 for b in bm if not b & mask(Z)) for Z in combinations(range(1,21), s)} == {want}
        for Z in combinations(range(1,21), 4):
            assert sum(1 for b in bm if not b & mask(Z)) == 107 + (mask(Z) in Bs)
        assert {sum(1 for b in bm if not b & mask(Z)) for Z in combinations(range(1,21),5)
                if not any(mask(c) in Bs for c in combinations(Z,4))} == {80}
        assert min(sum(1 for b in bm if not b & mask(Z)) for Z in combinations(range(1,21),6)) >= 58
        print("deletion counts confirmed for", name)
    # non-isomorphism of the stored 140 and 107 families to deletions
    for name, X, A in (("stored", S, aut), ("D(0)", D0, isos(20, D0, D0))):
        for s, m, target in ((3, 17, fam[17, 7]), (4, 16, F)):
            seen, orbits, iso = set(), 0, 0
            for Z in combinations(range(1, 21), s):
                if Z in seen or Z in {tuple(b) for b in X}: continue
                seen.update(tuple(sorted(a[z] for z in Z)) for a in A)
                orbits += 1
                iso += bool(isos(m, delete(20, X, set(Z)), target, limit=1))
            print(f"{name}: delete {s} points, {orbits} orbits, isomorphic to stored {len(target)}: {iso}")

if __name__ == "__main__":
    main()
