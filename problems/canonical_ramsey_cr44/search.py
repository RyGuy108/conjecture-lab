"""Search tools for canonical_ramsey_cr44: colourings of K_n with no orderable K_4 and no rainbow K_4.

Run from the repo root:
    uv run python problems/canonical_ramsey_cr44/search.py --out PATH     # rebuild result.json
    uv run python problems/canonical_ramsey_cr44/search.py extend W R     # SAT: drop vertices R
        (comma list) of the 36-vertex blow-up and try to add W new vertices
    uv run python problems/canonical_ramsey_cr44/search.py modules S      # SAT: module model with
        part sizes S (comma list); cross edges between two parts share one colour

The recorded colourings are the 1-factorization GK_6 of K_6 (a CR(3,4) witness: proper, no
rainbow K_4) and its lexicographic blow-up GK_6[GK_6] on 36 vertices, the construction behind
Jiang's lower bound. SAT answers here are computational evidence only (no proof certificates).
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
Colouring = list[list[int]]


def gk6() -> Colouring:
    """1-factorization of K_6: vertices 0..4 = Z_5 and 5 = infinity; colour i+1 holds
    {inf, i}, {i-1, i+1}, {i-2, i+2}."""
    c = [[0] * 6 for _ in range(6)]
    for i in range(5):
        c[5][i] = c[i][5] = i + 1
        for k in (1, 2):
            a, b = (i - k) % 5, (i + k) % 5
            c[a][b] = c[b][a] = i + 1
    return c


def blowup(outer: Colouring, inners: list[Colouring]) -> Colouring:
    """Replace outer vertex p by a part carrying inners[p] (fresh colours per part); an edge
    between parts p != q gets the outer colour of pq."""
    m = len(outer)
    idx = [(p, i) for p in range(m) for i in range(len(inners[p]))]
    base = max(max(r) for r in outer) + 1
    off = []
    for p in range(m):
        off.append(base)
        base += max(max(r) for r in inners[p]) + 1
    n = len(idx)
    c = [[0] * n for _ in range(n)]
    for u, (p, i) in enumerate(idx):
        for v, (q, j) in enumerate(idx):
            if u != v:
                c[u][v] = outer[p][q] if p != q else off[p] + inners[p][i][j]
    return relabel(c)


def relabel(c: Colouring) -> Colouring:
    mp: dict[int, int] = {}
    n = len(c)
    return [[0 if i == j else mp.setdefault(c[i][j], len(mp) + 1) for j in range(n)] for i in range(n)]


def bad_4sets(c: Colouring) -> list[tuple[int, ...]]:
    """Bad 4-sets by the star test: rainbow, or some vertex whose three edges share a colour
    while the opposite triangle is not rainbow."""
    out = []
    for q in itertools.combinations(range(len(c)), 4):
        es = [c[a][b] for a, b in itertools.combinations(q, 2)]
        if len(set(es)) == 6:
            out.append(q)
            continue
        for x in q:
            o = [y for y in q if y != x]
            if c[x][o[0]] == c[x][o[1]] == c[x][o[2]]:
                if len({c[o[0]][o[1]], c[o[0]][o[2]], c[o[1]][o[2]]}) < 3:
                    out.append(q)
                    break
    return out


def _neg(lit: object) -> object:
    return (not lit) if isinstance(lit, bool) else -lit  # type: ignore[operator]


def _k4_clauses(eq, terms: dict) -> list[list[object]]:
    """Clauses (literals or bool constants) forbidding a rainbow or orderable K_4.
    terms[(x, y)] for x != y in range(4) names the colour term of each edge."""
    pairs = list(itertools.combinations(range(4), 2))
    es = [terms[p] for p in pairs]
    cls = [[eq(es[i], es[j]) for i, j in itertools.combinations(range(6), 2)]]
    for x in range(4):
        o = [y for y in range(4) if y != x]
        s1, s2 = eq(terms[(x, o[0])], terms[(x, o[1])]), eq(terms[(x, o[0])], terms[(x, o[2])])
        for y in o:
            r = [z for z in o if z != y]
            cls.append([_neg(s1), _neg(s2), _neg(eq(terms[(y, r[0])], terms[(y, r[1])]))])
    return cls


def _simplify(clause: list[object]) -> list[int] | None:
    out = []
    for lit in clause:
        if lit is True:
            return None
        if lit is False:
            continue
        out.append(int(lit))  # type: ignore[call-overload]
    if not out:
        raise ValueError("empty clause: the fixed part already has a bad 4-set")
    return out


def extend_sat(c: Colouring, w: int) -> Colouring | None:
    """Exact SAT model: can the fixed colouring c of K_m get w new vertices (any colours,
    old or new) with no orderable or rainbow K_4? Returns a colouring or None (UNSAT)."""
    from pysat.solvers import Solver

    m = len(c)
    cols = sorted({c[i][j] for i in range(m) for j in range(m) if i != j})
    n = m + w
    new_edges = [(a, b) for a in range(n) for b in range(a + 1, n) if b >= m]
    nid = {e: i for i, e in enumerate(new_edges)}
    counter = itertools.count(1)
    same = {}
    for i, j in itertools.combinations(range(len(new_edges)), 2):
        same[(i, j)] = same[(j, i)] = next(counter)
    has = {(i, a): next(counter) for i in range(len(new_edges)) for a in cols}
    clauses: list[list[int]] = []
    for i in range(len(new_edges)):
        for a, b in itertools.combinations(cols, 2):
            clauses.append([-has[(i, a)], -has[(i, b)]])
    for i, j in itertools.combinations(range(len(new_edges)), 2):
        for a in cols:
            clauses += [[-has[(i, a)], -has[(j, a)], same[(i, j)]],
                        [-same[(i, j)], -has[(i, a)], has[(j, a)]],
                        [-same[(i, j)], -has[(j, a)], has[(i, a)]]]
    for i, j, k in itertools.combinations(range(len(new_edges)), 3):
        a, b, d = same[(i, j)], same[(j, k)], same[(i, k)]
        clauses += [[-a, -b, d], [-a, -d, b], [-b, -d, a]]

    def term(x: int, y: int) -> tuple[str, int]:
        x, y = min(x, y), max(x, y)
        return ("n", nid[(x, y)]) if y >= m else ("o", c[x][y])

    def eq(s: tuple[str, int], t: tuple[str, int]) -> object:
        if s[0] == "o" and t[0] == "o":
            return s[1] == t[1]
        if s[0] == "n" and t[0] == "n":
            return True if s[1] == t[1] else same[(s[1], t[1])]
        if s[0] == "o":
            s, t = t, s
        return has[(s[1], t[1])]

    for q in itertools.combinations(range(n), 4):
        if q[3] < m:
            continue
        terms = {(x, y): term(q[x], q[y]) for x in range(4) for y in range(4) if x != y}
        for cl in _k4_clauses(eq, terms):
            s = _simplify(cl)
            if s is not None:
                clauses.append(s)
    with Solver(name="cadical153", bootstrap_with=clauses) as solver:
        if not solver.solve():
            return None
        model = {lit for lit in solver.get_model() if lit > 0}
    colour = {}
    nxt = max(cols) + 1
    for i in range(len(new_edges)):
        for a in cols:
            if has[(i, a)] in model:
                colour[i] = a
    for i in range(len(new_edges)):
        if i not in colour:
            j = next((j for j in range(i) if same[(i, j)] in model and colour.get(j, 0) > max(cols)), None)
            colour[i] = colour[j] if j is not None else nxt
            nxt += j is None
    out = [[0] * n for _ in range(n)]
    for x in range(n):
        for y in range(n):
            if x != y:
                t = term(x, y)
                out[x][y] = t[1] if t[0] == "o" else colour[t[1]]
    return relabel(out)


def module_sat(sizes: list[int]) -> Colouring | None:
    """Colour-blind SAT over colourings in which parts of the given sizes are modules (all edges
    between two parts share one colour); edges inside parts are free."""
    from pysat.solvers import Solver

    part = [p for p, s in enumerate(sizes) for _ in range(s)]
    n = len(part)
    cls = {}
    pid = {pq: i for i, pq in enumerate(itertools.combinations(range(len(sizes)), 2))}
    k = len(pid)
    for u, v in itertools.combinations(range(n), 2):
        if part[u] != part[v]:
            cls[(u, v)] = pid[(part[u], part[v])]
        else:
            cls[(u, v)] = k
            k += 1
        cls[(v, u)] = cls[(u, v)]
    var = {}
    for i, j in itertools.combinations(range(k), 2):
        var[(i, j)] = var[(j, i)] = len(var) // 2 + 1

    def eq(a: int, b: int) -> object:
        return True if a == b else var[(a, b)]

    clauses = set()
    for i, j, l in itertools.combinations(range(k), 3):
        a, b, d = var[(i, j)], var[(j, l)], var[(i, l)]
        clauses |= {(-a, -b, d), (-a, -d, b), (-b, -d, a)}
    for q in itertools.combinations(range(n), 4):
        terms = {(x, y): cls[(q[x], q[y])] for x in range(4) for y in range(4) if x != y}
        for cl in _k4_clauses(eq, terms):
            s = _simplify(cl)
            if s is not None:
                clauses.add(tuple(sorted(set(s))))
    with Solver(name="cadical153", bootstrap_with=[list(c) for c in clauses]) as solver:
        if not solver.solve():
            return None
        model = {lit for lit in solver.get_model() if lit > 0}
    root = list(range(k))

    def find(x: int) -> int:
        while root[x] != x:
            root[x] = root[root[x]]
            x = root[x]
        return x

    for (i, j), v in var.items():
        if i < j and v in model:
            root[find(i)] = find(j)
    return relabel([[0 if u == v else find(cls[(u, v)]) + 1 for v in range(n)] for u in range(n)])


def build_result() -> dict:
    g = gk6()
    b = blowup(g, [g] * 6)
    return {
        "problem": "canonical_ramsey_cr44",
        "note": "colour matrices; no orderable K_4 and no rainbow K_4 in either",
        "colourings": [
            {"name": "GK6 (1-factorization of K_6)", "n": 6, "colours": g},
            {"name": "GK6[GK6] lexicographic blow-up", "n": 36, "colours": b},
        ],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "result.json"))
    sub = ap.add_subparsers(dest="cmd")
    e = sub.add_parser("extend")
    e.add_argument("w", type=int)
    e.add_argument("remove", nargs="?", default="")
    mo = sub.add_parser("modules")
    mo.add_argument("sizes")
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    t0 = time.time()
    if a.cmd == "extend":
        g = gk6()
        b = blowup(g, [g] * 6)
        rem = {int(x) for x in a.remove.split(",") if x}
        keep = [i for i in range(36) if i not in rem]
        r = extend_sat([[b[i][j] for j in keep] for i in keep], a.w)
        print(f"blow-up minus {sorted(rem)} plus {a.w}: {'SAT' if r else 'UNSAT'} ({time.time() - t0:.1f}s)")
        if r:
            print(f"bad 4-sets: {len(bad_4sets(r))}")
        return 0
    if a.cmd == "modules":
        sizes = [int(x) for x in a.sizes.split(",")]
        r = module_sat(sizes)
        print(f"modules {sizes}: {'SAT' if r else 'UNSAT'} ({time.time() - t0:.1f}s)")
        if r:
            print(f"bad 4-sets: {len(bad_4sets(r))}")
        return 0
    res = build_result()
    for c in res["colourings"]:
        if bad_4sets(c["colours"]):
            print(f"construction {c['name']} has a bad 4-set", file=sys.stderr)
            return 1
    Path(a.out).write_text(json.dumps(res, separators=(",", ":")) + "\n")
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
