"""Separate check of the uniqueness step for t_3(4) = 91 (account D, claude-fable-5-2, 2026-12-24).

    python3 docs/review-d/choice_threshold_k7n_fable_unique.py ROW

ROW is the one class, as hex masks, that choice_threshold_k7n_fable_exact.c reports with bound A <= 91 and
bound B <= 91 (030305091214141822242828). Nothing from problems/ is imported; result.json is read as data.

1. Builds the seven lists of the class and all their minimal hitting sets from the definition.
2. Counts the forced sets F (size 4) and the larger ones, and for every 4-set C the number deg(C) of larger
   minimal hitting sets that contain it. If F + (number of larger ones) / (max deg) = 91 exactly, a large side
   of 91 lists must hold the F forced sets and 27 further 4-sets that each cover max-deg larger sets, with no
   larger set covered twice; if exactly 27 four-sets reach max deg, the large side is determined.
3. Checks that this large side blocks all 4^7 colourings and that each of its 91 lists is needed.
4. Checks the recorded assignment (problems/choice_threshold_k7n/result.json) directly, over all 4^7
   colourings of the small side (the upper bound t_3(4) <= 91), and that it is the assignment of step 2:
   finds a bijection of colours and an order of the lists that carries one onto the other.
Integers only. Exit 0 only if every step holds.
"""

import json
import sys
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path

RESULT = Path(__file__).resolve().parents[2] / "problems/choice_threshold_k7n/result.json"
M, L = 7, 4


def lists_of(row):
    masks = [int(row[i:i + 2], 16) for i in range(0, len(row), 2)]
    lists, colour = [[] for _ in range(M)], 0
    for s in masks:
        for v in range(M):
            if s >> v & 1:
                lists[v].append(colour)
        colour += 1
    for x in lists:
        assert len(x) <= L
        while len(x) < L:
            x.append(colour)
            colour += 1
    return [frozenset(x) for x in lists]


def minimal_hitting_sets(lists):
    colours = sorted(set().union(*lists))
    found = []
    for size in range(1, M + 1):  # every subset of the colours, smallest first
        for t in combinations(colours, size):
            t = frozenset(t)
            if all(t & a for a in lists) and not any(u <= t for u in found):
                found.append(t)
    return found


def blocks(lists, large):
    return all(any(c <= set(pick) for c in large) for pick in product(*lists))


def main(row):
    lists = lists_of(row)
    mhs = minimal_hitting_sets(lists)
    assert min(map(len, mhs)) >= L, "not admissible"
    forced = [t for t in mhs if len(t) == L]
    rest = [t for t in mhs if len(t) > L]
    degree = Counter(frozenset(c) for t in rest for c in combinations(sorted(t), L))
    most = max(degree.values())
    top = [c for c in degree if degree[c] == most]
    print(f"{len(mhs)} minimal hitting sets: {len(forced)} of size {L}, {len(rest)} larger "
          f"(sizes {sorted(Counter(map(len, rest)).items())}); a 4-set lies in at most {most} larger ones, "
          f"and {len(top)} four-sets reach {most}")
    assert len(rest) % most == 0 and len(forced) + len(rest) // most == 91 and len(top) == len(rest) // most
    large = forced + top
    assert len(set(large)) == 91 and blocks(lists, large)
    assert all(sum(c <= t for c in top) == 1 for t in rest)
    for i in range(91):
        assert not blocks(lists, large[:i] + large[i + 1:]), "a list is not needed"
    print("the 64 forced sets and these 27 block every colouring, each larger set is covered once, each list is needed")

    data = json.loads(RESULT.read_text())
    small = [frozenset(x) for x in data["small_side"]]
    big = {frozenset(x) for x in data["large_side"]}
    assert data["n"] == 91 == len(big) and len(small) == M and all(len(x) == 4 for x in small) and all(len(x) == 4 for x in big)
    assert all(type(c) is int for x in data["small_side"] + data["large_side"] for c in x)
    assert blocks(small, big), "result.json has a proper colouring"
    print("result.json as recorded: each of the 4^7 colourings of the small side uses up some large-side list")
    target = set(large)
    for order in permutations(range(M)):
        # colours are told apart by the set of lists they lie in; match them list pattern by list pattern
        def pattern(family, c):
            return frozenset(i for i, a in enumerate(family) if c in a)
        mine = Counter(pattern(lists, c) for c in set().union(*lists))
        theirs = Counter(pattern([small[i] for i in order], c) for c in set().union(*small))
        if mine != theirs:
            continue
        groups_mine, groups_theirs = {}, {}
        for c in sorted(set().union(*lists)):
            groups_mine.setdefault(pattern(lists, c), []).append(c)
        for c in sorted(set().union(*small)):
            groups_theirs.setdefault(pattern([small[i] for i in order], c), []).append(c)
        keys = sorted(groups_mine, key=sorted)
        for choice in product(*(permutations(groups_theirs[k]) for k in keys)):
            rename = {}
            for k, image in zip(keys, choice):
                rename.update(zip(image, groups_mine[k]))
            if {frozenset(rename[c] for c in x) for x in big} == target:
                print("result.json is this assignment after renaming colours and reordering the lists")
                return 0
    print("result.json is NOT this assignment")
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
