"""Exhaustive check: no anti-diagonal-symmetric L-free 3-colouring of the 12 x 12 grid.

Run from the repo root:
    uv run python problems/grid_l_three_colour/verify_sym.py            # the recorded claim
    uv run python problems/grid_l_three_colour/verify_sym.py PATH       # another input

Input JSON: {"n": n, "symmetric_colourings_exist": bool}. A colouring is symmetric when
c(i, j) = c(n-1-j, n-1-i) for all cells (the reflection in the anti-diagonal, which maps every
L {(i,j),(i,j+t),(i+t,j+t)} to an L). Exit 0 only if a plain depth-first search over the
symmetric colourings of the n x n grid (the first orbit branched on gets colour 0 only; colours can be permuted)
agrees with the recorded answer. The search works on orbits of the reflection, always
branches on an uncoloured orbit with the fewest colours left (forward checking: a colour is left
if it makes no L monochromatic), and backtracks when some orbit has none. Exhaustive and
exact: it does not use the SAT solver, encode.py, or anything else in this folder.

Since the n x n grid's rows 1..n-1 and columns 0..n-2 form a reflection-invariant
(n-1) x (n-1) subgrid, "no symmetric colouring at n" implies the same for every larger n.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RECORDED = Path(__file__).with_name("symmetric.json")


def symmetric_colouring_exists(n: int) -> bool:
    # orbits of the reflection; an L becomes a list of orbit ids (an L may meet an orbit twice)
    rep = {}
    for i in range(n):
        for j in range(n):
            key = min((i, j), (n - 1 - j, n - 1 - i))
            rep.setdefault(key, len(rep))
    oid = {(i, j): rep[min((i, j), (n - 1 - j, n - 1 - i))] for i in range(n) for j in range(n)}
    m = len(rep)
    ls = []
    for i in range(n):
        for j in range(n):
            for t in range(1, n):
                if i + t < n and j + t < n:
                    ls.append((oid[(i, j)], oid[(i, j + t)], oid[(i + t, j + t)]))
    through: list[list[int]] = [[] for _ in range(m)]
    for k, L in enumerate(ls):
        for o in set(L):
            through[o].append(k)
    col = [-1] * m

    def consistent(o: int) -> bool:
        # no L through orbit o is monochromatic, and none is forced to be: an L with two
        # coloured cells equal to c and one uncoloured cell u is fine (u just avoids c later)
        for k in through[o]:
            a, b, c = ls[k]
            if col[a] >= 0 and col[a] == col[b] == col[c]:
                return False
        return True

    def domain(o: int) -> list[int]:
        out = []
        for c in range(3):
            col[o] = c
            if consistent(o):
                out.append(c)
        col[o] = -1
        return out

    def dfs(depth: int) -> bool:
        best, best_dom = -1, None
        for o in range(m):
            if col[o] < 0:
                d = domain(o)
                if not d:
                    return False
                if best_dom is None or len(d) < len(best_dom):
                    best, best_dom = o, d
                    if len(d) == 1:
                        break
        if best < 0:
            return True
        if depth == 0:
            best_dom = [0]  # colour symmetry: the first orbit chosen may take colour 0
        for c in best_dom:
            col[best] = c
            if dfs(depth + 1):
                return True
        col[best] = -1
        return False

    return dfs(0)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rec = json.loads(path.read_text())
    except (OSError, ValueError) as exc:
        print(f"verify_sym.py: cannot read {path}: {exc}", file=sys.stderr)
        return 1
    n, claim = rec.get("n") if isinstance(rec, dict) else None, rec.get("symmetric_colourings_exist") if isinstance(rec, dict) else None
    if type(n) is not int or not 1 <= n <= 14 or type(claim) is not bool:
        print("verify_sym.py: need int n in 1..14 and bool symmetric_colourings_exist", file=sys.stderr)
        return 1
    found = symmetric_colouring_exists(n)
    if found != claim:
        print(f"verify_sym.py: FAIL: n = {n}: search says {found}, record says {claim}", file=sys.stderr)
        return 1
    print(f"verify_sym.py: OK, n = {n}: symmetric L-free 3-colourings exist = {found}")
    words = "an" if found else "no"
    print(f"CLAIM: {words} anti-diagonal-symmetric L-free 3-colouring of the {n} x {n} grid exists")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
