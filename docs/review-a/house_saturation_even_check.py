"""Reviewer's own check of problems/house_saturation_even (account A).

    python3 docs/review-a/house_saturation_even_check.py            # about 2 minutes, needs g++
    python3 docs/review-a/house_saturation_even_check.py --more     # also minimum degree 2 on 14 vertices and one more case of D, about 8 minutes

Imports nothing from problems/. The graphs are typed in from the words of PROOF.md, "house-saturated" is tested from the definition
(a 5-cycle with a chord), and the lists come from the two C++ programs next to this file.

  A. The complete lists for x = 1 and n = 6, 8, 10, 12 against the families (and N_1, N_2 for n = 8); with --more minimum degree 2 for n = 14.
  B. Lemmas 1 and 2 on every house-saturated graph with x <= 3 and at most 10 vertices, and x <= 2 on 11 vertices; Lemma 3 for two triangles
     at different vertices, up to 9 vertices.
  C. Theorem 1 for even n <= 26.
  D. Lemma 5 without its case analysis (house_saturation_even_layers.cpp).
  E. Statement 4.3: with the vertices named there and up to three more in V_3, joining x and y never makes a house in a house-free graph.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from collections import Counter
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
Graph = list[set[int]]
bad = 0


def report(ok: bool, text: str) -> None:
    global bad
    bad += not ok
    print(("ok   " if ok else "FAIL ") + text, flush=True)


def make(n: int, pairs: list) -> Graph:
    g: Graph = [set() for _ in range(n)]
    for a, b in pairs:
        g[a].add(b)
        g[b].add(a)
    return g


def excess(g: Graph) -> int:
    return sum(map(len, g)) - 3 * (len(g) - 1)


def house(g: Graph) -> bool:
    """A 5-cycle a b c d e with the chord ac."""
    for a in range(len(g)):
        for c in g[a]:
            for b in g[a] & g[c]:
                for e in g[a] - {b, c}:
                    if (g[e] & g[c]) - {a, b}:
                        return True
    return False


def saturated(g: Graph) -> bool:
    if house(g):
        return False
    for u, v in combinations(range(len(g)), 2):
        if v not in g[u]:
            g[u].add(v)
            g[v].add(u)
            found = house(g)
            g[u].discard(v)
            g[v].discard(u)
            if not found:
                return False
    return True


def add_triangle(g: Graph, h: int) -> Graph:
    n = len(g)
    out = [set(s) for s in g] + [{h, n + 1}, {h, n}]
    out[h] |= {n, n + 1}
    return out


def pendant(g: Graph) -> list[tuple[int, int, int]]:
    return [(h, s, t) for s in range(len(g)) if len(g[s]) == 2 for t in g[s] if t > s and len(g[t]) == 2 for h in g[s] & g[t]]


def without(g: Graph, gone: set[int]) -> Graph:
    new = {v: i for i, v in enumerate(v for v in range(len(g)) if v not in gone)}
    return [{new[w] for w in g[v] if w in new} for v in new]


def eligible(g: Graph, h: int) -> bool:
    near = {h} | g[h]
    for y in g[h]:
        near = near | g[y]
    if len(near) < len(g):
        return False
    return all(g[h] & g[y] or any((g[b] & g[y]) - {h} for b in g[h] - {y}) for y in g[h])


def colours(g: Graph) -> list:
    c: list = [len(s) for s in g]
    for _ in range(4):
        c = [hash((c[v], tuple(sorted(c[w] for w in g[v])))) for v in range(len(g))]
    return c


def isomorphic(g: Graph, h: Graph) -> bool:
    n = len(g)
    if n != len(h):
        return False
    a, b = colours(g), colours(h)
    if sorted(a) != sorted(b):
        return False
    order: list[int] = []
    while len(order) < n:
        order.append(min((v for v in range(n) if v not in order), key=lambda v: (-len(g[v] & set(order)), a.count(a[v]))))
    image: dict[int, int] = {}

    def extend(i: int) -> bool:
        if i == n:
            return True
        v = order[i]
        for w in range(n):
            if b[w] == a[v] and w not in image.values() and all((u in g[v]) == (image[u] in h[w]) for u in image):
                image[v] = w
                if extend(i + 1):
                    return True
                del image[v]
        return False

    return extend(0)


D = make(6, [(0, 1), (0, 2), (0, 3), (0, 4), (1, 2), (1, 3), (1, 4), (2, 5)])  # h g r1 r2 r3 l
Q = make(6, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (0, 4), (1, 5)])  # z1 z2 z3 z4 l1 l2
R = make(6, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 4), (4, 5), (5, 3)])  # p q c1 c2 y1 y2
B = make(8, [(0, 2), (0, 3), (0, 4), (0, 5), (1, 2), (1, 3), (1, 4), (1, 5), (0, 6), (6, 7), (7, 1)])  # w y h1..h4 x1 x2
N1 = make(8, [(0, 1), (0, 2), (0, 3), (0, 4), (0, 7), (1, 5), (2, 7), (3, 7), (4, 7), (5, 6), (6, 7)])
N2 = make(8, [(0, 1), (0, 2), (0, 3), (0, 5), (0, 7), (1, 4), (2, 5), (2, 7), (3, 6), (4, 6), (5, 7)])


def family(n: int) -> list[tuple[str, Graph]]:
    out = []
    total = (n - 6) // 2
    for name, base, p, q in (("D", D, 0, 1), ("Q", Q, 2, 3), ("R", R, 0, 1)):
        for j in range(total // 2 + 1):
            g = base
            for hub in [p] * (total - j) + [q] * j:
                g = add_triangle(g, hub)
            out.append((f"{name}({total - j},{j})", g))
    if n >= 8:
        g = B
        for _ in range(total - 1):
            g = add_triangle(g, 2)
        out.append((f"B'({total - 1})", g))
    return out


def run(program: Path, *args: object) -> list[str]:
    return subprocess.run([str(program), *map(str, args)], check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True).stdout.splitlines()


def graphs(lines: list[str]) -> list[Graph]:
    return [make(int(w[0]), [tuple(map(int, e.split("-"))) for e in w[2:]]) for w in (line.split() for line in lines)]


def same_lists(found: list[Graph], named: list[tuple[str, Graph]]) -> bool:
    hits = [[name for name, h in named if isomorphic(g, h)] for g in found]
    return all(len(x) == 1 for x in hits) and len({x[0] for x in hits}) == len(found) == len(named)


def statement_4_3() -> tuple[int, int]:
    """u a, V_2 = {z, y} and a K_2 or K_3 that holds z', the pair x x' with upper neighbours z, z', and up to three more vertices of V_3."""
    seen = houses = 0
    for m in (2, 3):
        z, y, first = 2, 3, 4
        v2 = list(range(2, 4 + m))
        x, x1 = 4 + m, 5 + m
        fixed = [(0, 1), (z, y), (x, x1), (x, z), (x1, first)] + [(1, v) for v in v2] + list(combinations(v2[2:], 2))
        sets = [[v for i, v in enumerate(v2) if s >> i & 1] for s in range(1, 1 << len(v2))]
        for extra in range(4 if m == 2 else 3):
            new = range(6 + m, 6 + m + extra)
            pairs = list(combinations(new, 2))
            for up in product(sets, repeat=extra):
                for chosen in product((0, 1), repeat=len(pairs)):
                    g = make(6 + m + extra, fixed + [(v, w) for v, s in zip(new, up) for w in s] + [p for p, c in zip(pairs, chosen) if c])
                    if house(g):
                        continue
                    seen += 1
                    g[x].add(y)
                    g[y].add(x)
                    houses += house(g)
    return seen, houses


def main() -> int:
    more = "--more" in sys.argv[1:]
    with tempfile.TemporaryDirectory() as tmp:
        enum, layers = Path(tmp, "enum"), Path(tmp, "layers")
        subprocess.run(["g++", "-O2", "-std=c++17", "-pthread", "-o", enum, HERE / "house_saturation_even_enum.cpp"], check=True)
        subprocess.run(["g++", "-O2", "-std=c++17", "-o", layers, HERE / "house_saturation_even_layers.cpp"], check=True, stderr=subprocess.DEVNULL)

        for n in (6, 8, 10, 12):
            found = [g for g in graphs(run(enum, "all", n, (3 * n - 2) // 2)) if excess(g) == 1]
            named = family(n) + ([("N1", N1), ("N2", N2)] if n == 8 else [])
            report(same_lists(found, named), f"A. n = {n}: the {len(found)} house-saturated graphs with x = 1 are " + ", ".join(name for name, _ in named))
        if more:
            found = graphs(run(enum, "min2", 14, 20))
            named = [(name, g) for name, g in family(14) if name[0] in "RB"]
            report(same_lists(found, named), f"A. n = 14, minimum degree 2: the {len(found)} graphs with x = 1 are " + ", ".join(name for name, _ in named))
        for name, g in (("N1", N1), ("N2", N2)):
            report(saturated(g) and excess(g) == 1 and not pendant(g) and min(map(len, g)) == 2 and not any(eligible(g, h) for h in range(8)),
                   f"A. {name}: house-saturated, x = 1, minimum degree 2, no pendant triangle, no eligible vertex")

        pool = [g for n in range(5, 12) for g in graphs(run(enum, "all", n, (3 * (n - 1) + (3 if n < 11 else 2)) // 2))]
        count: Counter = Counter()
        wrong = 0
        primitive: Counter = Counter()
        for g in pool:
            n = len(g)
            triangles = pendant(g)
            primitive[n, excess(g)] += not triangles
            for _, s, t in triangles:
                small = without(g, {s, t})
                count["Lemma 1"] += 1
                wrong += not (saturated(small) and excess(small) == excess(g))
            good = [eligible(g, h) for h in range(n)]
            for h in range(n):
                big = add_triangle(g, h)
                count["Lemma 2"] += 1
                count["Lemma 2, eligible"] += good[h]
                wrong += house(big) or saturated(big) != good[h]
            if n <= 9:
                for h, k in combinations(range(n), 2):
                    rule = good[h] and good[k] and k in g[h]
                    count["Lemma 3"] += 1
                    count["Lemma 3, allowed"] += rule
                    wrong += saturated(add_triangle(add_triangle(g, h), k)) != rule
        report(wrong == 0, f"B. {len(pool)} graphs, cases {dict(count)}, {wrong} wrong")
        print("     without a pendant triangle, by (n, x):", {k: v for k, v in sorted(primitive.items()) if v})

        for n in range(6, 27, 2):
            members = family(n)
            ok = all(len(g) == n and excess(g) == 1 and saturated(g) for _, g in members)
            ok = ok and not any(isomorphic(g, h) for (_, g), (_, h) in combinations(members, 2))
            report(ok, f"C. n = {n}: {len(members)} members, house-saturated with x = 1, pairwise non-isomorphic")

        cases = [(0, 0, 1, 0), (2, 0, 1, 0), (2, 0, 2, 0), (2, 1, 0, 1), (2, 1, 0, 2), (2, 1, 0, 3), (2, 1, 1, 2), (1, 1, 1, 3), (0, 1, 2, 3)] + ([(1, 1, 2, 3)] if more else [])
        for case in cases:
            out = run(layers, *case)
            hits = [line for line in out if line.startswith("n=")]
            expected = 1 if case[1:] in ((0, 1, 0), (1, 0, 1)) else 0
            report(len(hits) == expected and all(line.startswith("n=6 x=1 PRIMITIVE") for line in hits),
                   f"D. at most {case[0]} s = 0 pairs, m3 = {case[1]}, m2 = {case[2]}, l = {case[3]}: {out[0]}, house-saturated: {hits or 'none'}")

    seen, houses = statement_4_3()
    report(seen > 0 and houses == 0, f"E. statement 4.3: {seen} house-free graphs, x and y joined: {houses} houses")
    print("all checks passed" if not bad else f"{bad} FAILED")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
