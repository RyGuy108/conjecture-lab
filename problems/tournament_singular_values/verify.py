"""Independently re-check two extremal statements on singular values of tournament matrices for small orders.

Run from the repo root:
    uv run python problems/tournament_singular_values/verify.py            # result.json
    uv run python problems/tournament_singular_values/verify.py PATH       # another record, e.g. a control

A tournament matrix M has entries 0 and 1 and exactly one of M_ij, M_ji is 1 for i != j. U is the one with M_ij = 1 for i < j, and S is U
with the arc 1 -> n turned. For each recorded order n this script goes through all tournaments of order n up to renumbering (every
tournament of order n - 1, up to renumbering, with one more vertex in all possible ways) and computes the characteristic polynomial of
M M^T with whole numbers. Its coefficients, up to sign, are the elementary symmetric functions e_k of the squared singular values. It checks
  1. with the recorded fraction b: the largest squared singular value of S is at least b, and for every strongly connected M that is no
     copy of S it is smaller than b. So S and its copies are the only strongly connected tournaments with the largest spectral norm;
  2. the recorded numbers e_0, ..., e_n belong to U, and e_k(M) >= e_k(U) for every M and k, with equality for all k only for copies of U.
     So det(yI + M M^T) is least for U for every y > 0, and so is the trace norm.
A polynomial with only real roots has all of them below b exactly if it and all its derivatives are positive at b.
Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterator
from itertools import permutations, product
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
FIRST, LONGEST = 3, 7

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
    n = len(m)
    for beats in product((0, 1), repeat=n):
        yield tuple((*row, 1 - b) for row, b in zip(m, beats, strict=True)) + ((*beats, 0),)


def up_to_renumbering(n: int) -> set[Rows]:
    found: set[Rows] = {((0,),)}
    for _ in range(n - 1):
        found = {standard_name(bigger) for m in found for bigger in one_more_vertex(m)}
    return found


def strongly_connected(m: Rows) -> bool:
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


def symmetric_functions(m: Rows) -> list[int]:
    """e_0, ..., e_n of the eigenvalues of A = M M^T, by the recursion of Faddeev and LeVerrier; every division is exact."""
    n = len(m)
    a = [[sum(p * q for p, q in zip(r, t, strict=True)) for t in m] for r in m]
    out = [1]
    b = [[int(i == j) for j in range(n)] for i in range(n)]
    for k in range(1, n + 1):
        columns = list(zip(*b, strict=True))
        b = [[sum(p * q for p, q in zip(r, c, strict=True)) for c in columns] for r in a]
        trace = sum(b[i][i] for i in range(n))
        need(trace % k == 0, "the recursion must give whole numbers")
        for i in range(n):
            b[i][i] -= trace // k
        out.append(trace // k if k % 2 else -(trace // k))
    return out


def all_roots_below(e: list[int], top: int, bottom: int) -> bool:
    """Whether the polynomial with the roots of which e are the symmetric functions has all roots below top/bottom."""
    n = len(e) - 1
    # The polynomial with the roots bottom*root, highest power first, then shifted by top.
    c = [(-1) ** k * e[k] * bottom**k for k in range(n + 1)]
    for last in range(n, 0, -1):
        for i in range(1, last + 1):
            c[i] += top * c[i - 1]
    return all(x > 0 for x in c)


def check(record: object) -> list[int]:
    need(type(record) is list and 1 <= len(record) <= LONGEST - FIRST + 1, "the record must be a non-empty list")
    smaller = up_to_renumbering(FIRST - 1)
    for n, entry in enumerate(record, FIRST):
        need(type(entry) is dict and set(entry) == {"order", "bound", "least"}, "wrong keys")
        need(whole(entry["order"]) and entry["order"] == n, f"this entry must be for order {n}")
        bound, least = entry["bound"], entry["least"]
        need(type(bound) is list and len(bound) == 2 and all(whole(x) and 0 < x < 10**9 for x in bound), f"order {n}: the bound must be two positive whole numbers")
        need(type(least) is list and len(least) == n + 1 and all(whole(x) for x in least), f"order {n}: {n + 1} whole numbers are needed")
        top, bottom = bound
        u = tuple(tuple(int(i < j) for j in range(n)) for i in range(n))
        s = tuple(tuple(int((i < j and (i, j) != (0, n - 1)) or (i, j) == (n - 1, 0)) for j in range(n)) for i in range(n))
        need(symmetric_functions(u) == least, f"order {n}: the numbers are not those of the transitive tournament")
        need(strongly_connected(s) and not all_roots_below(symmetric_functions(s), top, bottom), f"order {n}: the bound is too large for S")
        name_s, name_u = standard_name(s), standard_name(u)
        extended = [bigger for m in smaller for bigger in one_more_vertex(m)]
        for m in extended:
            e = symmetric_functions(m)
            need(all(x >= y for x, y in zip(e, least, strict=True)), f"order {n}: a tournament has a smaller number: {m}")
            need(e != least or standard_name(m) == name_u, f"order {n}: another tournament has the same numbers: {m}")
            if strongly_connected(m) and not all_roots_below(e, top, bottom):
                need(standard_name(m) == name_s, f"order {n}: another tournament reaches the bound: {m}")
        if n < FIRST + len(record) - 1:
            smaller = {standard_name(m) for m in extended}
    return [entry["order"] for entry in record]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        orders = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(
        f"CLAIM: for n = {orders[0]}, ..., {orders[-1]}: among the irreducible tournament matrices of order n exactly the copies of S_n have the largest spectral norm; "
        "for every y > 0 exactly the copies of U_n have the least det(yI + M M^T), so U_n has the least trace norm"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
