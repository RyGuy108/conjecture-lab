"""The symmetries of the formula for G_6 at n = 26, Section 6 of Paper A (account D, claude-opus-5-6).

    python3 docs/review-d/ordered_ramsey_g6_symmetry.py

Each 5-subset of 1..26 gives one set of six pairs (a copy of G_6) and two clauses on it: not all red, not all blue. A
symmetry of the formula permutes the pairs so that copies go to copies. Colour refinement on the copies puts every pair
that occurs in one in a class of its own, so only the identity does that. As the copies are connected through shared
pairs, the signs then change together or not at all: the colour swap is the only other symmetry.
"""

from itertools import combinations

G6 = [(1, 2), (1, 3), (2, 3), (2, 5), (3, 4), (4, 5)]
N = 26
copies = [[(c[a - 1], c[b - 1]) for a, b in G6] for c in combinations(range(1, N + 1), 5)]
used = sorted({pair for copy in copies for pair in copy})
unused = [pair for pair in combinations(range(1, N + 1), 2) if pair not in set(used)]

kind, kinds = dict.fromkeys(used, 0), 1
while True:
    seen = {pair: [] for pair in used}
    for copy in copies:
        pattern = tuple(sorted(kind[pair] for pair in copy))
        for pair in copy:
            seen[pair].append(pattern)
    names = {}
    kind = {pair: names.setdefault((kind[pair], tuple(sorted(seen[pair]))), len(names)) for pair in used}
    if len(names) == kinds:
        break
    kinds = len(names)

reached, neighbours = {used[0]}, {pair: set() for pair in used}
for copy in copies:
    for pair in copy:
        neighbours[pair].update(copy)
frontier = [used[0]]
while frontier:
    new = neighbours[frontier.pop()] - reached
    reached |= new
    frontier += new

print(f"pairs in no copy: {unused}; pairs in a copy: {len(used)}, classes: {kinds}, connected: {len(reached) == len(used)}")
raise SystemExit(not (kinds == len(used) == len(reached)))
