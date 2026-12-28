"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/tournament_hall_exponent/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed. Vertex sets are whole numbers with one bit for each vertex.
"""

from __future__ import annotations

import random
import sys
from itertools import combinations
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.tournament_hall_exponent import search

Out = list[int]


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def members(x: int) -> list[int]:
    return [i for i in range(x.bit_length()) if x >> i & 1]


def special(n: int) -> Out:
    """T*_n; vertex i stands for v_(i+1)."""
    return [(1 << i + 1 if i + 1 < n else 0) | (1 << max(i - 1, 0)) - 1 for i in range(n)]


def changed(out: Out, turns: list[tuple[int, int]]) -> Out:
    new = out[:]
    for i, j in turns:
        new[i] ^= 1 << j
        new[j] ^= 1 << i
    return new


def ends(out: Out, x: int) -> int:
    reached = 0
    for i in members(x):
        reached |= out[i]
    return reached


def strong(out: Out) -> bool:
    n = len(out)
    incoming = [sum(1 << i for i in range(n) if out[i] >> j & 1) for j in range(n)]
    for table in (out, incoming):
        x = 1
        while x | ends(table, x) != x:
            x |= ends(table, x)
        if x != (1 << n) - 1:
            return False
    return True


def examples(rng: random.Random, orders: range, number: int) -> list[Out]:
    """Strong tournaments: T*_n, T*_n with some arcs turned, and random ones."""
    found = [special(n) for n in orders]
    while len(found) < number:
        n = rng.choice(orders)
        pairs = list(combinations(range(n), 2))
        turns = rng.sample(pairs, rng.randint(1, 5)) if rng.random() < 0.7 else [p for p in pairs if rng.random() < 0.5]
        out = changed(special(n), turns)
        if strong(out):
            found.append(out)
    return found


def section_sets(change: str = "") -> None:
    """Section 2, (a) to (f) and Lemma A, and (3), for all sets W."""
    rng = random.Random(2)
    seen = set()
    for out in examples(rng, range(8, 11), 90):
        n = len(out)
        everything = (1 << n) - 1
        degree = [x.bit_count() for x in out]
        for w in range(1, everything + 1):
            m = w.bit_count()
            r = [w]
            for _ in range(n + 2):
                r.append(ends(out, r[-1]))
            for i in range(n - 1):
                for p in range(2 if change == "p = 2" else 3, min(n, len(r) - 1 - i) + 1):
                    need(r[i] & ~r[i + p] == 0, "(a)")
            lost = [members(r[i] & ~r[i + 1]) for i in range(n)]
            need(all(len(x) <= 1 for x in lost), "(b)")
            source = {i: x[0] for i, x in enumerate(lost) if x}
            total = [w]
            for x in r[1:]:
                total.append(total[-1] | x)
            for i in range(n):
                if total[i] != everything:
                    new = total[i] & ~(total[i - 1] if i else 0)
                    leaving = [x for x in members(total[i]) if out[x] & ~total[i]]
                    need(bool(leaving) and all(new >> x & 1 for x in leaving) and total[i + 1] != total[i], "(c)")
                if i in source and i >= 1:
                    need(i - 1 in source, "(e), the one before")
                    need([x for x in members(r[i - 1]) if out[x] >> source[i] & 1] == [source[i - 1]], "(e), the in-neighbour")
                    need(not any(r[a] >> source[i] & 1 for a in range(i - 1)), "(f)")
            need(len(set(source.values())) == len(source), "(f), different vertices")
            for j in range(3, n - 3):
                need(set(members(total[j] & ~r[j])) <= {source.get(j - 1), source.get(j - 2)}, "(d)")
                size, leave = r[j].bit_count(), sum((out[x] & ~r[j]).bit_count() for x in members(r[j]))
                if total[j - 1] != everything:
                    if m >= 3:
                        need(size >= m + j, "Lemma A (i)")
                    else:
                        low = j + 2 if m == 2 else j
                        few = 4 if change == "4 arcs" else 3
                        need(size >= low or (size == low - 1 and leave >= few), "Lemma A (ii), (iii)")
                    seen.add((min(m, 3), len(members(total[j] & ~r[j])), size - m - j))
                value = sum(degree[x] for x in members(r[j])) - sum(n - 1 - degree[x] for x in members(w))
                need(value >= min(0, search.least(n, j)), "(3)")
    need({(3, 0, 0), (3, 1, 0), (3, 2, 0), (2, 1, -1), (1, 2, -2)} <= seen, f"the cases of Lemma A that occur: {sorted(seen)}")


def section_special(change: str = "") -> None:
    """Section 4: the sets R_j for T*_n and the values of f."""
    for n in range(8, 30):
        out = special(n)
        need(strong(out), "section 4, T* is strong")
        degree = [x.bit_count() for x in out]
        for m in range(1, n):
            r = w = (1 << m) - 1
            for j in range(1, n - 3):
                r = ends(out, r)
                value = sum(degree[x] for x in members(r)) - sum(n - 1 - degree[x] for x in members(w))
                if j < 3:
                    need(m != 3 or value == comb(3 + j, 2) + 5 - 3 * (n - 1) < 0, "section 4, small j")
                    continue
                if m == 1:
                    need(members(r) == [*range(j - 2), j], "section 4, one vertex")
                    need(value == comb(j - 1, 2) + 5 - n, "section 4, psi_1")
                elif m == 2:
                    need(members(r) == [*range(j - 1), j, j + 1], "section 4, two vertices")
                    need(value == comb(j + 1, 2) + 7 - 2 * n, "section 4, psi_2")
                elif m <= n - 1 - j:
                    need(members(r) == list(range(m + j)), "section 4, more vertices")
                    need(value == m * m - m * (n - j) + comb(j, 2) + (1 if change == "one less" else 2), "section 4, phi")


def section_formulas(change: str = "") -> None:
    """The end of section 4, and section 5, for n up to 400."""
    for n in range(8, 401):
        values = [search.least(n, j) for j in range(3, n - 3)]
        need(values == sorted(values) and values[-1] >= 0, "section 4, mu does not fall and is not negative at the end")
        need(search.least(n, n - 4) == min(comb(n - 5, 2) + 5 - n, comb(n - 3, 2) + 7 - 2 * n, comb(n - 4, 2) - 1), "section 4, j = n - 4")
        first = 3 + next(i for i, v in enumerate(values) if v >= 0)
        if n >= 11:
            c = comb(n - 6, 2)
            need(first <= n - 6 and search.least(n, n - 6) == min(comb(n - 7, 2) + 5 - n, comb(n - 5, 2) + 7 - 2 * n, c - 7, c - 6, c - 3), "section 5")
        if n >= (12 if change == "from 12 on" else 13):
            need(first == next(j for j in range(n) if (n - j) ** 2 // 4 <= comb(j, 2) + 2), "section 4, (4)")


SECTIONS = {"sets": (section_sets, ["p = 2", "4 arcs"]), "special tournament": (section_special, ["one less"]), "formulas": (section_formulas, ["from 12 on"])}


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
