"""Distances in undirected de Bruijn networks, and the record of their largest mean eccentricities.

    uv run python problems/de_bruijn_mean_eccentricity/search.py [OUT]

Method (not the one verify.py uses): a walk of shifts whose displacements have maximum M, minimum -m and end s keeps the letter x_i at place
i - s for M <= i <= D - 1 - m and can write the other letters as it likes. So the distance from x to y is the least length of such a walk over
all M, m >= 0 and -m <= s <= M for which the kept letters of x are the letters of y at their new places. The shortest such walk turns
once or twice and has min(2m + 2M - s, 2M + 2m + s) steps. No graph search is used.

The limits c(d) of PROOF.md, Proposition 3, are computed from the recursion for q_r, downwards from q_r = 1 for r > 400, in whole numbers scaled
by 10^60, and rounded down to a multiple of 10^(-6).
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent
SIZES = {2: range(2, 11), 3: range(2, 7), 4: range(2, 5), 5: range(2, 4)}
ALPHABETS = (2, 3, 4, 5, 10)


def windows(D: int) -> list[tuple[int, int, int, int]]:
    """(steps, first kept letter, last kept letter, displacement), sorted by steps; the walk that keeps nothing has D steps."""
    found = []
    for right in range(D):
        for left in range(D - right):
            for s in range(-left, right + 1):
                steps = min(2 * left + 2 * right - s, 2 * right + 2 * left + s)
                if steps < D:
                    found.append((steps, right, D - 1 - left, s))
    return sorted(found)


def distances(x: tuple[int, ...], words: list[tuple[int, ...]], walks: list[tuple[int, int, int, int]]) -> list[int]:
    D = len(x)
    left = words
    counts = [0] * (D + 1)
    cylinders: dict[int, list[tuple[int, tuple[int, ...]]]] = {}
    for steps, first, last, s in walks:
        cylinders.setdefault(steps, []).append((first - s, x[first : last + 1]))
    for k in range(D):
        rest = []
        for y in left:
            if any(y[p : p + len(part)] == part for p, part in cylinders.get(k, ())):
                counts[k] += 1
            else:
                rest.append(y)
        left = rest
    counts[D] = len(left)
    return counts


def network(d: int, D: int) -> dict[str, object]:
    words = list(product(range(d), repeat=D))
    walks = windows(D)
    totals = {}
    for x in words:
        if x[0] == 0:  # renaming letters changes no distance, so first letter 0 is enough
            counts = distances(x, words, walks)
            totals[x] = sum(k * c for k, c in enumerate(counts))
            if not any(x):
                balls = [sum(counts[: k + 1]) for k in range(D + 1)]
    constant = totals.pop((0,) * D)
    return {"d": d, "D": D, "constant_balls": balls, "largest_total": constant, "second_total": max(totals.values())}


def limit(d: int) -> Fraction:
    one, top = 10**60, 400
    q = [one] * (2 * top + 3)
    for r in range(top, 0, -1):
        q[r] = sum((d - 1) * q[r + j + 1] // d ** (j + 1) for j in range(r))
    c = sum(one - q[r] * q[r] // one for r in range(1, top + 1))
    return Fraction(c * 10**6 // one, 10**6)


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    out = Path(args[0]) if args else HERE / "result.json"
    networks = [network(d, D) for d, sizes in SIZES.items() for D in sizes]
    limits = [{"d": d, "lower": [limit(d).numerator, limit(d).denominator]} for d in ALPHABETS]
    for entry in networks:
        n = entry["d"] ** entry["D"]
        assert entry["second_total"] < entry["largest_total"], "a word that is not constant is at least as far from the others"
        print(f"d = {entry['d']}, D = {entry['D']}: largest mean eccentricity {entry['largest_total']}/{n - 1} = {entry['largest_total'] / (n - 1):.5f}")
    rows = ",\n  ".join(json.dumps(entry) for entry in networks)
    out.write_text('{"networks": [\n  ' + rows + '\n ],\n "limits": [' + ", ".join(json.dumps(entry) for entry in limits) + "]}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
