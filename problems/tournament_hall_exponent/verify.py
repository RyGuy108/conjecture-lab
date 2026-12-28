"""Independently re-check Hall exponents of line digraphs of tournaments, from the definition.

Run from the repo root:
    uv run python problems/tournament_hall_exponent/verify.py            # result.json
    uv run python problems/tournament_hall_exponent/verify.py PATH       # another record, e.g. a control

The line digraph LD(T) of a tournament T has the arcs of T as vertices, with an arc from a to b if b starts where a ends. Its Hall exponent
is the least k >= 1 for which the k-th power of its adjacency matrix has a non-zero permanent, that is, for which one can choose for every
arc a an arc g(a), all different, such that LD(T) has a walk with k steps from a to g(a). The script looks for such a choice with
augmenting paths. T*_n has the arcs v_i -> v_(i+1), and v_b -> v_a for b >= a + 2. The record has a number N, "all_tournaments_up_to", and an exponent for each
order n = 3, 4, .... The script checks
  1. that T*_n has this Hall exponent, for every recorded n;
  2. for n <= N, that no strong tournament of order n has a larger one, by trying all of them up to renumbering.
Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from itertools import permutations, product
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
MOST, MOST_ALL = 30, 7

Rows = tuple[tuple[int, ...], ...]


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def whole(x: object) -> bool:
    return type(x) is int


def standard_name(m: Rows) -> Rows:
    """The same matrix for all copies: the largest one among the numberings in which the row sums do not grow."""
    levels = sorted({sum(row) for row in m}, reverse=True)
    groups = [[i for i, row in enumerate(m) if sum(row) == level] for level in levels]
    orders = ([i for part in parts for i in part] for parts in product(*(list(permutations(g)) for g in groups)))
    return max(tuple(tuple(m[i][j] for j in order) for i in order) for order in orders)


def one_more_vertex(m: Rows) -> Iterator[Rows]:
    for beats in product((0, 1), repeat=len(m)):
        yield tuple((*row, 1 - b) for row, b in zip(m, beats, strict=True)) + ((*beats, 0),)


def strong(m: Rows) -> bool:
    n = len(m)
    for table in (m, tuple(zip(*m, strict=True))):
        reached, new = {0}, [0]
        while new:
            i = new.pop()
            for j in range(n):
                if table[i][j] and j not in reached:
                    reached.add(j)
                    new.append(j)
        if len(reached) < n:
            return False
    return True


def choice_exists(rows: list[int], size: int) -> bool:
    """Whether one can choose a different bit from each of the numbers in rows."""
    owner = [-1] * size

    def place(i: int, free: list[int]) -> bool:
        while rows[i] & free[0]:
            bit = rows[i] & free[0]
            low = bit & -bit
            free[0] ^= low
            at = low.bit_length() - 1
            if owner[at] < 0 or place(owner[at], free):
                owner[at] = i
                return True
        return False

    return all(place(i, [(1 << size) - 1]) for i in range(len(rows)))


def hall_exponent(m: Rows, limit: int) -> int:
    """The least k <= limit as above, or limit + 1 if there is none."""
    n = len(m)
    arcs = [(i, j) for i in range(n) for j in range(n) if m[i][j]]
    step = [sum(1 << b for b, (start, _) in enumerate(arcs) if start == end) for _, end in arcs]
    power = step
    for k in range(1, limit + 1):
        if choice_exists(power, len(arcs)):
            return k
        following = []
        for row in power:
            new = 0
            for b, reached in enumerate(step):
                if row >> b & 1:
                    new |= reached
            following.append(new)
        power = following
    return limit + 1


def check(record: object) -> tuple[int, list[int]]:
    need(type(record) is dict and set(record) == {"all_tournaments_up_to", "exponents"}, "wrong keys")
    top, exponents = record["all_tournaments_up_to"], record["exponents"]
    need(whole(top) and 3 <= top <= MOST_ALL, f"all_tournaments_up_to must be a whole number from 3 to {MOST_ALL}")
    need(type(exponents) is dict and top - 2 <= len(exponents) <= MOST - 2, "wrong number of exponents")
    need(list(exponents) == [str(n) for n in range(3, len(exponents) + 3)], "the orders must be 3, 4, ...")
    values = list(exponents.values())
    need(all(whole(h) and 1 <= h <= 2 * MOST for h in values), "the exponents must be positive whole numbers")
    for n, h in enumerate(values, 3):
        special = tuple(tuple(int(b == a + 1 or a >= b + 2) for b in range(n)) for a in range(n))
        need(hall_exponent(special, h) == h, f"order {n}: T* has another Hall exponent")
    known: set[Rows] = {((0,),)}
    for n in range(2, top + 1):
        extended = [bigger for m in known for bigger in one_more_vertex(m)]
        if n >= 3:
            for m in extended:
                need(not strong(m) or hall_exponent(m, values[n - 3]) <= values[n - 3], f"order {n}: a tournament has a larger Hall exponent: {m}")
        if n < top:
            known = {standard_name(m) for m in extended}
    return top, values


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        top, values = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: the line digraph of T*_n has the Hall exponents {', '.join(map(str, values))} for n = 3, ..., {len(values) + 2}, and for n <= {top} no strong tournament of order n has a larger one")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
