"""Search for small list assignments that make K_{7,n} not 4-choosable (upper bounds on t_3(4)).

Run from the repo root:
    uv run --with highspy python problems/choice_threshold_k7n/search.py          # rebuild result.json
    uv run --with highspy python problems/choice_threshold_k7n/search.py --cores  # all 6-list graph cores

Covering criterion (Allagan et al., arXiv:2612.00371, Lemma 2.1): lists F on the 7-vertex side,
lists C on the n-vertex side; the assignment has no proper colouring iff every inclusion-minimal
hitting set of F contains a member of C. So the least n for a fixed F is the minimum size of a
family of 4-sets meeting that condition (a set-cover problem, solved here as an integer program
with HiGHS). Minimal hitting sets of size 4 are forced into C.

Families searched: a "graph core" G (a multigraph on r <= 7 lists; an edge is a colour shared by
its two ends, unused slots are private colours) plus 7 - r lists of private colours.
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
L = 4  # list size
M = 7  # lists on the small side


def minimal_hitting_sets(lists: list[list[int]]) -> list[frozenset[int]]:
    seen: set[frozenset[int]] = set()
    out = []
    for sel in itertools.product(*lists):
        t = frozenset(sel)
        if t in seen:
            continue
        seen.add(t)
        if all(any(t & set(x) == {c} for x in lists) for c in t):
            out.append(t)
    return out


def completion(lists: list[list[int]], timelimit: float = 600.0) -> list[tuple[int, ...]] | None:
    """A minimum family of L-sets such that every minimal hitting set contains one of them, or None
    if the family is not admissible (some minimal hitting set has fewer than L colours)."""
    import highspy

    hs = minimal_hitting_sets(lists)
    if min(len(t) for t in hs) < L:
        return None
    forced = [tuple(sorted(t)) for t in hs if len(t) == L]
    rest = [t for t in hs if len(t) > L]
    if not rest:
        return forced
    cand: dict[tuple[int, ...], int] = {}
    for t in rest:
        for c in itertools.combinations(sorted(t), L):
            cand.setdefault(c, len(cand))
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("time_limit", timelimit)
    n = len(cand)
    for _ in range(n):
        h.addVar(0, 1)
    h.changeColsCost(n, list(range(n)), [1.0] * n)
    h.changeColsIntegrality(n, list(range(n)), [highspy.HighsVarType.kInteger] * n)
    for t in rest:
        idx = [cand[c] for c in itertools.combinations(sorted(t), L)]
        h.addRow(1, highspy.kHighsInf, len(idx), idx, [1.0] * len(idx))
    h.run()
    if h.getModelStatus() != highspy.HighsModelStatus.kOptimal:
        raise RuntimeError("integer program not solved to optimality")
    x = h.getSolution().col_value
    chosen = [c for c, i in cand.items() if x[i] > 0.5]
    return forced + chosen


def family_from_core(mult: dict[tuple[int, int], int], r: int) -> list[list[int]]:
    lists: list[list[int]] = [[] for _ in range(M)]
    c = 0
    for (a, b), k in sorted(mult.items()):
        for _ in range(k):
            lists[a].append(c)
            lists[b].append(c)
            c += 1
    for v in range(M):
        while len(lists[v]) < L:
            lists[v].append(c)
            c += 1
    assert all(len(x) == L for x in lists)
    return lists


def best_family() -> list[list[int]]:
    """K_{3,3} on lists 0,1,2 | 3,4,5 with the matching 0-3, 1-4, 2-5 doubled; list 6 private."""
    mult = {(a, b): 1 for a in range(3) for b in range(3, 6)}
    for a in range(3):
        mult[(a, a + 3)] = 2
    return family_from_core(mult, 6)


def all_six_cores() -> list[tuple[int, dict[tuple[int, int], int]]]:
    """Minimum completion for every multigraph core on 6 lists (degrees <= 4) plus one private
    list, one per isomorphism class. Slow in pure Python (about 10 minutes)."""
    r = 6
    pairs = list(itertools.combinations(range(r), 2))
    perms = list(itertools.permutations(range(r)))
    pidx = {p: i for i, p in enumerate(pairs)}
    img = [[pidx[tuple(sorted((p[a], p[b])))] for (a, b) in pairs] for p in perms]
    reps: set[tuple[int, ...]] = set()

    def rec(k: int, deg: list[int], vec: list[int]) -> None:
        if k == len(pairs):
            best = None
            for im in img:
                w = [0] * len(pairs)
                for i, j in enumerate(im):
                    w[j] = vec[i]
                tw = tuple(w)
                if best is None or tw > best:
                    best = tw
            reps.add(best)
            return
        a, b = pairs[k]
        for m in range(5):
            if deg[a] + m > L or deg[b] + m > L:
                break
            deg[a] += m
            deg[b] += m
            vec.append(m)
            rec(k + 1, deg, vec)
            vec.pop()
            deg[a] -= m
            deg[b] -= m

    rec(0, [0] * r, [])
    out = []
    for key in sorted(reps):
        mult = {pairs[i]: k for i, k in enumerate(key) if k}
        comp = completion(family_from_core(mult, r))
        if comp is not None:
            out.append((len(comp), mult))
    out.sort(key=lambda x: x[0])
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if "--cores" in args:
        res = all_six_cores()
        print(f"{len(res)} admissible 6-list cores; smallest completions:")
        for n, mult in res[:10]:
            print(n, mult)
        return 0
    lists = best_family()
    comp = completion(lists)
    assert comp is not None
    hs = minimal_hitting_sets(lists)
    sizes = {k: sum(1 for t in hs if len(t) == k) for k in range(L, M + 1)}
    data = {
        "description": "List assignment on K_{7,n} with 4-lists and no proper colouring. "
        "small_side: the 7 lists; large_side: the n lists. Colours are integers.",
        "list_size": L,
        "small_side": lists,
        "large_side": [list(c) for c in sorted(comp)],
        "n": len(comp),
        "minimal_hitting_set_sizes": {str(k): v for k, v in sizes.items() if v},
    }
    (HERE / "result.json").write_text(json.dumps(data, indent=1) + "\n")
    print(f"n = {len(comp)}; minimal hitting sets by size: {sizes}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
