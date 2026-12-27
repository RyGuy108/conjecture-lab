"""Reviewer's check of two frozen Lean statements against their sources (account A). Lean is not needed.

    python3 docs/review-a/lean_statements_check.py            # a few seconds

1. ConjectureLab/Challenges/CirculantGeneralPosition.lean: Arc, Walk, dist, OnShortestPath, IsGeneralPosition and gp are written out here as
   the file defines them (walks with exactly k arcs, the least k, two walks that share the length of the distance, the largest size) and
   computed for every d < n <= 12. Compared with (a) Definition 2.1 of arXiv:2604.15909v1 with shortest directed paths of distinct vertices, listed one
   by one, for n <= 8; (b) the value that the source conjectures, in the source's own residues (n = q d + r with 2 <= r <= d + 1, Lemma 3.1
   and Theorem 3.3); (c) the right side of Claim.
2. ConjectureLab/Challenges/IsolationPackingTwoTrees.lean: the rules of FamilyEdge are read from the file and compared with the graph G_k built
   from the words of RATIO.md, section 1, for k = 2, ..., 6; the graph is rebuilt stage by stage as MopStage says; gamma and rho from the definitions
   for k = 2, 3; the sun.
"""

from __future__ import annotations

import re
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
bad = 0


def report(ok: bool, text: str) -> None:
    global bad
    bad += not ok
    print(("ok   " if ok else "FAIL ") + text)


# ---- 1. circulant digraphs ----


def blocked(n: int, d: int) -> set[tuple[int, int, int]]:
    """All (u, v, w) with u != v, w != u, w != v and OnShortestPath n d u w v, by the Lean definitions."""
    arc = [{(x + c) % n for c in range(1, d + 1)} for x in range(n)]
    walk = [[{x} for x in range(n)]]  # walk[k][x]: the y with Walk n d k x y
    for _ in range(2 * n):
        walk.append([set().union(*(walk[-1][y] for y in arc[x])) for x in range(n)])
    dist = [[min(k for k in range(2 * n + 1) if y in walk[k][x]) for y in range(n)] for x in range(n)]
    return {
        (u, v, w)
        for u in range(n) for v in range(n) for w in range(n)
        if u != v and w != u and w != v
        and any(w in walk[i][u] and v in walk[dist[u][v] - i][w] for i in range(dist[u][v] + 1))
    }


def on_paths(n: int, d: int) -> set[tuple[int, int, int]]:
    """The same triples from the source: w is an inner vertex of a shortest directed path of distinct vertices from u to v."""
    out = set()
    for u in range(n):
        layer = [(u,)]
        best: dict[int, int] = {u: 0}
        while layer:
            longer = []
            for path in layer:
                for c in range(1, d + 1):
                    y = (path[-1] + c) % n
                    if y in path or best.setdefault(y, len(path)) < len(path):
                        continue
                    longer.append((*path, y))
                    out |= {(u, y, w) for w in path[1:]}
            layer = longer
    return out


def largest(n: int, triples: set[tuple[int, int, int]]) -> int:
    best = 0
    for size in range(n + 1):
        if any(not any((u, v, w) in triples for u in s for v in s for w in s) for s in combinations(range(n), size)):
            best = size
    return best


def source_value(n: int, d: int) -> int:
    r = (n - 2) % d + 2  # 2 <= r <= d + 1
    sizes = [r]
    a = n % d
    if a >= 2:
        sizes.append(-(-(d + 1) // a))
    return max(sizes)


def circulants() -> None:
    pairs = [(n, d) for n in range(2, 13) for d in range(1, n)]
    claim = {(n, d): max((n - 1) % d + 1, d // ((n - 1) % d + 1) + 1) for n, d in pairs}
    report(all(blocked(n, d) == on_paths(n, d) for n, d in pairs if n <= 8), "OnShortestPath is 'inner vertex of a shortest directed path' for d < n <= 8")
    report(all(largest(n, blocked(n, d)) == claim[n, d] for n, d in pairs), f"gp by the Lean definitions is the right side of Claim for all {len(pairs)} pairs d < n <= 12")
    more = [(n, d) for n in range(2, 400) for d in range(1, n)]
    report(all(source_value(n, d) == max((n - 1) % d + 1, d // ((n - 1) % d + 1) + 1) for n, d in more), f"the source's value, in its own residues, is the right side of Claim for all {len(more)} pairs d < n < 400")


# ---- 2. the graphs G_k ----

SOURCE = (ROOT / "ConjectureLab/Challenges/IsolationPackingTwoTrees.lean").read_text()
Vertex = tuple


def rules() -> list[tuple[str, str, str]]:
    body = SOURCE[SOURCE.index("def FamilyEdge"):SOURCE.index("/-- The graph with `m` blocks: two")]
    return re.findall(r"^\s*\| (\.in[lr] .*?), (\.in[lr] .*?) => (.*)$", body, re.M)


CONDITIONS = {
    "True": lambda m, e: True,
    "i = j": lambda m, e: e["i"] == e["j"],
    "j.val = 0": lambda m, e: e["j"] == 0,
    "i = j ∨ i.val = j.val + 1": lambda m, e: e["i"] in (e["j"], e["j"] + 1),
    "i.val = j.val + 1": lambda m, e: e["i"] == e["j"] + 1,
    "j.val + 1 = m": lambda m, e: e["j"] + 1 == m,
}


def fits(pattern: str, v: Vertex, env: dict[str, int]) -> bool:
    if one := re.fullmatch(r"\.inl \.(\w)", pattern):
        return v == (one[1],)
    two = re.fullmatch(r"\.inr \((\w), \.(\w)\)", pattern)
    assert two, pattern
    if len(v) == 2 and v[0] == two[2]:
        env[two[1]] = v[1]
        return True
    return False


def lean_family(m: int, table: list[tuple[str, str, str]]) -> tuple[list[Vertex], set[frozenset]]:
    vertices: list[Vertex] = [("b",), ("y",), ("z",)] + [(t, i) for i in range(m) for t in "cpqrsuv"]

    def related(x: Vertex, y: Vertex) -> bool:
        for p, q, condition in table:  # the first rule that fits decides, as in Lean
            env: dict[str, int] = {}
            if fits(p, x, env) and fits(q, y, env):
                return CONDITIONS[condition.strip()](m, env)
        return False

    return vertices, {frozenset((x, y)) for x in vertices for y in vertices if x != y and (related(x, y) or related(y, x))}


def from_words(k: int) -> set[frozenset]:
    b, y, z = ("b",), ("y",), ("z",)
    pairs = [(("c", 0), b), (("c", 0), y), (y, b), (y, z), (z, b)]
    for i in range(1, k):
        p, q, r, s, u, v = ((t, i - 1) for t in "pqrsuv")
        before, own = ("c", i - 1), ("c", i)
        pairs += [(p, r), (r, s), (p, s), (u, p), (u, s), (v, s), (v, r), (q, p), (q, r), (before, q), (before, p)]
        pairs += [(own, p), (own, before), (own, b)] if i < k - 1 else [(p, b)]
    return {frozenset(e) for e in pairs}


def reached_by_stages(vertices: list, edges: set[frozenset]) -> bool:
    """IsMOP: some triangle, then vertices whose neighbours so far are exactly the two ends of an outer edge."""
    near = {v: {w for w in vertices if frozenset((v, w)) in edges} for v in vertices}
    left, last_first = set(vertices), []
    while len(left) > 3:
        w = next((w for w in sorted(left) if len(near[w] & left) == 2 and frozenset(near[w] & left) in edges), None)
        if w is None:
            return False
        last_first.append(w)
        left.remove(w)
    outer = {frozenset(e) for e in combinations(left, 2)}
    if not outer <= edges:
        return False
    done = set(left)
    for w in reversed(last_first):
        ends = near[w] & done
        if len(ends) != 2 or frozenset(ends) not in outer:
            return False
        outer = outer - {frozenset(ends)} | {frozenset((w, e)) for e in ends}
        done.add(w)
    return done == set(vertices)


def gamma_rho(vertices: list, edges: set[frozenset]) -> tuple[int, int]:
    ball = {v: {v} | {w for w in vertices if frozenset((v, w)) in edges} for v in vertices}
    gamma = next(t for t in range(1, len(vertices) + 1) if any(len(set().union(*(ball[v] for v in s))) == len(vertices) for s in combinations(vertices, t)))
    rho = 0
    while any(all(not ball[a] & ball[b] for a, b in combinations(s, 2)) for s in combinations(vertices, rho + 1)):
        rho += 1  # a subset of a packing is a packing
    return gamma, rho


def two_trees() -> None:
    table = rules()
    report(len(table) == 18, f"{len(table)} rules of FamilyEdge read")
    for k in range(2, 7):
        vertices, edges = lean_family(k - 1, table)
        report(edges == from_words(k) and len(vertices) == 7 * k - 4 and reached_by_stages(vertices, edges),
               f"k = {k}: family (k - 1) is G_k of RATIO.md, {len(vertices)} vertices, {len(edges)} edges, reached by the stages of MopStage")
        if k <= 3:
            report(gamma_rho(vertices, edges) == (2 * k - 1, k), f"k = {k}: gamma = {2 * k - 1}, rho = {k} from the definitions")
    sun = {frozenset(map(int, e)) for e in re.findall(r"s\((\d), (\d)\)", SOURCE[SOURCE.index("def sun"):SOURCE.index("def IsSun")])}
    report(len(sun) == 9 and reached_by_stages(list(range(6)), sun) and gamma_rho(list(range(6)), sun) == (2, 1), "sun: 9 edges, maximal outerplanar, gamma = 2, rho = 1")


if __name__ == "__main__":
    circulants()
    two_trees()
    print("all checks passed" if not bad else f"{bad} FAILED")
    raise SystemExit(1 if bad else 0)
