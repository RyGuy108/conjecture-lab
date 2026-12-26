"""Check the general position sets of Circ(n, {1, ..., d}) for every d < n <= n_max, from the definition.

Run from the repo root:
    uv run python problems/circulant_general_position/verify.py            # result.json, about 5 seconds
    uv run python problems/circulant_general_position/verify.py PATH       # another record, e.g. a control

For each pair (n, d) this finds all distances by breadth-first search in the digraph, marks every triple u, w, v with
d(u, w) + d(w, v) = d(u, v), and goes through all sets without such a triple that contain the vertex 0 (translations are automorphisms, so
n/s times their number is the number of all sets of size s). It then compares the counts and the sizes of the maximal sets
with the record and with the formulas of PROOF.md, Theorems 2, 3 and 4. Exact integers only; nothing is imported from this folder.
"""

from __future__ import annotations

import json
import sys
from collections import deque
from math import comb
from pathlib import Path

RECORDED = Path(__file__).with_name("result.json")
LIMIT = 24  # larger records would take too long


def distances(n: int, d: int) -> list[list[int]]:
    table = []
    for start in range(n):
        dist = [-1] * n
        dist[start] = 0
        queue = deque([start])
        while queue:
            x = queue.popleft()
            for step in range(1, d + 1):
                y = (x + step) % n
                if dist[y] < 0:
                    dist[y] = dist[x] + 1
                    queue.append(y)
        table.append(dist)
    return table


def count(n: int, d: int) -> tuple[list[int], list[int]]:
    """The number of general position sets of each size, and the sizes of the maximal ones."""
    dist = distances(n, d)
    blocked = [
        [0] * n for _ in range(n)
    ]  # blocked[x][y]: the vertices z such that one of x, y, z is on a shortest path between the others
    for u in range(n):
        for v in range(n):
            for w in range(n):
                if len({u, v, w}) == 3 and dist[u][w] + dist[w][v] == dist[u][v]:
                    for x, y, z in ((u, v, w), (u, w, v), (v, w, u)):
                        blocked[x][y] |= 1 << z
                        blocked[y][x] |= 1 << z
    with_zero = [0] * (n + 1)
    maximal = [False] * (n + 1)

    def extend(chosen: list[int], free: int) -> None:
        size = len(chosen)
        with_zero[size] += 1
        if not free:
            maximal[size] = True
        later = free >> (chosen[-1] + 1) << (chosen[-1] + 1)
        while later:
            bit = later & -later
            later ^= bit
            v = bit.bit_length() - 1
            left = free ^ bit
            for x in chosen:
                left &= ~blocked[x][v]
            extend([*chosen, v], left)

    extend([0], (1 << n) - 2)
    counts = [1]
    for size in range(1, n + 1):
        if with_zero[size]:
            total, rest = divmod(n * with_zero[size], size)
            if rest:
                raise ValueError("a count is not an integer")
            counts.append(total)
    return counts, [size for size in range(n + 1) if maximal[size]]


def formulas(n: int, d: int) -> tuple[int, list[int], list[int]]:
    """gp, the counts and the sizes of the maximal sets, as PROOF.md states them."""
    r = (n - 1) % d + 1
    q = (n - r) // d
    gp = max(r, d // r + 1)
    counts = [1, n]
    for s in range(2, gp + 1):
        total = comb(r - 1, s - 1) * comb(q + s - 1, s - 1)
        if s * r <= d + r:
            total += comb(d + r - s * r + s - 1, s - 1) * comb(q + s - 2, s - 1)
        if n * total % s:
            raise ValueError("Theorem 3 gives a number that is not an integer")
        counts.append(n * total // s)
    if r == 1:
        return gp, counts, [d + 1]
    sizes = {r} | {s for s in range(2, d + 2) if s * r <= r + d <= s * (2 * r - 1)}
    return gp, counts, sorted(sizes)


def whole(value: object) -> bool:
    return type(value) is int


def check(record: object) -> str | None:
    if not isinstance(record, dict) or set(record) != {"n_max", "rows"}:
        return "the record needs exactly n_max and rows"
    top, rows = record["n_max"], record["rows"]
    if not whole(top) or not 2 <= top <= LIMIT or not isinstance(rows, list):
        return f"n_max must be an integer from 2 to {LIMIT}, and rows a list"
    pairs = [(n, d) for n in range(2, top + 1) for d in range(1, n)]
    if len(rows) != len(pairs):
        return f"{len(pairs)} rows expected, {len(rows)} found"
    for (n, d), row in zip(pairs, rows, strict=True):
        if not isinstance(row, dict) or set(row) != {"n", "d", "counts", "maximal"}:
            return "a row needs exactly n, d, counts and maximal"
        if not (whole(row["n"]) and whole(row["d"]) and (row["n"], row["d"]) == (n, d)):
            return f"the row for n = {n}, d = {d} is missing or out of order"
        for key in ("counts", "maximal"):
            if not isinstance(row[key], list) or not all(whole(x) for x in row[key]):
                return f"n = {n}, d = {d}: {key} must be a list of integers"
    # The record is well formed; now the computation, small cases first.
    for (n, d), row in zip(pairs, rows, strict=True):
        counts, maximal = count(n, d)
        if (row["counts"], row["maximal"]) != (counts, maximal):
            return f"n = {n}, d = {d}: the record differs from the computation, {counts}, {maximal}"
        gp, by_formula, sizes = formulas(n, d)
        if len(counts) - 1 != gp or counts != by_formula or maximal != sizes:
            return f"n = {n}, d = {d}: the formulas of PROOF.md differ from the computation"
    return None


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else RECORDED
    try:
        record = json.loads(path.read_text())
    except (OSError, ValueError) as error:
        print(f"FAIL {path}: {error}")
        return 1
    problem = check(record)
    if problem:
        print(f"FAIL {path}: {problem}")
        return 1
    print(
        "CLAIM: for n = qd + r with 1 <= r <= d the general position number of Circ(n, {1, ..., d}) is max(r, floor(d/r) + 1), and the numbers of general position "
        f"sets of each size and the sizes of the maximal ones are those of PROOF.md, Theorems 3 and 4, for all 1 <= d < n <= {record['n_max']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
