"""Separate check of R(C4,C4,K4,K4) >= 97 (account D, claude-fable-5-2, 2026-12-24).

    python3 docs/review-d/ramsey_c4c4k4k4_fable_check.py [PATH] [--lemma]

Written from STATEMENT.md; nothing from problems/ is imported, the record is read as data.

1. From the definition: every 4-subset of the vertices, its three 4-cycles (forbidden in colours 0 and 1) and
   its K4 (forbidden in colours 2 and 3).
2. A second way: for colours 0 and 1, the number of paths of length two between any two vertices (at most one,
   or there is a 4-cycle); for colours 2 and 3, every triangle and the common neighbours of its three vertices.
3. With --lemma, for the recorded K_96: the hypotheses of the split-block theorem of LEMMA.md, read off the
   colour matrix alone (the blocks are found from the matrix, not from data/design96.txt). If they hold, that
   theorem is a proof by hand that colours 2 and 3 have no K4.
Integers only. Exit 0 only if every step run finds nothing forbidden.
"""

import json
import sys
from itertools import combinations
from pathlib import Path

RECORDED = Path(__file__).resolve().parents[2] / "problems/ramsey_c4c4k4k4/result.json"


def load(path):
    data = json.loads(Path(path).read_text())
    n, rows = data["n"], data["rows"]
    assert type(n) is int and n >= 4 and data["lower_bound"] == n + 1 and data["forbidden"] == ["C4", "C4", "K4", "K4"]
    assert len(rows) == n and all(type(r) is str and len(r) == n for r in rows)
    col = [[-1] * n for _ in range(n)]
    for i in range(n):
        assert rows[i][i] == "-"
        for j in range(n):
            if i != j:
                assert rows[i][j] in ("0", "1", "2", "3") and rows[i][j] == rows[j][i], (i, j)
                col[i][j] = "0123".index(rows[i][j])
    return n, col


def by_definition(n, col):
    bad = 0
    for a, b, c, d in combinations(range(n), 4):
        ab, ac, ad, bc, bd, cd = col[a][b], col[a][c], col[a][d], col[b][c], col[b][d], col[c][d]
        if ab == ac == ad == bc == bd == cd and ab >= 2:
            bad += 1
        for cycle in ((ab, bc, cd, ad), (ab, bd, cd, ac), (ac, bc, bd, ad)):
            if cycle[0] <= 1 and cycle[0] == cycle[1] == cycle[2] == cycle[3]:
                bad += 1
    return bad


def second_way(n, col):
    bad = 0
    for c in (0, 1):
        for u, v in combinations(range(n), 2):
            if sum(1 for z in range(n) if z != u and z != v and col[u][z] == c and col[v][z] == c) >= 2:
                bad += 1
    for c in (2, 3):
        for u, v in combinations(range(n), 2):
            if col[u][v] != c:
                continue
            for w in range(v + 1, n):
                if col[u][w] == c and col[v][w] == c:
                    bad += sum(1 for z in range(w + 1, n) if col[u][z] == c and col[v][z] == c and col[w][z] == c)
    return bad


def lemma(n, col):
    """Returns a list of failures of the hypotheses of the split-block theorem (empty if all hold)."""
    fails = []
    # blocks: two vertices are put together if their colours 2 and 3 towards third vertices never differ
    block = list(range(n))
    for u, v in combinations(range(n), 2):
        if not any(col[u][z] >= 2 and col[v][z] >= 2 and col[u][z] != col[v][z] for z in range(n) if z != u and z != v):
            old, new = block[v], block[u]
            block = [new if b == old else b for b in block]
    names = sorted(set(block))
    members = {x: [v for v in range(n) if block[v] == x] for x in names}
    print(f"{len(names)} blocks of sizes {sorted(len(m) for m in members.values())}")
    # T: the colour 2 or 3 between two blocks
    t = {}
    for x, y in combinations(names, 2):
        seen = {col[p][q] for p in members[x] for q in members[y]} - {0, 1}
        if len(seen) != 1:
            fails.append(f"blocks {x}, {y}: cross colours {seen}")
        t[x, y] = t[y, x] = min(seen) if seen else -1
    for quad in combinations(names, 4):
        if len({t[a, b] for a, b in combinations(quad, 2)}) == 1:
            fails.append(f"the block colouring has a monochromatic K4 on {quad}")
    # condition 1: inside a block only colours 0, 1, except one pair in a split block
    split = {}
    for x in names:
        high = [(p, q) for p, q in combinations(members[x], 2) if col[p][q] >= 2]
        if len(high) > 1:
            fails.append(f"block {x} has {len(high)} inside pairs of colour 2 or 3")
        elif high:
            split[x] = (high[0][0], high[0][1], col[high[0][0]][high[0][1]])
    print(f"{len(split)} split blocks; colours of the split pairs: {sorted(c for _, _, c in split.values())}")
    # full blocks I_x: blocks joined to x by c(x) in which some vertex has neither pair to u, w recoloured
    full = {}
    for x, (u, w, c) in split.items():
        full[x] = [y for y in names if y != x and t[x, y] == c
                   and any(col[p][u] >= 2 and col[p][w] >= 2 for p in members[y])]
        thin = [y for y in names if y != x and t[x, y] == c and y not in full[x]]
        for a, b in combinations(full[x], 2):
            if t[a, b] == c:
                fails.append(f"(A) fails at block {x}: full blocks {a}, {b} are joined by colour {c}")
        print(f"  block {x}: split pair ({u}, {w}) of colour {c}, {len(full[x])} full and {len(thin)} thin blocks")
    for x, y in combinations(split, 2):
        if split[x][2] == split[y][2] == t[x, y] and y in full[x] and x in full[y]:
            fails.append(f"(B) fails for blocks {x}, {y}")
    return fails


def main(args):
    paths = [a for a in args if not a.startswith("--")]
    n, col = load(paths[0] if paths else RECORDED)
    counts = [sum(1 for i, j in combinations(range(n), 2) if col[i][j] == c) for c in range(4)]
    first, second = by_definition(n, col), second_way(n, col)
    print(f"n = {n}, edges per colour {counts}; forbidden copies: {first} by the definition, {second} the second way")
    if first or second:
        return 1
    if "--lemma" in args:
        fails = lemma(n, col)
        for line in fails:
            print("FAIL:", line)
        if fails:
            return 1
        print("the hypotheses of the split-block theorem hold, so it also proves that colours 2 and 3 have no K4")
    print(f"OK: R(C4,C4,K4,K4) >= {n + 1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
