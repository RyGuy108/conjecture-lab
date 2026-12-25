"""Test the numbered statements of PROOF.md on actual house-saturated graphs. Not a proof.

    python3 check_lemmas.py FILE...        # graph6, first field of each line
    python3 check_lemmas.py --random N     # N greedy random house-saturated graphs, n = 8..18

Every graph is tested from every vertex u of minimum degree. A failed statement is printed and the exit code is 1.
All quantities are doubled so that they are integers.
"""

from __future__ import annotations

import random
import sys
from collections import Counter
from itertools import combinations

from search import add, bits, isomorphic, makes_house, saturated

tests: Counter = Counter()
failures: Counter = Counter()


def test(ok: bool, name: str, g: tuple[int, ...], u: int = -1) -> None:
    tests[name] += 1
    if not ok:
        failures[name] += 1
        if failures[name] < 4:
            print("FAIL", name, "root", u, [[a, b] for b in range(len(g)) for a in range(b) if g[a] >> b & 1])


def parts(mask: int, g: tuple[int, ...]) -> list[int]:
    out = []
    while mask:
        comp = mask & -mask
        while True:
            more = comp
            for v in bits(comp):
                more |= g[v] & mask
            if more == comp:
                break
            comp = more
        out.append(comp)
        mask &= ~comp
    return out


def size(g: tuple[int, ...], mask: int) -> int:
    return sum((g[v] & mask).bit_count() for v in bits(mask)) // 2


def types(n: int) -> list[tuple[int, ...]]:
    from verify import families

    return [tuple(sum(1 << w for w in x) for x in g) for g in families(n)]


def among(g: tuple[int, ...], pool: list[tuple[int, ...]]) -> bool:
    return any(isomorphic(g, h) for h in pool)


FCPTO = [[0, 3], [0, 4], [0, 6], [1, 4], [1, 5], [2, 5], [2, 6], [3, 5], [4, 6]]


def run(g: tuple[int, ...]) -> None:
    n = len(g)
    deg = [x.bit_count() for x in g]
    m = sum(deg) // 2
    low = min(deg)
    slack = 2 * m - 3 * (n - 1)
    cycle5 = n == 5 and set(deg) == {2}
    corona = n == 8 and sorted(deg) == [1] * 4 + [4] * 4
    test(slack >= 0 or cycle5 or corona, "Theorem A", g)
    if n % 2 and n >= 7 and slack == 0:
        pool = types(n)
        if n == 7:
            h = [0] * 7
            for a, b in FCPTO:
                h[a] |= 1 << b
                h[b] |= 1 << a
            pool.append(tuple(h))
        test(among(g, pool), "Theorem B", g)
    if low >= 3:
        return
    for u in range(n):
        if deg[u] != low:
            continue
        layer = [1 << u]
        seen = 1 << u
        while True:
            nxt = 0
            for v in bits(layer[-1]):
                nxt |= g[v]
            nxt &= ~seen
            if not nxt:
                break
            layer.append(nxt)
            seen |= nxt
        test(len(layer) <= 4 and seen == (1 << n) - 1, "2.2 distance at most 3", g, u)
        V1, V2, V3 = (layer + [0, 0, 0])[1:4]
        up = {v: g[v] & layer[i - 1] for i in range(1, len(layer)) for v in bits(layer[i])}
        same = {v: (g[v] & layer[i]).bit_count() for i in range(1, len(layer)) for v in bits(layer[i])}
        S = {v: 2 * up[v].bit_count() + same[v] - 3 for v in up}
        test(sum(S.values()) == slack, "2.4 identity", g, u)
        W = sum(1 << v for v in bits(V2) if S[v] < 0)
        kids = {v: g[v] & V3 for v in bits(V2)}
        if low == 1:
            leaves = [v for v in range(n) if deg[v] == 1]
            holders = [g[v] for v in leaves]
            test(len(set(holders)) == len(leaves) <= 4, "3.1 leaves", g, u)
            comps = parts(V2, g)
            test(all((c.bit_count(), size(g, c)) in ((2, 1), (3, 3)) for c in comps), "3.4 components K2, K3", g, u)
            for c in comps:
                if c.bit_count() == 2:
                    z, y = bits(c)
                    test(kids[z] & kids[y] != 0, "3.3 common child", g, u)
                    test(not any(deg[x] == 1 for x in bits(kids[z] | kids[y])), "3.6 no leaf at K2", g, u)
            for c in parts(V3, g):
                k = [up[v].bit_count() for v in bits(c)]
                s = sum(S[v] for v in bits(c))
                test(s >= 0 or c.bit_count() == 1 == k[0], "3.5 component sums", g, u)
                test(max(k) < 2 or s >= 1, "3.5 k >= 2", g, u)
            continue
        a, b = bits(V1)
        A, B, M = g[a] & V2 & ~g[b], g[b] & V2 & ~g[a], g[a] & g[b] & V2
        if g[a] >> b & 1:
            for y in bits(A | M):
                test(not g[y] & (B | M), "4.1 no crossing edges", g, u)
            big = {w: [c for c in bits(kids[w]) if up[c].bit_count() >= 2] for w in bits(W)}
            P = [c for c in bits(V3) if deg[c] == 2 and up[c].bit_count() == 2 and not up[c] & ~W]
            covered = 0
            for c in P:
                covered |= up[c]
            for w in bits(W):
                test(bool(big[w]), "4.2 big child", g, u)
                side = A if A >> w & 1 else B
                if not M:
                    ok = any(up[c] & side & ~(1 << w) for c in bits(kids[w]))
                    test(ok, "4.3 mate on the same side", g, u)
            test(all(up[c] & up[d] for c, d in combinations(P, 2)), "4.4 P pairs meet", g, u)
            for c, d in combinations(P, 2):
                for x, y in ((c, d), (d, c)):
                    for w in bits(up[x] & ~up[y]):
                        test(any(e not in P for e in big[w]), "4.5 two different P pairs", g, u)
            if not M:
                for c in P:
                    test(any(big[w] != [c] for w in bits(up[c])), "4.6 lone P pair", g, u)
            rest = [c for c in bits(V3) if up[c].bit_count() >= 2 and c not in P]
            e = {c: 2 * (up[c] & ~W).bit_count() + (up[c] & W).bit_count() + same[c] - 3 for c in rest}
            test(all(x >= 0 for x in e.values()), "4.4 e >= 0", g, u)
            r0 = sum(same[v] - 1 for v in bits((A | B) & ~W)) + M.bit_count()
            r0 += sum(same[c] - 1 for c in bits(V3) if up[c].bit_count() == 1)
            total = r0 + sum(e.values()) + sum(len(x) - 1 for x in big.values()) - len(P)
            test(total == slack, "4.4 formula", g, u)
            test(covered.bit_count() <= len(P) + 1, "4.4 cover", g, u)
            continue
        if any(deg[v] == 2 and g[bits(g[v])[0]] >> bits(g[v])[1] & 1 for v in range(n)):
            continue  # Case 2 with another root
        for x in bits(V3):
            alpha = any(g[z] & V2 and any(g[z] & g[p] & V2 for p in bits(up[z])) for z in bits(up[x]))
            beta = any(g[z] & g[x] for z in bits(up[x]))
            test(alpha or beta, "5.1 alpha or beta", g, u)
        test(not any(g[x] & V2 for x in bits(M)), "5.2 M isolated", g, u)
        test(M.bit_count() != 1, "5.2 |M| != 1", g, u)
        E = sum(S[v] for v in bits(V2 & ~W))
        nets = []
        for c in parts(V3, g):
            touched = [w for w in bits(W) if g[w] & c]
            net = sum(S[v] for v in bits(c)) - len(touched)
            nets.append(net)
            E += net
            shape = sorted(((up[v] & ~W).bit_count(), (up[v] & W).bit_count(), (g[v] & c).bit_count()) for v in bits(c))
            test(net >= 0, "5.3 net >= 0", g, u)
            tight = shape in ([(1, 1, 0)], [(1, 0, 1), (1, 0, 1)])
            test((net == 0) == tight, "5.3 net = 0", g, u)
            half = ([(2, 0, 0)], [(1, 2, 0)], [(1, 0, 1), (1, 1, 1)], [(0, 2, 1), (0, 2, 1)],
                    [(0, 1, 2), (0, 2, 1), (1, 0, 1)], [(0, 1, 2), (0, 1, 2), (1, 0, 1), (1, 0, 1)],
                    [(1, 0, 1), (1, 0, 1), (1, 0, 2)])
            test((net == 1) == (shape in half), "5.3 net = 1/2", g, u)
        test(slack == E - 2 + sum(sum(1 for c in parts(V3, g) if g[w] & c) - 1 for w in bits(W)), "5.3 sum", g, u)
        test(E >= 2 or cycle5, "5 E >= 1", g, u)
        if not M:
            test(any(g[p] & B for p in bits(A)), "5.4 an A-B edge", g, u)
            for side, other in ((A, B), (B, A)):
                for v in bits(side):
                    if not g[v] & other and (g[v] & V2).bit_count() <= 1:
                        y = g[v] & V2
                        if y and (g[bits(y)[0]] & V2) != 1 << v:
                            continue
                        mates = [up[t] & side & ~(1 << v) for t in bits(kids[v])]
                        test(any(mates) and (not y or any(x & y for x in mates)), "5.5 mates", g, u)


def from_graph6(line: str) -> tuple[int, ...]:
    n = ord(line[0]) - 63
    stream = [(ord(c) - 63) >> i & 1 for c in line[1:] for i in range(5, -1, -1)]
    g = [0] * n
    i = 0
    for v in range(1, n):
        for w in range(v):
            if stream[i]:
                g[v] |= 1 << w
                g[w] |= 1 << v
            i += 1
    return tuple(g)


def random_saturated(rng: random.Random) -> tuple[int, ...]:
    """A few sparse blocks at random vertices, then missing pairs in random order wherever they make no house."""
    n = rng.randint(8, 18)
    g: tuple[int, ...] = (0,) * n
    used = 1
    while used < n:
        at = rng.choice([0, rng.randrange(used)])
        k = min(rng.choice([1, 2, 2, 2, 3, 4]), n - used)
        new = list(range(used, used + k))
        chain = [at, *new, *([at] if k > 1 and rng.random() < 0.8 else [])]
        for v, w in zip(chain, chain[1:]):
            if v != w and not g[v] >> w & 1 and not makes_house(g, v, w):
                g = add(g, v, w)
        used += k
    pairs = list(combinations(range(n), 2))
    rng.shuffle(pairs)
    pairs.sort(key=lambda p: (g[p[0]].bit_count() + g[p[1]].bit_count()) * rng.choice([0, 1, -1]))
    for v, w in pairs:
        if not g[v] >> w & 1 and not makes_house(g, v, w):
            g = add(g, v, w)
    return g


def main() -> int:
    graphs = 0
    if sys.argv[1] == "--random":
        rng = random.Random(20261224)
        kinds: Counter = Counter()
        for _ in range(int(sys.argv[2])):
            g = random_saturated(rng)
            assert saturated(g)
            kinds[min(x.bit_count() for x in g)] += 1
            run(g)
            graphs += 1
        print("minimum degrees", dict(kinds))
    else:
        for path in sys.argv[1:]:
            for line in open(path):
                run(from_graph6(line.split()[0]))
                graphs += 1
    for name, count in sorted(tests.items()):
        print(f"{count:8d} {name}" + (f"   FAILED {failures[name]}" if failures[name] else ""))
    print(f"{graphs} graphs, {sum(failures.values())} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
