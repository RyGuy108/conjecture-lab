"""Account D's independent check of choice_threshold_k7n (t_3(4) <= 91). Standard library only.

    python3 docs/review-d/choice_threshold_k7n_check.py [result.json] [--cores]

1. Witness: a proper colouring exists iff some set S of small-side colours meets all 7 small lists
   and contains no large list (colour the small side from S, then every large vertex has a colour
   outside S). All 2^16 subsets S of the colour universe are tried. This is not verify.py's loop
   over the 4^7 colour choices, so repeated colours need no separate treatment.
2. Each of the 91 large lists is necessary.
3. The paper's description (doubled K_{3,3} plus one private list): 16 perfect matchings, 27
   four-edge minimal covers, 64 + 108 minimal colour sets, and cov_4 >= 91 for this small side.
4. --cores: every multigraph core on 6 lists with degrees <= 4 (unused slots private) plus one
   private list, up to isomorphism. Lower bound by a fractional packing checked set by set.

Integers and Fractions only.
"""

import json
import sys
from fractions import Fraction
from itertools import combinations, permutations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def mask(colours):
    m = 0
    for c in colours:
        m |= 1 << c
    return m


def bad_sets(small, large):
    """Colour sets that meet every small list and contain no large list, over all 2^u subsets."""
    universe = sorted({c for x in small for c in x})
    ix = {c: i for i, c in enumerate(universe)}
    s = [mask(ix[c] for c in x) for x in small]
    big = [mask(ix[c] for c in x) for x in large if all(c in ix for c in x)]
    contains = bytearray(1 << len(universe))
    for m in big:
        contains[m] = 1
    for i in range(len(universe)):
        for m in range(1 << len(universe)):
            if m >> i & 1 and contains[m ^ (1 << i)]:
                contains[m] = 1
    return [m for m in range(1 << len(universe)) if not contains[m] and all(m & x for x in s)]


def minimal(masks):
    out = []
    for m in sorted(set(masks), key=lambda v: (v.bit_count(), v)):
        if not any(o & m == o for o in out):
            out.append(m)
    return out


def check_witness(data):
    small, large = data["small_side"], data["large_side"]
    assert len(small) == 7 and len(large) == 91 == data["n"]
    for x in small + large:
        assert len(x) == 4 == len(set(x)) and all(type(c) is int and c >= 0 for c in x), x
    assert len({c for x in small for c in x}) <= 20
    assert not bad_sets(small, large), "a proper colouring exists"
    needed = sum(1 for i in range(len(large)) if bad_sets(small, large[:i] + large[i + 1 :]))
    print(f"witness: K_(7,91) has no proper colouring; {needed}/91 large lists are necessary")


def check_paper(data):
    ends = [(0, 0), (0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 1), (1, 2),
            (2, 0), (2, 1), (2, 2), (2, 2)]  # colour -> (a_i, b_j), the paper's table
    stars = [[c for c, e in enumerate(ends) if e[side] == v] for side in (0, 1) for v in range(3)]
    z = [12, 13, 14, 15]
    assert [sorted(x) for x in data["small_side"]] == stars + [z]
    at = [mask(s) for s in stars]
    covers = minimal([m for m in range(1 << 12) if all(m & a for a in at)])
    three = [m for m in covers if m.bit_count() == 3]
    four = [m for m in covers if m.bit_count() == 4]
    assert (len(three), len(four), len(covers)) == (16, 27, 43)
    assert not any(p & q == p for p in three for q in four)
    large = {mask(x) for x in data["large_side"]}
    assert large == {m | 1 << g for m in three for g in z} | set(four)
    used = minimal([m | 1 << g for m in covers for g in z])
    fours = [m for m in used if m.bit_count() == 4]
    fives = [m for m in used if m.bit_count() == 5]
    assert (len(fours), len(fives), len(used)) == (64, 108, 172)
    zmask = mask(z)
    worst = {}
    for s in combinations(range(16), 4):
        m = mask(s)
        k = (m & zmask).bit_count()
        worst[k] = max(worst.get(k, 0), sum(1 for f in fives if f & m == m))
    assert worst == {0: 4, 1: 2, 2: 0, 3: 0, 4: 0}
    assert len(fours) + (len(fives) + 3) // 4 == 91
    print(f"paper construction: matches; most 5-sets per 4-set by number of z colours {worst}; "
          "cov_4 of this small side >= 64 + 27 = 91")


def cores():
    """One representative per isomorphism class of multigraphs on 6 vertices, max degree 4."""
    pairs = list(combinations(range(6), 2))
    index = {p: i for i, p in enumerate(pairs)}
    images = [[index[tuple(sorted((p[a], p[b])))] for a, b in pairs] for p in permutations(range(6))]
    seen = set()
    deg = [0] * 6
    vec = [0] * 15

    def rec(k):
        if k == 15:
            code = sum(m * 5**i for i, m in enumerate(vec))
            if code in seen:
                return
            used = [i for i in range(15) if vec[i]]
            for im in images:
                seen.add(sum(vec[i] * 5 ** im[i] for i in used))
            yield tuple(vec)
            return
        a, b = pairs[k]
        for m in range(5 - max(deg[a], deg[b])):
            vec[k] = m
            deg[a] += m
            deg[b] += m
            yield from rec(k + 1)
            deg[a] -= m
            deg[b] -= m
            vec[k] = 0

    for v in rec(0):
        yield [(pairs[i], m) for i, m in enumerate(v) if m]


def core_lists(edges):
    lists = [[] for _ in range(6)]
    c = 0
    for (a, b), m in edges:
        for _ in range(m):
            lists[a].append(c)
            lists[b].append(c)
            c += 1
    for x in lists:
        while len(x) < 4:
            x.append(c)
            c += 1
    return lists


def minimal_hitting(lists):
    masks = [mask(x) for x in lists]
    chosen = {0}
    for x in lists:  # minimal hitting sets of the first lists, extended one list at a time
        mx = mask(x)
        chosen = minimal([m if m & mx else m | 1 << c for m in chosen for c in x])
    assert all(all(m & v for v in masks) for m in chosen)
    return chosen


def check_cores():
    total = admissible = 0
    bounds = []
    for edges in cores():
        total += 1
        q = minimal_hitting(core_lists(edges))
        if min(m.bit_count() for m in q) < 3:
            continue  # with one private list some minimal hitting set has fewer than 4 colours
        admissible += 1
        # minimal hitting sets of the 7 lists: Q plus one of 4 private colours (bits 40..43)
        t = [m | 1 << g for m in q for g in (40, 41, 42, 43)]
        weight = sum(Fraction(4) ** (4 - m.bit_count()) for m in t)
        # packing: give T weight 4^(4-|T|); every 4-set must carry at most 1
        load = {}
        for m in t:
            bits = [i for i in range(44) if m >> i & 1]
            for s in combinations(bits, 4):
                load[s] = load.get(s, 0) + Fraction(4) ** (4 - len(bits))
        assert max(load.values()) <= 1
        sizes = sorted({m.bit_count() for m in q})
        bounds.append((weight, sizes, edges))
    bounds.sort(key=lambda r: r[0])
    print(f"cores: {total} classes, {admissible} admissible")
    for weight, sizes, edges in bounds[:6]:
        print(f"  packing bound {weight}, core cover sizes {sizes} (3,4 means exact): {edges}")
    assert bounds[0][0] == 91 and bounds[1][0] > 90


def main(argv):
    paths = [a for a in argv if not a.startswith("--")]
    default = ROOT / "problems/choice_threshold_k7n/result.json"
    data = json.loads(Path(paths[0] if paths else default).read_text())
    check_witness(data)
    check_paper(data)
    if "--cores" in argv:
        check_cores()


if __name__ == "__main__":
    main(sys.argv[1:])
