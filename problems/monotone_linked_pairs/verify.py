"""Independently re-check the least number of k-linked pairs among n points in the plane, for small n.

Run from the repo root:
    uv run python problems/monotone_linked_pairs/verify.py            # result.json
    uv run python problems/monotone_linked_pairs/verify.py PATH       # another record, e.g. a control

A set of n points with different x- and different y-coordinates is a permutation: point i has height p[i]. Two points are k-linked if a sequence
of k + 1 points that goes right, and always up or always down, has them as its ends. For each recorded (n, k) this script checks that
  1. the recorded permutation has exactly the recorded number of k-linked pairs, counted by listing all sets of k + 1 points;
  2. no permutation of n points has fewer, by going through all of them;
  3. in every permutation some k points together are k-linked, on their right, to every point that is the right end of a k-linked pair.
For larger n this is the written proof. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from itertools import combinations, permutations
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LARGEST = 7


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


def pairs_by_listing(p: list[int], k: int) -> int:
    found = set()
    for spots in combinations(range(len(p)), k + 1):
        heights = [p[i] for i in spots]
        if heights == sorted(heights) or heights == sorted(heights, reverse=True):
            found.add((spots[0], spots[-1]))
    return len(found)


def starts(p: tuple[int, ...], k: int) -> list[int]:
    """For each point, the points on its left that are k-linked to it, as a bit mask."""
    n = len(p)
    out = [0] * n
    for up in (True, False):
        # reach[x] holds the points from which a sequence with the current number of steps ends at x
        reach = [1 << x for x in range(n)]
        for _ in range(k):
            new = [0] * n
            for x in range(n):
                for y in range(x):
                    if (p[y] < p[x]) == up:
                        new[x] |= reach[y]
            reach = new
        out = [a | b for a, b in zip(out, reach, strict=True)]
    return out


def covered(masks: list[int], k: int) -> bool:
    left = [m for m in masks if m]
    if not left:
        return True
    if k == 0:
        return False
    first = left[0]
    return any(covered([m for m in left if not m >> r & 1], k - 1) for r in range(first.bit_length()) if first >> r & 1)


def check(record: object) -> list[tuple[int, int, int]]:
    need(type(record) is list and len(record) >= 1, "the record must be a non-empty list")
    out = []
    for entry in record:
        need(type(entry) is dict and set(entry) == {"n", "k", "pairs", "heights"}, "wrong keys")
        n, k, pairs, heights = entry["n"], entry["k"], entry["pairs"], entry["heights"]
        need(whole(n) and whole(k) and whole(pairs) and 1 <= k < n <= LARGEST, "n, k or pairs out of range")
        need(type(heights) is list and all(whole(h) for h in heights) and sorted(heights) == list(range(n)), "heights must be a permutation of 0..n-1")
        need(pairs_by_listing(heights, k) == pairs, f"n = {n}, k = {k}: the recorded points have another number of linked pairs")
        for p in permutations(range(n)):
            masks = starts(p, k)
            need(sum(m.bit_count() for m in masks) >= pairs, f"n = {n}, k = {k}: {p} has fewer linked pairs")
            need(covered(masks, k), f"n = {n}, k = {k}: {p} needs more than {k} points")
        out.append((n, k, pairs))
    need(out == sorted(set(out)), "entries must be different and in order")
    return out


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        rows = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print("CLAIM: least numbers f(n, k) of k-linked pairs: " + ", ".join(f"f({n}, {k}) = {t}" for n, k, t in rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
