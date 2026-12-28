"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/monotone_linked_pairs/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import random
import sys
from collections.abc import Iterator
from itertools import permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.monotone_linked_pairs import search

Point = tuple[int, int]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def chains(points: list[Point], first: Point, last: Point, sign: int) -> int:
    """Number of points in a longest monotone sequence from first to last; 0 if there is none."""
    best = {first: 1}
    for q in sorted(points):
        before = [best[r] for r in best if r[0] < q[0] and sign * (q[1] - r[1]) > 0]
        if q[0] > first[0] and before:
            best[q] = 1 + max(before)
    return best.get(last, 0)


def random_order(rng: random.Random, names: list[str], less: list[tuple[str, str]]) -> dict[str, int]:
    """A random linear order that respects the given pairs."""
    left, rank = set(names), {}
    while left:
        free = sorted(v for v in left if not any(b == v and a in left for a, b in less))
        v = rng.choice(free)
        rank[v] = len(rank)
        left.remove(v)
    return rank


def grid(a: int, b: int, change: str) -> tuple[list[str], list[tuple[str, str]], list[tuple[str, str]]]:
    """Conditions (1) and (2) of Lemma A as pairs (left, right) and (below, above)."""
    k = a + b + 1
    x: list[tuple[str, str]] = []
    y: list[tuple[str, str]] = []
    names = ["o", "y"]
    for row, size in (("c", a), ("d", b)):
        def lower(p: str, q: str, row: str = row) -> None:
            """q is right-below p (rows c) or right-above p (rows d)."""
            x.append((p, q))
            y.append((q, p) if row == "c" else (p, q))

        for i in range(1, size + 1):
            names += [f"{row}{i}{j}" for j in range(1, k + 2)]
            for j in range(1, k + 1):
                p, q = f"{row}{i}{j}", f"{row}{i}{j + 1}"
                x.append((p, q))
                y.append((p, q) if row == "c" else (q, p))
        if size:
            lower("o", f"{row}11")
            lower("o", f"{row}12")
            if change != "y anywhere":
                lower(f"{row}{size}{k}", "y")
        for i in range(1, size):
            for j in range(1, k + 1):
                lower(f"{row}{i}{j}", f"{row}{i + 1}{j}")
                if j < k:
                    lower(f"{row}{i}{j}", f"{row}{i + 1}{j + 1}")
    x += [("o", v) for v in names if v != "o"]
    return names, x, y


def section_grid(change: str = "") -> None:
    """Lemma A on random point sets with the pattern of its hypotheses."""
    rng = random.Random(1)
    for a, b, tries in ((1, 0, 300), (0, 1, 300), (2, 0, 1500), (1, 1, 1500), (0, 2, 1500), (2, 1, 4000), (1, 2, 4000)):
        k = a + b + 1
        names, x, y = grid(a, b, change)
        used = 0
        for _ in range(tries):
            horizontal, vertical = random_order(rng, names, x), random_order(rng, names, y)
            at = {v: (horizontal[v], vertical[v]) for v in names}
            points = list(at.values())
            rows = [("c", 1, a), ("d", -1, b)]
            bad = [
                chains(points, at["o" if i == 0 else f"{row}{i}1"], at[f"{row}{i + 1}{k + 1}"], sign) > k
                for row, sign, size in rows for i in range(size)
            ]
            if any(bad) and change != "without (3)":
                continue
            used += 1
            linked = any(chains(points, at["o"], at["y"], sign) > k for sign in (1, -1))
            linked = linked or any(chains(points, at[f"{row}{i}1"], at["y"], sign) > k for row, sign, size in rows for i in range(1, size + 1))
            need(linked, f"Lemma A, a = {a}, b = {b}")
        need(used >= 20, f"Lemma A, a = {a}, b = {b}: only {used} examples")


def greedy(p: list[int], k: int, sign: int) -> list[int]:
    """The points rho_1, rho_2, ... (sign 1) or gamma_1, gamma_2, ... (sign -1) of section 3."""
    n = len(p)
    q = [sign * v for v in p]
    level = [0] * n
    for x in range(n):
        level[x] = 1 + max([level[z] for z in range(x) if q[z] < q[x]], default=0)
    # start[x]: rightmost first point of a sequence through the levels 1, ..., level[x] that ends at x
    start = list(range(n))
    for x in range(n):
        if level[x] > 1:
            start[x] = max(start[z] for z in range(x) if q[z] < q[x] and level[z] == level[x] - 1)

    def linked(first: int, last: int) -> bool:
        return first < last and chains([(i, v) for i, v in enumerate(q)], (first, q[first]), (last, q[last]), 1) > k

    either = search.linked(p, k)
    todo = [x for x in range(n) if level[x] > k and 0 not in either[x]]
    beta = {x: max(start[z] for z in range(x) if q[z] < q[x] and level[z] == k) for x in todo}
    chosen: list[int] = []
    while todo:
        y = min(todo, key=lambda x: beta[x])
        need(linked(beta[y], y), "section 3, beta(y) is linked to y")
        chosen.append(beta[y])
        todo = [x for x in todo if not linked(beta[y], x)]
    need(chosen == sorted(set(chosen)), "section 3, the chosen points go right")
    return chosen


def cases() -> Iterator[tuple[list[int], int]]:
    for n in range(1, 7):
        for p in permutations(range(n)):
            for k in (1, 2):
                yield list(p), k
    rng = random.Random(2)
    for _ in range(1500):
        k = rng.choice((2, 3, 4))
        n = rng.randint(k * k, k * k + 3 * k)
        values = [i * rng.choice((1, -1)) % (k + 1) * 3 + 4 * rng.random() for i in range(n)]
        rank = {v: r for r, v in enumerate(sorted(values))}
        yield (rng.sample(range(n), n) if rng.random() * 2 < 1 else [rank[v] for v in values]), k


def section_cover(change: str = "") -> None:
    """Theorem 1 by the sets R_t of its proof, and the corollary."""
    for p, k in cases():
        ends = [s for s in search.linked(p, k) if s]
        rho, gamma = ([], []) if k == 1 else (greedy(p, k, 1), greedy(p, k, -1))
        need(len(rho) < k and len(gamma) < k, "section 3, Fact 2")
        top = k - 1 if change != "one point less" else k - 2
        need(not ends or any(all(s & {0, *rho[:t], *gamma[: top - t]} for s in ends) for t in range(top + 1)), "section 3, no R_t works")
        n = len(p)
        degree = [sum(y in s for s in ends) for y in range(n)]
        need(len(ends) >= n - k * k, "section 1, the points that are no right ends")
        want = (n - k * k - 1) // k + (1 if change != "one more" else 2)
        need(n <= k * k or max(degree) >= want, "the corollary")
        need(sum(degree) >= search.formula(n, k), "f(n, k) >= t(n, k)")


SECTIONS = {"Lemma A": (section_grid, ["without (3)", "y anywhere"]), "Theorem 1 and corollary": (section_cover, ["one point less", "one more"])}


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
