"""Test the numbered statements of PROOF.md on small cases, from the definitions in STATEMENT.md. Not a proof.

    python3 problems/circulant_general_position/check_lemmas.py               # about 10 seconds
    python3 problems/circulant_general_position/check_lemmas.py --self-test   # wrong variants of the statements must be noticed

Distances come from breadth-first search and "in general position" from Definition 2.1 of the source: every shortest path is
followed arc by arc. Each formula of PROOF.md is written here once, in `Statements`, and compared with what the definitions give.
"""

from __future__ import annotations

import random
import sys
from collections import Counter, deque
from functools import cache
from itertools import combinations, pairwise
from math import comb


class Statements:
    """The right-hand sides of PROOF.md. The self-test replaces them one at a time."""

    def c(self, g: int, d: int) -> int:
        return (g + d - 1) // d

    def rho(self, g: int, d: int) -> int:
        return g - d * (self.c(g, d) - 1)

    def on_path(self, a: int, b: int, d: int) -> bool:  # Lemma 2.1
        return self.rho(a, d) + self.rho(b, d) > d

    def second(self, values: list[int], d: int) -> bool:  # Theorem 1, statement 2
        return all(sum(values) - x <= d for x in values)

    def third(
        self, values: list[int], r: int, d: int
    ) -> bool:  # Theorem 1, statement 3
        return sum(values) == r or (sum(values) == r + d and min(values) >= r)

    def gp(self, r: int, d: int) -> int:  # Theorem 2
        return max(r, d // r + 1)

    def count(self, n: int, d: int, s: int) -> tuple[int, int]:  # Theorem 3: s a_s
        r = (n - 1) % d + 1
        q = (n - r) // d
        first = comb(r - 1, s - 1) * comb(q + s - 1, s - 1)
        second = (
            comb(d + r - s * r + s - 1, s - 1) * comb(q + s - 2, s - 1)
            if s * r <= d + r
            else 0
        )
        return n * (first + second), s

    def maximal_sizes(self, r: int, d: int) -> set[int]:  # Theorem 4
        if r == 1:
            return {d + 1}
        return {r} | {
            s
            for s in range(1, r + d + 1)
            if r + d <= s * (2 * r - 1) and s * r <= r + d
        }

    def lower(self, r: int, d: int) -> int:  # Theorem 4, gp-minus
        return d + 1 if r == 1 else min(r, -(-(r + d) // (2 * r - 1)))


def digraph(n: int, d: int) -> list[list[int]]:
    return [[(x + step) % n for step in range(1, d + 1)] for x in range(n)]


@cache
def between(
    n: int, d: int
) -> tuple[tuple[int, ...], tuple[tuple[frozenset[int], ...], ...]]:
    """dist[v] from 0, and through[u][v]: the inner vertices of all shortest paths from u to v, both by search in the digraph."""
    out = digraph(n, d)
    through, first = [], ()
    for u in range(n):
        dist = {u: 0}
        inner: dict[int, set[int]] = {u: set()}
        queue = deque([u])
        while queue:
            x = queue.popleft()
            for y in out[x]:
                if y not in dist:
                    dist[y] = dist[x] + 1
                    inner[y] = set()
                    queue.append(y)
                if dist[y] == dist[x] + 1:
                    inner[y] |= inner[x] | ({x} - {u})
        if u == 0:
            first = tuple(dist[v] for v in range(n))
        through.append(tuple(frozenset(inner[v]) for v in range(n)))
    return first, tuple(through)


def general(n: int, d: int, chosen: tuple[int, ...]) -> bool:
    """Definition 2.1: no shortest u,v-path passes through a third vertex of the set."""
    through = between(n, d)[1]
    members = set(chosen)
    return all(
        not through[u][v] & (members - {u, v}) for u in chosen for v in chosen if u != v
    )


def gaps(n: int, chosen: tuple[int, ...]) -> list[int]:
    return [(b - a) % n for a, b in zip(chosen, chosen[1:] + chosen[:1], strict=True)]


def run(st: Statements, top: int = 11, seed: int = 1) -> Counter:
    failures: Counter = Counter()

    def test(ok: bool, name: str) -> None:
        failures[name] += not ok

    def test_set(n: int, d: int, chosen: tuple[int, ...]) -> bool:
        r = (n - 1) % d + 1
        values = [st.rho(g, d) for g in gaps(n, chosen)]
        ok = general(n, d, chosen)
        test(ok == st.second(values, d), "Theorem 1, 1 and 2")
        test(ok == st.third(values, r, d), "Theorem 1, 1 and 3")
        return ok

    for n in range(2, 2 * top + 1):
        for d in range(1, n):
            dist, through = between(n, d)
            for g in range(1, n):
                test(dist[g] == st.c(g, d), "Lemma 1")
                test(
                    (st.rho(g, d) - g) % d == 0 and 1 <= st.rho(g, d) <= d,
                    "definition of rho",
                )
            for a in range(1, n):
                for z in range(1, n):
                    if a < z:
                        b = z - a
                        test((a in through[0][z]) == st.on_path(a, b, d), "Lemma 2.1")
                        if not st.on_path(a, b, d):
                            test(
                                st.rho(z, d) == st.rho(a, d) + st.rho(b, d), "Lemma 2.2"
                            )
                    elif a > z:
                        test(a not in through[0][z], "Lemma 3")

    # All sets, for small n.
    for n in range(2, top + 1):
        for d in range(1, n):
            r = (n - 1) % d + 1
            sets = {(x,) for x in range(n)} | {()}
            for s in range(2, n + 1):
                sets |= {
                    chosen
                    for chosen in combinations(range(n), s)
                    if test_set(n, d, chosen)
                }
            sizes = Counter(len(chosen) for chosen in sets)
            test(max(sizes) == st.gp(r, d), "Theorem 2")
            for s in range(2, n + 1):
                value, by = st.count(n, d, s)
                test(sizes[s] * by == value, "Theorem 3")
            maximal = {
                len(x)
                for x in sets
                if not any(
                    tuple(sorted((*x, v))) in sets for v in range(n) if v not in x
                )
            }
            test(maximal == st.maximal_sizes(r, d), "Theorem 4, sizes")
            test(min(maximal) == st.lower(r, d), "Theorem 4, least size")

    # Larger n: the two sets of section 3 and random sets built to be near the border of Theorem 1.
    rng = random.Random(seed)
    for _ in range(400):
        d = rng.randint(1, 16)
        n = rng.randint(d + 1, 60)
        r = (n - 1) % d + 1
        test(general(n, d, tuple(range(r))), "section 3, first set")
        test(general(n, d, tuple(range(0, d + 1, r))), "section 3, second set")
        test(max(r, len(range(0, d + 1, r))) == st.gp(r, d), "section 3, sizes")
        for _ in range(12):
            chosen = [rng.randrange(n)]
            for v in rng.sample(range(n), n):  # a random maximal set
                if v not in chosen and general(n, d, tuple(sorted((*chosen, v)))):
                    chosen.append(v)
            test_set(n, d, tuple(sorted(chosen)))
            test(len(chosen) in st.maximal_sizes(r, d), "Theorem 4, sizes")
            other = [(v + (rng.random() < 0.2)) % n for v in chosen] + [
                rng.randrange(n)
            ]
            if len(set(other)) >= 2:
                test_set(n, d, tuple(sorted(set(other))))

    # The remark of section 4, computed from the formula of Theorem 3 only.
    def numbers(n: int, d: int) -> list[int]:
        out = [1, n]
        for s in range(2, st.gp((n - 1) % d + 1, d) + 1):
            value, by = st.count(n, d, s)
            out.append(value // by)
        return out

    def unimodal(row: list[int]) -> bool:
        falls = [b < a for a, b in pairwise(row)]
        rises = [b > a for a, b in pairwise(row)]
        return True not in falls or True not in rises[falls.index(True) :]

    test(
        all(unimodal(numbers(n, d)) for n in range(2, 55) for d in range(1, n)),
        "Remark, n <= 54",
    )
    row = [1, 55, 1485, 7535, 11605, 11561, 13860, 11550, 6600, 2475, 550, 55]
    test(numbers(55, 44) == row and not unimodal(row), "Remark, (55, 44)")
    return failures


def wrong() -> dict[str, Statements]:
    """Statements with one plausible slip each."""
    out = {}

    def variant(name: str, **methods: object) -> None:
        out[name] = type("Wrong", (Statements,), methods)()

    variant("Lemma 1 with floor", c=lambda self, g, d: g // d + 1)
    variant(
        "Lemma 2.1 with >= d",
        on_path=lambda self, a, b, d: self.rho(a, d) + self.rho(b, d) >= d,
    )
    variant(
        "statement 2 with < d", second=lambda self, v, d: all(sum(v) - x < d for x in v)
    )
    variant(
        "case (B) without its condition",
        third=lambda self, v, r, d: sum(v) in (r, r + d),
    )
    variant("case (B) missing", third=lambda self, v, r, d: sum(v) == r)
    variant("gp with ceil(d/r)", gp=lambda self, r, d: max(r, -(-d // r)))
    variant("gp of the first set only", gp=lambda self, r, d: r if r > 1 else d + 1)
    variant(
        "s a_s without the factor s",
        count=lambda self, n, d, s: (Statements.count(self, n, d, s)[0], 1),
    )
    variant(
        "largest size of case (B) only",
        maximal_sizes=lambda self, r, d: {r, d // r + 1} if r > 1 else {d + 1},
    )
    variant(
        "least size with 2r",
        lower=lambda self, r, d: d + 1 if r == 1 else min(r, -(-(r + d) // (2 * r))),
    )
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if args == ["--self-test"]:
        missed = [
            name for name, st in wrong().items() if not any(run(st, top=8).values())
        ]
        print(
            f"self-test: {len(wrong())} wrong statements, not noticed: {missed or 'none'}"
        )
        return 1 if missed else 0
    failures = run(Statements())
    for name, bad in failures.items():
        print("FAIL" if bad else "ok  ", name, f"({bad} failures)" if bad else "")
    return 1 if any(failures.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
