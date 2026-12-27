"""Test the numbered statements of PROOF.md on outcomes computed from the rules. Not a proof.

    uv run python problems/token_game_mod_three/check_lemmas.py               # some seconds
    uv run python problems/token_game_mod_three/check_lemmas.py --self-test   # wrong variants must be noticed

Positions are sorted tuples of piles here, and the game is played on the piles themselves.
"""

from __future__ import annotations

import sys
from collections.abc import Iterator
from functools import cache
from itertools import combinations

BOUND = {1: 24, 2: 30, 3: 45, 4: 40, 5: 36}
Piles = tuple[int, ...]


class Wrong(Exception):
    """A statement fails on a small case."""


def need(ok: bool, where: str) -> None:
    if not ok:
        raise Wrong(where)


def moves(piles: Piles) -> set[Piles]:
    out = set()
    for size in (1, 2):
        for chosen in combinations(range(len(piles)), size):
            left = [p - (i in chosen) for i, p in enumerate(piles)]
            out.add(tuple(sorted(p for p in left if p)))
    return out


@cache
def lost(piles: Piles) -> bool:
    return not any(lost(x) for x in moves(piles))


def partitions(total: int, largest: int) -> Iterator[Piles]:
    if total == 0:
        yield ()
        return
    for p in range(min(total, largest), 0, -1):
        for rest in partitions(total - p, p):
            yield (*rest, p)


def odd(piles: Piles) -> int:
    return sum(p % 2 for p in piles)


def regular(piles: Piles) -> bool:
    return lost(piles) == (sum(piles) % 3 == 0)


@cache
def table(n: int) -> list[Piles]:
    # small totals first, so that the recursion in lost() stays shallow
    out = [x for total in range(BOUND[n] + 1) for x in partitions(total, n)]
    for x in out:
        lost(x)
    return out


def few_odd(change: str = "") -> None:
    for n in range(1, 6):
        for x in table(n):
            if odd(x) == 0:
                need(lost(x), f"(i), {x}")
            elif odd(x) <= (3 if change == "three odd" else 2):
                need(not lost(x), f"(ii), {x}")


def layers(change: str = "") -> None:
    tests = {name: 0 for name in ("a", "b", "c", "d", "e", "lemma 2")}
    for n in range(2, 6):
        rows: dict[int, list[Piles]] = {}
        for x in table(n):
            rows.setdefault(x.count(n), []).append(x)
            need(all(x.count(n) - 2 <= y.count(n) <= x.count(n) and max(y, default=0) <= n for y in moves(x)), "layers")
        # the largest total of an exception in each layer, 0 if there is none
        worst = {j: max((sum(x) for x in row if odd(x) >= 3 and not regular(x)), default=0) for j, row in rows.items()}
        c = 3 if n % 2 == 0 else 6
        for j in sorted(rows)[1:]:
            t = max([4 * n, *(worst[i] for i in range(j))])
            if change == "t":
                t = 0
            for x in rows[j]:
                total, o = sum(x), odd(x)
                if o < 3:
                    continue
                r = total % 3
                if r == 2 and total > t + 2:
                    tests["a"] += 1
                    need(not lost(x), f"(a), n = {n}, {x}")
                if r == 1 and total > t + 1 and (n % 2 == 0 or o >= 4):
                    tests["b"] += 1
                    need(not lost(x), f"(b), n = {n}, {x}")
                if n % 2 and r == 0 and o == 4 and total > t + 3:
                    tests["c"] += 1
                    need(lost(x), f"(c), n = {n}, {x}")
                if n % 2 and r == 1 and o == 3 and total > t + 4:
                    tests["d"] += 1
                    need(not lost(x), f"(d), n = {n}, {x}")
                if total > t + c:
                    tests["e"] += 1
                    need(regular(x), f"Lemma 1, n = {n}, {x}")
            near = [worst[i] for i in (j - 1, j - 2) if i >= 0]
            # the table is cut at a total, so this tests Lemma 2 for the positions in it: their options are in it too
            if not any(near) and (j >= 5 or n % 2 == 0):
                tests["lemma 2"] += 1
                need(worst[j] == 0, f"Lemma 2, n = {n}, j = {j}")
    need(all(tests.values()), f"a statement without a test: {tests}")


def bounds(change: str = "") -> None:
    largest = {n: max((sum(x) for x in table(n) if odd(x) >= 3 and not regular(x)), default=0) for n in (1, 2, 3, 4)}
    need(largest == {1: 0, 2: 0, 3: 18, 4: 24}, "A_1 to A_4")
    need(largest[4] <= max(largest[3], 16) * 4, "(2)")
    largest[5], reached = 54, {}  # A_5: verify.py
    for n in range(6, 12):
        c = 6 if n % 2 else 3
        reached[n] = largest[n] = max(largest[n - 1], 4 * n) * n // (n - c)
    need(list(reached.values()) == [108, 756, 1209, 3627, 5181, 11398], "the bounds for A_6 to A_11")
    need(all(largest[n] <= 8 * n**12 for n in range(1, 12)), "Lemma 3, n < 12")
    for n in range(12 if change != "small n" else 8, 3000):
        need(n**12 * (n - 6) >= (n - 1) ** 12 * n and n * n * 4 <= 8 * n * (n - 6), f"Lemma 3, n = {n}")


SECTIONS = {
    "Theorem 1 (i), (ii)": (few_odd, ["three odd"]),
    "Lemmas 1 and 2": (layers, ["t"]),
    "(2) and Lemma 3": (bounds, ["small n"]),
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
