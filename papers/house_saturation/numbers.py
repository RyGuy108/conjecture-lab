"""Numbers of the paper, and tests of the lemmas that differ from problems/house_saturation/PROOF.md.

    python3 papers/house_saturation/numbers.py [FILE...]

Without files it tests all house-saturated graphs with 5 <= n <= 9 (built here) and the recorded extremal graphs. FILE is
the output of docs/review-d/house_saturation_fable_gen.c, for example `gen 11 55`: lines "S n e a-b a-b ...".
A failed statement is printed and the exit code is 1. This tests statements, not arguments.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[2] / "problems" / "house_saturation"
sys.path.insert(0, str(FOLDER))

import components
import verify

Graph = list[set[int]]
tests: Counter = Counter()
failed: Counter = Counter()


def test(ok: bool, name: str, g: Graph) -> None:
    tests[name] += 1
    if not ok:
        failed[name] += 1
        print("FAIL", name, [sorted(x) for x in g])


def parts(inside: set[int], g: Graph) -> list[set[int]]:
    rest, out = set(inside), []
    while rest:
        comp, todo = set(), [rest.pop()]
        while todo:
            v = todo.pop()
            comp.add(v)
            todo += list(g[v] & rest)
            rest -= g[v]
        out.append(comp)
    return out


def edges(inside: set[int], g: Graph) -> int:
    return sum(len(g[v] & inside) for v in inside) // 2


def run(g: Graph) -> None:
    n, deg = len(g), [len(x) for x in g]
    if min(deg) >= 3:
        return
    short = [v for v in range(n) if deg[v] == 2 and edges(g[v], g)]
    if min(deg) == 1:
        roots = [v for v in range(n) if deg[v] == 1]
    else:
        roots = short or [v for v in range(n) if deg[v] == 2]
    twice = sum(deg) - 3 * (n - 1)  # 2 sigma(G)
    for u in roots:
        v1 = set(g[u])
        v2 = set().union(*(g[v] for v in v1)) - v1 - {u}
        v3 = set(range(n)) - v1 - v2 - {u}
        up = {x: g[x] & (v1 if x in v2 else v2) for x in v2 | v3}
        lev = {x: len(g[x] & (v2 if x in v2 else v3)) for x in v2 | v3}
        if min(deg) == 1:
            case1(g, deg, u, v1, v2, v3, up, twice)
            continue
        a, b = sorted(v1)
        both = {x for x in v2 if up[x] == {a, b}}
        w_set = {x for x in v2 if len(up[x]) == 1 and lev[x] == 0}
        if short:
            test(len(both) != 1, "Lemma M: |M| != 1", g)
            test(all(up[t] == {m} for m in both for t in g[m] & v3), "Lemma M: children of M", g)
            test(twice > 0 or not both, "Lemma Mempty", g)
            continue
        supported = {x for x in v2 - both if any(up[y] == up[x] for y in g[x] & v2)}
        for x in v3:
            alpha = bool(up[x] & supported)
            beta = any(g[z] & g[x] for z in up[x])
            test(alpha or beta, "supported or beta", g)
            if not up[x] - w_set:
                test(any(g[w] & g[x] & v3 for w in up[x]) and deg[x] >= 3, "Lemma zero", g)
        comps = parts(v3, g)
        net = {}
        for i, k in enumerate(comps):
            held = [w for w in w_set if g[w] & k]
            f2 = sum(2 * len(up[x] - w_set) + len(up[x] & w_set) - 1 for x in k)
            cyc = edges(k, g) - len(k) + 1
            net[i] = f2 - 2 + 2 * cyc + sum(len(g[w] & k) - 1 for w in held)
            direct = sum(2 * len(up[x]) + lev[x] - 3 for x in k) - len(held)
            test(net[i] == direct >= 0, "formula for net", g)
        for w in w_set:
            if not both:
                test(any(net[i] >= 1 and g[w] & k for i, k in enumerate(comps)), "Lemma small (c)", g)
        for i, k in enumerate(comps):
            kinds = sorted((len(up[x] - w_set), len(up[x] & w_set)) for x in k)
            if net[i] == 1 and not both and kinds not in ([(2, 0)], [(1, 2)], [(1, 0)] * 3):
                test(any(g[w] & k and g[w] & (v3 - k) for w in w_set), "Lemma small (e)", g)


def case1(g: Graph, deg: list[int], u: int, v1: set[int], v2: set[int], v3: set[int], up: dict, twice: int) -> None:
    (v,) = v1
    comps = parts(v2, g)
    for c in comps:
        size = (len(c), edges(c, g))
        test(size in ((2, 1), (3, 3)), "Lemma leafnbr: K2 or K3", g)
        if len(c) == 2:
            y, z = c
            test(bool((g[y] & g[z]) - {v}), "Lemma leafnbr: common neighbour", g)
    m3 = sum(len(c) == 3 for c in comps)
    leaves = {x for x in v3 if deg[x] == 1}
    rest = 0
    for k in parts(v3, g):
        s = sum(2 * len(up[x]) - 1 for x in k) - 2 + 2 * (edges(k, g) - len(k) + 1)
        if not k <= leaves:
            rest += s
            test(s >= 0 and (s >= (1 if len(k) == 1 else 2) or all(len(up[x]) == 1 for x in k)), "sigma(K)", g)
    test(twice == -1 + 3 * m3 - len(leaves) + rest, "formula of Case 1", g)
    if [len(c) for c in comps] == [3]:
        held = {z for z in v2 if g[z] & leaves}
        for z in held:
            for x in g[z] & v3 - leaves:
                comp = next(k for k in parts(v3, g) if x in k)
                test(up[x] == {z} and len(comp) != 2, "Lemma leafV3", g)
                if held == v2:
                    test((len(comp), edges(comp, g)) == (3, 3), "Lemma leafV3: K3", g)


def read(path: str) -> list[Graph]:
    out = []
    for line in Path(path).read_text().splitlines():
        if line.startswith("S "):
            _, n, _, *pairs = line.split()
            out.append([set(x) for x in verify.graph(int(n), [[int(v) for v in p.split("-")] for p in pairs])])
    return out


def main() -> int:
    record = json.loads((FOLDER / "result.json").read_text())
    row = {x["n"]: (x["sat"], len(x["extremal"])) for x in record["small"]}
    row |= {x["n"]: (x["sat"], len(x["graph6"])) for x in record["large"]}
    print("table:", {n: row[n] for n in sorted(row)})
    print("total:", sum((4, 6, 16, 36, 98, 292, 1047, 4470, 23030, 144124)))
    print("Theorem B:", {n: len(verify.families(n)) + (n == 7) for n in range(7, 17, 2)})
    print("net 0 and 1/2:", Counter(twice for twice, _ in components.shapes(1, range(1, 7), False)))
    if sys.argv[1:]:
        pool = [g for path in sys.argv[1:] for g in read(path)]
    else:
        pool = [[set(x) for x in g] for n in range(5, 9) for g in verify.house_free(n, n * (n - 1) // 2) if verify.is_saturated(g)]
    print("graphs:", dict(sorted(Counter(len(g) for g in pool).items())))
    for n in range(6, 20):
        pool += [[set(x) for x in g] for g in (verify.families(n) if n % 2 and n > 6 else [verify.witness(n)])]
    for g in pool:
        run(g)
    for name, count in tests.items():
        print(f"{name}: {count} tests, {failed[name]} failures")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
