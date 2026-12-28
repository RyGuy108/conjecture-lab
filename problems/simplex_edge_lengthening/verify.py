"""Check the bound of PROOF.md, Theorem 2, on every simplex with small integer edges, with integers.

Run from the repo root:
    uv run python problems/simplex_edge_lengthening/verify.py            # result.json
    uv run python problems/simplex_edge_lengthening/verify.py PATH       # another record, e.g. a control

For each entry [n, L, t, count] of the record the script goes through all symmetric arrays of n(n+1)/2 edge lengths from 1 to L, keeps those that are
the edges of a simplex in n dimensions (all Cayley-Menger determinants of the corners 0..k have the right sign), and checks for each of them, with S the sum
of the edges and m = n(n+1)/2 their number, that the edges increased by t belong to a simplex and that

    G(edges + t) S^(2n) >= G(edges) (S + m t)^(2n),     G = det(d_0i^2 + d_0j^2 - d_ij^2) = 2^n (n! volume)^2,

which is (volume ratio)^2 >= (1 + t/mean edge)^(2n), with equality only if all edges are equal. The number of simplices must be `count`.
Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations, product
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LARGEST = 200_000


class Refused(Exception):
    """The record does not hold what it says."""


def need(condition: bool, message: str) -> None:
    if not condition:
        raise Refused(message)


def no_repeats(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out = dict(pairs)
    need(len(out) == len(pairs), "a key is given twice")
    return out


def minors(edges: dict[tuple[int, int], int], n: int) -> list[int]:
    """Leading principal minors of the matrix of G, by fraction-free elimination; stops after the first that is not positive."""

    def square(i: int, j: int) -> int:
        return 0 if i == j else edges[(min(i, j), max(i, j))] ** 2

    a = [[square(0, i) + square(0, j) - square(i, j) for j in range(1, n + 1)] for i in range(1, n + 1)]
    out, before = [], 1
    for k in range(n):
        out.append(a[k][k])
        if a[k][k] <= 0:
            return out
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j] = (a[i][j] * a[k][k] - a[i][k] * a[k][j]) // before
        before = a[k][k]
    return out


def gram(edges: dict[tuple[int, int], int], n: int) -> int:
    """G, or 0 if these are not the edges of a simplex with positive volume."""
    m = minors(edges, n)
    return m[-1] if len(m) == n and m[-1] > 0 else 0


def check_entry(n: int, longest: int, t: int) -> int:
    pairs = list(combinations(range(n + 1), 2))
    m, count = len(pairs), 0
    for values in product(range(1, longest + 1), repeat=m):
        old = gram(dict(zip(pairs, values, strict=True)), n)
        if not old:
            continue
        count += 1
        new = gram({p: v + t for p, v in zip(pairs, values, strict=True)}, n)
        need(new > 0, f"n = {n}, edges {values}: the longer edges belong to no simplex")
        total = sum(values)
        left, right = new * total ** (2 * n), old * (total + m * t) ** (2 * n)
        need(left >= right, f"n = {n}, edges {values}: contradicts PROOF.md, Theorem 2")
        need((left == right) == (len(set(values)) == 1), f"n = {n}, edges {values}: equality in the wrong place")
    return count


def check(record: object) -> str:
    need(type(record) is dict and set(record) == {"entries"}, "wrong keys")
    entries = record["entries"]
    need(type(entries) is list and entries, "entries must be a non-empty list")
    for e in entries:
        need(type(e) is list and len(e) == 4 and all(type(x) is int and x >= 1 for x in e), "an entry is [n, L, t, count] with positive integers")
        n, longest, t, count = e
        need(2 <= n <= 8 and longest ** (n * (n + 1) // 2) <= LARGEST, "entry too large, or n < 2")
        found = check_entry(n, longest, t)
        need(found == count, f"n = {n}: {found} simplices, not {count}")
    need(sorted({(e[0], e[1], e[2]) for e in entries}) == [(e[0], e[1], e[2]) for e in entries], "entries must be sorted and different")
    text = "; ".join(f"n = {n}, edges up to {longest}, t = {t}" for n, longest, t, _ in entries)
    return f"the volume bound of Theorem 2 holds for every simplex with integer edges in these ranges: {text}"


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        line = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: {line}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
