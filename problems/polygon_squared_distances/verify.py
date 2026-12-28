"""Independently re-check convex polygons whose sum of squared distances is close to the least possible one.

Run from the repo root:
    uv run python problems/polygon_squared_distances/verify.py            # result.json
    uv run python problems/polygon_squared_distances/verify.py PATH       # another record, e.g. a control

The record has one polygon with integer corners for each n = 3, 4, ..., N. With T the sum of all squared distances of its corners and P its
perimeter, this script checks with integers:
  1. the polygon is strictly convex, with its corners in counterclockwise order;
  2. 8 n T < (1 + 10^-e) (n^2 - 1) P^2, where P is replaced by a lower bound from integer square roots;
  3. 8 n T >= (n^2 - 1) P^2, the theorem of PROOF.md on this example, with the same lower bound for P: a polygon is refused only if it
     contradicts the theorem for certain, and not if it is too close to the equality case to tell.
So the constant (n^2 - 1)/(8n) cannot be improved by more than the factor 1 + 10^-e. That it is a lower bound for all convex polygons is
the written proof. Nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from math import isqrt
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LARGEST_N = 60
LARGEST_COORDINATE = 10**40
FINER = 10**30  # sides are measured in units of 1/FINER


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


def squared(p: list[int], q: list[int]) -> int:
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2


def strictly_convex(corners: list[list[int]]) -> bool:
    """Every other corner is strictly to the left of each side, and the corners come in this order round the polygon."""
    n = len(corners)
    for i in range(n):
        (ax, ay), (bx, by) = corners[i], corners[(i + 1) % n]
        for j in range(n):
            if j not in (i, (i + 1) % n):
                x, y = corners[j]
                if (bx - ax) * (y - ay) - (by - ay) * (x - ax) <= 0:
                    return False
    return True


def check(record: object) -> tuple[int, int]:
    need(type(record) is dict and set(record) == {"margin_exponent", "polygons"}, "wrong keys")
    exponent, polygons = record["margin_exponent"], record["polygons"]
    need(whole(exponent) and 0 <= exponent <= 20, "margin_exponent must be an integer from 0 to 20")
    need(type(polygons) is list and 1 <= len(polygons) <= LARGEST_N - 2, "polygons must be a non-empty list")
    for n, corners in enumerate(polygons, 3):
        need(type(corners) is list and len(corners) == n, f"entry {n - 2} must have {n} corners")
        need(all(type(p) is list and len(p) == 2 and all(whole(x) for x in p) for p in corners), f"n = {n}: corners are pairs of integers")
        need(all(abs(x) <= LARGEST_COORDINATE for p in corners for x in p), f"n = {n}: too large")
        need(strictly_convex(corners), f"n = {n}: not strictly convex, or not in counterclockwise order")
        total = sum(squared(corners[i], corners[j]) for j in range(n) for i in range(j))
        roots = [isqrt(squared(corners[i], corners[(i + 1) % n]) * FINER**2) for i in range(n)]
        below = sum(roots)
        scaled = 8 * n * total * FINER**2
        need(scaled * 10**exponent < (10**exponent + 1) * (n * n - 1) * below**2, f"n = {n}: T is not that close to the bound")
        need(scaled >= (n * n - 1) * below**2, f"n = {n}: contradicts PROOF.md, Theorem 1")
    return len(polygons) + 2, exponent


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        last, exponent = check(json.loads(path.read_text(), object_pairs_hook=no_repeats))
    except (Refused, ValueError) as error:
        print(f"REJECTED {path}: {error}", file=sys.stderr)
        return 1
    print(f"CLAIM: for n = 3 to {last}, a strictly convex n-gon with 8 n T_n < (1 + 10^-{exponent}) (n^2 - 1) P^2")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
