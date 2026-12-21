"""Gallai-partition dynamic programme for the same numbers (a cross-check, not a proof).

Run from the repo root:
    python3 problems/chromatic_gallai_ramsey_cliques/dp.py FAMILY P1 P2 ...
    python3 problems/chromatic_gallai_ramsey_cliques/dp.py table FAMILY > out.json

Every Gallai colouring of K_n with n >= 2 has a Gallai partition whose base graph is
2-coloured (Gyarfas-Simonyi 2004, Theorem A, from Gallai 1967); choosing one with the fewest
parts, the base has 2 parts, or 4 or 5 parts with every part joined to others in both base
colours (Lemma 3.1 of Magnant-Salehi Nowbandegani; the base has no monochromatic triangle when
the colouring has none, so it has at most 5 parts). With no monochromatic triangle, a part
joined to another in colour a has no edge of colour a; so with 4 or 5 parts every part uses
only the colours outside the two base colours.

The programme keeps, for each n, the componentwise-minimal "profiles" of Gallai colourings of
K_n with no monochromatic triangle and no forbidden clique, where a profile lists the largest
S-coloured clique for every nonempty colour set S. The profile of a blow-up depends only on
the base and the parts' profiles (largest clique = max over cliques Q of the base graph in the
colours S of the sum of the parts' values), and is monotone in them, so minimal profiles are
enough. The number is the least n with no admissible profile.

This rests on the structure theorem and on this code; it is evidence used to cross-check the
SAT results and to choose which cells to refute with LRAT proofs.
"""

from __future__ import annotations

import itertools
import json
import sys

FAMILIES = {
    "gr3_12": (3, [(0, 1), (0, 2), (1, 2)]),
    "gr4_12": (4, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]),
    "gr4_13": (4, [(1, 2, 3), (0, 2, 3), (0, 1, 3), (0, 1, 2)]),
}


def bases(t):
    """2-coloured K_r (r = 2, 4, 5) without monochromatic triangle, colours (a, b), a < b."""
    out = []
    for a, b in itertools.combinations(range(t), 2):
        out.append((2, {(0, 1): a}, (a, b)))
        out.append((2, {(0, 1): b}, (a, b)))
        for r in (4, 5):
            es = list(itertools.combinations(range(r), 2))
            seen = set()
            for cols in itertools.product((a, b), repeat=len(es)):
                col = dict(zip(es, cols))
                if any(col[(x, y)] == col[(x, z)] == col[(y, z)]
                       for x, y, z in itertools.combinations(range(r), 3)):
                    continue
                if any(len({col[e] for e in es if v in e}) < 2 for v in range(r)):
                    continue   # a part joined to all others in one colour: not minimal
                canon = min(tuple(col[tuple(sorted((p[x], p[y])))] for x, y in es)
                            for p in itertools.permutations(range(r)))
                if canon in seen:
                    continue
                seen.add(canon)
                out.append((r, col, (a, b)))
    return out


def solve(family, params, nmax=30, log=None, witness=False):
    t, sets = FAMILIES[family]
    subsets = list(range(1, 1 << t))
    limit = {}
    for s, p in zip(sets, params):
        m = sum(1 << c for c in s)
        limit[m] = min(limit.get(m, 99), p)

    def ok(prof):
        return all(prof[m - 1] < lim for m, lim in limit.items())

    def minimal(profs):
        profs = sorted(set(profs), key=sum)
        keep = []
        for p in profs:
            if not any(all(x <= y for x, y in zip(q, p)) for q in keep):
                keep.append(p)
        return keep

    base_list = bases(t)
    # for each base and each S, the maximal cliques of the base graph in the colours S
    cliques = []
    for r, col, ab in base_list:
        per = []
        for m in subsets:
            cl = []
            for k in range(r, 0, -1):
                for q in itertools.combinations(range(r), k):
                    if all((m >> col[e]) & 1 for e in itertools.combinations(q, 2)):
                        if not any(set(q) <= set(c) for c in cl):
                            cl.append(q)
            per.append(cl)
        cliques.append(per)

    single = tuple(1 for _ in subsets)
    P = {1: [single] if ok(single) else []}
    how = {(1, single): None}

    def blow(bi, parts):
        r, col, ab = base_list[bi]
        for (x, y), c in col.items():
            if parts[x][(1 << c) - 1] > 1 or parts[y][(1 << c) - 1] > 1:
                return None
        prof = tuple(max(sum(parts[v][m - 1] for v in q) for q in cliques[bi][m - 1])
                     for m in subsets)
        return prof if ok(prof) else None

    n = 1
    while P[n]:
        n += 1
        if n > nmax:
            raise RuntimeError("nmax reached")
        new = []
        for bi, (r, col, ab) in enumerate(base_list):
            if r == 2:
                for n1 in range(1, n // 2 + 1):
                    for p1 in P[n1]:
                        for p2 in P[n - n1]:
                            for parts, sz in (((p1, p2), (n1, n - n1)), ((p2, p1), (n - n1, n1))):
                                pr = blow(bi, parts)
                                if pr:
                                    new.append(pr)
                                    how.setdefault((n, pr), (bi, tuple(zip(sz, parts))))
            else:
                a, b = ab
                bad = (1 << a) | (1 << b)
                # parts avoid both base colours: profile has value 1 on every set made of
                # base colours only (a part with an a- or b-edge is excluded by blow()).
                for sizes in itertools.product(range(1, n), repeat=r):
                    if sum(sizes) != n:
                        continue
                    pools = [[p for p in P[s] if all(p[m - 1] == 1 for m in subsets
                                                     if m & ~bad == 0)] for s in sizes]
                    for parts in itertools.product(*pools):
                        pr = blow(bi, parts)
                        if pr:
                            new.append(pr)
                            how.setdefault((n, pr), (bi, tuple(zip(sizes, parts))))
        P[n] = minimal(new)
        if log:
            log(f"{family} {params} n={n}: {len(P[n])} minimal profiles")
    if not witness:
        return n
    if n - 1 < 2:
        return n, ""

    def build(size, prof):
        """Edge colours of one colouring with this profile: dict over vertex pairs."""
        if size == 1:
            return 1, {}
        bi, parts = how[(size, prof)]
        r, col, ab = base_list[bi]
        built = [build(*pp) for pp in parts]
        offs = [sum(b[0] for b in built[:i]) for i in range(r)]
        out = {}
        for i, (m, inner) in enumerate(built):
            for (x, y), c in inner.items():
                out[(offs[i] + x, offs[i] + y)] = c
        for (i, j), c in col.items():
            for x in range(built[i][0]):
                for y in range(built[j][0]):
                    u, v = sorted((offs[i] + x, offs[j] + y))
                    out[(u, v)] = c
        return sum(b[0] for b in built), out

    m, col = build(n - 1, P[n - 1][0])
    assert m == n - 1
    return n, "".join(str(col[e]) for e in itertools.combinations(range(m), 2))


def table(family):
    t, sets = FAMILIES[family]
    top = 6 if len(sets[0]) == 2 else 11
    out = []
    seen = {}
    for params in itertools.product(range(2, top + 1), repeat=len(sets)):
        canon = canonical(family, list(params))
        if canon in seen:
            continue
        seen[canon] = solve(family, list(canon))
        out.append({"params": list(canon), "value": seen[canon]})
    return out


def canonical(family, params):
    t, sets = FAMILIES[family]
    cell = {frozenset(s): p for s, p in zip(sets, params)}
    best = None
    for perm in itertools.permutations(range(t)):
        img = tuple(cell[frozenset(perm[x] for x in s)] for s in sets)
        if best is None or img < best:
            best = img
    return best


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if args[0] == "table":
        json.dump(table(args[1]), sys.stdout)
        print()
        return 0
    family, params = args[0], [int(x) for x in args[1:]]
    print(solve(family, params, log=lambda m: print(m, file=sys.stderr)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
