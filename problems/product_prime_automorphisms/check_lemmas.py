"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/product_prime_automorphisms/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys
from collections import Counter
from collections.abc import Hashable, Iterator
from itertools import combinations, permutations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.product_prime_automorphisms.search import graphs

Near = dict[Hashable, set[Hashable]]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def from_edges(points: list[Hashable], edges: object) -> Near:
    near: Near = {v: set() for v in points}
    for a, b in edges:  # type: ignore[attr-defined]
        near[a].add(b)
        near[b].add(a)
    return near


def p_maps(near: Near, p: int, weight: dict[Hashable, int] | None = None) -> Iterator[dict[Hashable, Hashable]]:
    """All automorphisms f with f^p = 1 that keep the weights."""
    points = list(near)
    value = {v: (len(near[v]), weight[v] if weight else 0) for v in points}
    f: dict[Hashable, Hashable] = {}

    def fits(v: Hashable, w: Hashable) -> bool:
        return value[v] == value[w] and all((u in near[v]) == (f[u] in near[w]) for u in f)

    def extend() -> Iterator[dict[Hashable, Hashable]]:
        v = next((u for u in points if u not in f), None)
        if v is None:
            yield dict(f)
            return
        others = [w for w in points if w not in f and w != v]
        for cycle in [(v,), *((v, *rest) for rest in permutations(others, p - 1))]:
            done = []
            for a, b in zip(cycle, (*cycle[1:], v), strict=True):
                if not fits(a, b):
                    break
                f[a] = b
                done.append(a)
            if len(done) == len(cycle):
                yield from extend()
            for a in done:
                del f[a]

    yield from extend()


def fixed_counts(near: Near, p: int) -> set[int]:
    return {sum(f[v] == v for v in near) for f in p_maps(near, p)}


def connected(near: Near) -> bool:
    start = next(iter(near))
    seen, stack = {start}, [start]
    while stack:
        for w in near[stack.pop()] - seen:
            seen.add(w)
            stack.append(w)
    return len(seen) == len(near)


def small(n: int) -> list[Near]:
    return [from_edges(list(range(n)), e) for e in graphs(n)]


def classes(near: Near) -> tuple[Near, dict[Hashable, int]]:
    """The quotient by "same closed neighbourhood", with the sizes of the classes."""
    of = {v: frozenset(w for w in near if near[w] | {w} == near[v] | {v}) for v in near}
    quotient: Near = {x: {of[w] for v in x for w in near[v]} - {x} for x in set(of.values())}
    return quotient, {x: len(x) for x in quotient}


def section_quotient(change: str = "") -> None:
    """Section 2: automorphisms of a connected graph and weight-keeping automorphisms of its quotient."""
    for n in range(1, 6):
        for near in small(n):
            if not connected(near):
                continue
            quotient, weight = classes(near)
            for p in (2, 3):
                bad = {sum(s[x] == x and (weight[x] % p != 0 or change == "all fixed classes counted") for x in quotient) for s in p_maps(quotient, p, weight)}
                need((0 in fixed_counts(near, p)) == (0 in bad), f"section 2, no fixed vertex, p = {p}")
                if p == 2:
                    need((1 in fixed_counts(near, p)) == (1 in bad), "section 2, one fixed vertex")


def section_weights(change: str = "") -> None:
    """Section 3: p equal factors Q in one cycle, of which k lie in T1 and p - k in T2. For all small weights that the shift keeps:
    N(s) = N1 N2 m, N(t1) = N1 m^k and N(t2) = N2 m^l, where t1 and t2 are the identity here."""
    used = 0
    for p, k, size, most in ((2, 1, 3, 4), (3, 1, 2, 3), (3, 2, 2, 3)):
        q = range(size)
        t1, t2 = list(product(q, repeat=k)), list(product(q, repeat=p - k))
        for values1 in product(range(1, most + 1), repeat=len(t1)):
            w1 = dict(zip(t1, values1, strict=True))
            for values2 in product(range(1, most + 1), repeat=len(t2)):
                w2 = dict(zip(t2, values2, strict=True))
                kept = all(w1[x[:k]] * w2[x[k:]] == w1[(x[-1:] + x[:-1])[:k]] * w2[(x[-1:] + x[:-1])[k:]] for x in product(q, repeat=p))
                if not kept and change != "weights not kept":
                    continue
                used += 1
                n_s = sum(w1[(r,) * k] * w2[(r,) * (p - k)] % p != 0 for r in q)
                n_1 = sum(w % p != 0 for w in w1.values())
                n_2 = sum(w % p != 0 for w in w2.values())
                power = p - k if change != "wrong exponent" else k
                fits = any(n_s == a * b * m and n_1 == a * m**k and n_2 == b * m**power for a in (0, 1) for b in (0, 1) for m in range(1, size + 1))
                need(fits, f"section 3, weights, p = {p}, k = {k}")
    need(used > 100, "section 3, too few examples")


def union(parts: list[Near]) -> Near:
    return {(i, v): {(i, w) for w in x} for i, g in enumerate(parts) for v, x in g.items()}


def section_components(change: str = "") -> None:
    """Section 4, (i) and (iii): disjoint unions of connected graphs with at most 4 vertices."""
    rng = random.Random(3)
    types = [g for n in range(1, 5) for g in small(n) if connected(g)]
    free = {(i, p): 0 in fixed_counts(g, p) for i, g in enumerate(types) for p in (2, 3)}
    one = {i: 1 in fixed_counts(g, 2) for i, g in enumerate(types)}
    seen = Counter()
    for _ in range(250):
        chosen = [rng.randrange(len(types)) for _ in range(rng.randint(1, 3))]
        chosen += rng.choices(chosen, k=rng.randint(0, 2))
        if sum(len(types[i]) for i in chosen) > 9:
            continue
        near = union([types[i] for i in chosen])
        times = Counter(chosen)
        for p in (2, 3):
            wanted = all(free[i, p] or (m % p == 0 and change != "multiples forgotten") for i, m in times.items())
            need(any(all(f[v] != v for v in near) for f in p_maps(near, p)) == wanted, f"section 4, (i), p = {p}")
            seen[p, wanted] += 1
        left = [i for i, m in times.items() if not free[i, 2] and m % 2]
        wanted = len(left) == 1 and (one[left[0]] or change == "any single component")
        need(any(sum(f[v] == v for v in near) == 1 for f in p_maps(near, 2)) == wanted, "section 4, (iii)")
        seen["one", wanted] += 1
    need(min(seen.values()) >= 5 and len(seen) == 6, f"section 4, too few examples {seen}")


def section_odd(change: str = "") -> None:
    """The remark that part (B) has no version for p = 3."""
    two = from_edges([0, 1], [])
    four = from_edges(list(range(4)), [])
    need(1 in fixed_counts(four, 3) and 1 not in fixed_counts(two, 3), "remark, p = 3")
    if change == "part (B) for p = 3":
        need((1 in fixed_counts(four, 3)) == (1 in fixed_counts(two, 3)), "remark, p = 3: the product of 2K1 and 2K1")


def section_thin(change: str = "") -> None:
    """Section 2: the quotient of a strong product is the strong product of the quotients, with the products of the weights."""
    rng = random.Random(4)
    pool = [g for n in range(2, 5) for g in small(n) if connected(g)]
    for _ in range(60):
        one, two = rng.choice(pool), rng.choice(pool)
        near: Near = {(a, b): set() for a in one for b in two}
        for (a, b), (c, d) in combinations(list(near), 2):
            left, right = c in one[a], d in two[b]
            if (a == c and right) or (b == d and left) or (left and right and change != "Cartesian product"):
                near[a, b].add((c, d))
                near[c, d].add((a, b))
        got = {x for x in classes(near)[0]}
        need(got == {frozenset(product(x, y)) for x in classes(one)[0] for y in classes(two)[0]}, "section 2, strong product")


SECTIONS = {
    "section 2, quotient": (section_quotient, ["all fixed classes counted"]),
    "section 2, strong product": (section_thin, ["Cartesian product"]),
    "section 3": (section_weights, ["weights not kept", "wrong exponent"]),
    "section 4": (section_components, ["multiples forgotten", "any single component"]),
    "remark": (section_odd, ["part (B) for p = 3"]),
}


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    for name, (section, changes) in SECTIONS.items():
        if args == ["--self-test"]:
            for change in changes:
                try:
                    section(change)
                except Wrong as error:
                    print(f"noticed: {name}, {change}: {error}")
                else:
                    print(f"FAIL: the wrong variant {change!r} of {name} was not noticed")
                    return 1
        else:
            try:
                section()
            except Wrong as error:
                print(f"FAIL {error}")
                return 1
            print(f"ok: {name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
