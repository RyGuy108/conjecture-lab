import json, sys, itertools
from collections import Counter
d = json.load(open(sys.argv[1]))
for a in d["arrays"]:
    N, lv, A = a["N"], a["levels"], a["array"]
    k = len(lv)
    assert len(A) == N and all(len(r) == k for r in A), "shape"
    for r in A:
        for c, x in enumerate(r):
            assert type(x) is int and 0 <= x < lv[c], ("entry", x, c)
    bad = 0
    for cols in itertools.combinations(range(k), 3):
        prod = lv[cols[0]] * lv[cols[1]] * lv[cols[2]]
        if N % prod: bad += 1; continue
        cnt = Counter(tuple(r[c] for c in cols) for r in A)
        if len(cnt) != prod or set(cnt.values()) != {N // prod}: bad += 1
    two = sum(1 for x in lv if x == 2)
    other = sorted([x for x in lv if x != 2], reverse=True)
    print(f"OA({N}; {'*'.join(map(str,other))}*2^{two}; 3): bad triples {bad}, best_known {a.get('best_known')}")
