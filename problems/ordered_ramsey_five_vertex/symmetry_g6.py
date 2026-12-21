"""Symmetry check for the row-6 CNF (search.build(n, 6) without its unit clause).

    python3 symmetry_g6.py N

1. Reversal: maps the pattern G6 = {12,13,23,25,34,45} under i -> 6 - i and reports whether
   the image equals G6; then checks whether the reversal i -> n - 1 - i of [n] maps the set of
   clause variable-sets of the CNF onto itself.
2. Colour refinement (1-dimensional Weisfeiler-Leman) on the hypergraph whose vertices are the
   C(n,2) variables and whose edges are the variable-sets of the clauses (one 6-set per
   increasing 5-subset; the positive and negative clause share it). A literal automorphism of
   the CNF permutes variables and maps these 6-sets to 6-sets, so it preserves the stable
   colouring. Variables that occur in no clause (for n = 26: the pairs {1,25} and {1,26},
   since a copy using pair {1, t_b} has t_b = t_2 or t_3 <= n - 2) are free and are set
   aside; refinement runs on the others. If the stable colouring of the occurring variables
   is discrete, every automorphism fixes each of them and can only negate a set S of them;
   since each clause is all-positive or all-negative, a clause's variable-set must lie inside
   S or outside it, and as the hypergraph is connected S is empty or everything. So apart
   from the free variables the automorphism group is {identity, colour swap}.
Search-side analysis code (no claim rests on it beyond RESULT.md's description).
"""
from __future__ import annotations

import itertools
import sys

G6 = [(1, 2), (1, 3), (2, 3), (2, 5), (3, 4), (4, 5)]


def analyse(n: int, log=print) -> dict:
    print = log  # noqa: A001
    rev = sorted(tuple(sorted((6 - a, 6 - b))) for a, b in G6)
    print("G6 reversed:", rev, "equal to G6:", rev == sorted(G6))
    var = {e: k for k, e in enumerate(itertools.combinations(range(n), 2))}
    edges = []
    for t in itertools.combinations(range(n), 5):
        edges.append(frozenset(var[t[a - 1], t[b - 1]] for a, b in G6))
    eset = set(edges)
    r = lambda e: var[tuple(sorted((n - 1 - e[0], n - 1 - e[1])))]
    inv = {k: e for e, k in var.items()}
    img = {frozenset(r(inv[v]) for v in s) for s in edges}
    print("reversal maps clause sets onto themselves:", img == eset,
          f"(shared: {len(img & eset)} of {len(eset)})")
    nv = len(var)
    inc = [[] for _ in range(nv)]
    for i, s in enumerate(edges):
        for v in s:
            inc[v].append(i)
    unused = [v for v in range(nv) if not inc[v]]
    print("variables in no clause:", [(inv[v][0] + 1, inv[v][1] + 1) for v in unused])
    used = [v for v in range(nv) if inc[v]]
    # connectivity of the hypergraph on the used variables
    seen, stack = {used[0]}, [used[0]]
    while stack:
        v = stack.pop()
        for i in inc[v]:
            for u in edges[i]:
                if u not in seen:
                    seen.add(u)
                    stack.append(u)
    print("hypergraph on used variables connected:", len(seen) == len(used))
    col = [0] * nv
    for v in unused:
        col[v] = -1
    ncol = 1
    for it in range(50):
        sig = []
        for v in used:
            ms = sorted(tuple(sorted(col[u] for u in edges[i] if u != v)) for i in inc[v])
            sig.append((col[v], tuple(ms)))
        keys = {s: k for k, s in enumerate(sorted(set(sig)))}
        for v, sg in zip(used, sig):
            col[v] = keys[sg]
        print(f"round {it + 1}: {len(keys)} colour classes of {len(used)} used variables",
              flush=True)
        if len(keys) == ncol:
            break
        ncol = len(keys)
    print("discrete on used variables:", ncol == len(used))
    return {"reversal_fixes_g6": rev == sorted(G6), "reversal_fixes_cnf": img == eset,
            "unused": [(inv[v][0] + 1, inv[v][1] + 1) for v in unused],
            "connected": len(seen) == len(used), "discrete": ncol == len(used)}


def main(n: int) -> int:
    analyse(n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(int(sys.argv[1])))
