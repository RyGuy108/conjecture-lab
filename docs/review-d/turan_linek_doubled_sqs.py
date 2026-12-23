"""Account D review, 2026-12-22: the k = 7 Turan bounds follow from Linek's doubled SQS(10).

V. Linek, J. Combin. Des. 15 (2007) 369-392, Lemma 4.2: the SQS(20) obtained by evenly doubling an
SQS(10) has no independent 7-set (every 7 points contain a block). This script rebuilds that
system from an SQS(10), checks it is an SQS(20) with 285 blocks in which every 7-set contains a
block, and checks the same for the blocks left after deleting 1, 2, 3 points and 4 points that do
not form a block: 228, 180, 140, 107 blocks. So T(n,7,4) <= 285, 228, 180, 140, 107 for
n = 20, 19, 18, 17, 16.

Run from the repo root: uv run python docs/review-d/turan_linek_doubled_sqs.py   (about a minute)
"""
from itertools import combinations, product

SQS10 = ("0124 0139 0156 0178 0237 0259 0268 0346 0358 0457 0489 0679 1238 1257 1269 "
         "1345 1367 1468 1479 1589 2349 2356 2458 2467 2789 3478 3579 3689 4569 5678").split()
quads = [tuple(int(c) for c in q) for q in SQS10]
assert all(sum(1 for q in quads if set(t) <= set(q)) == 1 for t in combinations(range(10), 3))

points = [(x, i) for x in range(10) for i in (0, 1)]
index = {p: n for n, p in enumerate(points)}
blocks = set()
for x, y in combinations(range(10), 2):
    blocks.add(frozenset([(x, 0), (x, 1), (y, 0), (y, 1)]))
for q in quads:
    for f in product((0, 1), repeat=4):
        if sum(f) % 2 == 0:                       # evenly doubled: epsilon = 0
            blocks.add(frozenset(zip(q, f)))
assert len(blocks) == 285
assert all(sum(1 for b in blocks if set(t) <= b) == 1 for t in combinations(points, 3))
masks = [sum(1 << index[p] for p in b) for b in blocks]

for deleted in ([], [0], [0, 1], [0, 1, 2], [0, 2, 4, 7]):
    gone = sum(1 << i for i in deleted)
    assert len(deleted) < 4 or gone not in masks  # the four deleted points are not a block
    kept = [m for m in masks if m & gone == 0]
    rest = [i for i in range(20) if i not in deleted]
    for seven in combinations(rest, 7):
        s = sum(1 << i for i in seven)
        assert any(m & s == m for m in kept), seven
    print(f"n = {len(rest)}: {len(kept)} blocks, every 7-set contains a block")
