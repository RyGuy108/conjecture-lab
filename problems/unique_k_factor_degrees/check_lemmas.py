"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/unique_k_factor_degrees/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys
from collections.abc import Iterator
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.unique_k_factor_degrees import search

Near = list[dict[int, str]]
Q = {k: Fraction(q) for k, q in zip(range(6, 16), "1.6 1.82 1.7 1.8 1.8 1.9 1.9 1.9 1.95 1.97".split(), strict=True)}


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def weight(q: Fraction, r: int) -> Fraction:
    return sum((q**i for i in range(1, r + 1)), Fraction(0))


def reds(near: Near, v: int, inside: set[int] | None = None) -> int:
    return sum(c == "red" and (inside is None or w in inside) for w, c in near[v].items())


def balanced(near: Near) -> bool:
    """Is there a non-empty set of edges with as many red as blue ones at every vertex? (By trying; small graphs only.)"""
    edges = [(v, w, 1 if c == "red" else -1) for v, x in enumerate(near) for w, c in x.items() if v < w]
    left = [[0, 0] for _ in near]
    for v, w, s in edges:
        for u in (v, w):
            left[u][s > 0] += 1
    excess = [0] * len(near)

    def fits(u: int) -> bool:
        return -left[u][1] <= excess[u] <= left[u][0]

    def extend(i: int, some: bool) -> bool:
        if i == len(edges):
            return some and not any(excess)
        v, w, s = edges[i]
        for u in (v, w):
            left[u][s > 0] -= 1
        found = fits(v) and fits(w) and extend(i + 1, some)
        if not found:
            excess[v] += s
            excess[w] += s
            found = fits(v) and fits(w) and extend(i + 1, True)
            excess[v] -= s
            excess[w] -= s
        for u in (v, w):
            left[u][s > 0] += 1
        return found

    return extend(0, False)


def bridgeless(near: Near) -> bool:
    """Connected, and connected without any one edge."""
    edges = [(v, w) for v, x in enumerate(near) for w in x if v < w]
    for gone in [None, *edges]:
        reached, stack = {0}, [0]
        while stack:
            v = stack.pop()
            for w in near[v]:
                if w not in reached and gone not in ((v, w), (w, v)):
                    reached.add(w)
                    stack.append(w)
        if len(reached) < len(near):
            return False
    return True


def section_known(change: str = "") -> None:
    """Section 2: the theorem of Jackson and Whitty in the form used, on all coloured graphs with 4 vertices and many with 5 and 6."""
    rng = random.Random(1)

    def graphs() -> Iterator[Near]:
        for colours in product((None, "red", "blue"), repeat=6):
            yield make(4, zip(combinations(range(4), 2), colours, strict=True))
        for _ in range(6000):
            n = rng.choice((5, 6))
            yield make(n, ((e, rng.choice((None, "red", "blue"))) for e in combinations(range(n), 2)))

    def make(n: int, edges: object) -> Near:
        near: Near = [{} for _ in range(n)]
        for (v, w), c in edges:
            if c:
                near[v][w] = near[w][v] = c
        return near

    used = 0
    for near in graphs():
        both = all(len(set(x.values())) == 2 for x in near)
        if (both or change == "one colour allowed") and bridgeless(near):
            used += 1
            need(balanced(near), "section 2, (JW)")
    need(used > 500, "section 2, too few examples")


def grown(rng: random.Random, k: int) -> Near:
    """A coloured graph without alternating closed trail: the deletions of PROOF.md, (E), in reverse order."""
    near: Near = []
    parts: list[list[int]] = []
    for _ in range(rng.randint(3, 14)):
        if len(parts) > 1 and rng.random() < 0.45:
            a, b = rng.sample(range(len(parts)), 2)
            colour = rng.choice(("red", "blue"))
            ends = [[v for v in parts[i] if colour == "blue" or reds(near, v) < k] for i in (a, b)]
            if all(ends):
                v, w = map(rng.choice, ends)
                near[v][w] = near[w][v] = colour
                parts[a] += parts[b]
                del parts[b]
                continue
        colour = rng.choice(("red", "blue"))
        old = [v for v in range(len(near)) if colour == "blue" or reds(near, v) < k]
        chosen = rng.sample(old, min(len(old), rng.randint(0, k)))
        near.append(dict.fromkeys(chosen, colour))
        new = len(near) - 1
        for v in chosen:
            near[v][new] = colour
        joined = [p for p in parts if set(p) & set(chosen)]
        parts = [p for p in parts if not set(p) & set(chosen)] + [[new, *(v for p in joined for v in p)]]
    return near


def section_weights(change: str = "") -> None:
    """Section 3 and 4: Lemmas B and C on random graphs without alternating closed trail, and the choice of q."""
    rng = random.Random(2)
    used = {4: 0, 6: 0, 7: 0}
    tight = {k: False for k in used}
    for _ in range(16000):
        k = rng.choice((4, 6, 7))
        near = grown(rng, k)
        for x in range(len(near)):
            # keep x and what the lemma allows: all other vertices must see blue
            if not near[x] or "blue" in near[x].values() or any("blue" not in near[v].values() for v in range(len(near)) if v != x):
                continue
            used[k] += 1
            if k == 4:
                total = sum(4 - reds(near, v) for v in range(len(near)))
                need(total >= (4 if change != "Lemma C with 6" else 6), "Lemma C")
            else:
                q = Q[k]
                total = sum(weight(q, k - reds(near, v)) for v in range(len(near)) if v != x)
                least = weight(q, k - 1)
                need(total >= least * (1 if change != "Lemma B doubled" else 2), "Lemma B")
                tight[k] |= total == least
    need(min(used.values()) >= 30, f"Lemmas B and C: too few examples {used}")
    for k, q in Q.items():
        s = k.bit_length() - 1
        need((2 / q - 1) * weight(q, k - 1) >= k and k * weight(q, k - 1 - s) < 2 * weight(q, k - 1), f"section 3, q for k = {k}")
        if change == "one vertex more":
            need(k * weight(q, k - s) < 2 * weight(q, k - 1), f"section 3, one vertex more for k = {k}")
    for k in range(16, 400):
        s = k.bit_length() - 1
        need(2**s <= k < 2 ** (s + 1) and 2 ** (3 * (k - 1)) >= (k * k * (s + 1) + 1) ** 4, f"section 3, large k, k = {k}")


def factors(edges: list[tuple[int, int]], n: int, k: int) -> int:
    """The number of k-factors, but 2 if there are more."""
    left = [0] * n
    for e in edges:
        for v in e:
            left[v] += 1
    want = [k] * n
    count = 0

    def extend(i: int) -> None:
        nonlocal count
        if count > 1:
            return
        if i == len(edges):
            count += 1
            return
        v, w = edges[i]
        left[v] -= 1
        left[w] -= 1
        for take in (0, 1):
            want[v] -= take
            want[w] -= take
            if 0 <= want[v] <= left[v] and 0 <= want[w] <= left[w]:
                extend(i + 1)
            want[v] += take
            want[w] += take
        left[v] += 1
        left[w] += 1

    extend(0)
    return count


def paths_and_cycles(n: int, largest: int) -> Iterator[list[tuple[int, int]]]:
    """All graphs on 0..n-1 with all degrees at most 2, up to isomorphism: unions of paths (size > 0) and cycles (size < 0)."""

    def parts(left: int, top: int) -> Iterator[list[int]]:
        if left == 0:
            yield []
        for size in range(min(left, top), 0, -1):
            for rest in parts(left - size, size):
                yield [size, *rest]

    for sizes in parts(n, largest):
        for closed in product((False, True), repeat=len(sizes)):
            if any(c and s < 3 for s, c in zip(sizes, closed, strict=True)):
                continue
            edges, start = [], 0
            for s, c in zip(sizes, closed, strict=True):
                edges += [(start + i, start + i + 1) for i in range(s - 1)] + ([(start, start + s - 1)] if c else [])
                start += s
            yield edges


def section_theorem(change: str = "") -> None:
    """The theorem for all graphs on k + 2 and k + 3 vertices, and the constructions."""
    found = 0
    for k in (4, 6, 7):
        for n in (k + 2, k + 3):
            for missing in paths_and_cycles(n, n if n == k + 3 else 2):
                gone = {tuple(sorted(e)) for e in missing}
                edges = [e for e in combinations(range(n), 2) if e not in gone]
                degree = [sum(v in e for e in edges) for v in range(n)]
                if min(degree) < k or max(degree) == k or factors(edges, n, k) != 1:
                    continue
                found += 1
                s = k.bit_length() - 1
                need(degree.count(k) >= (k - s if change != "k + 1 vertices" else k + 1), f"the theorem for {n} vertices, k = {k}")
    need(found >= 5, f"only {found} graphs with one k-factor")
    for k in (4, 6, 7, 8, 9, 10, 11, 16, 17):
        near = search.sharp(k).near
        need(all(reds(near, v) == k for v in range(len(near))), f"section 5, k = {k}, red degrees")
        need(sum(len(x) == k for x in near) == k - k.bit_length() + 1 and min(map(len, near)) == k, f"section 5, k = {k}, vertices of degree k")


SECTIONS = {
    "section 2": (section_known, ["one colour allowed"]),
    "sections 3 and 4": (section_weights, ["Lemma C with 6", "Lemma B doubled", "one vertex more"]),
    "the theorem": (section_theorem, ["k + 1 vertices"]),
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
