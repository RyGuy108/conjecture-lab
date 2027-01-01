"""Test the steps of PROOF.md on small cases, from the definitions.

Run from the repo root: uv run python problems/two_periodic_distance_sets/check_lemmas.py [--self-test]

--self-test puts a wrong statement into each section and expects it to be noticed.
"""

from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from problems.two_periodic_distance_sets.search import far, good, tables


class Wrong(Exception):
    """A statement of PROOF.md fails on an example."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Wrong(message)


def members(mask: int) -> set[int]:
    return {i for i in range(mask.bit_length()) if mask >> i & 1}


def section_definition(change: str = "") -> None:
    """Section 1: T(X) from good triples is the set of distances of pairs at distance more than 2 in the graph, for n <= 5."""
    for n in range(1, 6):
        table = tables(n)
        for size in range(n + 1):
            for chosen in combinations(range(1, n + 1), size):
                steps = [v for v in range(1 << n) if v.bit_count() in chosen]
                near = {0, *steps, *(u ^ v for u in steps for v in steps)}
                if change == "distance more than 1":
                    near = {0, *steps}
                wanted = {v.bit_count() for v in range(1 << n) if v not in near}
                need(members(far(sum(1 << i for i in chosen), n, table)) == wanted, "section 1, definition of T")


def section_sets(change: str = "") -> None:
    """Steps (1) to (7) and (14a), and the Proposition, for all sets R with n <= 11."""
    used = dict.fromkeys(("(4)", "(5)", "(6)", "(7)", "(14a)", "Proposition"), 0)
    for n in range(2, 12):
        table = tables(n)
        everything = (1 << (n + 1)) - 2
        for r in range(2, everything + 1, 2):
            s = far(r, n, table)
            if not s:
                continue
            big_r, big_s = members(r), members(s)
            c = members(everything & ~(r | s))
            need(not big_r & big_s and all(any(table[a][b] >> x & 1 for a in big_r for b in big_r) for x in c), "steps (1) and (2)")
            even = [x for x in big_s if x % 2 == 0]
            for x in even:
                need(all(2 * t < x or 2 * t > 2 * n - x for t in big_r), "step (7)")
                used["(7)"] += 1
            if even and 2 * min(even) < n:
                need(n - min(even) in big_s, "step (14a)")
                used["(14a)"] += 1
            if r & ~far(s, n, table) and change != "R not inside T(S)":
                continue
            need(all(abs(a - b) in c for a in big_r for b in big_s), "step (4)")
            used["(4)"] += 1
            need(all(z in c for a in big_r for b in big_s for z in range(1, n + 1) if good(a, b, z, n)), "step (3)")
            even_r = [x for x in big_r if x % 2 == 0]
            if even:
                need(bool(even_r), "step (5)")
                used["(5)"] += 1
                need(min(even_r) < min(even) if change != "least even number in S" else min(even_r) > min(even), "Proposition")
                used["Proposition"] += 1
            if even_r:
                need(any(x % 2 for x in big_r), "step (6)")
                used["(6)"] += 1
    need(min(used.values()) >= 10, f"steps on sets, too few examples {used}")


def section_numbers(change: str = "") -> None:
    """The inequalities in steps (8), (9) and (11) to (14), for all numbers with n <= 32."""
    used = dict.fromkeys(("(8)", "(9)", "(11)", "(14)", "(14b)"), 0)
    for n in range(2, 33):
        for x in range(2, n + 1, 2):
            small = [t for t in range(1, n + 1, 2) if 2 * t < x]
            large = [t for t in range(1, n + 1, 2) if 2 * t > 2 * n - x]
            need(not set(small) & set(large), "step (7), small and large")
            for y in range(x + 2, n + 1, 2):
                if 2 * y <= 2 * n - x:
                    continue
                for a in small:
                    for r1 in small + large:
                        for t in range(y, n + 1, 2):
                            if good(r1, t, x - a, n) and not (r1 in small and r1 > a):
                                need(r1 in large and r1 + y + x - a <= 2 * n - 2 * (change == "smaller bound in (8)"), "step (8)")
                                used["(8)"] += 1
                for b in large:
                    c = 2 * n - x - b
                    need(1 <= c <= n and c % 2 == 1 and good(x, b, c, n), "step (9), the number c")
                    for r1 in small + large:
                        for t in range(y, n + 1, 2):
                            if good(r1, t, c, n) and not (r1 in large and r1 < b):
                                need(r1 in small, "step (9)")
                                used["(9)"] += 1
                for a in small:
                    for b in large:
                        if b + y + x - a <= 2 * n and not good(a, b, x, n):
                            need(b > a + x, "steps (12) and (13)")
                            used["(11)"] += 1
                            if not good(x, x, y, n) or change == "good triple (x, x, y)":
                                need(2 * x < y < 2 * n - 2 * x and 2 * x < n, "step (14)")
                                used["(14)"] += 1
                if 2 * x < n:
                    for b in large:
                        need(good(x, n - x, y if (y - n) % 2 == 0 else b, n), "step (14b)")
                        used["(14b)"] += 1
    need(min(used.values()) >= 10, f"inequalities, too few examples {used}")


SECTIONS = {
    "section 1": (section_definition, ["distance more than 1"]),
    "steps on sets": (section_sets, ["R not inside T(S)", "least even number in S"]),
    "steps on numbers": (section_numbers, ["smaller bound in (8)", "good triple (x, x, y)"]),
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
