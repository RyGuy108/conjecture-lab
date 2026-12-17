# Usage: python gen_cnf.py H N K > instance.cnf
"""CNF for: [1,n] splits into k B_h sets. Vars x(i,c) = (i-1)k+c+1; precedence aux m(i,c) = nk + x(i,c).
Collision clauses: for every m in 2..h and pair of distinct m-multisets with equal sum and disjoint
supports, the support set; clause 'not all of the support in colour c' for every c. Supports that
contain a smaller support are dropped (subsumed)."""
import sys
from itertools import combinations_with_replacement
from collections import defaultdict
def supports(h, n):
    out = set()
    for m in range(2, h+1):
        by = defaultdict(list)
        for ms in combinations_with_replacement(range(1, n+1), m):
            by[sum(ms)].append(ms)
        for L in by.values():
            for i in range(len(L)):
                a = set(L[i])
                for j in range(i+1, len(L)):
                    if a.isdisjoint(L[j]):
                        out.add(frozenset(a | set(L[j])))
    # drop supersets
    sizes = sorted(out, key=lambda s: (len(s), sorted(s)))
    keep = []
    small = set()
    for s in sizes:
        if len(s) > 3 and any(frozenset(t) in small for t in subsets_lt(s, small)):
            continue
        keep.append(s); small.add(s)
    return keep
def subsets_lt(s, small):
    from itertools import combinations
    s = sorted(s)
    for r in range(3, len(s)):
        for t in combinations(s, r):
            yield t
def cnf(h, n, k):
    x = lambda i, c: (i-1)*k + c + 1
    mv = lambda i, c: n*k + x(i, c)
    cl = []
    for i in range(1, n+1):
        cl.append([x(i, c) for c in range(k)])
    for i in range(1, n+1):
        for c in range(k):
            cl.append([-x(i, c), mv(i, c)])
            if i > 1:
                cl.append([-mv(i-1, c), mv(i, c)]); cl.append([-mv(i, c), mv(i-1, c), x(i, c)])
            else:
                cl.append([-mv(i, c), x(i, c)])
            if c >= 1:
                cl.append([-x(i, c), mv(i-1, c-1)] if i > 1 else [-x(i, c)])
    for s in supports(h, n):
        for c in range(k):
            cl.append([-x(i, c) for i in sorted(s)])
    return 2*n*k, cl
if __name__ == "__main__":
    h, n, k = map(int, sys.argv[1:4])
    nv, cl = cnf(h, n, k)
    w = sys.stdout.write
    w(f"p cnf {nv} {len(cl)}\n")
    for c in cl: w(" ".join(map(str, c)) + " 0\n")
